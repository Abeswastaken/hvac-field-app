#!/usr/bin/env python3
"""Build printable fill-in checklists (PDF) from field app templates.

Usage:
    python3 tools/build_pdfs.py <checklists_dir> <out_dir>

Reads <checklists_dir>/index.json and every base template it lists (templates whose
template_kind is "overlay" are skipped), and writes:
    <out_dir>/<template id>.pdf           one fill-in checklist per base template
    <out_dir>/MASTER-field-checklists.pdf all of them, with a cover, a linked table of
                                          contents, bookmarks and master page numbers

The PDFs are plain checklists in the style of the Emerson 2018ECT-3 form: boxed section
headers and fill-in lines. Each field is printed once, in the part for the modes it shows in:
    OPERATIONAL      fields shown in all three modes (every check fills this part)
    COMPREHENSIVE    fields shown in Comprehensive but not Operational (lines tagged C or C T)
    TROUBLESHOOTING  fields shown only in Troubleshooting
    CLOSE-OUT        the "steps" and "findings" sections (always last)
The "job" section and the asset data go in the page-1 header area. No target values are
printed (units are); normal values, sources and status stay in the app.

Needs reportlab and pypdf. Unknown template keys are ignored, so later schema 1.x files work.
"""
import datetime
import json
import os
import re
import sys
from xml.sax.saxutils import escape

from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, DictionaryObject, FloatObject, NameObject, NullObject, NumberObject
from reportlab.graphics.shapes import Circle, Drawing, Line, Polygon, PolyLine, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable, Frame, KeepTogether, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)

