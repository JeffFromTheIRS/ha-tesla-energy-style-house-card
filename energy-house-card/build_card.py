"""Builds the Energy House card from the Energy page's drawing code (../energy-page-source).

python build_card.py <page source folder> <outdir> [<folder for the one file>]
writes art.js, units.js, houses.js, draw.js, card.js, small enough to be stored in Home Assistant as one dashboard resource each,
and, with a third folder, the same five joined in ha-tesla-energy-style-house-card.js: the file people install (../dist).
The drawing stays in energy_scene5 / energy_merged / energy_flow_stops; here its fixed sensor names become the card's
config keys, its pictures move to art.js, its house makes room for the others in houses.py (houses.js), and the rest is checked to hold no sensor name of this home.

The page source folder (the author's own Energy page, with pictures that cannot be published) and my-names.json are private: they are
not in the public project, so this script only runs for its author. The finished card is dist/ha-tesla-energy-style-house-card.js.
"""
import json, os, re, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
if not os.path.exists(os.path.join(SRC, "energy_scene5.py")):
    sys.exit("The Energy page's source is not in " + SRC + ". It is private and not part of the public project: the finished card is in dist/.")
sys.path.insert(0, SRC)
sys.path.insert(0, os.path.join(HERE, "batteries"))
import place
import houses as H
import pack_houses
import energy_scene5 as e, energy_merged as m, energy_flow_stops as f, energy_status as st

VERSION = "0.59.2"         # card.js
DRAW_VERSION = "0.59.1"    # draw.js, raised only when it changes
ART_VERSION = "0.19.0"      # art.js, the same
UNITS_VERSION = "0.9.3"    # units.js, the same
HOUSES_VERSION = "0.59.0"   # houses.js, the same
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
    t = once(t, "const solarId = siteSensor('',", "const solarId = look.noSolar === true ? '' : siteSensor('solar_power',")   # no solar, no battery: not looked for
    t = once(t, "const pwSocId = (() => {", "const pwSocId = look.noBattery === true ? '' : (() => {")
    t = once(t, "const loadId = siteSensor('',", "const loadId = siteSensor('home_power',")
    # (0.42) while the grid is down (Grid Status) its power counts as nothing: see below. (0.54) Where it is not known
    # (look.noGrid; look.noHome is the same for what the home uses) nothing is worked out from the others, which would make one up
    t = once(t, "const gridW = useW - solarW - battS;", "const gridW = look.gridDown || look.noGrid ? 0 : isNaN(watts('grid_power')) ? useW - solarW - battS : watts('grid_power');")
    t = t.replace("'%s'" % MINE["car_label"], "look.car")
    # (the moon's phase is worked out from the date; the page's own test sensor for it is not the card's)
    t = t.replace("states['sensor.demo_moon_phase'] ? num('sensor.demo_moon_phase') : ", "")
    assert not re.search(r"'(sensor|binary_sensor|number|device_tracker|update|input_text|weather|sun)\.[a-z0-9_]+'", t), "a fixed sensor name is left"
    assert not any(w in t for w in MINE["never"] + [a for a in MINE["sensors"]]), "a name from my-names.json is left"
    return t


scene, labels = m._scene, m._labels
# (0.57) where the sun passes north of the home (look.north) it is followed by way of the north, so that it still crosses the sky
scene = once(scene, "const az = isNaN(az0) ? 180 : Math.round(az0);", "const az = isNaN(az0) ? 180 : look.north ? (540 - Math.round(az0)) % 360 : Math.round(az0);")
# the buttons, and the box round the column, are the card's own (card.js): they stay while the figures are written again
panel = once(f.PANEL_JS, m.LINKS_HTML + "\n</div>`;", "`;")
panel = once(panel, 'return `<div class="es">\n', "return `\n")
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
# (0.54) bills in their sensor's currency
panel = once(panel, "(isNaN(val(id)) ? '' : '$' + Math.round(val(id)))", "look.money(id)")
# and the car's range in its sensor's unit
panel = once(panel, "Math.round(miles) + ' mi'", "Math.round(miles) + ' ' + look.range")
# the other battery products: each a render of the owner's 3D model, with its own wire (units.js). look.unit is the
# chosen one; without it the Powerwall 3 is drawn, as on the Energy page.
RENDERS = os.path.join(HERE, "batteries", "renders")
NAMES = {"battery": "battery", "powerwall_2": "powerwall 2", "ocean_pro": "ocean pro", "apower_2": "apower 2",
         "iq_battery_10c": "iq battery 10c", "solix_x1": "solix x1", "nexis": "solaredge nexis",
         "iq_battery_5p": "iq battery 5p", "sigenstor": "sigenstor"}
# The charger's cable in the card's own two shapes, drawn round and as wide as on the Custom house (houses.js, cord). Plugged in: a quarter round from the unit down to the floor, an even
# climb, level into the car. Stowed: one hanging loop that comes back up into its handle, in the holster at the unit's side.
import math
PACK = json.load(open(os.path.join(HERE, "assets", "pack.json")))


def hung(cord, low=418.6):
    """the cable hung up: from under the charger (x 252.8) down into one loop and up into its handle, which hangs in the charger's side"""
    (x0, y0), (x1, y1) = (252.8, 366.2), cord; m, h = (x0 + x1) / 2, (x1 - x0) * 0.3
    return "M%.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f" % (x0, y0, x0, low - 8, m - h, low, m, low, m + h, low, x1, low - 8, x1, y1)


inner_ = '<g clip-path="url(#eh-door)">'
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
# (the hip roof house draws this one from here; the others' are made the same way in houses.js, cord)
shade, flat, grip = re.findall(r"<path [^>]*/>", e.WC_CABLE)
x0, y0, *_, x1, y1 = map(float, re.findall(r"[-.0-9]+", re.search(r' d="([^"]+)"', shade)[1]))
e.WC_CABLE = ('<g filter="url(#eh-soft3)"><path d="M%.0f %.0fL%.0f %.0f" fill="none"/>' % (x0 - 12, y0 - 12, x1 + 12, y1) + once(once(shade, ' filter="url(#eh-soft3)"', ""), 'stroke-width="6.1"', 'stroke-width="5.5"')
              + "</g>${window.__energyHouse.cord('" + e.WC_CABLE_D + "', 1)}" + once(grip, 'stroke-width="5.4"', 'stroke-width="4.8"'))
