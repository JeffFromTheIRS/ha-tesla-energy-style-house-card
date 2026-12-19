"""Makes the card's own pictures: car, charger, sun, moon and clouds. python make_assets.py <page source folder> [render]
"render" runs Blender for the sedan (render_assets.py) first; the SUV's render (renders/car_suv.png) is made apart: car_paint.draw_suv, then
render_assets.py with "suv". Writes the .webp files and pack.json beside this file. "handle" makes the charging handle only, "charger" the charger
only (the same handle is in its pictures: after a change to the handle make both), and they leave the others as they are."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
import energy_scene5 as e
import car_paint
TMP = os.path.join(HERE, "renders"); os.makedirs(TMP, exist_ok=True)
K = 4
blender = lambda *more: subprocess.run(["C:/Program Files/Blender Foundation/Blender 5.3/blender.exe", "--background", "--factory-startup", "--python-exit-code", "1", "--python",
                                        os.path.join(HERE, "render_assets.py"), "--", os.path.join(TMP, "scene.json"), TMP, *more], capture_output=True, text=True)
if {"render", "handle", "charger"} & set(sys.argv):
    json.dump({"cam": {"at": e.CAM, "right": e.CAM_R, "up": e.CAM_UP, "forward": e.CAM_F, "f": e.F_PX},
               "car": {"k": e.CAR_K, "ya": e.CAR_YA, "rear": e.CAR_REAR, "y": (e.Y0 + e.Y1) / 2},
               "charger": {"k": e._wc["scale"], "x": e._wc["xc"], "wall": e._wc["ywall"], "z": e._wc["zc"]}}, open(os.path.join(TMP, "scene.json"), "w"))
if "handle" in sys.argv:
    r = blender("12", "handle"); assert r.returncode == 0, r.stdout[-2500:] + r.stderr[-2500:]
    info = json.load(open(os.path.join(TMP, "handle.json"))); im = Image.open(os.path.join(TMP, "handle.png")).convert("RGBA"); k = im.width / info["box"][2]
    x0, y0, x1, y1 = im.getchannel("A").point(lambda v: 255 * (v > 6)).getbbox()
    x0, y0, x1, y1 = math.floor(x0 / k * 2) / 2, math.floor(y0 / k * 2) / 2, math.ceil(x1 / k * 2) / 2, math.ceil(y1 / k * 2) / 2
    im = im.crop([round(v * k) for v in (x0, y0, x1, y1)]).resize((round((x1 - x0) * 6), round((y1 - y0) * 6)), Image.LANCZOS)
    im.save(os.path.join(HERE, "handle.webp"), quality=80, alpha_quality=80, method=6)
    pack = json.load(open(os.path.join(HERE, "pack.json")))
    # from the plug, at 0,0: its picture's place, where the cable goes in, and the way it leaves (5 along it)
    pack["handle"] = {"size": im.size, "rect": [x0 + info["box"][0], y0 + info["box"][1], x1 - x0, y1 - y0],
                      "end": [round(v, 1) for v in info["end"] + [5 * v for v in info["way"]]]}
    json.dump(pack, open(os.path.join(HERE, "pack.json"), "w"), indent=1)
    print("handle", pack["handle"], os.path.getsize(os.path.join(HERE, "handle.webp")), "bytes")
if "charger" in sys.argv:
    r = blender("12", "charger"); assert r.returncode == 0, r.stdout[-2500:] + r.stderr[-2500:]
    info = json.load(open(os.path.join(TMP, "charger.json"))); pack = json.load(open(os.path.join(HERE, "pack.json"))); bx, by = info["box"][:2]
    for left in ("", "_left"):
        # without its handle and with it in one frame, so that the card only swaps the picture
        ims = [Image.open(os.path.join(TMP, "charger" + left + d + ".png")).convert("RGBA") for d in ("", "_docked")]; k = ims[0].width / info["box"][2]
        bb = [im.getchannel("A").point(lambda v: 255 * (v > 8)).getbbox() for im in ims]
        x0, y0, x1, y1 = (f(g(b[i] for b in bb) / k * 2) / 2 for i, (f, g) in enumerate(((math.floor, min), (math.floor, min), (math.ceil, max), (math.ceil, max))))
        for im, d in zip(ims, ("", "_docked")):
            name = "charger" + left + d; im = im.crop([round(v * k) for v in (x0, y0, x1, y1)]).resize((round((x1 - x0) * 5), round((y1 - y0) * 5)), Image.LANCZOS)
            im.save(os.path.join(HERE, name + ".webp"), quality=78, alpha_quality=70, method=6)
            pack[name] = {"size": im.size, "rect": [x0 + bx, y0 + by, x1 - x0, y1 - y0]}
            if d:
                pack[name]["cord"] = [round(v, 1) for v in info[name][-1]]      # where the hung-up cable goes into the handle
            print(name, pack[name], os.path.getsize(os.path.join(HERE, name + ".webp")), "bytes")
    pack["charger"]["light"] = [[round(v, 2) for v in p] for p in info["charger"]]      # its light, from the top down
    json.dump(pack, open(os.path.join(HERE, "pack.json"), "w"), indent=1)
if {"handle", "charger"} & set(sys.argv):
    sys.exit()
if "render" in sys.argv:
    car_paint.draw(TMP)
    r = blender(str(K))
    assert r.returncode == 0, r.stdout[-2500:] + r.stderr[-2500:]
pack = {k: v for k, v in json.load(open(os.path.join(HERE, "pack.json"))).items() if k == "handle" or k.startswith("charger")}      # made on their own


def save(name, im, q, rect=None, alpha=45):
    f = os.path.join(HERE, name + ".webp")
    im.save(f, quality=q, alpha_quality=alpha, method=6)
    pack[name] = {"size": im.size, **({"rect": rect} if rect else {})}
    print(name, im.size, rect, os.path.getsize(f), "bytes")


def crop(name, k, q, right=1000):
    """the render's own part, up to the given right edge (what the wall hides is left out), at k px per card px"""
    im = Image.open(os.path.join(TMP, name + ".png")).convert("RGBA")
    x0, y0, x1, y1 = im.getchannel("A").point(lambda v: 255 * (v > 8)).getbbox()
    x0, y0, x1, y1 = x0 // K - 1, y0 // K - 1, min(right, -(-x1 // K) + 1), -(-y1 // K) + 1
    save(name, im.crop((x0 * K, y0 * K, x1 * K, y1 * K)).resize((round((x1 - x0) * k), round((y1 - y0) * k)), Image.LANCZOS), q, [x0, y0, x1 - x0, y1 - y0])


