#!/usr/bin/env python3
"""Build printable/ for phase 3: the three re-built bases plus the master offline copy of all 12.

Uses phase 2's tools/build_pdfs.py unchanged (imported, never edited) and adds, for templates that
declare components (schema 1.2.0):
  - page-1 header: "System tag" in place of one asset tag / make / model / serial, because each
    unit has its own nameplate;
  - one nameplate block per unit (Outdoor unit, Indoor unit, Condensing unit, ...); a repeating unit
    (evaporators) gets one column per unit, like the circuit grids;
  - a "System data" block for keys that belong to the whole system (tons, refrigerant, metering...);
  - each section header names the unit it belongs to, on the right;
  - the "Units worked on this visit" condition is not printed on every section (the tech fills only
    the units worked on), and "type is X or not entered" prints as "X (or type not recorded)".
Templates without components print exactly as in phase 2.

Run:  python3 tools/build_pdfs_p3.py      (phase 1 and phase 2 folders must sit next to this one)
Writes printable/<3 changed bases>.pdf and printable/MASTER-field-checklists.pdf. The other 9 single
PDFs are unchanged from phase 2 (field-app-phase2/printable/).
"""
import copy
import json
import os
import shutil
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P1 = os.path.join(os.path.dirname(ROOT), "field-app-handoff")
P2 = os.path.join(os.path.dirname(ROOT), "field-app-phase2")
P1C, P2C, P3C = (os.path.join(P1, "checklists"), os.path.join(P2, "checklists"), os.path.join(ROOT, "checklists"))
sys.path.insert(0, os.path.join(P2, "tools"))
import build_pdfs as bp  # noqa: E402

from reportlab.platypus import CondPageBreak, Paragraph, Spacer, Table, TableStyle  # noqa: E402
from reportlab.lib import colors  # noqa: E402

SCOPE_FIELD = "jb_scope"
_orig_cond_words = bp.cond_words
_orig_render = bp.render_section
_orig_header = bp.header_block
_orig_asset = bp.asset_block


# ---------------------------------------------------------------- conditions on paper
def _refs_scope(c):
    if not isinstance(c, dict):
        return False
    if c.get("field") == SCOPE_FIELD:
        return True
    for k in ("all", "any"):
        if k in c:
            return all(_refs_scope(x) for x in c[k])
    return False


def strip_scope(c):
    """Drop the 'Units worked on this visit' parts of a condition; None if nothing is left."""
    if c is None or _refs_scope(c):
        return None
    for k in ("all", "any"):
        if k in c:
            rest = [strip_scope(x) for x in c[k]]
            rest = [x for x in rest if x is not None]
            if not rest:
                return None
            return rest[0] if len(rest) == 1 else {k: rest}
    return c


def _type_is_words(ctx, c):
    """{'any': [X empty, X eq/in v]} -> 'Label: v (or type not recorded)'."""
    xs = c.get("any") or []
    if len(xs) != 2:
        return None
    emp = [x for x in xs if x.get("op") == "empty"]
    hit = [x for x in xs if x.get("op") in ("eq", "in")]
    if len(emp) != 1 or len(hit) != 1 or emp[0].get("field") != hit[0].get("field"):
        return None
    return _leaf_words(ctx, hit[0]) + " (or type not recorded)"


def _phase_of_unit_words(c):
    """Each branch picks one unit and tests its phase with the same value (CRAC compressor) -> '3-phase'."""
    vals = set()
    for b in c.get("any") or []:
        ph = [x for x in _leaves(b) if x.get("field", "").endswith(".phase") and x.get("op") == "eq"]
        if "all" not in b or len(ph) != 1:
            return None
        vals.add(str(ph[0]["value"]))
    return f"{vals.pop()}-phase" if len(vals) == 1 else None


def p3_cond_words(ctx, c):
    if c is None:
        return ""
    c = strip_scope(c)
    if c is None:
        return ""
    if "any" in c:
        w = _type_is_words(ctx, c) or _phase_of_unit_words(c)
        if w:
            return w
        return " or ".join(p3_cond_words(ctx, x) for x in c["any"])
    if "all" in c:
        return " and ".join(w for w in (p3_cond_words(ctx, x) for x in c["all"]) if w)
    return _leaf_words(ctx, c)