e.WC_STOW_D = hung(PACK["charger_docked"]["cord"])
shade, cord_ = re.findall(r"<path [^>]*/>", OLD["WC_STOW"].replace(OLD["WC_STOW_D"], e.WC_STOW_D))
shade = once(shade, ' filter="url(#eh-soft3)"', "")
# the line that is not drawn keeps the narrow loop's shadow whole (its filter reaches as far as the shape is wide)
e.WC_STOW = inner_ + '<g filter="url(#eh-soft3)"><path d="M238 366H280" fill="none"/>' + once(shade, 'stroke-width="5.6"', 'stroke-width="5"') + "</g>${window.__energyHouse.cord('" + e.WC_STOW_D + "', 1)}</g>"
scene = once(scene, "evParts, %s)" % e.WC_CABLE_W, "evParts, 3)")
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
# (0.47) the charger's light: a thin line down its glass, bright at its top with a glow round it, and fading toward its foot
(lx, ly), (mx, my), (nx, ny) = PACK["charger"]["light"]
bx, by = 2 * mx - (lx + nx) / 2, 2 * my - (ly + ny) / 2          # the curve through the three
def down(t):
    """the light's line from its top, so far down"""
    return "M%.2f %.1fQ%.2f %.1f %.2f %.1f" % (lx, ly, lx + (bx - lx) * t, ly + (by - ly) * t, *((1 - t) ** 2 * a + 2 * t * (1 - t) * b_ + t * t * c for a, b_, c in ((lx, bx, nx), (ly, by, ny))))


LIGHT = "".join('<path d="%s" stroke-width="%s"%s/>' % (down(t), w_, o and ' stroke-opacity="%s"' % o) for t, w_, o in ((0.65, "2.6", ".2"), (1, "1.1", ".45"), (0.8, "1.15", ".5"), (0.55, "1.2", ""))) + "</g>"
LIT = '<g class="wc-led" fill="none" stroke="${led}" stroke-linecap="round"'
slot(e.wc_body + led, inner + hang + e.wc_body[len(inner):] + LIT + ">" + LIGHT + "</g>")
scene = once(scene, "'#3e8cff' : '#c9ccd1';", "'#3e8cff' : 'none';")      # unlit: the picture's own dark line
slot(inner + hang + e.wc_body[len(inner):], inner + hang + e.wc_body[len(inner):] + "</g>" + hang)
slot(e.WC_STOW, inner + hang + e.WC_STOW[len(inner):] + "</g>")
wrap(e.WC_CABLE, "hs.cable")
slot("flowMix('%s'" % e.WC_CABLE_D, "flowMix((hs ? hs.cableD : '%s')" % e.WC_CABLE_D)
# the labels' lines, then the labels
a_, b_ = scene.index('<g stroke="#858585" stroke-opacity=".8"'), scene.rindex("</svg>`;")
assert scene[a_:b_].count("<path") == 5 and scene[:a_].endswith("${skyFront}")
lines = scene[a_:b_].rstrip()
wrap(lines, """`<g stroke="#858585" stroke-opacity=".8" stroke-width="1.5">${Object.keys(hs.at).map((k) => ({ ev: here, solar: solarId, batt: pwSocId || pwPowId }[k] ?? true) ? `<path d="M${hs.at[k][0]} ${hs.at[k][1]} V${hs.at[k][2]}"/>` : '').join('')}</g>`""")
slot("${skyFront}${hs", "</g>${skyFront}${hs")
for k, x_, y_ in (("ev", e.EV_X, e.EV_TOP), ("home", e.HOME_X, e.HOME_TOP), ("solar", e.SOL_X, e.SOL_TOP), ("batt", e.PWL_X, e.GRID_BOTTOM - e.LBL_H)):
    labels = once(labels, "lbl(%s, %s," % (x_, y_), "lbl(...at('%s', %s, %s)," % (k, x_, y_))
labels = once(labels, "lbl(%s, %s - %s," % (e.GRID_X, e.GRID_BOTTOM, e.LBL_H), "lbl(...at('grid', %s, %s - %s)," % (e.GRID_X, e.GRID_BOTTOM, e.LBL_H))
# (0.54) the battery's label shows with its power alone too, and so does its line (the drawn houses' above, the hip roof's here)
labels = once(labels, "${pwSocId ? lbl(...at('batt',", "${pwSocId || pwPowId ? lbl(...at('batt',")
scene = once(scene, "${pwSocId ? '<path", "${pwSocId || pwPowId ? '<path")
# (0.54) what is not known says so
labels = once(labels, "'HOME', kw(homeW)", "'HOME', look.noHome ? 'Unavailable' : kw(homeW)")
labels = once(labels, "'GRID', kw(Math.abs(gridW))", "'GRID', look.noGrid ? 'Unavailable' : kw(Math.abs(gridW))")
# a small arrow after the charge: up while charging, down while discharging (the car only charges)
# (0.41) the arrow after a charge: a small triangle, green going up (charging), red going down (discharging)
labels = once(labels, "const pwText = ", "const arw = (up) => `<tspan dx=\"3\" dy=\"-1.5\" font-size=\"62%\" fill=\"${up ? '#00E286' : '#ff453a'}\">${up ? '\u25b2' : '\u25bc'}</tspan>`;\nconst pwText = ")
labels = once(labels, "pwPulse ? pwKw + ' \u00b7 ' + pwPc :", "pwPulse ? pwKw + ' \u00b7 ' + pwPc + arw(battS < 0) :")
labels = once(labels, "kw(ev) + (ghost ? '' : pct)", "kw(ev) + (ghost || !pct ? '' : pct + arw(true))")
labels = ("const hs = look.house, at = (k, x, y) => hs ? [hs.at[k][3] ? [hs.at[k][0], 1] : hs.at[k][0], hs.at[k][2] - (k === 'grid' || k === 'batt' ? %s : 0)] : [x, y];\n" % e.LBL_H) + labels
# (0.40) a label's text can sit left of its line (Text Side, Custom houses: hs.at[k][3] is 1): lbl then takes [x, 1] for x
# and anchors the text's end there; a plain x draws as before
l0 = labels.index("const lbl = (x, top, name, value, on) => `"); l1 = labels.index("</text>`;", l0) + len("</text>`;")
LBL = labels[l0:l1]
G = re.search(r'x="\$\{x \+ (\d+)\}"', LBL).group(1)
LBL2 = LBL.replace("(x, top, name, value, on) => `", "(p, top, name, value, on) => ((x, a) => `", 1)
LBL2 = LBL2.replace('x="${x + %s}"' % G, 'x="${x + (a ? -%s : %s)}"${a ? \' text-anchor="end"\' : \'\'}' % (G, G))
assert LBL2.count('text-anchor') == 2 and LBL2.endswith("</text>`;")
labels = labels[:l0] + LBL2[:-1] + ")(...[].concat(p));" + labels[l1:]
# the Custom house (custom_house.js) is a picture: it draws the car, and the charger if asked for, itself
slot('${here ? `<polygon points="', "${hs && hs.bare ? hs.car(here, plugged, flowMix(hs.carD, evParts), led, !ghost && look.carPic, look.body) : here ? `<polygon points=\"")
# The card's own pictures (assets/make_assets.py) in place of the Energy page's
import base64
ASSETS = os.path.join(HERE, "assets", "")
uri = lambda name: "data:image/webp;base64," + base64.b64encode(open(ASSETS + name + ".webp", "rb").read()).decode()
placed = lambda name: 'href="%s" x="%s" y="%s" width="%s" height="%s"' % (uri(name), *PACK[name]["rect"])
tag = lambda svg: re.search(r'href="data:[^"]+" x="[^"]+" y="[^"]+" width="[^"]+" height="[^"]+"', svg).group(0)
# (0.47) a Wall Connector Gen 3, its handle in the holster until a car is plugged in
slot(tag(e.wc_body), placed("charger").replace('href="%s"' % uri("charger"), "href=\"${plugged ? '%s' : '%s'}\"" % (uri("charger"), uri("charger_docked"))))
slot(tag(e.ghost_in), placed("car"))
slot(e.ghost_out, '<g clip-path="url(#eh-front)">%s</g>' % e.ghost_out.replace(tag(e.ghost_out), placed("car")))
for k, name in (("sun", "sun"), ("moon", "moon"), ("c1", "cloud1"), ("c2", "cloud2"), ("c3", "cloud3")):
    slot(e._sky[k]["href"], uri(name))
