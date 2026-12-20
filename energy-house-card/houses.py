"""The houses the card can draw. Each is plain geometry seen by the scene's one camera (energy_scene5), so the car, the
Wall Connector and the battery pictures fit every house. The layouts follow the three homes in the Tesla app: Classic
(the garage beside a taller house), Compound (a gabled house with a wing of two garages) and Modern (a wide-window
house with a single garage and a roof that falls towards the street). "current" is the Energy page's own house.

build(e, place) -> {key: {slot: svg or number}}. The slots are the places in the scene template that build_card.py opens up.
Scene axes: x runs back from the street, y runs left along the front, z up. A wall faces the street (-x) or the side (-y).
"""
import math

ROOF, WF, WS, GLASS = "url(#eh-hr)", "url(#eh-hf)", "url(#eh-hs)", "url(#eh-hp)"
EDGE, RAKE, FASCIA, DARK = "#5c5e63", "#4b4c50", "#26272a", "#0d0e10"
GRADS = (
    '<linearGradient id="eh-hr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#434448"/><stop offset="1" stop-color="#343538"/></linearGradient>'
    '<linearGradient id="eh-hf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#37383c"/><stop offset="1" stop-color="#28292c"/></linearGradient>'
    '<linearGradient id="eh-hs" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#1d1e21"/><stop offset="1" stop-color="#141517"/></linearGradient>'
    '<linearGradient id="eh-hp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2d2b3b"/><stop offset="1" stop-color="#181820"/></linearGradient>'
)
LIGHTGLOW = 'stroke-linejoin="round"'


def seg(p, a, b):
    """Distance from point p to the segment a-b (2D)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / ((dx * dx + dy * dy) or 1)))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def inside(p, q):
    """Is point p inside the polygon q (2D)?"""
    o = False
    for a, b in zip(q, q[1:] + q[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]):
            o = not o
    return o


def grid_x(tops, sides):
    """The grid X's svg from its tops and sides: a soft glow of the tops, then the sides, then the tops."""
    return ('<g style="fill:var(--gxt)" opacity=".5" filter="url(#eh-soft2)">%s</g><g style="fill:var(--gxs)">%s</g><g style="fill:var(--gxt)">%s</g>'
            % (tops, sides, tops))


