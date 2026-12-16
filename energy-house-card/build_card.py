"""Builds the Energy House card from the Energy page's drawing code (../energy-page-source).

python build_card.py <page source folder> <outdir>     writes art.js, units.js, houses.js, draw.js, card.js: one dashboard resource each
The drawing stays in energy_scene5 / energy_merged / energy_flow_stops; here its fixed sensor names become the card's
config keys, its pictures move to art.js, its house makes room for the others in houses.py (houses.js), and the rest is checked to hold no sensor name of this home.
"""
import json, os, re, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
sys.path.insert(0, SRC)
sys.path.insert(0, os.path.join(HERE, "batteries"))
import place
import houses as H
import pack_houses
import energy_scene5 as e, energy_merged as m, energy_flow_stops as f, energy_status as st

VERSION = "0.25.6"         # card.js
DRAW_VERSION = "0.14.0"    # draw.js, raised only when it changes
ART_VERSION = "0.17.0"      # art.js, the same
UNITS_VERSION = "0.8.1"    # units.js, the same
HOUSES_VERSION = "0.25.5"   # houses.js, the same
# The sensor names written into the drawing code, and the config key each one becomes. They belong to one home, so they
# are kept in my-names.json beside this file, which Git ignores:
#   {"sensors": {"sensor.my_home_meter": "home_meter", ...}, "car_label": "MY CAR", "never": ["words that must not be left"]}
# The keys: home_meter, car_power, car_plugged_in, car_cable, car_location, car_battery, car_range, car_charge_limit,
# month_energy, bill_cost, bill_forecast.
MINE = os.path.join(HERE, "my-names.json")
if not os.path.exists(MINE):
    sys.exit("my-names.json is missing: see the note above MINE in build_card.py")
MINE = json.load(open(MINE, encoding="utf-8"))
IDS = {**MINE["sensors"], "sun.sun": "sun", "weather.forecast_home": "weather"}


def once(t, a, b, n=1):
    assert t.count(a) == n, (t.count(a), a[:90])
    return t.replace(a, b)


def keyed(t):
    """Sensor names become config keys; the searches by name are replaced by the chosen sensors."""
    for a, b in IDS.items():
        t = t.replace("'%s'" % a, "'%s'" % b)
    a, b = "const fixed = '';", "const fixed = '%s';"
    assert t.count(a) == 2
    t = t.replace(a, b % "battery_level", 1).replace(a, b % "battery_power", 1)
    t = once(t, "const solarId = siteSensor('',", "const solarId = siteSensor('solar_power',")
    t = once(t, "const loadId = siteSensor('',", "const loadId = siteSensor('home_power',")
    t = once(t, "const gridW = useW - solarW - battS;", "const gridW = isNaN(watts('grid_power')) ? useW - solarW - battS : watts('grid_power');")
    t = t.replace("'%s'" % MINE["car_label"], "look.car")
    assert not re.search(r"'(?!sensor\.demo_moon_phase)(sensor|binary_sensor|number|device_tracker|update|input_text)\.[a-z0-9_]+'", t), "a fixed sensor name is left"
    assert not any(w in t for w in MINE["never"] + [a for a in MINE["sensors"]]), "a name from my-names.json is left"
    return t


scene, labels = m._scene, m._labels
panel = once(f.PANEL_JS, m.LINKS_HTML, "${look.links}")
# the battery goes by the product name chosen in the card
labels = once(labels, "'POWERWALL'", "look.batteryCaps")
panel = once(panel, "['Powerwall', fromBatt]", "[look.battery, fromBatt]")
panel = once(panel, "name: 'POWERWALL'", "name: look.batteryCaps")
panel = once(panel, '<div class="es-k">POWERWALL</div>', '<div class="es-k">${look.batteryCaps}</div>')
# the level bar at the foot: the card's settings hide it and choose its colors and animations
panel = once(panel, "const pwCol = isNaN(pwPct) ? '' : pwPct < %s ? '%s' : pwPct < %s ? '%s' : '%s';" % (m.PW_LOW, m.PW_RED, m.PW_MID, m.PW_YELLOW, m.PW_GREEN),
             "const pwCol = look.barColor(pwPct);")