# The car is the generic one, or the user's own picture: clipped to the garage door, and free in front of it.
# The Energy page's Model 3 is not drawn here, and its pictures are not in art.js.
own_car = re.search(r"\$\{ghost \? `(.*?)` : `.*?' : ''\}`\}", scene, re.S)
suv = own_car.group(1).replace(placed("car"), placed("car_suv"))
assert suv.count(placed("car_suv")) == 2
slot(own_car.group(0), "<clipPath id=\"eh-front\"><path d=\"${hs && hs.cut || 'M238 433L411 493V600H238Z'}\"/></clipPath>${ghost || !look.carPic ? look.body === 'suv' ? `" + suv + "` : `%s` : `${['door', 'front'].map((k) => `<g clip-path=\"url(#eh-${k})\">${look.carPic(271.5, 486.4)}</g>`).join('')}`}" % own_car.group(1))
art = []


def picture(x):
    if x.group(0) not in art:
        art.append(x.group(0))
    return "@@ART%d@@" % art.index(x.group(0))


scene = re.sub(r"data:[a-z]+/[a-z0-9+.-]+;base64,[A-Za-z0-9+/=]+", picture, scene)
# the SUV last, so that the pictures before it keep their places in art.js
if uri("car_suv") in art:
    i = art.index(uri("car_suv")); art.append(art.pop(i))
    scene = re.sub(r"@@ART(\d+)@@", lambda x: "@@ART%d@@" % (len(art) - 1 if int(x.group(1)) == i else int(x.group(1)) - (int(x.group(1)) > i)), scene)
# and after it the charger with its handle hung up, and both as it is on a wall facing left (the Custom house's)
for n in ("charger_docked", "charger_left", "charger_left_docked"):
    if uri(n) in art:
        i = art.index(uri(n)); art.append(art.pop(i))
        scene = re.sub(r"@@ART(\d+)@@", lambda x: "@@ART%d@@" % (len(art) - 1 if int(x.group(1)) == i else int(x.group(1)) - (int(x.group(1)) > i)), scene)
    else:
        art.append(uri(n))
