"""Inverter power-stage losses, junction temperatures, gate drive and VDS overshoot.

Analytical estimates from datasheet values (calc/params.py). Not a circuit
simulation and not a measurement. Run:  python3 calc/power_stage.py
"""
import math

from params import TARGET, BSC016N06NS, CSD18540Q5B, DRV8320H

F = TARGET["f_pwm"]

# ---------------------------------------------------------------- design choices
IDRIVE_SETTINGS = ["Hi-Z", "75k to DVDD"]   # first bring-up setting, then the faster option
T_DEAD = 400e-9          # s, body-diode conduction per edge (see assumption text in main())
V_DRIVE = 11.0           # V, DRV8320H VGSH/VGSL typical
VSD_DIODE = None         # use the MOSFET's vsd_hot_at_15A

# ---------------------------------------------------------------- thermal model (estimate)
# Board-to-ambient: natural convection + radiation from both faces of the 80 x 75 mm board.
H_BOARD = 10.0                        # W/(m^2 K), engineering estimate for still air, ~30 K rise
A_BOARD = 2 * 0.080 * 0.075           # m^2, both faces
R_BOARD = 1.0 / (H_BOARD * A_BOARD)   # K/W
# Local spreading from a MOSFET's drain pad into the 4-layer, 2 oz board through via arrays.
R_SPREAD = {"nominal": 15.0, "pessimistic": 25.0}  # K/W per device, engineering estimate
P_OTHER = 1.5            # W, everything that is not the inverter (buck, LDO, MCU, shunts, caps); estimate
# 2 s events: the board (time constant ~R_BOARD x ~24 J/K ~ 200 s) stays at its continuous-load
# temperature, and the local spreading resistance is only partly charged. Local heat capacity within
# ~10 mm of a device (copper on 4 layers + FR4 + package) ~1.3 J/K gives tau ~ 20 s; the near-field
# rise is taken as sqrt(t/tau) of steady state (diffusion-like, more conservative than 1 - exp(-t/tau)).
C_LOCAL = 1.3            # J/K, estimate


def rds(m, tj):
    """Max RDS(on) at Tj by linear interpolation of the datasheet curve."""
    pts = sorted(m["rds_on_max_curve"].items())
    if tj <= pts[0][0]:
        return pts[0][1]
    for (t0, r0), (t1, r1) in zip(pts, pts[1:]):
        if tj <= t1:
            return r0 + (r1 - r0) * (tj - t0) / (t1 - t0)
    return pts[-1][1]


def switching_times(m, idrive, worst):
    """Gate-charge based switching intervals for one hard transition (s)."""
    i_src, i_snk = DRV8320H["idrive_levels"][idrive]
    vpl = m["v_plateau_typ"] or 4.3
    rg = m["rg_int_typ"]
    # The DRV8320H regulates gate current; the MOSFET's internal RG only limits it if smaller.
    ig_on = min(i_src, (V_DRIVE - vpl) / rg)
    ig_off = min(i_snk, vpl / rg)
    qgd = m["qgd_max"] if worst else m["qgd_typ"]
    q_i = m["qgs_typ"] - m["qg_th_typ"]        # charge between threshold and plateau
    t_on = q_i / ig_on + qgd / ig_on           # current rise + voltage fall
    t_off = qgd / ig_off + q_i / ig_off        # voltage rise + current fall
    t_fi = q_i / ig_off                        # turn-off current fall (sets di/dt for overshoot)
    t_ri = q_i / ig_on
    return t_on, t_off, t_fi, t_ri


def qg_at_drive(m, worst):
    qg = m["qg_max"] if worst else m["qg_typ"]
    return qg + (V_DRIVE - 10.0) * m["ciss_typ"]  # datasheet Qg is 0..10 V


