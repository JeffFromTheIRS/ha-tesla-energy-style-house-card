"""Turns the battery renders into SVG for the house scene: the unit's picture, its shadows, and its wire's route."""
import base64, io, json, math, os
from PIL import Image

KEYS = ["battery", "powerwall_2", "ocean_pro", "apower_2", "iq_battery_10c", "solix_x1", "nexis", "iq_battery_5p", "sigenstor"]


PXM = 115             # picture pixels per scene metre: about 1.5 times what a 1530 px wide card shows


def unit(e, d, key, quality=76):
    """e: energy_scene5; d: the renders' folder. -> (svg, wire path, the same path reversed, picture bytes)"""
    meta = json.load(open(os.path.join(d, key + ".json")))
    want = e.cam_persp("wc")
    assert all(abs(a - b) < 2e-4 for a, b in zip(meta["cam"], want)) and abs(meta["scale"] - e.PW_K) < 1e-9, "re-render for this camera"
    im = Image.open(os.path.join(d, key + ".png")).convert("RGBA")
    box = im.getchannel("A").getbbox()
    im = im.crop(box)
    K, S = meta["K"], e.S
    buf = io.BytesIO()
    im.resize((round(im.width * PXM / K), round(im.height * PXM / K)), Image.LANCZOS).save(buf, "WEBP", quality=quality, alpha_quality=70, method=6)
    x, y = e.OX + (meta["umin"] + box[0] / K) * S, e.OY - (meta["vmax"] - box[1] / K) * S
    w, h = im.width / K * S, im.height / K * S
    k, (sw, sd, sh) = meta["scale"], meta["size"]
    x0, x1 = meta["xc"] + k * (min(meta["xs"]) - sw / 2), meta["xc"] + k * (max(meta["xs"]) + sw / 2)
    y0, z1 = -k * sd, k * sh
    svg = (
        e.poly([(x0 - 0.25 * k, y0 - 0.3 * k, 0), (x1 + 0.15 * k, y0 - 0.3 * k, 0), (x1 + 0.15 * k, 0, 0), (x0 - 0.25 * k, 0, 0)], "#000000",
               'opacity=".6" filter="url(#eh-soft2)"')
        + e.poly([(x1 - 0.05, 0, 0), (x1 + 0.32 * k, 0, 0), (x1 + 0.32 * k, 0, z1 - 0.2 * k), (x1 - 0.05, 0, z1 - 0.02)], "#000000",
                 'opacity=".5" filter="url(#eh-soft2)"')
        + '<image href="data:image/webp;base64,%s" x="%.1f" y="%.1f" width="%.1f" height="%.1f" preserveAspectRatio="none"/>'
        % (base64.b64encode(buf.getvalue()).decode(), x, y, w, h))
    # the wire meets the unit's side at the gateway's height, or drops into its top when the unit is lower than that
    end = [(x1 - 0.15, 0, e.MZC)] if z1 > e.MZC + 0.1 else [(meta["xc"], 0, z1 - 0.1), (meta["xc"], 0, e.MZC)]
    far = (e.MX - e.MW, 0, e.MZC)
    return svg, e.line(end + [far]), e.line([far] + end[::-1]), len(buf.getvalue())


