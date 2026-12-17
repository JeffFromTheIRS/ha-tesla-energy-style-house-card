"""Models the home batteries the card needs and the owner's own model collection does not have.

blender --background --factory-startup --python make_models.py            writes <name>.blend and <name>.json beside this file

As in the collection: metres, Z up, front towards +Y (the viewer's left is +X), bottom at z = 0, centred in x; one object
per colour, the colours in the json. Made for the small picture on the card: no screws, no backs.

SigenStor, energy controller on three battery modules, with base and side covers
  Size: 850 x 1180 x 260 mm (international BAT 5.0 / 8.0 sheet: 640 mm high with one module, 270 more for each other one;
  the US BAT 6.0 / 9.0 module has the same 767 x 270 front). The US sheets give no height for the whole stack.
  Looks: the pictures on the US battery and controller sheets, seen from the same side as the card shows it. Measured
  there: the corner radius, the chamfers, the slots, the light line, the wordmark and the round display.
IQ Battery 5P on its pedestal mount
  Size: battery 550 x 980 x 188 mm, pedestal cover 20.1 in wide and 5.5 in high, 1.2 in back from the battery's front;
  together 44.6 in high and 11.0 in deep; the uprights reach 22.8 in (datasheet, pedestal datasheet and its drawings).
  Looks: the datasheet's and the owner's guide's pictures. How far the front bows out is an estimate (BOW).
Tesla Powerwall 2
  Size: 753 x 1150 x 147 mm, 16 mm of the depth being the wall brackets (datasheet, 2019).
  Looks: the datasheet's drawings and picture: a white sleeve round the front, top, back and bottom, open at both ends,
  with a black ribbed panel set into each. The lettering and the feet are measured from the front drawing.
Plain battery, no brand
  The Powerwall 2's width and height, deeper (240 mm), with a thin graphite back (30 mm), drawn from what the others share: one white front cover on a graphite frame (Powerwall 2,
  Ocean Pro), a dark plinth, and one light strip (Franklin, SigenStor) that place.icon fills with the charge level.
"""
import json, math, os, sys
import bmesh, bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ONLY = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []      # names after "--": make just these
FONT = "C:/Windows/Fonts/GOTHIC.TTF"          # Century Gothic
PROUD = 0.0008                                # flat marks stand this far off their surface
g = {}                                        # object name -> bmesh


def prism(name, pts, axis, a0, a1):
    """A solid from an outline across `axis`: (x, y) points for "Z", (x, z) for "Y", (y, z) for "X"."""
    at = {"Z": lambda p, a: (p[0], p[1], a), "Y": lambda p, a: (p[0], a, p[1]), "X": lambda p, a: (a, p[0], p[1])}[axis]
    loft(name, [[at(p, a) for p in pts] for a in (a0, a1)])


def loft(name, rings):
    """A closed solid through rings of equally many points."""
    bm = g.setdefault(name, bmesh.new())
    vs = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(vs[0])
    faces = [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for a, b in zip(vs, vs[1:]) for i in range(n)]
    faces += [bm.faces.new(vs[0][::-1]), bm.faces.new(vs[-1])]
    bmesh.ops.recalc_face_normals(bm, faces=faces)


def box(name, x0, x1, y0, y1, z0, z1):
    prism(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "Z", z0, z1)


def arc(c, r, a0, a1, n):
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def front(name, pts, y, proud=PROUD):
    """A flat mark on the front at depth y; points are (u, z), u metres to the viewer's right of the middle."""
    prism(name, [(-u, z) for u, z in pts], "Y", y - 0.001, y + proud)


def ring(name, c, r0, r1, a0, a1, y, proud=PROUD):
    """A piece of a ring on the front, anticlockwise from the viewer's right."""
    n = max(4, int(abs(a1 - a0) / 8))
    front(name, arc(c, r1, a0, a1, n) + arc(c, r0, a1, a0, n), y, proud)