# ---------------------------------------------------------------------------
# Fonts, page and styles
# ---------------------------------------------------------------------------
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
pdfmetrics.registerFont(TTFont("DV", os.path.join(FONT_DIR, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DVB", os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DVB", italic="DV", boldItalic="DVB")

PAGE_W, PAGE_H = letter
MARGIN_L = MARGIN_R = 36
MARGIN_T = 40
MARGIN_B = 46
FRAME_W = PAGE_W - MARGIN_L - MARGIN_R          # 540 pt
GREY = colors.HexColor("#666666")
LIGHT = colors.HexColor("#EDEDED")
DARK = colors.HexColor("#2B2B2B")
RULE = colors.HexColor("#9A9A9A")

ST_LABEL = ParagraphStyle("label", fontName="DV", fontSize=8, leading=9.6)
ST_SMALL = ParagraphStyle("small", fontName="DV", fontSize=7, leading=8.4, textColor=GREY)
ST_SAFETY = ParagraphStyle("safety", fontName="DVB", fontSize=7, leading=8.4)
ST_OPTS = ParagraphStyle("opts", fontName="DV", fontSize=8, leading=10)
ST_SEC = ParagraphStyle("sec", fontName="DVB", fontSize=9, leading=11)
ST_SECNOTE = ParagraphStyle("secnote", fontName="DV", fontSize=7, leading=8.4, textColor=GREY, alignment=2)
ST_TITLE = ParagraphStyle("title", fontName="DVB", fontSize=15, leading=18)
ST_FORMID = ParagraphStyle("formid", fontName="DV", fontSize=8, leading=10, alignment=2, textColor=GREY)
ST_HDR = ParagraphStyle("hdr", fontName="DVB", fontSize=8, leading=10)
ST_MODE = ParagraphStyle("mode", fontName="DVB", fontSize=10, leading=13)
ST_BANNER = ParagraphStyle("banner", fontName="DVB", fontSize=11, leading=13, textColor=colors.white)
ST_BANNER_SUB = ParagraphStyle("bannersub", fontName="DV", fontSize=8, leading=10, textColor=colors.white)
ST_GRIDHEAD = ParagraphStyle("gridhead", fontName="DVB", fontSize=8, leading=9.6, alignment=1)
ST_CELL = ParagraphStyle("cell", fontName="DV", fontSize=7, leading=8.4, alignment=1)
ST_CAPTION = ParagraphStyle("caption", fontName="DV", fontSize=7.5, leading=9.2)

MODE_LETTER = {"troubleshooting": "T", "comprehensive": "C", "operational": "O"}
TAG_ORDER = ["C", "T", "O"]
PARTS = [
    ("operational", "OPERATIONAL", "Every check fills this part."),
    ("comprehensive", "COMPREHENSIVE", "Comprehensive fills all lines here; Troubleshooting fills lines tagged T."),
    ("troubleshooting", "TROUBLESHOOTING", "Troubleshooting only."),
    ("closeout", "CLOSE-OUT", "Every check fills the lines that match its mode (untagged lines: all modes)."),
]
PART_TITLE = {p[0]: p[1].title() if p[0] != "closeout" else "Close-out" for p in PARTS}
CLOSEOUT_SECTIONS = ("steps", "findings")
TEST_POINTS = {"circ_discharge": 1, "circ_condenser": 2, "circ_liquid": 3, "circ_evap": 4, "circ_suction": 5}
CIRCLED = {1: "①", 2: "②", 3: "③", 4: "④", 5: "⑤"}
FOOT_NOTE = "Plain checklist. Normal values, sources and status are in the app (references.json)."


def esc(s):
    return escape(str(s))


def tags_for(modes):
    return " ".join(x for x in TAG_ORDER if x in modes)


# ---------------------------------------------------------------------------
# Template helpers: labels, conditions, formula hints
# ---------------------------------------------------------------------------
class Ctx:
    def __init__(self, t):
        self.t = t
        self.fields = {f["id"]: f for f in t.get("fields", [])}
        self.assets = {a["key"]: a for a in t.get("asset_fields", [])}
        self.anchors = {}

    def label(self, name):
        if name.startswith("asset:"):
            a = self.assets.get(name[6:])
            return a["label"] if a else name[6:].replace("_", " ")
        f = self.fields.get(name)
        return f["label"] if f else name.replace("_", " ")

    def short(self, name, limit=26):
        if name.startswith("setting:"):
            return "site elevation" if "elevation" in name else name[8:].replace("_", " ")
        f = None if name.startswith("asset:") else self.fields.get(name)
        s = self.label(name)
        if len(s) > limit:
            s2 = re.sub(r"\s*\([^)]*\)", "", s).strip()
            if s2:
                s = s2
        if len(s) > limit and f and f.get("short_label") and len(f["short_label"]) <= limit + 6:
            return f["short_label"]
        if len(s) > limit:
            cut = s[:limit].rsplit(" ", 1)[0]
            s = (cut or s[:limit]).rstrip(",;:-/ ") + "…"
        return s

    def choice_label(self, name, value):
        src = self.assets.get(name[6:]) if name.startswith("asset:") else self.fields.get(name)
        for c in (src or {}).get("choices", []) or []:
            if c.get("value") == str(value):
                return c.get("label", str(value))
        return str(value)


def cond_words(ctx, c):
    if c is None:
        return ""
    if "all" in c:
        return " and ".join(cond_words(ctx, x) for x in c["all"])
    if "any" in c:
        return " or ".join(cond_words(ctx, x) for x in c["any"])
    if "not" in c:
        return "not (" + cond_words(ctx, c["not"]) + ")"
    name, op, v = c.get("field", ""), c.get("op"), c.get("value")
    base = name[6:] if name.startswith("asset:") else name
    if base.endswith("phase") and op == "eq" and str(v) in ("1", "3"):
        return f"{v}-phase"
    lab = ctx.short(name, 60)
    if isinstance(v, bool) and op in ("eq", "ne"):
        return lab if (v == (op == "eq")) else f"not: {lab}"
    if isinstance(v, list):
        vl = " / ".join(ctx.choice_label(name, x) for x in v)
    elif v is not None:
        vl = ctx.choice_label(name, v)
    else:
        vl = ""
    sym = {"gt": ">", "gte": "≥", "lt": "<", "lte": "≤"}
    if op in ("eq", "in"):
        return f"{lab}: {vl}"
    if op in ("ne", "not_in"):
        return f"{lab} not {vl}"
    if op in sym:
        return f"{lab} {sym[op]} {vl}"
    if op == "not_empty":
        return f"{lab} filled in"
    if op == "empty":
        return f"{lab} empty"
    return f"{lab} {op.replace('_', ' ')}"


def arg_words(ctx, a, names=None):
    if isinstance(a, (int, float)):
        return ("%g" % a)
    if names and a in names:
        return names[a]
    if "|" in a:
        return " (or ".join(arg_words(ctx, p, names) for p in a.split("|")) + ")" * (a.count("|"))
    if "+" in a:
        return "(" + " + ".join(arg_words(ctx, p, names) for p in a.split("+")) + ")"
    if a in ("dew", "bubble", "W", "kW"):
        return a
    return ctx.short(a, 48)


def _common_prefix_names(ctx, args, names):
    """When the inputs of a formula share leading words ("Condenser fan capacitor measured" /
    "... rating"), print only the part that differs, so the hint stays short and unambiguous."""
    plain = []
    for a in args:
        if isinstance(a, str) and a in ctx.fields and not (names and a in names) and a not in plain:
            plain.append(a)
    if len(plain) < 2:
        return names
    labs = [re.sub(r"\s*\([^)]*\)", "", ctx.fields[a]["label"]).strip().split() for a in plain]
    n = 0
    while all(len(l) > n + 1 for l in labs) and len({l[n].lower().rstrip(":") for l in labs}) == 1:
        n += 1
    if n < 2:
        return names
    out = dict(names or {})
    for a, l in zip(plain, labs):
        out[a] = " ".join(l[n:])
    return out


def formula_hint(ctx, f, names=None):
    comp = f.get("compute") or {}
    fn, args = comp.get("fn"), comp.get("args", [])
    names = _common_prefix_names(ctx, args, names)
    w = [arg_words(ctx, a, names) for a in args]

    def g(i):
        return w[i] if i < len(w) else "?"

    table = {
        "difference": lambda: f"= {g(0)} − {g(1)}",
        "abs_difference": lambda: f"= |{g(0)} − {g(1)}|",
        "sum": lambda: "= " + " + ".join(w),
        "ratio_pct": lambda: f"= |{g(0)}| ÷ |{g(1)}| × 100",
        "deviation_pct": lambda: f"= ({g(0)} − {g(1)}) ÷ {g(1)} × 100",
        "abs_deviation_pct": lambda: f"= |{g(0)} − {g(1)}| ÷ {g(1)} × 100",
        "sat_temp": lambda: f"= saturation temp of {g(0)} ({g(1)}), P-T chart at site elevation",
        "superheat": lambda: f"= {g(1)} − sat. temp of {g(0)} (dew)",
        "subcooling": lambda: f"= sat. temp of {g(0)} (bubble) − {g(1)}",
        "imbalance_pct": lambda: "= largest deviation from the average of the 3 readings ÷ average × 100",
        "tesp": lambda: f"= |{g(0)}| + |{g(1)}|",
        "cfm_per_ton": lambda: f"= {g(0)} ÷ {g(1)}",
        "expected_amps_resistive": lambda: f"= {g(0)} ÷ {g(1)} (1-ph), or ÷ (1.732 × V) (3-ph)",
        "transformer_load_pct": lambda: f"= {g(0)} × {g(1)} ÷ {g(2)} × 100",
        "hydronic_fill_psig": lambda: f"= {g(0)} ÷ 2.31 + 4",
        "max_operating_psig_for_relief": lambda: f"= {g(0)} − 10% (at least 5 psi)",
        "dc_bus_expected": lambda: f"= 1.414 × {g(0)}",
        "bpi_min_draft_pa": lambda: f"= BPI minimum draft for {g(0)}",
        "psy_dewpoint": lambda: f"= dew point from {g(0)} and {g(1)}",
        "psy_rh_from_wb": lambda: f"= RH from {g(0)} and {g(1)} at site elevation",
        "psy_enthalpy": lambda: f"= enthalpy from {g(0)} and {g(1)}",
        "scale": lambda: f"= {g(0)} × {g(1)}",
        "abs_plus": lambda: f"= |{g(0)}| + {g(1)}",
    }
    return table[fn]() if fn in table else f"= {fn}(" + ", ".join(w) + ")"


def is_trend(f):
    vals = sorted(c.get("value") for c in f.get("choices", []) or [])
    return vals == ["high", "low", "normal"]


def options_text(f, compact=False, keep=True):
    t = f.get("type")
    if t == "passfail":
        return "P    F" if compact else "☐ Pass    ☐ Fail"
    if t == "boolean":
        return "Y    N" if compact else "☐ Yes    ☐ No"
    if t == "photo":
        return "☐" if compact else "☐ Photo taken"
    if t in ("choice", "multichoice"):
        if is_trend(f):
            return "H    N    L"
        labs = [c.get("label", c.get("value")) for c in f.get("choices", [])]
        if compact:
            return " / ".join(labs)
        # keep each option (box + its words) together on one line
        if not keep:
            return "&nbsp;&nbsp; ".join("☐&nbsp;" + esc(x) for x in labs)
        return "&nbsp;&nbsp; ".join("☐&nbsp;" + esc(x).replace(" ", "&nbsp;") for x in labs)
    return ""


# ---------------------------------------------------------------------------
# Flowables
# ---------------------------------------------------------------------------
class FieldCell(Flowable):
    """One fill-in line: label left, writing line (or tick boxes) right, optional mode tag."""

    def __init__(self, ctx, f, tag=None, full=False, note=None):
        Flowable.__init__(self)
        self.ctx, self.f, self.tag, self.full, self.note = ctx, f, tag, full, note

    def wrap(self, availW, availH):
        f, ctx = self.f, self.ctx
        W = availW
        self.W = W
        t = f.get("type", "text")
        self.tagw = 26 if self.tag else 0
        inner = W - self.tagw
        lab = esc(f["label"])
        if self.note:
            lab += f' <font size="7" color="#666666">({esc(self.note)})</font>'
        self.kind = ("long" if t == "longtext" else
                     "opts" if t in ("passfail", "boolean", "choice", "multichoice", "photo") else "line")
        self.unit = f.get("unit") or ""
        if self.kind == "long":
            self.lw = inner
        else:
            self.lw = inner * (0.40 if self.full else 0.55)
        self.rw = inner - self.lw - 6
        self.p_label = Paragraph(lab, ST_LABEL)
        _, self.lh = self.p_label.wrap(self.lw, 1000)
        self.p_hint = None
        self.hh = 0
        if t == "computed":
            self.p_hint = Paragraph("calc " + esc(formula_hint(ctx, f)), ST_SMALL)
            _, self.hh = self.p_hint.wrap(self.lw, 1000)
        self.p_safety = None
        self.sh = 0
        if f.get("safety"):
            self.p_safety = Paragraph("SAFETY: " + esc(f["safety"]), ST_SAFETY)
            _, self.sh = self.p_safety.wrap(inner, 1000)
            self.sh += 2
        self.p_opts = None
        self.stacked = False
        if self.kind == "opts":
            self.pad_top = 4
            labs = [c.get("label", c.get("value")) for c in f.get("choices", []) or []]
            widest = max([pdfmetrics.stringWidth("☐ " + str(x), "DV", 8) for x in labs] or [0])
            keep = widest <= inner - 10
            self.p_opts = Paragraph(options_text(f, keep=keep), ST_OPTS)
            _, oh = self.p_opts.wrap(self.rw, 1000)
            if oh > 2 * ST_OPTS.leading + 0.1 or widest > self.rw:
                self.stacked = True
                _, oh = self.p_opts.wrap(inner - 8, 1000)
            self.oh = oh
            if self.stacked:
                body = self.lh + self.hh + oh + 2
            else:
                body = max(self.lh + self.hh, oh)
            self.H = self.pad_top + body + self.sh + 4
        elif self.kind == "long":
            self.pad_top = 4
            self.H = self.pad_top + self.lh + self.hh + 2 * 17 + self.sh + 3
        else:
            self.pad_top = 8
            self.H = self.pad_top + self.lh + self.hh + self.sh + 4
        return W, self.H

    def draw(self):
        c = self.canv
        H, inner = self.H, self.W - self.tagw
        top = H - self.pad_top
        self.p_label.drawOn(c, 0, top - self.lh)
        y = top - self.lh
        if self.p_hint:
            self.p_hint.drawOn(c, 0, y - self.hh)
        c.setStrokeColor(colors.black)
        c.setLineWidth(0.6)
        if self.kind == "line":
            x0, x1 = self.lw + 6, inner
            if self.f.get("type") == "date":
                c.setFont("DV", 8)
                c.drawString(x0, y + 1.5, "______ / ______ / __________")
            else:
                uw = pdfmetrics.stringWidth(self.unit, "DV", 7) + 3 if self.unit else 0
                c.line(x0, y, x1 - uw, y)
                if self.unit:
                    c.setFont("DV", 7)
                    c.setFillColor(GREY)
                    c.drawRightString(x1, y + 1, self.unit)
                    c.setFillColor(colors.black)
        elif self.kind == "opts":
            if self.stacked:
                self.p_opts.drawOn(c, 8, y - self.hh - 2 - self.oh)
            else:
                self.p_opts.drawOn(c, self.lw + 6, top - self.oh)
        else:
            yy = y - self.hh - 17
            for _ in range(2):
                c.line(0, yy, inner, yy)
                yy -= 17
        if self.p_safety:
            self.p_safety.drawOn(c, 0, 3)
        if self.tag:
            c.setFont("DV", 7)
            c.setFillColor(GREY)
            c.drawRightString(self.W, H - 10, self.tag)
            c.setFillColor(colors.black)


class Anchor(Flowable):
    """Zero-size marker: records the page it lands on and adds a bookmark."""

    def __init__(self, ctx, key, title=None, level=0):
        Flowable.__init__(self)
        self.ctx, self.key, self.title, self.level = ctx, key, title, level

    def wrap(self, w, h):
        return 0, 0

    def draw(self):
        self.ctx.anchors[self.key] = self.canv.getPageNumber()
        if self.title:
            bk = f"{self.ctx.t['id']}_{self.key}"
            self.canv.bookmarkPage(bk)
            self.canv.addOutlineEntry(self.title, bk, level=self.level)


def section_header(title, note="", tag=""):
    right = esc(note)
    if tag:
        right = (right + "&nbsp;&nbsp;" if right else "") + f'<font color="#000000">{esc(tag)}</font>'
    tb = Table([[Paragraph(title, ST_SEC), Paragraph(right, ST_SECNOTE)]], colWidths=[FRAME_W * 0.62, FRAME_W * 0.38])
    tb.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.9, colors.black),
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    return tb


def part_banner(title, sub):
    tb = Table([[Paragraph(title, ST_BANNER), Paragraph(esc(sub), ST_BANNER_SUB)]], colWidths=[FRAME_W * 0.30, FRAME_W * 0.70])
    tb.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), DARK),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ]))
    return tb


