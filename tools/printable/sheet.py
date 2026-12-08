"""One template -> one dense landscape PDF.

Layout: landscape letter, 3 columns. Page 1 carries a one-line title, the header lines, the tag legend, the job
band and (refrigeration templates) the circuit panel: the Emerson-style diagram with the five test-point reading
blocks around it. Everything else flows down the columns in template order. The last page ends with the
close-out band (steps table, findings). Every field / asset field row records its id when drawn (sheet.rec).
"""
import re

from reportlab.lib import colors
from reportlab.pdfgen import canvas as rl_canvas

import diagrams as D
from layout import (BLACK, BOT, COLW, DARK, FS_LABEL, FS_NOTE, GREY, GUT, LD_LABEL, LD_NOTE, LIGHT, ML, MR, NCOL,
                    NUM_W, PH, PW, RULE, TOP, DrawRow, FieldRow, Gap, GridHead, GridRow, GroupRow, NoteRow, Rich, Row,
                    Rec, SafetyRow, SecHead, TableBlock, box, col_x, hline, sw)
from words import SCOPE_FIELD, Ctx, Tags, formula_hint, leaves, strip_scope

CLOSEOUT = ("steps", "findings")
TEST_POINTS = {"circ_discharge": 1, "circ_condenser": 2, "circ_liquid": 3, "circ_evap": 4, "circ_suction": 5}
CIRCLED = {1: "①", 2: "②", 3: "③", 4: "④", 5: "⑤"}
# circuit panel on page 1: column -> section ids (the diagram heads the middle column)
PANEL = [["circ_design", "circ_discharge", "circ_suction"], ["@diagram", "circ_evap"], ["circ_condenser", "circ_liquid"]]
STEP_ROWS = 5
FOOT_NOTE = "Plain checklist. Normal values, sources and status are in the app (references.json)."
MODE_NOTE = ("Troubleshooting sheet: covers every reading and check of the Operational and Comprehensive checks in the "
             "app. Fill what applies; mark lines not checked n/a.")
EPS = 0.01
PARALLEL = (r"^(L\d(-(L\d|ground))?|T\d-T\d|[CSR]-[CSR]|dry bulb|wet bulb|dry|wet|minimum|maximum|min|max|"
            r"inlet|outlet|entering|leaving|supply|return|high|low)$")


def rows_mode(sec):
    rep = sec.get("repeat") or {}
    return bool(rep) and (rep.get("max") or 4) >= 10 and len(sec.get("fields", [])) <= 4


# ---------------------------------------------------------------- pattern table (column width)
class PatternRow(Row):
    """Diagnostic pattern table in one column; the column labels are turned 90 degrees so the problem names
    keep the width."""
    MARK = {"high": "H", "normal": "N", "low": "L", "any": "–"}
    CW = 15.5

    def __init__(self, pt):
        self.pt = pt

    def measure(self, w):
        cols = self.pt.get("columns", [])
        self.lw = w - self.CW * len(cols)
        self.hh = max(sw(c["label"], "DVB", 7) for c in cols) + 6
        self.tr = Rich([(self.pt.get("title", ""), "DV", FS_NOTE, GREY)], LD_NOTE)
        self.tr.wrap(self.lw - 6)
        self.hh = max(self.hh, self.tr.h + LD_LABEL + 6)
        self.lines = []
        for r in self.pt.get("rows", []):
            lab = r["label"] + (" †" if r.get("status") == "conflicting" else "")
            rr = Rich([(lab, "DV", FS_LABEL, BLACK)], LD_LABEL)
            rr.wrap(self.lw - 4)
            self.lines.append((rr, max(10.4, rr.h + 2.2), r))
        self.h = self.hh + sum(x[1] for x in self.lines) + 0.5
        return self.h

    def draw(self, c, x, y_top, w, rec):
        cols = self.pt.get("columns", [])
        c.setFillColor(LIGHT)
        c.setStrokeColor(RULE)
        c.setLineWidth(0.4)
        c.rect(x + self.lw, y_top - self.hh, w - self.lw, self.hh, stroke=1, fill=1)
        c.setFillColor(BLACK)
        c.setFont("DV", FS_LABEL)
        c.setFillColor(GREY)
        c.drawString(x + 2, y_top - self.hh + 3, "Problem")
        self.tr.draw(c, x + 2, y_top - 2)
        c.setFillColor(BLACK)
        cx = x + self.lw
        for col in cols:
            c.saveState()
            c.translate(cx + self.CW / 2 + 2.5, y_top - self.hh + 3)
            c.rotate(90)
            c.setFont("DVB", 7)
            c.drawString(0, 0, col["label"])
            c.restoreState()
            cx += self.CW
        y = y_top - self.hh
        hline(c, x, x + w, y, 0.4, RULE)
        for rr, h, r in self.lines:
            rr.draw(c, x + 2, y - (h - rr.h) / 2)
            cx = x + self.lw
            for col in cols:
                c.setFont("DV", 7.5)
                c.drawCentredString(cx + self.CW / 2, y - h / 2 - 2.6, self.MARK.get(r.get("cells", {}).get(col["field"]), "–"))
                cx += self.CW
            y -= h
            hline(c, x, x + w, y, 0.4, RULE)
        c.setStrokeColor(RULE)
        c.setLineWidth(0.4)
        cx = x + self.lw
        for _ in cols:
            c.line(cx, y_top, cx, y)
            cx += self.CW
        c.line(x + w, y_top, x + w, y)