panel = once(panel, '<i class="${pwDir}"', '<i class="${look.barMove(pwDir)}"')
panel = once(panel, "${pwPulse ? '' : pwNote}</span></div>", "${pwPulse ? '' : pwNote}</span>${look.reserve === null ? '' : `<span class=\"r\">Reserve ${look.reserve.toFixed(0)}%</span>`}</div>")
panel = once(panel, "--t:${dur(Math.abs(pwPowV)) || 2}s\"></i>`}</div>", "--t:${dur(Math.abs(pwPowV)) || 2}s\"></i>`}${look.reserve === null ? '' : `<b style=\"left:${look.reserve}%\"></b>`}</div>")
panel = once(panel, "${pwBlock}", "${look.bar ? pwBlock : ''}")
# the other battery products: each a render of the owner's 3D model, with its own wire (units.js). look.unit is the
# chosen one; without it the Powerwall 3 is drawn, as on the Energy page.
RENDERS = os.path.join(HERE, "batteries", "renders")
NAMES = {"battery": "battery", "powerwall_2": "powerwall 2", "ocean_pro": "ocean pro", "apower_2": "apower 2",
         "iq_battery_10c": "iq battery 10c", "solix_x1": "solix x1", "nexis": "solaredge nexis",
         "iq_battery_5p": "iq battery 5p", "sigenstor": "sigenstor"}
# The charger's cable in the card's own two shapes. Plugged in: a quarter round from the unit down to the floor, an even
# climb, level into the car. Stowed: one hanging loop that comes back up behind the unit.
import math
OLD = {k: getattr(e, k) for k in ("WC_CABLE", "WC_CABLE_D", "WC_STOW", "WC_STOW_D")}
arc = [math.radians(10 * i) for i in range(10)]
e.CABLE_APP_MM = ([(110 * (1 - math.cos(a)) ** 1.3, 20 + 340 * (1 - math.sin(a))) for a in arc]
                  + [(110 + 152 * t, 20 + 230 * t * t * (3 - 2 * t)) for t in [i / 11 for i in range(1, 12)]] + [(262 + 16 * i, 250) for i in range(1, 5)])
assert len(e.CABLE_APP_MM) == 25          # the floor and the handle are told by their place in this list (e.CABLE_FLOOR, e.CABLE_HANDLE)
e.CABLE_PORT = e.car_pt(-1.91 + 1.57 + 0.06, 2.56, 0.74)       # the left flank of the card's own car, hidden from here
run = e._cable_3d()
e.CABLE_3D = [(e.CABLE_TOP[0], e.CABLE_TOP[1], e.CABLE_TOP[2] + 0.5)] + run + [run[-1]]
e.WC_CABLE_D = e._spline(e.CABLE_3D, 1, len(e.CABLE_3D) - 2)
e.WC_CABLE = (OLD["WC_CABLE"].replace(OLD["WC_CABLE_D"], e.WC_CABLE_D))
paths = re.findall(r'<path d="([^"]+)"', OLD["WC_CABLE"])
assert len(paths) == 3 and paths[1] == OLD["WC_CABLE_D"]
for old, (i, j) in ((paths[0], e.CABLE_FLOOR), (paths[2], (e.CABLE_HANDLE, len(e.CABLE_3D) - 2))):
    e.WC_CABLE = once(e.WC_CABLE, old, e._spline(e.CABLE_3D, i, j))
loop = [(95 * (1 - math.cos(a)), -590 * math.sin(a) ** 0.85) for a in [math.pi * i / 22 for i in range(23)]] + [(186, 62), (158, 122), (100, 160)]
e.WC_STOW_D = e.line([e.wc_pt(-12 + x, -196 + y, 38) for x, y in loop])
e.WC_STOW = OLD["WC_STOW"].replace(OLD["WC_STOW_D"], e.WC_STOW_D)
for k, old in OLD.items():
    assert old not in (e.WC_CABLE, e.WC_STOW)
    scene = scene.replace(old, getattr(e, k))
assert not any(d in scene for d in paths + [OLD["WC_STOW_D"]])
HOUSES = H.build(e, place)
STREET = os.path.join(HERE, "batteries", "renders_front")
units = []
for key in place.KEYS:
    svg, out_, in_, _ = place.unit(e, RENDERS, key)
    assert "`" not in svg and "$" not in svg
    mark = lambda d: ", mark: " + place.icon(e, d) if key == "battery" else ""
    s2, o2, i2 = place.street_unit(e, STREET, key, HOUSES["modern"]["meter_y"])
    units.append("%s: { svg: %s, out: '%s', in: '%s'%s,\n street: { svg: %s, out: '%s', in: '%s'%s } }"
                 % (json.dumps(NAMES[key]), json.dumps(svg), out_, in_, mark(RENDERS), json.dumps(s2), o2, i2, mark(STREET)))