def two_col(cells):
    """cells: list of (flowable, full). Pack halves in pairs, full items span both columns."""
    data, spans, row = [], [], []
    for fl, full in cells:
        if full:
            if row:
                data.append(row + [""])
                row = []
            data.append([fl, ""])
            spans.append(len(data) - 1)
        else:
            row.append(fl)
            if len(row) == 2:
                data.append(row)
                row = []
    if row:
        data.append(row + [""])
    if not data:
        return None
    gap = 14
    cw = (FRAME_W - gap) / 2
    tb = Table(data, colWidths=[cw + gap / 2, cw + gap / 2])
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), gap / 2 + 1),
          ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]
    for r in spans:
        st.append(("SPAN", (0, r), (1, r)))
    tb.setStyle(TableStyle(st))
    return tb


# ---------------------------------------------------------------------------
# Diagrams
# ---------------------------------------------------------------------------
RED = colors.HexColor("#B03A2E")
ORANGE = colors.HexColor("#CA6F1E")
BLUE = colors.HexColor("#2E5C9E")


def _zigzag(x0, x1, y, amp, step, color, width=1.6):
    pts = []
    n = int(abs(x1 - x0) / step)
    d = 1 if x1 > x0 else -1
    for i in range(n + 1):
        pts += [x0 + d * i * step, y + (amp if i % 2 else -amp)]
    pts += [x1, y]
    return PolyLine(pts, strokeColor=color, strokeWidth=width)


def _marker(d, x, y, n):
    d.add(Circle(x, y, 7.5, fillColor=colors.white, strokeColor=colors.black, strokeWidth=1))
    d.add(String(x, y - 3, str(n), fontName="DVB", fontSize=8.5, textAnchor="middle"))


def _arrow(d, x, y, direction, color):
    s = 4
    pts = {"up": [x - s, y - s, x + s, y - s, x, y + s], "down": [x - s, y + s, x + s, y + s, x, y - s],
           "right": [x - s, y - s, x - s, y + s, x + s, y], "left": [x + s, y - s, x + s, y + s, x - s, y]}[direction]
    d.add(Polygon(pts, fillColor=color, strokeColor=color))


