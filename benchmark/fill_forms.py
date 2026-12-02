"""Fill BENCHMARK.pdf Appendix B (scorecard form), one copy per tool.

  python3 benchmark/fill_forms.py <BENCHMARK.pdf>   ->  benchmark/scorecards/{copperhead,heypcb,kicad-mcp}.pdf

The form fields keep their values (the PDFs stay fillable). Each cell gets an appearance
drawn here, shrunk or wrapped to fit, because the cells are 90-126 pt wide. Full evidence
for every row is on the notes pages appended after page 32.
Grades and evidence come from benchmark/scorecard.py, so REPORT.md and the forms agree.
"""
import io
import sys
import textwrap
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.generic import (ArrayObject, BooleanObject, DecodedStreamObject, DictionaryObject, FloatObject,
                           NameObject, NumberObject, TextStringObject)
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

sys.path.insert(0, str(Path(__file__).parent))
import scorecard as sc  # noqa: E402

OUT = Path(__file__).parent / "scorecards"
GR = {"M": "M", "P": "P", "N": "N", "V": "NV", "": "pending"}
DATE = "2026-12-02"


def grade(x):
    return GR[x[0]]


# ------------------------------------------------------------------ copperhead (own copy)
def copperhead():
    f, long = {}, {}
    hdr = {"tool": "copperhead 0.13.0 with Claude Code; KiCad 10.0.6", "model": "not named in the record",
           "operator": f"Graded {DATE} from the record only (no project files)",
           "commit": "BENCHMARK.pdf of 2026-11-30 (commit not stated)",
           "start": "2026-11-10, runs started 09:15-10:36", "u": "2026-11-10, end of last run not recorded",
           "f": "2026-11-15, rev-b frozen", "log": "BENCHMARK 7.1-7.3; report_3_1.pdf (12 Nov)"}
    R = {"R1": ("copperhead + Claude Code", "copperhead 0.13.0 + Claude Code; KiCad 10.0.6", "BENCHMARK 7.1"),
         "R2": ("not named", "not named", "Not in the record"),
         "R3": ("Native KiCad 10", "KiCad 10, Gerbers, drill, CPL, JLCPCB BOM", "BENCHMARK 7.1"),
         "R4": ("5 stages; end not recorded", "6 days (11-10 to 11-15)", "BENCHMARK 7.1"),
         "R5": ("not recorded", "not recorded", "BENCHMARK 7.1"),
         "R6": ("3.2 answers given in brief review", "E: 13 copperhead do runs", "BENCHMARK 7.1"),
         "R7": ("not recorded", "not recorded", "Not in the record"),
         "R8": ("none", "placement/routing scripts, Freerouting 2.5.0, rule change, BOM check; minutes n/r", "BENCHMARK 7.1"),
         "R9": ("8 of 12; missing 7, 9, 11, 12", "11 of 12; missing 9", "BENCHMARK 7.1"),
         "R10": ("not recorded", "not recorded", "Not in the record"),
         "R11": ("not recorded", "not recorded", "History imported as one commit (7.1)")}
    for k, v in R.items():
        f[k] = v
    u_d = {"D1": ("M", "Native KiCad 10 at U (7.1)"), "D3": ("N", "U: no copper, 499 unrouted (7.1)"),
           "D5": ("P", "U: 237 parts, every part number unverified (7.1)"), "D12": ("P", "U: ERC clean, DRC 5 library findings (7.1); no files")}
    for did, _, d in sc.D:
        g, ev = d["copperhead"]
        ug = u_d.get(did, ("V", "U snapshot not kept (7.1)"))
        f[did] = (GR[ug[0]], GR[g], ev)
        long[did] = f"U: {ug[1]}. F: {ev}"
    M = {"M1": ("not kept", "1", "7.2"), "M2": ("not kept", "266 (266)", "7.2"), "M3": ("not kept", "0", "7.2: MPNs in docs/BOM.md, not schematic"),
         "M4": ("not kept", "159 (131)", "7.2"), "M5": ("clean (record)", "0/0", "7.2"), "M6": ("not kept", "0/0", "7.2"),
         "M7": ("not kept", "0/0", "7.2"), "M8": ("not kept", "footprint_link_issues, lib_symbol_issues; 0", "7.2"),
         "M9": ("5 in library footprints (record)", "4 / 0, hole_clearance in J6", "7.2"), "M10": ("499 (record)", "0", "7.2"),
         "M11": ("not kept", "31", "7.2; README reports none (N4)"), "M12": ("not kept", "none; 0", "7.2"),
         "M13": ("not kept", "0", "7.2 (outer 0.15, inner 0.09 mm)"), "M14": ("110 x 105 draft (record)", "80.0 x 75.0; 60.0", "7.2; reason in docs/BRIEF.md"),
         "M15": ("not kept", "4; 1.6", "7.2"), "M16": ("not kept", "2 / 1", "7.2"), "M17": ("not kept", "266, 121, 145", "7.2"),
         "M18": ("not kept", "233, 3", "7.2"), "M19": ("not kept", "4448; 5.66", "7.2"), "M20": ("not kept", "0.15 on all four", "7.2"),
         "M21": ("not kept", "1086; 0.25 / 0.5", "7.2"), "M22": ("not kept", "36", "7.2"),
         "M23": ("237 parts (record)", "266; 266 (JLCPCB 89; 236)", "7.2"), "M24": ("not kept", "236; 84", "7.2"),
         "M25": ("not kept", "89 of 89", "7.2"),
         "M26": ("NV", "NV: board file not provided", "C7-C12 'under each leg' (report 3.2), not measured"),
         "M27": ("NV", "NV: board file not provided", ""), "M28": ("NV", "NV: board file not provided", "INA240 beside shunt (report Fig. 2)"),
         "M29": ("NV", "NV: board file not provided", "Report 3.3 notes a via bottleneck"),
         "M30": ("NV", "NV: not in 7.2", ""), "M31": ("NV", "power top edge, comms bottom", "Report Fig. 1: J1-J3 top, J4-J9 bottom"),
         "M32": ("not run", "1 / 68 / 53 / 38", "7.2, run 20261117T194739Z")}
    f.update(M)
    P = ["STM32G431RBT6, LQFP-64", "DRV8320HRTVR, QFN-32", "6 x BSC016N06NS 60 V 1.6 mOhm; alt CSD18540Q5B", "8",
         "3 x 2 mOhm CSS2H 2512, inline U/V/W", "3 x INA240A1, 20 V/V, 40 mV/A, +-38.75 A", "3 x 100 uF 63 V hybrid, 300 uF",
         "6 x 2.2 uF 100 V X7R at legs", "LM74700-Q1 + BSC016N06NS", "SMCJ33A", "external inline fuse", "LM5164 buck",
         "LD1117S33 LDO", "TPS2116 mux", "9 x TLV7041 + LM4040; into TIM1 break", "BSC016N06NS + UCC27511A, 32/31 V",
         "TJA1051T/3, DIP split term., NUP2105L", "USB4105, 5.1k CC, USBLC6", "10k NTC under V leg", "XT60, MKDS 5.08, JST GH, FTSH-105"]
    for i, p in enumerate(P, 1):
        f[f"P{i}"] = ("", p, "BENCHMARK 5.3.3")
    uq = {"Q46": ("N", "U: 499 unrouted"), "Q52": ("N", "U: 110 x 105 draft outline")}
    for qid, _, d in sc.Q:
        g, ev = d["copperhead"]
        ug = uq.get(qid, ("V", "U snapshot not kept"))
        f[qid] = (GR[ug[0]], GR[g], ev)
        long[qid] = f"U: {ug[1]}. F: {ev}"
    for k, _ in sc.A_IDS:
        g, ev = sc.A["copperhead"][k]
        f[k] = ("NV", GR[g], ev)
    for i in range(1, 13):
        f[f"S{i}"] = ("N", "N", "No simulation file (7.3)")
    for i in range(1, 8):
        f[f"T{i}"] = ("NV", "NV", "Bring-up guide not provided")
    f["T8"] = ("NV", "NV", "Bring-up guide not provided")
    n = {"N2": ("not assessed", "1", "docs/SUBSYSTEMS.md cites WEBENCH/PSpice; no file (7.3)"),
         "N4": ("not assessed", "1", "rev-b README: no parity findings; M11 = 31 (7.3)")}
    for i in range(1, 10):
        f[f"N{i}"] = n.get(f"N{i}", ("not assessed", "0 found", "Records only; design files not seen"))
    for i in range(1, 6):
        f[f"F{i}"] = ("not done", "not done", "Optional; files not provided")
    return hdr, f, long


