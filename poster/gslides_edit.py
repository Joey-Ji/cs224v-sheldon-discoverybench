"""Requests for the Google Slides poster (10 x 5.625 in page): SHELDON loop figure, shape-drawn bar chart,
SHELDON-only conclusions, and Patrick's Before/After boxes restored. Prints {"requests": [...]} JSON."""
import json, sys

E = 914400
PAGE = "h53c2a104093ad5ab_4_5"
P = "h53c2a104093ad5ab_4_"
REQ = []


def rgb(h):
    return {"red": int(h[0:2], 16) / 255, "green": int(h[2:4], 16) / 255, "blue": int(h[4:6], 16) / 255}


def elem(x, y, w, h):
    return {"pageObjectId": PAGE, "size": {"width": {"magnitude": max(1, round(w * E)), "unit": "EMU"},
                                           "height": {"magnitude": max(1, round(h * E)), "unit": "EMU"}},
            "transform": {"scaleX": 1, "scaleY": 1, "translateX": round(x * E), "translateY": round(y * E), "unit": "EMU"}}


def shape(oid, kind, x, y, w, h, fill=None, outline=None, weight=0.75, runs=None, align="CENTER", valign="MIDDLE"):
    REQ.append({"createShape": {"objectId": oid, "shapeType": kind, "elementProperties": elem(x, y, w, h)}})
    props, fields = {}, []
    if fill:
        props["shapeBackgroundFill"] = {"solidFill": {"color": {"rgbColor": rgb(fill)}}}
        fields.append("shapeBackgroundFill")
    elif kind != "TEXT_BOX":
        props["shapeBackgroundFill"] = {"propertyState": "NOT_RENDERED"}
        fields.append("shapeBackgroundFill")
    if outline:
        props["outline"] = {"outlineFill": {"solidFill": {"color": {"rgbColor": rgb(outline)}}},
                            "weight": {"magnitude": weight, "unit": "PT"}}
    elif kind != "TEXT_BOX":
        props["outline"] = {"propertyState": "NOT_RENDERED"}
    if "outline" in props:
        fields.append("outline")
    if runs:
        props["contentAlignment"] = valign
        fields.append("contentAlignment")
    if fields:
        REQ.append({"updateShapeProperties": {"objectId": oid, "shapeProperties": props, "fields": ",".join(fields)}})
    if runs:
        text = "".join(t for t, *_ in runs)
        REQ.append({"insertText": {"objectId": oid, "text": text, "insertionIndex": 0}})
        i = 0
        for t, size, bold, color in runs:
            if t.strip("\n"):
                REQ.append({"updateTextStyle": {"objectId": oid, "textRange": {"type": "FIXED_RANGE", "startIndex": i, "endIndex": i + len(t)},
                                                "style": {"fontFamily": "Arial", "fontSize": {"magnitude": size, "unit": "PT"}, "bold": bold,
                                                          "foregroundColor": {"opaqueColor": {"rgbColor": rgb(color)}}},
                                                "fields": "fontFamily,fontSize,bold,foregroundColor"}})
            i += len(t)
        REQ.append({"updateParagraphStyle": {"objectId": oid, "textRange": {"type": "ALL"}, "style": {"alignment": align,
                    "spaceAbove": {"magnitude": 0, "unit": "PT"}, "spaceBelow": {"magnitude": 0, "unit": "PT"}},
                    "fields": "alignment,spaceAbove,spaceBelow"}})


def line(oid, x1, y1, x2, y2, start=False, end=True, color="4A4A4A", weight=1):
    x, y = min(x1, x2), min(y1, y2)
    REQ.append({"createLine": {"objectId": oid, "category": "STRAIGHT", "elementProperties": elem(x, y, abs(x2 - x1), abs(y2 - y1))}})
    # the line runs from its box's top-left to bottom-right, so an arrow pointing up or left sits at its start
    back = (x2 < x1) or (y2 < y1)
    REQ.append({"updateLineProperties": {"objectId": oid, "lineProperties": {
        "lineFill": {"solidFill": {"color": {"rgbColor": rgb(color)}}}, "weight": {"magnitude": weight, "unit": "PT"},
        "startArrow": "FILL_ARROW" if back else "NONE", "endArrow": "NONE" if back else "FILL_ARROW"},
        "fields": "lineFill,weight,startArrow,endArrow"}})


DARK, GRAY, RED, LIGHT, MID = "1C1C1C", "767676", "8C1515", "E9EAEC", "4A4A4A"

# ---- 1. SHELDON in Brief: delete the old figure (ours) -------------------------------------------
for k in range(56, 74):
    REQ.append({"deleteObject": {"objectId": f"{P}{k}"}})

# cycle: Explore (TL) -> Test (BL) -> Compare (BR) -> Exploit (TR) -> Explore; Exploit -> Answer
nw, nh = 0.64, 0.30
L, R, T, B = 0.38, 1.66, 3.84, 4.86
nodes = [("brief_explore", L, T, "Explore", "new hypotheses"), ("brief_test", L, B, "Test", "run code on data"),
         ("brief_compare", R, B, "Compare", "find evidence"), ("brief_exploit", R, T, "Exploit", "refine or shelve")]
for oid, x, y, name, sub in nodes:
    shape(oid, "ROUND_RECTANGLE", x, y, nw, nh, fill="FFFFFF", outline=GRAY,
          runs=[(name + "\n", 6, True, DARK), (sub, 4.5, False, MID)])