def refrigeration_diagram(ctx):
    W, H = 360, 172
    d = Drawing(W, H)
    # discharge: compressor -> condenser
    d.add(PolyLine([55, 95, 55, 140, 92, 140], strokeColor=RED, strokeWidth=2))
    _arrow(d, 55, 120, "up", RED)
    d.add(_zigzag(92, 232, 140, 9, 10, RED))
    d.add(String(122, 154, "Condenser", fontName="DV", fontSize=7.5, textAnchor="middle"))
    # liquid line with drier, sight glass, metering device
    d.add(PolyLine([232, 140, 330, 140, 330, 72], strokeColor=ORANGE, strokeWidth=2))
    _arrow(d, 285, 140, "right", ORANGE)
    d.add(Rect(322, 110, 16, 18, fillColor=colors.HexColor("#D6DCE5"), strokeColor=colors.black, strokeWidth=0.8))
    d.add(String(316, 116, "Drier", fontName="DV", fontSize=7, textAnchor="end"))
    d.add(Circle(330, 94, 5, fillColor=colors.white, strokeColor=colors.black, strokeWidth=0.8))
    d.add(String(319, 91, "Sight glass", fontName="DV", fontSize=7, textAnchor="end"))
    d.add(Polygon([322, 72, 338, 72, 330, 64], fillColor=colors.white, strokeColor=colors.black, strokeWidth=0.8))
    d.add(Polygon([322, 56, 338, 56, 330, 64], fillColor=colors.white, strokeColor=colors.black, strokeWidth=0.8))
    d.add(String(316, 66, "Metering device", fontName="DV", fontSize=7, textAnchor="end"))
    d.add(String(316, 57, "(TXV / EEV / orifice)", fontName="DV", fontSize=7, textAnchor="end", fillColor=GREY))
    # to evaporator
    d.add(PolyLine([330, 56, 330, 36, 300, 36], strokeColor=BLUE, strokeWidth=2))
    d.add(_zigzag(300, 160, 36, 9, 10, BLUE))
    d.add(String(230, 18, "Evaporator", fontName="DV", fontSize=7.5, textAnchor="middle"))
    # suction back to compressor
    d.add(PolyLine([160, 36, 55, 36, 55, 45], strokeColor=BLUE, strokeWidth=2))
    _arrow(d, 110, 36, "left", BLUE)
    # compressor
    d.add(Circle(55, 70, 25, fillColor=colors.HexColor("#E5E5E5"), strokeColor=colors.black, strokeWidth=1))
    d.add(String(55, 67, "Compressor", fontName="DV", fontSize=7, textAnchor="middle"))
    # test points
    _marker(d, 70, 118, 1)
    _marker(d, 190, 157, 2)
    _marker(d, 348, 80, 3)
    _marker(d, 168, 20, 4)
    _marker(d, 38, 40, 5)
    # legend
    titles = {}
    for s in ctx.t["sections"]:
        if s["id"] in TEST_POINTS:
            titles[TEST_POINTS[s["id"]]] = s["title"]
    defaults = {1: "Compressor discharge", 2: "Condenser", 3: "Liquid line / metering device inlet",
                4: "Evaporator outlet", 5: "Compressor suction"}
    lines = [f"{CIRCLED[n]} {esc(titles.get(n, defaults[n]))}" for n in range(1, 6)]
    legend = Paragraph("<b>Test points</b><br/>" + "<br/>".join(lines) +
                       '<br/><font color="#666666">Numbers match the circled section titles in this form. '
                       "Take pressure and line temperature at the same point.</font>", ST_CAPTION)
    tb = Table([[d, legend]], colWidths=[W + 6, FRAME_W - W - 6])
    tb.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("BOX", (0, 0), (-1, -1), 0.6, RULE),
                            ("LEFTPADDING", (0, 0), (-1, -1), 4)]))
    return tb


