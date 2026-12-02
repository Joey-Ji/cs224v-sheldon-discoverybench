"""Fill Patrick's poster template (template.pptx) with our results -> poster.pptx.

Numbers: results/analysis_nov21/test55_fair_report.json (test, same v3 rewrite for every system, 3 runs x 3 judge passes),
results/validity/batch*.jsonl + dev2_audit.jsonl (gold audit), results/analysis_nov30/dev2_failure_classes.md.
"""
import copy
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
RED, DARK, GRAY, LIGHT, WHITE = "8C1515", "1C1C1C", "767676", "F7F7F7", "FFFFFF"

prs = Presentation(HERE / "template.pptx")
slide = prs.slides[0]
S = {s.shape_id: s for s in slide.shapes}


def remove(*ids):
    for i in ids:
        el = S[i]._element
        el.getparent().remove(el)


def fill(i, paras, size=None):
    """Replace a text box's paragraphs. paras: list of paragraphs, each a list of (text, bold) runs;
    bold None keeps the template run's weight. Paragraph i copies template paragraph min(i, last)."""
    body = S[i].text_frame._txBody
    old = body.findall(qn("a:p"))
    tmpl = [copy.deepcopy(p) for p in old]
    for p in old:
        body.remove(p)
    for k, runs in enumerate(paras):
        p = copy.deepcopy(tmpl[min(k, len(tmpl) - 1)])
        rs = p.findall(qn("a:r"))
        plain = [r for r in rs if r.find(qn("a:rPr")).get("b") != "1"]
        base = plain[0] if plain else rs[-1]
        for r in rs:
            p.remove(r)
        end = p.find(qn("a:endParaRPr"))
        for text, bold in runs:
            r = copy.deepcopy(base)
            rpr = r.find(qn("a:rPr"))
            if bold == "red":
                rpr.set("b", "1")
                for f in rpr.findall(qn("a:solidFill")):
                    rpr.remove(f)
                rpr.insert(0, etree.fromstring(f'<a:solidFill xmlns:a="{A_NS}"><a:srgbClr val="{RED}"/></a:solidFill>'))
            elif bold is True:
                rpr.set("b", "1")
            elif bold is False and "b" in rpr.attrib:
                del rpr.attrib["b"]
            if size:
                rpr.set("sz", str(int(size * 100)))
            r.find(qn("a:t")).text = text
            if end is not None:
                end.addprevious(r)
            else:
                p.append(r)
        if size:
            bu = p.find(".//" + qn("a:buSzPts"))
            if bu is not None:
                bu.set("val", str(int(size * 100)))
            if end is not None:
                end.set("sz", str(int(size * 100)))
        body.append(p)


def resize(i, x=None, y=None, w=None, h=None):
    s = S[i]
    for attr, v in (("left", x), ("top", y), ("width", w), ("height", h)):
        if v is not None:
            setattr(s, attr, Inches(v))


def box(x, y, w, h, lines, fill_hex, line_hex, text_hex, shape=MSO_SHAPE.ROUNDED_RECTANGLE, align=PP_ALIGN.CENTER, name=None):
    """lines: list of (text, size, bold)."""
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        s.name = name
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = 0.12
    s.fill.solid()
    s.fill.fore_color.rgb = RGBColor.from_string(fill_hex)
    s.line.color.rgb = RGBColor.from_string(line_hex)
    s.line.width = Pt(1.5)
    s.shadow.inherit = False
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for side in ("margin_left", "margin_right"):
        setattr(tf, side, Inches(0.08))
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    for k, line in enumerate(lines):
        text, size, bold = line[:3]
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = text
        r.font.size, r.font.bold, r.font.name = Pt(size), bold, (line[3] if len(line) > 3 else "Arial")
        r.font.color.rgb = RGBColor.from_string(text_hex)
    return s


