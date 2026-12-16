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


def _dot_badge(c, px, y_strip_top, label, sign=None):
    """Port: dot on the duct top, stem, black disc with the port number; sign (+/-) under the disc."""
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
    if sign:
        _txt(c, px + 8.5, y_strip_top + 8.0, sign, 6.0, anchor="start", color=RED if sign.startswith("+") else BLUE, font="DVB")


def _bracket(c, a, b, yb, text, bold=False, up=False):
    c.setStrokeColor(BLACK if bold else GREY)
    c.setLineWidth(0.9 if bold else 0.6)
    d = -3 if up else 3
    p = c.beginPath()
    p.moveTo(a, yb + d)
    p.lineTo(a, yb)
    p.lineTo(b, yb)
    p.lineTo(b, yb + d)
    c.drawPath(p, stroke=1, fill=0)
    _txt(c, (a + b) / 2, yb - 7.5, text, 6.2, color=BLACK if bold else GREY, font="DVB" if bold else "DV")


def _flow(c, x0, x1, y):
    c.setStrokeColor(colors.HexColor("#7F9FBF"))
    c.setLineWidth(0.8)
    c.line(x0, y, x1 - 3, y)
    _arrow(c, x1, y, "right", colors.HexColor("#7F9FBF"), 2.6)


def static_diagram(c, x, ytop, w, ports, style):
    """Side view, air left to right: return duct, equipment, supply duct. Each port has its own number and the sign
    a single-hose reading shows (return -, supply +). Brackets say which readings add (TESP) and which subtract
    (filter / coil drop). Below: how to hook up the manometer."""
    st = ytop - 19          # duct top
    sh = 18                 # duct height
    sb = st - sh
    X = lambda f: x + f * w  # noqa: E731

    def box(x0, x1, fill=colors.white, lw=0.7):
        c.setFillColor(fill)
        c.setStrokeColor(BLACK)
        c.setLineWidth(lw)
        c.rect(X(x0), sb, (x1 - x0) * w, sh, stroke=1, fill=1)

    def filt(x0, x1):
        box(x0, x1, colors.HexColor("#D6DCE5"))
        c.setStrokeColor(GREY)
        c.setLineWidth(0.4)
        for k in range(1, 4):
            xx = X(x0) + k * (x1 - x0) * w / 4
            c.line(xx, sb + 1, xx, st - 1)

    def coil(x0, x1):
        box(x0, x1, colors.HexColor("#F2F2F2"))
        _zigzag(c, X(x0) + 2, X(x1) - 2, sb + sh / 2, 5, 2.6, BLACK, 0.5)

    def fan(cx):
        c.setFillColor(colors.white)
        c.setStrokeColor(BLACK)
        c.setLineWidth(0.7)
        c.circle(X(cx), sb + sh / 2, 6.5, stroke=1, fill=1)
        c.circle(X(cx), sb + sh / 2, 2.0, stroke=1, fill=0)

    under = sb - 7          # labels under the duct
    if style == "split":
        box(0.0, 0.22)
        filt(0.22, 0.26)
        box(0.26, 0.60, colors.HexColor("#FAFAFA"), 1.0)
        fan(0.43)
        coil(0.60, 0.74)
        box(0.74, 1.0)
        _txt(c, X(0.11), sb + 4, "Return duct (−)", 6.5)
        _txt(c, X(0.87), sb + 4, "Supply duct (+)", 6.5)
        _txt(c, X(0.24), under, "filter", 6.0)
        _txt(c, X(0.43), under, "furnace / air handler", 6.0)
        _txt(c, X(0.67), under, "coil", 6.0)
        pos = {"sp_return_duct": 0.10, "sp_after_filter": 0.29, "sp_unit_in": 0.36, "sp_unit_out": 0.565, "sp_after_coil": 0.80}
        sign = {"sp_return_duct": "-", "sp_after_filter": "-", "sp_unit_in": "-", "sp_unit_out": "+", "sp_after_coil": "+"}
        y1, y2 = under - 6, under - 22
        if {"sp_unit_in", "sp_unit_out"} <= set(ports):
            _bracket(c, X(pos["sp_unit_in"]), X(pos["sp_unit_out"]), y1,
                     f"TESP = {ports['sp_unit_in']} + {ports['sp_unit_out']} (ADD, ignore signs)", bold=True)
        if {"sp_return_duct", "sp_after_filter"} <= set(ports):
            _bracket(c, X(pos["sp_return_duct"]), X(pos["sp_after_filter"]), y2,
                     f"filter drop = {ports['sp_return_duct']} − {ports['sp_after_filter']}")
        if {"sp_unit_out", "sp_after_coil"} <= set(ports):
            _bracket(c, X(pos["sp_unit_out"]), X(pos["sp_after_coil"]), y2,
                     f"coil drop = {ports['sp_unit_out']} − {ports['sp_after_coil']}")
    else:
        box(0.0, 0.16)
        c.setFillColor(colors.HexColor("#FAFAFA"))
        c.setStrokeColor(BLACK)
        c.setLineWidth(1.0)
        c.rect(X(0.19), sb - 4, 0.61 * w, sh + 8, stroke=1, fill=1)   # unit cabinet
        filt(0.24, 0.28)
        coil(0.40, 0.50)
        fan(0.66)
        box(0.83, 1.0)
        _txt(c, X(0.08), sb + 4, "Return (−)", 6.5)
        _txt(c, X(0.915), sb + 4, "Supply (+)", 6.5)
        _txt(c, X(0.26), sb - 11, "filters", 6.0)
        _txt(c, X(0.45), sb - 11, "coil", 6.0)
        _txt(c, X(0.66), sb - 11, "fan", 6.0)
        _txt(c, X(0.495), sb - 18, "packaged / wall-mount unit, AHU (cabinet)", 6.0)
        pos = {"sp_unit_in": 0.175, "sp_unit_out": 0.815}
        sign = {"sp_unit_in": "-", "sp_unit_out": "+"}
        pairs = {"sp_filter_drop": (0.225, 0.295, "filters"), "sp_coil_drop": (0.385, 0.515, "coil")}
        for fid, (a, b, what) in pairs.items():
            if fid not in ports:
                continue
            for q in (a, b):
                c.setFillColor(BLACK)
                c.circle(X(q), st, 1.8, stroke=0, fill=1)
                c.setStrokeColor(RULE)
                c.setLineWidth(0.5)
                c.line(X(q), st, X(q), st + 4)
            c.setStrokeColor(BLACK)
            c.setLineWidth(0.6)
            c.line(X(a), st + 4, X(b), st + 4)
            m = (X(a) + X(b)) / 2
            c.line(m, st + 4, m, st + 5)
            c.setFillColor(BLACK)
            c.circle(m, st + 10.5, 5.8, stroke=0, fill=1)
            c.setFillColor(colors.white)
            c.setFont("DVB", 7)
            c.drawCentredString(m, st + 8.2, ports[fid])
            c.setFillColor(BLACK)
        y1 = sb - 27
        if {"sp_unit_in", "sp_unit_out"} <= set(ports):
            _bracket(c, X(pos["sp_unit_in"]), X(pos["sp_unit_out"]), y1,
                     f"TESP = {ports['sp_unit_in']} + {ports['sp_unit_out']} (ADD, ignore signs)", bold=True)
        drops = [ports[f] for f in ("sp_filter_drop", "sp_coil_drop") if f in ports]
        if drops:
            _txt(c, X(0.5), y1 - 16, f"{' and '.join(drops)}: two tips, one each side of the part = its pressure drop", 6.0)
        ports = {k: v for k, v in ports.items() if k in pos}
    rx = 0.15 if style == "packaged" else 0.20
    _flow(c, X(0.02), X(rx) - 4, st - 5)          # air direction, inside the ducts
    _flow(c, X(0.84 if style == "packaged" else 0.76), X(0.985), st - 5)
    for fid, lab in ports.items():
        _dot_badge(c, X(pos[fid]), st, lab)


STATIC_HOOKUP = ("Manometer: zero it first. One hose = one port: hose on the + port, tip facing INTO the air; return reads −, "
                 "supply +. Across a part (filter, coil): upstream tip on +, downstream on −; the reading is the drop.")


STATIC_STEPS = ("Steps: 1) Fan at the speed you are checking; filters in, panels on. 2) 3/8 in. ports in the duct just "
                "outside the unit (rooftop: above the curb); never near heat strips or into the coil / drain pan. "
                "3) Zero, read each port, write it with its sign. If both unit ports read the same sign, TESP is the "
                "difference, not the sum. 4) Plug the holes.")
STATIC_READ = ("Over rated? The biggest share is the problem: compare filter and coil drop with the budget (training sheet: "
               "filter 20%, coil 40%, ducts 40% of rated; NCI commercial: filter 20%, coil 30%), then P(return) vs "
               "P(supply) for the restricted side.")


def static_h(style):
    return 84 if style == "packaged" else 78