class BandHead(Row):
    """Section header drawn across a band of several columns."""
    keep_next = True

    def __init__(self, head):
        self.head = head

    def measure(self, w):
        return self.head.measure(w)

    def draw(self, c, x, y_top, w, rec):
        self.head.draw(c, x, y_top, w, rec)


# ---------------------------------------------------------------- flow
class Region:
    def __init__(self, page, col, x, ytop, ybot, w=COLW):
        self.page, self.col, self.x, self.ytop, self.ybot, self.w = page, col, x, ytop, ybot, w


def chains_of(rows):
    out, cur = [], []
    for r in rows:
        cur.append(r)
        if not r.keep_next:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


_MCACHE = {}


def mh(r, w):
    k = (id(r), round(w, 2))
    v = _MCACHE.get(k)
    if v is None or v[0] is not r:
        v = (r, r.measure(w))
        _MCACHE[k] = v
    return v[1]


def flow(sections, regions, cont=True, start_need=100):
    """Place sections (lists of rows) into regions (an iterator). Returns (placements, last region, y, overflow)."""
    placed = []
    overflow = []
    reg = next(regions)
    y = reg.ytop

    def advance():
        nonlocal reg, y
        reg = next(regions)
        y = reg.ytop

    for rows in sections:
        if not rows:
            continue
        head = rows[0] if isinstance(rows[0], SecHead) else None
        chs = chains_of(rows)
        hs = [sum(mh(r, reg.w) for r in ch) for ch in chs]
        total = sum(hs)
        need = total if total <= start_need else sum(hs[:2])
        guard = 0
        while y - need < reg.ybot - EPS and guard < 200:
            if y < reg.ytop - EPS or reg.ytop - reg.ybot < hs[0] - EPS:
                advance()
                guard += 1
                continue
            break
        cur_grid = None
        for k, ch in enumerate(chs):
            h = sum(mh(r, reg.w) for r in ch)
            if y - h < reg.ybot - EPS:
                if y >= reg.ytop - EPS and reg.ytop - reg.ybot >= TOP - BOT - 1:
                    overflow.append(ch)          # taller than a whole page column: placed anyway
                else:
                    advance()
                    while reg.ytop - reg.ybot < h - EPS and reg.ytop - reg.ybot < TOP - BOT - 1:
                        advance()
                    if cont and head is not None and k > 0:
                        hc = head.clone_cont()
                        hh = mh(hc, reg.w)
                        placed.append((reg, y, hc))
                        y -= hh
                        g = getattr(ch[0], "grid", None)
                        if g is not None:
                            gh = mh(g, reg.w)
                            placed.append((reg, y, g))
                            y -= gh
            for r in ch:
                rh = mh(r, reg.w)
                placed.append((reg, y, r))
                y -= rh
                if isinstance(r, GridHead):
                    cur_grid = r
    return placed, reg, y, overflow


def column_regions(p1_tops, floors, first_page=1):
    p = first_page
    while True:
        for i in range(NCOL):
            top = p1_tops[i] if p == 1 else TOP
            yield Region(p, i, col_x(i), top, floors.get(p, BOT))
        p += 1


