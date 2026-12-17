// The Custom house: the user's own picture, with conduits on it between the parts (none to the car). It answers the drawing's
// questions like the other houses do. c: the card's settings, pics: the loaded pictures { day, night }, dark: 0 by day to 1 at night.
// Where each charger's plug lands when the car is plugged in: out from the charger on the side it faces, and down from it
// (percent of the picture), so it turns round with the charger; the car's spot is apart from it
const PLUG = { charger: [8, 12], charger2: [8, 16] };
const SPOTS = { solar: [50, 22], home: [70, 58], battery: [30, 78], grid: [88, 88], car: [14, 62], meter: [50, 68], charger: [6, 50], car2: [30, 66], charger2: [22, 50] };
// Where each label's line touches the picture (across, down: percent of the picture) and how far down the card its text
// sits (percent of the card): its own settings, apart from the conduits, these when not set. card.js shows the same ones.
const LABEL_AT = { solar: [50, 22, 14.5], home: [70, 58, 14.5], battery: [30, 78, 80.9], grid: [88, 88, 80.9], car: [14, 62, 14.5], car2: [30, 66, 21.8] };
// The drawn houses are drawn at about this size, so lines and parts at 100 percent match theirs
const SIZE = 0.85;
// the drawn houses' wall charger (its picture is 20 by 39 at 244,330), its cable stowed on it, and its light
const WC_STOW = 'M251.5 365.8 L251.7 376.2 L252.0 384.3 L252.5 391.5 L253.0 397.9 L253.7 403.4 L254.5 408.2 L255.4 412.1 L256.3 415.1 L257.3 417.2 L258.3 418.4 L259.3 418.6 L260.4 418.0 L261.4 416.3 L262.3 413.8 L263.2 410.4 L263.9 406.1 L264.6 401.0 L265.2 395.2 L265.6 388.6 L265.9 381.3 L266.0 373.1 L265.9 362.7 L265.6 357.0 L263.4 351.9 L258.9 349.3';
const custom = (c, pics, dark) => {
  const BOX = { x: 60, y: 112, w: 820, h: 412 }, day = pics.day || {}, ok = day.w > 0, ratio = ok ? day.w / day.h : 16 / 9;
  const w = Math.min(BOX.w, BOX.h * ratio), h = w / ratio, x = BOX.x + (BOX.w - w) / 2, y = BOX.y + BOX.h - h;
  const blank = (v) => v === undefined || v === null || v === '' || isNaN(v);
  const part = (v, normal) => (blank(v) ? normal : Math.max(0, Math.min(100, Number(v)))) / 100;
  const spot = (k) => [x + w * part(c[`spot_${k}_x`], SPOTS[k][0]), y + h * part(c[`spot_${k}_y`], SPOTS[k][1])].map((v) => +v.toFixed(1));
  const at = Object.fromEntries(Object.keys(SPOTS).map((k) => [k, spot(k)])), has = { solar: c.solar_power, battery: c.battery_power || c.battery_level };
  const size = (k) => SIZE * Math.max(10, Math.min(400, Number(c[k]) || 100)) / 100;
  const f1 = (v) => v.toFixed(1);
  // The card's battery on the picture, if asked for: the chosen product, facing either wall, with its wire's end on the battery's spot
  const batOn = !!c.battery_show && !c.battery_none && !!has.battery, street = c.battery_facing === 'left', batK = size('battery_size');
  const modern = (window.__energyHouse.houses || {}).modern || {};
  const batAt = (svg, out, normal) => {
    if (!batOn) return '';
    const n = String(out || (street ? modern.pwOut : normal) || 'M0 0').match(/-?[0-9]+(?:[.][0-9]+)?/g).map(Number);
    const k = batK;
    return `<g transform="translate(${at.battery.join(' ')}) scale(${k.toFixed(4)}) translate(${-n[0]} ${-n[1]})">${svg}</g>`;
  };
  // Each conduit runs from its part to the meter through the bends set for it (conduit_<part>: "across,down" pairs in
  // percent of the picture, in order from the part). off: a parallel wire that far to the side.
  const bends = (k) => {
    const n = String(c[`conduit_${k}`] || '').match(/-?\d+(?:\.\d+)?/g) || [], out = [];
    for (let i = 0; i + 1 < n.length; i += 2) out.push([x + w * part(n[i], 0), y + h * part(n[i + 1], 0)]);
    return out;
  };
  const route = (k, toMeter, off = 0) => {
    let q = [at[k], ...bends(k), at.meter].filter((p, i, a) => !i || Math.hypot(p[0] - a[i - 1][0], p[1] - a[i - 1][1]) > 0.5);
    if (!toMeter) q = q.reverse();
    if (q.length < 2) q = [q[0], q[0]];
    const nrm = (a, b) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [-(b[1] - a[1]) / l, (b[0] - a[0]) / l]; };
    // the side wire: each corner moved out along the two segments' mean normal, far enough to keep the wire parallel
    const p = off ? q.map((v, i) => {
      const n0 = nrm(q[Math.max(0, i - 1)], q[Math.max(1, i)]), n1 = nrm(q[Math.min(i, q.length - 2)], q[Math.min(i + 1, q.length - 1)]);
      const m = [n0[0] + n1[0], n0[1] + n1[1]], l = Math.hypot(...m) || 1, k2 = Math.max(0.35, (m[0] * n1[0] + m[1] * n1[1]) / l);
      return [v[0] + m[0] / l * off / k2, v[1] + m[1] / l * off / k2];
    }) : q;
    const f = (v) => v.map(f1).join(' ');
    return `M${f(p[0])}` + p.slice(1).map((v) => ` L${f(v)}`).join('');          // straight runs, like the drawn houses' conduits
  };
  // the conduits look like the drawn houses': one plain line each, as wide as theirs, no shadow under it and no dots on the parts
  const pipe = (k, off) => `<path class="pipe" d="${route(k, true, off)}"/>`;
  // The card's wall charger on the picture, if asked for: centred on its spot, facing either wall (the left one turns it
  // round). It needs no conduit: when the car is plugged in, its cable hangs from it and the charge runs along it.
  // n: '' for the first car and its charger, '2' for the second.
  const bay = (n) => {
    const car = 'car' + n, ch = 'charger' + n, spotC = at[car], spotW = at[ch];
    const wcOn = !!c[ch + '_show'] && (n ? !!c.charger2_add : !c.charger_none && c.car !== 'none'), wcK = size(ch + '_size'), wcF = c[ch + '_facing'] === 'left' ? -1 : 1;
    const wcG = `translate(${spotW.join(' ')}) scale(${(wcF * wcK).toFixed(3)} ${wcK.toFixed(3)}) translate(-254 -349.5)`;
    const wcPt = (u, v) => [spotW[0] + wcF * wcK * (u - 254), spotW[1] + wcK * (v - 349.5)];
    // plugged in, the cable hangs from the charger to its plug (Plug Out, Plug Down), which turns round with the charger
    const plugAt = (k, i) => (blank(c[`${ch}_plug_${k}`]) ? PLUG[ch][i] : Math.max(-100, Math.min(100, Number(c[`${ch}_plug_${k}`])))) / 100;
    const plug = [spotW[0] + wcF * w * plugAt('out', 0), spotW[1] + h * plugAt('down', 1)];
    const cableD = (() => {
      const a = wcPt(252.8, 366.2), b = plug, low = Math.max(a[1], b[1]) + 26 * wcK;
      return `M${f1(a[0])} ${f1(a[1])} C${f1(a[0])} ${f1(low + 12 * wcK)} ${f1(b[0])} ${f1(low + 12 * wcK)} ${f1(b[0])} ${f1(b[1])}`;
    })();
    const charger = (plugged, led) => !wcOn ? '' : (plugged
      ? `<path d="${cableD}" fill="none" stroke="#000000" stroke-opacity=".6" stroke-width="${f1(6.1 * wcK)}" stroke-linecap="round" transform="translate(0.8 1.6)" filter="url(#eh-soft3)"/>`
        + `<path d="${cableD}" fill="none" stroke="#3f4146" stroke-width="${f1(3.6 * wcK)}" stroke-linecap="round"/>`
        + `<path d="M${f1(plug[0])} ${f1(plug[1] + 9 * wcK)} L${f1(plug[0])} ${f1(plug[1])}" fill="none" stroke="#0d0e10" stroke-width="${f1(5.4 * wcK)}" stroke-linecap="round"/>`
      : `<g transform="${wcG}"><path d="${WC_STOW}" fill="none" stroke="#000000" stroke-opacity=".55" stroke-width="5.6" stroke-linecap="round" stroke-linejoin="round" transform="translate(2.5 1.5)" filter="url(#eh-soft3)"/>`
        + `<path d="${WC_STOW}" fill="none" stroke="#3f4146" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/></g>`)
      + `<g transform="${wcG}"><image filter="url(#eh-wcsh)" href="@@CHARGER@@" x="244" y="330" width="20" height="39" preserveAspectRatio="none"/>`
      + `<path d="M256.2 363.1 L256.1 355.3" fill="none" stroke="${led}" stroke-width="1.5" stroke-linecap="round"/></g>`;
    // the car has no conduit: with the charger on the picture it charges through the charger's cable, without it the
    // charging shows in its label and the status column only
    return { carD: wcOn ? cableD : 'M0 0',
      car: (here, plugged, flow, led, pic) => charger(here && plugged, led)
        + (here && plugged && wcOn ? flow.replace(/style="--o:/g, `style="stroke-width:${f1(3.6 * wcK)}px;--o:`) : '') + (here && pic ? pic(...spotC, true) : '') };
  };
  const thin = `<style>.pipe { stroke-width: ${f1(5 * SIZE)}; } .flow path { stroke-width: ${f1(5 * SIZE)}px; }</style>`;
  // the labels' lines, each from its own point up (or down) to its text, and the side of the line the text sits on (1 = left)
  const LABEL = { home: 'home', solar: 'solar', ev: 'car', ev2: 'car2', batt: 'battery', grid: 'grid' };
  const shown = ['home', 'grid', ...(has.solar ? ['solar'] : []), ...(has.battery ? ['batt'] : []), ...(c.car_plugged_in || c.car_location ? ['ev'] : []),
    ...(c.car2_add && (c.car2_plugged_in || c.car2_location) ? ['ev2'] : [])];
  const lines = Object.fromEntries(shown.map((k) => {
    const n = LABEL[k], d = LABEL_AT[n], down = k === 'grid' || k === 'batt' ? 42 : 0;
    return [k, [+(x + w * part(c[`label_${n}_x`], d[0])).toFixed(1), +(y + h * part(c[`label_${n}_y`], d[1])).toFixed(1), +(Math.min(618, 660 * part(c[`label_${n}_text`], d[2])) + down).toFixed(1), c[`label_${n}_side`] === 'left' ? 1 : 0]];
  }));
  const image = (p, style) => `<image href="${p.url}" x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" preserveAspectRatio="xMidYMid meet" style="${style}"/>`;
  const night = pics.night && pics.night.w > 0 ? pics.night : null;
  const pic = () => image(day, night ? '' : `filter:brightness(${(1 - 0.55 * dark).toFixed(2)})`) + (night && dark > 0 ? image(night, `opacity:${dark.toFixed(2)}`) : '');
  // The meter box: the drawn houses' own, on a wall facing right (the Classic's) or left (the Modern's), its face centred on
  // the meter's spot and drawn over the conduits, its shadow under them
  const mk = (window.__energyHouse.houses || {})[c.meter_facing === 'left' ? 'modern' : 'classic'] || {}, mK = size('meter_size');
  const meterAt = (svg) => (mk.meterAt && svg ? `<g transform="translate(${at.meter.join(' ')}) scale(${mK.toFixed(4)}) translate(${-mk.meterAt[0]} ${-mk.meterAt[1]})">${svg}</g>` : '');
  const note = ok || day.loading ? '' : day.url ? 'This picture could not be loaded' : 'Add a picture of your house in the card settings';
  const none = { view: '', bat: '', back: '', pv2: '', panes2: '', front: '', inside: '', closed: '', frame: '', side: '', frames: '', panes: '', bars: '', roof: '', pv: '', band: '', pvd: '', slide: [0, 0], refl: '<g' };
  return { ...none, bare: true, street: street ? 1 : 0,
    defs: thin + `<filter id="eh-cf" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="7"/></filter><mask id="eh-cm" maskUnits="userSpaceOnUse" x="${x}" y="${y}" width="${w}" height="${h}"><rect x="${x + 14}" y="${y + 14}" width="${w - 28}" height="${h - 28}" rx="10" fill="#fff" filter="url(#eh-cf)"/></mask>`
      + (mk.meterG || ''),
    ground: ok ? `<g mask="url(#eh-cm)">${pic()}</g>`
      : note ? `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="18" fill="#000" fill-opacity=".25" stroke="#fff" stroke-opacity=".35" stroke-width="2" stroke-dasharray="10 8"/><text x="${x + w / 2 + 40}" y="${y + h * 0.92}" text-anchor="middle" fill="#fff" font-size="18" font-weight="500">${note}</text>` : '',
    pipes: meterAt(mk.meterShadow) + pipe('grid') + pipe('home') + (has.solar ? pipe('solar') : '') + (has.battery ? pipe('battery') : ''),
    pwOut: has.battery ? route('battery', true) : 'M0 0', pwIn: has.battery ? route('battery', false) : 'M0 0',
    // the battery: drawn by the card as on the drawn houses, then moved onto the picture (batAt), or not drawn at all
    pw3: street && batOn ? modern.pw3 : null, batAt,
    grid: [route('grid', true), route('grid', false)], home: [0, 6, -6].map((o) => route('home', false, o)), solar: route('solar', true),
    meter: meterAt(mk.meter),
    // the cars, each with its charger
    ...(({ car, carD }, b2) => ({ car, carD, car2: b2.car, carD2: b2.carD }))(bay(''), bay('2')),
    at: lines };
};