scene = once(scene, e.powerwall, "${look.unit ? look.unit.svg + (look.unit.mark ? look.unit.mark(pwSocV) : '') : `" + e.powerwall + "`}")
scene = once(scene, '<path class="pipe" d="%s"/>' % e.PATH_PW, '<path class="pipe" d="${wireOut}"/>')
scene = once(scene, "'%s'" % e.PATH_PW, "wireOut")
scene = once(scene, "'%s'" % e.PATH_PW_R, "wireIn")
scene = once(scene, "const pwPulse =", "const wireOut = look.unit ? look.unit.out : '%s', wireIn = look.unit ? look.unit.in : '%s';\nconst pwPulse =" % (e.PATH_PW, e.PATH_PW_R))

# The houses (houses.py): the Energy page's own house stays in the template. Where another house (look.house, hs) draws
# something else, the template asks it first.
def slot(a, b, n=1):
    global scene
    assert a and scene.count(a) == n, (scene.count(a), a[:120])
    scene = scene.replace(a, b)


wrap = lambda a, b: slot(a, "${hs ? %s : `%s`}" % (b, a))
code = lambda a, b: slot(a, "(hs ? %s : %s)" % (b, a))
pipe = lambda d: '<path class="pipe" d="%s"/>' % d
scene = "const hs = look.house;\nif (hs && hs.street && look.unit) look = { ...look, unit: look.unit.street };\n" + scene
for i in ("eh-refl", "eh-drive", "eh-walk", "eh-meter"):
    wrap(e.DEFS[e.DEFS.index('<linearGradient id="%s"' % i):].split("</linearGradient>")[0] + "</linearGradient>", "''")
wrap(re.search(r'<clipPath id="eh-pvc">.*?</clipPath>', scene).group(0), "''")
wrap(e.clipdef, "hs.defs")
wrap(e.ground, "hs.ground")
slot("${skyBack}", '${skyBack}<g transform="${hs ? hs.view : \'\'}">')
wrap(e.roof_slivers + "\n" + e.main_front_wall + e.arch_frame, "hs.back")
slot(e.arch_frame + "`}</g>", e.arch_frame + "`}</g>${hs ? hs.pv2 + (snowing && hs.pv2d ? `<path d=\"${hs.pv2d}\" fill=\"#eef3fa\" opacity=\".5\"/>` : '') : ''}")
wrap(e.arch_pane, "hs.panes2")
wrap(e.arch_mullions + "\n" + e.front_hip_roof + "\n" + e.garage_front, "hs.front")
slot("`" + e.interior + "` : `" + e.closed_door + "`", "hs ? hs.inside : `" + e.interior + "` : hs ? hs.closed : `" + e.closed_door + "`")
wrap(e.door_frame + "\n" + e.side_wall, "hs.frame + hs.side")
wrap(e.reflection, "hs.refl")
wrap(e.frames, "hs.frames")
wrap(e.panes, "hs.panes")
wrap(e.mullions, "hs.bars")
wrap(e.meter_shadow + pipe(e.PATH_GRID) + pipe(e.PATH_HOME), """hs.pipes + `<g transform="${hs.bat}">`""")
wrap(pipe(e.PATH_SOLAR), "''") if scene.count(pipe(e.PATH_SOLAR)) == 1 else slot(pipe("${wireOut}") + pipe(e.PATH_SOLAR), pipe("${wireOut}") + "${hs ? '' : `" + pipe(e.PATH_SOLAR) + "`}")
slot(" : `" + e.powerwall + "`}", " : hs && hs.pw3 ? hs.pw3(pwLit / %s, pwPulse) : `" % e.PW_STRIP_FULL + e.powerwall + "`}${hs ? '</g>' : ''}")
slot("look.unit.out : ", "look.unit.out : hs && hs.pwOut || ")
slot("look.unit.in : ", "look.unit.in : hs && hs.pwIn || ")
code("'%s'" % e.PATH_GRID, "hs.grid[0]")
code("'%s'" % e.PATH_GRID_R, "hs.grid[1]")
code("['%s', '%s'][i]" % (e.PATH_HOME2, e.PATH_HOME3), "hs.home[i + 1]")
code("['%s', '%s', '%s'][i]" % (e.PATH_HOME, e.PATH_HOME2, e.PATH_HOME3), "hs.home[i]")
code("'%s'" % e.PATH_SOLAR_R, "hs.solar")
wrap(e.meter, "hs.meter")
wrap(e.near_roof_base, "hs.roof")
wrap(e.near_roof_pv, "hs.pv")
wrap(e.SKY_PV_BAND, "hs.band")
for i in (0, 1):
    slot("(st_ * %.1f)" % e.SKY_PV_E[i], "(st_ * (hs ? hs.slide[%d] : %.1f))" % (i, e.SKY_PV_E[i]))
