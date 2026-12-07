"""Low-level page geometry, fonts, rich text wrapping and the row objects the sheets are made of.

Every row measures itself for a width (measure) and draws itself (draw). A row that prints a template
field or asset field records its id in rec ("field:<id>" or "asset:<key>") when it is drawn, so
coverage.py can check that each id lands on paper exactly once.
"""
import os

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FONT_DIR = os.environ.get("DEJAVU_DIR", "/usr/share/fonts/truetype/dejavu")
pdfmetrics.registerFont(TTFont("DV", os.path.join(FONT_DIR, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DVB", os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")))

# ---------------------------------------------------------------- page
PW, PH = landscape(letter)            # 792 x 612 pt
ML = MR = 18
MT = 16
MB = 22
NCOL = 3
GUT = 10
COLW = (PW - ML - MR - GUT * (NCOL - 1)) / NCOL      # about 245 pt (3.4 in)
TOP = PH - MT
BOT = MB


def col_x(i):
    return ML + i * (COLW + GUT)


# ---------------------------------------------------------------- type and sizes (hard rules 4 and 5)
FS_LABEL, LD_LABEL = 7.0, 7.9       # labels: 7 pt minimum
FS_NOTE, LD_NOTE = 6.0, 7.0         # small notes, conditions, formula hints: 6 pt minimum
FS_OPT, LD_OPT = 7.0, 8.2           # choice words
FS_BOX = 8.5                        # tick box glyph
FS_SAFE, LD_SAFE = 6.5, 7.4         # bold SAFETY notes
ROW_MIN = 13.0                      # writing row pitch
TICK_MIN = 11.5                     # tick-box row pitch
NUM_W = 58.0                        # number writing space >= 0.8 in (57.6 pt)
TEXT_W = 181.0                      # text line >= 2.5 in (180 pt), or the full column
LINE_SP = 13.0                      # spacing of ruled lines (longtext)
MIN_NUM_SPACE = 57.6
MIN_TEXT_SPACE = 180.0

BLACK = colors.black
GREY = colors.HexColor("#555555")
LGREY = colors.HexColor("#8A8A8A")
LIGHT = colors.HexColor("#E6E6E6")
RULE = colors.HexColor("#9A9A9A")
DARK = colors.HexColor("#2B2B2B")
RED = colors.HexColor("#B03A2E")
ORANGE = colors.HexColor("#CA6F1E")
BLUE = colors.HexColor("#2E5C9E")

BOX = "☐"
NB = " "


def sw(text, font="DV", size=FS_LABEL):
    return pdfmetrics.stringWidth(text, font, size)


# ---------------------------------------------------------------- rich text
class Rec(list):
    """Ids drawn (for coverage) plus the writing box of each, for the app's sheet view (layout JSON)."""

    def __init__(self):
        super().__init__()
        self.boxes = []
        self.page = 1


def box(rec, rid, kind, x, y, w, h, inst=None):
    """Record a writing area in PDF points (origin bottom-left) on the current page."""
    b = getattr(rec, "boxes", None)
    if b is not None:
        b.append({"id": rid, "inst": inst, "page": rec.page, "kind": kind,
                  "x": round(x, 1), "y": round(y, 1), "w": round(w, 1), "h": round(h, 1)})