def _leaf_words(ctx, c):
    """Name the unit when a condition reads a unit's key: 'Unit type: Heat pump' -> 'Outdoor unit type: Heat pump'."""
    w = _orig_cond_words(ctx, c)
    name = c.get("field", "")
    key = name[6:] if name.startswith("asset:") else ""
    a = ctx.assets.get(key) if key else None
    comps = {x["role"]: x["label"] for x in ctx.t.get("components", [])}
    if not a or a.get("component") not in comps:
        return w
    unit, lab = comps[a["component"]], ctx.short(name, 60)
    if not w.startswith(lab) or unit.lower() in lab.lower():
        return w
    if lab.startswith("Unit "):
        return unit + w[4:]
    return f"{unit} {lab[:1].lower()}{lab[1:]}" + w[len(lab):]


# ---------------------------------------------------------------- sections
def _unit_label(ctx, sec):
    comps = {c["role"]: c for c in ctx.t.get("components", [])}
    role = sec.get("component")
    if not role:
        # a section shown only when one unit is in scope, without its own component (e.g. evaporator fans)
        sc = sec.get("show_if")
        for leaf in _leaves(sc):
            if leaf.get("field") == SCOPE_FIELD and leaf.get("op") == "in":
                roles = [v for v in leaf.get("value", []) if v in comps]
                if len(roles) == 1:
                    role = roles[0]
    return comps[role]["label"] if role in comps else ""


def _leaves(c):
    if not isinstance(c, dict):
        return []
    out = []
    for k in ("all", "any"):
        for x in c.get(k, []):
            out += _leaves(x)
    if "field" in c:
        out.append(c)
    return out


def p3_render_section(ctx, sec, fids, part, extra_note=""):
    if not ctx.t.get("components"):
        return _orig_render(ctx, sec, fids, part, extra_note)
    unit = _unit_label(ctx, sec)
    s2 = dict(sec)
    s2["show_if"] = strip_scope(sec.get("show_if"))
    if s2["show_if"] is None:
        s2.pop("show_if")
    note = (unit + ("  " + extra_note if extra_note else "")) if unit else extra_note
    return _orig_render(ctx, s2, fids, part, note)


# ---------------------------------------------------------------- page 1
def p3_header_block(ctx):
    """Phase 2 header_block with the per-unit identity moved to the nameplate blocks."""
    t = ctx.t
    if not t.get("components"):
        return _orig_header(ctx)
    out = []
    top = Table([[Paragraph(bp.esc(t["title"]), bp.ST_TITLE),
                  Paragraph(f"<b>FA-{bp.esc(t['id'])} v{bp.esc(t.get('version', ''))}</b><br/>Field checklist", bp.ST_FORMID)]],
                colWidths=[bp.FRAME_W * 0.72, bp.FRAME_W * 0.28])
    top.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "BOTTOM"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                             ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("LINEBELOW", (0, 0), (-1, 0), 1.2, colors.black),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    out += [top, Spacer(1, 6)]
    units = " + ".join(c["label"] for c in t["components"])
    pairs = [("Company / Tech", "Date"), ("Site", "Site contact / phone"), ("System tag", "Elevation (ft)")]
    if "refrigerant" in ctx.assets:
        pairs.append(("Refrigerant", ""))
    data = [[Paragraph(bp.esc(a), bp.ST_HDR), "", Paragraph(bp.esc(b), bp.ST_HDR), ""] for a, b in pairs]
    tb = Table(data, colWidths=[86, bp.FRAME_W / 2 - 86 - 8, 104, bp.FRAME_W / 2 - 104 + 8], rowHeights=[21] * len(data))
    st = [("VALIGN", (0, 0), (-1, -1), "BOTTOM"), ("LEFTPADDING", (0, 0), (-1, -1), 2),
          ("LINEBELOW", (1, 0), (1, -1), 0.6, colors.black)]
    for i, (a, b) in enumerate(pairs):
        if b:
            st.append(("LINEBELOW", (3, i), (3, i), 0.6, colors.black))
    tb.setStyle(TableStyle(st))
    out += [tb, Spacer(1, 3),
            Paragraph(bp.esc(f"This system has more than one unit ({units}). Each unit's make, model, serial and tag go in its "
                             "own nameplate block below; fill the sections for the units worked on this visit."), bp.ST_SMALL),
            Spacer(1, 6)]
    mode = Paragraph("Mode:&nbsp;&nbsp; ☐ Troubleshooting&nbsp;&nbsp;&nbsp; ☐ Comprehensive&nbsp;&nbsp;&nbsp; ☐ Operational", bp.ST_MODE)
    legend = Paragraph("Operational: OPERATIONAL + CLOSE-OUT. Comprehensive: add COMPREHENSIVE. Troubleshooting: add lines tagged T "
                       "and TROUBLESHOOTING. Tags: T = Troubleshooting, C = Comprehensive, O = Operational.", bp.ST_SMALL)
    box = Table([[mode], [legend]], colWidths=[bp.FRAME_W])
    box.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.9, colors.black), ("LEFTPADDING", (0, 0), (-1, -1), 6),
                             ("TOPPADDING", (0, 0), (0, 0), 5), ("BOTTOMPADDING", (0, -1), (-1, -1), 5)]))
    out += [box, Spacer(1, 8)]
    return out