assert len(art) == 11 and all(x in {uri(n) for n in PACK} for x in art), "a picture that is not the card's own"
assert "data:" not in scene + labels + panel
# The house's wires: each pulse's glow trails half as far again behind its head as on the Energy page (the same fade,
# stretched). The status column keeps the Energy page's pulse.
TRAIL = 1.5
pulse = re.search(r"const PULSE = (\[\[.*?\]\]);", scene, re.S)
layers = json.loads(pulse.group(1))
assert scene.count("const PULSE =") == 1 and len(layers) == 23 and all(l + h < 90 for l, h, _ in layers)
scene = once(scene, pulse.group(0), "const PULSE = %s;" % json.dumps([[round(l * TRAIL, 3) if h == 0 else l, h, a] for l, h, a in layers]))
# No solar, or no battery (look.solar / look.battery false): their sensors are not looked for, and the house is drawn
# without them: no panels, no conduits, no unit, no pulses.
scene = once(scene, "const hs = look.house;\n", "const hs = look.house, noSol = look.noSolar === true, noBat = look.noBattery === true;\n")
scene = once(scene, "${hs ? hs.pv : `", "${hs ? (noSol ? '' : hs.pv) : `")
scene = once(scene, "${hs ? hs.pv2 + (", "${hs && !noSol ? hs.pv2 + (")
scene = once(scene, "const pvFx = ", "const pvFx = !noSol && ")
# the wall conduit up to the panels is one of the house's pipes, the same path the solar pulses run on
# (the Custom house leaves its own out: another part's conduit may run where it would)
scene = once(scene, "${hs ? hs.pipes + `", "${hs ? (noSol && !hs.bare ? hs.pipes.replace(`<path class=\"pipe\" d=\"${hs.solar}\"/>`, '') : hs.pipes) + `")
scene = once(scene, "${flow((hs ? hs.solar :", "${noSol ? '' : flow((hs ? hs.solar :")
scene = once(scene, '<path class="pipe" d="${wireOut}"/>', "${noBat ? '' : `<path class=\"pipe\" d=\"${wireOut}\"/>`}")
scene = once(scene, "${battS >= 0 ? flow(wireOut", "${noBat ? '' : battS >= 0 ? flow(wireOut")
scene = once(scene, "${look.unit ? look.unit.svg", "${noBat ? '' : look.unit ? look.unit.svg")
# on the Custom house the battery is drawn as on the drawn houses, then moved onto the picture by the house (or left out);
# its conduit is the house's own
scene = once(scene, "${noBat ? '' : look.unit ? look.unit.svg", "${noBat ? '' : ((s_) => hs && hs.batAt ? hs.batAt(s_, look.unit && look.unit.out, '%s') : s_)(look.unit ? look.unit.svg" % e.PATH_PW)
scene = once(scene, e.powerwall + "`}${hs ? '</g>' : ''}", e.powerwall + "`)}${hs ? '</g>' : ''}")
scene = once(scene, "const wireOut = look.unit ?", "const wireOut = hs && hs.bare ? hs.pwOut : look.unit ?")
scene = once(scene, "wireIn = look.unit ?", "wireIn = hs && hs.bare ? hs.pwIn : look.unit ?")
# No Car keeps the charger on its wall with the cable stowed (it is drawn with the car otherwise); No Charger keeps the car
scene = once(scene, "noBat = look.noBattery === true;\n", "noBat = look.noBattery === true, noWc = look.noCharger === true, wcOnly = look.noCar === true && !noWc;\n")
SHADE = '<polygon points="345.6,509.2 409.8,494.0 288.9,452.0 225.3,466.4" fill="#000000" opacity=".55" filter="url(#eh-soft2)"/>'
scene = once(scene, ": here ? `" + SHADE + "${plugged ? `", ": here || wcOnly ? `${here ? '" + SHADE + "' : ''}${noWc ? '' : `${plugged ? `")
LED_END = LIGHT + "</g>"
scene = once(scene, LED_END + '<clipPath id="eh-front">', LED_END + '`}<clipPath id="eh-front">')
scene = once(scene, "</clipPath>${ghost || !look.carPic ?", "</clipPath>${!here ? '' : ghost || !look.carPic ?")
# with No Car the garage stands open, empty, so the charger is seen inside it rather than on the closed door
scene = once(scene, "${here ? hs ? hs.inside :", "${here || wcOnly ? hs ? hs.inside :")
# (0.42) Grid Status: while the grid is down (look.gridDown: 'outage' or 'off'; '' while it is connected) the grid line has
# no pulses and is broken by an X, as in Tesla's app: red for an outage, amber when off-grid by choice. Each house draws its
# X (hs.gridX, coloured through --gxt for the tops and --gxs for the sides) and its grid line broken under it (hs.pipesX);
# the Energy page's own house (hip_roof) gets the same from its scene points.
# (The drawing piece is close to Home Assistant's 128,000-byte cap for one resource, so the hip roof's X is written short:
# its tops once, passed to the same three layers the houses use.)
HIP_TOPS, HIP_SIDES, _, HIP_PIECES = H.grid_cross(e, [(e.MX, 0, e.MZ0), (e.MX, 0, 0), e.GRID_END])
HIP_PIPE = '<path class="pipe" d="%s"/>' % e.PATH_GRID
assert "'" not in HIP_TOPS + HIP_SIDES + HIP_PIECES and "`" not in HIP_TOPS + HIP_SIDES + HIP_PIECES
HIP_X = ("((t) => '<g style=\"fill:var(--gxt)\" opacity=\".5\" filter=\"url(#eh-soft2)\">' + t + '</g><g style=\"fill:var(--gxs)\">%s</g>"
         "<g style=\"fill:var(--gxt)\">' + t + '</g>')('%s')" % (HIP_SIDES, HIP_TOPS))
scene = once(scene, HIP_PIPE, "${look.gridDown ? '%s' : '%s'}" % (HIP_PIECES, HIP_PIPE))
scene = once(scene, "${hs ? (noSol && !hs.bare ? hs.pipes.replace(", "${hs ? (noSol && !hs.bare ? (look.gridDown && hs.pipesX || hs.pipes).replace(")
scene = once(scene, ", '') : hs.pipes) + `<g transform", ", '') : (look.gridDown && hs.pipesX || hs.pipes)) + `<g transform")
scene = once(scene, "${gridW >= 0 ? flow((hs ? hs.grid[0] :",
             "${look.gridDown ? `<g style=\"${look.gridDown === 'off' ? '--gxt:#ffb020;--gxs:#9c6400' : '--gxt:#ff453a;--gxs:#9e141b'}\">"
             "${hs ? hs.gridX : %s}</g>` : gridW >= 0 ? flow((hs ? hs.grid[0] :" % HIP_X)
# While the grid is down its power counts as nothing (keyed() does it: without a grid power sensor it is what the other
# readings leave over, which cannot be the grid's while it is cut off), the GRID label goes, as in Tesla's app, and the
# status column's headline says so: Grid Outage, or Off-Grid when it was by choice.
labels = once(labels, "${lbl(...at('grid', ", "${look.gridDown ? '' : lbl(...at('grid', ")
# and the GRID label's line with it (drawn with the house: the drawn houses' and Custom's from hs.at, the hip roof's fixed)
scene = once(scene, "batt: pwSocId || pwPowId }[k] ?? true)", "batt: pwSocId || pwPowId, grid: !look.gridDown }[k] ?? true)")
_GL = '<path d="M%s %s V%s"/>' % (e.GRID_X, 510.0, e.GRID_BOTTOM)
scene = once(scene, _GL, "${look.gridDown ? '' : '%s'}" % _GL)
# What the readings leave the car uncovered is put on the grid (its pulses on the car's cable in the grid's colour); while
# the grid is down it goes to the battery instead, or to the solar panels when there is no battery, or nowhere (part 3,
# which there is not) when there is neither.
scene = once(scene, "const evParts = take(lv(ev));", "const evRest = !look.gridDown ? 2 : !noBat ? 1 : noSol ? 3 : 0, evParts = take(lv(ev));")
scene = once(scene, "evParts[2].w += Math.max(0, lv(ev) - ", "(evParts[evRest] || {}).w += Math.max(0, lv(ev) - ")
# (0.56) Storm Watch (look.storm): said at the end of the status column's first line, where it moves nothing
panel = once(panel, '<div class="es-k">SYSTEM STATUS</div>', '<div class="es-k">SYSTEM STATUS${look.storm ? \'<span class="es-storm"><svg viewBox="0 0 11 14"><path d="M7 0L0 8H4.5L3.5 14L11 5.5H6.2Z"/></svg>Storm Watch Active</span>\' : \'\'}</div>')
panel = once(panel, "const headline = fedBy.length ?", "const headline = look.gridDown ? (look.gridDown === 'off' ? 'Off-Grid' : 'Grid Outage') : look.noHome || (look.noGrid && rest >= 50) ? 'Unavailable' : fedBy.length ?")
panel = once(panel, "grid: kw(Math.abs(gridW)), home: kw(homeW)", "grid: look.noGrid && !look.gridDown ? 'Unavailable' : kw(Math.abs(gridW)), home: look.noHome ? 'Unavailable' : kw(homeW)")
# (0.57) The headline names the grid for no more than it gives: the meters need not agree, nor change at the same moment.
# Where nothing listed gives what the home uses, the grid is named after all, unless power is going out to it.
panel = once(panel, ", fromGrid = Math.max(0, useW - fromSolar - fromBatt);", ", rest = useW - fromSolar - fromBatt;")
_i = panel.index("const fedBy = "); _j = panel.index("\n", panel.index("const headline = ")) + 1
_said = panel[_i:_j]
assert _said.count("\n") == 2
panel = panel[:_i] + panel[_j:]
_i = panel.index("\n", panel.index("const gridW = ")) + 1
panel = panel[:_i] + ("const fromGrid = Math.min(rest, Math.max(fromSolar, fromBatt) < 50 && gridW > -50 ? rest : Math.max(0, gridW));\n"
                      + once(_said, ": 'Idle';", ": gridW <= -50 ? 'Exporting to Grid' : 'Idle';")) + panel[_i:]