def device_losses(m, irms, vbus, tj, idrive, worst, stall=False):
    """Losses (W) in the hottest single MOSFET of a sinusoidally driven leg.

    stall=True: the phase carries DC equal to the sine peak (rotor locked), so one
    device takes all the hard switching and diode loss of its leg.
    """
    ipk = math.sqrt(2) * irms
    r = rds(m, tj)
    vsd = m["vsd_hot_at_15A"]
    t_on, t_off, _, _ = switching_times(m, idrive, worst)
    qrr = m["qrr_max"] if worst else m["qrr_typ"]
    qoss = m["qoss_max"] if worst else m["qoss_typ"]
    if not stall:
        i_abs = 2 * math.sqrt(2) / math.pi * irms        # mean |i| over a sine
        p_cond = irms ** 2 * r / 2                         # synchronous rectification: ~half the time each
        p_dead = vsd * i_abs * 2 * T_DEAD * F / 2          # two edges per period, shared by HS/LS
        p_sw = 0.5 * vbus * i_abs * (t_on + t_off) * F / 2 # hard device alternates every half cycle
        p_rr = (qrr + qoss) * vbus * F / 2
    else:
        p_cond = ipk ** 2 * r * 0.5                        # D ~ 0.5 at standstill
        p_dead = vsd * ipk * 2 * T_DEAD * F
        p_sw = 0.5 * vbus * ipk * (t_on + t_off) * F
        p_rr = (qrr + qoss) * vbus * F
    p_gate = qg_at_drive(m, worst) * V_DRIVE * F * 0.5     # share dissipated in the MOSFET's own RG (upper bound)
    return dict(cond=p_cond, dead=p_dead, sw=p_sw, rr_oss=p_rr, gate=p_gate,
                total=p_cond + p_dead + p_sw + p_rr + p_gate, rds=r)


def solve(m, irms, vbus, idrive, worst, spread, stall=False, p_board_inverter=None, t_board_fixed=None,
          t_event=None, p_before=0.0):
    """Iterate Tj until RDS(on)(Tj) and losses agree.

    Transient mode (t_event set): a short event on a board already at t_board_fixed whose device
    was dissipating p_before. The existing local rise p_before x (RthJC + R_spread) is kept and only
    the extra power (P - p_before) sees the partly charged spreading resistance (superposition).
    """
    tj = 80.0
    k = 1.0
    if t_event is not None:
        tau = R_SPREAD[spread] * C_LOCAL
        k = min(1.0, math.sqrt(t_event / tau))
    for _ in range(100):
        d = device_losses(m, irms, vbus, tj, idrive, worst, stall)
        p6 = p_board_inverter if p_board_inverter is not None else 6 * d["total"]
        if t_board_fixed is None:
            t_board = TARGET["t_amb_max"] + (p6 + P_OTHER) * R_BOARD
        else:
            t_board = t_board_fixed
        if t_event is None:
            tj_new = t_board + d["total"] * (m["rth_jc_max"] + R_SPREAD[spread])
        else:
            tj_new = (t_board + p_before * (m["rth_jc_max"] + R_SPREAD[spread])
                      + (d["total"] - p_before) * (m["rth_jc_max"] + k * R_SPREAD[spread]))
        if abs(tj_new - tj) < 0.01:
            break
        tj = 0.5 * (tj + tj_new)
    d.update(tj=tj_new, t_board=t_board, p_inverter=p6)
    return d


def driver_dissipation(m, vbus, worst):
    """DRV8320H dissipation upper bound (W)."""
    qg = qg_at_drive(m, worst)
    i_hs = 3 * qg * F               # average high-side gate current from the charge pump
    i_ls = 3 * qg * F               # average low-side gate current from the VGLS regulator
    p = vbus * (DRV8320H["ivm_max"] + 2 * i_hs + i_ls)   # doubler draws ~2x its output from VM
    return p, i_hs, i_ls


def fmt(x, unit="", nd=2):
    return f"{x:.{nd}f}{unit}"