slot('<polygon points="%s" fill="#eef3fa"' % e.SKY_PV, '${hs ? `<path d="${hs.pvd}"` : `<polygon points="%s"`} fill="#eef3fa"' % e.SKY_PV)
# the Wall Connector hangs on the far wall of the bay, wherever that is in this house
inner, hang = '<g clip-path="url(#eh-door)">', '<g transform="${hs ? hs.wc : \'\'}">'
led = '<path d="%s" fill="none" stroke="${led}" stroke-width="1.5" stroke-linecap="round" clip-path="url(#eh-door)"/>' % e.WC_LED
assert e.wc_body.startswith(inner) and e.WC_STOW.startswith(inner)
slot(e.wc_body + led, inner + hang + e.wc_body[len(inner):] + led.replace(' clip-path="url(#eh-door)"', "${hs ? '' : ' clip-path=\"url(#eh-door)\"'}") + "</g>")
slot(inner + hang + e.wc_body[len(inner):], inner + hang + e.wc_body[len(inner):] + "</g>" + hang)
slot(e.WC_STOW, inner + hang + e.WC_STOW[len(inner):] + "</g>")
wrap(e.WC_CABLE, "hs.cable")
code("'%s'" % e.WC_CABLE_D, "hs.cableD")
# the labels' lines, then the labels
a_, b_ = scene.index('<g stroke="#858585" stroke-opacity=".8"'), scene.rindex("</svg>`;")
assert scene[a_:b_].count("<path") == 5 and scene[:a_].endswith("${skyFront}")
lines = scene[a_:b_].rstrip()
wrap(lines, """`<g stroke="#858585" stroke-opacity=".8" stroke-width="1.5">${Object.keys(hs.at).map((k) => ({ ev: here, solar: solarId, batt: pwSocId }[k] ?? true) ? `<path d="M${hs.at[k][0]} ${hs.at[k][1]} V${hs.at[k][2]}"/>` : '').join('')}</g>`""")
slot("${skyFront}${hs", "</g>${skyFront}${hs")
for k, x_, y_ in (("ev", e.EV_X, e.EV_TOP), ("home", e.HOME_X, e.HOME_TOP), ("solar", e.SOL_X, e.SOL_TOP), ("batt", e.PWL_X, e.GRID_BOTTOM - e.LBL_H)):
    labels = once(labels, "lbl(%s, %s," % (x_, y_), "lbl(...at('%s', %s, %s)," % (k, x_, y_))
labels = once(labels, "lbl(%s, %s - %s," % (e.GRID_X, e.GRID_BOTTOM, e.LBL_H), "lbl(...at('grid', %s, %s - %s)," % (e.GRID_X, e.GRID_BOTTOM, e.LBL_H))
labels = ("const hs = look.house, at = (k, x, y) => hs ? [hs.at[k][0], hs.at[k][2] - (k === 'grid' || k === 'batt' ? %s : 0)] : [x, y];\n" % e.LBL_H) + labels
# the Custom house (custom_house.js) is a picture: the car is a dot on it
slot('${here ? `<polygon points="', "${hs && hs.bare ? here ? hs.car(plugged, flowMix(hs.carD, evParts), led, !ghost && look.carPic) : '' : here ? `<polygon points=\"")
# The card's own pictures (assets/make_assets.py) in place of the Energy page's
import base64
ASSETS = os.path.join(HERE, "assets", "")
PACK = json.load(open(ASSETS + "pack.json"))
uri = lambda name: "data:image/webp;base64," + base64.b64encode(open(ASSETS + name + ".webp", "rb").read()).decode()
placed = lambda name: 'href="%s" x="%s" y="%s" width="%s" height="%s"' % (uri(name), *PACK[name]["rect"])
tag = lambda svg: re.search(r'href="data:[^"]+" x="[^"]+" y="[^"]+" width="[^"]+" height="[^"]+"', svg).group(0)
slot(tag(e.wc_body), placed("charger"))
slot(tag(e.ghost_in), placed("car"))
slot(e.ghost_out, '<g clip-path="url(#eh-front)">%s</g>' % e.ghost_out.replace(tag(e.ghost_out), placed("car")))
for k, name in (("sun", "sun"), ("moon", "moon"), ("c1", "cloud1"), ("c2", "cloud2"), ("c3", "cloud3")):
    slot(e._sky[k]["href"], uri(name))
