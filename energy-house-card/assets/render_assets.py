"""The car and the wall charger drawn on the card: modelled here from scratch, rendered with the house's own camera.

blender --background --factory-startup --python render_assets.py -- <scene.json> <outdir> [k]
scene.json comes from make_assets.py: the camera, the car's place and scale, the charger's place and scale.
Writes car.png, the whole 1000 x 660 picture at k times its size; make_assets.py crops and packs it.
With "handle" after k: only the charging handle, as handle.png and handle.json (where its picture and its cable's end are, from the plug).
With "charger" after k: only the charger, as charger.png, charger_docked.png (its handle in the holster), the same two for a wall facing left, and
charger.json (the pictures' box, where its light starts and ends, and the docked handle's cable).
"""
import bpy, bmesh, json, math, os, sys
import numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index("--") + 1:]
S, OUT, K = json.load(open(a[0])), a[1], float(a[2]) if len(a) > 2 else 3
BODY = a[3] if len(a) > 3 else ""          # "suv": only the SUV, as car_suv.png; "handle", "charger": only those
scene = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)


def lin(col):
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (int(col[i:i + 2], 16) / 255 for i in (1, 3, 5))] + [1]


def mat(name, col, rough=0.6, emit=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = lin(col)
    n.inputs["Roughness"].default_value = rough
    return m


def mesh(name, verts, faces, mats, place, levels=0, idx=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([place(*v) for v in verts], [], faces)
    for m in mats:
        me.materials.append(m)
    for i, p in enumerate(me.polygons):
        p.use_smooth = True
        p.material_index = idx[i] if idx else 0
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    if levels:
        s = o.modifiers.new("round", "SUBSURF"); s.levels = s.render_levels = levels
    return o


def cyl(name, x, y0, y1, z, r, m, place, bevel=0.0, n=64):
    v = [(x + r * math.cos(2 * math.pi * i / n), y, z + r * math.sin(2 * math.pi * i / n)) for y in (y0, y1) for i in range(n)]
    f = [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = mesh(name, v, f, [m], place)
    if bevel:
        b = o.modifiers.new("edge", "BEVEL"); b.width = bevel; b.segments = 3; b.limit_method = "ANGLE"
    return o


# ---------------------------------------------------------------- the car: a plain white sedan of no make, x from the tail forward, metres
C = S["car"]
SIZE, NEAR = 0.95, C["y"] - 0.925           # a little smaller, so that the cable beside it shows; its near side stays where it is
put = lambda x, y, z: (C["k"] * (C["rear"] + 0.12 + SIZE * x), C["ya"] + C["k"] * (NEAR + SIZE * (0.925 + y) - C["ya"]), C["k"] * SIZE * z)


def smooth_table(table, xs):
    """a monotone curve through each column of [(x, a, b, ...)]"""
    T = np.array(table, float); x = T[:, 0]; out = []
    for c in T.T[1:]:
        h = np.diff(x); d = np.diff(c) / h; m = np.zeros(len(x)); m[0], m[-1] = d[0], d[-1]
        for i in range(1, len(x) - 1):
            if d[i - 1] * d[i] > 0:
                w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
        i = np.clip(np.searchsorted(x, xs) - 1, 0, len(h) - 1); t = (xs - x[i]) / h[i]
        out.append((2 * t ** 3 - 3 * t ** 2 + 1) * c[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i] + (3 * t ** 2 - 2 * t ** 3) * c[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1])
    return np.array(out).T


# along the car: the underside, the belt line and the top (z), the widest half width and the roof's half width
SHAPE = [(0.00, .29, .955, .975, .800, .765), (0.055, .265, .955, .980, .872, .82), (0.35, .22, .955, 1.012, .915, .80), (0.58, .20, .955, 1.036, .925, .765), (0.70, .21, .955, 1.072, .92, .735), (0.95, .24, .95, 1.205, .915, .69), (1.25, .22, .95, 1.335, .92, .645),
         (1.65, .21, .95, 1.43, .92, .635), (2.00, .21, .94, 1.455, .92, .635), (2.40, .21, .93, 1.41, .92, .625), (2.80, .21, .92, 1.26, .92, .62), (3.15, .21, .90, 1.04, .915, .65), (3.50, .21, .87, .955, .905, .68),
         (3.95, .23, .80, .87, .87, .64), (4.25, .28, .71, .77, .78, .54), (4.36, .36, .62, .67, .64, .42)]
LEAN = [(0.0, .12), (.35, .085), (.50, .035), (.62, .008), (.700, .0), (.715, .032), (.82, .046), (.97, .080), (2.0, .080)]       # the tail's own profile: how far each height stands back
WHEELS = dict(xs=(0.86, 3.44), z=.345, g=1.0, dy=0.0, arch=.392)
# the SUV: the same plain white car of no make, taller and boxier, with an upright tailgate, a long flat roof and bigger wheels
SUV_SHAPE = [(0.00, .40, 1.02, 1.50, .845, .70), (0.06, .37, 1.03, 1.60, .895, .755), (0.30, .33, 1.04, 1.665, .935, .775), (0.70, .32, 1.045, 1.69, .945, .78),
             (1.50, .31, 1.045, 1.705, .95, .78), (2.40, .31, 1.04, 1.70, .95, .78), (2.85, .31, 1.03, 1.655, .95, .775), (3.25, .31, 1.02, 1.42, .945, .75),
             (3.55, .31, 1.01, 1.18, .94, .74), (4.10, .33, .98, 1.10, .925, .72), (4.42, .37, .90, 1.00, .87, .64), (4.60, .45, .78, .86, .74, .52)]
SUV_LEAN = [(0.0, .10), (.40, .07), (.55, .02), (.70, .0), (1.00, .0), (1.06, .025), (1.30, .07), (1.55, .12), (2.0, .12)]
SUV_WHEELS = dict(xs=(0.92, 3.72), z=.378, g=1.11, dy=.035, arch=.43)


def body_material(tag=""):
    """side.png, rear.png and top.png (car_paint.py) projected on it, each where the body faces that way"""
    m = mat("body", "#ffffff", 0.6); nt = m.node_tree; N = lambda k, **kw: [n := nt.nodes.new("ShaderNode" + k), [setattr(n, a, v) for a, v in kw.items()]][0]
    L = nt.links.new; pic = {}
    for k in ("side", "rear", "top"):
        u = N("UVMap", uv_map=k); pic[k] = N("TexImage", extension="EXTEND"); pic[k].image = bpy.data.images.load(os.path.join(OUT, k + tag + ".png")); L(u.outputs[0], pic[k].inputs[0])
    xyz = N("SeparateXYZ"); L(N("NewGeometry").outputs["Normal"], xyz.inputs[0])
    ay, ax = N("Math", operation="ABSOLUTE"), N("Math", operation="ABSOLUTE"); L(xyz.outputs[1], ay.inputs[0]); L(xyz.outputs[0], ax.inputs[0])
    most = N("Math", operation="MAXIMUM"); L(ax.outputs[0], most.inputs[0]); L(xyz.outputs[2], most.inputs[1])
    more = N("Math", operation="SUBTRACT"); L(ay.outputs[0], more.inputs[0]); L(most.outputs[0], more.inputs[1])
    side = N("MapRange"); L(more.outputs[0], side.inputs[0]); side.inputs[1].default_value, side.inputs[2].default_value = -0.02, 0.02
    flat = N("Math", operation="SUBTRACT"); L(xyz.outputs[2], flat.inputs[0]); L(ax.outputs[0], flat.inputs[1])
    top = N("MapRange"); L(flat.outputs[0], top.inputs[0]); top.inputs[1].default_value, top.inputs[2].default_value = -0.02, 0.02
    roof = N("MixRGB"); L(top.outputs[0], roof.inputs[0]); L(pic["rear"].outputs[0], roof.inputs[1]); L(pic["top"].outputs[0], roof.inputs[2])
    mix = N("MixRGB"); L(side.outputs[0], mix.inputs[0]); L(roof.outputs[0], mix.inputs[1]); L(pic["side"].outputs[0], mix.inputs[2])
    out = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); L(mix.outputs[0], out.inputs["Base Color"])
    bw = N("RGBToBW"); L(mix.outputs[0], bw.inputs[0]); rough = N("MapRange"); L(bw.outputs[0], rough.inputs[0])
    rough.inputs[1].default_value, rough.inputs[2].default_value, rough.inputs[3].default_value, rough.inputs[4].default_value = .05, .6, .6, .6; L(rough.outputs[0], out.inputs["Roughness"])
    return m


def lathe(name, x, s, z, profile, m, n=96, g=1.0, dy=0.0):
    """a wheel: (radius, y) from the middle of its face outwards and back"""
    v = [(x + g * r * math.cos(2 * math.pi * i / n), s * (y + dy), z + g * r * math.sin(2 * math.pi * i / n)) for r, y in profile for i in range(n)]
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(profile) - 1) for i in range(n)] + [tuple(range(n)), tuple(range((len(profile) - 1) * n, len(profile) * n))]
    mesh(name, v, f, [m], put).data.set_sharp_from_angle(angle=math.radians(25))


