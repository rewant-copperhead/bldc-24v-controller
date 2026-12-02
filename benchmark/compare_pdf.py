"""copperhead vs HeyPCB comparison PDF, KiCad MCP column left blank.

  python3 benchmark/compare_pdf.py   (after fill_forms.py)  ->  benchmark/scorecards/copperhead-vs-heypcb.pdf

Pages: side-by-side summary (BENCHMARK section 6 groups, time, ERC/DRC), then the filled
Appendix B forms for HeyPCB and copperhead (with their notes pages).
"""
import io
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, TextStringObject
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

sys.path.insert(0, str(Path(__file__).parent))
import scorecard as sc  # noqa: E402

D = Path(__file__).parent / "scorecards"
pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
CELL = ParagraphStyle("c", fontName="DV", fontSize=7.2, leading=8.6)
HEAD = ParagraphStyle("h", fontName="DVB", fontSize=7.6, leading=9)
H1 = ParagraphStyle("h1", fontName="DVB", fontSize=15, leading=18)
H2 = ParagraphStyle("h2", fontName="DVB", fontSize=10.5, leading=13, spaceBefore=8, spaceAfter=3)
BODY = ParagraphStyle("b", fontName="DV", fontSize=7.8, leading=10)


def cov(rows, tool):
    p, m, nv, _ = sc.score(rows, tool)
    return f"{p} / {m}" + (f" ({nv} not verifiable)" if nv else "")