# a battery or solar without a reading says so where it is the only supplier listed, and exporting is said there too
panel = once(panel, "solar: solarW >= 50 ? 'Producing' :", "solar: isNaN(watts(solarId)) ? '' : solarW >= 50 ? 'Producing' :")
panel = once(panel, "battery: battS >= 50 ? 'Discharging' :", "battery: isNaN(pwPowV) ? '' : battS >= 50 ? 'Discharging' :")
panel = once(panel, "solar: kw(solarW), battery: kw(Math.abs(battS)),", "solar: isNaN(watts(solarId)) ? 'Unavailable' : kw(solarW), battery: isNaN(pwPowV) ? 'Unavailable' : kw(Math.abs(battS)),")
panel = once(panel, ": join([soFar && soFar + ' so far', forecast && forecast + ' forecast']),", ": join([gridW <= -50 && 'Exporting', soFar && soFar + ' so far', forecast && forecast + ' forecast']),")
# With nothing flowing, the idle supplier kept above the home is the battery (or else solar) while the grid is down, not the grid
panel = once(panel, "If none has, the grid alone stays, idle,", "If none has, the grid (while it is down: the battery, else solar) alone stays, idle,")
panel = once(panel, ": fitted.filter((s) => s.id === 'grid');", ": [fitted[fitted.length - (look.gridDown && fitted.length > 1 ? 2 : 1)]];")
# (Room in the drawing piece, which is close to Home Assistant's 128,000-byte cap for one resource: the house and its
# labels carry the status column's headline and what it is worked out from without using it, so those lines go there.)
def unused(t, start):
    i = t.index(start); j = t.index("\n", i) + 1
    assert t.count(start) == 1
    return t[:i] + t[j:]
for _start in ("const battW = ", "const fromSolar = ", "const fedBy = ", "const headline = "):
    scene, labels = unused(scene, _start), unused(labels, _start)
for _w in ("battW", "fromSolar", "fromBatt", "fromGrid", "fedBy", "headline"):
    assert not re.search(r"\b%s\b" % _w, scene + labels), _w

