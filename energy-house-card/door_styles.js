// Garage Door Style (0.44): the shut garage door in a style of the card's own, or the user's own picture of it, drawn from
// the door's four corners on the screen. q: the foot of the left jamb, the foot of the right one, the top of the right
// jamb, the top of the left one; w, h: the door's width and height in metres, which size its parts; id: a name for its own
// clips; pic: Custom's picture (the door seen straight on, cut to its edges), stretched over the door.
const DOOR_STYLES = ['roller', 'glass', 'panel', 'flush', 'carriage', 'custom'];
// each drawn house's own door, which it keeps when that style (or Default) is chosen
const DOOR_OWN = { classic: 'roller', compound: 'roller', modern: 'glass' };
// The drawn houses are coloured as at night and lit up to this many times as bright by full day (draw.js's eh-b10), so
// a door picture on them is dimmed by as much (it shows as it is by day, darker at night), and the drawn doors on a
// Custom house, which has no such light, are lit as much by day
const DOOR_DAY = 1.844;
// pic: the picture, gain: how bright to draw it (1: as it is)
const doorStyle = (style, q, w, h, id, pic, gain = 1) => {
  const [a, b, c, d] = q, f1 = (v) => v.toFixed(1);
  const P = (u, v) => {
    const lo = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u], hi = [d[0] + (c[0] - d[0]) * u, d[1] + (c[1] - d[1]) * u];
    return [lo[0] + (hi[0] - lo[0]) * v, lo[1] + (hi[1] - lo[1]) * v];
  };
  const pts = (r) => r.map((p) => f1(p[0]) + ',' + f1(p[1])).join(' ');
  const quad = (u0, u1, v0, v1, fill, more = '') => `<polygon points="${pts([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)])}" fill="${fill}"${more}/>`;
  const line = (u0, v0, u1, v1, col, sw) => `<path d="M${P(u0, v0).map(f1).join(' ')} L${P(u1, v1).map(f1).join(' ')}" fill="none" stroke="${col}" stroke-width="${sw}"/>`;
  const mu = (m) => m / w, mv = (m) => m / h, count = (m, least) => Math.max(least, Math.round(w / m));
  // parts set in metres shrink on a door much smaller than a real one (as on a Custom house drawn small), so they stay
  // inside it and in order; on a door of a usual size they are as given
  const lo = Math.min(w, h);
  let s = '';
  if (style === 'roller') {          // the Classic's: fine slats under a plain header
    const r = q.map((p) => p.map((v) => +v.toFixed(1))), head = Math.min(0.17, h / 8), step = (h - head) / 18, seam = Math.min(0.04, 0.45 * step);
    return door(...r, 17, (step - seam) / h, step / h, seam / h, (h - head) / h);
  }
  if (style === 'glass') {           // the Modern's: frosted glass in a black frame
    const f = Math.min(0.1, 0.06 * lo), gap = Math.min(0.06, 0.04 * lo), cols = count(1.25, 2), rows = 4, cw = (1 - 2 * mu(f)) / cols, rh = (1 - 2 * mv(f)) / rows;
    s += quad(0, 1, 0, 1, '#101113');
    for (let i = 0; i < cols; i++) for (let j = 0; j < rows; j++) {
      s += quad(mu(f) + i * cw + mu(gap / 2), mu(f) + (i + 1) * cw - mu(gap / 2), mv(f) + j * rh + mv(gap / 2), mv(f) + (j + 1) * rh - mv(gap / 2), j < rows - 1 ? '#3a3c42' : '#45474d');
    }
  } else if (style === 'panel') {    // raised panels: four sections of short panels
    const rows = 4, cols = count(0.67, 2);
    s += quad(0, 1, 0, 1, '#2d2e33');
    for (let j = 0; j < rows; j++) {
      const v0 = j / rows, v1 = (j + 1) / rows;
      const lip = Math.min(0.03, 0.05 * h), inU = Math.min(0.07, 0.25 * w / cols), inV = Math.min(0.12, 0.3 * h / rows);
      if (j) s += line(0, v0, 1, v0, '#17181a', 1) + line(0, v0 - mv(lip), 1, v0 - mv(lip), '#3c3d42', 0.6);
      for (let i = 0; i < cols; i++) {
        const u0 = i / cols + mu(inU), u1 = (i + 1) / cols - mu(inU), t0 = v0 + mv(inV), t1 = v1 - mv(inV);
        s += quad(u0, u1, t0, t1, '#35363b') + line(u0, t1, u1, t1, '#1d1e21', 0.7) + line(u0, t0, u0, t1, '#1d1e21', 0.6) + line(u0, t0, u1, t0, '#47484d', 0.6);
      }
    }
  } else if (style === 'flush') {    // flush: smooth sections with fine grooves between them
    s += quad(0, 1, 0, 1, '#303136');
    const lip = Math.min(0.025, 0.05 * h);
    for (const v of [0.25, 0.5, 0.75]) s += line(0, v, 1, v, '#18191c', 1.1) + line(0, v - mv(lip), 1, v - mv(lip), '#3d3e43', 0.5);
  } else if (style === 'carriage') { // carriage house: boards, two leaves, a row of windows, two handles
    const leaf = count(1.34, 1), boards = 2 * count(0.67, 1);
    s += quad(0, 1, 0, 1, '#2e2f34');
    for (let i = 1; i < boards; i++) if (2 * i !== boards) s += line(i / boards, 0, i / boards, 1, '#24252a', 0.6);
    s += line(0.5, 0, 0.5, 1, '#141517', 1.3) + line(0, 0.64, 1, 0.64, '#3a3b40', 0.8);
    const pane = w / (2 * leaf), edge = Math.min(0.09, 0.2 * pane), sash = Math.min(0.04, 0.1 * pane), hand = Math.min(0.16, 0.15 * w), grip = Math.min(0.015, 0.02 * w);
    for (let i = 0; i < 2 * leaf; i++) {
      const u0 = i / (2 * leaf) + mu(edge), u1 = (i + 1) / (2 * leaf) - mu(edge);
      s += quad(u0, u1, 0.71, 0.89, '#3b3d43') + quad(u0 + mu(sash), u1 - mu(sash), 0.73, 0.87, '#1c1e22');
    }
    for (const u of [0.5 - mu(hand), 0.5 + mu(hand)]) s += quad(u - mu(grip), u + mu(grip), 0.38, 0.52, '#111214');
  } else if (style === 'custom' && pic && pic.w > 0) {
    // the picture on the door, its corners on the door's: in two halves, each with three of them exactly (one stretch
    // cannot fit a door that is not quite a parallelogram), the top-left half over all the door and the other over its
    // own half, so no seam shows between them; over the door's own dark, cut to the door
    const sub = (p, r) => [p[0] - r[0], p[1] - r[1]];
    const img = (u, v, o, clip) => `<g clip-path="url(#${clip})"><image href="${pic.url}" x="0" y="0" width="1" height="1" preserveAspectRatio="none" transform="matrix(${[...u, ...v].map((x) => x.toFixed(4)).join(' ')} ${o.map((x) => x.toFixed(2)).join(' ')})"/></g>`;
    s += `<clipPath id="${id}p"><polygon points="${pts(q)}"/></clipPath><clipPath id="${id}q"><polygon points="${pts([a, b, c])}"/></clipPath>` + quad(0, 1, 0, 1, '#2b2c30')
      + (gain !== 1 ? `<g style="filter:brightness(${gain.toFixed(2)})">` : '<g>')
      + img(sub(c, d), sub(a, d), d, id + 'p') + img(sub(b, a), sub(b, c), [a[0] - b[0] + c[0], a[1] - b[1] + c[1]], id + 'q') + '</g>';
  }
  return s;
};
// The door's width and height in metres from its corners: on a wall facing left (the drawn houses' doors) or right, at k
// times the drawn houses' size (49 pixels a metre, turned 40 degrees, from 15 degrees up)
const doorSize = (q, k, right) => {
  const len = (p, r) => Math.hypot(r[0] - p[0], r[1] - p[1]);
  return [len(q[0], q[1]) / ((right ? 38.41 : 32.97) * k), (len(q[0], q[3]) + len(q[1], q[2])) / 2 / (47.33 * k)];
};
// A drawn house with its door (and Compound's second door) in the chosen style, kept for the next time; the house itself
// when it is its own style, Default or none, and for Custom without its picture loaded. The door's corners are its own
// first outline.
const RESTYLED = new WeakMap();
const restyle = (hs, key, style, pic) => {
  if (!hs || !DOOR_STYLES.includes(style) || style === DOOR_OWN[key] || (style === 'custom' && !(pic && pic.w > 0))) return hs;
  const tag = style === 'custom' ? 'custom ' + pic.url : style, seen = RESTYLED.get(hs) || new Map();
  RESTYLED.set(hs, seen);
  if (!seen.has(tag)) {
    const one = (s, n) => {
      const m = /points="([^"]*)"/.exec(s || ''), q = m ? m[1].trim().split(' ').map((p) => p.split(',').map(Number)) : [];
      return q.length === 4 && q.every((p) => p.length === 2 && p.every(isFinite)) ? doorStyle(style, q, ...doorSize(q, 1, false), 'eh-gs' + n, pic, 1 / DOOR_DAY) || s : s;
    };
    const closed = one(hs.closed, ''), closed2 = hs.closed2 ? one(hs.closed2, '2') : '';
    seen.set(tag, { ...hs, closed, ...(hs.closed2 ? { closed2, front: hs.front.replace(hs.closed2, () => closed2) } : {}) });
  }
  return seen.get(tag);
};
(window.__energyHouse = window.__energyHouse || {}).doors = { restyle };
