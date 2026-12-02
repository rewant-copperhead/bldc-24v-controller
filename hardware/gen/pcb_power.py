"""High-current copper: planes, power zones, switch-node strips, via arrays and motor-phase tracks.

Run after pcb_setup.py and pcb_place.py:  /usr/bin/python3 hardware/gen/pcb_power.py
Layer plan: L1 (F.Cu) components and power zones; L2 (In1.Cu) solid GND; L3 (In2.Cu) VBUS under the
power stage, GND elsewhere; L4 (B.Cu) switch-node strips (switch node -> shunt) and GND fill.
Each leg's switch node is a top-layer patch between the high-side source pins and the low-side drain
tab, tied by a via row to a 4.4 mm bottom-layer strip that runs under the high-side MOSFET to a patch
at the shunt. Zones clear other nets automatically; DRC checks the result.
"""
import sys
from pathlib import Path

import pcbnew

MODE = sys.argv[1] if len(sys.argv) > 1 else "--all"   # --no-fills (before autorouting) | --fills (after) | --all

PCB = Path(__file__).resolve().parents[1] / "kicad" / "bldc-24v-controller.kicad_pcb"
X0, Y0, W, H = 100.0, 100.0, 80.0, 75.0
mm, tomm = pcbnew.FromMM, pcbnew.ToMM
b = pcbnew.LoadBoard(str(PCB))
fp = b.FindFootprintByReference
net = lambda n: b.FindNet(n)

# remove anything this script created before (zones, tracks, vias) so it can be re-run
old_tracks = [t for t in b.Tracks()]
old_zones = [z for z in b.Zones()]
for t in old_tracks:
    b.Remove(t)
for z in old_zones:
    b.Remove(z)


def pads(ref, netname):
    return [p for p in fp(ref).Pads() if p.GetNetname() == netname]


def pbox(ref, netname, grow=0.0):
    ps = pads(ref, netname)
    l = min(tomm(p.GetBoundingBox().GetLeft()) for p in ps) - grow
    t = min(tomm(p.GetBoundingBox().GetTop()) for p in ps) - grow
    r = max(tomm(p.GetBoundingBox().GetRight()) for p in ps) + grow
    btm = max(tomm(p.GetBoundingBox().GetBottom()) for p in ps) + grow
    return l, t, r, btm


def zone(netname, layer, pts, prio, solid=True, min_w=0.25):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer)
    z.SetNetCode(net(netname).GetNetCode())
    ol = z.Outline()
    ol.NewOutline()
    for x, y in pts:
        ol.Append(mm(x), mm(y))
    z.SetAssignedPriority(prio)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetMinThickness(mm(min_w))
    z.SetLocalClearance(mm(0.2))
    b.Add(z)
    return z


def rect(l, t, r, btm):
    return [(l, t), (r, t), (r, btm), (l, btm)]


def via(x, y, netname, d=0.8, drill=0.4):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
    v.SetWidth(mm(d))
    v.SetDrill(mm(drill))
    v.SetNetCode(net(netname).GetNetCode())
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    b.Add(v)


def track(pts, netname, width, layer=pcbnew.F_Cu):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1)))
        t.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
        t.SetWidth(mm(width))
        t.SetLayer(layer)
        t.SetNetCode(net(netname).GetNetCode())
        b.Add(t)


def clear_of_other_pads(x, y, netname, r=0.4, gap=0.25):
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname() == netname:
                continue
            bb = p.GetBoundingBox()
            if (tomm(bb.GetLeft()) - gap - r < x < tomm(bb.GetRight()) + gap + r and
                    tomm(bb.GetTop()) - gap - r < y < tomm(bb.GetBottom()) + gap + r):
                return False
    return True


def via_row(x1, x2, y, netname, pitch=1.1):
    n = 0
    x = x1
    while x <= x2 + 1e-6:
        if clear_of_other_pads(x, y, netname):
            via(x, y, netname)
            n += 1
        x += pitch
    return n


board = rect(X0 + 0.3, Y0 + 0.3, X0 + W - 0.3, Y0 + H - 0.3)


