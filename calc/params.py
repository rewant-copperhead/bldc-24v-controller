"""Datasheet parameters used by the calculations.

Every number here is copied from the named datasheet revision. Values read
from a graph (marked "graph") are read by eye from the plotted curve and are
good to about +/-5 %. Nothing here is measured on this board.
"""

# --------------------------------------------------------------------------
# Operating targets (docs/REQUIREMENTS.md)
# --------------------------------------------------------------------------
TARGET = dict(
    v_bus_min=18.0,          # V, operating range
    v_bus_nom=24.0,
    v_bus_max=30.0,
    i_cont_rms=10.0,         # A RMS per phase, continuous target
    i_peak_rms=20.0,         # A per phase for 2 s; treated as RMS (harsher case, open question)
    t_peak=2.0,              # s
    f_pwm=20e3,              # Hz
    t_amb_max=50.0,          # degC
)

# --------------------------------------------------------------------------
# Infineon BSC016N06NS, datasheet Rev 2.6, 2024-05-11
# https://www.infineon.com/assets/row/public/documents/24/49/infineon-bsc016n06ns-datasheet-en.pdf
# --------------------------------------------------------------------------
BSC016N06NS = dict(
    name="Infineon BSC016N06NS",
    vds_max=60.0,                 # V(BR)DSS min, Table 4
    vgs_max=20.0,                 # Table 2
    rds_on_25_typ=1.4e-3,         # VGS=10V, ID=50A, Table 4
    rds_on_25_max=1.6e-3,
    # Diagram 9 "max" curve, RDS(on) vs Tj at VGS=10V (graph)
    rds_on_max_curve={25: 1.6e-3, 50: 1.75e-3, 75: 1.92e-3, 100: 2.15e-3,
                      125: 2.40e-3, 150: 2.70e-3, 175: 3.05e-3},
    rg_int_typ=1.9,               # ohm, Table 4
    ciss_typ=5.2e-9,              # VDS=30V, Table 5
    qg_typ=71e-9, qg_max=95e-9,   # 0..10V, Table 6
    qgs_typ=22e-9, qg_th_typ=14e-9, qgd_typ=13e-9, qgd_max=20e-9,
    v_plateau_typ=4.3,
    qoss_typ=81e-9, qoss_max=102e-9,   # VDD=30V
    vsd_typ=0.9, vsd_max=1.2,          # IF=50A, Tj=25C, Table 7
    vsd_hot_at_15A=1.1,                # Diagram 12, "25 degC max" curve at ~15 A (graph); conservative
    qrr_typ=78e-9, qrr_max=156e-9,     # VR=30V, IF=50A, 100A/us
    rth_jc_max=0.9,                    # K/W, bottom, Table 3
    tj_max=175.0,
    lcsc="C454269",
)

# --------------------------------------------------------------------------
# TI CSD18540Q5B, SLPS488B, revised April 2017 (approved alternate)
# https://www.ti.com/lit/ds/symlink/csd18540q5b.pdf
# --------------------------------------------------------------------------
_csd_norm = {25: 1.00, 75: 1.28, 100: 1.42, 125: 1.60, 150: 1.80, 175: 2.02}  # Fig. 8, VGS=10V (graph)
CSD18540Q5B = dict(
    name="TI CSD18540Q5B",
    vds_max=60.0,
    vgs_max=20.0,
    rds_on_25_typ=1.8e-3,         # VGS=10V, ID=28A, Sec. 5.1
    rds_on_25_max=2.2e-3,
    rds_on_max_curve={t: 2.2e-3 * k for t, k in _csd_norm.items()},  # max at 25C x typical normalisation
    rg_int_typ=0.8,
    ciss_typ=3.25e-9,
    qg_typ=41e-9, qg_max=53e-9,
    qgs_typ=8.8e-9, qg_th_typ=6.3e-9, qgd_typ=6.7e-9, qgd_max=6.7e-9 * 1.5,  # no max given for Qgd: +50 % assumed
    v_plateau_typ=None,
    qoss_typ=83e-9, qoss_max=83e-9 * 1.25,  # no max given: +25 % assumed
    vsd_typ=0.8, vsd_max=1.0,     # ISD=28A
    vsd_hot_at_15A=1.0,
    qrr_typ=145e-9, qrr_max=145e-9 * 1.5,   # VDS=30V, IF=28A, 300A/us; no max given: +50 % assumed
    rth_jc_max=0.8,
    tj_max=175.0,                 # Absolute maximum ratings table
    lcsc=None,
)