def _wrap_words(text, font, size, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if pdfmetrics.stringWidth(test, font, size) <= width or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _port_label(d, x, y_top, text, number, width=92):
    lines = _wrap_words(f"P{number} {text}", "DV", 7, width)
    yy = y_top
    for ln in lines:
        d.add(String(x, yy, ln, fontName="DV", fontSize=7, textAnchor="middle"))
        yy -= 8.4
    d.add(String(x, yy - 3, "______ in. w.c.", fontName="DV", fontSize=7, textAnchor="middle"))
    return yy - 7


def static_diagram(ctx):
    fids = set(ctx.fields)
    furnace = "sp_return_duct" in fids
    W, H = FRAME_W - 10, 168
    d = Drawing(W, H)
    y0, h = 34, 34
    box = dict(strokeColor=colors.black, strokeWidth=0.9)
    names = {}
    if furnace:
        segs = [(5, 120, "Return duct", None), (120, 136, "", "filter"), (136, 168, "", None),
                (168, 360, "Equipment (blower / heat section)", None), (360, 420, "", "coil"),
                (420, W - 5, "Supply plenum", None)]
        for x0, x1, lab, kind in segs:
            fill = colors.HexColor("#D6DCE5") if kind == "filter" else colors.HexColor("#F2F2F2") if kind == "coil" else colors.white
            d.add(Rect(x0, y0, x1 - x0, h, fillColor=fill, **box))
            if lab:
                d.add(String((x0 + x1) / 2, y0 + h / 2 - 3, lab, fontName="DV", fontSize=7, textAnchor="middle"))
            if kind == "coil":
                d.add(_zigzag(x0 + 8, x1 - 8, y0 + h - 10, 5, 4, colors.black, 0.6))
                d.add(String((x0 + x1) / 2, y0 + 6, "Coil", fontName="DV", fontSize=7, textAnchor="middle"))
        d.add(String(128, y0 + h + 4, "Filter", fontName="DV", fontSize=7, textAnchor="middle"))
        _arrow(d, 16, y0 + h / 2, "right", BLUE)
        _arrow(d, W - 14, y0 + h / 2, "right", RED)
        ports = [("sp_return_duct", 70, 52), ("sp_after_filter", 152, 150), ("sp_unit_in", 200, 248),
                 ("sp_unit_out", 352, 346), ("sp_after_coil", 450, 446)]
        n = 0
        for fid, px, lx in ports:
            if fid not in fids:
                continue
            n += 1
            names[fid] = f"P{n}"
            yb = _port_label(d, lx, H - 8, ctx.fields[fid]["label"], n)
            d.add(Line(lx, yb, px, y0 + h, strokeColor=RULE, strokeWidth=0.6))
            d.add(Circle(px, y0 + h, 3.2, fillColor=colors.black, strokeColor=colors.black))
        # brackets under the strip
        def bracket(xa, xb, text):
            yb = y0 - 14
            d.add(PolyLine([xa, yb + 4, xa, yb, xb, yb, xb, yb + 4], strokeColor=GREY, strokeWidth=0.7))
            d.add(String((xa + xb) / 2, yb - 9, text, fontName="DV", fontSize=7, textAnchor="middle", fillColor=GREY))
        if {"sp_return_duct", "sp_after_filter"} <= fids:
            bracket(70, 152, "filter drop")
        if {"sp_unit_in", "sp_unit_out"} <= fids:
            bracket(200, 352, "TESP (add, ignore signs)")
        if {"sp_unit_out", "sp_after_coil"} <= fids:
            bracket(360, 450, "coil drop")
    else:
        d.add(Rect(5, y0, 110, h, fillColor=colors.white, **box))
        d.add(String(60, y0 + h / 2 - 3, "Return duct", fontName="DV", fontSize=7, textAnchor="middle"))
        d.add(Rect(115, y0 - 10, 300, h + 20, fillColor=colors.HexColor("#FAFAFA"), **box))
        d.add(String(265, y0 - 22, "Packaged unit / air handler", fontName="DV", fontSize=7, textAnchor="middle"))
        d.add(Rect(140, y0, 26, h, fillColor=colors.HexColor("#D6DCE5"), **box))
        d.add(String(153, y0 - 8, "Filters", fontName="DV", fontSize=7, textAnchor="middle"))
        d.add(Rect(222, y0, 36, h, fillColor=colors.HexColor("#F2F2F2"), **box))
        d.add(_zigzag(226, 254, y0 + h / 2, 5, 5, colors.black, 0.6))
        d.add(String(240, y0 - 8, "Coil", fontName="DV", fontSize=7, textAnchor="middle"))
        d.add(Circle(345, y0 + h / 2, 15, fillColor=colors.white, **box))
        d.add(String(345, y0 - 8, "Supply fan", fontName="DV", fontSize=7, textAnchor="middle"))
        d.add(Rect(415, y0, W - 420, h, fillColor=colors.white, **box))
        d.add(String((415 + W - 5) / 2, y0 + h / 2 - 3, "Supply duct", fontName="DV", fontSize=7, textAnchor="middle"))
        _arrow(d, 16, y0 + h / 2, "right", BLUE)
        _arrow(d, W - 14, y0 + h / 2, "right", RED)
        n = 0
        items = [("sp_unit_in", [108], 52), ("sp_filter_drop", [133, 173], 150), ("sp_coil_drop", [215, 265], 260),
                 ("sp_unit_out", [422], 462)]
        for fid, pxs, lx in items:
            if fid not in fids:
                continue
            n += 1
            names[fid] = f"P{n}"
            yb = _port_label(d, lx, H - 8, ctx.fields[fid]["label"], n, width=96)
            for px in pxs:
                d.add(Line(lx, yb, px, y0 + h, strokeColor=RULE, strokeWidth=0.6))
                d.add(Circle(px, y0 + h, 3.2, fillColor=colors.black, strokeColor=colors.black))
    caps = []
    for fid in ("sp_tesp", "sp_filter_drop", "sp_coil_drop"):
        f = ctx.fields.get(fid)
        if f and f.get("type") == "computed":
            caps.append(f"<b>{esc(f['label'])}</b> {esc(formula_hint(ctx, f, names))}")
    caps.append("<b>TESP = |equipment outlet| + |equipment inlet| (signs ignored).</b>")
    budget = "Budget of rated TESP: filter 20%, coil 40%, supply duct 20%, return duct 20% (NCI)."
    if not furnace:
        budget += " For packaged units, rated TESP is the fan table / design external static."
    caps.append(budget)
    cap = Paragraph("<br/>".join(caps), ST_CAPTION)
    tb = Table([[d], [cap]], colWidths=[FRAME_W])
    tb.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, RULE), ("LEFTPADDING", (0, 0), (-1, -1), 5),
                            ("TOPPADDING", (0, 0), (-1, -1), 3)]))
    return tb


# ---------------------------------------------------------------------------
# Section rendering
# ---------------------------------------------------------------------------
def eff_modes(sec, f):
    m = {MODE_LETTER[x] for x in sec.get("modes", [])}
    if f.get("modes"):
        m &= {MODE_LETTER[x] for x in f["modes"]}
    return m


def part_of(sec, f):
    if sec["id"] in CLOSEOUT_SECTIONS:
        return "closeout"
    if sec["id"] == "job":
        return "header"
    m = eff_modes(sec, f)
    if "O" in m:
        return "operational"
    if "C" in m:
        return "comprehensive"
    return "troubleshooting"


def line_tag(part, modes):
    if part == "comprehensive":
        return tags_for(modes)
    if modes >= {"T", "C", "O"}:
        return None
    if part == "troubleshooting" and modes == {"T"}:
        return None
    return tags_for(modes)


def field_note(ctx, f):
    if f.get("show_if"):
        return cond_words(ctx, f["show_if"])
    return None


def sec_title(sec):
    n = TEST_POINTS.get(sec["id"])
    t = esc(sec["title"])
    return f"{CIRCLED[n]} {t}" if n else t


def grid_section(ctx, sec, fids, part):
    rep = sec["repeat"]
    label = rep.get("label") or "Unit"
    rmax = rep.get("max") or 4
    fields = [ctx.fields[x] for x in fids]
    rows_mode = rmax >= 10 and len(fields) <= 4
    out = []
    if rows_mode:
        nrows = 8 if sec["id"] == "steps" else 6
        weights = [2.2 if f.get("type") in ("text", "longtext") else 1 for f in fields]
        avail = FRAME_W - 22
        cws = [22] + [avail * w / sum(weights) for w in weights]
        head = [Paragraph("#", ST_GRIDHEAD)]
        for f in fields:
            h = esc(f["label"])
            if f.get("unit"):
                h += f' <font size="7" color="#666666">({esc(f["unit"])})</font>'
            if f.get("type") == "computed":
                h += f'<br/><font size="7" color="#666666">calc {esc(formula_hint(ctx, f))}</font>'
            head.append(Paragraph(h, ST_GRIDHEAD))
        data = [head]
        for i in range(1, nrows + 1):
            data.append([Paragraph(str(i), ST_CELL)] + [Paragraph(esc(options_text(f, True)), ST_CELL) for f in fields])
        tb = Table(data, colWidths=cws, repeatRows=1)
        tb.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, RULE), ("BOX", (0, 0), (-1, -1), 0.8, colors.black),
                                ("BACKGROUND", (0, 0), (-1, 0), LIGHT), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                                ("TOPPADDING", (0, 1), (-1, -1), 7), ("BOTTOMPADDING", (0, 1), (-1, -1), 7)]))
        out.append(tb)
        return out, True
    n = max(rep.get("min") or 1, 2)
    n = min(n, rmax, 4)
    show_tag = part in ("comprehensive", "closeout", "header") or any(line_tag(part, eff_modes(sec, f)) for f in fields)
    tagw = 28 if show_tag else 0
    lw = FRAME_W * (0.46 if n <= 2 else 0.38)
    iw = (FRAME_W - lw - tagw) / n
    head = [Paragraph("", ST_GRIDHEAD)] + [Paragraph(f"{esc(label)} {i}", ST_GRIDHEAD) for i in range(1, n + 1)]
    if show_tag:
        head.append(Paragraph("", ST_GRIDHEAD))
    data = [head]
    for f in fields:
        lab = esc(f["label"])
        if f.get("unit"):
            lab += f' <font size="7" color="#666666">({esc(f["unit"])})</font>'
        note = field_note(ctx, f)
        if note:
            lab += f' <font size="7" color="#666666">(only if {esc(note)})</font>' if not re.match(r"^\d-phase$", note) else f' <font size="7" color="#666666">({esc(note)})</font>'
        if f.get("type") == "computed":
            lab += f'<br/><font size="7" color="#666666">calc {esc(formula_hint(ctx, f))}</font>'
        if f.get("safety"):
            lab += f'<br/><font name="DVB" size="7">SAFETY: {esc(f["safety"])}</font>'
        cell = options_text(f, True)
        row = [Paragraph(lab, ST_LABEL)] + [Paragraph(esc(cell), ST_CELL) for _ in range(n)]
        if show_tag:
            tg = line_tag(part, eff_modes(sec, f)) or ""
            row.append(Paragraph(f'<font size="7" color="#666666">{esc(tg)}</font>', ST_CELL))
        data.append(row)
    cws = [lw] + [iw] * n + ([tagw] if show_tag else [])
    tb = Table(data, colWidths=cws, repeatRows=1)
    tb.setStyle(TableStyle([("GRID", (0, 0), (n, -1), 0.4, RULE), ("BOX", (0, 0), (n, -1), 0.8, colors.black),
                            ("BACKGROUND", (0, 0), (n, 0), LIGHT), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                            ("TOPPADDING", (0, 1), (-1, -1), 5), ("BOTTOMPADDING", (0, 1), (-1, -1), 5)]))
    out.append(tb)
    return out, False