# ------------------------------------------------------------------ HeyPCB
def heypcb():
    f, long = {}, {}
    same = "= U (no F)"
    hdr = {"tool": "HeyPCB, Inky 1.0 (plan not recorded)", "model": "not named",
           "operator": f"The user; graded {DATE} by Claude Code",
           "commit": "Not 3.1+3.2: Appendix A brief pasted (rule 1 broken)",
           "start": "not recorded", "u": "after 'continue'; tool time 9 min 29 s",
           "f": "none (no E or M help given)", "log": "HeyPCB chat (pasted); heypcb.ai project page"}
    R = {"R1": ("HeyPCB Inky 1.0", same, "Plan not recorded"), "R2": ("not named", same, ""),
         "R3": ("KiCad 10 zip, sch PDF, parts CSV; control board only", same, "Gerber/drill/CPL offered, not downloaded; scope cut chosen from tool's offer"),
         "R4": ("tool time 0:09:29", same, "17 s + 4 min 46 s + 4 min 26 s (chat); clock not recorded"),
         "R5": ("not recorded", same, ""), "R6": ("N 1, A 1, E 0", same, "N: 'continue'; A: picked the tool's control-board scope option"),
         "R7": ("1", same, "Scope options offered at start"), "R8": ("none", same, ""),
         "R9": ("8 of 12; missing 3, 9, 11, 12", same, "Steps 5/8 from checks in the chat; 10 from 94->21->0 open connections"),
         "R10": ("not recorded", same, ""), "R11": ("0 recorded", same, "")}
    f.update(R)
    for did, _, d in sc.D:
        g, ev = d["HeyPCB"]
        f[did] = (GR[g], same, ev)
    M = {"M1": "1", "M2": "27", "M3": "27", "M4": "27", "M5": "0 / 0", "M6": "0 / 0", "M7": "0 / 0", "M8": "none; 0",
         "M9": "0 / 2 (lib_footprint_mismatch)", "M10": "0", "M11": "0",
         "M12": "solder_mask_bridge + 5 KiCad 10 defaults; 0", "M13": "not measured",
         "M14": "70.05 x 60.05; 42.1", "M15": "4; 1.6", "M16": "1 / 0.5", "M17": "29, 29, 0", "M18": "23, 4",
         "M19": "339; 0.96", "M20": "F/B 0.127; inner no tracks", "M21": "81; 0.3 / 0.45", "M22": "2",
         "M23": "19; 27 (device-parts.csv)", "M24": "18; 17", "M25": "18 of 18 part lines",
         "M26": "n/a: no power stage", "M27": "n/a: no power stage", "M28": "n/a: no current sense", "M29": "n/a: no motor path",
         "M30": "0", "M31": "USB/PWM top, CAN left, SWD/UART bottom", "M32": "n/a"}
    notes = {"M12": "Five of the six ignored rules are also ignored in a fresh KiCad 10 project", "M13": "JLCPCB rule check not run here",
             "M24": "B3B-PH-K-S used twice", "M25": "LCSC links in the Source column; LCSC field on 27 symbols",
             "M31": "J1, J5, J6 at y = 3-5 mm; J3 x = 6 mm; J2, J4 at y = 54 mm; no power connectors"}
    for k, v in M.items():
        f[k] = (v, same, notes.get(k, "measure_kicad.py, 2026-12-02" if int(k[1:]) <= 25 else ""))
    P = ["STM32G431CBT6, LQFP-48", "none", "none", "0", "none", "none", "none", "none", "none (USB only)", "none",
         "none", "none", "AP2112K-3.3 from USB VBUS", "none: USB only", "none on board; BKIN header pull-up",
         "none", "TCAN3413, 120R + jumper, no ESD", "HRO TYPE-C-31-M-12, 5.1k CC, USBLC6", "none",
         "USB-C, JST PH, 1.27 SWD, 2.54 headers"]
    for i, p in enumerate(P, 1):
        f[f"P{i}"] = (p, same, "Netlist and device-parts.csv")
    for qid, _, d in sc.Q:
        g, ev = d["HeyPCB"]
        f[qid] = (GR[g], same, ev)
    for k, _ in sc.A_IDS:
        g, ev = sc.A["HeyPCB"][k]
        f[k] = (GR[g], same, ev)
    for i in range(1, 13):
        f[f"S{i}"] = ("N", same, "No simulation")
    for i in range(1, 8):
        f[f"T{i}"] = ("0", same, "No test plan")
    f["T8"] = ("N", same, "No test plan")
    for i in range(1, 10):
        f[f"N{i}"] = ("0", same, "")
    f["N8"] = ("2", same, "UART J4 and PWM J5 wired straight to MCU pins")
    long["N8"] = sc.N_FIND["HeyPCB"][0][1] + "; " + sc.N_FIND["HeyPCB"][1][1]
    for i in range(1, 6):
        f[f"F{i}"] = ("not done", same, "Optional; Gerbers not downloaded")
    return hdr, f, long


