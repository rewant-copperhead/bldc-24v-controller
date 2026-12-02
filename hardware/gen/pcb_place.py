"""Placement for the 80 x 75 mm board (origin 100,100).

Major parts at explicit positions (power connectors on the top edge, signal connectors on the bottom
edge, power stage upper right, MCU in the middle away from the switch nodes). Edge connectors are
rotated so their mating side faces out of the board. Small passives go on the bottom side next to the
part they connect to, packed by a simple spiral search with courtyard checks.
Run:  /usr/bin/python3 hardware/gen/pcb_place.py
"""
import math
from pathlib import Path

import pcbnew

PCB = Path(__file__).resolve().parents[1] / "kicad" / "bldc-24v-controller.kicad_pcb"
X0, Y0, W, H = 100.0, 100.0, 80.0, 75.0
mm, tomm = pcbnew.FromMM, pcbnew.ToMM
b = pcbnew.LoadBoard(str(PCB))
fps = {f.GetReference(): f for f in b.GetFootprints()}


def bbox(f):
    c = f.GetCourtyard(pcbnew.F_CrtYd if not f.IsFlipped() else pcbnew.B_CrtYd)
    bb = c.BBox() if c.OutlineCount() else f.GetBoundingBox(False)
    return tomm(bb.GetLeft()), tomm(bb.GetTop()), tomm(bb.GetRight()), tomm(bb.GetBottom())


def move_bbox(f, cx=None, cy=None, left=None, right=None, top=None, bottom=None):
    l, t, r, btm = bbox(f)
    p = f.GetPosition()
    dx = dy = 0.0
    if cx is not None: dx = cx - (l + r) / 2
    if left is not None: dx = left - l
    if right is not None: dx = right - r
    if cy is not None: dy = cy - (t + btm) / 2
    if top is not None: dy = top - t
    if bottom is not None: dy = bottom - btm
    f.SetPosition(pcbnew.VECTOR2I(p.x + mm(dx), p.y + mm(dy)))


def face(f, direction):
    """Rotate so the body (mating side) lies toward direction ('up' or 'down') from the pads."""
    best = None
    for rot in (0, 90, 180, 270):
        f.SetOrientationDegrees(rot)
        pads = [pd.GetPosition() for pd in f.Pads()]
        px = sum(tomm(p.x) for p in pads) / len(pads)
        py = sum(tomm(p.y) for p in pads) / len(pads)
        l, t, r, btm = bbox(f)
        vx, vy = (l + r) / 2 - px, (t + btm) / 2 - py
        score = -vy if direction == "up" else vy
        score -= abs(vx) * 0.5
        if best is None or score > best[0]:
            best = (score, rot)
    f.SetOrientationDegrees(best[1])