def text(name, body, u0, u1, z0, z1, y, bold=0.0):
    """Lettering on the front, its ink fitted to u0..u1 x z0..z1."""
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.font, cu.extrude, cu.offset, cu.resolution_u = body, bpy.data.fonts.load(FONT, check_existing=True), 0.05, bold, 4
    ob = bpy.data.objects.new("t", cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    lo, hi = [[fn(v.co[k] for v in me.vertices) for k in range(3)] for fn in (min, max)]
    f = lambda v, k: (v.co[k] - lo[k]) / (hi[k] - lo[k])
    for v in me.vertices:
        v.co = (-(u0 + f(v, 0) * (u1 - u0)), y - 0.001 + f(v, 2) * (0.001 + PROUD), z0 + f(v, 1) * (z1 - z0))
    g.setdefault(name, bmesh.new()).from_mesh(me)
    bpy.data.meshes.remove(me)


def sigenstor():
    W, H, D, BASE, MODULE, N = 0.850, 1.180, 0.260, 0.070, 0.270, 3
    x, yb, yf = W / 2, -D / 2, D / 2
    R, SIDE, TOP = 0.075, 0.036, 0.026        # the top left corner's radius; the front's chamfer at the left and at the top
    CH = 0.034                                # how deep the chamfer goes

    def outline(side, top, right, r, z0):
        """Seen from the front: round at the viewer's top left (+X), a small cut at the top right."""
        x0, x1, z1 = -x + right, x - side, H - top
        return [(x0, z0), (x1, z0)] + arc((x1 - r, z1 - r), r, 0, 90, 12) + [(x0 + 0.030, z1), (x0, z1 - 0.020)]
    body, face = outline(0, 0, 0, R, BASE), outline(SIDE, TOP, 0.004, R - 0.025, BASE)
    loft("Body", [[(px, yy, pz) for px, pz in o] for o, yy in ((body, yb), (body, yf - CH), (face, yf))])
    # base: a plinth in front, a foot at the back, the dark gap between them on the side
    prism("Body", [(x, yf - 0.075), (x, yf - CH), (x - SIDE, yf), (-x + 0.004, yf), (-x, yf - CH), (-x, yf - 0.075)], "Z", 0, BASE + 0.001)
    box("Body", -x, x, yb, yb + 0.045, 0, BASE + 0.001)
    box("Dark", -x + 0.02, x - 0.02, yb + 0.02, yf - 0.05, 0.012, BASE + 0.001)

    # the side cover, over the round corner onto the top: a path (x, z) with its outward normal, by length from the base
    L0, LA = H - R - BASE, R * math.pi / 2
    END = L0 + LA + 0.03

    def at(s, off):
        if s <= L0:
            return (x + off, BASE + s)
        if s <= L0 + LA:
            a = (s - L0) / R
            return (x - R + (R + off) * math.cos(a), H - R + (R + off) * math.sin(a))
        return (x - R - (s - L0 - LA), H + off)

    def strip(name, s0, s1, y0, y1, proud=PROUD):
        ss = sorted({s0, s1} | {L0 + LA * i / 10 for i in range(11) if s0 < L0 + LA * i / 10 < s1})
        prism(name, [at(s, proud) for s in ss] + [at(s, -0.002) for s in reversed(ss)], "Y", y0, y1)
    for i in range(5):                        # rows of slots at the back
        y0, s = yb + 0.012 + i * 0.0165, 0.012 + (i % 2) * 0.030
        while s + 0.044 < END:
            strip("Slot", s, s + 0.044, y0, y0 + 0.0065)
            s += 0.060
    for i in range(7):                        # ribs between the slots and the light
        y0 = yb + 0.100 + i * 0.0145
        strip("Rib", 0.004, END, y0, y0 + 0.004)
    strip("Light", 0, L0 + LA, yf - CH - 0.0125, yf - CH - 0.0035, 0.0012)

    # the seams between the parts, all round
    e = 0.0006
    plan = [(x + e, yb), (x + e, yf - CH), (x - SIDE + e, yf + e), (-x + 0.004 - e, yf + e), (-x - e, yf - CH), (-x - e, yb)]
    for i in range(N + 1):
        z = BASE + i * MODULE
        prism("Seam", plan, "Z", z - 0.0014, z + 0.0014)

    # the controller's front: wordmark, and the round display with its lit rim
    zc = BASE + N * MODULE
    text("Logo", "SIGENERGY", -x + 0.225, -x + 0.490, zc + 0.124, zc + 0.149, yf)
    c = (-x + 0.672, zc + 0.145)
    for name, a0, a1 in (("Light", 40, 165), ("Lilac", 165, 250), ("Rim", 250, 400)):
        ring(name, c, 0.034, 0.045, a0, a1, yf, 0.003)
    front("Glass", arc(c, 0.0345, 0, 352, 44), yf, 0.0015)
    for a in (90, 162, 18, 234, 306):
        p = (c[0] + 0.020 * math.cos(math.radians(a)), c[1] + 0.020 * math.sin(math.radians(a)))
        front("Icon", arc(p, 0.0042, 45, 315, 3), yf, 0.0022)
    return (W, D, H), {
        "Body": ("plastic_matte", (0.93, 0.94, 0.95), 0.35), "Dark": ("plastic_matte", (0.16, 0.18, 0.19)),
        "Slot": ("plastic_matte", (0.36, 0.41, 0.43)), "Rib": ("plastic_matte", (0.72, 0.76, 0.78)),
        "Seam": ("plastic_matte", (0.60, 0.63, 0.65)), "Logo": ("plastic_matte", (0.42, 0.44, 0.46)),
        "Glass": ("rubber_shiny", (0.03, 0.05, 0.06)), "Rim": ("metal_chrome", (0.82, 0.84, 0.86)),
        "Light": ("emissive_low", (0.12, 0.80, 0.73)), "Lilac": ("emissive_low", (0.62, 0.58, 0.92)),
        "Icon": ("emissive_low", (0.35, 0.85, 0.45))}


def iq_battery_5p():
    IN = 0.0254
    W, BH, BD = 0.550, 0.980, 0.188
    H, D = 44.6 * IN, 11.0 * IN
    z0, BOW = H - BH, 0.018
    x, yf, yb = W / 2, D / 2, D / 2 - BD      # the battery stands in front of the pedestal's uprights

    def plan(w, d, r, bow):
        """From above: a straight back, rounded front corners, the front bowed out in the middle."""
        hw, y1 = w / 2, yf - bow
        n = 24
        mid = [(hw - r - (w - 2 * r) * i / n, y1 + bow * (1 - (1 - 2 * i / n) ** 2)) for i in range(1, n)]
        return [(-hw, yf - d), (hw, yf - d)] + arc((hw - r, y1 - r), r, 0, 90, 6) + mid + arc((-hw + r, y1 - r), r, 90, 180, 6)
    face = lambda u: yf - BOW * (abs(u) / (x - 0.014)) ** 2       # the front's depth at u

    prism("Body", plan(W, BD, 0.014, BOW), "Z", z0, H - 0.0005)
    # the top: a dark grille inside a thin bright rim, with the notch at the back
    inner = [(px * 0.985, py - 0.004) for px, py in plan(W, BD, 0.014, BOW)]
    prism("Grille", [(px, max(py, yb + 0.004)) for px, py in inner], "Z", H - 0.004, H)
    for i in range(13):
        y0 = yb + 0.012 + i * 0.0125
        box("Slat", -x + 0.016, x - 0.016, y0, y0 + 0.006, H - 0.004, H + 0.0002)

    def curved(name, pts, proud=PROUD):
        """A mark that follows the bowed front."""
        loft(name, [[(-u, face(u) - 0.002, z) for u, z in pts], [(-u, face(u) + proud, z) for u, z in pts]])
    zc = z0 + 0.584                           # the switch and the logo, at the same height
    r, u0, u1 = 0.022, -x + 0.041, -x + 0.181
    n = 10
    top = [(u0 + r + (u1 - u0 - 2 * r) * i / n, zc + r) for i in range(1, n)]
    curved("Recess", arc((u0 + r, zc), r, 270, 90, 12) + top + arc((u1 - r, zc), r, 90, -90, 12) + [(u, 2 * zc - z) for u, z in top[::-1]])
    c = (u1 - r, zc)
    y = face(c[0])
    front("Button", arc(c, 0.0125, 0, 345, 23), y, 0.0016)
    ring("Glow", c, 0.0125, 0.0165, 0, 360, y, 0.0022)
    ring("Glow", c, 0.0045, 0.0065, -220, 40, y, 0.0026)
    # the logo: the round "e" (an arc running into the bar, and a lower arc), then the lettering
    dia, w = 0.046, 0.0058
    c = (-x + 0.255 + dia / 2, zc)
    y = face(c[0]) + 0.0004
    ring("Mark", c, dia / 2 - w, dia / 2, 4, 152, y)
    ring("Mark", c, dia / 2 - w, dia / 2, 207, 333, y)
    front("Mark", [(c[0] - dia / 2, zc - w / 2), (c[0] + dia / 2, zc - w / 2), (c[0] + dia / 2, zc + w / 2), (c[0] - dia / 2, zc + w / 2)], y)
    b0, b1 = -x + 0.315, -x + 0.503
    text("Logo", "ENPHASE", b0, b1, zc - 0.0150, zc + 0.0150, 0.0, 0.009)
    for v in g["Logo"].verts:
        v.co.y += face(-v.co.x) + 0.0008
    # the sides: the conduit cover and, above it, the small round latch, both at the back edge
    for s in (1, -1):
        xs = sorted((s * (x - 0.002), s * (x + PROUD)))
        prism("Recess", [(yb, z0 + 0.565), (yb + 0.052, z0 + 0.565)] + arc((yb + 0.052, z0 + 0.605), 0.040, -90, 90, 12) + [(yb, z0 + 0.645)], "X", *xs)
        prism("Recess", [(yb + 0.030 + 0.030 * math.cos(t * math.pi / 10), z0 + 0.711 + 0.021 * math.sin(t * math.pi / 10)) for t in range(20)], "X", *xs)
        xs = sorted((s * (x - 0.002), s * (x + 0.002)))
        prism("Button", arc((yb + 0.030, z0 + 0.711), 0.009, 0, 345, 15), "X", *xs)
    # pedestal: a silver cover with round front corners, open at the back, its feet, and the two dark uprights
    pw, py = 20.1 * IN, yf - 1.2 * IN
    q = arc((pw / 2 - 0.025, py - 0.025), 0.025, 0, 90, 6)
    prism("Cover", [(-pw / 2, -D / 2 + 0.02), (pw / 2, -D / 2 + 0.02)] + q + [(-a, b) for a, b in q[::-1]], "Z", 0.010, 0.010 + 5.5 * IN)
    for xu in (-0.160, 0.160):
        box("Upright", xu - 0.035, xu + 0.035, -D / 2, yf - 0.06, 0, 0.012)
        box("Upright", xu - 0.028, xu + 0.028, yb - 0.034, yb, 0.10, 22.8 * IN)
        prism("Upright", [(-D / 2, 0.010), (yb, 0.010), (yb, 0.26), (yb - 0.034, 0.26), (yb - 0.045, 0.16), (-D / 2, 0.05)], "X", xu - 0.028, xu + 0.028)
    box("Upright", -x + 0.06, x - 0.06, yb - 0.004, yb + 0.02, 0.10, z0 + 0.01)
    # the brushed metal's soft bands across the front, as in the datasheet's picture: [share of the width, shade]
    sheen = [[0, 1.0], [0.08, 0.97], [0.36, 0.74], [0.5, 0.76], [0.9, 0.95], [1, 1.0]]
    return (W, D, H), {
        "Body": ("metal_basic", (0.90, 0.91, 0.92), 0.38, sheen), "Cover": ("metal_basic", (0.82, 0.83, 0.84), 0.42, sheen),
        "Grille": ("plastic_matte", (0.16, 0.16, 0.17)), "Slat": ("plastic_matte", (0.38, 0.39, 0.40)),
        "Recess": ("plastic_matte", (0.56, 0.57, 0.58)), "Button": ("plastic_matte", (0.45, 0.46, 0.47)),
        "Glow": ("emissive_low", (0.16, 0.80, 0.42)), "Mark": ("plastic_matte", (0.95, 0.42, 0.10)),
        "Logo": ("plastic_matte", (0.30, 0.31, 0.32)), "Upright": ("plastic_matte", (0.17, 0.17, 0.18))}


def rounded(y0, y1, z0, z1, r, n=6):
    """A rounded rectangle seen from the side, as (y, z) points."""
    return (arc((y1 - r, z1 - r), r, 0, 90, n) + arc((y0 + r, z1 - r), r, 90, 180, n)
            + arc((y0 + r, z0 + r), r, 180, 270, n) + arc((y1 - r, z0 + r), r, 270, 360, n))


def powerwall_2():
    W, H, D, FOOT, BRACKET = 0.753, 1.150, 0.147, 0.012, 0.016
    x, yf, yb = W / 2, D / 2, -D / 2 + BRACKET
    R, T, IN = 0.012, 0.003, 0.004            # the sleeve's corner radius and thickness; how far the side panels are set in
    outer, inner = rounded(yb, yf, FOOT, H, R), rounded(yb + T, yf - T, FOOT + T, H - T, R - T)
    bm = g.setdefault("Body", bmesh.new())
    rings = [[bm.verts.new((px, py, pz)) for py, pz in o] for px, o in ((-x, outer), (x, outer), (x, inner), (-x, inner))]
    n = len(outer)
    for a, b in zip(rings, rings[1:] + rings[:1]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    prism("Panel", inner, "X", -x + IN, x - IN)
    y0, y1, ribs = yb + 0.010, yf - 0.010, 22
    for i in range(ribs):                     # the ribs, the full height of both side panels
        y = y0 + (y1 - y0) * (i + 0.5) / ribs
        for s in (1, -1):
            xs = sorted((s * (x - IN - 0.001), s * (x - IN + 0.0025)))
            box("Rib", *xs, y - 0.0013, y + 0.0013, FOOT + 0.009, H - 0.009)
    # the right side (viewer's) also has the light line near the back and the switch
    box("Light", -x + IN - 0.003, -x + IN + 0.001, yb + 0.018, yb + 0.0215, FOOT + 0.012, H - 0.012)
    box("Panel", -x + IN - 0.003, -x + IN + 0.001, yf - 0.077, yf - 0.055, H - 0.152, H - 0.120)
    # the lettering, in the front drawing's own units: 827 wide, its middle at 447.5, its top at 44
    k = W / 827
    bar = lambda a, b, c: [(a, c), (b, c), (b - 4, c + 6), (b - 11, c + 10), (a + 11, c + 10), (a + 4, c + 6)]
    letters = [[(211, 311), (268, 311), (264, 317), (257, 321), (244, 321), (244, 356), (235, 356), (235, 321), (222, 321), (215, 317)],
               bar(321, 374, 311), bar(321, 374, 328), bar(321, 374, 346),
               [(426, 311), (475, 311), (471, 317), (464, 321), (435, 321), (435, 328), (475, 328), (475, 356), (423, 356), (427, 350),
                (434, 347), (466, 347), (466, 338), (426, 338)],
               [(530, 311), (539, 311), (539, 347), (578, 347), (574, 353), (567, 356), (530, 356)],
               bar(631, 683, 311), [(633, 329), (682, 329), (682, 356), (673, 356), (673, 338), (642, 338), (642, 356), (633, 356)]]
    for pts in letters:
        front("Logo", [((a - 447.5) * k, H - (b - 44) * k) for a, b in pts], yf)
    for s in (1, -1):
        box("Foot", *sorted((s * (x - 0.044), s * (x - 0.074))), yb + 0.005, yb + 0.112, 0, FOOT + 0.001)
    for z in (H - 0.470, H - 0.942):
        box("Foot", -0.28, 0.28, -D / 2, yb + 0.001, z, z + 0.080)
    return (W, D, H), {
        "Body": ("rubber_shiny", (0.93, 0.93, 0.92)), "Panel": ("plastic_matte", (0.045, 0.046, 0.05)),
        "Rib": ("plastic_matte", (0.13, 0.133, 0.14)), "Light": ("emissive_low", (0.10, 0.80, 0.40)),
        "Logo": ("metal_basic", (0.60, 0.61, 0.62)), "Foot": ("plastic_matte", (0.06, 0.06, 0.065))}


def battery():
    """No brand, drawn from what the others share: one white front cover with soft corners on a graphite back frame, over
    a dark plinth. place.icon draws the light strip that fills with the charge, and a small battery mark."""
    W, H, D, FOOT = 0.753, 1.150, 0.240, 0.030
    R, r, BACK, GAP, SEAM = 0.050, 0.006, 0.030, 0.005, 0.007     # outer and seam corner radii; the frame's depth; the grooves
    CUTS = (FOOT, H)                                              # one piece

    def outline(y, inset, z0, z1, rb, rt):
        """The front view's rounded rectangle from z0 to z1, `inset` in, corners rb at the bottom and rt at the top, at depth y."""
        x0, x1, za, zb = -W / 2 + inset, W / 2 - inset, z0 + inset, z1 - inset
        rb, rt = max(0.002, rb - inset), max(0.002, rt - inset)
        corners = ((x1 - rt, zb - rt, 0, rt), (x0 + rt, zb - rt, 90, rt), (x0 + rb, za + rb, 180, rb), (x1 - rb, za + rb, 270, rb))
        return [(cx + q * math.cos(math.radians(a0 + 90 * i / 8)), y, cz + q * math.sin(math.radians(a0 + 90 * i / 8)))
                for cx, cz, a0, q in corners for i in range(9)]
    y0, y1 = -D / 2, D / 2
    for i, (za, zb) in enumerate(zip(CUTS, CUTS[1:])):
        za, zb = za + (SEAM / 2 if i else 0), zb - (SEAM / 2 if zb < H else 0)
        rb, rt = (R if i == 0 else r), (R if zb > H - 0.01 else r)
        o = lambda y, inset: outline(y, inset, za, zb, rb, rt)
        loft("Cover", [o(y0 + BACK + GAP, 0), o(y1 - 0.007, 0), o(y1 - 0.002, 0.002), o(y1, 0.006)])
    loft("Frame", [outline(y0, 0.004, FOOT, H, R, R), outline(y0 + BACK - 0.004, 0.004, FOOT, H, R, R), outline(y0 + BACK, 0.010, FOOT, H, R, R)])
    loft("Dark", [outline(y0 + BACK - 0.002, 0.010, FOOT, H, R, R), outline(y1 - 0.006, 0.010, FOOT, H, R, R)])
    box("Foot", -W / 2 + 0.050, W / 2 - 0.050, y0 + 0.015, y1 - 0.030, 0, FOOT + 0.002)
    return (W, D, H), {"Cover": ("rubber_shiny", (0.93, 0.93, 0.92)), "Frame": ("plastic_matte", (0.20, 0.205, 0.215)),
                       "Dark": ("plastic_matte", (0.03, 0.03, 0.033)), "Foot": ("plastic_matte", (0.05, 0.05, 0.055))}


for make in (sigenstor, iq_battery_5p, powerwall_2, battery):
    if ONLY and make.__name__ not in ONLY:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g.clear()
    want, colours = make()
    lo, hi = [1e9] * 3, [-1e9] * 3
    pieces = {}
    for name, bm in g.items():
        surface, rgb, *more = colours[name]
        pieces[name] = dict({"surface": surface, "colour": rgb}, **dict(zip(("preview_roughness", "sheen"), more)))
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        for v in me.vertices:
            lo, hi = [min(a, b) for a, b in zip(lo, v.co)], [max(a, b) for a, b in zip(hi, v.co)]
        if name in ("Body", "Cover"):         # round corners shade smoothly
            for p in me.polygons:
                p.use_smooth = True
            me.set_sharp_from_angle(angle=math.radians(28))
    for p in pieces.values():
        if "sheen" in p:
            p["width"] = want[0]
    assert set(pieces) == set(colours), set(pieces) ^ set(colours)
    got = [b - a for a, b in zip(lo, hi)]
    print("@@", make.__name__, "measured W D H mm:", [round(v * 1000, 1) for v in got], "wanted:", [round(v * 1000, 1) for v in want])
    assert all(abs(a - b) < 0.0045 for a, b in zip(got, want)) and abs(lo[2]) < 1e-6
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, make.__name__ + ".blend"), check_existing=False, compress=True)
    json.dump({"blend": make.__name__ + ".blend", "pieces": pieces}, open(os.path.join(HERE, make.__name__ + ".json"), "w", encoding="utf-8", newline="\n"), indent=1)