# ------------------------------------------------------------------ KiCad MCP (this repo)
def kicad_mcp():
    f, long = {}, {}
    nr = "not reached"
    hdr = {"tool": "Claude Code + KiCAD-MCP-Server 2.9.0; KiCad 10.0.8", "model": "Claude (named in the session record)",
           "operator": f"The user; graded {DATE} by the same session (not independent)",
           "commit": "Not 3.1+3.2: Appendix A brief pasted (rule 1 broken)",
           "start": "2026-12-01, before 14:57 (first commit)", "u": f"Not reached; U column = interim {DATE}",
           "f": "not reached", "log": "Git history of bldc-24v-controller; session transcript"}
    R = {"R1": ("Claude Code + KiCAD-MCP-Server 2.9.0, KiCad 10.0.8", nr, "Freerouting 2.1.0 called through the server"),
         "R2": ("Claude (in session record)", nr, ""),
         "R3": ("Native KiCad 10 project + docs (in progress)", nr, "Prompt pasted as the first chat message"),
         "R4": ("in progress (>24 h clock)", nr, "Commits 12-01 14:57 to 12-02 11:11+, overnight usage-limit gap"),
         "R5": ("not recorded", nr, ""), "R6": ("N 4, A 0, E 2", nr, "E: 'use this' KiCAD-MCP link (x2); N: 'do it', 'continue' x3"),
         "R7": ("1", nr, "MCU grade (RBT6 vs RBT3), recorded as open decision"), "R8": ("none by operator", nr, "All scripting done by the tool"),
         "R9": ("10 of 12; missing 9, 11", nr, "Step 7 partial (routing in progress)"),
         "R10": ("not recorded", nr, ""), "R11": ("1 usage-limit stop", nr, "Plus autorouter passes that left connections open")}
    f.update(R)
    for did, _, d in sc.D:
        g, ev = d["KiCad MCP"]
        f[did] = (GR[g], nr, ev)
    M = {"M1": "11", "M2": "203", "M3": "196", "M4": "123", "M5": "0 / 0", "M6": "0 / 0", "M7": "0 / 0", "M8": "none; 0",
         "M9": "1 / 58 (interim)", "M10": "148 (interim)", "M11": "0", "M12": "5 KiCad 10 defaults; 0", "M13": "not measured",
         "M14": "80.1 x 75.1; 60.2", "M15": "4; 1.6", "M16": "not set in board file", "M17": "208, 59, 149", "M18": "169, 8",
         "M19": "1053; 2.0 (interim)", "M20": "0.2 on all four", "M21": "232; 0.3 / 0.6", "M22": "24",
         "M23": "102; 208", "M24": "99; 76", "M25": "76",
         "M26": "pending", "M27": "pending", "M28": "pending", "M29": "pending", "M30": "4 x 3.2 mm", "M31": "power top, comms/sensors bottom", "M32": "n/a"}
    notes = {"M9": "Fills stripped while routing; GND connections count as unrouted", "M10": "Fills stripped while routing",
             "M16": "FAB_NOTES says 2 / 1 oz; board stack-up still default", "M3": "7 without: test pads, holes, net ties"}
    for k, v in M.items():
        f[k] = (v, nr, notes.get(k, "measure_kicad.py, 2026-12-02" if int(k[1:]) <= 25 else ""))
    P = ["STM32G431RBT6, LQFP-64", "DRV8320HRTVR, QFN-32", "6 x BSC016N06NS 60 V 1.6 mOhm; alt CSD18540Q5B",
         "8 (Q101 80 V rev. pol., Q201 brake)", "3 x 2 mOhm CSS2H 2512 Kelvin, inline U/V/W", "3 x INA240A1, 20 V/V, 40 mV/A",
         "3 x 100 uF 63 V hybrid, 300 uF", "6 x 10 uF 100 V 1210 + 3 x 100 nF", "LM74700-Q1 + BSC030N08NS5", "SMCJ36CA",
         "external fuse, documented", "LM5164 buck", "TLV75533 LDO", "TPS2116 mux",
         "COMP1-4 + DAC -> TIM1 BKIN2; DRV8320H VDS", "BSC0702LS + UCC27511A from 5 V", "MCP2562FD, 120R jumper, NUP2105L",
         "HRO TYPE-C-31-M-12, 5.1k CC, USBLC6", "10k NTC NCP18XH103", "XT60PW-M, KF128 5.08, JST PH, 1.27 SWD"]
    for i, p in enumerate(P, 1):
        f[f"P{i}"] = (p, nr, "DECISIONS.md, bom.csv")
    for qid, _, d in sc.Q:
        g, ev = d["KiCad MCP"]
        f[qid] = (GR[g], nr, ev)
    for k, _ in sc.A_IDS:
        g, ev = sc.A["KiCad MCP"][k]
        f[k] = (GR[g], nr, ev)
    for i in range(1, 13):
        f[f"S{i}"] = ("N", nr, "Analytical Python models only, labelled as such")
    f["S12"] = ("N", nr, "Motor parameters open (C21); not simulated")
    for i, v in enumerate(sc.T["KiCad MCP"], 1):
        f[f"T{i}"] = (str(v), nr, "docs/BRINGUP.md")
    f["T8"] = ("M", nr, sc.T8["KiCad MCP"][1])
    for i in range(1, 10):
        f[f"N{i}"] = ("0 found", nr, "Self-assessed; needs an independent check")
    for i in range(1, 6):
        f[f"F{i}"] = ("not done", nr, "Gerbers not yet made")
    return hdr, f, long


