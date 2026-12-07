#!/usr/bin/env python3
"""Build static HTML mocks of the split-system check screen for APP-DENSITY-SPEC.md.

    python3 tools/app-mock/mockgen.py data/templates docs/app-density

Writes:
  check-after.html   the compact layout from APP-DENSITY-SPEC.md
  check-before.html  an emulation of the current CheckScreen.kt sizes, for the count
  asset-after.html   compact per-unit nameplate cards (split system + walk-in evaporators)

1 CSS px = 1 dp. The state comes from the URL hash: #empty (fresh check) or
#filled (placeholder entries). Placeholder entries ("00.0", "Text") show layout
only; they are not readings, targets or limits.

Layout only: reads the template, never changes it. Field visibility uses a fixed
scenario (SCENARIO below) and the template's own show_if conditions.
"""
import html
import json
import os
import re
import sys

MODE = "troubleshooting"

# A residential single-phase split AC with a gas furnace, TXV, one circuit,
# one compressor, tech-entered choices still empty. Stated in the mock header.
SCENARIO = {
    "asset:outdoor.type": "condensing_unit",
    "asset:outdoor.phase": "1",
    "asset:indoor.phase": "1",
    "asset:indoor.type": "furnace_gas",
    "asset:indoor.heat_type": "induced",
    "asset:metering_device": "txv",
}
SCENARIO_TEXT = ("Scenario: split AC (cooling only) with gas furnace, single phase, "
                 "induced-draft furnace, TXV, 1 circuit, 1 compressor, troubleshooting mode.")

E = html.escape

# ---------------------------------------------------------------- text measurement (decisions are baked
# into the HTML so it renders the same with or without JavaScript; DejaVu Sans is what these renders use)
from PIL import ImageFont

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
_fonts = {}
W = 412            # screen width in dp; set by build()


def _font(size, bold=False):
    k = (size, bold)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(FONT_DIR + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), size)
    return _fonts[k]


def text_w(text, size, bold=False):
    return _font(size, bold).getlength(text)


def n_lines(text, size, width, bold=False, extra=0):
    """Greedy word wrap line count; extra = width of an inline item after the text."""
    sp = text_w(" ", size, bold)
    n, cur = 1, 0.0
    for w in text.split():
        wl = text_w(w, size, bold)
        if cur == 0:
            cur = wl
        elif cur + sp + wl <= width:
            cur += sp + wl
        else:
            n, cur = n + 1, wl
    if extra and cur + extra > width:
        n += 1
    return n


def content_w():
    return W - 24


# ---------------------------------------------------------------- conditions
def cond_ok(c, values):
    if c is None:
        return True
    if "all" in c:
        return all(cond_ok(x, values) for x in c["all"])
    if "any" in c:
        return any(cond_ok(x, values) for x in c["any"])
    if "not" in c:
        return not cond_ok(c["not"], values)
    v = values.get(c["field"])
    op = c["op"]
    empty = v is None or v == "" or v == []
    if op == "empty":
        return empty
    if op == "not_empty":
        return not empty
    if empty:
        return False
    if op == "eq":
        return str(v) == str(c["value"])
    if op == "ne":
        return str(v) != str(c["value"])
    if op == "in":
        return str(v) in [str(x) for x in c["value"]]
    if op == "not_in":
        return str(v) not in [str(x) for x in c["value"]]
    try:
        a, b = float(v), float(c["value"])
    except (TypeError, ValueError):
        return False
    return {"gt": a > b, "gte": a >= b, "lt": a < b, "lte": a <= b}.get(op, False)


def visible_sections(t):
    fb = {f["id"]: f for f in t["fields"]}
    out = []
    for s in t["sections"]:
        if MODE not in s.get("modes", []):
            continue
        if not cond_ok(s.get("show_if"), SCENARIO):
            continue
        fields = [fb[i] for i in s["fields"]
                  if MODE in fb[i].get("modes", s.get("modes", []))
                  and cond_ok(fb[i].get("show_if"), SCENARIO)]
        if fields:
            out.append((s, fields))
    return out


# ---------------------------------------------------------------- grouping (spec section 4)
TAIL_MAX = 14


def _common_prefix(lists):
    n = 0
    for col in zip(*lists):
        if all(w == col[0] for w in col):
            n += 1
        else:
            break
    return n


def _balanced(text):
    depth = 0
    for ch in text:
        depth += {"(": 1, ")": -1}.get(ch, 0)
        if depth < 0:
            return False
    return depth == 0


def group_split(labels):
    """Return (caption, tails) for a run of labels, or None. Spec 4.2."""
    r = _group_split(labels)
    if r and (not _balanced(r[0]) or not all(_balanced(x) for x in r[1])):
        return None                                   # spec 4.2 rule 5: never cut a bracket in two
    return r


def _group_split(labels):
    words = [l.split() for l in labels]
    p = _common_prefix(words)
    if p == 0:
        return None
    tails = [" ".join(w[p:]) for w in words]
    if all(0 < len(x) <= TAIL_MAX for x in tails) and len(set(tails)) == len(tails):
        return " ".join(words[0][:p]), tails
    rev = [list(reversed(w[p:])) for w in words]
    s = _common_prefix(rev)
    if s == 0:
        return None
    mids = [" ".join(w[p:len(w) - s]) for w in words]
    if all(0 < len(x) <= TAIL_MAX and len(x.split()) <= 2 for x in mids) and len(set(mids)) == len(mids):
        return " ".join(words[0][:p] + words[0][len(words[0]) - s:]), mids
    return None


def arg_ids(f):
    ids = set()
    for a in (f.get("compute") or {}).get("args", []):
        if isinstance(a, str) and not a.startswith(("asset:", "setting:", "table:")):
            ids.update(x for x in re.split(r"[+\-*/ ]+", a) if x)
    return ids


def plan_rows(fields):
    """Spec rows for one section: list of ('field', f) | ('group', members, caption, tails, readout)."""
    rows, i = [], 0
    while i < len(fields):
        f = fields[i]
        best = None
        if f["type"] in ("number", "integer"):
            for j in range(min(len(fields), i + 4), i + 1, -1):
                run = fields[i:j]
                if any(x["type"] not in ("number", "integer") for x in run):
                    continue
                if len({x.get("unit") for x in run}) != 1:
                    continue
                sp = group_split([x["label"] for x in run])
                if sp:
                    best = (run, sp)
                    break
        if best:
            run, (cap, tails) = best
            j = i + len(run)
            if all(re.fullmatch(r"[A-Z]\d", x) for x in tails):
                # spec 4.2 rule 6: a phase set (L1, L2, L3) is never split between a plain row and a group
                sib = re.compile(re.escape(cap) + r" [A-Z]\d\b")
                nbrs = [fields[k] for k in (i - 1, j) if 0 <= k < len(fields)]
                if any(n["type"] in ("number", "integer") and n.get("unit") == run[0].get("unit")
                       and sib.match(n["label"]) for n in nbrs):
                    best = None
        if best:
            j = i + len(run)
            readout = None
            if j < len(fields) and fields[j]["type"] == "computed":
                ids = arg_ids(fields[j])
                if len(ids) >= 2 and ids <= {x["id"] for x in run}:
                    readout = fields[j]
                    j += 1
            rows.append(("group", run, cap, tails, readout))
            i = j
        else:
            rows.append(("field", f))
            i += 1
    return rows


# ---------------------------------------------------------------- shared bits
def num_width(unit):
    n = len(unit or "")
    return 104 if n <= 3 else 120 if n <= 5 else 144


