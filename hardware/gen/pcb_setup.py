"""Board setup: 4 layers, 1.6 mm, 2 oz outer copper, 80 x 75 mm outline, design rules, net classes.

Run with the Python that has KiCad's pcbnew module:  /usr/bin/python3 hardware/gen/pcb_setup.py
Board origin (top-left corner) is at (100, 100) mm in KiCad coordinates.
Rules follow JLCPCB's standard 4-layer capabilities with margin: 0.15 mm track/space, 0.3 mm via
drill / 0.6 mm pad, 0.5 mm copper-to-edge.
"""
from pathlib import Path

import pcbnew

PCB = Path(__file__).resolve().parents[1] / "kicad" / "bldc-24v-controller.kicad_pcb"
X0, Y0, W, H = 100.0, 100.0, 80.0, 75.0
mm = pcbnew.FromMM

b = pcbnew.LoadBoard(str(PCB))
b.SetCopperLayerCount(4)
ds = b.GetDesignSettings()
ds.SetBoardThickness(mm(1.6))
ds.m_TrackMinWidth = mm(0.15)
ds.m_MinClearance = mm(0.15)
ds.m_ViasMinSize = mm(0.6)
ds.m_MinThroughDrill = mm(0.2)   # JLCPCB 4-layer minimum; footprint thermal vias use 0.2 mm
ds.m_CopperEdgeClearance = mm(0.5)
ds.m_HoleClearance = mm(0.25)
ds.m_HoleToHoleMin = mm(0.5)

# Net classes: power current paths, motor phases, signals
nc_settings = ds.m_NetSettings
default = nc_settings.GetDefaultNetclass()
default.SetClearance(mm(0.15)); default.SetTrackWidth(mm(0.2)); default.SetViaDrill(mm(0.3)); default.SetViaDiameter(mm(0.6))


def netclass(name, clearance, width, via_d, via_drill, nets):
    nc = pcbnew.NETCLASS(name)
    nc.SetClearance(mm(clearance)); nc.SetTrackWidth(mm(width))
    nc.SetViaDiameter(mm(via_d)); nc.SetViaDrill(mm(via_drill))
    nc_settings.SetNetclass(name, nc)
    for n in nets:
        nc_settings.SetNetclassPatternAssignment(n, name)


# High-current copper for these nets is drawn as zones by pcb_power.py; the class only sets the width the
# autorouter uses for the remaining small connections (e.g. into SOT-23 and QFN pins).
netclass("Power", 0.2, 3.0, 0.8, 0.4, ["MOTOR_U", "MOTOR_V", "MOTOR_W"])
netclass("Gate", 0.15, 0.3, 0.6, 0.3, ["SHA", "SHB", "SHC", "GHA", "GHB", "GHC", "GLA", "GLB", "GLC", "G_HA", "G_HB", "G_HC",
                                       "G_LA", "G_LB", "G_LC", "BRAKE_G", "BRAKE_OUTH", "BRAKE_OUTL",
                                       "SLA", "SLB", "SLC", "IDEAL_GATE"])
netclass("Rail", 0.15, 0.3, 0.6, 0.3, ["VIN_RAW", "VBUS", "BRAKE_SW", "+5V", "+5V_BUCK", "+3V3", "+3.3VA", "USB_VBUS", "BUCK_SW", "HALL_5V",
                                       "ENC_3V3"])

# Outline
for d in [d for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]:
    b.Remove(d)
r = pcbnew.PCB_SHAPE(b)
r.SetShape(pcbnew.SHAPE_T_RECT)
r.SetStart(pcbnew.VECTOR2I(mm(X0), mm(Y0)))
r.SetEnd(pcbnew.VECTOR2I(mm(X0 + W), mm(Y0 + H)))
r.SetLayer(pcbnew.Edge_Cuts)
r.SetWidth(mm(0.1))
b.Add(r)
b.GetDesignSettings().SetAuxOrigin(pcbnew.VECTOR2I(mm(X0), mm(Y0 + H)))

# Mounting holes 3.5 mm in from each corner
for ref, (x, y) in {"H101": (X0 + 3.5, Y0 + 3.5), "H102": (X0 + W - 3.5, Y0 + 3.5),
                    "H103": (X0 + 3.5, Y0 + H - 3.5), "H104": (X0 + W - 3.5, Y0 + H - 3.5)}.items():
    b.FindFootprintByReference(ref).SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))

b.Save(str(PCB))
print("copper layers", b.GetCopperLayerCount(), "| outline", W, "x", H)
