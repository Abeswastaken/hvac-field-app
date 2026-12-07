#!/usr/bin/env python3
"""Count the readings visible on one screen in the before/after mocks, and render PNGs.

    python3 tools/app-mock/count.py data/templates docs/app-density

Lays the mocks out with WeasyPrint (pip install weasyprint), so positions come from
a real CSS layout, not from arithmetic. 1 CSS px = 1 dp.
A reading is a number, integer or computed field (data-r="1"); "inputs" counts every
field row (data-r). An element counts when it lies fully inside the list viewport,
with the anchor section header at the top of the list.
"""
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(__file__))
import mockgen  # noqa: E402
from weasyprint import HTML  # noqa: E402

SCREENS = [(412, 915), (360, 780)]
ANCHORS = ["top", "pw_power", "circ_discharge", "compressor"]
STATES = ["empty", "filled"]
PNG_ANCHORS = ["top", "pw_power", "circ_discharge"]


def boxes(doc):
    for pg in doc.pages:
        stack = [pg._page_box]
        while stack:
            b = stack.pop()
            yield b
            stack.extend(getattr(b, "children", []) or [])


def measure(design, t, width, state):
    doc = HTML(string=mockgen.list_only_page(design, t, width, state)).render()
    assert len(doc.pages) == 1, "measure page overflowed"
    readings, inputs, anchors, bottom = [], [], {}, 0
    for b in boxes(doc):
        el = getattr(b, "element", None)
        if el is None or getattr(b, "element_tag", None) is None:
            continue
        if b.element_tag == "html" or b.element_tag == "body":
            continue
        y, h = b.position_y, b.margin_height()
        if getattr(b, "style", None) is not None and getattr(b, "is_for_root_element", False):
            continue
        if el.get("data-anchor") and el.get("data-anchor") not in anchors:
            anchors[el.get("data-anchor")] = y
        r = el.get("data-r")
        if r is not None and h > 0 and b.element_tag in ("div", "span") and type(b).__name__ in ("BlockBox", "FlexBox", "InlineBlockBox", "FlexContainerBox", "LineBox", "InlineBox"):
            pass
        if r is not None and h > 0:
            key = id(el)
            (readings if r == "1" else inputs).append((key, y, y + h))
        if b.element_tag == "div" and el.get("style", "").startswith("width:"):
            bottom = max(bottom, y + h)
    # One entry per element (an element can produce several boxes); keep its outer extent.
    def dedupe(items):
        d = {}
        for k, a, z in items:
            a0, z0 = d.get(k, (a, z))
            d[k] = (min(a0, a), max(z0, z))
        return list(d.values())
    return dedupe(readings), dedupe(inputs), anchors, bottom


def main(tdir, out):
    t, _ = mockgen.load(tdir)
    rows = []
    for (w, h) in SCREENS:
        lh = h - mockgen.CHROME_H
        for state in STATES:
            for design in ("before", "after"):
                rd, inp, anchors, total = measure(design, t, w, state)
                anchors["top"] = 0
                for a in ANCHORS:
                    y0 = anchors[a]
                    y1 = y0 + lh
                    inside = lambda e: e[0] >= y0 - 0.5 and e[1] <= y1 + 0.5
                    n_r = sum(1 for e in rd if inside(e))
                    n_all = n_r + sum(1 for e in inp if inside(e))
                    rows.append(dict(screen=f"{w}x{h}", state=state, design=design, anchor=a,
                                     readings=n_r, inputs=n_all, list_height=lh, total_height=round(total),
                                     y=round(y0)))
                if (w, h) == (412, 915) and state == "filled":
                    for a in PNG_ANCHORS:
                        render_png(mockgen.check_page(design, t, w, h, state, notes=False, offset=round(anchors[a])),
                                   w, h, os.path.join(out, f"check-{design}-{a}-412.png"))
    tt, tw = mockgen.load(tdir)
    render_png(mockgen.asset_page(tt, tw), 412, 915, os.path.join(out, "asset-after-412.png"), page_only=True)
    render_png(mockgen.states_page(), 412, 1280, os.path.join(out, "states-after-412.png"), page_only=True)
    json.dump(rows, open(os.path.join(out, "counts.json"), "w"), indent=1)
    for r in rows:
        print(f'{r["screen"]:8} {r["state"]:6} {r["anchor"]:14} {r["design"]:6} readings {r["readings"]:2}  inputs {r["inputs"]:2}'
              f'  whole list {r["total_height"]} dp = {r["total_height"]/r["list_height"]:.1f} screens')


def render_png(html, w, h, path, page_only=False):
    css = f"@page{{size:{w}px {h}px;margin:0}} .page{{padding:0!important;gap:0}} .note{{display:none}} body{{background:#fdfbff}} .phone{{box-shadow:none}}"
    html = html.replace("</style>", css + "</style>", 1)
    with tempfile.TemporaryDirectory() as d:
        pdf = os.path.join(d, "p.pdf")
        HTML(string=html).write_pdf(pdf)
        subprocess.run(["pdftoppm", "-f", "1", "-l", "1", "-r", "192", "-png", "-singlefile", pdf, path[:-4]], check=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/templates", sys.argv[2] if len(sys.argv) > 2 else "docs/app-density")