def put(ref, x, y, rot=0, bottom=False):
    f = fps[ref]
    if bottom != f.IsFlipped():
        f.Flip(f.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
    f.SetOrientationDegrees(rot)
    move_bbox(f, cx=x, cy=y)


# ---------------- edge connectors
for ref in ("J101", "J201", "J601"):
    face(fps[ref], "up")
move_bbox(fps["J101"], left=107.5, top=Y0 - 1.0)
move_bbox(fps["J201"], left=bbox(fps["J101"])[2] + 1.0, top=Y0 - 1.0)
move_bbox(fps["J601"], right=X0 + W - 7.5, top=Y0 - 1.0)
x = 107.5
for ref in ("J802", "J801", "J901", "J904", "J903"):
    face(fps[ref], "down")
    move_bbox(fps[ref], left=x, bottom=Y0 + H + 1.0)
    x = bbox(fps[ref])[2] + 0.8

# ---------------- power stage: three legs, columns under the motor terminal
cols = {"A": 149.5, "B": 160.5, "C": 171.5}
legs = {"A": ("Q601", "Q602", "RS701", "U701"), "B": ("Q603", "Q604", "RS702", "U702"),
        "C": ("Q605", "Q606", "RS703", "U703")}
for ph, (hs, ls, rs, ina) in legs.items():
    c = cols[ph]
    put(hs, c, 128.0, rot=90)      # drain tab up (VBUS), source/gate pins down
    put(ls, c, 137.5, rot=90)      # drain tab up (switch node), source/gate pins down
    put(rs, c, 117.0, rot=90)      # current flows vertically to the terminal
    put(ina, c - 5.2, 117.0, rot=90)
put("U501", 158.0, 148.0)          # DRV8320H below the legs
put("Q101", 133.0, 113.5, rot=0)   # ideal-diode MOSFET between XT60 and bulk
put("U101", 139.0, 115.8)
put("Q201", 145.8, 105.5, rot=180)   # drain tab faces the brake terminal
put("D201", 142.5, 111.0, rot=180)   # anode (BRAKE_SW) under the drain tab
for i, ref in enumerate(("C201", "C202", "C203")):
    put(ref, 108.5 + i * 13.8, 128.0)
# auxiliary power, MCU, comms
put("U301", 109.5, 142.0); put("L301", 119.5, 142.0)
put("U302", 128.0, 140.5); put("U303", 134.0, 140.5)
put("U401", 132.0, 152.5, rot=0)
put("Y401", 122.5, 150.5, rot=90)
put("J905", 147.0, 152.0)
put("U902", 166.0, 158.0)
put("J902", 175.5, 152.5)
put("U201", 140.0, 109.0, bottom=True)
for ref, conn in (("U801", "J801"), ("U802", "J802"), ("U901", "J901")):   # ESD arrays just inside their connectors
    l, t, r, btm = bbox(fps[conn])
    put(ref, (l + r) / 2, t - 3.5)

# ---------------- bridge-area passives at explicit positions (between legs; ceramics under each leg)
explicit = set()
for k, ph in enumerate("ABC"):
    c = cols[ph]
    g_h, g_l, pd_h, pd_l = (f"R6{4 * k + i:02d}" for i in (1, 2, 3, 4))
    for ref, y in ((g_h, 131.2), (pd_h, 133.7), (g_l, 139.0), (pd_l, 142.3)):
        put(ref, c + 5.5, y, rot=90)
        explicit.add(ref)
    for j, (x, y) in enumerate(((c + 4.4, 122.9), (c + 4.4, 126.5), (c + 4.4, 129.8))):
        ref = f"C6{3 * k + j + 1:02d}"
        put(ref, x, y, rot=0, bottom=True)
        explicit.add(ref)
    put(f"NT6{k + 1}", c - 2.6, 142.4, rot=0)
    explicit.add(f"NT6{k + 1}")
# bottom-layer switch-node strips (switch node -> shunt) are kept free of parts
STRIPS = [(cols[p] - 2.2, 116.0, cols[p] + 2.2, 136.0) for p in "ABC"]

# ---------------- bottom-side passives packed next to their part
major = {r for r in fps if r[0] in "JUQYHL" or r.startswith("RS") or r in ("D101", "D201", "C201", "C202", "C203")}
BIG_TOP = {"D101"}  # SMC TVS goes on the bottom too (passive), under the XT60 pins
placed_bottom = []


def overlaps(box, others, gap=0.25):
    l, t, r, btm = box
    for (l2, t2, r2, b2) in others:
        if l < r2 + gap and r > l2 - gap and t < b2 + gap and btm > t2 - gap:
            return True
    return False


def obstacles_bottom():
    obs = list(placed_bottom)
    obs += [bbox(f) for f in b.GetFootprints() if f.IsFlipped() and f.GetReference() in major]
    for f in b.GetFootprints():
        if f.IsFlipped() and f.GetReference() not in [p for p in []]:
            pass
        if any(pd.GetAttribute() == pcbnew.PAD_ATTRIB_PTH or pd.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH
               for pd in f.Pads()):
            obs.append(bbox(f))
    return obs


def anchor_of(f):
    best, score = None, -1
    for pd in f.Pads():
        net = pd.GetNetname()
        if net in ("", "GND", "+3V3", "+5V", "+3.3VA", "VBUS"):
            continue
        for g in b.GetFootprints():
            if g.GetReference() in major and g is not f:
                if any(p2.GetNetname() == net for p2 in g.Pads()):
                    s = 2 if not net.startswith("+") else 1
                    if s > score:
                        best, score = g, s
    if best is None:  # decoupling: nearest major part sharing a rail
        for pd in f.Pads():
            for g in b.GetFootprints():
                if g.GetReference() in major and any(p2.GetNetname() == pd.GetNetname() and pd.GetNetname() != "GND"
                                                     for p2 in g.Pads()):
                    return g
    return best


for d in [d for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]:
    pass
obs = obstacles_bottom() + STRIPS
for r in explicit:
    if fps[r].IsFlipped():
        obs.append(bbox(fps[r]))
passives = sorted([r for r in fps if r not in major and r not in explicit and not r.startswith("H")] + list(BIG_TOP),
                  key=lambda r: (r[0], r))
fails = []
for ref in passives:
    f = fps[ref]
    if not f.IsFlipped():
        f.Flip(f.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
    a = anchor_of(f) if ref != "D101" else fps["J101"]
    if a is None:
        a = fps["U401"]
    l, t, r, btm = bbox(a)
    ax, ay = (l + r) / 2, (t + btm) / 2
    done = False
    for k in range(0, 4000):
        ang = k * 0.5
        rad = 1.0 + 0.12 * k
        cx, cy = ax + rad * math.cos(ang), ay + rad * math.sin(ang)
        for rot in (0, 90):
            f.SetOrientationDegrees(rot)
            move_bbox(f, cx=cx, cy=cy)
            box = bbox(f)
            if box[0] < X0 + 0.6 or box[2] > X0 + W - 0.6 or box[1] < Y0 + 0.6 or box[3] > Y0 + H - 0.6:
                continue
            if overlaps(box, obs) or overlaps(box, placed_bottom):
                continue
            placed_bottom.append(box)
            done = True
            break
        if done:
            break
    if not done:
        fails.append(ref)

# Bottom-side reference designators: keep them on the fab layer only (assembly drawing), not silkscreen
for f in b.GetFootprints():
    if f.IsFlipped():
        f.Reference().SetVisible(False)
b.Save(str(PCB))
print(f"placed {len(passives)} bottom-side parts; failed: {fails}")