def render_section(ctx, sec, fids, part, extra_note=""):
    out = [CondPageBreak(80)]
    note = ""
    if sec.get("show_if"):
        cw = cond_words(ctx, sec["show_if"])
        note = cw if re.match(r"^\d-phase$", cw) else "Only if " + cw
    if extra_note:
        note = (note + "  " if note else "") + extra_note
    hdr_tag = ""
    if sec.get("repeat"):
        body, rows_mode = grid_section(ctx, sec, fids, part)
        if rows_mode:
            modes = set()
            for x in fids:
                modes |= eff_modes(sec, ctx.fields[x])
            hdr_tag = line_tag(part, modes) or ""
        out.append(section_header(sec_title(sec), note, hdr_tag))
        out.append(Spacer(1, 3))
        out += body
    else:
        out.append(section_header(sec_title(sec), note))
        cells = []
        for x in fids:
            f = ctx.fields[x]
            tag = line_tag(part, eff_modes(sec, f))
            full = f.get("type") == "longtext"
            cells.append((FieldCell(ctx, f, tag=tag, full=full, note=field_note(ctx, f)), full))
        tb = two_col(cells)
        if tb is not None:
            out.append(tb)
    out.append(Spacer(1, 7))
    return out


def pattern_table_flow(pt):
    cols = pt.get("columns", [])
    head = [Paragraph("Problem", ST_GRIDHEAD)] + [Paragraph(esc(c["label"]), ST_GRIDHEAD) for c in cols]
    data = [head]
    m = {"high": "H", "normal": "N", "low": "L", "any": "–"}
    conflict = False
    for r in pt.get("rows", []):
        lab = esc(r["label"])
        if r.get("status") == "conflicting":
            lab += " †"
            conflict = True
        data.append([Paragraph(lab, ST_LABEL)] + [Paragraph(m.get(r.get("cells", {}).get(c["field"]), "–"), ST_CELL) for c in cols])
    lw = FRAME_W * 0.34
    cw = (FRAME_W - lw) / max(len(cols), 1)
    tb = Table(data, colWidths=[lw] + [cw] * len(cols), repeatRows=1)
    tb.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, RULE), ("BOX", (0, 0), (-1, -1), 0.8, colors.black),
                            ("BACKGROUND", (0, 0), (-1, 0), LIGHT), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                            ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    out = [CondPageBreak(120), section_header("Diagnostic pattern table: " + esc(pt.get("title", "")),
                                              "H = high, N = normal, L = low, – = any"), Spacer(1, 3), tb]
    foot = "Compare your H / N / L marks with each row; the closest rows are things to check, not a diagnosis."
    if conflict:
        foot = "† sources disagree on this row; see the app notes. " + foot
    out += [Spacer(1, 2), Paragraph(esc(foot), ST_SMALL), Spacer(1, 7)]
    return out


# ---------------------------------------------------------------------------
# Page 1 header
# ---------------------------------------------------------------------------
def header_block(ctx):
    t = ctx.t
    out = []
    top = Table([[Paragraph(esc(t["title"]), ST_TITLE),
                  Paragraph(f"<b>FA-{esc(t['id'])} v{esc(t.get('version', ''))}</b><br/>Field checklist", ST_FORMID)]],
                colWidths=[FRAME_W * 0.72, FRAME_W * 0.28])
    top.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "BOTTOM"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                             ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("LINEBELOW", (0, 0), (-1, 0), 1.2, colors.black),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    out += [top, Spacer(1, 6)]
    has_ref = "refrigerant" in ctx.assets
    pairs = [("Company / Tech", "Date"), ("Site", "Site contact / phone"), ("Asset tag", "Make"), ("Model", "Serial")]
    pairs.append(("Refrigerant", "Elevation (ft)") if has_ref else ("Elevation (ft)", ""))
    data = [[Paragraph(esc(a), ST_HDR), "", Paragraph(esc(b), ST_HDR), ""] for a, b in pairs]
    tb = Table(data, colWidths=[86, FRAME_W / 2 - 86 - 8, 104, FRAME_W / 2 - 104 + 8], rowHeights=[21] * len(data))
    st = [("VALIGN", (0, 0), (-1, -1), "BOTTOM"), ("LEFTPADDING", (0, 0), (-1, -1), 2),
          ("LINEBELOW", (1, 0), (1, -1), 0.6, colors.black)]
    for i, (a, b) in enumerate(pairs):
        if b:
            st.append(("LINEBELOW", (3, i), (3, i), 0.6, colors.black))
    tb.setStyle(TableStyle(st))
    out += [tb, Spacer(1, 7)]
    mode = Paragraph("Mode:&nbsp;&nbsp; ☐ Troubleshooting&nbsp;&nbsp;&nbsp; ☐ Comprehensive&nbsp;&nbsp;&nbsp; ☐ Operational", ST_MODE)
    legend = Paragraph("Operational: OPERATIONAL + CLOSE-OUT. Comprehensive: add COMPREHENSIVE. Troubleshooting: add lines tagged T "
                       "and TROUBLESHOOTING. Tags: T = Troubleshooting, C = Comprehensive, O = Operational.", ST_SMALL)
    box = Table([[mode], [legend]], colWidths=[FRAME_W])
    box.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.9, colors.black), ("LEFTPADDING", (0, 0), (-1, -1), 6),
                             ("TOPPADDING", (0, 0), (0, 0), 5), ("BOTTOMPADDING", (0, -1), (-1, -1), 5)]))
    out += [box, Spacer(1, 8)]
    return out