def car(SHAPE=SHAPE, LEAN=LEAN, WH=WHEELS, tag=""):
    end = SHAPE[-1][0]
    xs = np.unique(np.concatenate([np.linspace(0, .12, 30), np.linspace(.12, .6, 60), np.linspace(.6, end - .16, 200), np.linspace(end - .16, end, 30)]))
    stand = smooth_table(LEAN, np.linspace(0, 2, 2001))[:, 0]
    back = lambda x, y, z: (stand[int(round(z * 1000))] + .075 * (abs(y) / .75) ** 2) * (1 - min(1, x / .7)) ** 2       # the tail is bowed as seen from above
    rows = []
    for x, (zb, zs, zt, wb, wr) in zip(xs, smooth_table(SHAPE, xs)):
        up = zt - zs
        half = [(0, zb), (wb * .90, zb), (wb * .975, zb + .05), (wb, .60), (wb * .985, zs - .02), (wb * .965, zs), (wr + (wb * .955 - wr) * .48, zs + up * .52), (wr + (wb * .955 - wr) * .08, zs + up * .87), (wr * .90, zt - min(.02, up * .2)), (wr * .5, zt), (0, zt + .008)]
        for _ in range(3):                          # take the corners off, but only just: the car keeps its edges
            half = [half[0]] + [p for a, b in zip(half, half[1:]) for p in ((a[0] + .09 * (b[0] - a[0]), a[1] + .09 * (b[1] - a[1])), (a[0] + .91 * (b[0] - a[0]), a[1] + .91 * (b[1] - a[1])))] + [half[-1]]
        half = np.array(half); run = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(half, axis=0).T))]); at = np.linspace(0, run[-1], 220)
        half = np.column_stack([np.interp(at, run, half[:, 0]), np.interp(at, run, half[:, 1])])
        rows.append([(x + back(x, y, z), y, z) for y, z in half] + [(x + back(x, y, z), -y, z) for y, z in half[-2:0:-1]])
    n = len(rows[0]); h = len(half); v = [p for r in rows for p in r]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)]
    o = (len(rows) - 1) * n; f += [(o, o + 1, o + n - 1)] + [(o + j, o + j + 1, o + n - j - 1, o + n - j) for j in range(1, h - 2)] + [(o + h - 2, o + h - 1, o + h)]       # the nose
    M = 48; grid = [[j] for j in range(h)]           # the tail's face: rows between the two sides, bowed and creased
    for j in range(1, h - 1):
        y, z = rows[0][j][1:]; inner = []
        for q in range(1, M):
            yy = y * (1 - 2 * q / M); inner.append(len(v)); v.append((back(0, yy, z), yy, z))
        grid[j] = [j] + inner + [n - j]
    for j in range(1, h - 2):
        f += [(grid[j][q], grid[j][q + 1], grid[j + 1][q + 1], grid[j + 1][q]) for q in range(M)]
    f += [(0, grid[1][q], grid[1][q + 1]) for q in range(M)] + [(h - 1, grid[h - 2][q], grid[h - 2][q + 1]) for q in range(M)]
    b = mesh("body", v, f, [body_material(tag)], put)
    for k in ("side", "rear", "top"):
        uv = b.data.uv_layers.new(name=k)
        for l in b.data.loops:
            x, y, z = v[l.vertex_index]; uv.data[l.index].uv = {"side": (x / 5, z / 2), "rear": ((1 - y) / 2, z / 2), "top": (x / 5, (1 - y) / 2)}[k]
    tyre, rim, dish, dark = mat("tyre", "#4b4f54", 0.85), mat("rim", "#e6e7e9", 0.45), mat("dish", "#4a4d52", 0.8), mat("well", "#202226", 0.9)
    g, dy, zc = WH["g"], WH["dy"], WH["z"]
    for x in WH["xs"]:
        for s in (1, -1):
            hole = cyl("hole", x, s * (0.60 + dy), s * 1.2, zc + .007, WH["arch"], dark, put, 0, 128)
            hole.hide_render = hole.hide_viewport = True
            m = b.modifiers.new("arch", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = hole; m.solver = "EXACT"; m.material_mode = "TRANSFER"
            cyl("lining", x, s * (0.58 + dy), s * (0.62 + dy), zc + .105 * g, 0.33 * g, dark, put)
            lathe("tyre", x, s, zc, [(.258, .872), (.262, .893), (.275, .908), (.300, .913), (.322, .905), (.340, .880), (.340, .64)], tyre, g=g, dy=dy)
            lathe("dish", x, s, zc, [(.001, .835), (.250, .835), (.250, .80)], dish, g=g, dy=dy)
            ring = [(.236, .838), (.236, .888), (.243, .896), (.258, .896), (.264, .888), (.264, .84)]
            n = 96; v = [(x + g * q * math.cos(2 * math.pi * i / n), s * (y + dy), zc + g * q * math.sin(2 * math.pi * i / n)) for q, y in ring for i in range(n)]
            mesh("lip", v, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(ring) - 1) for i in range(n)], [rim], put).data.set_sharp_from_angle(angle=math.radians(25))
            for q in range(5):                      # five broad spokes, narrower towards the lip, with a raised middle
                c, d = math.cos(math.pi / 2 + q * 2 * math.pi / 5), math.sin(math.pi / 2 + q * 2 * math.pi / 5)
                at = lambda u, w, y: (x + g * (u * c - w * d), s * (y + dy), zc + g * (u * d + w * c))
                v = [at(u, w * h, y - drop) for u, h, y in ((.03, .040, .900), (.242, .029, .892)) for w, drop in ((-1, .055), (-1, .008), (-.55, 0), (.55, 0), (1, .008), (1, .055))]
                o = mesh("spoke", v, [(i, i + 1, i + 7, i + 6) for i in range(5)] + [(0, 5, 11, 6), tuple(range(6)), tuple(range(6, 12))], [rim], put)
                o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
            lathe("hub", x, s, zc, [(.001, .906), (.040, .906), (.052, .900), (.056, .888), (.056, .84)], rim, g=g, dy=dy)
    bpy.context.view_layer.update()                 # cut the arches for good, so that their edges can be marked sharp
    me = bpy.data.meshes.new_from_object(b.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    b.modifiers.clear(); b.data = me
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(32))