# A second car and a second charger (look.car2, look.charger2: only on the houses that have room, Compound's second bay
# and Custom). The car's own readings are car2_*. It is drawn by the same code as the first car, with its readings in place
# of the first's, in the second bay (hs.bay2 moves it there) and before the first car, which stands nearer.
def second_car(scene, labels, panel):
    """Applied to the parts with their sensors as config keys (after keyed)."""
    CAR2 = """const car2 = look.car2 === true, ch2 = look.charger2 === true;
    const ev2 = Math.max(0, num('car2_power'));
    const plugged2 = car2 && st('car2_plugged_in') === 'on';
    const here2 = car2 && (plugged2 || st('car2_location') === 'home');
    const charging2 = ev2 >= 50;
    const ghost2 = plugged2 && !(st('car2_cable') === 'on' && st('car2_location') === 'home');
    const wcOnly2 = ch2 && !car2, noWc2 = !ch2;
    """
    scene = once(scene, "const mine = plugged && st('car_cable') === 'on' && st('car_location') === 'home';\n",
                 "const mine = plugged && st('car_cable') === 'on' && st('car_location') === 'home';\n" + CAR2)
    scene = once(scene, "const homeW = Math.max(0, useW - ev);", "const homeW = Math.max(0, useW - ev - ev2);")
    scene = once(scene, "(evParts[evRest] || {}).w += Math.max(0, lv(ev) - evParts.reduce((s, q) => s + q.w, 0));\n",
                 "(evParts[evRest] || {}).w += Math.max(0, lv(ev) - evParts.reduce((s, q) => s + q.w, 0));\n"
                 "const evParts2 = take(lv(ev2));\n(evParts2[evRest] || {}).w += Math.max(0, lv(ev2) - evParts2.reduce((s, q) => s + q.w, 0));\n")
    scene = once(scene, "const led = charging ?", "const led2 = charging2 ? '#35d07f' : plugged2 ? '#3e8cff' : 'none';\nconst led = charging ?")
    c0 = scene.index("${hs && hs.bare ? hs.car("); c1 = scene.index("</g>${skyFront}")
    section = scene[c0:c1].rstrip()
    assert section.endswith("` : ''}") and section.count("hs.car(") == 1
    # the car's drawing is one function, so that it is written once (it stays where it was): hs, the car's readings and
    # look are its own for each car
    scene = (scene[:c0] + "${((carPart) => `${here2 || wcOnly2 || (hs && hs.bare && ch2) ? `<g transform=\"${hs && hs.bay2 || ''}\">${carPart(hs && { ...hs, car: hs.car2, carD: hs.carD2 }, here2, plugged2, "
             "ghost2, led2, evParts2, { ...look, carPic: look.carPic2, body: look.body2 }, wcOnly2, noWc2).replace(/eh-(door|front)/g, (m) => m + '2')}</g>` : ''}"
             "${carPart(hs, here, plugged, ghost, led, evParts, look, wcOnly, noWc)}`)((hs, here, plugged, ghost, led, evParts, look, wcOnly, noWc) => `"
             + section + "`)}" + scene[c0 + len(section):])
    scene = once(scene, "({ ev: here, solar: solarId,", "({ ev: here, ev2: here2, solar: solarId,")
    # (0.43) a Custom house's open garages, under its conduits and the meter as on the drawn houses, each with the charger
    # hung in it (one hung outside is drawn with its car)
    scene = once(scene, "${hs ? (noSol && !hs.bare ? (look.gridDown && hs.pipesX || hs.pipes).replace(",
                 "${hs && hs.bays ? hs.bays([here, !ghost && look.carPic, look.body, wcOnly, plugged, flowMix(hs.carD, evParts), led], "
                 "[here2, !ghost2 && look.carPic2, look.body2, wcOnly2, plugged2, flowMix(hs.carD2, evParts2), led2]) : ''}"
                 "${hs ? (noSol && !hs.bare ? (look.gridDown && hs.pipesX || hs.pipes).replace(")
    # the second bay stands open while its car is home, or for its charger alone
    scene = once(scene, "${hs ? hs.front :", "${hs ? (hs.closed2 && (here2 || wcOnly2) ? hs.front.replace(hs.closed2, hs.open2) : hs.front) :")
    # its label, made like the first car's; the HOME label leaves out what the second car takes too, as the status column does
    labels = once(labels, "const homeW = Math.max(0, useW - ev);", "const homeW = Math.max(0, useW - ev - Math.max(0, num('car2_power')));")
    labels = once(labels, "const pct = isNaN(soc) ? '' : ' \u00b7 ' + soc.toFixed(0) + '%';",
                  "const pct = isNaN(soc) ? '' : ' \u00b7 ' + soc.toFixed(0) + '%';\n"
                  "const ev2 = Math.max(0, num('car2_power')), plugged2 = look.car2 === true && st('car2_plugged_in') === 'on', here2 = look.car2 === true && !!(!hs || hs.at.ev2) && (plugged2 || st('car2_location') === 'home'), charging2 = ev2 >= 50;\n"
                  "const ghost2 = plugged2 && !(st('car2_cable') === 'on' && st('car2_location') === 'home');\n"
                  "const soc2 = parseFloat(st('car2_battery')), pct2 = isNaN(soc2) ? '' : ' \u00b7 ' + soc2.toFixed(0) + '%';")
    l0 = labels.index("${here ? lbl(...at('ev',")
    evl = labels[l0:labels.index("\n", l0)]
    assert evl.endswith(": ''}")
    labels = labels.replace(evl, evl + "\n  ${((here, plugged, charging, ghost, ev, soc, pct, look) => `" + evl.replace("at('ev',", "at('ev2',")
                            + "`)(here2, plugged2, charging2, ghost2, ev2, soc2, pct2, { ...look, car: look.car2Name })}", 1)
    # and its stop in the status column, under the first car's
    panel = once(panel, "limit ' + Math.round(limit) + '%']) };\n", "limit ' + Math.round(limit) + '%']) };\n"
                 "const ev2 = Math.max(0, num('car2_power')), plugged2 = st('car2_plugged_in') === 'on', charging2 = ev2 >= 50;\n"
                 "const ghost2 = plugged2 && !(st('car2_cable') === 'on' && st('car2_location') === 'home');\n"
                 "const soc2 = val('car2_battery'), pct2 = isNaN(soc2) ? '' : ' \u00b7 ' + soc2.toFixed(0) + '%', miles2 = val('car2_range'), limit2 = val('car2_charge_limit');\n"
                 "const car2 = ghost2\n  ? { name: 'ELECTRIC VEHICLE', value: kw(ev2), sub: charging2 ? 'Charging on the Wall Connector' : 'Plugged in to the Wall Connector' }\n"
                 "  : { name: look.car2Name, value: kw(ev2) + pct2,\n      sub: join([charging2 ? 'Charging' : 'Plugged in', isNaN(miles2) ? '' : Math.round(miles2) + ' ' + look.range2,\n"
                 "                 isNaN(limit2) ? '' : 'limit ' + Math.round(limit2) + '%']) };\n")
    panel = once(panel, "const homeW = Math.max(0, useW - ev);", "const homeW = Math.max(0, useW - ev - ev2);")
    panel = once(panel, "if (charging) below.push({ id: 'car', name: car.name, inj: -live(ev), bright: !ghost });",
                 "if (charging) below.push({ id: 'car', name: car.name, inj: -live(ev), bright: !ghost });\n"
                 "if (charging2) below.push({ id: 'car2', name: car2.name, inj: -live(ev2), bright: !ghost2 });")
    panel = once(panel, "for (const id of ['home', 'car', 'battery', 'grid'])", "for (const id of ['home', 'car', 'car2', 'battery', 'grid'])")
    panel = once(panel, "car: car.sub,", "car: car.sub, car2: car2.sub,")
    panel = once(panel, "car: car.value }", "car: car.value, car2: car2.value }")
    # the stops after the home, one under the other; the wire down to each carries what it and the ones under it take
    panel = once(panel, "const lastY = after.length ? yC : yH;", "const lastY = yH + 96 * after.length;")
    panel = once(panel, "+ after.map((s) => `<path class=\"pipe\" d=\"M${X} ${yH} V${yC}\"/>` + pulses(`path d=\"M${X} ${yH} V${yC}\"`, takes([s]))).join('')",
                 "+ after.map((s, i) => `<path class=\"pipe\" d=\"M${X} ${yH + 96 * i} V${yH + 96 * (i + 1)}\"/>` + pulses(`path d=\"M${X} ${yH + 96 * i} V${yH + 96 * (i + 1)}\"`, takes(after.slice(i)))).join('')")
    panel = once(panel, "const afterCells = after.map((s) => wrap(0, 100, dot(yC, lead(takes([s]))), s, yC - 15)).join('');",
                 "const afterCells = after.map((s, i) => wrap(0, 100, dot(yH + 96 * (i + 1), lead(takes([s]))), s, yH + 96 * (i + 1) - 15)).join('');")
    panel = once(panel, "149, yC = yH + 96;", "149;")
    return scene, labels, panel