# --------------------------------------------------------------------------
# TI DRV8320H, SLVSDJ3D, revised March 2022 (hardware-interface variant)
# https://www.ti.com/lit/ds/symlink/drv8320.pdf
# --------------------------------------------------------------------------
DRV8320H = dict(
    vm_abs_max=65.0,              # Sec. 7.1
    vm_op=(6.0, 60.0),            # Sec. 7.3
    vgsh=(8.4, 11.0, 12.5),       # VVM=13V, IVCP=0..25mA, Sec. 7.5 (min, typ, max)
    vgsl=(9.0, 11.0, 12.0),       # VVM=12V, IVGLS=0..25mA
    i_vcp_avg_max=25e-3,          # charge-pump average output, Sec. 8.3.1.3
    i_gate_avg_max=25e-3,         # IGATE_HS / IGATE_LS, Sec. 7.3
    ivm_max=14e-3,                # VVM=24V, ENABLE high, inputs low, Sec. 7.5
    t_dead_hw=100e-9,             # H/W device fixed dead time
    t_drive_hw=4e-6,              # H/W device fixed tDRIVE
    # IDRIVE pin (7-level) -> (source, sink) in A, Sec. 7.5
    idrive_levels={
        "tied AGND": (0.010, 0.020), "18k to AGND": (0.030, 0.060),
        "75k to AGND": (0.060, 0.120), "Hi-Z": (0.120, 0.240),
        "75k to DVDD": (0.260, 0.520), "18k to DVDD": (0.570, 1.140),
        "tied DVDD": (1.000, 2.000)},
    # VDS pin (7-level) -> VDS overcurrent trip voltage (typical only; no min/max given)
    vds_levels={"tied AGND": 0.06, "18k to AGND": 0.13, "75k to AGND": 0.26,
                "Hi-Z": 0.60, "75k to DVDD": 1.13, "18k to DVDD": 1.88,
                "tied DVDD": None},
    t_ocp_deg_hw=4e-6,            # fixed deglitch, H/W device
    t_retry_hw=4e-3,              # VDS OCP automatic retry, H/W device
    sh_transient_min=-7.0,        # SHx, 200 ns transient, Sec. 7.1
    sh_continuous_min=-5.0,
    rth_ja=32.9,                  # RTV WQFN-32, Sec. 7.4
    vih_min=1.5, vil_max=0.8,     # logic inputs
)

# --------------------------------------------------------------------------
# TI INA240, SBOS662C, revised December 2021
# https://www.ti.com/lit/ds/symlink/ina240.pdf
# --------------------------------------------------------------------------
INA240 = dict(
    vcm=(-4.0, 80.0),             # operating common-mode range
    vcm_abs=(-6.0, 90.0),         # absolute maximum, Sec. 7.1
    gains={"A1": 20, "A2": 50, "A3": 100, "A4": 200},
    vos_max=25e-6,                # input-referred, 25 degC
    vos_drift_max=250e-9,         # V/degC
    gain_err_max=0.002,           # +/-0.20 %, GND+50mV <= VOUT <= VS-200mV
    gain_drift_max=2.5e-6,        # 1/degC
    ref_div_err_max=0.001,        # 0.1 % of the reference midpoint
    swing_hi_max=0.200,           # VS - 0.2 V worst case
    swing_lo_max=0.010,           # GND + 10 mV worst case
    linear_lo=0.050,              # gain error specified from GND + 50 mV
    bw=400e3,
    t_settle=9.6e-6,              # to 0.5 %, A1
    slew=2e6,                     # V/s
    vs=(2.7, 5.5),
    iq_max=2.6e-3,
)

# --------------------------------------------------------------------------
# Panasonic EEHZS1J101P (ZS series), catalogue page dated 21-Apr-20
# https://www.farnell.com/datasheets/2976785.pdf
# --------------------------------------------------------------------------
EEHZS1J101P = dict(
    c=100e-6, c_tol=0.20, v_rated=63.0,
    i_ripple_100k_125C=3.0,       # A RMS, 100 kHz, +125 degC
    f_corr={20e3: 0.80, 40e3: 0.85, 50e3: 0.90, 100e3: 1.0},  # 100 uF <= C < 150 uF row
    esr_100k_20C=19e-3,           # ohm, 100 kHz, +20 degC
    size="10 x 12.5 mm (12.8 mm seated)",
    lcsc="C571247",
)

# --------------------------------------------------------------------------
# STMicroelectronics STM32G431xB, DS12589 Rev 6
# https://www.st.com/resource/en/datasheet/stm32g431rb.pdf
# --------------------------------------------------------------------------
STM32G431 = dict(
    adc_bits=12,
    vdda=3.3,                     # design value; VREF+ tied to VDDA
)