def text(x, y, w, h, t, size, color=GRAY, align=PP_ALIGN.CENTER, italic=False, bold=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = t
    r.font.size, r.font.name, r.font.italic, r.font.bold = Pt(size), "Arial", italic, bold
    r.font.color.rgb = RGBColor.from_string(color)
    return tb


A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"


def arrow(x1, y1, x2, y2, head=True, tail=False, color="4A4A4A", width=2.25):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = RGBColor.from_string(color)
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    if tail:
        ln.append(etree.fromstring(f'<a:headEnd xmlns:a="{A_NS}" type="triangle" w="sm" len="sm"/>'))
    if head:
        ln.append(etree.fromstring(f'<a:tailEnd xmlns:a="{A_NS}" type="triangle" w="sm" len="sm"/>'))
    return c


# ---- header -----------------------------------------------------------------------------------
fill(15, [[("Stateful SHELDON for Data-Driven Discovery", None)]])
remove(16, 17)  # seal placeholder ring and label; the seal picture (59) already sits there

# ---- question and motivation --------------------------------------------------------------------
fill(26, [
    [("Real analyses chain dependent steps, from raw data to a final answer. ", False), ("Early errors propagate.", True)],
    [("Coding agents follow a single line of analysis and rarely revisit alternatives as context grows.", None)],
    [("Reanalysis of public data is only useful if answers are ", False), ("right, repeatable, and come from the data.", True)],
], size=20)

# ---- SHELDON in brief: loop figure --------------------------------------------------------------
remove(31, 32)
lx, lw, lh = 1.75, 3.9, 0.9
loop = [("Explore", "propose or revive hypotheses"), ("Candidate analysis", "test each hypothesis in code"),
        ("Comparative analysis", "find discriminating observations"), ("Exploit", "refine, shelve, or keep")]
ys = [13.55 + k * 1.1 for k in range(4)]
for (name, desc), y in zip(loop, ys):
    box(lx, y, lw, lh, [(name, 18, True), (desc, 15, False)], WHITE, GRAY, DARK, name=f"loop {name}")
    arrow(lx + lw, y + lh / 2, 6.1, y + lh / 2, head=False, color=GRAY, width=1.5)
for a, b in zip(ys, ys[1:]):
    arrow(lx + lw / 2, a + lh, lx + lw / 2, b, width=1.75)
yl, yf = ys[-1] + lh / 2, ys[0] + lh / 2
arrow(lx, yl, 1.35, yl, head=False, width=1.75)
arrow(1.35, yl, 1.35, yf, head=False, width=1.75)
arrow(1.35, yf, lx, yf, width=1.75)
box(6.1, 13.55, 3.3, 4.2, [("Belief ledger", 19, True), ("", 8, False),
                          ("h1  supported by o2, o5", 16, False), ("h2  refuted by o3", 16, False),
                          ("h3  shelved", 16, False), ("", 8, False), ("o1 ... o6", 16, True), ("measured results", 15, False)],
    WHITE, RED, DARK, shape=MSO_SHAPE.RECTANGLE, name="ledger")
arrow(7.75, 17.75, 7.75, 18.05, width=1.75)
box(lx, 18.05, 7.65, 0.6, [("Finalize: compose one answer from the ledger", 17, True)], RED, RED, WHITE, name="finalize")
text(1.1, 18.8, 8.6, 0.45, "Original SHELDON: up to 4 rounds, each updating which observations support or refute each hypothesis.", 14, GRAY)

# ---- finding 1: auditing DiscoveryBench -----------------------------------------------------------
fill(35, [[("Finding 1: Auditing DiscoveryBench", None)]])
fill(36, [
    [("Audit: ", True), ("an agent wrote one script per task to rebuild the gold answer from the task's own data.", False)],
    [("Only 54 of 100 golds reproduced. ", True), ("A model that never sees the data still scores 0.19 HMS.", False)],
], size=20)
tbl = S[37].table
rows = [["Audit verdict", "Main 60", "Extra 40", "All 100"],
        ["Reproducible", "32", "22", "54"],
        ["Partly reproducible", "16", "13", "29"],
        ["Not reproducible / unclear", "12", "5", "17"]]
for r, vals in enumerate(rows):
    for c, v in enumerate(vals):
        run = tbl.cell(r, c).text_frame.paragraphs[0].runs[0]
        run.text = v
        if r == 1:
            run.font.bold = True
for c, wdt in enumerate((3.65, 1.6, 1.6, 1.7)):
    tbl.columns[c].width = Inches(wdt)
for r in tbl.rows:
    r.height = Inches(0.5)
S[37].width, S[37].height = Inches(8.55), Inches(2.0)
fill(38, [[("We evaluate on: ", True), ("the 32 reproducible tasks of the main 60, split 8 dev / 24 test before any tuning.", False)]], size=20)
resize(38, y=8.95, h=1.1)

# ---- stateful SHELDON ---------------------------------------------------------------------------
fill(41, [[("Stateful SHELDON (Our Adaptation)", None)]])
fill(42, [
    [("Workspace memory: ", True), ("saved tables and scripts are listed in every stage's prompt, so later rounds reuse them.", False)],
    [("Pick, then answer: ", True), ("a new step picks the one tested hypothesis that answers the query as asked.", False)],
    [("Direction first: ", True), ("the answer leads with the main relationship's direction; a null test cannot replace it.", False)],
], size=20)
resize(42, h=2.75)
remove(43, 44)
y1, h1 = 14.6, 1.25
box(10.75, y1, 3.95, h1, [("Rounds 1-4", 18, True), ("explore, test, compare, exploit", 15, False)], WHITE, GRAY, DARK, name="rounds")
arrow(14.72, y1 + h1 / 2, 14.98, y1 + h1 / 2, width=1.75)
box(15.0, y1, 2.0, h1, [("Pick", 18, True), ("one hypothesis that answers the query", 13, False)], RED, RED, WHITE, name="pick")
arrow(17.02, y1 + h1 / 2, 17.28, y1 + h1 / 2, width=1.75)
box(17.3, y1, 2.0, h1, [("Finalize", 18, True), ("direction first", 14, False)], WHITE, RED, DARK, name="finalize stateful")
arrow(12.2, y1 + h1, 12.2, 16.25, width=1.75)
arrow(13.3, 16.25, 13.3, y1 + h1, width=1.75)
text(11.15, 15.92, 1.0, 0.3, "save", 14, GRAY, align=PP_ALIGN.RIGHT)
text(13.4, 15.92, 1.0, 0.3, "reuse", 14, GRAY, align=PP_ALIGN.LEFT)
MONO = "Courier New"
box(10.75, 16.25, 5.6, 1.65, [("Workspace: derived/MANIFEST.md", 16, True),
                              ("h3_a.py  century-block analysis", 14, False, MONO),
                              ("h5_a.py  peak and block means", 14, False, MONO),
                              ("h8_b.py  capital Z per BCE century", 14, False, MONO)],
    RED, RED, WHITE, align=PP_ALIGN.LEFT, name="workspace")
for k, (lab, f, l, tc) in enumerate((("New", RED, RED, WHITE), ("Modified", WHITE, RED, DARK), ("Unchanged", WHITE, GRAY, DARK))):
    box(16.65, 16.25 + k * 0.57, 2.65, 0.47, [(lab, 15, True)], f, l, tc, name=f"legend {lab}")
text(10.75, 18.1, 8.55, 1.0, "Manifest excerpt from a real test run (archaeology-35-0). Both SHELDON versions also get two runtime fixes: "
     "the shell starts in the data folder, and dropped tool calls are retried.", 15, GRAY, align=PP_ALIGN.LEFT)

# ---- finding 2: accuracy and consistency -----------------------------------------------------------
fill(48, [
    [("24 held-out tasks x 3 runs; Sonnet 5.5 for every agent and the judge; same answer rewrite for all.", None)],
    [("Stateful SHELDON ", True), ("0.40 HMS", "red"), (", the highest; gaps between agents are within noise.", False)],
], size=20)
resize(48, h=1.75)
remove(49, 50)
cd = CategoryChartData()
cd.categories = ["No data", "Claude Code", "SHELDON", "Stateful SHELDON"]
cd.add_series("Run-to-run SD (lower is steadier)", (0.07, 0.08, 0.11, 0.10))
cd.add_series("Mean HMS (accuracy)", (0.19, 0.36, 0.35, 0.40))
gf = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(20.4), Inches(6.5), Inches(8.6), Inches(2.6), cd)
gf.name = "chart accuracy consistency"
ch = gf.chart
ch.font.size, ch.font.name = Pt(14), "Arial"
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.BOTTOM
ch.legend.include_in_layout = False
ch.legend.font.size = Pt(14)
plot = ch.plots[0]
plot.gap_width, plot.overlap = 40, 0
plot.has_data_labels = True
dl = plot.data_labels
dl.number_format, dl.number_format_is_linked = "0.00", False
dl.position = XL_LABEL_POSITION.OUTSIDE_END
dl.font.size = Pt(14)
for ser, col in zip(plot.series, ("B0B0B0", "4A4A4A")):
    ser.format.fill.solid()
    ser.format.fill.fore_color.rgb = RGBColor.from_string(col)