def has_info(f):
    return any(f.get(k) for k in ("help", "target", "compute", "safety", "asset_link", "auto_from", "source_refs"))


def unit_label(t, role):
    for c in t.get("components", []):
        if c["role"] == role:
            return c["label"]
    return role


PH = "00.0"   # placeholder entry for filled state
TX = "Text"

CHROME = """
<div class="status">9:41</div>
<div class="appbar"><span class="back">&#8592;</span><div class="ttl" style="width:{TTLW}px"><div class="t1">Unit tag</div>
<div class="t2">Split system &middot; 2026-12-07 &middot; site elevation</div></div><span class="act">&#9636;</span><span class="act">&#8942;</span></div>
<div class="modes"><span class="mchip on">Troubleshooting</span><span class="mchip">Comprehensive</span><span class="mchip">Operational</span></div>
"""

BASE_CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#d9dbe0;font-family:Roboto,'DejaVu Sans',sans-serif;color:#1b1b1f}
.page{display:flex;gap:24px;padding:16px;align-items:flex-start;flex-wrap:wrap}
.phone{background:#fdfbff;display:flex;flex-direction:column;
 box-shadow:0 2px 12px rgba(0,0,0,.25);overflow:hidden;position:relative}
.status{height:24px;font-size:12px;line-height:24px;padding:0 16px;background:#fdfbff}
.appbar{height:64px;display:flex;align-items:center;padding:0 4px;gap:4px}
.appbar .back,.appbar .act{width:48px;height:48px;display:flex;align-items:center;justify-content:center;font-size:20px;color:#44474e}
.appbar .ttl{flex:1;min-width:0}.t1{font-size:22px;line-height:28px}.t2{font-size:12px;line-height:16px;color:#44474e;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.modes{height:48px;display:flex;align-items:center;gap:6px;padding:0 8px;overflow:hidden}
.mchip{height:32px;line-height:30px;padding:0 12px;border:1px solid #79747e;border-radius:8px;font-size:12px;white-space:nowrap}
.mchip.on{background:#d3e3fd;border-color:#d3e3fd}
.list{flex:1;overflow-y:auto;position:relative;scrollbar-width:none}
.list::-webkit-scrollbar{display:none}
.gesture{height:24px;display:flex;align-items:center;justify-content:center}
.gesture span{width:108px;height:4px;border-radius:2px;background:#1b1b1f;opacity:.5}
.note{max-width:420px;font-size:13px;line-height:18px;color:#1b1b1f}
.note h2{font-size:16px;margin:0 0 6px}.note p{margin:0 0 8px}
.i{display:inline-block;width:12px;height:12px;line-height:10px;border:1px solid #1F4E79;border-radius:6px;color:#1F4E79;font-size:9px;font-weight:700;text-align:center;margin-left:4px;vertical-align:0}
"""


def page(title, css, body, state="filled"):
    """Static page. The body class carries the state; the hash (#empty / #filled) switches it in a browser."""
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{E(title)}</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>{BASE_CSS}{css}</style></head>
<body class="{state}">{body}
<script>if(location.hash)document.body.className=location.hash.slice(1);</script>
</body></html>"""


# ================================================================= AFTER
AFTER_CSS = """
.sh{height:48px;display:flex;align-items:center;gap:4px;padding:0 4px 0 0;background:#e3e9f1;position:relative}
.sh .rt{position:absolute;top:0;height:48px;display:flex;align-items:center;justify-content:flex-end;gap:4px}
.sh .chev{width:40px;height:48px;display:flex;align-items:center;justify-content:center;color:#1F4E79;font-size:14px}
.sh .tt{flex:none;min-width:0;font-weight:600;font-size:15px;line-height:20px;color:#1F4E79;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sh .cnt{font-size:12px;color:#44474e;padding:0 4px;white-space:nowrap}
.sh .bar{position:absolute;left:0;right:0;bottom:0;height:2px;background:#c4c6d0}
.sh .bar i{display:block;height:2px;background:#1F4E79}
.sh .ib{width:48px;height:48px;display:flex;align-items:center;justify-content:center;color:#1F4E79;font-size:18px}
.sdesc{height:20px;padding:2px 12px 2px 44px;font-size:12px;line-height:16px;color:#44474e;white-space:nowrap;overflow:hidden;border-bottom:1px solid #e4e2e6}
.uh{height:48px;display:flex;align-items:center;gap:4px;padding:0 12px 0 0;background:#e1e2e8;margin-top:0}
.uh .chev{width:40px;display:flex;justify-content:center;color:#44474e;font-size:14px}
.uh .tt{flex:1;min-width:0;font-size:13px;font-weight:500;letter-spacing:.5px;text-transform:uppercase;color:#44474e;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.uh .cnt{font-size:12px;color:#44474e}
.row{display:flex;align-items:center;gap:8px;min-height:48px;padding:4px 12px;border-bottom:1px solid #e4e2e6}
.row.comp{min-height:40px}
.lab{flex:1;min-width:0;font-size:14px;line-height:18px}
.lab .pill{display:inline-block;height:16px;line-height:14px;font-size:10px;padding:0 5px;border:1px solid #79747e;border-radius:8px;color:#44474e;margin-left:6px;vertical-align:1px}
.slot{height:40px;display:flex;align-items:center;justify-content:flex-end;flex:none}
.num{height:40px;display:flex;align-items:center;border:1px solid #79747e;border-radius:4px;padding:0 8px;gap:4px;background:#fff}
.num .v{flex:1;text-align:right;font-size:16px}
.num .u{font-size:12px;color:#44474e;white-space:nowrap}
.num.link{border-style:dashed}
.num.link::before{content:'\\26AD';font-size:12px;color:#1F4E79}
.cval{height:32px;display:flex;align-items:center;justify-content:flex-end;gap:4px;padding:0 8px;background:#eef0f5;border-radius:4px;flex:none}
.cval .v{font-size:16px;font-weight:500}.cval .u{font-size:12px;color:#44474e}
.seg{display:flex;height:40px;border:1px solid #79747e;border-radius:20px;overflow:hidden;flex:none}
.seg span{display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:500;border-left:1px solid #79747e;padding:0 6px;white-space:nowrap}
.seg span:first-child{border-left:0}
.filled .seg span.fon{background:#d3e3fd}
.filled .seg.pf span.fon{background:#2E7D32;color:#fff}
.dd{height:40px;display:flex;align-items:center;border:1px solid #79747e;border-radius:4px;padding:0 8px;gap:6px;font-size:14px;background:#fff;flex:none;max-width:100%}
.dd .v{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:#1b1b1f}
.dd .v.ph{color:#74777f}.dd .a{color:#44474e;font-size:12px}
.txt{height:40px;display:flex;align-items:center;border:1px solid #79747e;border-radius:4px;padding:0 8px;font-size:14px;background:#fff;flex:1;min-width:0}
.row.text .slot{flex:1;min-width:0}
.area{min-height:64px;border:1px solid #79747e;border-radius:4px;padding:8px;font-size:14px;line-height:20px;background:#fff;width:100%}
.btn{height:40px;display:flex;align-items:center;padding:0 14px;border:1px solid #79747e;border-radius:20px;font-size:13px;font-weight:500;color:#1F4E79}
.sw{width:52px;height:32px;border-radius:16px;border:2px solid #79747e;position:relative;background:#e1e2e8;flex:none}
.sw::after{content:'';position:absolute;left:6px;top:6px;width:16px;height:16px;border-radius:8px;background:#79747e}
.sw.on{background:#1F4E79;border-color:#1F4E79}.sw.on::after{left:auto;right:4px;top:2px;width:24px;height:24px;border-radius:12px;background:#fff}
.sww{font-size:12px;color:#44474e;width:24px;text-align:right}
.row.stack{flex-wrap:wrap;padding-top:6px}
.row.stack .lab{flex-basis:100%}
.row.stack .slot{margin-left:auto}
.row.stack.full .slot{flex-basis:100%;justify-content:stretch}
.row.stack.full .slot>*{flex:1}
.chips{display:flex;flex-wrap:wrap;column-gap:4px;flex-basis:100%}
.chips span{height:48px;display:flex;align-items:center}
.chips b{height:32px;min-width:48px;display:flex;align-items:center;justify-content:center;padding:0 12px;border:1px solid #79747e;border-radius:8px;font-size:13px;font-weight:400}
.chips b.on{background:#d3e3fd;border-color:#d3e3fd}
.safe{display:flex;gap:6px;padding:4px 12px 4px 9px;border-left:3px solid #C62828;background:#fdecea;color:#b3261e;font-size:12px;line-height:16px;font-weight:600}
.grp{padding:2px 12px 4px;border-bottom:1px solid #e4e2e6}
.grp .cap{display:flex;align-items:center;gap:8px;min-height:24px;font-size:14px;line-height:18px}
.grp .cap .c{flex:1;min-width:0}
.grp.stack .cap{display:block;min-height:24px;white-space:nowrap}
.grp.stack .cap .c{display:inline-block;vertical-align:middle;white-space:normal;padding:3px 0}
.grp.stack .cap .ro{display:inline-block;vertical-align:middle;text-align:right;margin-left:8px;line-height:18px}
.grp.stack .cap.rol{min-height:18px}
.grp.stack .cap.rol .ro{margin-left:0}
.grp .ro{font-size:12px;color:#44474e;white-space:nowrap}.grp .ro b{font-size:14px;font-weight:500;color:#1b1b1f;margin-left:4px}
.cells{display:flex;gap:8px}
.cell{flex:none;height:54px;display:flex;flex-direction:column;justify-content:flex-end}
.cell .tl{font-size:11px;line-height:14px;color:#44474e;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;padding-left:2px}
.cell .num{height:40px}
.grp.beside{display:flex;align-items:center;gap:8px}
.grp.beside .cap{flex:1;min-width:0}
.grp.beside .cells{flex:none}
.grp.beside .cell{flex:none}
.spstrip{height:96px;margin:4px 12px;border:1px dashed #9aa0a6;border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:12px;color:#5f6368;text-align:center;padding:0 12px}
.asset{border-bottom:1px solid #e4e2e6}
.asset .hd{height:48px;display:flex;align-items:center;gap:4px;padding-right:4px}
.asset .hd .tt{flex:1;font-size:15px;font-weight:600;color:#1F4E79}
.asset .hd .chev{width:40px;display:flex;justify-content:center;color:#1F4E79;font-size:14px}
.asset .tb{height:48px;display:flex;align-items:center;padding:0 12px;font-size:14px;font-weight:500;color:#1F4E79}
.asset .ln{padding:0 12px 0 40px;font-size:13px;line-height:20px;color:#44474e;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.asset .ln:last-child{padding-bottom:8px}
.steps-h{display:flex;gap:8px;padding:6px 12px 0 44px;font-size:11px;line-height:14px;color:#44474e}
.steps-h span{flex:1}
.step{display:flex;align-items:center;gap:8px;min-height:48px;padding:4px 12px;border-bottom:1px solid #e4e2e6}
.step .ix{width:24px;font-size:14px;color:#44474e;text-align:right}
.addrow{height:48px;display:flex;align-items:center;padding:0 12px}
.filled .e-only{display:none}.empty .f-only{display:none}
.endpad{height:80px}
"""


def a_num(f, val_shown):
    w = num_width(f.get("unit"))
    cls = "num link" if f.get("asset_link") else "num"
    return (f'<div class="{cls}" style="width:{w}px"><span class="v">'
            f'<span class="f-only">{PH}</span></span>'
            f'<span class="u">{E(f.get("unit") or "")}</span></div>')


def label_extra(f):
    return (16 if has_info(f) else 0) + (40 if f.get("auto_from") else 0)


def stack_cls(f, slot_w):
    lw = content_w() - slot_w - 8
    return " stack" if n_lines(f["label"], 14, lw, extra=label_extra(f)) > 3 else ""


def labeled_row(f, cls, slot_w, slot_html, data_r, slot_style=""):
    """Label left, input right (spec 3.1); stacks when the label needs more than 3 lines."""
    lw = content_w() - slot_w - 8
    if n_lines(f["label"], 14, lw, extra=label_extra(f)) > 3:
        return (f'<div class="row {cls} stack" data-r="{data_r}">{a_label(f, None)}'
                f'<div class="slot" style="width:{slot_w}px;{slot_style}">{slot_html}</div></div>')
    return (f'<div class="row {cls}" data-r="{data_r}">{a_label(f, lw)}'
            f'<div class="slot" style="width:{slot_w}px;{slot_style}">{slot_html}</div></div>')


def a_label(f, lw=None, extra=""):
    i = '<span class="i">i</span>' if has_info(f) else ""
    pill = ""
    if f.get("auto_from"):
        pill = '<span class="pill f-only">auto</span>'
    st = f' style="width:{lw:.0f}px;flex:none"' if lw else ' style="width:100%"'
    return f'<div class="lab"{st}>{E(f["label"])}{i}{pill}{extra}</div>'


def a_choice(f):
    opts = [c["label"] for c in f.get("choices", [])]
    cw = content_w()
    if len(opts) <= 3:
        seg_w = max(48, int(max(text_w(o, 13) for o in opts) + 24.999))
        if seg_w * len(opts) <= cw - 140:            # spec 3.5 rule 1: beside the label
            spans = "".join(f'<span class="{"fon" if k == 0 else ""}" style="width:{seg_w}px">{E(o)}</span>'
                            for k, o in enumerate(opts))
            sw = seg_w * len(opts)
            return labeled_row(f, "choice", sw, f'<div class="seg" style="width:{sw}px">{spans}</div>', 0)
        if seg_w <= cw / len(opts):                   # rule 2: full-width segments under the label
            each = (cw - 2) / len(opts)
            spans = "".join(f'<span class="{"fon" if k == 0 else ""}" style="width:{each:.1f}px">{E(o)}</span>'
                            for k, o in enumerate(opts))
            return (f'<div class="row choice stack full" data-r="0">{a_label(f, None)}'
                    f'<div class="slot" style="width:{cw}px"><div class="seg" style="width:{cw}px">{spans}</div></div></div>')
    # rule 3: dropdown beside the label
    dw = int(min(cw * 0.6, max(160, max(text_w(o, 14) for o in opts) + 40)))
    dd = (f'<div class="dd" style="width:{dw}px"><span class="v ph e-only" style="width:{dw - 36}px">Select</span>'
          f'<span class="v f-only" style="width:{dw - 36}px">{E(opts[0])}</span><span class="a">&#9662;</span></div>')
    return labeled_row(f, "choice", dw, dd, 0)


def a_field(f):
    ty = f["type"]
    out = ""
    if f.get("safety"):
        out += f'<div class="safe">&#9888; {E(f["safety"])}</div>'
    if ty in ("number", "integer"):
        out += labeled_row(f, "num-row", num_width(f.get("unit")), a_num(f, True), 1)
    elif ty == "computed":
        w = num_width(f.get("unit"))
        cv = (f'<div class="cval" style="width:{w}px"><span class="v"><span class="e-only">&mdash;</span>'
              f'<span class="f-only">{PH}</span></span><span class="u">{E(f.get("unit") or "")}</span></div>')
        out += labeled_row(f, "comp", w, cv, 1, "height:32px")
    elif ty == "passfail":
        out += labeled_row(f, "pfrow", 156, '<div class="seg pf" style="width:156px"><span class="fon" style="width:52px">Pass</span>'
                           '<span style="width:52px">Fail</span><span style="width:52px">N/A</span></div>', 0)
    elif ty == "choice":
        out += a_choice(f)
    elif ty == "multichoice":
        chips = "".join(f'<span><b>{E(c["label"])}</b></span>' for c in f.get("choices", []))
        out += f'<div class="row stack" data-r="0">{a_label(f, None)}<div class="chips">{chips}</div></div>'
    elif ty == "boolean":
        out += labeled_row(f, "", 84, '<span class="sww"><span class="e-only">No</span><span class="f-only">Yes</span></span>'
                           '<span class="sw e-only"></span><span class="sw on f-only"></span>', 0, "gap:8px")
    elif ty == "longtext":
        out += (f'<div class="row stack" data-r="0">{a_label(f, None)}<div class="area"><span class="f-only">{TX}</span></div></div>')
    elif ty == "photo":
        out += labeled_row(f, "", 112, '<span class="btn">+ Add photo</span>', 0)
    else:  # text, date
        lw = min(text_w(f["label"], 14) + label_extra(f) + 1, 0.45 * content_w())
        st = " stack full" if n_lines(f["label"], 14, lw, extra=label_extra(f)) > 3 else ""
        out += (f'<div class="row text{st}" data-r="0"><div class="lab" style="width:{lw:.0f}px;flex:none">{E(f["label"])}'
                f'{"<span class=i>i</span>" if has_info(f) else ""}</div><div class="slot" style="width:{content_w() - lw - 8:.0f}px"><div class="txt" style="width:{content_w() - lw - 8:.0f}px">'
                f'<span class="f-only">{TX}</span></div></div></div>')
    return out


def a_group(run, cap, tails, readout):
    out = ""
    for f in run:
        if f.get("safety"):
            out += f'<div class="safe">&#9888; {E(f["safety"])}</div>'
    cw = num_width(run[0].get("unit"))
    def cells_html(cwidth):
        return "".join(
            f'<div class="cell" data-r="1" style="width:{cwidth:.1f}px"><span class="tl">{E(tl)}</span>'
            + a_num(f, True).replace(f'width:{cw}px', f'width:{cwidth:.1f}px') + '</div>'
            for f, tl in zip(run, tails))
    ro = ""
    if readout:
        ro = (f'<span class="ro" data-r="1">{E(readout["label"])}<b><span class="e-only">&mdash;</span>'
              f'<span class="f-only">{PH}</span> {E(readout.get("unit") or "")}</b></span>')
    info = '<span class="i">i</span>'
    mode = "stack"
    if len(run) == 2 and not readout:
        avail = content_w() - (2 * cw + 8) - 8
        if avail >= 96 and n_lines(cap, 14, avail, extra=16) <= 2:
            mode = "beside"
    cwid = content_w()
    if mode == "beside":
        capw = cwid - (2 * cw + 8) - 8
        return (f'<div class="grp beside" data-n="{len(run)}"><div class="cap" style="width:{capw}px"><span class="c" style="width:{capw}px">{E(cap)}{info}</span></div>'
                f'<div class="cells" style="width:{2 * cw + 8}px">{cells_html(cw)}</div></div>')
    each = (cwid - 8 * (len(run) - 1)) / len(run)
    capw = cwid
    ro_line = ""
    if readout:
        row_w = text_w(readout["label"], 12) + text_w(PH + " " + (readout.get("unit") or ""), 14) + 12
        cap_need = text_w(cap, 14) + 16
        if cap_need + 8 + row_w <= cwid:
            capw = cwid - row_w - 8
            ro = ro.replace('class="ro"', f'class="ro" style="width:{row_w:.0f}px"')
        else:
            ro_line = '<div class="cap rol">' + ro.replace('class="ro"', f'class="ro" style="width:{cwid}px"') + '</div>'
            ro = ""
    return (f'<div class="grp stack" data-n="{len(run)}"><div class="cap"><span class="c" style="width:{capw:.0f}px">{E(cap)}{info}</span>{ro}</div>{ro_line}'
            f'<div class="cells">{cells_html(each)}</div></div>')


def one_line(text, size, width):
    """Cut text to one line with an ellipsis (spec 5.5: description strip); WeasyPrint draws no ellipsis itself."""
    if text_w(text, size) <= width:
        return text
    while text and text_w(text + "…", size) > width:
        text = text[:-1]
    return text.rstrip() + "…"


def a_section(s, fields, t, filled_est=None):
    rows = plan_rows(fields)
    n = len(fields)
    rep = s.get("repeat")
    ctl = ""
    if rep and rep.get("group") == "step":
        ctl = ""
    desc = '<span class="ib"><span class="i">i</span></span>' if s.get("description") else ""
    cntw = text_w(f"{n}/{n} ✓", 12) + 8
    ttw = W - 40 - 4 - cntw - 4 - (52 if desc else 0) - 4
    head = (f'<div class="sh" data-anchor="{s["id"]}"><span class="chev">&#9660;</span>'
            f'<span class="tt" style="width:{ttw:.0f}px">{E(s["title"])}</span>'
            f'<span class="rt" style="left:{W - 4 - cntw - (52 if desc else 0):.0f}px;width:{cntw + (52 if desc else 0):.0f}px"><span class="cnt"><span class="e-only">0/{n}</span><span class="f-only">{n}/{n} &#10003;</span></span>{desc}{ctl}</span>'
            f'<span class="bar"><i class="f-only" style="width:100%"></i></span></div>')
    if s.get("description"):
        head += f'<div class="sdesc">{E(one_line(s["description"], 12, W - 44 - 12))}</div>'
    body = ""
    if rep and rep.get("group") == "step":
        fw = (content_w() - 24 - 16) / 2
        body += (f'<div class="steps-h"><span style="width:{fw:.0f}px">' + E(fields[0]["label"]) +
                 f'</span><span style="width:{fw:.0f}px">' + E(fields[1]["label"]) + '</span></div>')
        body += (f'<div class="step"><span class="ix">1</span><div class="txt" style="width:{fw:.0f}px"><span class="f-only">Text</span></div>'
                 f'<div class="txt" style="width:{fw:.0f}px"><span class="f-only">Text</span></div></div>')
        body += '<div class="addrow"><span class="btn">+ Add step</span></div>'
        return head + body
    if {"sp_unit_in", "sp_unit_out"} <= {f["id"] for f in fields}:
        body += '<div class="spstrip">Static pressure strip: unchanged (its code was not in the files supplied; 96 dp placeholder, same in both mocks)</div>'
    for r in rows:
        if r[0] == "group":
            body += a_group(*r[1:])
        else:
            body += a_field(r[1])
    return head + body


def unit_header_after(t, role, count_fields):
    lab = unit_label(t, role) if role else "System (both units)"
    ttw = W - 40 - 4 - (text_w(f"{count_fields}/{count_fields}", 12) + 4) - 12 - 4
    mm = '<span class="f-only"> &middot; Make Model &middot; s/n</span>' if role else ""
    return (f'<div class="uh"><span class="chev">&#9660;</span><span class="tt" style="width:{ttw:.0f}px">{E(lab)}{mm}</span>'
            f'<span class="cnt"><span class="e-only">0/{count_fields}</span><span class="f-only">{count_fields}/{count_fields}</span></span></div>')


def build_after(t, secs):
    body = ""
    # Asset card, collapsed by default (spec 7.1).
    lines = "".join(
        f'<div class="ln">{E(c["label"])}<span class="f-only"> &middot; Make Model &middot; s/n</span></div>'
        for c in t.get("components", []))
    body += (f'<div class="asset"><div class="hd"><span class="chev">&#9654;</span><span class="tt" style="width:{W - 40 - 4 - 64 - 8}px">Asset</span>'
             f'<span class="tb">Edit</span></div>{lines}'
             f'<div class="ln">Refrigerant<span class="f-only"> R-xxx</span> &middot; Location<span class="f-only"> text</span></div></div>')
    last = "\u0000"
    unit_totals = {}
    for s, fields in secs:
        unit_totals[s.get("component")] = unit_totals.get(s.get("component"), 0) + len(fields)
    for s, fields in secs:
        if t.get("components") and s.get("component") != last:
            last = s.get("component")
            body += unit_header_after(t, last, unit_totals[last])
        body += a_section(s, fields, t)
    body += '<div class="endpad"></div>'
    return body


AFTER_JS = ""


# ================================================================= BEFORE (emulates CheckScreen.kt as supplied)
BEFORE_CSS = """
.bh{display:flex;align-items:center;padding:8px;background:#e3e9f1;min-height:40px}
.bh .chev{width:24px;height:24px;display:flex;align-items:center;justify-content:center;color:#1F4E79;font-size:14px;flex:none}
.bh .tt{flex:1;min-width:0;padding-left:4px;font-weight:700;font-size:16px;line-height:24px;color:#1F4E79}
.bh .cnt{font-size:12px;line-height:24px;color:#44474e;white-space:nowrap}
.bh .ib{width:48px;height:48px;display:flex;align-items:center;justify-content:center;color:#1F4E79;font-size:20px;flex:none}
.bh.unit{margin-top:6px}
.bh .tb{height:48px;display:flex;align-items:center;padding:0 12px;font-size:12px;font-weight:500;color:#1F4E79}
.bhint{font-size:12px;line-height:24px;color:#44474e;max-height:48px;overflow:hidden}
.brow{padding:6px 12px;border-bottom:1px solid #c4c6d0}
.blrow{display:flex;align-items:center;min-height:48px}
.blab{flex:1;min-width:0;font-weight:500;font-size:15px;line-height:24px}
.binfo{width:36px;height:48px;display:flex;align-items:center;justify-content:center;color:#1F4E79;font-size:18px;flex:none}
.bsafe{font-size:12px;line-height:24px;font-weight:600;color:#C62828}
.bnum{display:flex;align-items:center}
.bfield{height:56px;border:1px solid #79747e;border-radius:4px;display:flex;align-items:center;padding:0 16px;font-size:16px;background:#fff}
.bfield .u{margin-left:auto;font-size:12px;color:#44474e}
.bpm{width:48px;height:48px;display:flex;align-items:center;justify-content:center;font-size:18px;color:#1F4E79}
.bval{font-size:18px;line-height:24px;font-weight:700}
.bchips{display:flex;flex-wrap:wrap;column-gap:6px}
.bchips span{height:48px;display:flex;align-items:center}
.bchips b{height:32px;display:flex;align-items:center;padding:0 16px;border:1px solid #79747e;border-radius:8px;font-size:13px;font-weight:400}
.filled .bchips b.selable{background:#d3e3fd;border-color:#d3e3fd}
.bsw{height:48px;display:flex;align-items:center;gap:8px;font-size:16px}
.bsw i{width:52px;height:32px;border-radius:16px;border:2px solid #79747e;background:#e1e2e8;display:block}
.barea{min-height:80px}
.bphoto{height:48px;display:flex;align-items:center}
.bphoto span{height:40px;display:flex;align-items:center;padding:0 16px;border:1px solid #79747e;border-radius:20px;font-size:14px}
.bstrip{height:96px;margin:4px 12px;border:1px dashed #9aa0a6;border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:12px;color:#5f6368;text-align:center;padding:0 12px}
.blv{display:flex;padding:2px 0;font-size:14px;line-height:24px}.blv .k{width:110px;color:#44474e}
.bcardb{padding:6px 12px}
.bunit{font-size:13px;line-height:24px}
.bnote{font-size:12px;line-height:24px;color:#44474e;padding:8px}
.btextbtn{height:48px;display:flex;align-items:center;font-size:12px;font-weight:500;color:#1F4E79}
.filled .e-only{display:none}.empty .f-only{display:none}
.endpad{height:80px}
"""


def b_field(f, inst_title=None):
    ty = f["type"]
    o = '<div class="brow" data-r="%d">' % (1 if ty in ("number", "integer", "computed") else 0)
    o += f'<div class="blrow"><span class="blab" style="width:{W - 24 - 36}px">{E(f["label"])}</span><span class="binfo"><span class="i" style="width:18px;height:18px;border-radius:9px;line-height:16px;font-size:12px">i</span></span></div>'
    if f.get("safety"):
        o += f'<div class="bsafe">{E(f["safety"])}</div>'
    if ty == "computed":
        o += f'<div class="bval"><span class="e-only">&mdash;</span><span class="f-only">{PH} {E(f.get("unit") or "")}</span></div>'
        o += '<div class="bhint e-only">Calculated when its inputs are filled. Tap (i) for what it needs.</div>'
    elif ty in ("number", "integer"):
        neg = (f.get("unit") in ("in. w.c.", "Pa", "F", "psig", "%") or f["id"].startswith("sp_") or "draft" in f["id"])
        o += (f'<div class="bnum"><div class="bfield" style="width:190px"><span class="f-only">{PH}</span>'
              f'<span class="u">{E(f.get("unit") or "")}</span></div>{"<span class=bpm>&plusmn;</span>" if neg else ""}</div>')
    elif ty == "choice":
        chips = "".join(f'<span><b class="{"selable" if k == 0 else ""}">{E(c["label"])}</b></span>'
                        for k, c in enumerate(f.get("choices", [])))
        o += f'<div class="bchips">{chips}</div>'
        if f.get("auto_from"):
            o += ('<div class="bhint"><span class="e-only">Fills from readings when they have a target</span>'
                  '<span class="f-only">Filled from readings (tap to override)</span></div>')
    elif ty == "multichoice":
        chips = "".join(f'<span><b>{E(c["label"])}</b></span>' for c in f.get("choices", []))
        o += f'<div class="bchips">{chips}</div>'
    elif ty == "passfail":
        o += '<div class="bchips"><span><b class="selable">Pass</b></span><span><b>Fail</b></span><span><b>N/A</b></span></div>'
    elif ty == "boolean":
        o += '<div class="bsw"><i></i><span class="e-only">No</span><span class="f-only">Yes</span></div>'
    elif ty == "photo":
        o += '<div class="bphoto"><span>Add photo</span></div>'
    elif ty == "longtext":
        o += f'<div class="bfield barea"><span class="f-only">{TX}</span></div>'
    else:
        o += f'<div class="bfield"><span class="f-only">{TX}</span></div>'
    if f.get("help"):
        o += f'<div class="bhint">{E(f["help"])}</div>'
    if f.get("asset_link"):
        o += ('<div class="bhint f-only">From the asset nameplate (r1). Type a value to use a different one in this check.</div>')
    o += "</div>"
    return o


def build_before(t, secs):
    body = ""
    units = "".join(f'<div class="bunit">{E(c["label"])}<span class="f-only"> &middot; Make Model &middot; s/n</span></div>'
                    for c in t.get("components", []))
    body += (f'<div class="bh"><span class="chev">&#9650;</span><span class="tt" style="width:{W - 16 - 24 - 100}px">Asset</span><span class="tb">Edit asset</span></div>'
             '<div class="bcardb"><div class="blv f-only"><span class="k">Tag</span><span>Text</span></div>'
             f'{units}<div class="blv f-only"><span class="k">Refrigerant</span><span>R-xxx</span></div>'
             '<div class="blv f-only"><span class="k">Location</span><span>Text</span></div></div>')
    body += ('<div class="bnote">Readings are shared across the three modes. Values hidden in this mode are kept '
             'and can still go in the report. Tap to hide.</div>')
    last = "\u0000"
    shown_groups = set()
    for s, fields in secs:
        if t.get("components") and s.get("component") != last:
            last = s.get("component")
            lab = unit_label(t, last) if last else "System (both units)"
            mm = '<span class="f-only"> &middot; Make Model &middot; s/n</span>' if last else ""
            body += (f'<div class="bh unit"><span class="chev">&#9650;</span><span class="tt" style="width:{W - 16 - 24}px">{E(lab)}{mm}</span></div>')
        rep = s.get("repeat")
        g = rep.get("group") if rep else None
        title = f'{rep["label"]} 1 &middot; {E(s["title"])}' if rep else E(s["title"])
        ctl = ""
        if g and g not in shown_groups:
            shown_groups.add(g)
            ctl = '<span class="ib">&minus;</span><span class="ib">+</span>'
        n = len(fields)
        ttw = W - 16 - 24 - (text_w(f"  {n}/{n}", 12) + 2) - (96 if ctl else 0)
        body += (f'<div class="bh" data-anchor="{s["id"]}"><span class="chev">&#9650;</span><span class="tt" style="width:{ttw:.0f}px">{title}</span>'
                 f'<span class="cnt"><span class="e-only">&nbsp;0/{n}</span><span class="f-only">&nbsp;{n}/{n}</span></span>{ctl}</div>')
        if s.get("description"):
            body += f'<div class="bhint" style="padding:0 0">{E(s["description"])}</div>'
        if {"sp_unit_in", "sp_unit_out"} <= {f["id"] for f in fields}:
            body += '<div class="bstrip">Static pressure strip (96 dp placeholder, same in both mocks)</div>'
        for f in fields:
            body += b_field(f)
    body += '<div class="endpad"></div>'
    return body


BEFORE_JS = ""


# ================================================================= ASSET SCREEN (after)
ASSET_CSS = """
.ucard{margin:8px 12px;border:1px solid #c4c6d0;border-radius:12px;background:#fff;overflow:hidden}
.ucard .hd{height:48px;display:flex;align-items:center;gap:8px;padding:0 4px 0 12px;background:#f3f4f9}
.ucard .hd .tt{flex:1;min-width:0;font-size:15px;font-weight:600;color:#1F4E79;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ucard .hd .cnt{font-size:12px;color:#44474e}
.ucard .hd .ib{width:48px;height:48px;display:flex;align-items:center;justify-content:center;color:#1F4E79}
.kv{display:flex;flex-wrap:wrap;column-gap:12px;padding:4px 12px 8px}
.kv>div{flex:none;min-height:40px;padding:4px 0;border-bottom:1px solid #eee}
.kv .k{font-size:12px;line-height:16px;color:#44474e}
.kv .v{font-size:14px;line-height:20px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.kv .v.ph{color:#9aa0a6}
.more{height:48px;display:flex;align-items:center;padding:0 12px;font-size:14px;font-weight:500;color:#1F4E79}
.pager{display:flex;gap:8px;overflow-x:auto;padding:0 12px;scroll-snap-type:x mandatory;scrollbar-width:none}
.pager .ucard{margin:8px 0;flex:none;scroll-snap-align:start}
.dots{display:flex;gap:6px;justify-content:center;padding:4px 0 8px}
.dots i{width:6px;height:6px;border-radius:3px;background:#c4c6d0}.dots i.on{background:#1F4E79}
.secl{font-size:13px;font-weight:500;letter-spacing:.5px;text-transform:uppercase;color:#44474e;padding:12px 12px 0}
"""


def asset_kv(a, card_w):
    """One key/value cell (spec 7.2): half the card's inner width, or all of it when the label is over 30 characters."""
    unit = a.get("unit")
    lab = a["label"]
    v = '<span class="v ph">&mdash;</span>'
    if unit:
        v = f'<span class="v ph">&mdash; {E(unit)}</span>'
    inner = card_w - 2 - 24
    w = inner if len(lab) > 30 else (inner - 12) / 2
    return f'<div style="width:{w:.1f}px"><div class="k">{E(lab)}</div>{v}</div>'


def ucard(title, count, kv_html, width, more=""):
    ttw = width - 2 - 12 - (text_w(count, 12) + 4) - 48 - 16 - 4
    return (f'<div class="ucard" style="width:{width}px"><div class="hd"><span class="tt" style="width:{ttw:.0f}px">{E(title)}</span>'
            f'<span class="cnt">{count}</span><span class="ib">&#9998;</span></div>'
            f'<div class="kv">{kv_html}</div>{more}</div>')


def build_asset(t_split, t_walk):
    body = '<div class="secl">Split system</div>'
    cw = W - 24
    for c in t_split["components"]:
        fs = [a for a in t_split["asset_fields"] if a.get("component") == c["role"]]
        body += ucard(c["label"], f"0/{len(fs)}", "".join(asset_kv(a, cw) for a in fs[:8]), cw,
                      f'<div class="more">Show all {len(fs)} fields</div>')
    sysf = [a for a in t_split["asset_fields"] if not a.get("component")]
    body += ucard("System data", f"0/{len(sysf)}", "".join(asset_kv(a, cw) for a in sysf), cw)
    body += '<div class="secl">Repeat units: walk-in evaporators (one card each, swipe)</div>'
    rep = next(c for c in t_walk["components"] if c.get("repeat"))
    fs = [a for a in t_walk["asset_fields"] if a.get("component") == rep["role"]]
    cards = "".join(ucard(f'{rep["repeat"]["label"]} {k}', f"0/{len(fs)}", "".join(asset_kv(a, cw - 28) for a in fs), cw - 28)
                    for k in range(1, 4))
    body += f'<div class="pager">{cards}</div><div class="dots"><i class="on"></i><i></i><i></i></div>'
    body += '<div class="endpad"></div>'
    return body



# ================================================================= STATES PANEL (after, illustrative)
STATES_CSS = """
.stt{font-size:11px;letter-spacing:.5px;text-transform:uppercase;color:#5f6368;padding:12px 12px 4px;background:#fdfbff}
.sev{display:inline-block;height:20px;line-height:20px;padding:0 6px;border-radius:10px;color:#fff;font-size:11px;font-weight:700;margin-right:4px}
.num.flag{border:2px solid #EF6C00}
.band{font-size:12px;line-height:16px;color:#b05300;padding:0 12px 6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;width:100%}
.seg.pf span.bad{background:#C62828;color:#fff}
.failbox{margin:0 12px 6px;height:40px;border:1px solid #C62828;border-radius:4px;display:flex;align-items:center;padding:0 8px;font-size:14px;color:#74777f;background:#fff}
.num.differs{border:2px solid #B8860B}
.fixasset{height:48px;display:flex;align-items:center;padding:0 12px;font-size:13px;font-weight:500;color:#1F4E79;border-bottom:1px solid #e4e2e6}
.tabs{display:flex;height:48px;border-bottom:1px solid #c4c6d0;background:#fdfbff}
.tabs span{display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:500;color:#44474e;height:48px}
.tabs span.on{color:#1F4E79;border-bottom:3px solid #1F4E79}
.tabs span.tbtn{font-size:20px;color:#1F4E79}
.dot{display:inline-block;width:8px;height:8px;border-radius:4px;margin-left:6px}
.cg{border-collapse:collapse;font-size:12px;table-layout:fixed}
.cg th{font-size:12px;font-weight:600;color:#44474e;height:32px;text-align:right;padding:0 6px}
.cg th:first-child{text-align:left;padding-left:12px}
.cg td{height:48px;border-top:1px solid #e4e2e6;padding:4px 6px;text-align:right}
.cg td:first-child{text-align:left;padding-left:12px;font-size:12px;line-height:16px}
.cg .num{height:40px;padding:0 4px}.cg .num .v,.cg .cval .v{font-size:14px}.cg .num .u,.cg .cval .u{font-size:11px}
.cg .cval{padding:0 4px}
.cg .cval{height:32px}
.sh.col{background:#e3e9f1}
"""


def states_panel():
    cw = content_w()
    o = ""
    o += '<div class="stt">Expanded header with severity and count</div>'
    o += (f'<div class="sh" style="position:relative"><span class="chev">&#9660;</span><span class="tt" style="width:{W - 40 - 4 - 112 - 4}px">Readings at compressor suction</span>'
          f'<span class="rt" style="left:{W - 112}px;width:108px"><span class="sev" style="background:#EF6C00">ALERT 1</span><span class="cnt">3/4</span></span>'
          '<span class="bar"><i style="width:75%"></i></span></div>')
    o += '<div class="stt">Collapsed header</div>'
    o += (f'<div class="sh col" style="position:relative"><span class="chev">&#9654;</span><span class="tt" style="width:{W - 40 - 4 - 48 - 8}px">Readings at condenser (air-cooled)</span>'
          f'<span class="rt" style="left:{W - 44}px;width:40px"><span class="cnt">2/3</span></span><span class="bar"><i style="width:66%"></i></span></div>')
    o += '<div class="stt">Reading out of range: pill, outline and one band line</div>'
    lw = cw - 104 - 8
    o += (f'<div class="row" style="border-bottom:0"><div class="lab" style="width:{lw}px;flex:none">Suction pressure (at compressor / service valve)'
          '<span class="i">i</span> <span class="sev" style="background:#EF6C00">ALERT</span></div>'
          '<div class="slot" style="width:104px"><div class="num flag" style="width:104px"><span class="v">00.0</span><span class="u">psig</span></div></div></div>')
    o += '<div class="band" style="border-bottom:1px solid #e4e2e6">Band text from the reference data, one line</div>'
    o += '<div class="stt">Pass/fail set to Fail: the note box appears</div>'
    lw = cw - 156 - 8
    o += (f'<div class="row" style="border-bottom:0"><div class="lab" style="width:{lw}px;flex:none">Disconnect, fuses and lugs: no heat damage, tight</div>'
          '<div class="slot" style="width:156px"><div class="seg pf" style="width:156px"><span style="width:52px">Pass</span>'
          '<span class="bad" style="width:52px">Fail</span><span style="width:52px">N/A</span></div></div></div>')
    o += f'<div class="failbox" style="width:{cw}px">What failed? (optional)</div><div style="height:1px;background:#e4e2e6"></div>'
    o += '<div class="stt">Linked to the nameplate; then a typed value that differs</div>'
    lw = cw - 104 - 8
    o += (f'<div class="row"><div class="lab" style="width:{lw}px;flex:none">Control transformer VA<span class="i">i</span></div>'
          '<div class="slot" style="width:104px"><div class="num link" style="width:104px"><span class="v">00.0</span><span class="u">VA</span></div></div></div>')
    o += (f'<div class="row" style="border-bottom:0"><div class="lab" style="width:{lw}px;flex:none">Control transformer VA<span class="i">i</span></div>'
          '<div class="slot" style="width:104px"><div class="num differs" style="width:104px"><span class="v">00.0</span><span class="u">VA</span></div></div></div>')
    o += '<div class="fixasset">This check only &middot; Also fix the asset (now 00.0)</div>'
    o += '<div class="stt">Choice filled from readings (auto), with override</div>'
    segw = 3 * 64
    lw = cw - segw - 8
    o += (f'<div class="row"><div class="lab" style="width:{lw}px;flex:none">Superheat is<span class="i">i</span><span class="pill">auto</span></div>'
          f'<div class="slot" style="width:{segw}px"><div class="seg" style="width:{segw}px"><span style="width:64px">High</span>'
          '<span style="width:64px;background:#d3e3fd">Normal</span><span style="width:64px">Low</span></div></div></div>')
    o += '<div class="stt">Three-phase group with its computed read-out</div>'
    each = (cw - 16) / 3
    cells = "".join(f'<div class="cell" style="width:{each:.1f}px"><span class="tl">{t}</span><div class="num" style="width:{each:.1f}px">'
                    f'<span class="v">00.0</span><span class="u">V</span></div></div>' for t in ("L1-L2", "L2-L3", "L1-L3"))
    o += (f'<div class="grp stack"><div class="cap"><span class="c" style="width:{cw - 178}px">Voltage (running)<span class="i">i</span></span>'
          f'<span class="ro" style="width:170px">Voltage imbalance<b>00.0 %</b></span></div>'
          f'<div class="cells">{cells}</div></div>')
    o += '<div class="stt">Two or more circuits: tabs, or the compare grid</div>'
    tw = (W - 96) / 3                                  # spec 6.1: tabs share the width left of "+" and the menu
    o += (f'<div class="tabs"><span class="on" style="width:{tw:.1f}px">Circuit 1</span>'
          f'<span style="width:{tw:.1f}px">Circuit 2<i class="dot" style="background:#EF6C00"></i></span>'
          f'<span style="width:{tw:.1f}px">Circuit 3</span>'
          '<span class="tbtn" style="width:48px">+</span><span class="tbtn" style="width:48px">&#8942;</span></div>')
    # Row labels use the template's short_label (cs_psig, cs_sat, cs_temp, cs_sh); spec 6.2.
    rows = [("Suct", "psig", False), ("SST", "F", True), ("Suct line", "F", False), ("SH", "F", True)]
    lab_w = W - 3 * 80
    body = ""
    for lab, u, comp in rows:
        cell = (f'<div class="cval" style="width:70px"><span class="v">00.0</span><span class="u">{u}</span></div>' if comp else
                f'<div class="num" style="width:70px"><span class="v">00.0</span><span class="u">{u}</span></div>')
        body += f'<tr><td style="width:{lab_w}px">{E(lab)}</td>' + "".join(f'<td style="width:80px;padding:4px 5px">{cell}</td>' for _ in range(3)) + '</tr>'
    o += (f'<table class="cg" style="width:{W}px"><colgroup><col style="width:{lab_w}px"><col style="width:80px"><col style="width:80px"><col style="width:80px"></colgroup>'
          f'<tr><th>Grid view</th><th>Circuit 1</th><th>Circuit 2</th><th>Circuit 3</th></tr>{body}</table>')
    return o


def states_page(width=412, height=1280):
    global W
    W = width
    ph = (f'<div class="phone" style="width:{width}px;height:{height}px"><div class="list" style="height:{height}px;overflow:hidden">'
          + states_panel() + '</div></div>')
    return page("Check screen states (illustrative)", AFTER_CSS + STATES_CSS,
                '<div class="page">' + ph + '<div class="note"><h2>States and patterns</h2><p>Illustrative only. '
                '00.0 marks where a value goes; it is not a reading, target or limit.</p></div></div>', "filled")


# ================================================================= main
CHROME_H = 24 + 64 + 48 + 24      # status bar, app bar, mode row, gesture bar (assumed, same in both designs)

NOTE_AFTER = ('<div class="note"><h2>After: compact check screen</h2><p>' + E(SCENARIO_TEXT) + '</p>'
              '<p>Add #empty or #filled to the address to switch states. Placeholder entries (00.0, Text) show the '
              'filled layout only; they are not readings or limits.</p><p>Values: APP-DENSITY-SPEC.md. '
              'Renders used DejaVu Sans in place of Roboto; DejaVu is wider, so wrapping is conservative.</p></div>')
NOTE_BEFORE = ('<div class="note"><h2>Before: current CheckScreen.kt sizes (emulated)</h2><p>' + E(SCENARIO_TEXT) + '</p>'
               '<p>Sizes from CheckScreen.kt, FieldInputs.kt and Common.kt as supplied, plus Material 3 defaults '
               '(56 dp text fields, 48 dp minimum touch size, 24 sp body line height). Made for the count.</p></div>')


def load(tdir):
    t = json.load(open(os.path.join(tdir, "split-ac-hp.json")))
    tw = json.load(open(os.path.join(tdir, "refrigeration-walkin-reachin.json")))
    return t, tw


def list_body(design, t, width):
    global W
    W = width
    secs = visible_sections(t)
    return build_after(t, secs) if design == "after" else build_before(t, secs)


def check_page(design, t, width=412, height=915, state="filled", notes=True, offset=None):
    """Whole phone page. offset: scroll the list to this y (dp) and clip (used for the PNGs)."""
    body = list_body(design, t, width)
    lh = height - CHROME_H
    if offset is not None:
        inner = f'<div class="list" style="height:{lh}px;overflow:hidden"><div style="margin-top:-{offset}px">{body}</div></div>'
    else:
        inner = f'<div class="list" id="list" style="height:{lh}px">{body}</div>'
    phone = (f'<div class="phone" style="width:{width}px;height:{height}px">' + CHROME.replace("{TTLW}", str(width - 4 - 48 * 3 - 12)) + inner +
             '<div class="gesture"><span></span></div></div>')
    note = (NOTE_AFTER if design == "after" else NOTE_BEFORE) if notes else ""
    css = AFTER_CSS if design == "after" else BEFORE_CSS
    title = "Split system check, compact (after)" if design == "after" else "Split system check, current (before)"
    return page(title, css, f'<div class="page">{phone}{note}</div>', state)


def list_only_page(design, t, width, state):
    """Just the list content at the given width, for measuring positions."""
    body = list_body(design, t, width)
    css = AFTER_CSS if design == "after" else BEFORE_CSS
    return page("measure", css + f"@page{{size:{width}px 60000px;margin:0}}body{{background:#fdfbff}}",
                f'<div style="width:{width}px">{body}</div>', state)


def asset_page(t, tw, width=412, height=915):
    global W
    W = width
    asset_phone = (f'<div class="phone" style="width:{width}px;height:{height}px"><div class="status">9:41</div>'
                   '<div class="appbar"><span class="back">&#8592;</span>'
                   '<div class="ttl"><div class="t1">Asset</div><div class="t2">Nameplate data, one card per unit</div></div>'
                   '<span class="act">&#10003;</span></div><div class="list" style="height:' + str(height - 112) + 'px;overflow:hidden">'
                   + build_asset(t, tw) + '</div><div class="gesture"><span></span></div></div>')
    return page("Asset screen, compact nameplate cards", AFTER_CSS + ASSET_CSS,
                '<div class="page">' + asset_phone + '<div class="note"><h2>Asset screen: compact per-unit cards</h2>'
                '<p>Empty fields show a dash; no values are filled in this mock.</p></div></div>', "empty")


def main(tdir, out):
    os.makedirs(out, exist_ok=True)
    t, tw = load(tdir)
    open(os.path.join(out, "check-after.html"), "w").write(check_page("after", t))
    open(os.path.join(out, "check-before.html"), "w").write(check_page("before", t))
    open(os.path.join(out, "asset-after.html"), "w").write(asset_page(t, tw))
    open(os.path.join(out, "states-after.html"), "w").write(states_page())
    secs = visible_sections(t)
    plan = []
    for s, fields in secs:
        for r in plan_rows(fields):
            if r[0] == "group":
                plan.append({"section": s["id"], "ids": [f["id"] for f in r[1]], "caption": r[2],
                             "tails": r[3], "readout": r[4]["id"] if r[4] else None})
    json.dump({"scenario": SCENARIO, "groups": plan,
               "visible_fields": sum(len(f) for _, f in secs),
               "visible_readings": sum(1 for _, fs in secs for f in fs if f["type"] in ("number", "integer", "computed"))},
              open(os.path.join(out, "mock-plan.json"), "w"), indent=1)
    print(f"wrote mocks to {out}: {len(secs)} sections, {sum(len(f) for _, f in secs)} visible fields, {len(plan)} groups")
    write_static_groups(tdir, os.path.join(out, "groups-static.txt"))


def write_static_groups(tdir, path):
    """Every group the rule would form if all of a section's fields were visible (spec 4.2).
    At run time the rule runs on the visible fields only, so phase conditions decide which of these appear."""
    lines = ["Groups the spec 4.2 rule forms when every field of a section is visible.",
             "At run time it runs on the visible fields only; conditions (phase, unit type) decide which appear.",
             "Format: template / section: caption [tails] -> read-out id", ""]
    total = 0
    for name in sorted(os.listdir(tdir)):
        if not name.endswith(".json"):
            continue
        t = json.load(open(os.path.join(tdir, name)))
        if "fields" not in t:
            continue
        fb = {f["id"]: f for f in t["fields"]}
        for s in t["sections"]:
            fields = [fb[i] for i in s["fields"] if i in fb]
            for r in plan_rows(fields):
                if r[0] == "group":
                    total += 1
                    lines.append(f"{name[:-5]} / {s['id']}: {r[2]} [{' | '.join(r[3])}]"
                                 + (f" -> {r[4]['id']}" if r[4] else "")
                                 + f"   ({', '.join(f['id'] for f in r[1])})")
    lines.insert(3, f"Total: {total}")
    open(path, "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/templates", sys.argv[2] if len(sys.argv) > 2 else "docs/app-density")
