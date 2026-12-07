"""Column-width diagrams: the Emerson-style refrigeration circuit (circled test points 1-5) and the static
pressure port strips (P1, P2 ...). Drawn straight onto the canvas."""
from reportlab.lib import colors

from layout import BLACK, BLUE, GREY, ORANGE, RED, RULE, sw

CIRCLED = {1: "①", 2: "②", 3: "③", 4: "④", 5: "⑤"}


def _zigzag(c, x0, x1, y, amp, step, color, width=1.4):
    p = c.beginPath()
    n = max(2, int(abs(x1 - x0) / step))
    d = (x1 - x0) / n
    p.moveTo(x0, y)
    for i in range(1, n + 1):
        p.lineTo(x0 + i * d, y + (amp if i % 2 else -amp) if i < n else y)
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.drawPath(p, stroke=1, fill=0)


def _poly(c, pts, color, width=1.8):
    p = c.beginPath()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.drawPath(p, stroke=1, fill=0)


def _arrow(c, x, y, direction, color, s=3.4):
    pts = {"up": [(x - s, y - s), (x + s, y - s), (x, y + s)], "down": [(x - s, y + s), (x + s, y + s), (x, y - s)],
           "right": [(x - s, y - s), (x - s, y + s), (x + s, y)], "left": [(x + s, y - s), (x + s, y + s), (x - s, y)]}[direction]
    p = c.beginPath()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close()
    c.setFillColor(color)
    c.setStrokeColor(color)
    c.drawPath(p, stroke=1, fill=1)
    c.setFillColor(BLACK)


def marker(c, x, y, n, r=6.6):
    c.setFillColor(colors.white)
    c.setStrokeColor(BLACK)
    c.setLineWidth(1)
    c.circle(x, y, r, stroke=1, fill=1)
    c.setFillColor(BLACK)
    c.setFont("DVB", 8)
    c.drawCentredString(x, y - 2.8, str(n))


def _txt(c, x, y, s, size=6.0, anchor="middle", color=GREY, font="DV"):
    c.setFont(font, size)
    c.setFillColor(color)
    if anchor == "middle":
        c.drawCentredString(x, y, s)
    elif anchor == "end":
        c.drawRightString(x, y, s)
    else:
        c.drawString(x, y, s)
    c.setFillColor(BLACK)


CIRCUIT_H = 176


def circuit_diagram(c, x, ytop, w, names=None):
    """Refrigeration circuit with the five test points. names: {n: short name} for the captions."""
    h = CIRCUIT_H
    yb = ytop - h
    X = lambda v: x + v  # noqa: E731
    cx, cy, r = X(40), yb + h * 0.47, 19
    top = ytop - 30
    right = X(w - 26)
    bot = yb + 22
    # frame
    c.setStrokeColor(RULE)
    c.setLineWidth(0.5)
    c.rect(x, yb, w, h, stroke=1, fill=0)
    # discharge: compressor up to condenser
    _poly(c, [(cx, cy + r), (cx, top), (X(78), top)], RED)
    _arrow(c, cx, cy + r + 22, "up", RED)
    _zigzag(c, X(78), X(176), top, 7, 7, RED)
    _txt(c, X(127), top + 13, "Condenser", 7, color=BLACK)
    # liquid line, drier, sight glass, metering device
    _poly(c, [(X(176), top), (right, top), (right, bot + 30)], ORANGE)
    _arrow(c, X(196), top, "right", ORANGE)
    c.setFillColor(colors.HexColor("#D6DCE5"))
    c.setStrokeColor(BLACK)
    c.setLineWidth(0.7)
    c.rect(right - 5, top - 46, 10, 17, stroke=1, fill=1)
    _txt(c, right - 9, top - 41, "Drier", 7, anchor="end")
    c.setFillColor(colors.white)
    c.circle(right, top - 66, 4, stroke=1, fill=1)
    _txt(c, right - 9, top - 68, "Sight glass", 7, anchor="end")
    _arrow(c, right, top - 84, "down", ORANGE)
    # metering device (bow tie)
    my = bot + 30
    for pts in ([(right - 6, my), (right + 6, my), (right, my - 7)], [(right - 6, my - 14), (right + 6, my - 14), (right, my - 7)]):
        p = c.beginPath()
        p.moveTo(*pts[0])
        p.lineTo(*pts[1])
        p.lineTo(*pts[2])
        p.close()
        c.setFillColor(colors.white)
        c.setStrokeColor(BLACK)
        c.setLineWidth(0.7)
        c.drawPath(p, stroke=1, fill=1)
    _txt(c, right - 10, my - 6, "Metering device", 7, anchor="end")
    _txt(c, right - 10, my - 13, "(TXV / EEV / orifice)", anchor="end")
    # evaporator
    _poly(c, [(right, my - 14), (right, bot), (X(w - 40), bot)], BLUE)
    _zigzag(c, X(w - 40), X(96), bot, 7, 7, BLUE)
    _txt(c, X((w - 40 + 96) / 2), bot - 15, "Evaporator", 7, color=BLACK)
    # suction back to the compressor
    _poly(c, [(X(96), bot), (cx, bot), (cx, cy - r)], BLUE)
    _arrow(c, X(70), bot, "left", BLUE)
    # compressor
    c.setFillColor(colors.HexColor("#E3E3E3"))
    c.setStrokeColor(BLACK)
    c.setLineWidth(0.9)
    c.circle(cx, cy, r, stroke=1, fill=1)
    _txt(c, cx, cy - 2.4, "Compr.", 7, color=BLACK)
    # test points
    marker(c, cx - 15, cy + r + 34, 1)
    marker(c, X(188), top + 11, 2)
    marker(c, right + 12, top - 80, 3)
    marker(c, X(86), bot + 13, 4)
    marker(c, cx - 15, cy - r - 22, 5)