# ---------------------------------------------------------------- the charger: a Tesla Wall Connector (Gen 3) after photos of it, in 1/380 of its height, up and out from the wall
# The front is white glass: nearly flat on top, widest two fifths of the way down, narrowing to a nearly flat foot, and bowed from top to bottom. The black
# housing behind it lies on the wall up to LEDGE and sweeps forward to the glass's top edge from there. In its right side is the holster for the handle.
W = S["charger"]
MID, TOP, TIP, LEDGE = -12, 167, -213, 53
FACE = 1            # 1: hung as it is; -1: mirrored, as the picture of a charger on a wall facing left (which the card turns round, and its lettering reads right again)
hang = lambda x, y, z: (W["x"] + W["k"] * (MID + FACE * (x - MID)) / 1000, W["wall"] - W["k"] * z / 1000, W["z"] + W["k"] * y / 1000)
EDGE = [(0, TOP), (40, 166.5), (58, 163.5), (68, 157.5), (73, 147), (81, 107), (88.2, 34), (89.3, 2), (88, -34), (84.6, -82), (74, -150), (70, -178), (66.5, -190.5), (60.5, -197), (49.5, -202), (29, -208), (0, TIP)]


def through(p, per=6):
    """a smooth line through the points"""
    out = []
    for i in range(len(p) - 1):
        q = [p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]]
        out += [tuple(0.5 * (2 * q[1][j] + (q[2][j] - q[0][j]) * t + (2 * q[0][j] - 5 * q[1][j] + 4 * q[2][j] - q[3][j]) * t * t
                             + (3 * q[1][j] - q[0][j] - 3 * q[2][j] + q[3][j]) * t ** 3) for j in (0, 1)) for t in [k / per for k in range(per)]]
    return out + [p[-1]]


