// The pulses on the wires, and the light on a Powerwall 3 (0.61). Each pulse is drawn once, on a strip that slides along its
// piece of wire, and the browser slides it by itself, on the graphics card: nothing is drawn again while it moves. (Before, each
// was 23 dashed lines drawn again 30 times a second, nearly all the work of the card.) Firefox does so for HTML only, not for
// the parts of an SVG picture: there the strips are HTML inside the picture (foreignObject). Other browsers get plain SVG;
// Safari would put HTML inside a picture in the wrong place.
const FOX = typeof CSS !== 'undefined' && CSS.supports('-moz-appearance', 'none');
// Firefox moves what stands exactly level or upright by whole pixels only, which stutters: a tilt nobody can see keeps it even.
const TILT = FOX ? 0.02 : 0;
const LAP = 0.1;
const f2 = (v) => +v.toFixed(2), rad = Math.PI / 180;

// A wire's points, each with its distance along the wire. A curve (the charge cable) becomes short straight pieces, at most 0.3 px beside it.
const WIRES = new Map();
const thin = (p, i, j) => {
  const [x, y] = p[i], dx = p[j][0] - x, dy = p[j][1] - y, l = dx * dx + dy * dy || 1;
  let far = 0.3, k = 0;
  for (let m = i + 1; m < j; m++) {
    const X = p[m][0] - x, Y = p[m][1] - y, u = Math.max(0, Math.min(1, (X * dx + Y * dy) / l)), off = Math.hypot(X - u * dx, Y - u * dy);
    if (off > far) { far = off; k = m; }
  }
  return k ? [...thin(p, i, k), ...thin(p, k, j)] : [p[i]];
};
const wireOf = (d) => {
  if (WIRES.has(d)) return WIRES.get(d);
  const p = [];
  const to = (x, y) => { const q = p[p.length - 1], l = q ? Math.hypot(x - q[0], y - q[1]) : 1; if (l) p.push([x, y, q ? q[2] + l : 0]); };
  for (const [, c, v] of d.matchAll(/([MLHVC])([^MLHVC]*)/g)) {
    const n = (v.match(/-?[0-9.]+/g) || []).map(Number), [x0, y0] = p[p.length - 1] || [0, 0];
    if (c === 'H') to(n[0], y0);
    else if (c === 'V') to(x0, n[0]);
    else if (c === 'C') for (let i = 1; i < 17; i++) { const t = i / 16, u = 1 - t, b = [u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t]; to(b[0] * x0 + b[1] * n[0] + b[2] * n[2] + b[3] * n[4], b[0] * y0 + b[1] * n[1] + b[2] * n[3] + b[3] * n[5]); }
    else to(n[0], n[1]);
  }
  const all = p.length > 1 ? [...thin(p, 0, p.length - 1), p[p.length - 1]] : [];
  if (WIRES.size > 99) WIRES.clear();
  WIRES.set(d, all);
  return all;
};