def main():
    out = []
    w = out.append
    w("# Power-stage calculations (generated)\n")
    w("Generated by `calc/power_stage.py` from the datasheet values in `calc/params.py`. "
      "These are **analytical estimates**, not circuit simulations and not measurements. "
      "Thermal results depend on the board-level assumptions listed below and must be "
      "confirmed with a thermocouple or thermal camera during load testing.\n")

    w("## Assumptions\n")
    w(f"- PWM {F/1e3:.0f} kHz, centre-aligned SVPWM, synchronous rectification.")
    w(f"- Gate drive {V_DRIVE:.0f} V (DRV8320H VGSH/VGSL typical); datasheet Qg at 10 V is scaled by Ciss x 1 V.")
    w(f"- Body-diode conduction {T_DEAD*1e9:.0f} ns per edge. TIM1 inserts 250 ns; the DRV8320H only turns "
      "the incoming MOSFET on after it sees the outgoing gate low, then adds its 100 ns dead time, and the incoming "
      "gate still has to charge to threshold (Qg(th) / IDRIVE source, about 120 ns at Hi-Z). 400 ns covers that chain.")
    w("- RDS(on) from the datasheet *maximum* curve versus Tj (iterated).")
    w("- 'typ' rows use typical Qgd/Qrr/Qoss; 'worst' rows use maximum values (or +25-50 % where the datasheet gives none, see params.py).")
    w(f"- Board to ambient {R_BOARD:.1f} K/W (h = {H_BOARD:.0f} W/m^2K on both faces of 80 x 75 mm), "
      f"plus {P_OTHER} W from the rest of the board. Ambient {TARGET['t_amb_max']:.0f} degC (the maximum).")
    w(f"- MOSFET case to local board: RthJC(max) + spreading {R_SPREAD['nominal']:.0f} K/W (nominal) "
      f"or {R_SPREAD['pessimistic']:.0f} K/W (pessimistic). These spreading values are engineering "
      "estimates for a 5 x 6 mm pad with a via array into a 4-layer 2 oz board; they are the largest uncertainty.")
    w("- 20 A case: 20 A RMS (the harsher reading of the open question). Stall case: rotor locked, the "
      "phase carries the 28.3 A sine peak as DC, so one device takes its leg's full switching and diode loss.")
    w(f"- 2 s events start from the 10 A continuous board temperature; the local spreading term is "
      f"charged by sqrt(t/tau) with tau = R_spread x {C_LOCAL} J/K. The last column repeats the case as "
      "if it were steady state, an upper bound that no 2 s event reaches.\n")

    for idrive in IDRIVE_SETTINGS:
        isrc, isnk = DRV8320H["idrive_levels"][idrive]
        w(f"## IDRIVE = {idrive} ({isrc*1e3:.0f} mA source / {isnk*1e3:.0f} mA sink)\n")
        for m in (BSC016N06NS, CSD18540Q5B):
            t_on, t_off, t_fi, t_ri = switching_times(m, idrive, worst=False)
            w(f"### {m['name']}\n")
            w(f"Switching (typ Qgd): turn-on {t_on*1e9:.0f} ns, turn-off {t_off*1e9:.0f} ns, "
              f"turn-off current fall {t_fi*1e9:.0f} ns.\n")
            w("| Case | Vbus | Corner | RDS(on) | Cond | Dead-time | Switching | Qrr+Qoss | Gate | **Per FET** | Board | **Tj** | Tj if steady state (upper bound) |")
            w("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
            corners = [("typ", False, "nominal"), ("worst", True, "pessimistic")]
            for vbus in (TARGET["v_bus_nom"], TARGET["v_bus_max"]):
                for cname, worst, spread in corners:
                    cont = solve(m, TARGET["i_cont_rms"], vbus, idrive, worst, spread)
                    w(f"| 10 A RMS continuous | {vbus:.0f} V | {cname} | {cont['rds']*1e3:.2f} mOhm | "
                      f"{fmt(cont['cond'],' W')} | {fmt(cont['dead'],' W',3)} | {fmt(cont['sw'],' W',3)} | "
                      f"{fmt(cont['rr_oss'],' W',3)} | {fmt(cont['gate'],' W',3)} | **{fmt(cont['total'],' W')}** | "
                      f"{cont['t_board']:.0f} degC | **{cont['tj']:.0f} degC** | (steady) |")
                    for label, stall in (("20 A RMS for 2 s", False), ("28.3 A DC stall for 2 s", True)):
                        irms = TARGET["i_peak_rms"]
                        tr = solve(m, irms, vbus, idrive, worst, spread, stall,
                                   t_board_fixed=cont["t_board"], t_event=TARGET["t_peak"],
                                   p_before=cont["total"])
                        p_inv = None
                        if stall:
                            p_inv = 6 * device_losses(m, irms, vbus, 100, idrive, worst)["total"]
                        ss = solve(m, irms, vbus, idrive, worst, spread, stall, p_inv)
                        flag = lambda t: " **over Tj max**" if t > m["tj_max"] else ""
                        w(f"| {label} | {vbus:.0f} V | {cname} | {tr['rds']*1e3:.2f} mOhm | "
                          f"{fmt(tr['cond'],' W')} | {fmt(tr['dead'],' W',3)} | {fmt(tr['sw'],' W',3)} | "
                          f"{fmt(tr['rr_oss'],' W',3)} | {fmt(tr['gate'],' W',3)} | **{fmt(tr['total'],' W')}** | "
                          f"{tr['t_board']:.0f} degC | **{tr['tj']:.0f} degC**{flag(tr['tj'])} | "
                          f"{ss['tj']:.0f} degC{flag(ss['tj'])} |")
            w("")
            w("Corners: *typ* = typical Qgd/Qrr/Qoss with nominal spreading; *worst* = maximum charges "
              "with pessimistic spreading. RDS(on) always from the maximum curve.\n")

    # ------------------------------------------------------------ gate drive
    w("## Gate-drive budget (DRV8320H)\n")
    w("| MOSFET | Corner | Qg at 11 V | Avg gate current per FET | HS total (charge pump) | Charge-pump limit | Driver dissipation at 30 V | Driver Tj rise (RthJA 32.9 K/W) |")
    w("|---|---|---|---|---|---|---|---|")
    for m in (BSC016N06NS, CSD18540Q5B):
        for worst in (False, True):
            qg = qg_at_drive(m, worst)
            p, i_hs, i_ls = driver_dissipation(m, TARGET["v_bus_max"], worst)
            w(f"| {m['name']} | {'max' if worst else 'typ'} | {qg*1e9:.0f} nC | {qg*F*1e3:.2f} mA | "
              f"{i_hs*1e3:.1f} mA | {DRV8320H['i_vcp_avg_max']*1e3:.0f} mA | {p:.2f} W | {p*DRV8320H['rth_ja']:.0f} K |")
    w("")
    w("All averages are well inside the 25 mA charge-pump and 25 mA per-side gate-current limits. "
      "The driver dissipation is an upper bound (it books all gate energy in the driver); "
      "the 32.9 K/W RthJA is the JEDEC value, not this board's.\n")
    for idrive in IDRIVE_SETTINGS:
        m = BSC016N06NS
        isrc, _ = DRV8320H["idrive_levels"][idrive]
        t_charge = qg_at_drive(m, True) / isrc
        w(f"- IDRIVE {idrive}: full gate charge (max Qg) takes {t_charge*1e9:.0f} ns at {isrc*1e3:.0f} mA, "
          f"well inside the fixed 4 us tDRIVE, so no false gate-drive fault.")
    w("")

    # ------------------------------------------------------------ overshoot
    w("## VDS overshoot and switch-node undershoot (estimate)\n")
    w("Overshoot = L_loop x di/dt at turn-off, di/dt = I / t_fi. The commutation-loop inductance is "
      "not known until layout; 2, 4 and 6 nH bracket a tight 5 x 6 mm half-bridge with 1206/1210 "
      "ceramics next to the drains and a solid L2 return. The same expression gives the switch-node "
      "undershoot below ground when the inductance is in the low-side source path.\n")
    w("| IDRIVE | MOSFET | I switched | t_fi | di/dt | 2 nH | 4 nH | 6 nH | Peak VDS at 38 V OV trip, 4 nH |")
    w("|---|---|---|---|---|---|---|---|---|")
    for idrive in ["75k to AGND"] + IDRIVE_SETTINGS:
        for m in (BSC016N06NS, CSD18540Q5B):
            _, _, t_fi, _ = switching_times(m, idrive, worst=False)
            i = math.sqrt(2) * TARGET["i_peak_rms"]
            didt = i / t_fi
            v = [l * 1e-9 * didt for l in (2, 4, 6)]
            w(f"| {idrive} | {m['name']} | {i:.1f} A | {t_fi*1e9:.0f} ns | {didt/1e9:.2f} A/ns | "
              f"{v[0]:.1f} V | {v[1]:.1f} V | {v[2]:.1f} V | {38 + v[1]:.0f} V of 60 V |")
    w("")
    w("Limits that the undershoot must respect: DRV8320H SHx -7 V for 200 ns (-5 V continuous); "
      "INA240 common mode -4 V operating, -6 V absolute maximum. With the faster IDRIVE setting and "
      "4 nH or more in the low-side source path, the estimated undershoot reaches those limits, "
      "which is why bring-up starts at IDRIVE = Hi-Z and moves to 75 k-to-DVDD only after the "
      "switch-node waveform has been measured.\n")

    # ------------------------------------------------------------ VDS OCP
    w("## DRV8320H VDS overcurrent threshold\n")
    w("Trip current = VDS threshold / RDS(on). The datasheet gives only typical thresholds, so the "
      "table uses the typical threshold across the RDS(on) range from 25 degC typical to 150 degC maximum.\n")
    w("| VDS pin | Threshold | BSC016N06NS trip range | CSD18540Q5B trip range | Verdict |")
    w("|---|---|---|---|---|")
    ipk = math.sqrt(2) * TARGET["i_peak_rms"]
    for pin, v in DRV8320H["vds_levels"].items():
        if v is None or v > 0.6:
            continue
        rows = []
        lo_all = []
        for m in (BSC016N06NS, CSD18540Q5B):
            lo = v / rds(m, 150)
            hi = v / m["rds_on_25_typ"]
            lo_all.append(lo)
            rows.append(f"{lo:.0f}-{hi:.0f} A")
        verdict = "false trips at the 28.3 A peak" if min(lo_all) < ipk * 1.15 else "OK as short-circuit protection"
        w(f"| {pin} | {v:.2f} V | {rows[0]} | {rows[1]} | {verdict} |")
    w("")
    print("\n".join(out))


if __name__ == "__main__":
    main()