def in_step(scene, labels, panel):
    """(0.55) The pulses on all the wires run in step. On the page each wire has a speed of its own, set by the power it
    carries, so the pulses on two wires side by side drift apart. Here they all have the speed for the power the whole home
    handles, and their places fit together at the meter: the pulses reach it together, and those on the wires out of it leave
    together at that moment. card.js keeps the house and the status column on one clock (_beat)."""
    PACE = "const pace = () => dur(Math.max(50, useW, ev + ev2, solarW + Math.max(0, battS) + Math.max(0, gridW)));\n"
    # a wire that runs to the meter: its pulses are placed from its end, so its length counts
    FAR = "const far = (d) => d.match(/-?[0-9.]+/g).reduce((s, v, i, a) => (i % 2 && i > 1 ? s + Math.hypot(v - a[i - 2], a[i - 1] - a[i - 3]) : s), 0);\n"
    scene = once(scene, "const flow = (d, w, src, sw) => { const t = dur(w);", PACE + FAR + "const flow = (d, w, src, sw, into) => { const t = w < 50 ? 0 : pace(), at = hs && hs.lead && hs.lead[d] || (into ? far(d) : 0);")
    # (0.55.1) on a Custom house the house says where (hs.lead, custom_house.js), for a conduit beside another one run by run
    scene = once(scene, "PULSE.map(([l, h, a]) => `<path d=\"${d}\" stroke-dasharray=\"${l + h} ${90 - l - h}\" style=\"--o:${l - 54}px;${ws}opacity:${a};animation-duration:${t}s\"/>`).join('')",
                 "(at.map ? at : [[d, at]]).map(([d, at]) => PULSE.map(([l, h, a]) => `<path d=\"${d}\" stroke-dasharray=\"${l + h} ${90 - l - h}\" style=\"--o:${(l - 54 - at).toFixed(2)}px;${ws}opacity:${a};animation-duration:${t}s\"/>`).join('')).join('')")
    scene = once(scene, "t = dur(on.reduce((s, q) => s + q.w, 0)); const ws", "t = on.length ? pace() : 0, at = hs && hs.lead && hs.lead[d] || 0; const ws")
    scene = once(scene, "--o:${(l - 54 + k * 90 / on.length)", "--o:${(l - 54 - at + k * 90 / on.length)")
    scene = once(scene, "wire, at the speed for the total it carries.", "wire.")
    scene = once(scene, "flow(wireOut, battS, 'battery')", "flow(wireOut, battS, 'battery', 0, 1)")
    scene = once(scene, "), gridW, 'grid')", "), gridW, 'grid', 0, 1)")
    scene = once(scene, "), solarW, 'solar')", "), solarW, 'solar', 0, 1)")
    # the status column's meter is the dot the suppliers' wires come down to, at 95 (y: where a wire starts, from there)
    panel = once(panel, "const pulses = (el, parts) => {", PACE + "const pulses = (el, parts, y = 0) => {")
    panel = once(panel, "dt = dur(on.reduce((s, q) => s + q.w, 0));", "dt = on.length ? pace() : 0;")
    panel = once(panel, "they share the wire's speed (set by\n// the total it carries) and are spaced", "they are spaced")
    panel = once(panel, "--o:${(l - 54 + k * 90 / on.length).toFixed(2)}px", "--o:${(l - 54 + y + k * 90 / on.length).toFixed(2)}px")
    panel = once(panel, "V15\"`, parts)", "V15\"`, parts, s.inj > 0 ? -80 : 0)")
    panel = once(panel, "takes(after.slice(i)))).join('')", "takes(after.slice(i)), yH + 96 * i - 95)).join('')")
    return scene, labels, panel


def lean(*parts):
    """(0.54) What the page needs and the card does not: its searches for sensors by name (the card is told them), its one-meter
    total, and lines a part carries without using them."""
    out = []
    for part, names in zip(parts, (("home", "mine"), ("home", "mine", "az", "rising", "sunnyH", "pwLit", "hb", "cc", "cc0", "ccD", "ccF", "wxS", "day"), ("home", "mine", "here", "pwLit", "flow", "supplier"))):
        t = part.replace(" * ((states[pwPowId].attributes || {}).unit_of_measurement === 'kW' ? 1000 : 1)", "").replace(" * ((s.attributes || {}).unit_of_measurement === 'kW' ? 1000 : 1)", "")
        assert "'kW'" not in t                # (card.js gives every power in watts)
        for a, b in (("const pwSocId = ", "look.noBattery !== true && states.battery_level ? 'battery_level' : ''"), ("const pwPowId = ", "states.battery_power ? 'battery_power' : ''")):
            assert t.count(a) == 1
            i = t.index(a); j = t.index("\n})();", i) + len("\n})();")
            assert "const fixed = '" in t[i:j]
            t = t[:i] + a + b + ";" + t[j:]
        i, j = t.index("const isPower = "), t.index("const solarId = ")
        assert "const siteSensor = " in t[i:j]
        t = t[:i] + t[j:]
        for a, b in (("const solarId = ", "look.noSolar !== true && states.solar_power ? 'solar_power' : '';"), ("const loadId = ", "states.home_power ? 'home_power' : '';")):
            assert t.count(a) == 1
            i = t.index(a); t = t[:i] + a + b + t[t.index("\n", i):]
        t = once(t, "Math.max(0, watts(loadId)) : total;", "Math.max(0, watts(loadId)) : 0;")
        for name in names + ("total",):
            assert not re.search(r"(?<!['\".\w])(?<!\w-)%s(?!['\w:])" % name, re.sub(r"(?m)//.*$", "", unused(t, "const %s = " % name))), (name, "is used")
            t = unused(t, "const %s = " % name)
        if "az" in names:
            t = once(t, ", az0 = parseFloat(sunAt.azimuth);", ";")
        out.append(t)
    return out


def one_each(scene, labels, panel):
    """(0.59) Each pulse moves as one. On the page every one of its 23 layers has an animation of its own, often two
    hundred or more in all, which was nearly all the work the card gave the browser. Here the layers stand in a group that moves them: their
    dashes begin where the group's offset puts them (65 px on is the head), so they share it. card.js moves the groups
    (0.59.1; steps() in the style sheet did not keep time with the screen)."""
    BEAD = ("// One pulse: its layers in a group, which card.js moves (o: how far back it starts, in px; t: the seconds it takes to the next one's place).\n"
            "const bead = (el, o, t, ws = '') => `<g data-t=\"${t}\" style=\"--o:${(11 + o).toFixed(2)}px;${ws}stroke-dashoffset:var(--o)\">`"
            " + PULSE.map(([l, h, a]) => `<${el} stroke-dasharray=\"0 ${65 - l} ${l + h} ${25 - h}\" opacity=\"${a}\"/>`).join('') + '</g>';\n")
    layer = "PULSE.map(([l, h, a]) => `<path d=\"${d}\" stroke-dasharray=\"${l + h} ${90 - l - h}\" style=\"--o:${(l - 54 - at%s).toFixed(2)}px;${ws}opacity:${a};animation-duration:${t}s\"/>`).join('')"
    scene = once(scene, layer % "", "bead(`path d=\"${d}\"`, -at, t, ws)")
    scene = once(scene, layer % " + k * 90 / on.length", "bead(`path d=\"${d}\"`, k * 90 / on.length - at, t, ws)")
    scene = once(scene, "const pace = () => ", BEAD + "const pace = () => ")
    panel = once(panel, "PULSE.map(([l, h, a]) =>\n    `<${el} stroke-dasharray=\"${l + h} ${90 - l - h}\" style=\"--o:${(l - 54 + y + k * 90 / on.length).toFixed(2)}px;opacity:${a};animation-duration:${dt}s\"/>`).join('')",
                 "bead(el, y + k * 90 / on.length, dt)")
    panel = once(panel, "const pace = () => ", BEAD + "const pace = () => ")
    assert all(t.count("PULSE.map(") == 1 and "animation-duration:${" not in t for t in (scene, panel))
    return scene, labels, panel