class Rich:
    """Runs of (text, font, size, color) wrapped greedily into lines. U+00A0 keeps words together."""

    def __init__(self, runs, leading):
        self.runs = [r for r in runs if r and r[0]]
        self.leading = leading
        self.lines = []
        self.h = 0
        self.w_used = 0

    def wrap(self, width):
        # items: ("s", width) breakable space, or ("w", text, font, size, color); adjacent words with no space
        # between them form one unbreakable cluster.
        items = []
        for text, font, size, color in self.runs:
            toks = text.split(" ")
            for i, tok in enumerate(toks):
                if i > 0:
                    items.append(("s", sw(" ", font, size)))
                if tok:
                    items.append(("w", tok.replace(NB, " "), font, size, color))
        clusters, cur, spaces = [], [], 0.0
        for it in items:
            if it[0] == "s":
                if cur:
                    clusters.append((spaces, cur))
                    cur, spaces = [], 0.0
                spaces += it[1]
            else:
                cur.append(it[1:])
        if cur:
            clusters.append((spaces, cur))
        lines, line, x = [], [], 0.0
        for spaces, cl in clusters:
            cw = sum(sw(t, f, s) for t, f, s, _ in cl)
            if line and x + spaces + cw > width + 0.01:
                lines.append(line)
                line, x = [], 0.0
            elif line:
                x += spaces
            for t, f, s, col in cl:
                line.append((x, t, f, s, col))
                x += sw(t, f, s)
        if line:
            lines.append(line)
        self.lines = lines
        self.h = len(lines) * self.leading
        self.w_used = max([ln[-1][0] + sw(ln[-1][1], ln[-1][2], ln[-1][3]) for ln in lines] or [0])
        return self.h

    def last_line_w(self):
        if not self.lines:
            return 0
        ln = self.lines[-1]
        return ln[-1][0] + sw(ln[-1][1], ln[-1][2], ln[-1][3])

    def baseline(self, i, y_top):
        fs = max(w[3] for w in self.lines[i]) if self.lines[i] else FS_LABEL
        return y_top - (i + 1) * self.leading + 0.23 * fs + (self.leading - fs) / 2

    def draw(self, c, x, y_top, align="left", width=None):
        for i, ln in enumerate(self.lines):
            y = self.baseline(i, y_top)
            off = 0
            if align != "left" and width is not None:
                lw = ln[-1][0] + sw(ln[-1][1], ln[-1][2], ln[-1][3])
                off = (width - lw) / 2 if align == "center" else width - lw
            for wx, t, font, size, color in ln:
                c.setFont(font, size)
                c.setFillColor(color)
                c.drawString(x + off + wx, y, t)
        c.setFillColor(BLACK)


def label_runs(text, unit=None, tag=None, unit_in_label=False, bold=False):
    runs = [(text, "DVB" if bold else "DV", FS_LABEL, BLACK)]
    if unit_in_label and unit:
        runs.append((" (" + unit.replace(" ", NB) + ")", "DV", FS_LABEL, GREY))
    if tag:
        runs.append((" (" + tag.replace(" ", NB) + ")", "DVB", FS_NOTE, GREY))
    return runs


def hline(c, x0, x1, y, w=0.6, color=BLACK):
    c.setStrokeColor(color)
    c.setLineWidth(w)
    c.line(x0, y, x1, y)


# ---------------------------------------------------------------- rows
class Row:
    keep_next = False   # keep with the next row when splitting
    ids = ()            # ids this row prints

    def measure(self, w):
        raise NotImplementedError

    def draw(self, c, x, y_top, w, rec):
        raise NotImplementedError


class Gap(Row):
    def __init__(self, h):
        self.h = h

    def measure(self, w):
        return self.h

    def draw(self, c, x, y_top, w, rec):
        pass


class SecHead(Row):
    """Small boxed section header, one line (two if the title is very long)."""
    keep_next = True

    def __init__(self, title, right="", dark=False, cont=False):
        self.title, self.right, self.dark, self.cont = title, right, dark, cont

    def clone_cont(self):
        return SecHead(self.title, self.right, self.dark, cont=True)

    def measure(self, w):
        t = self.title + (" (cont.)" if self.cont else "")
        fg = colors.white if self.dark else BLACK
        self.rr = Rich([(self.right, "DV", FS_NOTE, colors.HexColor("#DDDDDD") if self.dark else GREY)], LD_NOTE)
        self.rr.wrap(w * 0.45)
        rw = self.rr.w_used if self.right else 0
        self.rt = Rich([(t, "DVB", 7.5, fg)], 8.4)
        self.rt.wrap(w - rw - 10 - (4 if rw else 0))
        if len(self.rr.lines) > 1:
            self.rr.wrap(w * 0.6)
        self.h = max(self.rt.h, self.rr.h) + 3.0
        self.h = max(self.h, 11.4)
        return self.h + 0.8

    def draw(self, c, x, y_top, w, rec):
        y0 = y_top - 0.6
        c.setLineWidth(0.8)
        c.setStrokeColor(BLACK)
        c.setFillColor(DARK if self.dark else LIGHT)
        c.rect(x, y0 - self.h, w, self.h, stroke=1, fill=1)
        c.setFillColor(BLACK)
        self.rt.draw(c, x + 3.5, y0 - (self.h - self.rt.h) / 2)
        if self.right:
            self.rr.draw(c, x + w - 3.5 - self.rr.w_used, y0 - (self.h - self.rr.h) / 2, align="right", width=self.rr.w_used)