def charger(docked):
    half = through(EDGE); ring = [(MID + x, y) for x, y in half] + [(MID - x, y) for x, y in half[-2:0:-1]]; n = len(ring); cy = (TOP + TIP) / 2

    def out(y):
        """how far the glass stands off the wall"""
        t = (TOP - y) / (TOP - TIP)
        return 121 - (104 if t < 0.52 else 195) * (t - 0.52) ** 2
    dome = lambda x, y: out(y) - 5 * ((x - MID) / 92) ** 2

    def wide(y):
        (x0, y0), (x1, y1) = next((a, b) for a, b in zip(half, half[1:]) if b[1] <= y <= a[1] and a[1] != b[1])
        return x0 + (x1 - x0) * (y0 - y) / (y0 - y1)

    def loft(name, rings, m, ends=True):
        v = [p for r in rings for p in r]; k = len(rings[0]); last = (len(rings) - 1) * k
        f = [(i + j, i + (j + 1) % k, i + k + (j + 1) % k, i + k + j) for i in range(0, last, k) for j in range(k)] + [tuple(range(k)), tuple(range(last, last + k))] * ends
        o = mesh(name, v, f, [m], hang); o.data.set_sharp_from_angle(angle=math.radians(35))
        return o
    plate = lambda s, dz: [(MID + (x - MID) * s, cy + (y - cy) * s, dome(MID + (x - MID) * s, cy + (y - cy) * s) + dz) for x, y in ring]
    loft("edge", [plate(0.95, -8), plate(1, -8), plate(1, -2.5), plate(0.993, -0.8), plate(0.975, -0.2)], mat("edge", "#c3c9cd", 0.25), False)
    glass = mat("glass", "#e9ebee", 0.22); next(x for x in glass.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Coat Weight"].default_value = 0.6
    loft("glass", [plate(s, 0) for s in (0.978, 0.93, 0.86, 0.78, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1, 0.001)], glass, False)

    def depth(y):
        """the housing at this height: its back and front off the wall, and half as wide there"""
        hf, hb = max(wide(y) - 5, 6), max(wide(y) - 20, 4); z1 = out(y) - 9 - 5 * (hf / 92) ** 2; up = (y - LEDGE) / (TOP - LEDGE)
        z0 = 0 if y <= LEDGE else (out(y) - 9.5) * (1 - (1 - up) ** 1.7) ** (1 / 1.7)
        return z0, z1, hb + (hf - hb) * z0 / z1, hf

    def side(y, z):
        _, z1, hb, hf = depth(y)
        return MID + hb + (hf - hb) * z / z1
    black = mat("housing", "#25272b", 0.5)
    rows = []
    for y in [-204, -198, -190, -172, -150, -124, -100, -76, -52, -28, 4, 28, 44, LEDGE] + [LEDGE + k * (TOP - LEDGE) for k in (0.02, 0.06, 0.12, 0.2, 0.3, 0.42, 0.55, 0.68, 0.8, 0.9, 0.96)]:
        z0, z1, hb, hf = depth(y); rows.append([(MID - hb, y, z0), (MID - hf, y, z1), (MID + hf, y, z1), (MID + hb, y, z0)])
    loft("housing", rows, black)
    # the holster's oval mouth, dark inside a thin lighter rim
    for name, r, col, lift in (("rim", 1.12, "#3b3e44", 2), ("holster", 1, "#08090a", 3)):
        oval = [(-76 + 42 * r * math.cos(t), 55 + 27 * r * math.sin(t)) for t in [2 * math.pi * k / 32 for k in range(32)]]
        mesh(name, [(side(y, z) + lift, y, z) for y, z in oval], [tuple(range(32))], [mat(name, col, 0.7)], hang)

    def strip(name, x0, y0, x1, y1, m, n=1):
        """a flat mark on the glass"""
        v = [(x, y0 + (y1 - y0) * k / n, dome(x, y0 + (y1 - y0) * k / n) + 1.6) for k in range(n + 1) for x in (x0, x1)]
        mesh(name, v, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n)], [m], hang)
    grey = mat("lettering", "#a0a5aa", 0.6); x = MID - 41.5; y, h, w, t = 61, 10, 12.6, 2.3
    for ch in "TESLA":
        bars = {"T": [(0, h - t, w, h), (w / 2 - t / 2, 0, w / 2 + t / 2, h - t - 1)], "E": [(0, q, w, q + t) for q in (0, (h - t) / 2, h - t)],
                "S": [(0, h - t, w, h), (0, (h - t) / 2, t, h), (0, (h - t) / 2, w, (h + t) / 2), (w - t, 0, w, (h + t) / 2), (0, 0, w, t)],
                "L": [(0, 0, t, h), (0, 0, w, t)], "A": [(0, h - t, w, h), (0, h - 2 * t - 1, w, h - t - 1), (0, 0, t, h - 2 * t - 1), (w - t, 0, w, h - 2 * t - 1)]}[ch]
        for x0, y0, x1, y1 in bars:
            strip("lettering", x + x0, y + y0, x + x1, y + y1, grey)
        x += w + 5
    strip("slot", MID - 1.6, -172, MID + 1.6, -68, mat("slot", "#6d7278", 0.6), 12)      # the light's; the card draws the light itself
    light_ = [(MID, yy, out(yy) + 1) for yy in (-70, -131, -169)]
    if not docked:
        return light_
    # the handle in its holster: out of the side, down and out, its cable's end straight down
    x0, y0 = side(-76, 55), -76
    return light_ + handle(lambda along, up, across: (x0 + along, y0 + up, 56 + across), DOCKED if FACE > 0 else DOCKED_LEFT)


