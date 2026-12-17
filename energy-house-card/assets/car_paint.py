"""What is painted on the car's body (render_assets.py), drawn flat and projected on it: plain white, a little darker towards the ground,
with grey glass, tail lights that are off, the bumper's joint and a dark sill.
side.png is the car seen from the side (x 0 to 5 m from the tail forward, z 0 to 2 m), rear.png from behind (y -1 to 1 m, z 0 to 2 m),
top.png from above (x 0 to 5 m, y -1 to 1 m)."""
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
PAINT, JOINT, SILL, GAP = "#f1f1f2", "#85888d", "#74777b", "#2b2d31"
GLASS_LOW, GLASS_HIGH, SEAL = (112, 118, 126), (168, 174, 181), "#50545a"       # the glass mirrors the sky: lighter towards the roof
LENS_LOW, LENS_HIGH, RIM = (104, 26, 34), (150, 50, 57), "#4a2327"            # the tail lights, switched off: a deep dull red


def shade(im):
    """darker towards the ground: 1 at z = 0.85 m and above, 0.74 at z = 0.25 m"""
    g = Image.new("L", (1, im.height)); g.putdata([round(255 * (1 - .26 * min(1, max(0, (.85 - 2 * (1 - y / im.height)) / .60)) ** 1.3)) for y in range(im.height)])
    return ImageChops.multiply(im, Image.merge("RGB", [g.resize(im.size)] * 3))


def curve(points, n=12):
    """a smooth line through the points"""
    P = [points[0]] + list(points) + [points[-1]]; out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(n):
            t = i / n; out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out + [points[-1]]


def glass(im, points, k, height, glint, seal=.016, corner=.035, low=GLASS_LOW, high=GLASS_HIGH, edge=SEAL):
    """a pane with rounded corners in a dark rubber seal; height(u, v) runs 0 to 1 up the pane, glint(u, v) is 0 to 1 where it mirrors light; u, v in metres on the sheet"""
    m = Image.new("L", im.size); ImageDraw.Draw(m).polygon([(u * k, v * k) for u, v in points], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(corner * k)).point(lambda p: 255 if p > 127 else 0)                # blurred and cut again: that rounds the corners
    w = round(seal * k) // 2 * 2 + 1; inner = m.filter(ImageFilter.MinFilter(w)).filter(ImageFilter.GaussianBlur(2))
    v, u = np.mgrid[0:im.height, 0:im.width] / k
    t = np.clip(height(u, v), 0, 1)[..., None]; c = np.array(low) * (1 - t) + np.array(high) * t
    c = c + (236 - c) * .30 * np.clip(glint(u, v), 0, 1)[..., None]
    im.paste(Image.new("RGB", im.size, edge), (0, 0), m.filter(ImageFilter.GaussianBlur(2))); im.paste(Image.fromarray(c.round().astype("uint8")), (0, 0), inner)


def band(d, width, soft):
    """1 within width of d = 0, fading over soft"""
    return 1 - np.clip((np.abs(d) - width) / soft, 0, 1)


def draw(folder):
    k = 800; im = Image.new("RGB", (5 * k, 2 * k), PAINT); up = lambda ps: [(x, 2 - z) for x, z in ps]
    top = [(1.02, 1.035), (1.16, 1.135), (1.36, 1.245), (1.62, 1.325), (1.90, 1.352), (2.14, 1.340), (2.42, 1.265), (2.66, 1.150), (2.90, 1.015)]
    line = curve(top); split = 1.80                 # rear and front door glass with the pillar between them
    z_at = lambda x: np.interp(x, [p[0] for p in line], [p[1] for p in line])
    for a, b in ((1.02, split - .028), (split + .028, 2.90)):
        pane = [(a, z_at(a))] + [p for p in line if a < p[0] < b] + [(b, z_at(b)), (b, 1.012), (a + (.03 if a < 1.1 else 0), 1.012)]
        glass(im, up(pane), k, lambda u, v: (1 - v - 0) / .36, lambda u, v: band(u - 2.28 - .55 * (1 - v), .05, .05) + .6 * band(u - 1.36 - .55 * (1 - v), .04, .05), .013, .018)
    im = shade(im)
    ImageDraw.Draw(im).rectangle([0, (2 - .225) * k, 5 * k, 2 * k], fill=SILL)
    for x in (.86, 3.44):                           # the dark gap round each wheel: the arch is cut at 0.392 m, this is its edge
        ImageDraw.Draw(im).ellipse([(x - .416) * k, (2 - .352 - .416) * k, (x + .416) * k, (2 - .352 + .416) * k], fill=GAP)
    lamp = dict(seal=.010, corner=.012, low=LENS_LOW, high=LENS_HIGH, edge=RIM)                               # it wraps round the corner: the same heights on both sheets
    lift = lambda u, v: ((2 - v) - .755) / .12; shine = lambda u, v: .9 * band((2 - v) - .848, .004, .010)
    glass(im, up([(-.2, .755), (.15, .755), (.20, .775), (.275, .872), (-.2, .872)]), k, lift, shine, **lamp)
    im.resize((2000, 800), Image.LANCZOS).save(folder + "/side.png")
    k = 1600; im = shade(Image.new("RGB", (2 * k, 2 * k), PAINT))
    joint = [(0, .515), (.15, .512), (.30, .503), (.40, .490), (.455, .468), (.50, .430), (.55, .370), (.60, .28)]
    ImageDraw.Draw(im).line([((y + 1) * k, (2 - z) * k) for y, z in [(-y, z) for y, z in joint[:0:-1]] + joint], fill=JOINT, width=14, joint="curve")
    for s in (1, -1):
        glass(im, [(1 + s * y, 2 - z) for y, z in [(1.2, .755), (.52, .755), (.41, .800), (.385, .872), (1.2, .872)]], k, lift, shine, **lamp)
    im.resize((1600, 1600), Image.LANCZOS).save(folder + "/rear.png")
    k = 800; im = Image.new("RGB", (5 * k, 2 * k), PAINT)                                                     # the rear window: bowed at the trunk and at the roof, narrower upwards
    low = curve([(.735, -.645), (.690, -.40), (.672, 0), (.690, .40), (.735, .645)]); high = curve([(1.46, .555), (1.425, .33), (1.412, 0), (1.425, -.33), (1.46, -.555)])
    glass(im, [(x, y + 1) for x, y in low + high], k, lambda u, v: (u - .70) / .72, lambda u, v: band((v - 1) - .12 + .55 * (u - 1.05), .07, .06) + .7 * band((v - 1) - .33 + .55 * (u - 1.05), .022, .05), .018, .040)
    im.save(folder + "/top.png")


