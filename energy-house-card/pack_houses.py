"""Packs the drawings from houses.py into short text for houses.js; the JS at the top of that file unpacks them again.
[points|fill|rest] is a polygon, {d|stroke|width} a line, door(...) a closed garage door, cord(...) the charging cable."""
import json, re

JS = r"""const N = (s) => s.replace(/\[([^|\]]*)\|([^|\]]*)\|?([^\]]*)\]/g, (_, p, f, x) => `<polygon points="${p}" fill="${f}" ${x ? x + '/' : '/'}>`)
  .replace(/\{([^|}]*)\|([^|}]*)\|([^}]*)\}/g, (_, d, c, w) => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" />`);
const grad = (id, x, a, b) => `<linearGradient id="eh-${id}" ${x}><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient>`;
const ROOF = grad('hr', 'x1="0" y1="0" x2="1" y2="1"', '#434448', '#343538') + grad('hf', 'x1="0" y1="0" x2="0" y2="1"', '#37383c', '#28292c')
  + grad('hs', 'x1="0" y1="0" x2="1" y2="0"', '#1d1e21', '#141517') + grad('hp', 'x1="0" y1="0" x2="1" y2="1"', '#2d2b3b', '#181820');
// the closed garage door: corners left bottom, right bottom, right top, left top; n slats under a header
const door = (a, b, c, d, n, first, step, seam, head) => {
  const at = (p, q, v) => [0, 1].map((i) => (p[i] + (q[i] - p[i]) * v).toFixed(1));
  const line = (v, col, w) => `{M${at(a, d, v).join(' ')} L${at(b, c, v).join(' ')}|${col}|${w}}`;
  let s = `[${[a, b, c, d].join(' ')}|#2b2c30]`;
  for (let i = 0; i < n; i++) s += line(first + i * step, '#393a3f', 0.6) + line(first + i * step + seam, '#18191b', 0.9);
  return N(s + `[${[at(a, d, head), at(b, c, head), c, d].join(' ')}|#35363b]` + line(head, '#121315', 1.3));
};
// The charger's cable: how wide, and its shades from the edge to the light along it (color, share of the width, how far over)
const CHARGE_CORD = 3, CHARGE_CORD_SHADES = [['#202124', 1, 0], ['#2a2b2f', 0.84, 0.03], ['#36373b', 0.66, 0.07], ['#434548', 0.46, 0.11], ['#505256', 0.26, 0.15]];
// side: -1 where the drawing around it is mirrored, so that the light stays on the left
const chargeCord = (d, k, side = 1) => CHARGE_CORD_SHADES.map(([color, wide, over]) => `<path d="${d}" fill="none" stroke="${color}" stroke-width="${(CHARGE_CORD * wide * k).toFixed(2)}" stroke-linecap="round" stroke-linejoin="round"${over ? ` transform="translate(${(-CHARGE_CORD * over * k * side).toFixed(2)} ${(-CHARGE_CORD * over * k / 2).toFixed(2)})"` : ''}/>`).join('');
// the charging cable from its course: its shadow on the floor, the cable, the handle
const cord = (d, f0, f1, h) => {
  const [m, ...c] = d.split(' C'), end = (s) => s.split(' ').slice(-2).join(' '), part = (i, j) => 'M' + end(c[i - 1]) + c.slice(i, j).map((x) => ' C' + x).join('');
  const p = (q, x) => `<path d="${q}" fill="none" stroke="${x} stroke-linecap="round"`;
  // (a line that is not drawn keeps the shadow whole: its filter reaches as far as the shape is wide)
  const [x0, y0] = end(c[f0 - 1]).split(' '), [x1, y1] = end(c[f1 - 1]).split(' ');
  return `<g filter="url(#eh-soft3)"><path d="M${x0 - 12} ${y0 - 12}L${+x1 + 12} ${y1}" fill="none"/>` + p(part(f0, f1), '#000000" stroke-opacity=".6" stroke-width="5.5"') + ' transform="translate(0.8 1.6)"/></g>'
    + chargeCord(d, 1) + p(part(h), '#0d0e10" stroke-width="4.8"') + '/>';
};
const house = (h) => { h.cable = cord(h.cableD, ...CORD); for (const k in h) if (typeof h[k] === 'string') h[k] = N(h[k]); h.defs = ROOF + h.defs; return h; };
"""


def squeeze(s):
    s = re.sub(r'<polygon points="([^"|\]]*)" fill="([^"|\]]*)" />', r"[\1|\2]", s)
    s = re.sub(r'<polygon points="([^"|\]]*)" fill="([^"|\]]*)" ([^>\]|]*[^/])/>', r"[\1|\2|\3]", s)
    s = re.sub(r'<path d="([^"|}]*)" fill="none" stroke="([^"|}]*)" stroke-width="([^"|}]*)" />', r"{\1|\2|\3}", s)
    return s


def pack(houses, grads, cord):
    """-> the text of houses.js without its header"""
    out = []
    for k, h in houses.items():
        rows = []
        for a, b in h.items():
            if a in ("meter_y", "door", "cable"):
                continue
            if a == "defs":
                assert b.startswith(grads)
                b = b[len(grads):]
            L = re.findall(r'd="M([\d.-]+) ([\d.-]+) L([\d.-]+) ([\d.-]+)"', b) if a == "closed" else []
            if len(L) > 4:                                 # a slatted door packs to door(...); any other door stays as drawn
                q = [[float(v) for v in p.split(",")] for p in re.match(r'<polygon points="([^"]*)"', b)[1].split()]
                v = [(q[0][1] - float(l[1])) / (q[0][1] - q[3][1]) / 2 + (q[1][1] - float(l[3])) / (q[1][1] - q[2][1]) / 2 for l in L]
                n = (len(L) - 1) // 2
                step = (v[2 * n - 2] - v[0]) / (n - 1)
                seam = sum(v[2 * i + 1] - v[2 * i] for i in range(n)) / n
                rows.append("closed: door(%s, %d, %.5f, %.5f, %.5f, %.5f)" % (", ".join(json.dumps(p) for p in q), n, v[0], step, seam, v[-1]))
                continue
            rows.append("%s: %s" % (a, b if a == "pw3" else json.dumps(b) if not isinstance(b, str) else "'" + squeeze(b) + "'"))
            assert a == "pw3" or not isinstance(b, str) or not set("'\\\n`$") & set(b), a
        out.append("%s: house({\n%s })" % (k, ",\n".join(rows)))
    return JS + "const CORD = %s;\n(window.__energyHouse = window.__energyHouse || {}).cord = chargeCord;\nwindow.__energyHouse.houses = {\n" % json.dumps(cord) + ",\n".join(out) + "};\n"
