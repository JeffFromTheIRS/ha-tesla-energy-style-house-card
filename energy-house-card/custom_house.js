// The Custom house: the user's own picture, with a dot on it for each part and wires between them. It answers the drawing's
// questions like the other houses do. c: the card's settings, pics: the loaded pictures { day, night }, dark: 0 by day to 1 at night.
const SPOTS = { solar: [50, 22], home: [70, 58], battery: [30, 78], grid: [88, 88], car: [14, 62], meter: [50, 68] };
const custom = (c, pics, dark) => {
  const BOX = { x: 60, y: 112, w: 820, h: 412 }, day = pics.day || {}, ok = day.w > 0, ratio = ok ? day.w / day.h : 16 / 9;
  const w = Math.min(BOX.w, BOX.h * ratio), h = w / ratio, x = BOX.x + (BOX.w - w) / 2, y = BOX.y + BOX.h - h;
  const part = (v, normal) => (v === undefined || v === null || v === '' || isNaN(v) ? normal : Math.max(0, Math.min(100, Number(v)))) / 100;
  const spot = (k) => [x + w * part(c[`spot_${k}_x`], SPOTS[k][0]), y + h * part(c[`spot_${k}_y`], SPOTS[k][1])].map((v) => +v.toFixed(1));
  const at = Object.fromEntries(Object.keys(SPOTS).map((k) => [k, spot(k)])), has = { solar: c.solar_power, battery: c.battery_power || c.battery_level };
  const wire = (p, q, off = 0) => {
    const l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1, n = [-(q[1] - p[1]) / l * off, (q[0] - p[0]) / l * off];
    return `M${[p, q].map((e) => e.map((v, i) => (v + n[i]).toFixed(1)).join(' ')).join(' L')}`;
  };
  const pipe = (p, off) => `<path d="${wire(p, at.meter, off)}" fill="none" stroke="#000" stroke-opacity=".45" stroke-width="9" stroke-linecap="round"/><path class="pipe" d="${wire(p, at.meter, off)}"/>`;
  const dot = (p, color, r = 9) => `<circle cx="${p[0]}" cy="${p[1]}" r="${r}" fill="#1b1c1f" stroke="${color}" stroke-width="3.5"/>`;
  const meter = dot(at.meter, '#8d8f94', 6);
  // the labels' lines: side by side they step down to the right, so that no line runs through another label
  const lines = {}, row = (keys, top) => {
    const s = keys.sort((a, b) => at[a[1]][0] - at[b[1]][0]);
    for (let i = 0, j; i < s.length; i = j) {
      for (j = i + 1; j < s.length && at[s[j][1]][0] - at[s[j - 1][1]][0] < 165;) j++;
      for (let k = i; k < j; k++) lines[s[k][0]] = [...at[s[k][1]], top < 300 ? Math.max(14, top - (j - 1 - i) * 48) + (k - i) * 48 : top + (j - 1 - k) * 48];
    }
  };
  row([['home', 'home'], ...(has.solar ? [['solar', 'solar']] : []), ...(c.car_plugged_in || c.car_location ? [['ev', 'car']] : [])], 96);
  row([['grid', 'grid'], ...(has.battery ? [['batt', 'battery']] : [])], 576);
  const image = (p, style) => `<image href="${p.url}" x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" preserveAspectRatio="xMidYMid meet" style="${style}"/>`;
  const night = pics.night && pics.night.w > 0 ? pics.night : null;
  const note = ok || day.loading ? '' : day.url ? 'This picture could not be loaded' : 'Add a picture of your house in the card settings';
  const none = { view: '', bat: '', back: '', pv2: '', panes2: '', front: '', inside: '', closed: '', frame: '', side: '', frames: '', panes: '', bars: '', roof: '', pv: '', band: '', pvd: '', slide: [0, 0], refl: '<g' };
  return { ...none, bare: true,
    defs: `<filter id="eh-cf" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="7"/></filter><mask id="eh-cm" maskUnits="userSpaceOnUse" x="${x}" y="${y}" width="${w}" height="${h}"><rect x="${x + 14}" y="${y + 14}" width="${w - 28}" height="${h - 28}" rx="10" fill="#fff" filter="url(#eh-cf)"/></mask>`,
    ground: ok ? `<g mask="url(#eh-cm)">${image(day, night ? '' : `filter:brightness(${(1 - 0.55 * dark).toFixed(2)})`)}${night && dark > 0 ? image(night, `opacity:${dark.toFixed(2)}`) : ''}</g>`
      : note ? `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="18" fill="#000" fill-opacity=".25" stroke="#fff" stroke-opacity=".35" stroke-width="2" stroke-dasharray="10 8"/><text x="${x + w / 2 + 40}" y="${y + h * 0.92}" text-anchor="middle" fill="#fff" font-size="18" font-weight="500">${note}</text>` : '',
    pipes: pipe(at.grid) + pipe(at.home) + (has.solar ? pipe(at.solar) : '') + (has.battery ? pipe(at.battery) : ''),
    pwOut: has.battery ? wire(at.battery, at.meter) : 'M0 0', pwIn: has.battery ? wire(at.meter, at.battery) : 'M0 0',
    // the battery's dot has its charge as a ring
    pw3: (level) => has.battery ? dot(at.battery, '#4a4c52', 12) + (level > 0 ? `<circle cx="${at.battery[0]}" cy="${at.battery[1]}" r="12" fill="none" stroke="#00E286" stroke-width="3.5" pathLength="100" stroke-dasharray="${(level * 100).toFixed(1)} 100" transform="rotate(-90 ${at.battery.join(' ')})"/>` : '') : '',
    grid: [wire(at.grid, at.meter), wire(at.meter, at.grid)], home: [0, 7, -7].map((o) => wire(at.meter, at.home, o)), solar: wire(at.solar, at.meter),
    meter: dot(at.grid, '#aaaaaa') + dot(at.home, '#f4ecd6') + (has.solar ? dot(at.solar, '#ffc107') : '') + meter,
    carD: wire(at.meter, at.car), car: (plugged, flow, led, pic) => (plugged ? pipe(at.car) + flow + meter : '') + (pic ? pic(...at.car, true) : dot(at.car, led)),
    at: lines };
};