houses = {k: h for k, h in HOUSES.items() if k != "current"}
parts = "// Energy House card %s: "
done = "window.dispatchEvent(new Event('energy-house-part'));\n"
# (0.44) the garage door styles (door_styles.js) go in first: the Custom house draws its doors with them too
own = (open(os.path.join(HERE, "door_styles.js"), encoding="utf-8").read() + open(os.path.join(HERE, "custom_house.js"), encoding="utf-8").read()
       + "window.__energyHouse.houses.custom = Object.assign(custom, { doorMid });\n")
# the card's own charger pictures, from art.js: facing right and facing left, each without its handle and with it; and their hung-up cables
own = once(own, "'@@CHARGERS@@'", "[%s]" % ", ".join("['%s', '%s', '%s', '%s']" % ('x="%s" y="%s" width="%s" height="%s"' % tuple(PACK[n]["rect"]), "@@ART%d@@" % art.index(uri(n)),
                                                                          "@@ART%d@@" % art.index(uri(n + "_docked")), hung(PACK[n + "_docked"]["cord"])) for n in ("charger", "charger_left")))
own = once(own, "@@LIGHT@@", LIT + ">" + LIGHT)
own = once(own, "@@SEDAN@@", "@@ART%d@@" % art.index(uri("car")))         # (0.43) and its cars, for a Custom house's garage
own = once(own, "@@SUV@@", "@@ART%d@@" % art.index(uri("car_suv")))
own = once(own, "@@HANDLE@@", placed("handle"))      # (0.47) the charging handle, small enough to stay with the houses
own = once(own, "'@@HANDLE_END@@'", json.dumps(PACK["handle"]["end"]))
js = {
    "art.js": parts % ART_VERSION + "the pictures\n(window.__energyHouse = window.__energyHouse || {}).art = " + json.dumps(art, indent=0) + ";\n" + done,
    "units.js": parts % UNITS_VERSION + "the batteries\n(window.__energyHouse = window.__energyHouse || {}).units = {\n" + ",\n".join(units) + "};\n" + done,
    "houses.js": parts % HOUSES_VERSION + "the houses\n" + pack_houses.pack(houses, H.GRADS, [e.CABLE_FLOOR[0] - 1, e.CABLE_FLOOR[1] - 1, e.CABLE_HANDLE - 1]) + own + done,
    "draw.js": parts % DRAW_VERSION + "the drawing\n(window.__energyHouse = window.__energyHouse || {}).draw = {\n"
               + ",\n".join("%s: (states, look) => {%s}" % kv for kv in zip(("scene", "labels", "panel"), one_each(*lean(*in_step(*second_car(*map(keyed, (scene, labels, panel)))))))) + "};\n" + done,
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
       + once(f.CSS, ".eh-stack > svg {", ".eh-pic > svg {"))
# stacked (a narrow card), the picture fades into the status panel below it as it does into the panel beside it when wide;
# only the picture: the labels on it stay sharp
NARROW = "  #scene { -webkit-mask-image: none; mask-image: none; }\n"
css = once(css, NARROW, NARROW + "  .eh-pic { -webkit-mask-image: linear-gradient(180deg, #000 calc(100% - 110px), transparent);"
                                  " mask-image: linear-gradient(180deg, #000 calc(100% - 110px), transparent); }\n")
# (0.39) the picture fades into the status panel beside it eased in and out, wider than the page's straight 90 px ramp,
# whose two ends showed as lines down the card in fog and cloud
EDGE = "linear-gradient(90deg, #000 calc(100% - 90px), transparent)"
EASED = "linear-gradient(90deg, " + ", ".join("rgba(0,0,0,%.3f) calc(100%% - %dpx)" % (0.5 * (1 + math.cos(math.pi * i / 8)), round(150 * (1 - i / 8))) for i in range(9)) + ")"
assert css.count(EDGE) == 2
css = css.replace(EDGE, EASED)
# (0.59) a pulse's layers take their line from the group they stand in, which card.js moves (one_each)
css = once(css, "@keyframes eh-flow { from { stroke-dashoffset: var(--o); } to { stroke-dashoffset: calc(var(--o) - 90px); } }\n", "", 2)
css = once(css, """.flow path { fill: none; stroke: currentColor; stroke-width: 5; stroke-linecap: butt; stroke-linejoin: round;
             animation: eh-flow 2s linear infinite; }""", ".flow { fill: none; stroke: currentColor; stroke-width: 5; stroke-linecap: butt; stroke-linejoin: round; }", 2)
css = once(css, ".flow line { fill: none; stroke: currentColor; stroke-width: 5; stroke-linecap: butt; animation: eh-flow 2s linear infinite; }\n", "")
assert "`" not in css and "${" not in css and "\\" not in css and "`" not in st.CHEVRON
card = open(os.path.join(HERE, "card.js"), encoding="utf-8").read()
js["card.js"] = once(once(once(card, "__CSS__", css), "__VERSION__", VERSION), "__CHEVRON__", st.CHEVRON)
os.makedirs(OUT, exist_ok=True)
for name, t in js.items():
    open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n").write(t)
    print(name, len(t.encode("utf-8")), "bytes")
    assert len(t.encode("utf-8")) <= 128000, name + " is over Home Assistant's limit for one stored resource (128,000 bytes)"
if len(sys.argv) > 3:
    # each part in its own block, so that their names stay apart
    one = "// Tesla-Style Energy House Card %s\n// https://github.com/JeffFromTheIRS/ha-tesla-energy-style-house-card\n" % VERSION
    one += "".join("{\n%s}\n" % js[name] for name in ("art.js", "units.js", "houses.js", "draw.js", "card.js"))
    assert not re.search(r"(?m)^(import|export|var) ", one), "a part that cannot stand in a block"
    os.makedirs(sys.argv[3], exist_ok=True)
    with open(os.path.join(sys.argv[3], "ha-tesla-energy-style-house-card.js"), "w", encoding="utf-8", newline="\n") as t:
        t.write(one)
    print("ha-tesla-energy-style-house-card.js", len(one.encode("utf-8")), "bytes")