def _asset_as_field(a, per_label=True):
    lab = a["label"]
    if per_label and a.get("per_instance_of"):
        lab += f" (each {a['per_instance_of'].replace('_', ' ')})"
    return {"id": a["key"], "label": lab,
            "type": {"integer": "number", "refrigerant": "text"}.get(a.get("type"), a.get("type", "text")),
            "unit": a.get("unit"), "choices": a.get("choices"), "show_if": None}


def p3_asset_block(ctx):
    t = ctx.t
    if not t.get("components"):
        return _orig_asset(ctx)
    out = []
    by_role = {}
    system = []
    for a in t.get("asset_fields", []):
        if a["key"] == "refrigerant" or a.get("type") == "refrigerant":
            continue
        (by_role.setdefault(a["component"], []) if a.get("component") else system).append(a)
    for comp in t["components"]:
        items = by_role.get(comp["role"], [])
        if not items:
            continue
        title = f"Nameplate: {comp['label']}"
        rep = comp.get("repeat")
        if rep:
            # one column per unit, as the circuit grids; per-compressor keys of a repeating unit do not occur here
            pctx = bp.Ctx(t)
            pctx.fields = {a["key"]: _asset_as_field(a, per_label=a.get("per_instance_of") != rep.get("group")) for a in items}
            sec = {"id": f"nameplate_{comp['role']}", "title": title, "modes": ["troubleshooting", "comprehensive", "operational"],
                   "repeat": {"label": rep.get("label") or comp["label"], "min": rep.get("min"), "max": rep.get("max")}}
            body, _ = bp.grid_section(pctx, sec, [a["key"] for a in items], "operational")
            out += [CondPageBreak(80), bp.section_header(bp.esc(title), "Fill once per unit; the app keeps these on the asset"),
                    Spacer(1, 3)] + body + [Spacer(1, 7)]
        else:
            cells = [(bp.FieldCell(ctx, _asset_as_field(a)), False) for a in items]
            out += [CondPageBreak(80), bp.section_header(bp.esc(title), "Fill once; the app keeps these on the asset"),
                    bp.two_col(cells), Spacer(1, 7)]
    if system:
        cells = [(bp.FieldCell(ctx, _asset_as_field(a)), False) for a in system]
        out += [CondPageBreak(80), bp.section_header("System data", "Whole system; fill once"), bp.two_col(cells), Spacer(1, 7)]
    return out


bp.cond_words = p3_cond_words
bp.render_section = p3_render_section
bp.header_block = p3_header_block
bp.asset_block = p3_asset_block


# ---------------------------------------------------------------- build
def main():
    idx1 = json.load(open(os.path.join(P1C, "index.json")))
    src_dir = tempfile.mkdtemp(prefix="p3pdf-src-")
    out_dir = tempfile.mkdtemp(prefix="p3pdf-out-")
    scratch = tempfile.mkdtemp(prefix="p3pdf-scratch-")
    changed = []
    try:
        entries = []
        for e in idx1["templates"]:
            f = e.get("file") or f"{e['id']}.json"
            for d, tag in ((P3C, "phase 3"), (P2C, "phase 2"), (P1C, "phase 1")):
                if os.path.exists(os.path.join(d, f)):
                    shutil.copy(os.path.join(d, f), os.path.join(src_dir, f))
                    break
            t = json.load(open(os.path.join(src_dir, f)))
            entries.append({"id": t["id"], "version": t["version"], "file": f})
            if tag == "phase 3":
                changed.append(t["id"])
            print(f"{t['id']:30s} {t['version']}  from {tag}")
        json.dump({"format": "fieldapp.template_index", "templates": entries}, open(os.path.join(src_dir, "index.json"), "w"))
        os.environ["PDF_SCRATCH"] = scratch
        os.environ.setdefault("BUILD_DATE", "2026-12-06")
        rc = bp.main(["build_pdfs.py", src_dir, out_dir])
        if rc:
            return rc
        dest = os.path.join(ROOT, "printable")
        os.makedirs(dest, exist_ok=True)
        for name in [f"{i}.pdf" for i in changed] + ["MASTER-field-checklists.pdf"]:
            shutil.copy(os.path.join(out_dir, name), os.path.join(dest, name))
            print("shipped printable/" + name)
        return 0
    finally:
        for d in (src_dir, out_dir, scratch):
            shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
