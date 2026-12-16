"""Render the owner's home-battery models with the Energy House scene's camera, standing against the house's side wall.

blender --background --factory-startup --python render_batteries.py -- <outdir> <cam x,y,z,F,pxm> <scale> <x centre> [<keys or ""> <y centre on the street wall>]

The models are the finished pieces of the owner's Paralives project (read only): metres, Z up, front towards +Y, bottom at
z = 0. Each is turned to face -Y, enlarged by <scale> (the house draws its Powerwall that much bigger than life, as the
Tesla app does) and stood with its back on the wall plane y = 0. Nothing is saved back.
"""
import json, math, os, sys
import bpy
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:]
out, CAM, SC, XC = args[0], [float(v) for v in args[1].split(",")], float(args[2]), float(args[3])
only = args[4].split(",") if len(args) > 4 and args[4] else None
FRONT = float(args[5]) if len(args) > 5 else None   # stand them against the wall facing the street (x = 0) instead, centred on this y
os.makedirs(out, exist_ok=True)
A, B = math.radians(40), math.radians(15)            # the scene's yaw and pitch
CONFIGS = "A:/Paralives/_tools/configs/"
OWN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "")     # made for the card by models/make_models.py
# key: (config, x positions of the units' centres in real metres, centred on 0)
UNITS = {
    "battery": (OWN + "battery.json", [0]),        # no brand: a plain white cabinet
    "powerwall_2": (OWN + "powerwall_2.json", [0]),
    "ocean_pro": ("ecoflow_ocean_pro_battery.json", [-0.224, 0.224]),
    "apower_2": ("franklin_apower.json", [0]),
    "iq_battery_10c": ("enphase_iq_battery_10c.json", [0]),
    "solix_x1": ("anker_solix_x1_10kwh.json", [0]),
    "nexis": ("solaredge_nexis_inv_10kwh.json", [0]),
    "iq_battery_5p": (OWN + "iq_battery_5p.json", [0]),
    "sigenstor": (OWN + "sigenstor.json", [0]),
}
# left out: the Solix's screen, whose picture shows a fixed charge level
SKIP = {"solix_x1": ("Display",)}
ROUGH = {"plastic_matte": 0.55, "rubber_shiny": 0.25, "metal_basic": 0.45, "metal_chrome": 0.2}
METAL = {"metal_basic": 0.35, "metal_chrome": 0.6}
r = Vector((math.cos(A), -math.sin(A), 0.0))
up = Vector((math.sin(A) * math.sin(B), math.cos(A) * math.sin(B), math.cos(B)))
f = Vector((math.sin(A) * math.cos(B), math.cos(A) * math.cos(B), -math.sin(B)))
lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def material(name, p):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    n = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    col = [lin(c) for c in p.get("colour", [0.8] * 3)] + [1]
    s = p.get("surface", "")
    n.inputs["Base Color"].default_value = col
    n.inputs["Roughness"].default_value = p.get("preview_roughness", ROUGH.get(s, 0.5))
    n.inputs["Metallic"].default_value = METAL.get(s, 0)
    tex = None
    if p.get("texture"):
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(p["texture"])
        nt.links.new(tex.outputs["Color"], n.inputs["Base Color"])
    if p.get("sheen"):                               # bands of light and shade across the width
        pos, sep, span, ramp = (nt.nodes.new(k) for k in ("ShaderNodeNewGeometry", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeValToRGB"))
        nt.links.new(pos.outputs["Position"], sep.inputs[0])
        nt.links.new(sep.outputs["X" if FRONT is None else "Y"], span.inputs["Value"])
        mid, sign = (XC, 1) if FRONT is None else (FRONT, -1)
        span.inputs["From Min"].default_value, span.inputs["From Max"].default_value = mid - sign * SC * p["width"] / 2, mid + sign * SC * p["width"] / 2
        nt.links.new(span.outputs["Result"], ramp.inputs["Fac"])
        stops = ramp.color_ramp.elements
        while len(stops) < len(p["sheen"]):
            stops.new(0.5)
        for e, (at, shade) in zip(stops, p["sheen"]):
            e.position = at
        for e, (at, shade) in zip(stops, p["sheen"]):
            e.color = [lin(c * shade) for c in p["colour"]] + [1]
        nt.links.new(ramp.outputs["Color"], n.inputs["Base Color"])
    if s.startswith("emissive"):
        n.inputs["Emission Color"].default_value = col
        n.inputs["Emission Strength"].default_value = 1.0
        if tex:
            nt.links.new(tex.outputs["Color"], n.inputs["Emission Color"])
            n.inputs["Emission Strength"].default_value = 0.6
    return mat


def sun(name, travel, strength, angle=0.5):
    d = bpy.data.lights.new(name, "SUN")
    d.energy, d.angle = strength, angle
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = Vector(travel).normalized().to_track_quat("-Z", "Y").to_euler()


for key, (cfg, xs) in UNITS.items():
    if only and key not in only:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    d = json.load(open(os.path.join(CONFIGS, cfg), encoding="utf-8"))
    pieces = sorted(d["pieces"].items(), key=lambda kv: -len(kv[0]))
    if "blend" in d:
        with bpy.data.libraries.load(OWN + d["blend"]) as (src, dst):
            dst.objects = src.objects
        for o in dst.objects:
            scene.collection.objects.link(o)
    for fn in sorted(os.listdir(d["out_dir"])) if "out_dir" in d else ():
        if fn.lower().endswith(".fbx"):
            bpy.ops.import_scene.fbx(filepath=os.path.join(d["out_dir"], fn))
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in meshes:
        piece = next((k, p) for k, p in pieces if o.name.split(".")[0] == d.get("asset_name", "") + k)
        o.data.materials.clear()
        o.data.materials.append(material(piece[0], piece[1]))
    for o in [o for o in meshes if any(o.name.split(".")[0] == d.get("asset_name", "") + k for k in SKIP.get(key, ()))]:
        meshes.remove(o)
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    corners = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    size = [max(p[i] for p in corners) - min(p[i] for p in corners) for i in range(3)]
    back = min(p[1] for p in corners)
    base = {o: o.matrix_world.copy() for o in meshes}
    every = []
    for i, x in enumerate(xs):
        spot = Matrix.Translation((XC + SC * x, 0, 0)) if FRONT is None else Matrix.Translation((0, FRONT - SC * x, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z")
        place = spot @ Matrix.Scale(SC, 4) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation((0, -back, 0))
        for o in meshes:
            q = o
            if i:
                q = o.copy()
                scene.collection.objects.link(q)
            q.parent = None
            q.matrix_world = place @ base[o]
            every.append(q)
    bpy.context.view_layer.update()
    us, vs = [], []
    for o in every:
        for c in o.bound_box:
            q = o.matrix_world @ Vector(c) - Vector(CAM[:3])
            us.append(CAM[3] * q.dot(r) / q.dot(f))
            vs.append(CAM[3] * q.dot(up) / q.dot(f))
    umin, umax, vmin, vmax = math.floor(min(us) - 7), max(us) + 7, min(vs) - 7, math.ceil(max(vs) + 7)
    px, py = math.ceil(umax - umin), math.ceil(vmax - vmin)
    uc, vc = umin + px / 2, vmax - py / 2
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    cam.sensor_fit, cam.sensor_width = "HORIZONTAL", 36.0
    cam.lens = CAM[3] * 36.0 / px
    cam.shift_x, cam.shift_y = uc / px, vc / px
    cam.clip_start, cam.clip_end = 1.0, 4000
    co.matrix_world = Matrix.Translation(Vector(CAM[:3])) @ Matrix((r, up, -f)).transposed().to_4x4()
    scene.camera = co
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 96
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = px, py, 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format, scene.render.image_settings.color_mode = "PNG", "RGBA"
    scene.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.82, 0.86, 0.95, 1)
    bg.inputs[1].default_value = float(os.environ.get("SKY", "0.4"))
    sun("key", f * 0.55 + r * 0.45 - up * 0.75, float(os.environ.get("KEY", "0.35")))
    sun("fill", f * 0.6 - r * 0.7 - up * 0.3, float(os.environ.get("FILL", "1.65")))
    scene.render.filepath = os.path.join(out, key + ".png")
    bpy.ops.render.render(write_still=True)
    json.dump({"umin": umin / CAM[4], "vmax": vmax / CAM[4], "px": px, "py": py, "K": CAM[4], "cam": CAM, "scale": SC, "xc": XC, "xs": xs,
               "size": size, "front": FRONT}, open(os.path.join(out, key + ".json"), "w"))
    print("@@", key, px, py, [round(s, 3) for s in size])