# ---------------------------------------------------------------- the charging handle. Plugged in: its plug out from the wall, the cable's end toward the wall
# as photos show it from behind the car: black, level or a little up out of the port, arched and narrower toward the cable, a collar, the cable's cone.
# along it from the plug: half as wide, half as high, the corners' radius. Drawn thicker than life, as its cable is, so that it can be made out.
HANDLE = [(0, 22, 18.5, 14), (30, 22, 18.5, 14), (30.01, 20.8, 17.6, 15), (75, 19.4, 16.6, 15), (115, 15.2, 13.4, 12.8), (138, 12, 11, 10.8), (138.01, 13, 11.9, 11.8), (148, 12, 11.2, 11.1), (166, 7.1, 7.1, 7)]
# times life size, thicker still, degrees down at the plug, and more at the cable; its top turned to the viewer; from where to where along it it bends;
# how much of the plug is inside the holster. On a wall facing left the holster's mouth shows, and the handle goes into it at its own thickness
PLUGGED, DOCKED, DOCKED_LEFT = (1.0, 1.4, -14, 30, 24, 25, 155, 0), (1.3, 1.45, 48, 38, 0, 80, 150, 30), (1.3, 1.05, 40, 42, 0, 60, 150, 42)


def handle(place, pose):
    """place: from along it, up and across to the charger's own measures"""
    big, fat, tilt, bend, roll, b0, b1, inside = pose
    long, n, path, p = HANDLE[-1][0], 66, [], [-inside * big * math.cos(math.radians(tilt)) / big, inside * math.sin(math.radians(tilt))]
    for k in range(n + 1):
        t = math.radians(tilt + bend * min(1, max(0, (long * k / n - b0) / (b1 - b0))))
        path.append((*p, t)); p = [p[0] + long / n * math.cos(t), p[1] - long / n * math.sin(t)]

    def at(d, up, side):
        k = min(n - 1, int(d / long * n)); f = d / long * n - k; y, z, t = (path[k][i] + (path[k + 1][i] - path[k][i]) * f for i in (1, 0, 2))
        r = math.radians(roll); up, side = up * math.cos(r) + side * math.sin(r), side * math.cos(r) - up * math.sin(r)
        return place(big * (z + math.sin(t) * up * fat), big * (y + math.cos(t) * up * fat), side * big * fat)

    def size(d):
        a, b = next((a, b) for a, b in zip(HANDLE, HANDLE[1:]) if a[0] <= d <= b[0])
        return [a[i] + (b[i] - a[i]) * (d - a[0]) / (b[0] - a[0]) for i in (1, 2, 3)]

    def loft(name, stations, m):
        v = []
        for d in stations:
            wide, high, r = size(d)
            for q in range(40):
                c, s = math.cos(2 * math.pi * q / 40), math.sin(2 * math.pi * q / 40)
                v.append(at(d, (high - r) * (1 if c > 0 else -1) + r * c, (wide - r) * (1 if s > 0 else -1) + r * s))
        last = (len(stations) - 1) * 40
        f = [(i + j, i + (j + 1) % 40, i + 40 + (j + 1) % 40, i + 40 + j) for i in range(0, last, 40) for j in range(40)] + [tuple(range(40)), tuple(range(last, last + 40))]
        o = mesh(name, v, f, [m], hang); o.data.set_sharp_from_angle(angle=math.radians(35))
        return o

    def black(name, color, rough):
        m = mat(name, color, rough); next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Coat Weight"].default_value = 1 if FACE > 0 else 0.15      # facing left it mirrors the suns themselves
        return m
    sleeve = loft("sleeve", [0, 15, 30], black("sleeve", "#212327", 0.55)); sleeve.data.materials.append(mat("face", "#17181a", 0.8)); sleeve.data.polygons[-2].material_index = 1
    loft("grip", sorted([30.01 + 117.99 * k / 36 for k in range(37)] + [75, 115, 138, 138.01]), black("grip", "#2c2e33", 0.47))
    loft("cone", [148, 157, 166], mat("cone", "#101113", 0.9))
    b = [at(44 + 6.5 * math.cos(2 * math.pi * k / 24), size(44)[1] + h, 6.5 * math.sin(2 * math.pi * k / 24)) for h in (-1, 1.2) for k in range(24)]
    o = mesh("button", b, [(k, (k + 1) % 24, 24 + (k + 1) % 24, 24 + k) for k in range(24)] + [tuple(range(24, 48))], [mat("button", "#33363c", 0.4)], hang); o.data.set_sharp_from_angle(angle=math.radians(35))
    return [at(d, 0, 0) for d in (0, long - 5, long, long - 14)]