pt = plot.series[1].points[3]
pt.format.fill.solid()
pt.format.fill.fore_color.rgb = RGBColor.from_string(RED)
va = ch.value_axis
va.maximum_scale, va.minimum_scale = 0.5, 0
va.has_major_gridlines = False
va.visible = False
ca = ch.category_axis
ca.tick_labels.font.size = Pt(15)
ca.format.line.color.rgb = RGBColor.from_string("CFD2D8")

# ---- case study (Patrick's): room for the quotes ------------------------------------------------
for i in (65, 67):
    resize(i, h=1.8)
for i in (66, 68):
    resize(i, h=1.65)

# ---- conclusions and references ------------------------------------------------------------------
fill(54, [
    [("Only 54 of 100 DiscoveryBench golds follow from the data.", None)],
    [("Stateful SHELDON scores highest (0.40), within noise of the others.", None)],
    [("In all 17 SHELDON failures we examined, the gold finding was in its ledger.", None)],
    [("Next: more tasks, and a metric that credits the finding itself.", None)],
], size=18)
resize(54, y=15.1, h=2.0)
fill(58, [
    [("Joshi, Shethia, Lam. 2026. SHELDON. arXiv:2610.18025.", None)],
    [("Majumder et al. 2024. DiscoveryBench. arXiv:2407.01725.", None)],
])

prs.save(HERE / "poster.pptx")
print("wrote", HERE / "poster.pptx")