def fixed_regions(boxes):
    for b in boxes:
        yield b
    while True:          # never reached when sized right; overflow lands off the band
        yield Region(boxes[-1].page, boxes[-1].col, boxes[-1].x, boxes[-1].ytop, -10000, boxes[-1].w)


# ---------------------------------------------------------------- the sheet
class Sheet:
    def __init__(self, t):
        self.t = t
        self.ctx = Ctx(t)
        self.F = self.ctx.fields
        self.tags = Tags(self.ctx)
        self.secs = {s["id"]: s for s in t.get("sections", [])}
        self.comps = {c["role"]: c for c in t.get("components", []) or []}
        self.rec = Rec()
        self.groups = []      # for the build log
        sfids = set(self.F)
        self.ports, self.port_style = D.static_ports(sfids) if "static" in self.secs else ({}, None)
        self.has_circ = any(s.startswith("circ_") for s in self.secs)
        self.form = f"FA-{t['id']} v{t.get('version', '')}"

    # ------------------------------------------------ words
    def unit_label(self, sec):
        role = sec.get("component")
        if not role:
            for leaf in leaves(sec.get("show_if")):
                if leaf.get("field") == SCOPE_FIELD and leaf.get("op") == "in":
                    roles = [v for v in leaf.get("value", []) if v in self.comps]
                    if len(roles) == 1:
                        role = roles[0]
        return self.comps[role]["label"] if role in self.comps else ""

    def ftag(self, f):
        return self.tags.tag(f.get("show_if")) if f.get("show_if") else ""

    def hint(self, f, names=None):
        if f.get("type") == "computed" and f.get("compute"):
            return formula_hint(self.ctx, f, names)
        return ""

    def sec_head(self, sec, extra=""):
        n = TEST_POINTS.get(sec["id"])
        title = (CIRCLED[n] + " " if n else "") + sec["title"]
        right = [x for x in (self.unit_label(sec), extra) if x]
        sc = strip_scope(sec.get("show_if"))
        if sc is not None:
            tg = self.tags.tag(sc)
            if tg:
                right.append(f"only ({tg})")
        return SecHead(title, "  ·  ".join(right))

    # ------------------------------------------------ grouping (phase grids, DB / WB, min / max)
    def group_at(self, fids, i):
        for n in (3, 2):
            cand = fids[i:i + n]
            if len(cand) < n:
                continue
            fs = [self.F[x] for x in cand]
            if any(f.get("type") not in ("number", "integer") for f in fs):
                continue
            if len({f.get("unit") or "" for f in fs}) != 1 or any(x in self.ports for x in cand):
                continue
            if any(f.get("safety") for f in fs[1:]):
                continue
            words = [f["label"].split() for f in fs]
            p = 0
            while all(len(w) > p for w in words) and len({w[p] for w in words}) == 1:
                p += 1
            s = 0
            while all(len(w) > p + s for w in words) and len({w[-1 - s] for w in words}) == 1:
                s += 1
            while s and not words[0][len(words[0]) - s].startswith("("):
                s -= 1
            mids = [w[p:len(w) - s] for w in words]
            if p < 1 or any(not m or len(m) > 3 or len(" ".join(m)) > 22 for m in mids):
                continue
            toks = [" ".join(m) for m in mids]
            digits_only = len({re.sub(r"\d", "#", x) for x in toks}) == 1
            if not (digits_only or all(re.match(PARALLEL, x, re.I) for x in toks)):
                continue
            label = " ".join(words[0][:p] + words[0][len(words[0]) - s:])
            cells = [(f"field:{x}", " ".join(m), self.ftag(f)) for x, f, m in zip(cand, fs, mids)]
            g = GroupRow(label, fs[0].get("unit"), cells)
            if not g.fits(COLW):
                continue
            pre = [SafetyRow(fs[0]["safety"])] if fs[0].get("safety") else []
            self.groups.append((label, [c[1] for c in cells]))
            return pre + [g], n
        return None, 0

    # ------------------------------------------------ sections -> rows
    def plain_rows(self, sec, fids, names=None):
        rows = []
        i = 0
        while i < len(fids):
            grp, n = self.group_at(fids, i)
            if grp:
                rows += grp
                i += n
                continue
            fid = fids[i]
            f = self.F[fid]
            if f.get("safety"):
                rows.append(SafetyRow(f["safety"]))
            rows.append(FieldRow(fid, f, self.ftag(f), self.hint(f, names), port=self.ports.get(fid)))
            i += 1
        return rows

    def grid_rows(self, label, n, items, rid_prefix="field:"):
        """items: [(id, field-like dict)] -> GridHead + GridRows for n units."""
        heads = [f"{label} {i}" for i in range(1, n + 1)]
        cw = max(NUM_W + 2, max(sw(h, "DVB", 7) for h in heads) + 5)
        lw = COLW - n * cw
        gh = GridHead(heads)
        gh.set_geometry(lw, cw)
        rows = [gh]
        for key, f in items:
            if f.get("safety"):
                sr = SafetyRow(f["safety"])
                sr.grid = gh
                rows.append(sr)
            gr = GridRow(key, f, n, self.ftag(f), self.hint(f), rid=rid_prefix + key)
            gr.set_geometry(lw, cw)
            gr.grid = gh
            rows.append(gr)
        return rows

    def section_rows(self, sec, extra=""):
        fids = [x for x in sec.get("fields", []) if x in self.F]
        head = self.sec_head(sec, extra)
        rep = sec.get("repeat")
        if rep:
            n = min(max(rep.get("min") or 1, 2), rep.get("max") or 4, 4)
            return [head] + self.grid_rows(rep.get("label") or "Unit", n, [(x, self.F[x]) for x in fids])
        rows = [head]
        names = None
        if sec["id"] == "static" and self.ports:
            names = dict(self.ports)
            block = [DrawRow(D.static_h(self.port_style), lambda c, x, y, w: D.static_diagram(c, x, y, w, self.ports, self.port_style)),
                     NoteRow(D.STATIC_HOOKUP, color=BLACK), NoteRow(D.STATIC_STEPS), NoteRow(D.STATIC_READ)]
            for r in block:
                r.keep_next = True     # drawing, hookup, steps and the first reading stay in one column
            rows += block
        return rows + self.plain_rows(sec, fids, names)

    # ------------------------------------------------ nameplates
    @staticmethod
    def asset_field(a, per_label=True):
        lab = a["label"]
        if per_label and a.get("per_instance_of"):
            lab += f" (each {a['per_instance_of'].replace('_', ' ')})"
        return {"id": a["key"], "label": lab,
                "type": {"integer": "number", "refrigerant": "text"}.get(a.get("type"), a.get("type", "text")),
                "unit": a.get("unit"), "choices": a.get("choices")}

    def nameplate_sections(self):
        out = []
        assets = [a for a in self.t.get("asset_fields", []) if not (a["key"] == "refrigerant" or a.get("type") == "refrigerant")]
        if not self.comps:
            if assets:
                rows = [SecHead("Nameplate and asset data", "fill once; kept on the asset")]
                rows += [FieldRow(a["key"], self.asset_field(a), rid=f"asset:{a['key']}") for a in assets]
                out.append(rows)
            return out
        by_role, system = {}, []
        for a in assets:
            (by_role.setdefault(a["component"], []) if a.get("component") else system).append(a)
        for comp in self.t["components"]:
            items = by_role.get(comp["role"], [])
            if not items:
                continue
            rep = comp.get("repeat")
            if rep:
                n = min(max(rep.get("min") or 1, 2), rep.get("max") or 4, 4)
                rows = [SecHead(f"Nameplate: {comp['label']}", "fill once per unit; kept on the asset")]
                rows += self.grid_rows(rep.get("label") or comp["label"], n,
                                       [(a["key"], self.asset_field(a, a.get("per_instance_of") != rep.get("group"))) for a in items],
                                       rid_prefix="asset:")
            else:
                rows = [SecHead(f"Nameplate: {comp['label']}", "fill once; kept on the asset")]
                rows += [FieldRow(a["key"], self.asset_field(a), rid=f"asset:{a['key']}") for a in items]
            out.append(rows)
        if system:
            rows = [SecHead("System data", "whole system; fill once")]
            rows += [FieldRow(a["key"], self.asset_field(a), rid=f"asset:{a['key']}") for a in system]
            out.append(rows)
        return out

    # ------------------------------------------------ build all rows (tags fill as rows are made)
    def build_rows(self):
        secs = self.t.get("sections", [])
        self.job = None
        self.panel = None
        flow_secs = []
        tail_tables = []
        pinned = set()
        if self.has_circ:
            pinned = {x for col in PANEL for x in col if x in self.secs}
        for s in secs:
            if s["id"] == "job":
                fids = [x for x in s.get("fields", []) if x in self.F]
                self.job = (SecHead(s["title"]), self.plain_rows(s, fids))
        if self.has_circ:
            cols = []
            for col in PANEL:
                rows_col = []
                for sid in col:
                    if sid == "@diagram":
                        rows_col.append([SecHead("Refrigeration circuit test points ① to ⑤", "pressure + line temp at the same point"),
                                         DrawRow(D.CIRCUIT_H + 3, lambda c, x, y, w: D.circuit_diagram(c, x, y, w))])
                    elif sid in self.secs:
                        rows_col.append(self.section_rows(self.secs[sid]))
                cols.append(rows_col)
            self.panel = cols
            for sid in ("circ_pattern",):
                if sid in self.secs:
                    flow_secs.append(self.section_rows(self.secs[sid]))
            pts = list(self.t.get("pattern_tables", []) or [])
            for pt in pts:
                flow_secs.append(self.pattern_rows(pt))
            if "circ_refrig_log" in self.secs:
                flow_secs.append(self.section_rows(self.secs["circ_refrig_log"]))
            pinned |= {"circ_pattern", "circ_refrig_log"}
            self.pts_done = True
        flow_secs += self.nameplate_sections()
        for s in secs:
            sid = s["id"]
            if sid == "job" or sid in pinned or sid in CLOSEOUT:
                continue
            if rows_mode(s):
                tail_tables.append(s)
                continue
            flow_secs.append(self.section_rows(s))
        if not self.has_circ:
            for pt in self.t.get("pattern_tables", []) or []:
                flow_secs.append(self.pattern_rows(pt))
        self.flow_secs = flow_secs
        # tail: rows-mode tables (not steps), then steps + findings
        self.tail_tables = []
        for s in tail_tables:
            fids = [x for x in s.get("fields", []) if x in self.F]
            fs = [self.F[x] for x in fids]
            hints = {f["id"]: self.hint(f) for f in fs if self.hint(f)}
            self.tail_tables.append((self.sec_head(s), TableBlock(fs, 6, hints, [f"field:{x}" for x in fids])))
        self.steps = None
        if "steps" in self.secs:
            s = self.secs["steps"]
            fids = [x for x in s.get("fields", []) if x in self.F]
            fs = [self.F[x] for x in fids]
            self.steps = (self.sec_head(s), TableBlock(fs, STEP_ROWS, {}, [f"field:{x}" for x in fids]))
        self.findings = None
        if "findings" in self.secs:
            self.findings = self.section_rows(self.secs["findings"])

    def pattern_rows(self, pt):
        foot = ("H high, N normal, L low, – any. Compare your H / N / L marks with each row; the closest rows are things to "
                "check, not a diagnosis.")
        if any(r.get("status") == "conflicting" for r in pt.get("rows", [])):
            foot = "† sources disagree on this row; see the app notes. " + foot
        return [SecHead("Diagnostic pattern table"),
                PatternRow(pt), NoteRow(foot)]

    # ------------------------------------------------ header band (page 1)
    def header_items(self):
        has_ref = "refrigerant" in self.ctx.assets
        if self.comps:
            rows = [[("Company / Tech", "t"), ("Site", "t"), ("Site contact / phone", "t")],
                    [("System tag", "t"), ("Refrigerant", "ref") if has_ref else None, ("Elevation", "ft"), ("Date", "d")]]
        else:
            rows = [[("Company / Tech", "t"), ("Site", "t"), ("Site contact / phone", "t")],
                    [("Asset tag", "t"), ("Make", "t"), ("Model", "t")],
                    [("Serial", "t"), ("Refrigerant", "ref") if has_ref else None, ("Elevation", "ft"), ("Date", "d")]]
        return [[x for x in r if x] for r in rows]

    def header_height(self, w):
        self.title_h = 17
        legend = self.tags.legend()
        runs = [("Tags: ", "DVB", FS_NOTE, BLACK),
                ("a line or section marked (tag) applies only when the tag holds. ", "DV", FS_NOTE, GREY)]
        for i, (tg, lg) in enumerate(legend):
            runs.append(((" · " if i else "") + tg.replace(" ", " ") + " ", "DVB", FS_NOTE, BLACK))
            runs.append(("= " + lg, "DV", FS_NOTE, GREY))
        note = MODE_NOTE
        if self.comps:
            units = " + ".join(c["label"] for c in self.t["components"])
            note += (f" This system has more than one unit ({units}): each unit's make, model, serial and tag go in its own "
                     "nameplate block; fill the sections for the units worked on this visit.")
        self.mode_r = Rich([(note, "DV", FS_NOTE, GREY)], LD_NOTE)
        self.mode_r.wrap(w)
        self.leg_r = Rich(runs, LD_NOTE) if legend else None
        hl = self.leg_r.wrap(w) if legend else 0
        self.hrows = self.header_items()
        return self.title_h + self.mode_r.h + 2 + len(self.hrows) * 15 + 2 + hl + 4

    def draw_header(self, c, y):
        t = self.t
        x0, x1 = ML, PW - MR
        right = f"{self.form}  ·  Troubleshooting sheet"
        room = x1 - x0 - sw(right, "DVB", 8) - 14
        fs = 13.0
        while fs > 9 and sw(t["title"], "DVB", fs) > room:
            fs -= 0.25
        c.setFont("DVB", fs)
        c.setFillColor(BLACK)
        c.drawString(x0, y - 12.5, t["title"])
        c.setFont("DVB", 8)
        c.drawRightString(x1, y - 12.5, right)
        hline(c, x0, x1, y - 16, 1.2)
        y -= self.title_h
        self.mode_r.draw(c, x0, y)
        y -= self.mode_r.h + 2
        for row in self.hrows:
            widths = []
            for lab, kind in row:
                lw = sw(lab + (" (ft)" if kind == "ft" else ""), "DV", FS_LABEL) + 4
                line = {"t": 182, "ref": 120, "ft": NUM_W, "d": 92}[kind]
                widths.append((lab, kind, lw, line))
            total = sum(a[2] + a[3] for a in widths)
            gap = (x1 - x0 - total) / max(1, len(widths) - 1) if len(widths) > 1 else 0
            if len(widths) < 4:
                # stretch the text lines to fill the band
                extra = (x1 - x0 - total - 14 * (len(widths) - 1)) / len(widths)
                widths = [(a, k, lw, ln + extra) for a, k, lw, ln in widths]
                gap = 14
            x = x0
            yb = y - 12.5
            for lab, kind, lw, line in widths:
                c.setFont("DV", FS_LABEL)
                c.setFillColor(BLACK)
                c.drawString(x, yb + 2.2, lab + (" (ft)" if kind == "ft" else ""))
                hline(c, x + lw, x + lw + line, yb + 1.2)
                if kind == "d":
                    c.setFont("DV", 7)
                    c.setFillColor(LGREY_)
                    c.drawCentredString(x + lw + line / 2, yb + 2.4, "/            /")
                    c.setFillColor(BLACK)
                if kind == "ref":
                    self.rec.append("asset:refrigerant")
                    box(self.rec, "asset:refrigerant", "text", x + lw, yb, line, 11)
                x += lw + line + gap
            y -= 15
        y -= 2
        if self.leg_r:
            self.leg_r.draw(c, x0, y)

    # ------------------------------------------------ job band and circuit panel (page 1)
    def job_band(self, ytop):
        """Returns (placements, height). The job section's rows balanced over 3 columns under one header."""
        if not self.job:
            return [], 0
        head, rows = self.job
        bw = PW - ML - MR
        hh = head.measure(bw)
        lo, hi = 10.0, 600.0
        best = None
        for _ in range(30):
            mid = (lo + hi) / 2
            boxes = [Region(1, i, col_x(i), ytop - hh, ytop - hh - mid) for i in range(NCOL)]
            pl, reg, y, ov = flow([rows], fixed_regions(boxes), cont=False, start_need=0)
            if reg.ybot > -1000 and not ov:
                hi = mid
                best = pl
            else:
                lo = mid
        pl = [(Region(1, -1, ML, ytop, ytop - hh, bw), ytop, BandHead(head))] + best
        return pl, hh + hi + 4

    def panel_layout(self, ytop):
        """Circuit panel: each column stacks its sections from ytop. Returns (placements, column bottoms)."""
        pls, bottoms = [], []
        for i, col in enumerate(self.panel):
            y = ytop
            reg = Region(1, i, col_x(i), ytop, BOT)
            for rows in col:
                for r in rows:
                    h = r.measure(COLW)
                    pls.append((reg, y, r))
                    y -= h
                y -= 4
            bottoms.append(y)
        return pls, bottoms

    # ------------------------------------------------ tail band (last page)
    def tail_parts(self, ytop):
        """Lay out the tail from ytop. Returns (placements, height)."""
        bw = PW - ML - MR
        pls = []
        y = ytop
        for head, tb in self.tail_tables:
            band = Region(0, -1, ML, y, BOT, bw)
            h1 = head.measure(bw)
            pls.append((band, y, BandHead(head)))
            y -= h1
            h2 = tb.measure(bw)
            pls.append((band, y, tb))
            y -= h2 + 5
        if not (self.steps or self.findings):
            return pls, ytop - y
        w2 = 2 * COLW + GUT
        top = y
        sh = 0
        if self.steps:
            head, tb = self.steps
            band = Region(0, -1, ML, y, BOT, w2)
            h1 = head.measure(w2)
            pls.append((band, y, BandHead(head)))
            h2 = tb.measure(w2)
            pls.append((band, y - h1, tb))
            sh = h1 + h2 + 4
        if not self.findings:
            return pls, ytop - (top - sh)
        lo, hi = 20.0, 560.0
        best = None
        for _ in range(30):
            mid = (lo + hi) / 2
            bottom = top - max(mid, sh + 13)
            st = top - sh if self.steps else top
            boxes = [Region(0, 0, col_x(0), st, bottom), Region(0, 1, col_x(1), st, bottom),
                     Region(0, 2, col_x(2), top, bottom)]
            pl, reg, yy, ov = flow([self.findings], fixed_regions(boxes), cont=True, start_need=0)
            if reg.ybot > -1000 and not ov:
                hi = mid
                best = (pl, bottom)
            else:
                lo = mid
        pls += best[0]
        return pls, ytop - best[1]

    # ------------------------------------------------ layout
    def layout(self):
        self.build_rows()
        bw = PW - ML - MR
        hh = self.header_height(bw)
        y = TOP - hh
        job_pl, jh = self.job_band(y)
        y -= jh
        pin_pl = []
        if self.panel:
            pin_pl, bottoms = self.panel_layout(y)
            tops = [b - 2 for b in bottoms]
        else:
            tops = [y] * NCOL
        _, th = self.tail_parts(500)
        th += 6
        pl, reg, yend, ov = flow(self.flow_secs, column_regions(tops, {}))
        last = reg.page
        lo_f = BOT + th
        p2, r2, y2, o2 = flow(self.flow_secs, column_regions(tops, {last: lo_f}))
        base = {}
        if r2.page != last:
            # the tail does not fit under the last page's columns: share that page's content with the tail page,
            # so both pages fill to about the same depth (no page holding the close-out band alone)
            ptop = max(tops) if last == 1 else TOP
            used = sum((tops[i] if last == 1 else TOP) - min([y - mh(r, rg.w) for rg, y, r in pl
                                                                  if rg.page == last and rg.col == i] or [ptop])
                       for i in range(NCOL))
            d = (used + 3 * th) / 6.0
            f_l = max(BOT, ptop - d)
            p3, r3, _, _ = flow(self.flow_secs, column_regions(tops, {last: f_l, last + 1: lo_f}))
            if r3.page == last + 1:
                base = {last: f_l}
                last += 1
            else:
                base = {last: BOT}
                last += 1
        # balance the last page: highest floor that still fits, preferring the fewest "(cont.)" pieces there
        floor_min = lo_f
        top_l = max(tops) if last == 1 else TOP
        cands = []
        f = floor_min
        while f < top_l:
            p2, r2, y2, o2 = flow(self.flow_secs, column_regions(tops, {**base, last: f}))
            if r2.page == last:
                cands.append((self.small_pieces(p2, last), -f, p2))
            f += 3.0
        if not cands:
            cands = [(0, 0, flow(self.flow_secs, column_regions(tops, {**base, last: floor_min}))[0])]
        cands.sort(key=lambda x: (x[0], x[1]))
        pl = cands[0][2]
        bottoms = [min([y - mh(r, rg.w) for rg, y, r in pl if rg.page == last and rg.col == i]
                       or [(tops[i] if last == 1 else TOP) + 6]) for i in range(NCOL)]
        if last == 1 and self.panel:
            bottoms = [min(b, t) for b, t in zip(bottoms, tops)]
        tail_top = min(bottoms) - 6
        tail_pl, _ = self.tail_parts(tail_top)
        self.pages = last
        self.p1 = [("header", TOP)]
        self.job_pl, self.pin_pl, self.flow_pl, self.tail_pl, self.tail_page = job_pl, pin_pl, pl, tail_pl, last
        self.overflow = ov
        self.closeout_page = last
        return last

    @staticmethod
    def small_pieces(pl, page, min_h=30.0):
        """Section pieces on a page shorter than min_h below their header (orphans / widows)."""
        cols = {}
        for rg, y, r in pl:
            if rg.page == page:
                cols.setdefault(rg.col, []).append((y, r))
        bad = 0
        for items in cols.values():
            pieces = []
            for y, r in items:
                if isinstance(r, SecHead):
                    pieces.append([y, y - mh(r, COLW), r.cont])
                elif pieces:
                    pieces[-1][1] = y - mh(r, COLW)
            for i, (ytop, ybot, cont) in enumerate(pieces):
                content = ytop - ybot
                if content < min_h + 14 and (cont or i == len(pieces) - 1):
                    bad += 1
        return bad

    # ------------------------------------------------ render
    def render(self, path):
        n = self.layout()
        c = rl_canvas.Canvas(path, pagesize=(PW, PH))
        c.setTitle(f"{self.t['title']} ({self.form})")
        c.setAuthor("Field app handoff")
        c.setSubject("Printable field checklist")
        tid = self.t["id"]
        for p in range(1, n + 1):
            self.rec.page = p
            if p == 1:
                c.bookmarkPage(f"{tid}_start")
                c.addOutlineEntry(self.t["title"], f"{tid}_start", level=0)
                c.addOutlineEntry("Troubleshooting", f"{tid}_start", level=1)
                self.draw_header(c, TOP)
                for reg, y, r in self.job_pl + self.pin_pl:
                    r.measure(reg.w)
                    r.draw(c, reg.x, y, reg.w, self.rec)
            if p == self.tail_page:
                c.bookmarkPage(f"{tid}_closeout")
                c.addOutlineEntry("Close-out", f"{tid}_closeout", level=1)
                for reg, y, r in self.tail_pl:
                    r.measure(reg.w)
                    r.draw(c, reg.x, y, reg.w, self.rec)
            for reg, y, r in self.flow_pl:
                if reg.page == p:
                    r.measure(reg.w)
                    r.draw(c, reg.x, y, reg.w, self.rec)
            self.footer(c, p, n)
            c.showPage()
        c.save()
        self.write_layout(path, n)
        return n, {"start": 1, "troubleshooting": 1, "closeout": self.tail_page}

    def write_layout(self, path, n):
        """<sheet>.layout.json: every writing box (PDF points, origin bottom-left) for the app's sheet view."""
        import json as _json
        out = {"format": "fieldapp.sheet_layout", "version": 1, "template": self.t["id"], "template_version": self.t.get("version", ""),
               "page_w": PW, "page_h": PH, "pages": n, "boxes": self.rec.boxes}
        with open(path[:-4] + ".layout.json", "w") as fh:
            _json.dump(out, fh, separators=(",", ":"))

    def footer(self, c, p, n):
        c.setStrokeColor(RULE)
        c.setLineWidth(0.5)
        c.line(ML, 17, PW - MR, 17)
        left = f"{self.form}  ·  page {p} of {n}"
        fw = sw(FOOT_NOTE, "DV", 6.5)
        if p > 1 and ML + sw(self.t["title"] + "  ·  " + left, "DV", 7) + 18 + fw <= PW - MR - 80:
            left = self.t["title"] + "  ·  " + left
        c.setFont("DV", 7)
        c.setFillColor(BLACK)
        c.drawString(ML, 8.5, left)
        c.setFont("DV", 6.5)
        c.setFillColor(GREY)
        lw = sw(left, "DV", 7)
        fx = max(ML + lw + 18, PW - MR - 80 - sw(FOOT_NOTE, "DV", 6.5))
        c.drawString(fx, 8.5, FOOT_NOTE)
        c.setFillColor(BLACK)


LGREY_ = colors.HexColor("#8A8A8A")


def build_sheet(t, path):
    s = Sheet(t)
    n, anchors = s.render(path)
    return s, n, anchors