def draw_suv(folder):
    """The SUV's sheets (side_suv.png, rear_suv.png, top_suv.png), as draw() for the sedan: three side windows under a long flat
    roof, the rear glass in an upright tailgate, tail lights high on the corners, and a dark band low down and round the wheels."""
    k = 800; im = Image.new("RGB", (5 * k, 2 * k), PAINT); up = lambda ps: [(x, 2 - z) for x, z in ps]
    top = [(.30, 1.50), (.42, 1.565), (.70, 1.585), (1.50, 1.595), (2.40, 1.59), (2.80, 1.565), (3.05, 1.43), (3.28, 1.13)]
    line = curve(top); z_at = lambda x: np.interp(x, [p[0] for p in line], [p[1] for p in line])
    for a, b in ((.30, .95), (1.03, 1.98), (2.06, 3.28)):
        pane = [(a, z_at(a))] + [p for p in line if a < p[0] < b] + [(b, z_at(b)), (b, 1.09), (a + (.10 if a < .4 else 0), 1.09)]
        glass(im, up(pane), k, lambda u, v: (.91 - v) / .50,
              lambda u, v: band(u - 2.55 - .55 * (1 - v), .06, .05) + .6 * band(u - 1.45 - .55 * (1 - v), .05, .05) + .4 * band(u - .62 - .55 * (1 - v), .04, .05), .013, .022)
    im = shade(im)
    d = ImageDraw.Draw(im)
    d.rectangle([0, (2 - .47) * k, 5 * k, 2 * k], fill=SILL)                       # the dark trim low down
    for x in (.92, 3.72):                           # and round each wheel, with the dark gap of the arch inside it
        d.ellipse([(x - .50) * k, (2 - .378 - .50) * k, (x + .50) * k, (2 - .378 + .50) * k], fill=SILL)
        d.ellipse([(x - .455) * k, (2 - .385 - .455) * k, (x + .455) * k, (2 - .385 + .455) * k], fill=GAP)
    lamp = dict(seal=.010, corner=.014, low=LENS_LOW, high=LENS_HIGH, edge=RIM)
    lift = lambda u, v: ((2 - v) - 1.00) / .16; shine = lambda u, v: .9 * band((2 - v) - 1.12, .004, .010)
    glass(im, up([(-.2, 1.00), (.10, 1.00), (.16, 1.03), (.20, 1.16), (-.2, 1.16)]), k, lift, shine, **lamp)
    im.resize((2000, 800), Image.LANCZOS).save(folder + "/side_suv.png")
    k = 1600; im = shade(Image.new("RGB", (2 * k, 2 * k), PAINT)); d = ImageDraw.Draw(im)
    d.rectangle([0, (2 - .54) * k, 2 * k, 2 * k], fill=SILL)
    d.line([((y + 1) * k, (2 - .62) * k) for y in (-.80, .80)], fill=JOINT, width=14)          # the bumper's top
    glass(im, [(1 + y, 2 - z) for y, z in [(-.64, 1.20), (.64, 1.20), (.58, 1.52), (-.58, 1.52)]], k, lambda u, v: ((2 - v) - 1.2) / .32,
          lambda u, v: band((u - 1) - .15 + .8 * ((2 - v) - 1.36), .07, .06) + .6 * band((u - 1) + .30 + .8 * ((2 - v) - 1.36), .03, .05), .018, .035)
    for s in (1, -1):
        glass(im, [(1 + s * y, 2 - z) for y, z in [(1.2, 1.00), (.60, 1.00), (.56, 1.06), (.60, 1.16), (1.2, 1.16)]], k, lift, shine, **lamp)
    im.resize((1600, 1600), Image.LANCZOS).save(folder + "/rear_suv.png")
    Image.new("RGB", (5 * 800, 2 * 800), PAINT).save(folder + "/top_suv.png")