def asset_block(ctx):
    cells = []
    skip = {"refrigerant"}
    for a in ctx.t.get("asset_fields", []):
        if a["key"] in skip or a.get("type") == "refrigerant":
            continue
        f = {"label": a["label"] + (f" (each {a['per_instance_of'].replace('_', ' ')})" if a.get("per_instance_of") else ""),
             "type": {"integer": "number", "refrigerant": "text"}.get(a.get("type"), a.get("type", "text")),
             "unit": a.get("unit"), "choices": a.get("choices")}
        cells.append((FieldCell(ctx, f), False))
    if not cells:
        return []
    out = [CondPageBreak(80), section_header("Nameplate and asset data", "Fill once; the app keeps these on the asset")]
    out.append(two_col(cells))
    out.append(Spacer(1, 7))
    return out


# ---------------------------------------------------------------------------
# Document assembly
# ---------------------------------------------------------------------------
def make_canvas_class(t, running):
    form = f"FA-{t['id']} v{t.get('version', '')}"

    class NumberedCanvas(rl_canvas.Canvas):
        def __init__(self, *a, **k):
            rl_canvas.Canvas.__init__(self, *a, **k)
            self._saved = []

        def showPage(self):
            self._saved.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            n = len(self._saved)
            for st in self._saved:
                self.__dict__.update(st)
                self._decorate(n)
                rl_canvas.Canvas.showPage(self)
            rl_canvas.Canvas.save(self)

        def _decorate(self, n):
            p = self._pageNumber
            self.setFont("DV", 7.5)
            self.setFillColor(colors.black)
            self.drawString(MARGIN_L, 26, f"{form} · page {p} of {n}")
            self.setFont("DV", 7)
            self.setFillColor(GREY)
            self.drawString(MARGIN_L, 16, FOOT_NOTE)
            self.setStrokeColor(RULE)
            self.setLineWidth(0.5)
            self.line(MARGIN_L, 36, PAGE_W - MARGIN_R, 36)
            if p > 1:
                self.setFont("DV", 7)
                self.drawString(MARGIN_L, PAGE_H - 26, running)
                self.drawRightString(PAGE_W - MARGIN_R, PAGE_H - 26, form)
            self.setFillColor(colors.black)

    return NumberedCanvas


def template_story(ctx):
    t = ctx.t
    story = [Anchor(ctx, "start", t["title"], 0)]
    story += header_block(ctx)
    secs = t.get("sections", [])
    job = [s for s in secs if s["id"] == "job"]
    for s in job:
        story += render_section(ctx, s, list(s.get("fields", [])), "header")
    story += asset_block(ctx)
    # split fields into parts
    by_part = {p[0]: [] for p in PARTS}
    for s in secs:
        if s["id"] == "job":
            continue
        groups = {}
        for x in s.get("fields", []):
            f = ctx.fields.get(x)
            if not f:
                continue
            groups.setdefault(part_of(s, f), []).append(x)
        for p, fids in groups.items():
            if p in by_part:
                by_part[p].append((s, fids))
    has_circ = any(s["id"].startswith("circ_") for s in secs)
    has_static = any(s["id"] == "static" for s in secs)
    placed = {"refrig": False, "static": False}
    pts = list(t.get("pattern_tables", []) or [])
    pt_placed = set()
    nonempty = [p for p in PARTS if by_part[p[0]]]
    for i, (pid, ptitle, psub) in enumerate(PARTS):
        items = by_part[pid]
        if not items:
            continue
        story += [CondPageBreak(130), Anchor(ctx, pid, PART_TITLE[pid], 1), part_banner(ptitle, psub), Spacer(1, 7)]
        for s, fids in items:
            if has_circ and not placed["refrig"] and s["id"].startswith("circ_"):
                dg = refrigeration_diagram(ctx)
                story += [CondPageBreak(200), KeepTogether([section_header("Refrigeration circuit test points"), Spacer(1, 3), dg]), Spacer(1, 8)]
                placed["refrig"] = True
            if has_static and not placed["static"] and s["id"] == "static":
                dg = static_diagram(ctx)
                story += [CondPageBreak(250), KeepTogether([section_header("Static pressure test ports"), Spacer(1, 3), dg]), Spacer(1, 8)]
                placed["static"] = True
            story += render_section(ctx, s, fids, pid)
            for k, pt in enumerate(pts):
                if k in pt_placed:
                    continue
                if any(c["field"] in fids for c in pt.get("columns", [])):
                    story += pattern_table_flow(pt)
                    pt_placed.add(k)
        # leftover pattern tables go at the end of the last part before close-out
        later = [p for p in nonempty if p[0] != "closeout"]
        if later and pid == later[-1][0]:
            for k, pt in enumerate(pts):
                if k not in pt_placed:
                    story += pattern_table_flow(pt)
                    pt_placed.add(k)
    return story


def build_template_pdf(t, path):
    ctx = Ctx(t)
    running = t["title"]
    doc = BaseDocTemplate(path, pagesize=letter, leftMargin=MARGIN_L, rightMargin=MARGIN_R, topMargin=MARGIN_T,
                          bottomMargin=MARGIN_B, title=f"{t['title']} (FA-{t['id']} v{t.get('version', '')})",
                          author="Field app handoff", subject="Printable field checklist")
    frame = Frame(MARGIN_L, MARGIN_B, FRAME_W, PAGE_H - MARGIN_T - MARGIN_B, id="f", leftPadding=0, rightPadding=0,
                  topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="p", frames=[frame])])
    doc.build(template_story(ctx), canvasmaker=make_canvas_class(t, running))
    n = len(PdfReader(path).pages)
    return n, dict(ctx.anchors)