# The car is the generic one, or the user's own picture: clipped to the garage door, and free in front of it.
# The Energy page's Model 3 is not drawn here, and its pictures are not in art.js.
own_car = re.search(r"\$\{ghost \? `(.*?)` : `.*?' : ''\}`\}", scene, re.S)
slot(own_car.group(0), "<clipPath id=\"eh-front\"><path d=\"M238 433L411 493V600H238Z\"/></clipPath>${ghost || !look.carPic ? `%s` : `${['door', 'front'].map((k) => `<g clip-path=\"url(#eh-${k})\">${look.carPic(271.5, 486.4)}</g>`).join('')}`}" % own_car.group(1))
art = []


def picture(x):
    if x.group(0) not in art:
        art.append(x.group(0))
    return "@@ART%d@@" % art.index(x.group(0))


scene = re.sub(r"data:[a-z]+/[a-z0-9+.-]+;base64,[A-Za-z0-9+/=]+", picture, scene)
assert len(art) == 7 and all(x in {uri(n) for n in PACK} for x in art), "a picture that is not the card's own"
assert "data:" not in scene + labels + panel
# The house's wires: each pulse's glow trails half as far again behind its head as on the Energy page (the same fade,
# stretched). The status column keeps the Energy page's pulse.
TRAIL = 1.5
pulse = re.search(r"const PULSE = (\[\[.*?\]\]);", scene, re.S)
layers = json.loads(pulse.group(1))
assert scene.count("const PULSE =") == 1 and len(layers) == 23 and all(l + h < 90 for l, h, _ in layers)
scene = once(scene, pulse.group(0), "const PULSE = %s;" % json.dumps([[round(l * TRAIL, 3) if h == 0 else l, h, a] for l, h, a in layers]))
houses = {k: h for k, h in HOUSES.items() if k != "current"}
parts = "// Energy House card %s: "
done = "window.dispatchEvent(new Event('energy-house-part'));\n"
own = open(os.path.join(HERE, "custom_house.js"), encoding="utf-8").read() + "window.__energyHouse.houses.custom = custom;\n"
js = {
    "art.js": parts % ART_VERSION + "the pictures\n(window.__energyHouse = window.__energyHouse || {}).art = " + json.dumps(art, indent=0) + ";\n" + done,
    "units.js": parts % UNITS_VERSION + "the batteries\n(window.__energyHouse = window.__energyHouse || {}).units = {\n" + ",\n".join(units) + "};\n" + done,
    "houses.js": parts % HOUSES_VERSION + "the houses\n" + pack_houses.pack(houses, H.GRADS, [e.CABLE_FLOOR[0] - 1, e.CABLE_FLOOR[1] - 1, e.CABLE_HANDLE - 1]) + own + done,
    "draw.js": parts % DRAW_VERSION + "the drawing\n(window.__energyHouse = window.__energyHouse || {}).draw = {\n"
               + ",\n".join("%s: (states, look) => {%s}" % (k, keyed(v)) for k, v in (("scene", scene), ("labels", labels), ("panel", panel))) + "};\n" + done,
}
rules = lambda sel, rs: sel + " { " + "; ".join("%s: %s" % kv for r in rs for kv in r.items()) + "; }\n"
S = m.STYLES
# button-card's own base styles, as far as they matter here, then the card's
css = (":host { display: block; }\n"
       "ha-card { display: flex; flex-direction: column; justify-content: center; text-align: center; position: relative; box-sizing: border-box; line-height: normal;"
       " font-family: var(--ha-font-family-body, Roboto, 'Helvetica Neue', Arial, sans-serif); }\n"
       "#container { display: grid; width: 100%; height: 100%; text-align: center; align-items: center; }\n"
       "#scene, #panel { text-overflow: ellipsis; white-space: nowrap; }\n.eh-pic { line-height: 0; }\n"
       + rules("ha-card", S["card"]) + rules("#container", S["grid"])
       + rules("#scene", [{"grid-area": "scene"}] + S["custom_fields"]["scene"]) + rules("#panel", [{"grid-area": "panel"}] + S["custom_fields"]["panel"])
       + f.CSS.replace(".eh-stack > svg {", ".eh-pic > svg {"))
assert "`" not in css and "${" not in css and "\\" not in css and "`" not in st.CHEVRON
card = open(os.path.join(HERE, "card.js"), encoding="utf-8").read()
js["card.js"] = once(once(once(card, "__CSS__", css), "__VERSION__", VERSION), "__CHEVRON__", st.CHEVRON)
os.makedirs(OUT, exist_ok=True)
for name, t in js.items():
    open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n").write(t)
    print(name, len(t.encode("utf-8")), "bytes")
    assert len(t.encode("utf-8")) < 128 * 1024, name + " is over the limit for one stored resource"