# ---------------------------------------------------------------- static pressure ports
STATIC_H = 50


def static_ports(fids):
    """Port numbers by field id, and the drawing style. Same port assignment as phase 2."""
    if "sp_return_duct" in fids:
        order = ["sp_return_duct", "sp_after_filter", "sp_unit_in", "sp_unit_out", "sp_after_coil"]
        style = "split"
    else:
        order = ["sp_unit_in", "sp_filter_drop", "sp_coil_drop", "sp_unit_out"]
        style = "packaged"
    ports, n = {}, 0
    for f in order:
        if f in fids:
            n += 1
            ports[f] = f"P{n}"
    return ports, style


def _dot_badge(c, px, y_strip_top, label):
    c.setFillColor(BLACK)
    c.circle(px, y_strip_top, 2.2, stroke=0, fill=1)
    c.setStrokeColor(RULE)
    c.setLineWidth(0.5)
    c.line(px, y_strip_top, px, y_strip_top + 5)
    c.setFillColor(BLACK)
    c.circle(px, y_strip_top + 10.5, 5.8, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont("DVB", 7)
    c.drawCentredString(px, y_strip_top + 8.2, label)
    c.setFillColor(BLACK)


def static_diagram(c, x, ytop, w, ports, style):
    h = STATIC_H
    st = ytop - 17          # strip top
    sh = 15                 # strip height
    sb = st - sh
    box = lambda x0, x1, fill=colors.white: (c.setFillColor(fill), c.setStrokeColor(BLACK), c.setLineWidth(0.7),  # noqa: E731
                                             c.rect(x + x0 * w, sb, (x1 - x0) * w, sh, stroke=1, fill=1))
    X = lambda f: x + f * w  # noqa: E731

    def bracket(a, b, text):
        yb = sb - 6
        c.setStrokeColor(GREY)
        c.setLineWidth(0.6)
        p = c.beginPath()
        p.moveTo(a, yb + 3)
        p.lineTo(a, yb)
        p.lineTo(b, yb)
        p.lineTo(b, yb + 3)
        c.drawPath(p, stroke=1, fill=0)
        _txt(c, (a + b) / 2, yb - 7, text, 6.0)

    if style == "split":
        box(0.0, 0.20)
        box(0.20, 0.245, colors.HexColor("#D6DCE5"))
        box(0.245, 0.60)
        box(0.60, 0.74, colors.HexColor("#F2F2F2"))
        box(0.74, 1.0)
        _txt(c, X(0.10), sb + 4.5, "Return duct", 7)
        _txt(c, X(0.4225), sb + 4.5, "Equipment (blower)", 7)
        _txt(c, X(0.87), sb + 4.5, "Supply plenum", 7)
        _zigzag(c, X(0.61), X(0.73), sb + 7.5, 3.5, 3.5, BLACK, 0.5)
        pos = {"sp_return_duct": 0.08, "sp_after_filter": 0.255, "sp_unit_in": 0.32, "sp_unit_out": 0.585, "sp_after_coil": 0.80}
        for fid, lab in ports.items():
            _dot_badge(c, X(pos[fid]), st, lab)
        _txt(c, X(0.196), st + 2.5, "filter", 6.0, anchor="end")
        _txt(c, X(0.67), st + 3, "coil", 6.0)
        if {"sp_return_duct", "sp_after_filter"} <= set(ports):
            bracket(X(0.08), X(0.255), "filter drop")
        if {"sp_unit_in", "sp_unit_out"} <= set(ports):
            bracket(X(0.32), X(0.585), "TESP (add, ignore signs)")
        if {"sp_unit_out", "sp_after_coil"} <= set(ports):
            bracket(X(0.585), X(0.80), "coil drop")
    else:
        box(0.0, 0.17)
        c.setFillColor(colors.HexColor("#FAFAFA"))
        c.setStrokeColor(BLACK)
        c.setLineWidth(0.7)
        c.rect(X(0.20), sb - 4, 0.58 * w, sh + 8, stroke=1, fill=1)
        box(0.25, 0.30, colors.HexColor("#D6DCE5"))
        box(0.41, 0.50, colors.HexColor("#F2F2F2"))
        _zigzag(c, X(0.415), X(0.495), sb + 7.5, 3.5, 3.0, BLACK, 0.5)
        c.setFillColor(colors.white)
        c.circle(X(0.66), sb + sh / 2, 6, stroke=1, fill=1)
        box(0.81, 1.0)
        _txt(c, X(0.085), sb + 4.5, "Return duct", 7)
        _txt(c, X(0.905), sb + 4.5, "Supply duct", 7)
        _txt(c, X(0.275), sb - 12, "filters", 6.0)
        _txt(c, X(0.455), sb - 12, "coil", 6.0)
        _txt(c, X(0.66), sb - 12, "supply fan", 6.0)
        _txt(c, X(0.49), sb - 19, "Packaged unit / air handler (unit inlet P1, outlet last P)", 6.0)
        pos = {"sp_unit_in": [0.185], "sp_filter_drop": [0.235, 0.315], "sp_coil_drop": [0.395, 0.515], "sp_unit_out": [0.795]}
        for fid, lab in ports.items():
            for p in pos[fid]:
                _dot_badge(c, X(p), st, lab)