def light(d, power, col=(1, 1, 1), wide=0.6):
    l = bpy.data.lights.new("sun", "SUN"); l.energy = power; l.angle = wide; l.color = col
    o = bpy.data.objects.new("sun", l); o.rotation_euler = Vector(d).to_track_quat("-Z", "Y").to_euler(); scene.collection.objects.link(o)


cam = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", cam); scene.collection.objects.link(co); scene.camera = co
R, U, F = (Vector(S["cam"][k]) for k in ("right", "up", "forward"))
co.matrix_world = Matrix.Translation(Vector(S["cam"]["at"])) @ Matrix((R, U, -F)).transposed().to_4x4()
cam.sensor_fit = "HORIZONTAL"; cam.angle = 2 * math.atan(500 / S["cam"]["f"]); cam.clip_end = 1000
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 64
scene.render.film_transparent = True
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = round(1000 * K), round(660 * K), 100
scene.render.image_settings.file_format = "PNG"; scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); scene.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.42
if BODY == "handle":
    from bpy_extras.object_utils import world_to_camera_view
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.2
    # little light all round, the sky's pale sheen along its top, which is what shows of it in a dark garage, and a trace of the floor's light under it:
    # each light stands where the viewer sees it mirrored in the side that faces so many degrees up, nearer the plug (-) or the cable (+)
    for up, power, along in ((74, 0.5, -0.3), (74, 0.55, 0), (74, 0.55, 0.3), (-30, 0.14, 0)):
        n = Vector((math.copysign(math.cos(math.radians(up)), -F.x), -along, math.sin(math.radians(up)))).normalized()
        light(2 * F.dot(n) * n - F, power, (0.95, 0.98, 1), 0.9)
    ends = [world_to_camera_view(scene, co, Vector(hang(*p))) for p in handle(lambda along, up, across: (across, up, 420 - along), PLUGGED)]
    (x, y), tail, end, _ = ((v.x * 1000, (1 - v.y) * 660) for v in ends)
    box = (x - 20, y - 8, x + 8, y + 14); r = scene.render
    r.use_border = r.use_crop_to_border = True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = box[0] / 1000, box[2] / 1000, 1 - box[3] / 660, 1 - box[1] / 660
    r.filepath = os.path.join(OUT, "handle.png")
    bpy.ops.render.render(write_still=True)
    way = math.dist(tail, end)
    json.dump({"box": [-20, -8, 28, 22], "end": [end[0] - x, end[1] - y], "way": [(end[0] - tail[0]) / way, (end[1] - tail[1]) / way]}, open(os.path.join(OUT, "handle.json"), "w"))
    sys.exit()