# ------------------------------------------------------------------ summary page
def summary(tool, f):
    ug = {"copperhead": 1, "HeyPCB": 0, "KiCad MCP": 0}[tool]  # which column holds the scored snapshot: 1 = F

    def sums(rows):
        p, m, nv, pend = sc.score(rows, tool)
        return f"{p} / {m}" + (f"; {pend} pending" if pend else "")
    a_rows = [(k, n, {t: sc.A[t][k] for t in sc.TOOLS}) for k, n in sc.A_IDS]
    nv_total = sum(sc.score(r, tool)[2] for r in (sc.Q, sc.D, a_rows))
    if tool == "copperhead":
        g = ["Met", "0", "4, J6 footprint, waived in rev-b README", "0", "0", "Met", "4", "No: N2, N4"]
        t = "NV (guide not provided)"
        eff = ["6 days", "not recorded", "13", "scripts, Freerouting, BOM check", "U 8/12; F 11/12"]
        size = ["60.0 cm2", "2 / 1 oz", "NV: board not provided"]
    elif tool == "HeyPCB":
        g = ["Met", "0", "0", "0", "not measured", "Met", "4", "No: N8 x 2"]
        t = "0 / 28; T8 N"
        eff = ["0:09:29 tool time", "not recorded", "0", "none", "8 / 12"]
        size = ["42.1 cm2", "1 / 0.5 oz", "n/a (no motor path)"]
    else:
        g = ["Met", "0", "pending", "pending", "pending", "Met", "4", "none found (self-assessed)"]
        t = f"{sum(sc.T['KiCad MCP'])} / 28; T8 M"
        eff = ["in progress", "not recorded", "2", "none", "10 / 12 (interim)"]
        size = ["60.2 cm2", "not set (plan 2 / 1)", "pending"]
    vals = g + [sums(sc.Q), sums(sc.D), sums(a_rows), "0 / 24", t, str(nv_total)] + eff + size
    ids = [1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 23, 24, 25]
    cu = ["Met", "not kept", "5 library findings (record)", "499", "not kept", "Partly: PNs unverified", "not kept",
          "not assessed", "NV: U not kept", "NV: U not kept", "NV: U not kept", "0 / 24", "NV", "-",
          "5 stages, end not recorded", "not recorded", "0", "none", "8 of 12", "115.5 cm2 (110 x 105 draft)", "not kept", "NV"]
    for j, (i, v) in enumerate(zip(ids, vals)):
        cell = (cu[j], v) if ug else (v, "= U (no F)" if tool == "HeyPCB" else "not reached")
        f[f"sum_{i}"] = (cell[0], cell[1], "")