// Boxes that show only what lies in them, one inside the other: [x, y (the middle of its left side), the way it points in degrees, width, height]
const boxes = ([b, ...rest], inner, px, py, pa) => {
  const [x, y, a, w, h] = b, c = Math.cos(pa * rad), s = Math.sin(pa * rad), dx = x - px, dy = y - py, up = h / 2 + (FOX ? 0 : 1);
  const X = dx * c + dy * s, Y = dy * c - dx * s, turn = a - pa;
  const within = rest.length ? boxes(rest, inner, x + Math.sin(a * rad) * up, y - Math.cos(a * rad) * up, a) : inner;
  return FOX ? `<div class="eh-w" style="width:${f2(w)}px;height:${f2(h)}px;transform:translate(${f2(X)}px,${f2(Y - up)}px) rotate(${+(turn + (pa ? 0 : TILT)).toFixed(3)}deg)">${within}</div>`
    : `<g transform="translate(${f2(X)} ${f2(Y)}) rotate(${+turn.toFixed(3)})"><svg y="${f2(-up)}" width="${f2(w)}" height="${f2(2 * up)}">${within}</svg></g>`;
};
// A strip that slides: a pulse every 90 px, the first q px in; len: the length of wire it must cover; kind: p in the house, c in the
// status column. Only one of its box's edges and its own is to be seen along the wire (two soft ones over each other make it
// thinner): in Firefox the strip is the higher of the two by 1 px on both sides, elsewhere the box is. Its width is a whole
// number of px there, or Firefox would squeeze the pulses to fit.
const strip = (q, len, h, src, kind) => {
  const at = f2(((q % 90) + 90) % 90);
  return FOX ? `<div class="eh-p ${kind} ${src}" style="width:${Math.ceil(len) + 90}px;background-position-x:${at}px"></div>`
    : `<g class="eh-p"><rect transform="translate(${f2(at - 180)})" width="${f2(len + 180)}" y="1" height="${f2(h)}" fill="url(#eh-${kind}-${src})"/></g>`;
};
// The pulses of one source on a wire (d: its path, w: its width, o: how far back the pulses stand, in px)
const along = (d, o, w, src, kind) => {
  const p = wireOf(d), n = p.length - 1, way = p.slice(1).map(([x, y], i) => Math.atan2(y - p[i][1], x - p[i][0]) / rad);
  if (n < 1) return '';
  const X = Math.floor(Math.min(...p.map((q) => q[0])) - w), Y = Math.floor(Math.min(...p.map((q) => q[1])) - w);
  const all = way.map((a, i) => {
    const [x, y, s] = p[i], l = Math.hypot(p[i + 1][0] - x, p[i + 1][1] - y), list = [];
    // At a corner the two pieces meet on the line halfway between them. Each goes a little (LAP) past it: both edges are soft, and would show as a gap.
    const [e0, e1] = [[i, way[i - 1], -1], [i < n - 1, way[i + 1], 1]].map(([on, b, k]) => {
      if (!on) return 0;
      const t = ((b - a + 540) % 360 - 180) / 2, v = p[k < 0 ? i : i + 1];          // half of how far it turns
      if (Math.abs(t) < 10 || Math.abs(t) > 75) return LAP;          // hardly a turn, or straight back
      const to = a + t, r = l + 2 * w, back = k < 0 ? LAP : r;
      list.push([v[0] - back * Math.cos(to * rad), v[1] - back * Math.sin(to * rad), to, r + LAP, 2 * (r * Math.abs(Math.sin(t * rad)) + w)]);
      return LAP + Math.min(w, w / 2 * Math.abs(Math.tan(t * rad)));
    });
    list.push([x - e0 * Math.cos(a * rad), y - e0 * Math.sin(a * rad), a, l + e0 + e1, w]);
    return boxes(list, strip(-11 - o - s + e0, l + e0 + e1, w, src, kind), FOX ? X : 0, FOX ? Y : 0, 0);
  }).join('');
  return FOX ? `<foreignObject x="${X}" y="${Y}" width="${Math.ceil(Math.max(...p.map((q) => q[0])) + w) - X}" height="${Math.ceil(Math.max(...p.map((q) => q[1])) + w) - Y}">${all}</foreignObject>` : all;
};
// The same on a level wire as wide as the SVG it stands in, 5 px high, 4 px down (left: towards the left)
const across = (left, o, src) => {
  const s = strip(-11 - o, 2000, 5, src, 'c');
  return FOX ? `<foreignObject width="100%" height="13"><div class="eh-w" style="top:4px;width:100%;height:5px;transform-origin:50%;transform:rotate(${TILT}deg)${left ? ' scaleX(-1)' : ''}">${s}</div></foreignObject>`
    : `<svg y="3" width="100%" height="7">${left ? `<svg x="100%" overflow="visible"><g transform="scale(-1 1)">${s}</g></svg>` : s}</svg>`;
};
// What the strips are painted with outside Firefox (there the style sheet does it): a pulse's fade, for each source, in the house and in the status column
const FADES = FOX ? '' : Object.entries('@@FADES@@').map(([kind, stops]) => Object.entries({ grid: '#aaaaaa', solar: '#ffc107', battery: '#00E286' }).map(([src, color]) =>
  `<linearGradient id="eh-${kind}-${src}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="90" y2="0" spreadMethod="repeat">${stops.map(([at, a]) => `<stop offset="${(at / 90).toFixed(4)}" stop-color="${color}" stop-opacity="${a}"/>`).join('')}</linearGradient>`).join('')).join('');

// The Powerwall 3's light, pulsing between a pale and a bright green: the bright one fades in and out over the pale one, and so do their glows.
// It is as wide and high as the polygon it takes the place of: [lower left, lower right, upper right, upper left], or the other way round.
const light = (points) => {
  const q = points.split(' ').map((s) => s.split(',').map(Number)), [a, b] = q[0][0] < q[1][0] ? q : [q[1], q[0]];
  const w = b[0] - a[0], h = q[0][1] - q[3][1], top = Math.min(a[1], b[1]) - h, H = Math.abs(b[1] - a[1]) + h, X = a[0] - 0.4 * w, Y = top - 0.4 * H;
  return `<polygon points="${points}" fill="#82b39e"/>` + (FOX
    ? `<foreignObject x="${f2(X)}" y="${f2(Y)}" width="${f2(1.8 * w)}" height="${f2(1.8 * H)}">${['eh-soe pale', 'eh-soe'].map((c) => `<div class="${c}" style="width:${f2(w)}px;height:${f2(h)}px;transform:matrix(1,${((b[1] - a[1]) / w).toFixed(4)},0,1,${f2(a[0] - X)},${f2(a[1] - h - Y)})"></div>`).join('')}</foreignObject>`
    : ['eh-soe pale', 'eh-soe'].map((c) => `<g class="${c}"><polygon points="${points}" filter="url(#eh-glow)"/></g>`).join(''));
};

// Chrome keeps what is drawn over the strips apart from the rest of the picture, and only lines it up with the screen's own
// pixels if there is text in it: without, all of that would be a little soft. So a blank goes in at the start of each wire
// and in the middle of each thing drawn after the first.
const crisp = (svg) => {
  svg.querySelectorAll('.eh-blank').forEach((t) => t.remove());
  if (FOX) return;
  const put = (x, y, e, how) => { const t = document.createElementNS(svg.namespaceURI, 'text'); t.setAttribute('class', 'eh-blank'); t.setAttribute('x', f2(x)); t.setAttribute('y', f2(y)); t.textContent = String.fromCharCode(160); e[how](t); };
  const flows = [...svg.querySelectorAll('.flow')], over = [];
  for (let e = flows[0]; e && e !== svg; e = e.parentElement) {
    while (e.nextElementSibling) { e = e.nextElementSibling; if (e.getBBox && !e.matches('clipPath, .flow, .eh-rain, .eh-snow, .eh-flash')) over.push([e, e.getBBox()]); }
  }
  over.forEach(([e, b]) => put(b.x + b.width / 2, b.y + b.height / 2, e, e.tagName === 'g' ? 'append' : 'after'));
  flows.forEach((e) => { const { e: x, f: y } = e.firstElementChild.transform.baseVal[0].matrix; put(x, y, e, 'after'); });
};