def grid_cross(e, g, out=0.4):
    """Grid Status (0.42): while the grid is down the grid line is broken by an X, as in Tesla's app: two small bars lying
    on the ground across the line's run from the wall to the street, `out` of the way out from the wall, each at 45 degrees
    to the line, with a top and sides (coloured by the card: --gxt the top, --gxs the sides) and a soft glow.
    g: the line's scene points [meter, wall foot, street, ...], z up: the X is on the run from the wall foot.
    Only the sides facing the viewer are drawn (the others are hidden under the top).
    -> (the X's tops, its sides, the line's path whole, the line in two pieces with the X between them)"""
    P, line, pts = e.P, e.line, e.pts
    (fx, fy, _), (sx, sy, _) = g[1], g[2]
    n = math.hypot(sx - fx, sy - fy)
    ux, uy = (sx - fx) / n, (sy - fy) / n
    cx, cy = fx + out * (sx - fx), fy + out * (sy - fy)
    A, T, H, G = 0.42, 0.1, 0.06, 0.62           # half an arm, its width and height; half the break in the line (metres)
    R = 6.5                                      # each piece's end stays this far from the X on the picture (its cap is 2.5)
    area = lambda q: sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]))
    shapes = []
    r = math.sqrt(0.5)
    sides, tops = [], []
    for dx, dy in (((ux - uy) * r, (uy + ux) * r), ((ux + uy) * r, (uy - ux) * r)):      # u + v and u - v, v square to u
        nx, ny = -dy, dx
        c = [(cx + s * dx * A + q * nx * T / 2, cy + s * dy * A + q * ny * T / 2) for s, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        up = area([P(x, y, H) for x, y in c])
        for (ax, ay), (bx, by) in zip(c, c[1:] + c[:1]):
            q = [(ax, ay, 0), (bx, by, 0), (bx, by, H), (ax, ay, H)]
            if area([P(*p) for p in q]) * up > 0:
                sides.append('<polygon points="%s"/>' % pts(q)); shapes.append([P(*p) for p in q])
        tops.append('<polygon points="%s"/>' % pts([(x, y, H) for x, y in c])); shapes.append([P(x, y, H) for x, y in c])

    def clear(d):                                # the line's point d metres out from the X: clear of it on the picture?
        p = P(cx + ux * d, cy + uy * d, 0)
        return all(not inside(p, q) and all(seg(p, a, b) >= R for a, b in zip(q, q[1:] + q[:1])) for q in shapes)
    near, far = G, G                             # the break is at least G each way, more where the X reaches further
    while near < out * n and not clear(-near): near += 0.02
    while far < (1 - out) * n and not clear(far): far += 0.02
    whole = '<path class="pipe" d="%s"/>' % line(g)
    pieces = '<path class="pipe" d="%s"/><path class="pipe" d="%s"/>' % (line([g[0], g[1], (cx - ux * near, cy - uy * near, 0)]), line([(cx + ux * far, cy + uy * far, 0)] + list(g[2:])))
    return "".join(tops), "".join(sides), whole, pieces


def build(e, place):
    P, poly, stroke, line, pts = e.P, e.poly, e.stroke, e.line, e.pts

    # ------------------------------------------------------------ walls and what is on them
    class Wall:
        """A spot on a wall: (u to the viewer's right, z up, d out of the wall) -> scene point."""
        def __init__(self, x, y, street):
            self.x, self.y, self.street = x, y, street

        def __call__(self, u, z, d=0.0):
            return (self.x - d, self.y - u, z) if self.street else (self.x + u, self.y - d, z)

        def rect(self, u0, u1, z0, z1, d=0.0):
            return [self(u0, z0, d), self(u1, z0, d), self(u1, z1, d), self(u0, z1, d)]

        def box(self, u0, u1, z0, z1, d, front, side, top, extra=""):
            """Front, top and the one end that shows: the left end on a side wall, the right end on a street wall."""
            u = u1 if self.street else u0
            return (poly([self(u, z0, d), self(u, z0), self(u, z1), self(u, z1, d)], side)
                    + poly([self(u0, z1, d), self(u1, z1, d), self(u1, z1), self(u0, z1)], top)
                    + poly(self.rect(u0, u1, z0, z1, d), front, extra))

    def window(w, u0, u1, z0, z1, cols=2, rows=2, sill=False):
        """-> (frame, panes, glazing bars)"""
        g = 0.09
        fr = poly(w.rect(u0 - g, u1 + g, z0 - g, z1 + g, 0.03), "#17181a", 'stroke="#3c3d42" stroke-width=".9"')
        if sill:
            fr += w.box(u0 - 0.16, u1 + 0.16, z0 - 0.2, z0 - 0.09, 0.14, "#3f4045", "#242528", "#55565b")
        pa = '<polygon points="%s"/>' % pts(w.rect(u0, u1, z0, z1, 0.04))
        bars = "".join(stroke([w(u0 + (u1 - u0) * k / cols, z0, 0.05), w(u0 + (u1 - u0) * k / cols, z1, 0.05)], "#17181a", 2.0) for k in range(1, cols))
        bars += "".join(stroke([w(u0, z0 + (z1 - z0) * k / rows, 0.05), w(u1, z0 + (z1 - z0) * k / rows, 0.05)], "#17181a", 2.0) for k in range(1, rows))
        return fr, pa, bars

    def lamp(w, u, z):
        return w.box(u - 0.09, u + 0.09, z, z + 0.42, 0.14, "#1a1b1d", "#101113", "#4a4b50", 'stroke="#4a4b50" stroke-width=".7"')

    def roller(w, u0, u1, h):
        """A closed garage door: fine slats under a plain header, as the app draws it."""
        n, head = 18, 0.17
        s = (h - head) / n
        return (poly(w.rect(u0, u1, 0, h), "#2b2c30")
                + "".join(stroke([w(u0, k * s - 0.04), w(u1, k * s - 0.04)], "#393a3f", 0.6) + stroke([w(u0, k * s), w(u1, k * s)], "#18191b", 0.9) for k in range(1, n))
                + poly(w.rect(u0, u1, h - head, h), "#35363b") + stroke([w(u0, h - head), w(u1, h - head)], "#121315", 1.3))

    # ------------------------------------------------------------ solar arrays
    def array(z, x0, x1, y0, y1, cols, rows, skip=(), lift=0.09):
        """One slab on the roof plane z(x, y): cols along the eave, rows up the slope. skip: (col, row) left out.
        The eave runs along x when the plane climbs with y, otherwise along y. -> (svg, the glass as path data)"""
        along_x = abs(z(x0, y1) - z(x0, y0)) > abs(z(x1, y0) - z(x0, y0))
        at = lambda x, y, up=lift: (x, y, z(x, y) + up)
        g = 0.07

        def cell(c0, c1, r0, r1, grow=0.0, up=lift):
            if along_x:
                a, b = x0 + (x1 - x0) * c0 / cols - grow, x0 + (x1 - x0) * c1 / cols + grow
                c, d = y0 + (y1 - y0) * r0 / rows - grow, y0 + (y1 - y0) * r1 / rows + grow
                return [at(a, c, up), at(b, c, up), at(b, d, up), at(a, d, up)]
            a, b = y1 - (y1 - y0) * c0 / cols + grow, y1 - (y1 - y0) * c1 / cols - grow
            c, d = x0 + (x1 - x0) * r0 / rows - grow, x0 + (x1 - x0) * r1 / rows + grow
            return [at(c, a, up), at(c, b, up), at(d, b, up), at(d, a, up)]
        parts = [(0, cols, 0, rows)]
        if skip:                                       # the last column stops above the valley
            r = max(r for _, r in skip) + 1
            parts = [(0, cols - 1, 0, rows), (cols - 1, cols, r, rows)]
        out, glass = "", ""
        for p in parts:
            top, foot = cell(*p, g), cell(*p, g, 0.0)
            out += poly([top[0], top[1], foot[1], foot[0]], "#0b0b0d")
            end = (0, 3) if along_x else (1, 2)        # the end of the slab that faces the viewer
            out += poly([top[end[0]], top[end[1]], foot[end[1]], foot[end[0]]], "#0b0b0d")
            out += poly(top, "#17181b", 'stroke="#34353b" stroke-width=".8" stroke-linejoin="round"')
        for p in parts:
            q = cell(*p)
            out += poly(q, GLASS)
            glass += "M" + pts(q).replace(" ", "L") + "Z"
        for c in range(1, cols):
            r0 = max([r for k, r in skip if k in (c - 1, c)] + [-1]) + 1 if skip else 0
            q = cell(c, c, r0, rows)
            out += stroke([q[0], q[3]], "#0a0a0c", 1.1)
        for r in range(1, rows):
            c1 = cols - (1 if any(k == cols - 1 and r <= s for k, s in skip) else 0)
            q = cell(0, c1, r, r)
            out += stroke([q[0], q[1]], "#0a0a0c", 0.9)
        return out, glass

    # ------------------------------------------------------------ roofs with a gable
    def gable_x(x0, x1, y0, y1, ze, m, o, of, t=0.22):
        """Ridge running back from the street. y0/y1: the walls; ze: height of the eaves' edge, o out from the walls; of: how
        far the roof stands out over the gable. -> dict of pieces and the height function of the near slope."""
        ym, zr = (y0 + y1) / 2, ze + m * ((y1 - y0) / 2 + o)
        near = lambda x, y: ze + m * (y - (y0 - o))
        wall_top = lambda y: zr - m * abs(y - ym)
        xf = x0 - of
        slope = [(xf, y0 - o, ze), (x1 + of, y0 - o, ze), (x1 + of, ym, zr), (xf, ym, zr)]
        far = [(xf, y1 + o, ze), (x1 + of, y1 + o, ze), (x1 + of, ym, zr), (xf, ym, zr)]
        roof = ""
        if of:
            roof += poly([(xf, ym, zr - t), (xf, y1 + o, ze - t), (x0, y1 + o, ze - t), (x0, ym, zr - t)], DARK)
        roof += poly(slope, ROOF)
        if t:
            roof += (poly([(xf, ym, zr), (xf, y1 + o, ze), (xf, y1 + o, ze - t), (xf, ym, zr - t)], "#333438")
                     + poly([(xf, y0 - o, ze), (xf, ym, zr), (xf, ym, zr - t), (xf, y0 - o, ze - t)], RAKE)
                     + poly([(xf, y0 - o, ze), (x1 + of, y0 - o, ze), (x1 + of, y0 - o, ze - t), (xf, y0 - o, ze - t)], FASCIA))
        roof += (stroke([(xf, y1 + o, ze), (xf, ym, zr), (x1 + of, ym, zr)], EDGE, 1.3, LIGHTGLOW)
                 + stroke([(xf, ym, zr), (xf, y0 - o, ze), (x1 + of, y0 - o, ze)], EDGE, 1.1, LIGHTGLOW))
        wall = lambda x, a=y0, b=y1, z0=0.0: [(x, a, z0), (x, b, z0), (x, b, wall_top(b)), (x, ym, zr), (x, a, wall_top(a))]
        return {"roof": roof, "near": near, "wall": wall, "planes": [slope, far], "zr": zr, "ym": ym}

    # ------------------------------------------------------------ the meter, its wires and the Powerwall 3, on any wall
    MW, MD, MZ0, MZ1, MZC = e.MW, e.MD, e.MZ0, e.MZ1, e.MZC

    def meter(w):
        """w is centred on the gateway's middle."""
        (gx0, gy0), (gx1, gy1) = P(*w(0, MZ1, MD)), P(*w(0, MZ0, MD))
        grad = ('<linearGradient id="eh-meter" gradientUnits="userSpaceOnUse" x1="%s" y1="%s" x2="%s" y2="%s">'
                '<stop offset="0" stop-color="#a6a8ad"/><stop offset="1" stop-color="#8d8f94"/></linearGradient>' % (gx0, gy0, gx1, gy1))
        lx, ly = P(*w(0, MZ0 + 0.2 * (MZ1 - MZ0), MD))
        svg = (w.box(-MW, MW, MZ0, MZ1, MD, "url(#eh-meter)", "#55575c", "#b9bbbf", 'stroke="#8d8f94" stroke-width="1.6" stroke-linejoin="round"')
               + '<circle cx="%s" cy="%s" r="5.2" fill="#ffffff" opacity=".22" filter="url(#eh-soft3)"/>' % (lx, ly)
               + '<circle cx="%s" cy="%s" r="3.5" fill="#ffffff" stroke="#73757a" stroke-width=".7"/>' % (lx, ly))
        shadow = poly([w(-MW + 0.03, MZ0 - 0.14), w(MW + 0.3, MZ0 - 0.14), w(MW + 0.3, MZ1 - 0.1), w(-MW + 0.03, MZ1 - 0.1)],
                      "#000000", 'opacity=".55" filter="url(#eh-soft3)"')
        return grad, svg, shadow

    def powerwall_3(w):
        """The scene's own Powerwall 3, for the street wall (w is centred on the unit): the same body, glass, sheen and mark.
        Its light is on the left edge, which this side of the house hides, so it shows as a slim line along the front."""
        k = e.PW_K
        hw, d, z0, h = 0.3045 * k, 0.193 * k, 0.04, 1.099 * k
        f = lambda s, t: w(-hw + 2 * hw * s, z0 + t * h, d)
        u = 0.17 * k
        mark = lambda uv: [w(a * u, z0 + 0.73 * h + b * u, d) for a, b in uv]
        t1 = [(-0.5, 0.42), (-0.25, 0.5), (0, 0.52), (0.25, 0.5), (0.5, 0.42), (0.4, 0.36), (0.2, 0.42), (0, 0.44), (-0.2, 0.42), (-0.4, 0.36)]
        t2 = [(-0.36, 0.3), (-0.15, 0.36), (0, 0.37), (0.15, 0.36), (0.36, 0.3), (0.3, 0.22), (0.12, 0.27), (0.085, 0.27), (0, -0.5), (-0.085, 0.27),
              (-0.12, 0.27), (-0.3, 0.22)]
        a, b = P(*w(-hw - 0.15, z0 + 0.03 * k, d * 0.95)), P(*w(-hw - 0.03, z0 + 0.03 * k, d * 0.95))
        full = round(a[1] - P(*w(-hw - 0.15, z0 + h - 0.03 * k, d * 0.95))[1], 1)
        strip = ('${f > 0 ? `<polygon points="%s,%s %s,%s %s,${(%s - f * %s).toFixed(1)} %s,${(%s - f * %s).toFixed(1)}" fill="#00E286" ${pulse ? \'class="eh-soe" \' : \'\'}filter="url(#eh-glow)"/>` : \'\'}'
                 % (a[0], a[1], b[0], b[1], b[0], b[1], full, a[0], a[1], full))
        svg = (shade(w, -hw, hw, d, z0 + h, k) + strip
               + w.box(-hw, hw, z0, z0 + h, d, "#dcdde0", "#0c0d0f", "#1b1c1f", 'stroke="#dcdde0" stroke-width="3" stroke-linejoin="round"')
               + poly([f(0.1, 0.99), f(0.99, 0.99), f(0.99, 0.2)], "#ecedef", 'stroke="#ecedef" stroke-width="1.5" stroke-linejoin="round"')
               + poly(mark(t1), "#ffffff") + poly(mark(t2), "#ffffff"))
        return "(f, pulse) => `%s`" % svg, hw

    def shade(w, u0, u1, d, z1, k):
        """What a unit standing at the street wall darkens: the ground before it and the wall on its left."""
        return (poly([w(u0 - 0.15 * k, 0, d + 0.3 * k), w(u1 + 0.25 * k, 0, d + 0.3 * k), w(u1 + 0.25 * k, 0), w(u0 - 0.15 * k, 0)], "#000000", 'opacity=".6" filter="url(#eh-soft2)"')
                + poly([w(u0 - 0.3 * k, 0), w(u0 + 0.05, 0), w(u0 + 0.05, z1), w(u0 - 0.3 * k, z1 - 0.2 * k)], "#000000", 'opacity=".5" filter="url(#eh-soft2)"'))

    # ------------------------------------------------------------ parts of the scene every house needs
    def garage(da, db, h):
        """The bay the car parks in: door opening, inside, closed door, frame. The Wall Connector hangs on its far wall."""
        door = [(0, da, 0), (0, db, 0), (0, db, h), (0, da, h)]
        gd, iw = 7.4, P(0, db, 1) + P(3.2, db, 1)
        dy = db - e.DB
        a, b = P(0.8, e.DB, 1.4), P(0.8, db, 1.4)
        keep = e.CABLE_TOP
        e.CABLE_TOP = (keep[0], keep[1] + dy, keep[2])
        c = e._cable_3d()
        c = [(e.CABLE_TOP[0], e.CABLE_TOP[1], e.CABLE_TOP[2] + 0.5)] + c + [c[-1]]
        e.CABLE_TOP = keep
        d_ = e._spline(c, 1, len(c) - 2)
        cable = (
            '<path d="%s" fill="none" stroke="#000000" stroke-opacity=".6" stroke-width="%s" stroke-linecap="round" transform="translate(0.8 1.6)" filter="url(#eh-soft3)"/>' % (e._spline(c, *e.CABLE_FLOOR), e.WC_CABLE_W + 2.5)
            + '<path d="%s" fill="none" stroke="#3f4146" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (d_, e.WC_CABLE_W)
            + '<path d="%s" fill="none" stroke="#0d0e10" stroke-width="%s" stroke-linecap="round"/>' % (e._spline(c, e.CABLE_HANDLE, len(c) - 2), e.WC_CABLE_W + 1.8))
        return {
            "door": '<clipPath id="eh-door"><polygon points="%s"/></clipPath>' % pts(door),
            "inside": poly(door, "#0b0c0d") + '<g clip-path="url(#eh-door)">' + poly([(0, da, 0), (gd, da, 0), (gd, db, 0), (0, db, 0)], "#1c1d20")
            + '<linearGradient id="eh-iw" gradientUnits="userSpaceOnUse" x1="%s" y1="%s" x2="%s" y2="%s"><stop offset="0" stop-color="#2b2c31"/><stop offset="1" stop-color="#131417"/></linearGradient>' % iw
            + poly([(0, db, 0), (gd, db, 0), (gd, db, h + 0.4), (0, db, h + 0.4)], "url(#eh-iw)")
            + poly([(gd, da, 0), (gd, db, 0), (gd, db, h + 0.4), (gd, da, h + 0.4)], "#101113") + "</g>",
            "closed": roller(Wall(0, 0, True), -db, -da, h),
            "frame": '<polygon points="%s" fill="none" stroke="#4a4c52" stroke-width="1.4" stroke-linejoin="round"/>' % pts(door),
            "wc": "translate(%.1f %.1f)" % (b[0] - a[0], b[1] - a[1]), "cable": cable, "cableD": d_,
        }

    def light(name, w, u0, u1, color, strength, reach=1.8):
        """Window light lying on the ground in front of a wall. -> (gradient, opening of the polygon: the template adds its strength)"""
        (a, b), (c, d) = P(*w((u0 + u1) / 2, 0)), P(*w((u0 + u1) / 2, 0, reach))
        return ('<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="%s" y1="%s" x2="%s" y2="%s"><stop offset="0" stop-color="%s" stop-opacity="%s"/><stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient>'
                % (name, a, b, c, d, color, strength, color),
                '<polygon points="%s" fill="url(#%s)" filter="url(#eh-soft2)"' % (pts([w(u0, 0), w(u1, 0), w(u1, 0, reach), w(u0, 0, reach)]), name))

    def ground(footprints, bays):
        cx = [P(*q) for f in footprints for q in f]
        mx, my = sum(q[0] for q in cx) / len(cx), max(q[1] for q in cx)
        g = '<ellipse cx="%.0f" cy="%.0f" rx="640" ry="220" fill="url(#eh-floor)"/>' % (mx, my - 40)
        for f in footprints:
            g += poly(f, "#000000", 'opacity=".5" filter="url(#eh-soft)"')
        for da, db in bays:
            g += poly([(e.DRIVE_X, da + 0.25, 0), (0.6, da + 0.25, 0), (0.6, db - 0.25, 0), (e.DRIVE_X, db - 0.25, 0)], "url(#eh-drive)", 'filter="url(#eh-soft)"')
        return g

    foot = lambda x0, x1, y0, y1: [(x0 - 0.9, y0 - 0.7, 0), (x1 + 0.8, y0 - 0.7, 0), (x1 + 0.8, y1 + 0.5, 0), (x0 - 0.9, y1 + 0.5, 0)]

    def drive_grad(da, db):
        a = e._fade(0, e.DRIVE_X + 1.2, (da + db) / 2)
        return '<linearGradient id="eh-drive" gradientUnits="userSpaceOnUse" x1="%s" y1="%s" x2="%s" y2="%s"><stop offset="0" stop-color="#ffffff" stop-opacity=".09"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>' % a

    def glass_clip(path):
        return '<clipPath id="eh-pvc"><path d="%s"/></clipPath>' % path

    def finish(h, planes, anchors, k, left, base=500.0):
        """Puts the house in the picture (scaled by k, its left-most point at `left`, the garage corner's foot at `base`) and works
        out where the labels go: above the roofs at the top, in one row at the bottom. anchors: name -> scene point."""
        roofs = [[P(*p) for p in pl] for pl in planes]
        tx, ty = left - k * min(x for r in roofs for x, _ in r), base - k * P(0, 0, 0)[1]
        v = lambda p: (round(tx + k * p[0], 1), round(ty + k * p[1], 1))
        roofs = [[v(p) for p in r] for r in roofs]

        def top(x):
            ys = [y1 + (y2 - y1) * (x - x1) / (x2 - x1) for r in roofs for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]) if min(x1, x2) <= x <= max(x1, x2) and x1 != x2]
            return min(ys) if ys else None
        at = {}
        for n, p in anchors.items():
            x, y = v(P(*p))
            if n in ("grid", "batt"):
                at[n] = [x, round(y + (8 if n == "grid" else 10), 1), e.GRID_BOTTOM]
            else:
                ys = [t for t in (top(x + d) for d in range(-4, 111, 6)) if t is not None]
                at[n] = [x, y, max(12, round(min(ys + [y - 60]) - 12) - e.LBL_H)]
        if "ev2" in at and abs(at["ev2"][0] - at["ev"][0]) < 165:    # the two cars' labels one above the other, the left one higher
            at["ev2"][2] = at["ev"][2] + (-48 if at["ev2"][0] < at["ev"][0] else 48)
        h["view"] = "translate(%.1f %.1f) scale(%s)" % (tx, ty, k)
        g = h.pop("gridG", None)
        if g:                                       # Grid Status: the X, and the grid line broken under it
            tops, sides, whole, pieces = grid_cross(e, g)
            h["gridX"] = grid_x(tops, sides)
            assert h["pipes"].count(whole) == 1
            h["pipesX"] = h["pipes"].replace(whole, pieces)
        h["at"] = at
        return h

    houses = {}

    # ============================================================ the Energy page's house, exactly as it was
    path = lambda q: "M" + pts(q).replace(" ", "L") + "Z"
    tone = lambda i: e.DEFS[e.DEFS.index('<linearGradient id="%s"' % i):].split("</linearGradient>")[0] + "</linearGradient>"
    houses["current"] = {
        "view": "", "bat": "", "wc": "", "defs": e.clipdef + "".join(tone(i) for i in ("eh-refl", "eh-drive", "eh-walk", "eh-meter")) + glass_clip(path(e.PV_RECT)),
        "ground": e.ground, "back": e.roof_slivers + e.main_front_wall + e.arch_frame, "pv2": "", "pv2d": "", "panes2": e.arch_pane,
        "front": e.arch_mullions + e.front_hip_roof + e.garage_front, "inside": e.interior, "closed": e.closed_door, "frame": e.door_frame, "side": e.side_wall,
        "refl": e.reflection, "frames": e.frames, "panes": e.panes, "bars": e.mullions,
        "pipes": e.meter_shadow + "".join('<path class="pipe" d="%s"/>' % d for d in (e.PATH_GRID, e.PATH_HOME, e.PATH_SOLAR)),
        "grid": [e.PATH_GRID, e.PATH_GRID_R], "home": [e.PATH_HOME, e.PATH_HOME2, e.PATH_HOME3], "solar": e.PATH_SOLAR_R,
        "meter": e.meter, "roof": e.near_roof_base, "pv": e.near_roof_pv, "pvd": path(e.PV_RECT), "band": e.SKY_PV_BAND,
        "slide": [round(v, 1) for v in e.SKY_PV_E], "cable": e.WC_CABLE, "cableD": e.WC_CABLE_D,
        "at": {"ev": [e.EV_X, e.EV_Y, e.EV_TOP], "home": [e.HOME_X, e.HOME_Y, e.HOME_TOP], "solar": [e.SOL_X, e.SOL_Y, e.SOL_TOP],
               "grid": [e.GRID_X, e.GRID_Y + 8, e.GRID_BOTTOM], "batt": [e.PWL_X, e.PWL_Y + 10, e.GRID_BOTTOM]},
    }

    def wires(w, grid, home, solar_top):
        """w: the gateway's spot. grid: scene points from the street to the wall's foot; home: points on from the gateway, as (wall, u)."""
        dz = e._HOME_DZ
        home_ = [line([w(home[0], MZC - i * dz)] + [q(u, MZC - i * dz) for q, u in home[1:]]) for i in range(3)]
        g = [w(0, MZ0), w(0, 0)] + grid
        sol = line([w(0, solar_top), w(0, MZ1)])
        return {"gridG": g, "grid": [line(g[::-1]), line(g)], "home": home_, "solar": sol, "gridfoot": "".join('<path class="pipe" d="%s"/>' % d for d in (line(g), home_[0], sol))}

    def band(corners):
        """The glint's strip and how far it slides: across the array given by its four corners (eave first)."""
        c = [P(*q) for q in corners]
        ex, ey = c[1][0] - c[0][0], c[1][1] - c[0][1]
        at = lambda b, f: (b[0] + ex * f, b[1] + ey * f)
        return " ".join("%.1f,%.1f" % q for q in (at(c[0], 0), at(c[0], 0.22), at(c[3], 0.42), at(c[3], 0.2))), [round(ex, 1), round(ey, 1)]

    side_at, street_at = lambda x, y: Wall(x, y, False), lambda x, y: Wall(x, y, True)
    ZE, O, T = e.ZE, e.O, e.T

    # ============================================================ Classic: the garage in front, the taller house behind it
    D, GW = 11.6, 6.6
    ga = gable_x(0, D, 0, GW, ZE, 0.69, O, O, T)
    hx, hb, hy0, hy1 = 1.95, 13.4, 6.6, 13.2
    ho = gable_x(hx, hb, hy0, hy1, 4.05, 0.69, 0.28, 0.3)
    px, pz0, pz1, py = 0.5, 3.35, 3.85, hy1 + 1.2                     # porch: front edge, its roof's height there and at the house, far end
    lw = street_at(hx - 0.45, 0)                                     # the lower front wall stands a little forward
    wins = [window(lw, -y - 0.85, -y, 1.0, 2.65) for y in (7.7, 9.15, 10.6)]
    up = street_at(hx, 0)
    small = [window(up, -y - 0.95, -y, 4.25, 4.72, 2, 1) for y in (8.2, 9.42, 10.64)]
    # the front door: frame, leaf with two raised panels, handle and a step, as on Compound
    door = (poly(lw.rect(-13.02, -11.88, 0, 2.62, 0.02), "#17181a", 'stroke="#45464b" stroke-width="1"')
            + poly(lw.rect(-12.92, -11.98, 0.1, 2.52, 0.03), "#2a2b2f")
            + "".join(poly(lw.rect(-12.77, -12.13, z0, z1, 0.04), "#222327", 'stroke="#393a3f" stroke-width=".7"') for z0, z1 in ((0.32, 1.22), (1.42, 2.34)))
            + stroke([lw(-12.08, 1.12, 0.08), lw(-12.08, 1.42, 0.08)], "#8d9096", 1.6, 'stroke-linecap="round"')
            + lw.box(-13.12, -11.78, 0, 0.1, 0.4, "#3a3b40", "#202124", "#4a4b50"))
    post = lambda x, y: street_at(x, y).box(-0.11, 0.11, 0.1, pz0 - 0.2, 0.22, "#3a3b40", "#1b1c1e", "#3a3b40")
    back = (poly(ho["wall"](hx), WF)
            + poly(lw.rect(-hy1, -hy0, 0, pz1), WF)
            + door
            + poly(up.rect(-11.75, -8.05, 4.08, 4.9, 0.02), "#222327", 'stroke="#3c3d42" stroke-width=".8"')
            + "".join(w[0] for w in wins + small) + ho["roof"])
    pv2, pv2d = array(ho["near"], 2.6, 12.9, hy0 + 0.25, ho["ym"] - 0.45, 6, 4)
    porch = (post(hx - 0.1, py - 0.35) + post(px + 0.35, py - 0.35)
             + poly([(px, hy0 - 0.6, pz0), (px, py, pz0), (hx, py, pz1), (hx, hy0 - 0.6, pz1)], "url(#eh-hs)")
             + poly([(px, hy0 - 0.6, pz0), (px, py, pz0), (px, py, pz0 - 0.24), (px, hy0 - 0.6, pz0 - 0.24)], RAKE)
             + stroke([(px, hy0 - 0.6, pz0), (px, py, pz0)], EDGE, 1.1))
    da, db = 0.56, GW - 0.56                                          # (0.49.2) the door in the middle of its wall, under the ridge
    g = garage(da, db, 2.6)
    cut = "M%.1f %.1fL%.1f %.1fV600H%.1fZ" % (P(0, db, 0)[0], P(0, db, 0)[1] - 1.4, P(0, da, 0)[0] + 0.3, P(0, da, 0)[1] - 1.4, P(0, db, 0)[0])   # the user's own car picture in front of the door
    gw, sw = street_at(0, 0), side_at(0, 0)
    w1, w2 = window(sw, 8.35, 9.25, 0.75, 2.45), window(sw, 9.6, 10.5, 0.75, 2.45)
    mw = side_at(e.MX, 0)
    mg, ms, msh = meter(mw)
    wi = wires(mw, [(e.MX, -4.3, 0)], (MW, (sw, 8.25)), ZE - T - 0.08)
    lg, lp = light("eh-refl", sw, 8.35, 10.5, "#f4ecd6", ".16")
    pv, pvd = array(ga["near"], 0.75, 10.95, 0.3, ga["ym"] - 0.42, 6, 4)
    b, s_ = band([(0.75, 0.3, ga["near"](0, 0.3)), (10.95, 0.3, ga["near"](0, 0.3)), (10.95, 2.9, ga["near"](0, 2.9)), (0.75, 2.9, ga["near"](0, 2.9))])
    over = lambda x, y: (x, y, ga["near"](x, y) + 0.06)
    pipe = '<path class="pipe" d="%s"/>' % line([(e.XS, -O, ZE - T), (e.XS, -O, ZE + 0.03), over(e.XS, 0.32)])
    houses["classic"] = finish({
        **g, "cut": cut, "bat": "", "defs": GRADS + g["door"] + mg + lg + drive_grad(da, db) + glass_clip(pvd),
        "ground": ground([foot(0, D, 0, GW), foot(hx - 0.5, hb, hy0, hy1)], [(da, db)]),
        "back": back, "pv2": pv2, "pv2d": pv2d, "panes2": "".join(w[1] for w in wins + small),
        "front": "".join(w[2] for w in wins + small) + porch + poly(ga["wall"](0), WF),
        "side": poly(sw.rect(0, D, 0, e.H), WS) + w1[0] + w2[0],
        "refl": lp, "frames": "", "panes": w1[1] + w2[1], "bars": w1[2] + w2[2], "pipes": msh + wi["gridfoot"], "gridG": wi["gridG"], "grid": wi["grid"], "home": wi["home"],
        "solar": wi["solar"], "meter": ms, "meterAt": [round(v, 1) for v in P(*mw(0, (MZ0 + MZ1) / 2, MD))], "meterG": mg, "meterShadow": msh, "roof": ga["roof"], "pv": pipe + pv, "pvd": pvd, "band": b, "slide": s_,
    }, ga["planes"] + ho["planes"] + [[(px, py, pz0), (px, hy0, pz0), (hx, py, pz1)]],
        {"ev": e.car_pt(e.CAR_REAR + 0.75, e.Y0 + 0.55, 1.2), "home": (10.05, 0, 1.6), "solar": (8.4, 1.65, ga["near"](0, 1.65)), "grid": (e.MX, -4.3, 0),
         "batt": (e.PW_XC, e.PWY, 0.04)}, 0.85, 85)

    # ============================================================ Compound: a gabled house with a wing of two garages
    K = 4.2
    X, Y, Z = lambda v: (v - 0.43) * K, lambda v: (3.14 - v) * K, lambda v: (v - 0.04) * K       # from the plan: across, back, up
    ly, lx, lh, lb = Y(0.09), X(-1.29), Z(1.0), X(2.04)               # the house's side wall, front, wall height, back
    lo = gable_x(X(-1.12), lb, ly, Y(-1.68), Z(0.98), 0.69, 0.28, 0.24)
    hood = [(X(-1.36), ly - 0.12, Z(0.76)), (X(-1.36), Y(-1.68) + 0.12, Z(0.76)), (X(-1.12), Y(-1.68) + 0.12, Z(0.97)), (X(-1.12), ly - 0.12, Z(0.97))]   # the small roof over the windows
    lf, ls = street_at(lx, 0), side_at(0, ly)
    tall = [window(lf, -Y(v) - 0.98, -Y(v), Z(0.23), Z(0.69), 2, 2, True) for v in (-0.16, -0.6, -1.07)]
    gx, gm = X(-1.12), lo["ym"]
    tri = lambda c, d: [(gx - d, gm - c, Z(1.09)), (gx - d, gm + c, Z(1.09)), (gx - d, gm, Z(1.09) + c * 0.69)]
    ze_w, m_w = Z(0.89), 0.574
    xr, zr = X(1.33), Z(1.43)
    wing = lambda x, y: ze_w + m_w * (x - X(0.39))
    near_end, wx = -0.25, X(0.39)
    vx = wx + (Z(0.98) - ze_w) / m_w                                  # where the wing's roof reaches the house's eaves
    vy = ly - 0.28 + (zr - Z(0.98)) / 0.69                            # and where its ridge runs into the house's roof
    wroof = [(wx, near_end, ze_w), (wx, ly, ze_w), (vx, ly - 0.28, Z(0.98)), (xr, vy, zr), (xr, near_end, zr)]
    wfar = [(xr, near_end, zr), (xr, vy, zr), (X(2.22), ly, ze_w), (X(2.22), near_end, ze_w)]
    low = lambda q: (q[0], q[1], q[2] - 0.16)
    back = (poly(lo["wall"](gx), WF) + poly(tri(1.95, 0.02), "#17181a", 'stroke="#4b4c50" stroke-width="1"')
            + poly(lf.rect(-Y(-1.68), -ly, 0, Z(0.8)), WF)
            + poly([(lx, ly, 0), (lb, ly, 0), (lb, ly, lh), (gx, ly, lh), (lx, ly, Z(0.8))], WS)
            + "".join(w[0] for w in tall)
            + poly(hood, ROOF) + poly([hood[0], hood[3], low(hood[3]), low(hood[0])], FASCIA) + poly([hood[0], hood[1], low(hood[1]), low(hood[0])], RAKE)
            + stroke([hood[1], hood[0], hood[3]], EDGE, 1.1, LIGHTGLOW) + lo["roof"])
    ax0, ax1, ay0, ay1 = X(-1.08), X(0.82), ly + 0.02, lo["ym"] - 0.3
    pva, pad = array(lo["near"], ax0, ax1, ay0, ay1, 6, 4, skip=((5, 0), (5, 1)))
    c1 = [(gx - 0.05, gm, Z(1.09)), (gx - 0.05, gm, Z(1.09) + 1.9 * 0.69)]
    c2 = [(gx - 0.05, gm - 1.1, Z(1.22)), (gx - 0.05, gm + 1.1, Z(1.22))]
    da, db, dh, da2, db2 = Y(3.03), Y(1.97) + 0.4, Z(0.7), Y(1.9) + 0.4, Y(0.83)     # the near bay a little wider, so the cable shows
    g = garage(da, db, dh)
    wf, wend = street_at(0, 0), side_at(0, 0)
    # the second bay, for a second car: its door opens (open2 in place of closed2 in the front) and the car, its charger and
    # cable are drawn as in the first bay, moved over by bay2. The car's own clip (eh-door2) is bay 2's opening moved back.
    g2 = garage(da2, db2, dh)
    sh = [q - p for p, q in zip(P(0, db, 0), P(0, db2, 0))]
    closed2 = roller(wf, -db2, -da2, dh)
    bay2 = {"bay2": "translate(%.1f %.1f)" % tuple(sh), "closed2": closed2,
            "open2": g2["inside"].replace("url(#eh-door)", "url(#eh-door2h)").replace('id="eh-iw"', 'id="eh-iw2"').replace("url(#eh-iw)", "url(#eh-iw2)")}
    door2 = (g2["door"].replace('id="eh-door"', 'id="eh-door2h"')
             + '<clipPath id="eh-door2"><polygon points="%s"/></clipPath>' % pts([(0, db + da2 - db2, 0), (0, db, 0), (0, db, dh), (0, db + da2 - db2, dh)]))
    dr0, dr1 = -Y(0.35), -Y(0.6)                                      # the front door
    front = ("".join(w[2] for w in tall) + stroke(*(c1, "#17181a", 2)) + stroke(*(c2, "#17181a", 2))
             + poly(wf.rect(-ly, 0, 0, Z(0.9)), WF)
             + poly(wf.rect(dr0 - 0.1, dr1 + 0.1, 0.1, Z(0.66), 0.02), "#17181a", 'stroke="#45464b" stroke-width="1"')
             + poly(wf.rect(dr0, dr1, 0.12, Z(0.63), 0.03), "#2a2b2f") + poly(wf.rect(dr0 + 0.2, dr1 - 0.2, 0.4, Z(0.58), 0.04), "#222327", 'stroke="#393a3f" stroke-width=".7"')
             + stroke([wf(dr1 - 0.1, 1.0, 0.08), wf(dr1 - 0.1, 1.6, 0.08)], "#8d9096", 1.6, 'stroke-linecap="round"')
             + wf.box(dr0 - 0.3, dr1 + 0.3, 0, 0.12, 0.6, "#3a3b40", "#202124", "#4a4b50")
             + lamp(wf, dr0 - 0.42, 2.05) + lamp(wf, dr1 + 0.4, 2.05)
             + closed2 + poly(wf.rect(-db2, -da2, 0, dh), "none", 'stroke="#4a4c52" stroke-width="1.4"'))
    gab = [(0, 0, 0), (X(2.21), 0, 0), (X(2.21), 0, Z(0.9)), (xr, 0, zr), (0, 0, Z(0.9))]
    t = 0.2
    rf = (poly([(xr, near_end, zr - t), (X(2.22), near_end, ze_w - t), (X(2.22), 0, ze_w - t), (xr, 0, zr - t)], DARK)
          + poly(wroof, ROOF)
          + poly([(xr, near_end, zr), (X(2.22), near_end, ze_w), (X(2.22), near_end, ze_w - t), (xr, near_end, zr - t)], "#1f2023")
          + poly([(wx, near_end, ze_w), (xr, near_end, zr), (xr, near_end, zr - t), (wx, near_end, ze_w - t)], FASCIA)
          + poly([(wx, near_end, ze_w), (wx, ly, ze_w), (wx, ly, ze_w - t), (wx, near_end, ze_w - t)], RAKE)
          + stroke([(wx, ly, ze_w), (wx, near_end, ze_w), (xr, near_end, zr), (xr, vy, zr)], EDGE, 1.2, LIGHTGLOW)
          + stroke([(vx, ly - 0.28, Z(0.98)), (xr, vy, zr)], "#1b1c1f", 1.6))
    pvb, pbd = array(wing, X(0.5), X(1.22), Y(2.82), Y(0.45), 7, 4)
    mx = X(-0.28)
    mw = side_at(mx, ly)
    mg, ms, msh = meter(mw)
    wi = wires(mw, [(mx, ly - 5.2, 0)], (MW, (ls, 0), (wf, dr0 - 0.15)), Z(0.98) - 0.22 - 0.04)
    ex = mx - 0.28 * math.tan(e.A)
    over = lambda y: (ex, y, lo["near"](ex, y) + 0.06)
    pipe = '<path class="pipe" d="%s"/>' % line([(ex, ly - 0.28, Z(0.98) - 0.22), (ex, ly - 0.28, Z(0.98) + 0.03), over(ly + 0.05)])
    a0, a1 = P(e.MX, 0, 0), P(mx, ly, 0)
    q0, q1 = P(e.PW_XC, 0, 2), P(mx - e.MX + e.PW_XC, ly, 2)
    r = (P(mx, ly, 0)[1] - P(mx, ly, 3)[1]) / (P(e.MX, 0, 0)[1] - P(e.MX, 0, 3)[1])
    lg, lp = light("eh-refl", lf, -Y(-1.29), -Y(-0.16), "#f4ecd6", ".12")
    b, s_ = band([(X(0.5), Y(0.45), wing(X(0.5), 0)), (X(0.5), Y(2.82), wing(X(0.5), 0)), (X(1.22), Y(2.82), wing(X(1.22), 0)), (X(1.22), Y(0.45), wing(X(1.22), 0))])
    houses["compound"] = finish({
        **g, **bay2, "bat": "translate(%.2f %.2f) scale(%.4f)" % (a1[0] - r * a0[0], a1[1] - r * a0[1], r),
        "defs": GRADS + g["door"] + door2 + mg + lg + drive_grad(da, db) + glass_clip(pad + pbd),
        "ground": ground([foot(0, X(2.21), 0, ly), foot(lx, lb, ly, Y(-1.68))], [(da, db)]),
        "back": back, "pv2": "", "pv2d": "", "panes2": "".join(w[1] for w in tall) + '<polygon points="%s"/>' % pts(tri(1.72, 0.03)),
        "front": front, "side": poly(gab, WS), "refl": lp, "frames": "", "panes": "", "bars": "",
        "pipes": msh + wi["gridfoot"], "gridG": wi["gridG"], "grid": wi["grid"], "home": wi["home"], "solar": wi["solar"], "meter": ms,
        "roof": rf, "pv": pipe + pva + pvb, "pvd": pad + pbd, "band": b, "slide": s_,
    }, lo["planes"] + [wroof, wfar, hood],
        {"ev": e.car_pt(e.CAR_REAR + 0.75, e.Y0 + 0.55, 1.2), "ev2": tuple(a + b for a, b in zip(e.car_pt(e.CAR_REAR + 0.75, e.Y0 + 0.55, 1.2), (0, db2 - db, 0))), "home": (0, Y(0.48), 1.9), "solar": ((ax0 + ax1) / 2 - 1.2, (ay0 + ay1) / 2, lo["near"](0, (ay0 + ay1) / 2)),
         "grid": (mx, ly - 5.2, 0), "batt": (mx - e.MX + e.PW_XC, ly + e.PWY, 0.04)}, 0.7, 50)

    # ============================================================ Modern: one contemporary block. On the right the single-storey
    # garage under a low single-slope roof that carries the solar array; on the left the two-storey part, standing forward of
    # the garage toward the street, its upper floor a wood box standing further forward over the entrance, under a taller roof
    # that falls the other way, with high windows where it rises over the garage's roof.
    TRIM, TRIM2 = "#141517", "#1c1d20"
    WOOD = "url(#eh-wd)"
    wood_grad = ('<linearGradient id="eh-wd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#55402f"/>'
                 '<stop offset="1" stop-color="#3a2b21"/></linearGradient>')
    D, W, ys = 8.0, 17.6, 9.6
    F = 4.8                                                           # how far the two-storey part stands forward of the garage
    G, cf = 3.2, 1.2                                                  # the upper floor's level, how far it stands forward
    t = 0.28                                                          # roof thickness
    rL = lambda y: 3.7 + 0.095 * y                                    # the garage's roof, falling to its end
    rT = lambda y: 6.9 - 0.08 * (y - ys)                              # the wood box's roof, falling to the far end
    oL, eL, oT = 0.5, 0.45, 0.4                                       # overhangs
    gf, ge, hf, up, ue = street_at(0, 0), side_at(0, 0), street_at(-F, 0), street_at(-F - cf, 0), side_at(0, ys)
    def boards(w, u0, u1, z0, top, step=0.3):
        """Horizontal cladding lines on a wall, up to top(u)."""
        s, z = "", z0 + step
        while z < max(top(u0), top(u1)) - 0.05:
            a, b = (u0, u1) if top(u0) > z and top(u1) > z else ((u0, u0 + (u1 - u0) * (top(u0) - z) / (top(u0) - top(u1))) if top(u0) > z else (u1 - (u1 - u0) * (top(u1) - z) / (top(u1) - top(u0)), u1))
            s += stroke([w(a, z, 0.01), w(b, z, 0.01)], "#2a1f17", 0.7, 'stroke-opacity=".7"')
            z += step
        return s
    def win(w, u0, u1, z0, z1, cols, rows=1):
        g = 0.1
        fr = poly(w.rect(u0 - g, u1 + g, z0 - g, z1 + g, 0.03), "#0f1011", 'stroke="#2c2d31" stroke-width=".9"')
        pa = '<polygon points="%s"/>' % pts(w.rect(u0, u1, z0, z1, 0.04))
        bars = "".join(stroke([w(u0 + (u1 - u0) * k / cols, z0, 0.05), w(u0 + (u1 - u0) * k / cols, z1, 0.05)], "#0f1011", 2.4) for k in range(1, cols))
        bars += "".join(stroke([w(u0, z0 + (z1 - z0) * k / rows, 0.05), w(u1, z0 + (z1 - z0) * k / rows, 0.05)], "#0f1011", 2.0) for k in range(1, rows))
        return fr, pa, bars
    def sconce(w, u, z):
        return w.box(u - 0.07, u + 0.07, z, z + 0.4, 0.14, "#111214", "#0b0c0d", "#2a2b2f"), '<polygon points="%s"/>' % pts(w.rect(u - 0.035, u + 0.035, z + 0.05, z + 0.35, 0.145))
    # the two-storey part, ground floor: glass from floor to ceiling at the front; on its side, facing the drive, the front
    # door with a glass strip beside it, a wood panel and a flat black canopy over it
    dL, dR = -2.8, -1.7                                               # the door, as u on the side wall (u = x)
    door = (poly(ue.rect(dL - 0.08, dR + 0.08, 0, 2.58, 0.02), "#0f1011", 'stroke="#2c2d31" stroke-width=".9"')
            + poly(ue.rect(dL, dR, 0.02, 2.5, 0.03), "#18191b")
            + stroke([ue(dR - 0.16, 0.75, 0.08), ue(dR - 0.16, 1.85, 0.08)], "#a3a6ab", 1.6, 'stroke-linecap="round"'))
    door_glass = '<polygon points="%s"/>' % pts(ue.rect(dL + 0.14, dL + 0.36, 0.3, 2.25, 0.04))
    panel = poly(ue.rect(-3.42, dL - 0.14, 0, G), WOOD) + boards(ue, -3.42, dL - 0.14, 0, lambda u: G)
    wins = [win(hf, -17.0, -10.0, 0.12, 2.72, 4),                     # the glass at the front
            win(up, -16.8, -10.4, 3.85, 5.75, 4),                     # the upper floor's long window
            win(ue, -F - cf + 0.12, -0.6, 3.85, 5.75, 4),             # ... round the corner
            win(ue, -F + 0.3, -3.6, 0.12, 2.72, 1),                   # the glass at the side's front end
            win(ue, 0.5, D - 0.8, rL(ys) + 0.28, rT(ys) - t - 0.22, 6)]   # the high windows over the garage's roof
    sc = [sconce(ue, dR + 0.32, 1.95)]
    ground_tall = (poly([(-F, ys, 0), (-F, W, 0), (-F, W, G), (-F, ys, G)], WF)
                   + poly([(-F, ys, 0), (0, ys, 0), (0, ys, G), (-F, ys, G)], WS))
    # the upper floor: its wood front, its end over the low roof, then the tall roof (top, front edge, high edge)
    box_front = [(-F - cf, ys, G), (-F - cf, W, G), (-F - cf, W, rT(W) - t), (-F - cf, ys, rT(ys) - t)]
    box_end = [(-F - cf, ys, G), (D, ys, G), (D, ys, rT(ys) - t), (-F - cf, ys, rT(ys) - t)]
    x0, x1, y0, y1 = -F - cf - oT, D + oT, ys - oT, W + oT
    top = [(x0, y0, rT(y0)), (x1, y0, rT(y0)), (x1, y1, rT(y1)), (x0, y1, rT(y1))]
    dt = lambda q: (q[0], q[1], q[2] - t)
    tall_roof = (poly(top, ROOF) + poly([top[0], top[3], dt(top[3]), dt(top[0])], TRIM) + poly([top[0], top[1], dt(top[1]), dt(top[0])], TRIM2)
                 + stroke([top[3], top[0], top[1]], EDGE, 1.2, LIGHTGLOW))
    side_low = [(-F, ys, 0), (0, ys, 0), (0, ys, G), (-F, ys, G)]
    back = (ground_tall + panel + door + wins[0][0] + poly(hf.rect(-W + 0.05, -ys - 0.05, 2.5, G), "#000000", 'opacity=".45" filter="url(#eh-soft3)"')   # under the floor above, behind the glass
            + "".join(s[0] for s in sc) + poly(side_low, "#000000", 'opacity=".3"')
            + poly(box_end, WOOD) + poly(box_end, "#000000", 'opacity=".35"') + boards(ue, -F - cf, D, G, lambda u: rT(ys) - t)
            + poly(box_front, WOOD) + boards(up, -W, -ys, G, lambda u: rT(-u) - t)
            + "".join(w[0] for w in wins[1:])
            + poly([(-F - cf, ys, rT(ys) - t - 0.55), (D, ys, rT(ys) - t - 0.55), (D, ys, rT(ys) - t), (-F - cf, ys, rT(ys) - t)], "#000000", 'opacity=".35" filter="url(#eh-soft3)"')
            + poly([(-F - cf, ys, rT(ys) - t - 0.55), (-F - cf, W, rT(W) - t - 0.55), (-F - cf, W, rT(W) - t), (-F - cf, ys, rT(ys) - t)], "#000000", 'opacity=".35" filter="url(#eh-soft3)"')
            + tall_roof)
    # the steps to the door
    entry = (ue.box(dL - 0.45, dR + 0.45, 0, 0.12, 0.9, "#3a3b40", "#202124", "#4a4b50")
             + ue.box(dL - 0.25, dR + 0.25, 0.12, 0.24, 0.5, "#3a3b40", "#202124", "#4a4b50")
             + poly(ue.rect(dL - 0.5, dR + 0.5, 2.2, 2.78, 0.01), "#000000", 'opacity=".45" filter="url(#eh-soft3)"')
             + ue.box(dL - 0.55, dR + 0.55, 2.78, 2.98, 1.2, TRIM, "#0b0c0d", "#2a2b2f"))
    # the garage side: garage, battery and meter below, a floor above, the solar array on its roof
    lw = [(0, 0, 0), (0, ys, 0), (0, ys, rL(ys) - t), (0, 0, rL(0) - t)]
    low = [(-oL, -eL, rL(-eL)), (-oL, ys, rL(ys)), (D + oL, ys, rL(ys)), (D + oL, -eL, rL(-eL))]
    low_roof = (poly(low, ROOF) + poly([low[0], low[1], dt(low[1]), dt(low[0])], TRIM) + poly([low[3], low[0], dt(low[0]), dt(low[3])], TRIM2)
                + stroke([low[1], low[0], low[3]], EDGE, 1.2, LIGHTGLOW))
    fall = lambda x, y: rL(y)
    da, db, dh = 0.408, 5.38, 2.584                                   # the garage door: where the car's picture fits
    g = garage(da, db, dh)
    def glass_door(w, u0, u1, h, cols=4, rows=4):
        """A closed garage door of frosted glass in a black frame."""
        f, gap = 0.1, 0.06
        out = poly(w.rect(u0, u1, 0, h), "#101113")
        cw, rh = (u1 - u0 - 2 * f) / cols, (h - 2 * f) / rows
        for c in range(cols):
            for r in range(rows):
                a, b = u0 + f + c * cw + gap / 2, u0 + f + (c + 1) * cw - gap / 2
                out += poly(w.rect(a, b, f + r * rh + gap / 2, f + (r + 1) * rh - gap / 2, 0.01), "#3a3c42" if r < rows - 1 else "#45474d")
        return out
    g["closed"] = glass_door(gf, -db, -da, dh)
    ax0, ax1, ay0, ay1 = 0.4, D - 0.6, 0.6, ys - 1.0
    pv, pvd = array(fall, ax0, ax1, ay0, ay1, 5, 7)
    my = 8.05                                                         # the gateway, between the battery and the corner
    mw = street_at(0, my)
    mg, ms, msh = meter(mw)
    dz = e._HOME_DZ
    home = [line([mw(-MW, MZC - i * dz), gf(-ys + 0.03, MZC - i * dz), ue(dR + 0.12, MZC - i * dz, 0.04)]) for i in range(3)]   # round the corner to the door
    # the solar conduit wraps the garage roof's ledge: up the wall, along under its lip, up its face and over the top
    ox, fy = -oL - 0.05, lambda y: rL(y) - t - 0.05                   # held just off the ledge's face, just under its lip
    def find(f, lo, hi):                                              # f rises from lo to hi: where it crosses 0
        for _ in range(50):
            lo, hi = ((lo + hi) / 2, hi) if f((lo + hi) / 2) < 0 else (lo, (lo + hi) / 2)
        return (lo + hi) / 2
    wx = e._proj(0, my, rL(my) - t)[0]
    yq = find(lambda y: wx - e._proj(ox, y, fy(y))[0], my - 2, my)  # where the lip is in line with the wall's run on the picture
    zp = find(lambda z: e._proj(ox, yq, fy(yq))[1] - e._proj(0, my, z)[1], rL(my) - t - 1, rL(my) - t)
    def smooth(q, r=3.5):
        """A path through the scene points q with its corners rounded off by r (picture units)."""
        s = [e._proj(*p) for p in q]
        out = "M%.1f %.1f" % s[0]
        for a, b, c in zip(s, s[1:], s[2:]):
            d1, d2 = math.dist(a, b), math.dist(b, c)
            k1, k2 = min(r, d1 / 2) / d1, min(r, d2 / 2) / d2
            out += " L%.1f %.1f Q%.1f %.1f %.1f %.1f" % (b[0] + (a[0] - b[0]) * k1, b[1] + (a[1] - b[1]) * k1, b[0], b[1], b[0] + (c[0] - b[0]) * k2, b[1] + (c[1] - b[1]) * k2)
        return out + " L%.1f %.1f" % s[-1]
    gx = -6.6                                                         # the grid runs straight out to the street
    gp, sol = [mw(0, MZ0), mw(0, 0), (gx, my, 0)], line([mw(0, zp - 0.1), mw(0, MZ1)])
    yb = 6.25
    pw3, hw = powerwall_3(street_at(0, yb))
    pw = [(0, yb + hw - 0.15, MZC), mw(MW, MZC)]
    pipe = '<path class="pipe" d="%s"/>' % smooth([(0, my, zp - 0.4), (ox, yq, fy(yq)), (ox, my, fy(my)), (ox, my, rL(my) + 0.05), (ax0 + 0.1, my, rL(my) + 0.06)])
    lg, lp = light("eh-refl", hf, -17.0, -10.0, "#f4ecd6", ".16", 2.2)
    b, s_ = band([(ax0, ay0, rL(ay0)), (ax1, ay0, rL(ay0)), (ax1, ay1, rL(ay1)), (ax0, ay1, rL(ay1))])
    houses["modern"] = finish({
        **g, "bat": "", "street": 1, "meter_y": round(my, 4), "pw3": pw3, "pwOut": line(pw), "pwIn": line(pw[::-1]),
        "defs": GRADS + wood_grad + g["door"] + mg + lg + drive_grad(da, db) + glass_clip(pvd),
        "ground": ground([foot(0, D, 0, W), foot(-F - cf, D, ys, W)], [(da, db)]),
        "back": back, "pv2": "", "pv2d": "", "panes2": "".join(w[1] for w in wins) + door_glass + "".join(s[1] for s in sc),
        "front": "".join(w[2] for w in wins) + entry
                 + poly(lw, WF) + poly([(0, 0, rL(0) - t - 0.5), (0, ys, rL(ys) - t - 0.5), lw[2], lw[3]], "#000000", 'opacity=".35" filter="url(#eh-soft3)"')
                 + poly(gf.rect(-ys, -ys + 1.1, 0, rL(ys) - t), "#000000", 'opacity=".3" filter="url(#eh-soft3)"'),   # the corner by the house
        "side": poly([(0, 0, 0), (D, 0, 0), (D, 0, rL(0) - t), (0, 0, rL(0) - t)], WS)
                + poly([(0, 0, rL(0) - t - 0.5), (D, 0, rL(0) - t - 0.5), (D, 0, rL(0) - t), (0, 0, rL(0) - t)], "#000000", 'opacity=".35" filter="url(#eh-soft3)"'), "refl": lp, "frames": "", "panes": "", "bars": "",
        "pipes": msh + "".join('<path class="pipe" d="%s"/>' % d for d in (line(gp), home[0], sol)), "grid": [line(gp[::-1]), line(gp)], "gridG": gp, "home": home, "solar": sol, "meter": ms, "meterAt": [round(v, 1) for v in P(*mw(0, (MZ0 + MZ1) / 2, MD))], "meterG": mg, "meterShadow": msh,
        "roof": low_roof, "pv": pipe + pv, "pvd": pvd, "band": b, "slide": s_,
    }, [top, low],
        {"ev": (-0.9, 2.75, 1.5), "home": ue((dL + dR) / 2, 1.6), "solar": (ax1 - 1.2, ay0 + 1.0, rL(ay0 + 1.0)), "grid": (gx, my, 0), "batt": (-0.3, yb, 0.04)}, 0.74, 40)
    return houses