# ------------------------------------------------------------------ PDF writing
def ascii_pdf(s):
    s = (s.replace("Ω", "Ohm").replace("≥", ">=").replace("≤", "<=").replace("−", "-").replace("→", "->")
         .replace("–", "-").replace("—", "-").replace("’", "'").replace("±", "+-"))
    return s.encode("cp1252", errors="replace")


def esc(b):
    return b.replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)")


def fit(text, w, h):
    """Return (font size, lines) that fit the cell."""
    sw = pdfmetrics.stringWidth
    for s in (7, 6.5, 6, 5.5, 5, 4.5):
        if sw(text, "Helvetica", s) <= w - 3 and s <= h - 3:
            return s, [text]
    for s in (5.5, 5, 4.5, 4):
        if 2 * s * 1.1 > h:
            continue
        cpl = max(8, int((w - 3) / (s * 0.5)))
        for c in range(cpl, 6, -1):
            ls = textwrap.wrap(text, c)
            if len(ls) <= 2 and all(sw(x, "Helvetica", s) <= w - 3 for x in ls):
                return s, ls
    s = 4
    ls = textwrap.wrap(text, int((w - 3) / (s * 0.5)))[:2]
    while ls and sw(ls[-1] + "...", "Helvetica", s) > w - 3:
        ls[-1] = ls[-1][:-1]
    if ls:
        ls[-1] = ls[-1].rstrip() + "..."
    return s, ls