crop("car", 1.9, 62, 414)         # the garage wall hides the rest in every house
crop("car_suv", 1.9, 62, 414)     # the SUV, the same way


def noise(h, w, cells, seed, octaves=6, gain=0.5):
    """smooth value noise, summed over octaves, 0 to 1"""
    rng = np.random.default_rng(seed); out = np.zeros((h, w)); amp = 1; tot = 0
    for o in range(octaves):
        cy, cx = max(1, round(cells[0] * 2 ** o)), max(1, round(cells[1] * 2 ** o))
        g = rng.random((cy + 2, cx + 2)); y = np.linspace(0, cy, h); x = np.linspace(0, cx, w)
        iy, ix = np.minimum(y.astype(int), cy), np.minimum(x.astype(int), cx); fy, fx = y - iy, x - ix
        fy, fx = (fy * fy * (3 - 2 * fy))[:, None], (fx * fx * (3 - 2 * fx))[None]
        a, b, c, d = g[iy][:, ix], g[iy][:, ix + 1], g[iy + 1][:, ix], g[iy + 1][:, ix + 1]
        out += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy); tot += amp; amp *= gain
    return out / tot


def smooth(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def cloud(name, w, h, seed, puffs, cells, lo, hi, dens, q):
    """puffs: (x, y, rx, ry, tilt) parts of the cloud, in shares of the picture; noise eats into their edges"""
    Y, X = np.mgrid[0:h, 0:w]; wy, wx = noise(h, w, (3, 5), seed + 50) - 0.5, noise(h, w, (3, 5), seed + 90) - 0.5
    X, Y = X / w + 0.10 * wx, Y / h + 0.22 * wy; base = np.zeros((h, w))
    for x, y, rx, ry, t in puffs:
        dx, dy = X - x, (Y - y) + t * (X - x); base = np.maximum(base, 1 - np.sqrt((dx / rx) ** 2 + (dy / ry) ** 2))
    n = noise(h, w, cells, seed, 6, 0.55)
    a = smooth(np.clip(base, 0, 1) ** 0.7 + 1.5 * (n - 0.56), lo, hi) * dens * smooth(base, 0, 0.16)
    # lit from above, a little greyer below and where it is thick
    shade = 236 - 34 * smooth(Y, 0.35, 0.85) + 60 * (noise(h, w, cells, seed + 7, 5) - 0.5)
    c = np.clip(shade, 150, 250)
    im = np.dstack([c, c + 2, np.clip(c + 6, 0, 255), a * 255]).astype(np.uint8)
    save(name, Image.fromarray(im, "RGBA"), q)


cloud("cloud1", 240, 123, 63, [(.14, .62, .16, .16, 0), (.28, .52, .20, .24, 0), (.44, .46, .22, .28, 0), (.60, .44, .22, .30, 0), (.75, .50, .20, .22, 0), (.88, .58, .12, .13, 0), (.50, .62, .46, .15, 0)], (4, 7), .12, 1.0, .9, 25)
cloud("cloud2", 220, 54, 34, [(.45, .52, .42, .30, .08), (.68, .46, .30, .26, 0), (.22, .62, .22, .16, .1)], (3, 2.2), .15, 1.3, .6, 25)
cloud("cloud3", 210, 77, 47, [(.26, .68, .26, .20, .35), (.50, .54, .36, .15, .45), (.78, .34, .24, .09, .45)], (4, 2.4), .12, 1.25, .62, 25)

# the sun: a white disc that melts into a warm glow
n = 96; Y, X = np.mgrid[0:n, 0:n] + 0.5; d = np.hypot(X - n / 2, Y - n / 2) / (n / 2)
a = (0.62 * np.exp(-(d / .15) ** 2) + 0.38 * np.exp(-(d / .42) ** 2)) * smooth(1 - d, 0, .4); mix = np.exp(-(d / .20) ** 2)[..., None]
rgb = np.array([255, 255, 252]) * mix + np.array([255, 241, 196]) * (1 - mix)
save("sun", Image.fromarray(np.dstack([rgb, a * 255]).round().astype(np.uint8), "RGBA"), 60, alpha=100)       # a lower alpha quality shows as rings in the glow

# the moon: a grey disc with a few dark plains and craters of its own; the same size as the place it has in the sky
n = 96; s = 4; N = n * s; R = 27 * s; cx, cy = 48 * s, 49 * s
Y, X = np.mgrid[0:N, 0:N].astype(float); d = np.hypot(X - cx, Y - cy) / R
tone = 205 - 26 * d ** 3 + 46 * (noise(N, N, (9, 9), 5, 5) - 0.5)
for mx, my, r, k in ((-.34, -.30, .34, 46), (.10, -.42, .24, 38), (.36, -.08, .26, 42), (-.10, .10, .22, 24), (-.46, .18, .20, 30), (.22, .30, .16, 22)):
    tone -= k * smooth(1.25 - np.hypot((X - cx) / R - mx, (Y - cy) / R - my) / r + 1.1 * (noise(N, N, (7, 7), 8, 4) - 0.5), 0, 0.9)
for mx, my, r in ((-.08, .68, .10), (.46, .50, .07)):
    q = np.hypot((X - cx) / R - mx, (Y - cy) / R - my) / r; tone += 20 * np.exp(-(q / 1.1) ** 2) + 9 * np.exp(-(q / 3) ** 2)
alpha = np.where(d <= 1, 1, 0.20 * np.exp(-((d - 1) / .22)))
im = Image.fromarray(np.dstack([np.clip(tone, 70, 245)] * 2 + [np.clip(tone + 4, 70, 250), np.clip(alpha, 0, 1) * 255]).astype(np.uint8), "RGBA").resize((72, 72), Image.LANCZOS)
save("moon", im, 45, alpha=100)
json.dump(pack, open(os.path.join(HERE, "pack.json"), "w"), indent=1)