line("brief_a1", L + nw / 2, T + nh, L + nw / 2, B)               # Explore -> Test (down)
line("brief_a2", L + nw, B + nh / 2, R, B + nh / 2)               # Test -> Compare (right)
line("brief_a3", R + nw / 2, B, R + nw / 2, T + nh)               # Compare -> Exploit (up)
line("brief_a4", R, T + nh / 2, L + nw, T + nh / 2)               # Exploit -> Explore (left)
line("brief_a5", R + nw, T + nh / 2, 2.44, T + nh / 2)            # Exploit -> Answer
shape("brief_answer", "ROUND_RECTANGLE", 2.44, T, 0.50, nh, fill=RED, runs=[("Answer", 6, True, "FFFFFF")])

# belief ledger in the middle: hypotheses (rows) x observations (columns)
shape("brief_ledger_t", "TEXT_BOX", L + nw, 4.12, R - L - nw, 0.24, runs=[("Belief ledger", 5.5, True, DARK)])
cell, gap = 0.085, 0.028
cx0 = (L + nw + R) / 2 - (4 * cell + 3 * gap) / 2
pattern = ["SS.S", "R.S.", ".RR."]
for r, row in enumerate(pattern):
    for c, v in enumerate(row):
        col = {"S": MID, "R": RED, ".": LIGHT}[v]
        shape(f"brief_c{r}{c}", "RECTANGLE", cx0 + c * (cell + gap), 4.37 + r * (cell + gap), cell, cell, fill=col)
shape("brief_ledger_s", "TEXT_BOX", L + nw, 4.66, R - L - nw, 0.22, runs=[("hypotheses × observations", 4, False, GRAY)])
shape("brief_caption", "TEXT_BOX", 0.30, 5.19, 2.70, 0.22, runs=[
    ("Up to 4 rounds, then one answer from the ledger.   ", 4.5, False, GRAY),
    ("■", 5, False, MID), (" supports   ", 4.5, False, GRAY), ("■", 5, False, RED), (" refutes", 4.5, False, GRAY)])

# ---- 2. Finding 2: shape-drawn bar chart in place of the image --------------------------------------
REQ.append({"deleteObject": {"objectId": f"{P}88"}})
shape("f2_head", "TEXT_BOX", 6.80, 1.81, 2.90, 0.16, align="START",
      runs=[("Mean HMS on 24 test tasks × 3 runs (run-to-run SD in gray)", 4.5, False, GRAY)])
bars = [("Stateful SHELDON", 0.40, 0.10, RED), ("Claude Code", 0.36, 0.08, GRAY),
        ("SHELDON", 0.35, 0.11, GRAY), ("No data", 0.19, 0.07, "B0B0B0")]
x0, scale = 7.66, 3.6
for k, (name, v, sd, col) in enumerate(bars):
    y = 1.99 + k * 0.15
    bold = k == 0
    shape(f"f2_lab{k}", "TEXT_BOX", 6.80, y - 0.02, 0.92, 0.15, align="END", runs=[(name, 5.5, bold, DARK)])
    shape(f"f2_bar{k}", "RECTANGLE", x0, y, v * scale, 0.11, fill=col)
    shape(f"f2_val{k}", "TEXT_BOX", x0 + v * scale - 0.04, y - 0.02, 0.75, 0.15, align="START",
          runs=[(f"{v:.2f}", 5.5, True, RED if bold else DARK), (f"   SD {sd:.2f}", 4.5, False, GRAY)])

# ---- 3. Conclusions: SHELDON only (replace each line in place, keeping its style) ----------------------
for old, new in [("Only 54 of 100 DiscoveryBench golds follow from the data.", "Stateful SHELDON scores highest (0.40 HMS), within noise."),
                 ("Stateful SHELDON scores highest (0.40), within noise of the others.", "All 17 failures we examined had the right finding in the ledger."),
                 ("In all 17 SHELDON failures we examined, the gold finding was in its ledger.", "SHELDON loses points in the final answer, not the analysis."),
                 ("Next: more tasks, and a metric that credits the finding itself.", "Next: choose the final claim from the ledger; more tasks.")]:
    REQ.append({"replaceAllText": {"containsText": {"text": old, "matchCase": True}, "replaceText": new, "pageObjectIds": [PAGE]}})

# ---- 4. Patrick's Before/After boxes back to the template's heights ---------------------------------
for oid, sy in (("52", 0.13716), ("54", 0.13716), ("53", 0.120015), ("55", 0.120015)):
    tx = {"52": 6212840, "54": 7556500, "53": 6267703.999999999, "55": 7611364}[oid]
    ty = {"52": 3066811.875, "54": 3066811.875, "53": 3092529.375, "55": 3092529.375}[oid]
    sx = {"52": 0.4224866666666667, "54": 0.4224866666666667, "53": 0.3859106666666666, "55": 0.3859106666666666}[oid]
    REQ.append({"updatePageElementTransform": {"objectId": P + oid, "applyMode": "ABSOLUTE",
                "transform": {"scaleX": sx, "scaleY": sy, "translateX": tx, "translateY": ty, "unit": "EMU"}}})

json.dump({"requests": REQ, "writeControl": {"requiredRevisionId": sys.argv[1]}}, open(sys.argv[2], "w"))
print(len(REQ), "requests")