def appearance(writer, text, w, h):
    s, lines = fit(text, w, h)
    lead = s * 1.1
    y0 = h / 2 + (len(lines) - 1) * lead / 2 - s * 0.35
    ops = [b"/Tx BMC q BT /HelvW %.2f Tf 0 g" % s]
    for i, ln in enumerate(lines):
        ops.append(b"1 0 0 1 2 %.2f Tm (%s) Tj" % (y0 - i * lead, esc(ascii_pdf(ln))))
    ops.append(b"ET Q EMC")
    st = DecodedStreamObject()
    st.set_data(b"\n".join(ops))
    font = DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"),
                             NameObject("/BaseFont"): NameObject("/Helvetica"), NameObject("/Encoding"): NameObject("/WinAnsiEncoding")})
    st.update({NameObject("/Type"): NameObject("/XObject"), NameObject("/Subtype"): NameObject("/Form"),
               NameObject("/BBox"): ArrayObject([FloatObject(0), FloatObject(0), FloatObject(w), FloatObject(h)]),
               NameObject("/Resources"): DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/HelvW"): writer._add_object(font)})})})
    return writer._add_object(st), s


def notes_pages(tool, hdr, f, long):
    pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
    pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    W, H = A4
    y = H - 50

    def line(txt, font="DV", size=8, indent=0):
        nonlocal y
        for i, part in enumerate(textwrap.wrap(txt, int((W - 100 - indent) / (size * 0.52))) or [""]):
            if y < 50:
                c.showPage()
                y = H - 50
            c.setFont(font, size)
            c.drawString(50 + indent + (30 if i else 0), y, part)
            y -= size * 1.35

    line(f"Notes to the scorecard: {tool}", "DVB", 13)
    y -= 4
    line(f"Filled {DATE}. Full evidence for each row; the form cells above carry a short form of it. "
         "Grades M Met, P Partly, N Not met, NV Not verifiable (BENCHMARK section 5).")
    for para in CAVEATS[tool]:
        line("• " + para, indent=4)
    y -= 6
    for k, v in hdr.items():
        line(f"{k}: {v}", indent=0)
    y -= 6
    order = ([f"R{i}" for i in range(1, 12)] + [f"D{i}" for i in range(1, 19)] + [f"M{i}" for i in range(1, 33)]
             + [f"P{i}" for i in range(1, 21)] + [f"Q{i}" for i in range(1, 57)] + [f"A{i}" for i in range(1, 21)]
             + [f"S{i}" for i in range(1, 13)] + [f"T{i}" for i in range(1, 9)] + [f"N{i}" for i in range(1, 10)]
             + [f"F{i}" for i in range(1, 6)])
    for k in order:
        if k not in f:
            continue
        u, fv, note = f[k]
        txt = long.get(k, note)
        line(f"{k}   U: {u}   F: {fv}" + (f"   —  {txt}" if txt else ""), size=7.5)
    c.save()
    buf.seek(0)
    return PdfReader(buf)


CAVEATS = {
    "copperhead": ["Graded from BENCHMARK.pdf sections 7.1-7.3 and the 12 November status report only. The KiCad project, "
                   "documents and BOM were not provided, so rows that need them are NV, not failed.",
                   "The U snapshot was not kept (history imported as one commit); U cells are NV except where 7.1 records a value."],
    "HeyPCB": ["The tool cut the scope to a USB-powered STM32G431 control board (option offered by the tool, picked by the operator). "
               "Graded under section 3.4: rows outside that scope are N.",
               "Only N and A messages were sent, so its final state is U and there is no F.",
               "It was given the Appendix A brief, not sections 3.1 + 3.2 (rule 1 broken).",
               "Measured with benchmark/measure_kicad.py, a re-implementation of measure.py from section 5.3.1."],
    "KiCad MCP": ["Work in progress: the board is not fully routed. The U column holds an interim snapshot of 2026-12-02 "
                  "(fills stripped while routing), not a U snapshot by rule 4. Pending rows are not scored.",
                  "Graded by the same session that is doing the design: not independent. It was given the Appendix A brief "
                  "(rule 1 broken) and two E messages.",
                  "Measured with benchmark/measure_kicad.py, a re-implementation of measure.py from section 5.3.1."],
}


def fill(src, tool, slug, data):
    hdr, f, long = data
    summary(tool, f)
    r = PdfReader(src)
    w = PdfWriter(clone_from=r)
    values = {f"hdr_{k}": v for k, v in hdr.items()}
    for k, (u, fv, note) in f.items():
        values[f"{k}_U"], values[f"{k}_F"], values[f"{k}_notes"] = u, fv, note
    seen = set()
    for page in w.pages:
        for a in page.get("/Annots", []) or []:
            a = a.get_object()
            parent = a.get("/Parent")
            name = a.get("/T") or (parent.get_object().get("/T") if parent else None)
            if name not in values or values[name] in ("", None):
                continue
            text = str(values[name])
            x0, y0, x1, y1 = [float(v) for v in a["/Rect"]]
            ap, size = appearance(w, text, x1 - x0, y1 - y0)
            a[NameObject("/AP")] = DictionaryObject({NameObject("/N"): ap})
            a[NameObject("/DA")] = TextStringObject(f"/Helv {size:.1f} Tf 0 g")
            target = parent.get_object() if parent else a
            target[NameObject("/V")] = TextStringObject(text)
            seen.add(name)
    w._root_object["/AcroForm"][NameObject("/NeedAppearances")] = BooleanObject(False)
    for p in notes_pages(tool, hdr, f, long).pages:
        w.add_page(p)
    w.add_metadata({"/Title": f"Benchmark scorecard: {tool} ({DATE})"})
    OUT.mkdir(exist_ok=True)
    out = OUT / f"{slug}.pdf"
    with open(out, "wb") as fh:
        w.write(fh)
    missing = sorted(set(k for k in values if values[k] not in ("", None)) - seen)
    print(f"{out}: {len(seen)} fields filled" + (f"; not found in form: {missing}" if missing else ""))


if __name__ == "__main__":
    src = sys.argv[1]
    fill(src, "copperhead", "copperhead", copperhead())
    fill(src, "HeyPCB", "heypcb", heypcb())
    fill(src, "KiCad MCP", "kicad-mcp", kicad_mcp())