def street_unit(e, d, key, meter_y, quality=66):
    """The same unit against the wall that faces the street, for the house whose battery hangs there. The gateway is to its
    left, centred on meter_y. -> (svg, wire path, the same path reversed)"""
    meta = json.load(open(os.path.join(d, key + ".json")))
    assert all(abs(a - b) < 2e-4 for a, b in zip(meta["cam"], e.cam_persp("wc"))) and abs(meta["scale"] - e.PW_K) < 1e-9, "re-render for this camera"
    im = Image.open(os.path.join(d, key + ".png")).convert("RGBA")
    box = im.getchannel("A").getbbox()
    im = im.crop(box)
    a = im.getchannel("A")
    im = im.convert("RGB").point([min(255, round(v * 1.22)) for v in range(256)] * 3)      # this wall gets more light than the side wall
    im.putalpha(a)
    K, S = meta["K"], e.S
    buf = io.BytesIO()          # that house is drawn at 0.8, so its pictures are smaller too
    im.resize((round(im.width * 0.8 * PXM / K), round(im.height * 0.8 * PXM / K)), Image.LANCZOS).save(buf, "WEBP", quality=quality, alpha_quality=70, method=6)
    x, y = e.OX + (meta["umin"] + box[0] / K) * S, e.OY - (meta["vmax"] - box[1] / K) * S
    k, (sw, sd, sh), yc = meta["scale"], meta["size"], meta["front"]
    half = k * (max(meta["xs"]) + sw / 2)
    d1, z1 = k * sd, k * sh
    svg = (
        e.poly([(-d1 - 0.3 * k, yc + half + 0.15 * k, 0), (-d1 - 0.3 * k, yc - half - 0.25 * k, 0), (0, yc - half - 0.25 * k, 0), (0, yc + half + 0.15 * k, 0)], "#000000",
               'opacity=".6" filter="url(#eh-soft2)"')
        + e.poly([(0, yc + half + 0.3 * k, 0), (0, yc + half - 0.05, 0), (0, yc + half - 0.05, z1), (0, yc + half + 0.3 * k, z1 - 0.2 * k)], "#000000",
                 'opacity=".5" filter="url(#eh-soft2)"')
        + '<image href="data:image/webp;base64,%s" x="%.1f" y="%.1f" width="%.1f" height="%.1f" preserveAspectRatio="none"/>'
        % (base64.b64encode(buf.getvalue()).decode(), x, y, im.width / K * S, im.height / K * S))
    end = [(0, yc + half - 0.15, e.MZC)] if z1 > e.MZC + 0.1 else [(0, yc, z1 - 0.1), (0, yc, e.MZC)]
    far = (0, meter_y - e.MW, e.MZC)
    return svg, e.line(end + [far]), e.line([far] + end[::-1])


def icon(e, d):
    """The plain unit's battery icon, lying on its front: a grey outline that fills up with the charge level.
    -> JavaScript for a function of the level (percent, NaN when there is none: then the whole icon is grey)."""
    meta = json.load(open(os.path.join(d, "battery.json")))
    k, h = meta["scale"], meta["size"][2]
    out_, zc = k * meta["size"][1] + 0.002, k * h * 0.62
    at = (lambda u, v: (-out_, meta["front"] - k * u, zc + k * v)) if meta.get("front") is not None else (lambda u, v: (meta["xc"] + k * u, -out_, zc + k * v))

    def box(x0, x1, z0, z1, r):
        """A rounded rectangle on the front; sizes in real metres about the icon's middle."""
        out = []
        for cx, cz, a0 in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
            for i in range(5):
                a = math.radians(a0 + i * 22.5)
                out.append(at(cx + r * math.cos(a), cz + r * math.sin(a)))
        return out

    W, H, T = 0.092, 0.145, 0.026                      # half width, half height, wall thickness
    ix, iz = W - T - 0.012, H - T - 0.012              # the fill, a small gap inside the wall
    hole = e.pts(box(-W + T, W - T, -H + T, H - T, 0.016)[::-1])
    path = lambda q: "M" + q.replace(" ", " L") + " Z"
    grey = "#82868c"
    shell = '<path d="%s %s" fill="%s" fill-rule="evenodd"/>' % (path(e.pts(box(-W, W, -H, H, 0.034))), path(hole), grey)
    cap = e.poly(box(-0.042, 0.042, H + 0.006, H + 0.034, 0.010), grey)
    # the fill's corners: its top edge slides between the bottom and the top with the level
    (bl, br), (tl, tr) = [[e.P(*at(s * ix, z)) for s in (-1, 1)] for z in (-iz, iz)]
    return ("(level) => { const f = isNaN(level) ? 1 : Math.max(0.06, Math.min(1, level / 100)); const at = (a, b) => (a + (b - a) * f).toFixed(1); "
            "return `%s%s<polygon points=\"%s,%s %s,%s ${at(%s, %s)},${at(%s, %s)} ${at(%s, %s)},${at(%s, %s)}\" fill=\"${isNaN(level) ? '%s' : '#00c777'}\"/>`; }"
            % (cap, shell, bl[0], bl[1], br[0], br[1], br[0], tr[0], br[1], tr[1], bl[0], tl[0], bl[1], tl[1], grey))