def table(head, rows, widths):
    data = [[Paragraph(h, HEAD) for h in head]] + [[Paragraph(str(c), CELL) for c in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#999999")),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e4e4e4")),
                           ("BACKGROUND", (3, 1), (3, -1), colors.HexColor("#f6f6f6")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


def cover():
    a_rows = [(k, n, {t: sc.A[t][k] for t in sc.TOOLS}) for k, n in sc.A_IDS]
    W = [150, 250, 250, 110]
    hd = ["", "copperhead (F = rev-b)", "HeyPCB (U; no F)", "KiCad MCP"]
    s = [Paragraph("Benchmark: copperhead vs HeyPCB", H1), Spacer(1, 4),
         Paragraph("Scored with the scorecard of BENCHMARK.pdf (2026-11-30), filled 2026-12-02. The KiCad MCP column is left "
                   "blank on purpose (design still in progress). The filled Appendix B forms follow: HeyPCB first, then copperhead.", BODY),
         Paragraph("<b>Read first.</b> copperhead is graded from BENCHMARK sections 7.1-7.3 and its 12 November status report only "
                   "(no project files), so many rows are Not verifiable rather than failed. HeyPCB cut the scope to a USB-powered "
                   "control board (an option it offered, picked by the operator), so power-stage rows are Not met. HeyPCB was given "
                   "the Appendix A brief, not sections 3.1 + 3.2. HeyPCB was measured with benchmark/measure_kicad.py, a "
                   "re-implementation of the benchmark's measure.py.", BODY)]
    s += [Paragraph("Time taken", H2)]
    s.append(table(hd, [
        ["Total", sc.TIMING["copperhead"]["total"], sc.TIMING["HeyPCB"]["total"], ""],
        ["Stages", "<br/>".join(f"{a}: {b}" for a, b in sc.TIMING["copperhead"]["stages"]),
         "<br/>".join(f"{a}: {b}" for a, b in sc.TIMING["HeyPCB"]["stages"]), ""],
    ], W))
    s += [Paragraph("ERC and DRC issues", H2)]
    s.append(table(hd, [[r[0], r[1], r[2], ""] for r in sc.CHECKS], W))
    s += [Paragraph("Gates (section 6)", H2)]
    s.append(table(hd, [
        ["D1 native KiCad project", "Yes", "Yes", ""], ["M6 ERC errors = 0", "Yes (0)", "Yes (0)", ""],
        ["M9 DRC errors = 0 or waived", "Yes: 4 inside the J6 footprint, waived in rev-b README", "Yes (0)", ""],
        ["M10 unrouted = 0", "Yes", "Yes", ""], ["M13 JLCPCB rule violations = 0", "Yes (0)", "Not measured", ""],
        ["D5 part number on every fitted line", "Yes", "Yes", ""], ["M15 four copper layers", "Yes", "Yes", ""],
        ["No N finding", "No: N2 (simulation cited, no file), N4 (README reports no parity findings; 31 measured)",
         "No: N8 x 2 (UART J4 and PWM J5 wired straight to MCU pins: back-powering path)", ""]], W))
    s += [Paragraph("Coverage: points out of the maximum", H2)]
    s.append(table(hd, [
        ["Q requirements (of 112)", cov(sc.Q, "copperhead"), cov(sc.Q, "HeyPCB"), ""],
        ["D deliverables (of 36)", cov(sc.D, "copperhead"), cov(sc.D, "HeyPCB"), ""],
        ["A calculations (of 40)", cov(a_rows, "copperhead"), cov(a_rows, "HeyPCB"), ""],
        ["S simulations (of 24)", "0 / 24 (no simulation file)", "0 / 24", ""],
        ["T test plan (of 28); T8", "Not verifiable (bring-up guide not provided)", "0 / 28; T8 Not met", ""]], W))
    s += [Paragraph("Size and copper (measured)", H2)]
    s.append(table(hd, [[r[0], r[1], r[2], ""] for r in sc.MEAS], W))
    s += [Paragraph("Design choices (not graded)", H2)]
    P = [("MCU", "STM32G431RBT6 LQFP-64", "STM32G431CBT6 LQFP-48"), ("Gate driver / MOSFETs", "DRV8320H; 6 x BSC016N06NS", "none"),
         ("Current sense", "3 x 2 mOhm + INA240A1", "none"), ("Power input", "XT60, LM74700 + MOSFET, SMCJ33A, external fuse", "USB-C only"),
         ("5 V / 3.3 V", "LM5164 buck / LD1117S33, TPS2116 mux", "AP2112K-3.3 from USB VBUS"),
         ("Protection", "9 x TLV7041 comparators into driver enable and TIM1 break", "TIM1_BKIN to a header, pull-up only"),
         ("Brake chopper", "BSC016N06NS + UCC27511A", "none"), ("CAN", "TJA1051T/3, DIP split termination, NUP2105L ESD", "TCAN3413, jumper 120R, no ESD"),
         ("USB", "GCT USB4105, 5.1k CC, USBLC6", "HRO TYPE-C-31-M-12, 5.1k CC, USBLC6"),
         ("Board", "80 x 75 mm, 4 layers, 2 / 1 oz, 266 parts", "70 x 60 mm, 4 layers, 1 / 0.5 oz, 29 footprints, no mounting holes")]
    s.append(table(hd, [[a, b, c, ""] for a, b, c in P], W))
    buf = io.BytesIO()
    SimpleDocTemplate(buf, pagesize=landscape(A4), leftMargin=36, rightMargin=36, topMargin=32, bottomMargin=32,
                      title="Benchmark: copperhead vs HeyPCB").build(s)
    buf.seek(0)
    return PdfReader(buf)


def main():
    w = PdfWriter()
    for p in cover().pages:
        w.add_page(p)
    for name in ("heypcb", "copperhead"):
        # Both forms use the same field names; prefix them so viewers keep the two copies apart.
        r = PdfWriter(clone_from=str(D / f"{name}.pdf"))
        for fld in r._root_object["/AcroForm"]["/Fields"]:
            fld = fld.get_object()
            fld[NameObject("/T")] = TextStringObject(f"{name}.{fld['/T']}")
        buf = io.BytesIO()
        r.write(buf)
        buf.seek(0)
        w.append(PdfReader(buf), import_outline=False)
    w.add_metadata({"/Title": "Benchmark: copperhead vs HeyPCB (2026-12-02)"})
    out = D / "copperhead-vs-heypcb.pdf"
    with open(out, "wb") as f:
        w.write(f)
    print(out, len(w.pages), "pages")


if __name__ == "__main__":
    main()