def gnd_fills():
    for layer in (pcbnew.In2_Cu, pcbnew.F_Cu, pcbnew.B_Cu):
        zone("GND", layer, board, 0, solid=True)


if MODE == "--strip-fills":
    for z in old_zones:
        fill = z.GetNetname() == "GND" and z.GetAssignedPriority() == 0 and z.GetLayer() != pcbnew.In1_Cu
        if not fill:
            b.Add(z)
    for t in old_tracks:
        b.Add(t)
    b.Save(str(PCB))
    print("removed GND fills; zones", len(list(b.Zones())))
    sys.exit(0)

if MODE == "--fills":
    for z, t in zip(old_zones, [None] * len(old_zones)):
        b.Add(z)                       # keep the power zones made before routing
    for t in old_tracks:
        b.Add(t)                       # and every track and via, including the autorouted ones
    gnd_fills()
    filler = pcbnew.ZONE_FILLER(b)
    filler.Fill(b.Zones())
    b.Save(str(PCB))
    print("added GND fills; zones", len(list(b.Zones())))
    sys.exit(0)

# ---------------- planes (lowest priority)
zone("GND", pcbnew.In1_Cu, board, 0)
if MODE == "--all":
    gnd_fills()
zone("VBUS", pcbnew.In2_Cu, rect(101.0, 107.5, 179.0, 146.5), 1)

# ---------------- input: XT60 + -> ideal-diode source
jl, jt, jr, jb = pbox("J101", "VIN_RAW", 0.4)
ql, qt, qr, qb = pbox("Q101", "VIN_RAW", 0.3)
zone("VIN_RAW", pcbnew.F_Cu, [(jl, jt), (jl, jb), (jr, jb), (jr, qb), (qr, qb), (qr, qt - 0.6), (jl + 2, qt - 0.6)], 2)
dl, dt, dr, db = pbox("Q101", "VBUS", 0.3)
zone("VBUS", pcbnew.F_Cu, rect(dl, dt, dr + 1.6, db), 2)
via_row(dr + 0.6, dr + 0.6, (dt + db) / 2 - 0.9, "VBUS")
via_row(dr + 0.6, dr + 0.6, (dt + db) / 2 + 0.9, "VBUS")

# ---------------- bulk capacitors: via arrays to the VBUS (L3) and GND (L2) planes
for ref in ("C201", "C202", "C203"):
    for n in ("VBUS", "GND"):
        l, t, r, btm = pbox(ref, n, 0.2)
        zone(n, pcbnew.F_Cu, rect(l, t - 1.2, r, btm + 1.2), 2)
        for y in (t - 0.6, btm + 0.6):
            via_row(l + 0.5, r - 0.5, y, n, pitch=1.0)

# ---------------- legs
cols = {}
for ph, hs, ls, rs in (("A", "Q601", "Q602", "RS701"), ("B", "Q603", "Q604", "RS702"), ("C", "Q605", "Q606", "RS703")):
    sh = f"SH{ph}"
    hl, ht, hr, hb = pbox(hs, sh, 0.25)            # HS source pins
    ll, lt, lr, lb = pbox(ls, sh, 0.25)            # LS drain tab
    c = (ll + lr) / 2
    cols[ph] = c
    zone(sh, pcbnew.F_Cu, rect(min(hl, ll), ht, max(hr, lr) - 0.3, lb), 3)
    yv = (hb + lt) / 2
    via_row(min(hl, ll) + 0.5, max(hr, lr) - 0.8, yv, sh)
    sl, st, sr, sb = pbox(rs, sh, 0.2)             # shunt current pad (switch-node side)
    zone(sh, pcbnew.F_Cu, rect(sl, st, sr, sb + 2.0), 3)
    via_row(sl + 0.4, sr - 0.4, sb + 1.2, sh, pitch=1.05)
    zone(sh, pcbnew.B_Cu, rect(c - 2.2, st, c + 2.2, lb), 2)
    # HS drain tab: VBUS zone, vias in the gap to the next leg
    vl, vt, vr, vb = pbox(hs, "VBUS", 0.25)
    zone("VBUS", pcbnew.F_Cu, rect(vl, vt, vr + 3.4, vb), 2)
    for y in (vt + 0.6, (vt + vb) / 2, vb - 0.6):
        via_row(vr + 1.0, vr + 2.6, y, "VBUS", pitch=1.6)
    # LS source pins: GND vias just below
    gl, gt, gr, gb = pbox(ls, "GND", 0.2)
    nt_right = tomm(fp(f"NT6{'ABC'.index(ph) + 1}").GetBoundingBox(False).GetRight())
    via_row(max(gl + 0.4, nt_right + 0.9), gr - 0.4, gb + 0.8, "GND")