if BODY == "charger":
    # the four pictures of it, close up: facing as it is and mirrored ("_left"), each with the handle in its holster ("_docked") and without
    from bpy_extras.object_utils import world_to_camera_view
    light((0.75, 0.25, -0.9), 1.5); light((0.15, 0.9, -0.45), 0.9, (0.96, 0.98, 1))
    box = (214, 322, 80, 76); r = scene.render; info = {"box": box}
    r.use_border = r.use_crop_to_border = True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = box[0] / 1000, (box[0] + box[2]) / 1000, 1 - (box[1] + box[3]) / 660, 1 - box[1] / 660
    for FACE, side_ in ((1, ""), (-1, "_left")):
        for docked in (False, True):
            before = set(bpy.data.objects); name = "charger" + side_ + ("_docked" if docked else "")
            info[name] = [(v.x * 1000, (1 - v.y) * 660) for v in (world_to_camera_view(scene, co, Vector(hang(*p))) for p in charger(docked))]
            r.filepath = os.path.join(OUT, name + ".png"); bpy.ops.render.render(write_still=True)
            for o in set(bpy.data.objects) - before:
                o.hide_render = True
    json.dump(info, open(os.path.join(OUT, "charger.json"), "w"))
    sys.exit()
light((0.75, 0.25, -0.9), 1.5)                 # from over the street: the tail and the top
light((0.15, 0.9, -0.45), 0.9, (0.96, 0.98, 1))     # softer, on the near side
for name, make in ((("car_suv", lambda: car(SUV_SHAPE, SUV_LEAN, SUV_WHEELS, "_suv")),) if BODY == "suv" else (("car", car),)):
    before = set(bpy.data.objects)
    make()
    scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    for o in set(bpy.data.objects) - before:
        o.hide_render = True