class SafetyRow(Row):
    keep_next = True    # stays with the reading it belongs to

    def __init__(self, text):
        self.text = text

    def measure(self, w):
        self.r = Rich([("SAFETY:", "DVB", FS_SAFE, BLACK), (" " + self.text, "DVB", FS_SAFE, BLACK)], LD_SAFE)
        self.r.wrap(w - 2)
        self.h = self.r.h + 2
        return self.h

    def draw(self, c, x, y_top, w, rec):
        self.r.draw(c, x + 1, y_top - 0.5)


class NoteRow(Row):
    def __init__(self, text, color=GREY, size=FS_NOTE, lead=LD_NOTE, bold=False):
        self.text, self.color, self.size, self.lead, self.bold = text, color, size, lead, bold

    def measure(self, w):
        self.r = Rich([(self.text, "DVB" if self.bold else "DV", self.size, self.color)], self.lead)
        self.r.wrap(w - 2)
        self.h = self.r.h + 1.5
        return self.h

    def draw(self, c, x, y_top, w, rec):
        self.r.draw(c, x + 1, y_top - 0.3)


def badge(c, x, y, text, r=5.6):
    """Black disc with white text (static port numbers P1...)."""
    c.setFillColor(BLACK)
    c.circle(x + r, y + r * 0.45, r, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont("DVB", 7)
    c.drawCentredString(x + r, y + r * 0.45 - 2.5, text)
    c.setFillColor(BLACK)


class FieldRow(Row):
    """One field: number / computed / date (line), text (line), longtext (ruled lines), or tick boxes."""

    def __init__(self, fid, f, tag="", hint="", rid=None, port=None, lines=2):
        self.fid, self.f, self.tag, self.hint = fid, f, tag, hint
        self.rid = rid or f"field:{fid}"
        self.ids = (self.rid,)
        self.port = port
        self.nlines = lines
        t = f.get("type", "text")
        if t in ("passfail", "boolean", "photo"):
            self.kind = "tick"
        elif t in ("choice", "multichoice"):
            self.kind = "choice"
        elif t == "longtext":
            self.kind = "long"
        elif t in ("text", "refrigerant"):
            self.kind = "text"
        elif t == "date":
            self.kind = "date"
        else:
            self.kind = "num"

    def _label(self):
        return label_runs(self.f["label"], tag=self.tag)

    def measure(self, w):
        k = self.kind
        self.padl = 13.5 if self.port else 0
        iw = w - self.padl
        self.hr = Rich([(self.hint, "DV", FS_NOTE, GREY)], LD_NOTE) if self.hint else None
        unit = self.f.get("unit") or ""
        self.unit = unit
        if k in ("num", "date"):
            self.uw = 0
            right = NUM_W if k == "num" else 84
            self.lw = iw - right - 5
            self.lr = Rich(label_runs(self.f["label"], unit=unit, tag=self.tag, unit_in_label=True), LD_LABEL)
            self.lr.wrap(self.lw)
            hh = self.hr.wrap(iw) if self.hr else 0
            self.lb = max(ROW_MIN, self.lr.h + 3.6)
            self.h = self.lb + (hh + 0.6 if hh else 0)
        elif k == "text":
            self.lr = Rich(self._label(), LD_LABEL)
            self.lr.wrap(iw)
            hh = self.hr.wrap(iw) if self.hr else 0
            single = len(self.lr.lines) == 1 and not self.hr
            if single and self.lr.w_used + 5 + TEXT_W <= iw:
                self.inline = True
                self.h = ROW_MIN
            else:
                self.inline = False
                self.h = self.lr.h + hh + 12.0
        elif k == "long":
            self.lr = Rich(self._label(), LD_LABEL)
            self.lr.wrap(iw)
            self.h = self.lr.h + self.nlines * LINE_SP + 1.5
        elif k == "tick":
            t = self.f.get("type")
            words = {"passfail": ["Pass", "Fail"], "boolean": ["Yes", "No"], "photo": ["Photo taken"]}[t]
            self.opts = words
            self.ow = sum(sw(BOX, "DV", FS_BOX) + 1.5 + sw(x, "DV", FS_OPT) for x in words) + 7 * (len(words) - 1)
            self.lw = iw - self.ow - 6
            self.lr = Rich(self._label(), LD_LABEL)
            self.lr.wrap(self.lw)
            self.h = max(TICK_MIN, self.lr.h + 3.6)
        else:  # choice
            runs = self._label()
            runs = list(runs)
            labs = [str(c.get("label", c.get("value"))) for c in self.f.get("choices", []) or []]
            opt = []
            for i, x in enumerate(labs):
                opt.append(("  " if i == 0 else "   ", "DV", FS_OPT, BLACK))
                opt.append((BOX, "DV", FS_BOX, BLACK))
                xs = x.replace(" ", NB) if len(x) <= 34 else x.replace(" ", NB, 1)
                opt.append((NB + xs, "DV", FS_OPT, BLACK))
            # fix: Rich splits on spaces only, so boxes and words stay together through NB
            self.lr = Rich(runs + opt, LD_OPT)
            self.lr.wrap(iw)
            self.h = max(TICK_MIN, self.lr.h + 3.2)
        return self.h

    def draw(self, c, x, y_top, w, rec):
        k = self.kind
        yb = y_top - self.h
        if self.port:
            badge(c, x, y_top - LD_LABEL - 0.6, self.port)
        x0 = x + self.padl
        iw = w - self.padl
        if k in ("num", "date"):
            ybl = y_top - self.lb
            self.lr.draw(c, x0, ybl + 3.0 + self.lr.h + 0.4)
            if self.hr:
                self.hr.draw(c, x0, ybl - 0.2)
            ly = ybl + 2.6
            if k == "num":
                hline(c, x0 + iw - NUM_W, x0 + iw, ly)
                box(rec, self.rid, "num", x0 + iw - NUM_W, ly - 1, NUM_W, ROW_MIN - 1)
            else:
                c.setFont("DV", 7.5)
                c.drawString(x0 + iw - 84, ly + 1.3, "_____ /_____ /_________")
                box(rec, self.rid, "date", x0 + iw - 84, ly - 1, 84, ROW_MIN - 1)
        elif k == "text":
            if self.inline:
                self.lr.draw(c, x0, yb + 3.0 + LD_LABEL + 0.4)
                hline(c, x0 + self.lr.w_used + 5, x0 + iw, yb + 2.6)
                box(rec, self.rid, "text", x0 + self.lr.w_used + 5, yb + 1.6, iw - self.lr.w_used - 5, ROW_MIN - 1)
            else:
                self.lr.draw(c, x0, y_top - 0.8)
                if self.hr:
                    self.hr.draw(c, x0, y_top - 0.8 - self.lr.h)
                hline(c, x0, x0 + iw, yb + 2.6)
                box(rec, self.rid, "text", x0, yb + 1.6, iw, ROW_MIN - 1)
        elif k == "long":
            self.lr.draw(c, x0, y_top - 0.8)
            y = y_top - 0.8 - self.lr.h
            ytop_lines = y
            for _ in range(self.nlines):
                y -= LINE_SP
                hline(c, x0, x0 + iw, y + 1.5)
            box(rec, self.rid, "long", x0, y + 0.5, iw, ytop_lines - y - 0.5)
        elif k == "tick":
            self.lr.draw(c, x0, yb + 2.4 + self.lr.h + 0.4)
            ox = x0 + iw - self.ow
            by = yb + 3.3
            box(rec, self.rid, "tick", ox - 2, yb + 0.5, self.ow + 2, self.h - 1)
            for i, wd in enumerate(self.opts):
                c.setFont("DV", FS_BOX)
                c.drawString(ox, by - 0.6, BOX)
                ox += sw(BOX, "DV", FS_BOX) + 1.5
                c.setFont("DV", FS_OPT)
                c.drawString(ox, by, wd)
                ox += sw(wd, "DV", FS_OPT) + 7
        else:
            self.lr.draw(c, x0, y_top - 0.6)
            box(rec, self.rid, "choice", x0, yb + 0.5, iw, self.h - 1)
        rec.append(self.rid)


class GroupRow(Row):
    """Two or three readings with one label and one unit, side by side (L1-L2 / L2-L3 / L1-L3, minimum / maximum)."""

    def __init__(self, label, unit, cells, hint=""):
        # cells: [(rid, token, tag)]
        self.label, self.unit, self.cells, self.hint = label, unit, cells, hint
        self.ids = tuple(c[0] for c in cells)

    def fits(self, w):
        n = len(self.cells)
        return w - n * (NUM_W + 3) >= (50 if n >= 3 else 62)

    def measure(self, w):
        n = len(self.cells)
        self.cw = max(NUM_W + 3, min(78, (w - 92) / n))
        self.lw = w - n * self.cw - 2
        self.lr = Rich(label_runs(self.label, unit=self.unit, unit_in_label=True), LD_LABEL)
        self.lr.wrap(self.lw)
        self.toks = []
        for rid, tok, tag in self.cells:
            r = Rich([(tok, "DV", FS_LABEL, GREY)] + ([(" (" + tag + ")", "DVB", FS_NOTE, GREY)] if tag else []), LD_LABEL)
            r.wrap(self.cw - 2)
            self.toks.append(r)
        th = max(r.h for r in self.toks)
        self.th = th
        self.h = max(ROW_MIN + th - 1, self.lr.h + 4.2)
        return self.h

    def draw(self, c, x, y_top, w, rec):
        yb = y_top - self.h
        self.lr.draw(c, x, yb + 3.0 + self.lr.h + 0.4)
        cx = x + self.lw + 2
        for (rid, tok, tag), r in zip(self.cells, self.toks):
            r.draw(c, cx + 1, y_top - 0.2, align="center", width=self.cw - 2)
            hline(c, cx + (self.cw - NUM_W) / 2, cx + (self.cw + NUM_W) / 2, yb + 2.6)
            box(rec, rid, "num", cx + 1, yb + 1.6, self.cw - 2, self.h - 2)
            rec.append(rid)
            cx += self.cw


class GridHead(Row):
    keep_next = True

    def __init__(self, labels):
        self.labels = labels

    def set_geometry(self, lw, cw):
        self.lw, self.cw = lw, cw

    def measure(self, w):
        self.h = 10.0
        return self.h

    def draw(self, c, x, y_top, w, rec):
        c.setFillColor(LIGHT)
        c.setStrokeColor(RULE)
        c.setLineWidth(0.4)
        cx = x + self.lw
        c.rect(cx, y_top - self.h, w - self.lw, self.h, stroke=1, fill=1)
        c.setFillColor(BLACK)
        c.setFont("DVB", 7)
        for lab in self.labels:
            c.drawCentredString(cx + self.cw / 2, y_top - self.h + 2.6, lab)
            cx += self.cw


class GridRow(Row):
    """One reading across repeat instances (Circuit 1 | Circuit 2). Text readings stack one full-column line per
    instance, so each text line spans the column (hard rule 4)."""

    def __init__(self, fid, f, n, tag="", hint="", rid=None, letters=None):
        self.fid, self.f, self.n, self.tag, self.hint = fid, f, n, tag, hint
        self.rid = rid or f"field:{fid}"
        self.ids = (self.rid,)
        self.letters = letters
        t = f.get("type", "text")
        self.kind = ("text" if t in ("text", "longtext", "refrigerant") else
                     "tick" if t in ("passfail", "boolean", "photo") else
                     "choice" if t in ("choice", "multichoice") else "num")

    def set_geometry(self, lw, cw):
        self.lw, self.cw = lw, cw

    def measure(self, w):
        unit = self.f.get("unit") or ""
        runs = label_runs(self.f["label"], unit=unit, tag=self.tag, unit_in_label=True)
        if self.kind == "text":
            self.lr = Rich(runs, LD_LABEL)
            self.lr.wrap(w)
            self.hr = Rich([(self.hint, "DV", FS_NOTE, GREY)], LD_NOTE) if self.hint else None
            hh = self.hr.wrap(w) if self.hr else 0
            self.h = self.lr.h + hh + self.n * ROW_MIN + 1
            return self.h
        self.cell = None
        if self.kind == "choice":
            from words import is_trend, choice_labels
            labs = choice_labels(self.f)
            if is_trend(self.f):
                self.cell = "H     N     L"
            else:
                joined = " / ".join(labs)
                if sw(joined, "DV", FS_OPT) <= self.cw - 4:
                    self.cell = joined
                else:
                    letters = "abcdefghijklmnop"
                    leg = []
                    for i, lb in enumerate(labs):
                        leg.append((("  " if i else " ") + letters[i] + NB, "DVB", FS_OPT, BLACK))
                        leg.append((lb.replace(" ", NB) if len(lb) < 22 else lb, "DV", FS_OPT, BLACK))
                    runs = runs + [(":", "DV", FS_LABEL, BLACK)] + leg
                    self.cell = " ".join(letters[i] for i in range(len(labs)))
                    if sw(self.cell, "DV", FS_OPT) > self.cw - 4:
                        self.cell = f"circle a–{letters[len(labs) - 1]}"
        elif self.kind == "tick":
            self.cell = {"passfail": "P      F", "boolean": "Y      N", "photo": BOX}[self.f.get("type")]
        self.lr = Rich(runs, LD_LABEL)
        self.lr.wrap(self.lw - 3)
        self.hr = Rich([(self.hint, "DV", FS_NOTE, GREY)], LD_NOTE) if self.hint else None
        hh = self.hr.wrap(w - 3) if self.hr else 0
        self.lb = max(ROW_MIN if self.kind == "num" else TICK_MIN, self.lr.h + 3.6)
        self.h = self.lb + (hh + 1.0 if hh else 0)
        return self.h

    def draw(self, c, x, y_top, w, rec):
        yb = y_top - self.h
        if self.kind == "text":
            self.lr.draw(c, x, y_top - 0.5)
            y = y_top - 0.5 - self.lr.h
            if self.hr:
                self.hr.draw(c, x, y)
                y -= self.hr.h
            for i in range(self.n):
                y -= ROW_MIN
                c.setFont("DVB", 7)
                c.setFillColor(GREY)
                c.drawString(x + 2, y + 3.4, str(i + 1))
                c.setFillColor(BLACK)
                hline(c, x + 10, x + w, y + 2.6)
                box(rec, self.rid, "text", x + 10, y + 1.6, w - 10, ROW_MIN - 1, inst=i + 1)
            rec.append(self.rid)
            return
        ybl = y_top - self.lb
        self.lr.draw(c, x, ybl + 3.0 + self.lr.h + 0.4)
        if self.hr:
            self.hr.draw(c, x + 1, ybl - 0.3)
        # cell borders over the label block; the hint runs full width beneath
        c.setStrokeColor(RULE)
        c.setLineWidth(0.4)
        cx = x + self.lw
        for i in range(self.n):
            c.line(cx, ybl, cx, y_top)
            cx += self.cw
        c.line(x + w, ybl, x + w, y_top)
        c.line(x, yb, x + w, yb)
        cx = x + self.lw
        for i in range(self.n):
            box(rec, self.rid, self.kind, cx + 1, ybl + 0.5, self.cw - 2, y_top - ybl - 1, inst=i + 1)
            if self.kind == "num":
                hline(c, cx + (self.cw - NUM_W) / 2, cx + (self.cw + NUM_W) / 2, ybl + 2.6)
            else:
                c.setFont("DV", FS_OPT if self.cell != BOX else FS_BOX)
                c.drawCentredString(cx + self.cw / 2, ybl + 3.4, self.cell)
            cx += self.cw
        rec.append(self.rid)


class TableBlock(Row):
    """Rows-mode repeat (steps, sensors): a numbered table with blank rows. Used full width."""

    def __init__(self, fields, rows, ctx_hint=None, rids=None):
        self.fields, self.rows = fields, rows
        self.hints = ctx_hint or {}
        self.rids = rids
        self.ids = tuple(rids)

    def min_width(self):
        need = 16
        for f in self.fields:
            need += MIN_TEXT_SPACE + 4 if f.get("type") in ("text", "longtext") else NUM_W + 6
        return need

    def measure(self, w):
        weights = [3.2 if f.get("type") in ("text", "longtext") else 1 for f in self.fields]
        avail = w - 16
        self.cws = [avail * x / sum(weights) for x in weights]
        self.heads = []
        for f, cw in zip(self.fields, self.cws):
            runs = [(f["label"], "DVB", 7, BLACK)]
            if f.get("unit"):
                runs.append((" (" + f["unit"] + ")", "DV", FS_LABEL, GREY))
            if self.hints.get(f["id"]):
                runs.append(("  " + self.hints[f["id"]], "DV", FS_NOTE, GREY))
            r = Rich(runs, 8.0)
            r.wrap(cw - 4)
            self.heads.append(r)
        self.hh = max(r.h for r in self.heads) + 3
        self.h = self.hh + self.rows * ROW_MIN + 1
        return self.h

    def draw(self, c, x, y_top, w, rec):
        c.setFillColor(LIGHT)
        c.setStrokeColor(RULE)
        c.setLineWidth(0.4)
        c.rect(x, y_top - self.hh, w, self.hh, stroke=1, fill=1)
        c.setFillColor(BLACK)
        cx = x + 16
        for r, cw in zip(self.heads, self.cws):
            r.draw(c, cx + 2, y_top - 1.5)
            cx += cw
        y = y_top - self.hh
        for i in range(self.rows):
            y -= ROW_MIN
            c.setFont("DVB", 7)
            c.setFillColor(GREY)
            c.drawString(x + 3, y + 3.4, str(i + 1))
            c.setFillColor(BLACK)
            cx = x + 16
            for j, cw in enumerate(self.cws):
                hline(c, cx + 3, cx + cw - 3, y + 2.6)
                f = self.fields[j]
                kind = "text" if f.get("type") in ("text", "longtext") else "num"
                box(rec, self.rids[j], kind, cx + 2, y + 1.6, cw - 4, ROW_MIN - 1, inst=i + 1)
                cx += cw
        c.setStrokeColor(RULE)
        cx = x + 16
        for cw in self.cws[:-1]:
            cx += cw
            c.line(cx, y_top - self.hh, cx, y)
        for rid in self.rids:
            rec.append(rid)


class DrawRow(Row):
    """A drawing (diagram) given as a callable fn(c, x, y_top, w) with a fixed height."""

    def __init__(self, h, fn):
        self.h, self.fn = h, fn

    def measure(self, w):
        return self.h

    def draw(self, c, x, y_top, w, rec):
        self.fn(c, x, y_top, w)