# ---------------- DC-link ceramics and other bottom parts on power nets: vias next to pads
for ref in ("C601", "C602", "C603", "C604", "C605", "C606", "C607", "C608", "C609", "C501", "C502", "C103",
            "C101", "C301", "C302"):
    f = fp(ref)
    for p in f.Pads():
        n = p.GetNetname()
        if n not in ("VBUS", "GND", "VIN_RAW"):
            continue
        px, py = tomm(p.GetPosition().x), tomm(p.GetPosition().y)
        for dx, dy in ((0, -1.6), (0, 1.6), (-1.6, 0), (1.6, 0), (-1.2, -1.2), (1.2, 1.2)):
            if clear_of_other_pads(px + dx, py + dy, n):
                via(px + dx, py + dy, n)
                # pad.GetLayer() reports F.Cu even for flipped footprints: use the footprint side
                track([(px, py), (px + dx, py + dy)], n, 0.8, layer=pcbnew.B_Cu if f.IsFlipped() else pcbnew.F_Cu)
                break

# ---------------- brake switch node: terminal -> MOSFET drain -> freewheel diode anode
bl, bt, br, bb = pbox("J201", "BRAKE_SW", 0.4)
ml, mt, mr, mb = pbox("Q201", "BRAKE_SW", 0.3)
al, at, ar, ab = pbox("D201", "BRAKE_SW", 0.3)
zone("BRAKE_SW", pcbnew.F_Cu, [(bl, bt), (mr, bt), (mr, mb), (ar, mb), (ar, ab), (al, ab), (al, bb), (bl, bb)], 2)
kl, kt, kr, kb = pbox("D201", "VBUS", 0.2)
zone("VBUS", pcbnew.F_Cu, rect(kl, kt, kr, kb + 1.4), 2)
via_row(kl + 0.4, kr - 0.4, kb + 0.8, "VBUS", pitch=1.0)
gl, gt, gr, gb = pbox("Q201", "GND", 0.2)
via_row(gr + 0.8, gr + 0.8, gt + 0.6, "GND")
via_row(gr + 0.8, gr + 0.8, gb - 0.4, "GND")

# ---------------- motor phases: shunt -> terminal, 3 mm on the 2 oz top layer
for ph, m, rs in (("A", "U", "RS701"), ("B", "V", "RS702"), ("C", "W", "RS703")):
    sp = pads(rs, f"MOTOR_{m}")[0].GetPosition()
    jp = pads("J601", f"MOTOR_{m}")[0].GetPosition()
    sx, sy, jx, jy = tomm(sp.x), tomm(sp.y), tomm(jp.x), tomm(jp.y)
    if m == "U":
        pts = [(sx, sy), (sx, sy - 3.0), (sx + 3.5, sy - 6.5), (jx, jy)]
    elif m == "V":
        pts = [(sx, sy), (sx, sy - 3.5), (jx, sy - 3.5 - (jx - sx)), (jx, jy)]
    else:
        pts = [(sx, sy), (sx, sy - 3.5), (jx, sy - 3.5 - (sx - jx)), (jx, jy)]
    track(pts, f"MOTOR_{m}", 3.0)

filler = pcbnew.ZONE_FILLER(b)
filler.Fill(b.Zones())
b.Save(str(PCB))
print("zones", len(list(b.Zones())), "tracks+vias", len(list(b.GetTracks())))