# ---------------------------------------------------------------------------
# Master
# ---------------------------------------------------------------------------
def build_front(path, entries, build_date):
    """Cover (page 1) and table of contents (page 2). Returns link rects for the TOC page."""
    c = rl_canvas.Canvas(path, pagesize=letter)
    c.setTitle("Field checklists - master offline copy")
    # cover
    c.setFont("DVB", 24)
    c.drawString(MARGIN_L, PAGE_H - 120, "Field checklists")
    c.setFont("DV", 15)
    c.drawString(MARGIN_L, PAGE_H - 145, "Master offline copy")
    c.setLineWidth(1.4)
    c.line(MARGIN_L, PAGE_H - 158, PAGE_W - MARGIN_R, PAGE_H - 158)
    c.setFont("DV", 9.5)
    c.drawString(MARGIN_L, PAGE_H - 178, f"Built {build_date}. {len(entries)} base checklists, fill in by hand.")
    y = PAGE_H - 215
    c.setFont("DVB", 10)
    c.drawString(MARGIN_L, y, "Checklists in this copy")
    y -= 16
    for e in entries:
        c.setFont("DV", 9)
        c.drawString(MARGIN_L + 8, y, e["title"])
        c.setFillColor(GREY)
        c.drawRightString(PAGE_W - MARGIN_R, y, f"FA-{e['id']} v{e['version']}")
        c.setFillColor(colors.black)
        y -= 14
    y -= 14
    c.setFont("DVB", 10)
    c.drawString(MARGIN_L, y, "How to use")
    y -= 15
    howto = [
        "Each checklist has four parts. Every check fills OPERATIONAL and CLOSE-OUT.",
        "A comprehensive check also fills COMPREHENSIVE. A troubleshooting check fills the lines tagged T in",
        "COMPREHENSIVE and the TROUBLESHOOTING part. Each reading is printed once, as in the app.",
        "Circled numbers 1-5 mark refrigeration test points; P1, P2... mark static pressure ports.",
        "These are plain checklists. Normal values, sources and their status (verified, secondary,",
        "unverified...) are in the app and references.json, not on paper. The nameplate / IOM governs.",
    ]
    c.setFont("DV", 9)
    for ln in howto:
        c.drawString(MARGIN_L + 8, y, ln)
        y -= 13
    c.setFont("DV", 7)
    c.setFillColor(GREY)
    c.drawString(MARGIN_L, 26, "Each checklist is also provided as its own PDF.")
    c.setFillColor(colors.black)
    c.showPage()
    # TOC
    c.setFont("DVB", 16)
    c.drawString(MARGIN_L, PAGE_H - 70, "Contents")
    c.setLineWidth(1.2)
    c.line(MARGIN_L, PAGE_H - 80, PAGE_W - MARGIN_R, PAGE_H - 80)
    links = []
    y = PAGE_H - 106
    for e in entries:
        c.setFont("DVB", 10)
        title = e["title"]
        c.drawString(MARGIN_L, y, title)
        pg = str(e["start"] + 1)
        c.drawRightString(PAGE_W - MARGIN_R, y, pg)
        tw = pdfmetrics.stringWidth(title, "DVB", 10)
        pw = pdfmetrics.stringWidth(pg, "DVB", 10)
        c.setFont("DV", 10)
        c.setFillColor(RULE)
        dots_x0, dots_x1 = MARGIN_L + tw + 6, PAGE_W - MARGIN_R - pw - 6
        dw = pdfmetrics.stringWidth(". ", "DV", 10)
        if dots_x1 > dots_x0:
            c.drawString(dots_x0, y, ". " * int((dots_x1 - dots_x0) / dw))
        c.setFillColor(colors.black)
        links.append(((MARGIN_L - 2, y - 3, PAGE_W - MARGIN_R + 2, y + 11), e["start"]))
        y -= 14
        x = MARGIN_L + 14
        c.setFont("DV", 8.5)
        for pid in ("operational", "comprehensive", "troubleshooting", "closeout"):
            if pid not in e["parts"]:
                continue
            txt = f"{PART_TITLE[pid]} p. {e['parts'][pid] + 1}"
            w = pdfmetrics.stringWidth(txt, "DV", 8.5)
            c.setFillColor(colors.HexColor("#1F4E8C"))
            c.drawString(x, y, txt)
            links.append(((x - 1, y - 3, x + w + 1, y + 9), e["parts"][pid]))
            x += w + 18
        c.setFillColor(colors.black)
        y -= 21
    c.setFont("DV", 7)
    c.setFillColor(GREY)
    c.drawString(MARGIN_L, 26, "Entries are links. Page numbers are master page numbers (bottom right of each page).")
    c.showPage()
    c.save()
    return links


def build_stamps(path, n_total, first):
    c = rl_canvas.Canvas(path, pagesize=letter)
    for i in range(n_total):
        if i >= first:
            c.setFont("DVB", 8)
            c.drawRightString(PAGE_W - MARGIN_R, 26, f"Master page {i + 1}")
        c.showPage()
    c.save()


def build_master(out_dir, built, build_date, scratch):
    entries, start = [], 2
    for t, path, n, anchors in built:
        parts = {k: start + v - 1 for k, v in anchors.items() if k in ("operational", "comprehensive", "troubleshooting", "closeout")}
        entries.append({"id": t["id"], "title": t["title"], "version": t.get("version", ""), "start": start,
                        "parts": parts, "path": path, "n": n})
        start += n
    front = os.path.join(scratch, "_front.pdf")
    links = build_front(front, entries, build_date)
    w = PdfWriter()
    w.append(PdfReader(front))
    for e in entries:
        w.append(PdfReader(e["path"]), import_outline=False)
    total = len(w.pages)
    stamps = os.path.join(scratch, "_stamps.pdf")
    build_stamps(stamps, total, 1)
    sr = PdfReader(stamps)
    for i in range(1, total):
        w.pages[i].merge_page(sr.pages[i])
    toc = w.pages[1]
    annots = toc.get("/Annots")
    annots = annots.get_object() if annots is not None else ArrayObject()
    for rect, target in links:
        # Local GoTo destinations must point at the page object itself (not a page number),
        # or Acrobat ignores the link.
        link = DictionaryObject({
            NameObject("/Type"): NameObject("/Annot"),
            NameObject("/Subtype"): NameObject("/Link"),
            NameObject("/Rect"): ArrayObject([FloatObject(v) for v in rect]),
            NameObject("/Border"): ArrayObject([NumberObject(0), NumberObject(0), NumberObject(0)]),
            NameObject("/Dest"): ArrayObject([w.pages[target].indirect_reference, NameObject("/XYZ"),
                                             NullObject(), NullObject(), NullObject()]),
        })
        annots.append(w._add_object(link))
    toc[NameObject("/Annots")] = annots
    w.add_outline_item("Cover", 0)
    w.add_outline_item("Contents", 1)
    for e in entries:
        par = w.add_outline_item(e["title"], e["start"])
        for pid in ("operational", "comprehensive", "troubleshooting", "closeout"):
            if pid in e["parts"]:
                w.add_outline_item(PART_TITLE[pid], e["parts"][pid], parent=par)
    w.add_metadata({"/Title": "Field checklists - master offline copy", "/Subject": f"Built {build_date}"})
    out = os.path.join(out_dir, "MASTER-field-checklists.pdf")
    with open(out, "wb") as fh:
        w.write(fh)
    return out, entries, total


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    src, out_dir = argv[1], argv[2]
    os.makedirs(out_dir, exist_ok=True)
    scratch = os.environ.get("PDF_SCRATCH") or os.path.join(os.path.expanduser("~"), ".build_pdfs_scratch")
    os.makedirs(scratch, exist_ok=True)
    index = json.load(open(os.path.join(src, "index.json")))
    built = []
    for e in index.get("templates", []):
        t = json.load(open(os.path.join(src, e.get("file") or f"{e['id']}.json")))
        if t.get("template_kind") == "overlay" or e.get("template_kind") == "overlay" or t.get("format") != "fieldapp.template":
            continue
        path = os.path.join(out_dir, f"{t['id']}.pdf")
        n, anchors = build_template_pdf(t, path)
        built.append((t, path, n, anchors))
        print(f"{t['id']}: {n} pages")
    build_date = os.environ.get("BUILD_DATE") or datetime.date.today().isoformat()
    out, entries, total = build_master(out_dir, built, build_date, scratch)
    print(f"MASTER: {total} pages -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
