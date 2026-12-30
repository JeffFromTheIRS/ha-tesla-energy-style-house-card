// The Custom house: the user's own picture, with conduits on it between the parts (none to the car). It answers the drawing's
// questions like the other houses do. c: the card's settings, pics: the loaded pictures { day, night, and door: the Custom
// garage door's }, dark: 0 by day to 1 at night.
// Where each charger's plug goes into the car when it is plugged in: out from the charger on the side it faces, and down
// from it (percent of the picture), so it turns round with the charger; the car's spot is apart from it
const PLUG = { charger: [8, 12], charger2: [8, 16] };
// Tesla's charging handle (its picture is made by assets/render_assets.py), its plug at 0,0 and its cable to the left.
// HANDLE_END: where the cable goes in, and the way it leaves (5 along it)
const HANDLE = '<image @@HANDLE@@ preserveAspectRatio="none"/>', HANDLE_END = '@@HANDLE_END@@';
const SPOTS = { solar: [50, 22], home: [70, 58], battery: [30, 78], grid: [88, 88], car: [14, 62], meter: [50, 68], charger: [6, 50], car2: [30, 66], charger2: [22, 50] };
// Where each label's line touches the picture (across, down: percent of the picture) and how far down the card its text
// sits (percent of the card): its own settings, apart from the conduits, these when not set. card.js shows the same ones.
const LABEL_AT = { solar: [50, 22, 14.5], home: [70, 58, 14.5], battery: [30, 78, 80.9], grid: [88, 88, 80.9], car: [14, 62, 14.5], car2: [30, 66, 21.8] };
// The drawn houses are drawn at about this size, so lines and parts at 100 percent match theirs
const SIZE = 0.85;
// the drawn houses' wall charger, hung facing right and facing left: its place, its picture while its handle is in a car and
// while it is in the holster, and the cable hung up on it
const CHARGERS = '@@CHARGERS@@';
// Garage Door (garage_door, and garage_door_2 for the second car): the door's four corners on the picture, across,down
// pairs in percent, in any order: the two furthest left are the left jamb, the lower of each jamb its foot (so the corners
// read the same in any order, however wide the door or steep the picture); none unless it is at least 1 percent wide and high
const doorQuad = (c, n) => {
  const v = (String(c[n ? 'garage_door_2' : 'garage_door'] || '').match(/-?(?:[0-9]+(?:[.][0-9]+)?|[.][0-9]+)/g) || []).slice(0, 8).map((s) => Math.max(0, Math.min(100, Number(s))));
  if (v.length < 8) return null;
  const s = [0, 2, 4, 6].map((i) => [v[i], v[i + 1]]).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const [tl, bl] = s.slice(0, 2).sort((a, b) => a[1] - b[1]), [tr, br] = s.slice(2).sort((a, b) => a[1] - b[1]);
  return br[0] - bl[0] < 1 || Math.min(bl[1] - tl[1], br[1] - tr[1]) < 1 ? null : { bl, br, tl, tr, v };
};
// One door for both cars, or both chargers: the same corners in both settings (each within 3 percent). It is the first's.
const oneDoor = (c) => {
  const a = (c.car2_add || c.charger2_add) && doorQuad(c, ''), b = a && doorQuad(c, '2');
  return b && ['bl', 'br', 'tl', 'tr'].every((k) => Math.hypot(a[k][0] - b[k][0], a[k][1] - b[k][1]) <= 3) ? a : null;
};
// Whether two cars fit in it side by side: at least 1.2 times as wide as it is high on the picture (ratio: its width to its
// height). Seen as these houses are, a door for one car is about 0.9 times, one for two about 1.6.
const wideDoor = (q, ratio = 16 / 9) => (q.br[0] - q.bl[0]) * ratio >= 0.6 * (q.bl[1] - q.tl[1] + q.br[1] - q.tr[1]);
// The part of the door a car parks in: all of it, or its half of a wide one both share: the first car on the left, the second on
// the right.
const bayQuad = (c, n, ratio) => {
  const q = oneDoor(c);
  if (!q || !wideDoor(q, ratio)) return q || doorQuad(c, n);
  const mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], foot = mid(q.bl, q.br), head = mid(q.tl, q.tr);
  const { bl, br, tl, tr } = n ? { bl: foot, br: q.br, tl: head, tr: q.tr } : { bl: q.bl, br: foot, tl: q.tl, tr: head };
  return { bl, br, tl, tr, v: [...bl, ...br, ...tr, ...tl] };
};
// its middle (percent of the picture): where the car's label points unless told otherwise (card.js asks for it too)
const doorMid = (c, n, ratio) => { const q = bayQuad(c, n, ratio); return q && [0, 1].map((i) => Math.round((q.v[i] + q.v[i + 2] + q.v[i + 4] + q.v[i + 6]) / 4)); };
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
  // percent of the picture, in order from the part). off: a parallel wire that far to the side; from: without its first runs.
  const bends = (k) => {
    const n = String(c[`conduit_${k}`] || '').match(/-?(?:[0-9]+(?:[.][0-9]+)?|[.][0-9]+)/g) || [], out = [];
    for (let i = 0; i + 1 < n.length; i += 2) out.push([x + w * part(n[i], 0), y + h * part(n[i + 1], 0)]);
    return out;
  };
  const route = (k, toMeter, off = 0, from = 0) => {
    let q = [at[k], ...bends(k), at.meter].filter((p, i, a) => !i || Math.hypot(p[0] - a[i - 1][0], p[1] - a[i - 1][1]) > 0.5);
    if (!toMeter) q = q.reverse();
    if (q.length < 2) q = [q[0], q[0]];
    q = q.slice(from);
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
  // The garage door on the picture (doorQuad). While its car is home the card opens it as the drawn houses open theirs: the
  // dark bay behind it, and the car parked in it tail out (the generic car, or the car's own picture), cut to the opening and
  // the ground under it, its shade in front; while the car is away the picture shows the door as drawn. A door whose bottom
  // edge climbs to the left is on a wall facing left, like the drawn houses' doors; one climbing to the right is on a wall
  // facing right, and is drawn mirrored. Sizes are the drawn houses' (the Classic's door), at the Custom house's size.
  // One both cars share stands open while either is home: a wide one as two bays with a slim post between them.
  const shared = oneDoor(c), onPic = (q) => {
    const px = ([u, v]) => [x + w * u / 100, y + h * v / 100];
    return q && { bl: px(q.bl), br: px(q.br), tl: px(q.tl), tr: px(q.tr), mirror: q.br[1] < q.bl[1] };
  };
  // whether point p is inside polygon q
  const inside = (p, q) => q.reduce((o, a, i) => {
    const b = q[(i + 1) % q.length];
    return (a[1] > p[1]) !== (b[1] > p[1]) && p[0] < a[0] + (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) ? !o : o;
  }, false);
  // the open garage: [its bay, the car parked in it], none without withCar (No Car, or the other car's half of a shared one)
  const garage = (n, withCar, pic, body) => {
    const d = onPic(bayQuad(c, n, ratio));
    const cx = (d.bl[0] + d.br[0]) / 2, mx = (p) => [2 * cx - p[0], p[1]];
    const [bl, br, tl, tr] = d.mirror ? [mx(d.br), mx(d.bl), mx(d.tr), mx(d.tl)] : [d.bl, d.br, d.tl, d.tr];
    const k = SIZE, add = (p, v, t = 1) => [p[0] + v[0] * t, p[1] + v[1] * t], P = (q) => q.map((p) => f1(p[0]) + ',' + f1(p[1])).join(' ');
    // a metre into the house as the drawn houses see it (turned 40 degrees, from 15 degrees up): through a wall facing left,
    // or (mirrored) through one facing right; and up the jambs
    const deep = d.mirror ? [0.6428 * 49 * k, -0.1983 * 49 * k] : [0.766 * 49 * k, -0.1664 * 49 * k], far = (p) => add(p, deep, 7.4), upL = [(tl[0] - bl[0]) * 1.6, (tl[1] - bl[1]) * 1.6], upR = [(tr[0] - br[0]) * 1.6, (tr[1] - br[1]) * 1.6];
    const id = `eh-gd${n}`, door = P([bl, br, tr, tl]), g0 = add(bl, [tl[0] - bl[0], tl[1] - bl[1]], 0.4), g1 = add(g0, deep, 3.2);
    const inside = `<clipPath id="${id}"><polygon points="${door}"/></clipPath><polygon points="${door}" fill="#0b0c0d"/><g clip-path="url(#${id})">`
      + `<polygon points="${P([bl, br, far(br), far(bl)])}" fill="#1c1d20"/>`
      + `<linearGradient id="${id}w" gradientUnits="userSpaceOnUse" x1="${f1(g0[0])}" y1="${f1(g0[1])}" x2="${f1(g1[0])}" y2="${f1(g1[1])}"><stop offset="0" stop-color="#2b2c31"/><stop offset="1" stop-color="#131417"/></linearGradient>`
      + `<polygon points="${P([bl, far(bl), add(far(bl), upL), add(bl, upL)])}" fill="url(#${id}w)"/>`
      + `<polygon points="${P([far(bl), far(br), add(far(br), upR), add(far(bl), upL)])}" fill="#101113"/></g>`;
    // the bay and its frame darken at night as the picture does (the car as the car picture does); the frame is under the car
    const dim = (s) => `<g style="filter:brightness(${(1 - 0.55 * dark).toFixed(2)})">${s}</g>`;
    const frame = dim(`<polygon points="${door}" fill="none" stroke="#4a4c52" stroke-width="1.4" stroke-linejoin="round"/>`);
    const wrap = (s) => `<g${d.mirror ? ` transform="translate(${f1(2 * cx)} 0) scale(-1 1)"` : ''}>${s}</g>`;
    if (!withCar) return [wrap(dim(inside) + frame), ''];
    // the car, placed from the door's bottom middle as on the Classic (its door's at 323.7,464.1), at the car's Size (the
    // generic car standing in for the car's own picture at its normal size). The generic car keeps its tail where the
    // Classic's is and its far rear tyre on the floor (414,488 on the Classic at its normal size; the floor falls 0.348 a
    // pixel to the right there). The car's tail follows this door's sill: sheared to it about the door's foot. Its picture
    // is cut off just behind the Classic's far jamb, so where that cut would show in this door it moves along the floor to
    // keep the cut just behind the far jamb, all the way up the car (worked out where the moved car stands: a few rounds,
    // each moving it by what the last one left). An own picture is then moved by its Move Across, straight across the way
    // it says.
    const pct = (v, normal) => (blank(v) ? normal : Number(v)), size = Math.max(10, Math.min(400, pct(c[`car${n}_picture_size`], 100))) / 100;
    const s = !pic && c[`car${n}`] === 'custom' ? 1 : size;
    const slope = (br[1] - bl[1]) / (br[0] - bl[0]), bm0 = [(bl[0] + br[0]) / 2, (bl[1] + br[1]) / 2];
    const G = body === 'suv' ? ['@@SUV@@', 271, 143, 178] : ['@@SEDAN@@', 272, 142, 152], ur = G[1] + G[2] * s;
    const sk = Math.max(-0.25, Math.min(0.25, slope - 0.348));
    // where the picture's cut stands before moving: across, and down at the far rear tyre; and the far side of the cut at
    // height y (the jamb, and straight down below its foot)
    const xr = bm0[0] + (ur - 323.7) * k, yr = bm0[1] + (23.9 + (ur - 414) * 0.348 + sk * (ur - 323.7)) * k, tall = G[3] * k * s;
    const jamb = (y) => (y >= br[1] ? br[0] : br[0] + (tr[0] - br[0]) * (br[1] - Math.max(y, tr[1])) / (br[1] - tr[1]));
    let slide = 0;
    for (let i = 0; i < 6 && !pic; i++) { const y = yr + slide * slope; slide = Math.max(0, 5.2 * k * s + Math.max(jamb(y - tall), jamb(y)) - xr); }
    const bm = [bm0[0] + slide, bm0[1] + slide * slope], onDoor = (u, v) => [bm[0] + (u - 323.7) * k, bm[1] + (v - 464.1) * k];
    const g = onDoor(G[1], 488 + (ur - 414) * 0.348 - G[3] * s), own = onDoor(271.5, 486.4);
    const across = pic ? pct(c[`car${n}_picture_x`], 0) : 0, mv = d.mirror ? -across : across;
    const car = (mv ? `<g transform="translate(${f1(mv)} 0)">` : '<g>') + (Math.abs(sk) < 0.005 ? '<g>' : `<g transform="matrix(1 ${sk.toFixed(4)} 0 1 0 ${f1(-sk * bm[0])})">`)
      + (pic ? pic(own[0] - across, own[1], false, k)
        : `<image href="${G[0]}" x="${f1(g[0])}" y="${f1(g[1])}" width="${f1(G[2] * k * s)}" height="${f1(G[3] * k * s)}" preserveAspectRatio="none" style="filter:brightness(${(1 - 0.45 * dark).toFixed(2)})"/>`) + '</g></g>';
    // its shade on the ground in front, under the car's part of the sill, thrown out from a wall facing left (or right)
    const sill = (u) => { const t = Math.max(0, Math.min(1, (u - bl[0]) / (br[0] - bl[0]))); return add(bl, [br[0] - bl[0], br[1] - bl[1]], t); };
    const left = pic ? own[0] + mv : g[0], sa = sill(left + 16.9 * k * s), sb = sill(left + 137.8 * k * s);
    const out = d.mirror ? [-53.9 * k, 18.1 * k] : [-64.2 * k, 15.2 * k];
    const shade = `<polygon points="${P([add(sb, out), sb, sa, add(sa, out)])}" fill="#000000" opacity=".55" filter="url(#eh-soft2)"/>`;
    return [wrap(dim(inside + shade) + frame),
      wrap(`<clipPath id="${id}c"><polygon points="${P([tl, tr, br, [br[0], br[1] + 400], [bl[0], bl[1] + 400], bl])}"/></clipPath><g clip-path="url(#${id}c)">${car}</g>`)];
  };
  // The card's wall charger on the picture, if asked for: centred on its spot, facing either wall (the left one turns it
  // round). It needs no conduit: when the car is plugged in, its cable hangs from it and the charge runs along it.
  // n: '' for the first car and its charger, '2' for the second.
  const bay = (n) => {
    const car = 'car' + n, ch = 'charger' + n, spotC = at[car], spotW = at[ch];
    const wcOn = !!c[ch + '_show'] && (n ? !!c.charger2_add : !c.charger_none && c.car !== 'none'), wcK = size(ch + '_size'), wcF = c[ch + '_facing'] === 'left' ? -1 : 1;
    const wcG = `translate(${spotW.join(' ')}) scale(${(wcF * wcK).toFixed(3)} ${wcK.toFixed(3)}) translate(-254 -349.5)`;
    const wcPt = (u, v) => [spotW[0] + wcF * wcK * (u - 254), spotW[1] + wcK * (v - 349.5)];
    const d = onPic(shared || doorQuad(c, n)), inGarage = !!d, wcIn = inGarage && wcOn && inside(spotW, [d.bl, d.br, d.tr, d.tl]);
    // plugged in, the cable runs as a real one does: straight down from the charger, round at the floor, up beside the car and over
    // into its plug, which stands out of the car's charge port (Plug Out, Plug Down: it turns round with the charger) toward the
    // charger (turned to the wall when the port is nearly straight below it). The floor is where the stowed cable hangs to, falling away
    // from the wall as the drawn houses' floors do; in a garage the cable stays above the foot of the door.
    const plugAt = (k, i) => (blank(c[`${ch}_plug_${k}`]) ? PLUG[ch][i] : Math.max(-100, Math.min(100, Number(c[`${ch}_plug_${k}`])))) / 100;
    const plug = [spotW[0] + wcF * w * plugAt('out', 0), spotW[1] + h * plugAt('down', 1)];
    const top = wcPt(252.8, 366.2), side = plug[0] === top[0] ? wcF : Math.sign(plug[0] - top[0]);
    const turn = side * wcK * Math.max(0.35, Math.min(1, Math.abs(plug[0] - top[0]) / (17 * wcK))), tail = [plug[0] + HANDLE_END[0] * turn, plug[1] + HANDLE_END[1] * wcK];
    const cableD = (() => {
      const pt = (x, y) => `${f1(x)} ${f1(y)}`, span = tail[0] - top[0], over = Math.sign(span) * Math.min(11 * wcK, Math.abs(span) * 0.42);
      const leg = tail[0] - over, half = (leg - top[0]) / 2, mid = top[0] + half, foot = wcIn && Math.max(0, Math.min(1, (mid - d.bl[0]) / (d.br[0] - d.bl[0])));
      const floor = Math.min(spotW[1] + 68 * wcK + 0.3 * Math.abs(half), wcIn ? d.bl[1] + (d.br[1] - d.bl[1]) * foot - 3 * wcK : Infinity), low = Math.max(Math.max(top[1], tail[1]) + 12 * wcK, floor);
      // it comes up at leg, beside the car, and goes over from rise on; a port close to the floor leaves no room for that, and it leans into the plug
      const tall = low - tail[1], rise = tail[1] + Math.min(20 * wcK, tall * 0.5), lean = over * 0.9 * Math.max(0, 1 - tall / (28 * wcK));
      return `M${pt(...top)} C${pt(top[0], top[1] + (low - top[1]) * 0.85)} ${pt(mid - half * 0.6, low)} ${pt(mid, low)} C${pt(mid + half * 0.6, low)} ${pt(leg - lean, low - (low - rise) * 0.4)} ${pt(leg, rise)}`
        + ` C${pt(leg + lean * 0.6, rise - (rise - tail[1]) * 0.62)} ${pt(tail[0] + HANDLE_END[2] * over / 11, tail[1] + HANDLE_END[3] * Math.abs(over) / 11)} ${pt(...tail)}`;
    })();
    // the handle, over the charge running along the cable, darker at night as the car beside it is
    const grip = `<g transform="translate(${f1(plug[0])} ${f1(plug[1])}) scale(${turn.toFixed(3)} ${wcK.toFixed(3)})" style="filter:brightness(${(1 - 0.4 * dark).toFixed(2)})">${HANDLE}</g>`;
    // the line that is not drawn keeps the shadow of a narrow loop whole (its filter reaches as far as the shape is wide)
    const wide = [Math.min(top[0], tail[0]) - 14 * wcK, Math.max(top[0], tail[0]) + 14 * wcK], castOf = `fill="none" stroke="#000000" stroke-linecap="round" stroke-linejoin="round"`;
    const cable = (plugged) => (plugged
      ? `<g filter="url(#eh-soft3)"><path d="M${f1(wide[0])} ${f1(top[1])} H${f1(wide[1])}" fill="none"/><path d="${cableD} L${f1(plug[0])} ${f1(plug[1])}" ${castOf} stroke-opacity=".6" stroke-width="${f1(5.7 * wcK)}" transform="translate(0.8 1.6)"/></g>` + chargeCord(cableD, wcK)
      : `<g transform="${wcG}"><g filter="url(#eh-soft3)"><path d="M238 366H280" fill="none"/><path d="${hung}" ${castOf} stroke-opacity=".55" stroke-width="5" transform="translate(2.5 1.5)"/></g>${chargeCord(hung, 1, wcF)}</g>`);
    const [place, bare, full, hung] = CHARGERS[wcF < 0 ? 1 : 0];
    const unit = (plugged, led) => `<g transform="${wcG}"><image filter="url(#eh-wcsh)" href="${plugged ? bare : full}" ${place} preserveAspectRatio="none"/>@@LIGHT@@</g>`;
    const flowed = (flow) => flow.replace(/style="--o:/g, `style="stroke-width:${f1(CHARGE_CORD * wcK)}px;--o:`);
    // the car has no conduit: with the charger on the picture it charges through the charger's cable, without it the
    // charging shows in its label and the status column only. With a garage door it parks in the garage (bay: drawn under
    // the conduits, the meter and the charger, as the drawn houses' garages are), otherwise its own picture stands at its
    // spot. A charger whose spot is inside the door's opening hangs in the garage: it shows only while the door is open,
    // that is while the car is home, or with No Car (wcOnly) the garage stands open and empty, as on the drawn houses.
    // Such a charger is drawn with the garage, as the drawn houses draw theirs: over the bay and under the car, the charger
    // and its stowed cable cut to the opening, the plugged cable and its charge running to the car.
    const open = ([here, , , wcOnly]) => inGarage && (here || (!!wcOnly && wcIn));
    // while it is shut, a Garage Door Style other than Default draws the door on the picture's, darkened at night as the
    // picture is (the picture's own door shows for Default); the card's own doors lit by day as on the drawn houses. The
    // second door only while the second car or charger is on, as the editor shows its corners only then
    const shut = () => {
      if (!inGarage || !DOOR_STYLES.includes(c.garage_door_style) || (n && (shared || (!c.car2_add && !c.charger2_add)))) return '';
      const q = [d.bl, d.br, d.tr, d.tl], s = doorStyle(c.garage_door_style, q, ...doorSize(q, SIZE, d.mirror), `eh-gs${n}`, pics.door);
      return s && `<g style="filter:brightness(${((c.garage_door_style === 'custom' ? 1 : DOOR_DAY) * (1 - 0.55 * dark)).toFixed(2)})">${s}</g>`;
    };
    const cut = (s) => `<clipPath id="eh-gd${n}o"><polygon points="${[d.bl, d.br, d.tr, d.tl].map((p) => f1(p[0]) + ',' + f1(p[1])).join(' ')}"/></clipPath><g clip-path="url(#eh-gd${n}o)">${s}</g>`;
    const inner = (plugged, flow, led) => (plugged ? cable(true) + flowed(flow) + cut(unit(true, led)) + grip : cut(cable(false) + unit(false, led)));
    return { carD: wcOn ? cableD : 'M0 0', open, shut,
      // the open garage: its bay, the charger hung in it, its car
      bay: ([here, pic, body, , plugged, flow, led]) => { const [back, car] = garage(n, here, pic, body); return [back, wcIn ? inner(here && plugged, flow, led) : '', car]; },
      car: (here, plugged, flow, led, pic, body) => (wcIn || !wcOn ? '' : here && plugged ? cable(true) + flowed(flow) + unit(true, led) + grip : cable(false) + unit(false, led))
        + (here && pic && !inGarage ? pic(...spotC, true) : '') };
  };
  const thin = `<style>.eh-pic .pipe { stroke-width: ${f1(5 * SIZE)}; } .eh-pic .flow path { stroke-width: ${f1(5 * SIZE)}px; }</style>`;
  // the labels' lines, each from its own point up (or down) to its text, and the side of the line the text sits on (1 = left)
  const LABEL = { home: 'home', solar: 'solar', ev: 'car', ev2: 'car2', batt: 'battery', grid: 'grid' };
  const shown = ['home', 'grid', ...(has.solar ? ['solar'] : []), ...(has.battery ? ['batt'] : []), ...(c.car_plugged_in || c.car_location || c.car_power ? ['ev'] : []),
    ...(c.car2_add && (c.car2_plugged_in || c.car2_location || c.car2_power) ? ['ev2'] : [])];
  const lines = Object.fromEntries(shown.map((k) => {
    const n = LABEL[k], mid = k === 'ev' ? doorMid(c, '', ratio) : k === 'ev2' ? doorMid(c, '2', ratio) : null, d = mid ? [...mid, LABEL_AT[n][2]] : LABEL_AT[n], down = k === 'grid' || k === 'batt' ? 42 : 0;
    return [k, [+(x + w * part(c[`label_${n}_x`], d[0])).toFixed(1), +(y + h * part(c[`label_${n}_y`], d[1])).toFixed(1), +(Math.min(618, 660 * part(c[`label_${n}_text`], d[2])) + down).toFixed(1), c[`label_${n}_side`] === 'left' ? 1 : 0]];
  }));
  const image = (p, style) => `<image href="${p.url}" x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" preserveAspectRatio="xMidYMid meet" style="${style}"/>`;
  const night = pics.night && pics.night.w > 0 ? pics.night : null;
  const pic = () => image(day, night ? '' : `filter:brightness(${(1 - 0.55 * dark).toFixed(2)})`) + (night && dark > 0 ? image(night, `opacity:${dark.toFixed(2)}`) : '');
  // The meter box: the drawn houses' own, on a wall facing right (the Classic's) or left (the Modern's), its face centred on
  // the meter's spot and drawn over the conduits, its shadow under them
  const mk = (window.__energyHouse.houses || {})[c.meter_facing === 'left' ? 'modern' : 'classic'] || {}, mK = size('meter_size');
  const meterAt = (svg) => (mk.meterAt && svg ? `<g transform="translate(${at.meter.join(' ')}) scale(${mK.toFixed(4)}) translate(${-mk.meterAt[0]} ${-mk.meterAt[1]})">${svg}</g>` : '');
  // Grid Status: while the grid is down an X breaks the grid conduit on its first run, 60 percent of the way from the grid's
  // spot, or nearer the spot where that would put it on the meter (none where it cannot get clear of the meter). The
  // picture's own ground is not known, so the X lies on a stand-in ground seen as the drawn houses see theirs (from about
  // 20 degrees up), turned so that the conduit runs along it, with the drawn houses' sizes (metres): two bars at 45
  // degrees to the conduit, their tops (--gxt) and the sides that face the viewer (--gxs).
  const gq = route('grid', true).match(/-?[0-9]+([.][0-9]+)?/g).map(Number), gL = Math.hypot(gq[2] - gq[0], gq[3] - gq[1]);
  const gd = gq[2] < gq[0] ? -1 : 1, GS = 0.34, GK = 52 * SIZE, th = Math.atan2(gd * (gq[3] - gq[1]) / GS, gd * (gq[2] - gq[0]));
  const GU = [GK * Math.cos(th), GK * GS * Math.sin(th)], GV = [GK * Math.sin(th), -GK * GS * Math.cos(th)], GUP = GK * Math.sqrt(1 - GS * GS);
  const gPoly = (q) => `<polygon points="${q.map((p) => f1(p[0]) + ',' + f1(p[1])).join(' ')}"/>`;
  const gArea = (q) => q.reduce((t, p, i) => t + p[0] * q[(i + 1) % q.length][1] - q[(i + 1) % q.length][0] * p[1], 0);
  const [XA, XT, XH, XG] = [0.42, 0.1, 0.06, 0.62], XR = Math.SQRT1_2, GB = XG * Math.hypot(GU[0], GU[1]), GR = 6.5 * SIZE;
  const xAt = (t) => {             // the X t of the way along the first run: its tops, its sides, and all its shapes
    const X0 = gq[0] + (gq[2] - gq[0]) * t, Y0 = gq[1] + (gq[3] - gq[1]) * t, x = { top: '', side: '', shapes: [] };
    const gAt = (a, b, z) => [X0 + a * GU[0] + b * GV[0], Y0 + a * GU[1] + b * GV[1] - z * GUP];
    for (const [ax, ay] of [[XR, XR], [XR, -XR]]) {
      const c = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([p, q]) => [p * ax * XA - q * ay * XT / 2, p * ay * XA + q * ax * XT / 2]);
      const top = c.map(([p, q]) => gAt(p, q, XH)), up = gArea(top);
      c.forEach(([p0, q0], i) => {
        const [p1, q1] = c[(i + 1) % 4], side = [gAt(p0, q0, 0), gAt(p1, q1, 0), gAt(p1, q1, XH), gAt(p0, q0, XH)];
        if (gArea(side) * up > 0) { x.side += gPoly(side); x.shapes.push(side); }
      });
      x.top += gPoly(top); x.shapes.push(top);
    }
    return x;
  };
  // the meter's box on the picture (it is drawn over the X), from its drawing's corners
  const mPts = (String(mk.meter || '').match(/points="[^"]*"/g) || []).flatMap((p) => (p.match(/-?[0-9]+([.][0-9]+)?/g) || []).map(Number));
  const mXs = mPts.filter((_, i) => i % 2 === 0).map((v) => at.meter[0] + (v - mk.meterAt[0]) * mK);
  const mYs = mPts.filter((_, i) => i % 2 === 1).map((v) => at.meter[1] + (v - mk.meterAt[1]) * mK);
  const mBox = mXs.length && mk.meterAt ? [Math.min(...mXs) - GR, Math.min(...mYs) - GR, Math.max(...mXs) + GR, Math.max(...mYs) + GR] : null;
  const offMeter = (x) => {
    if (!mBox) return true;
    const xs = x.shapes.flat().map((p) => p[0]), ys = x.shapes.flat().map((p) => p[1]);
    return Math.max(...xs) < mBox[0] || Math.min(...xs) > mBox[2] || Math.max(...ys) < mBox[1] || Math.min(...ys) > mBox[3];
  };
  let gT = 0.6;
  while (gT > 0.05 && !offMeter(xAt(gT))) gT -= 0.05;
  const { top: xTop, side: xSide, shapes: xShapes } = xAt(gT), xFree = offMeter(xAt(gT));
  // the grid line in two pieces, each ending clear of the X (GR from it, its round end included): at least GB each way
  // from the X's middle, further where the X reaches further, past a bend if need be
  const gPts = [];
  for (let i = 0; i + 1 < gq.length; i += 2) gPts.push([gq[i], gq[i + 1]]);
  const gCum = gPts.map((p, i) => (i ? Math.hypot(p[0] - gPts[i - 1][0], p[1] - gPts[i - 1][1]) : 0));
  gCum.forEach((v, i) => { if (i) gCum[i] += gCum[i - 1]; });
  const gTot = gCum[gCum.length - 1], gMid = gT * gL;
  const gAtLen = (d) => {
    let i = 1;
    while (i < gPts.length - 1 && gCum[i] < d) i++;
    const p = gPts[i - 1], q = gPts[i], t = Math.max(0, Math.min(1, (d - gCum[i - 1]) / (gCum[i] - gCum[i - 1] || 1)));
    return [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t];
  };
  const gSeg = (p, a, b) => {
    const dx = b[0] - a[0], dy = b[1] - a[1], t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy || 1)));
    return Math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy);
  };
  const gIn = inside;
  const gClear = (d) => { const p = gAtLen(d); return xShapes.every((q) => !gIn(p, q) && q.every((a, i) => gSeg(p, a, q[(i + 1) % q.length]) >= GR)); };
  let gNear = gMid - GB, gFar = gMid + GB;
  while (gNear > 0 && !gClear(gNear)) gNear -= 1;
  while (gFar < gTot && !gClear(gFar)) gFar += 1;
  const gCut = (d0, d1) => {
    const p = [gAtLen(d0), ...gPts.filter((_, i) => gCum[i] > d0 && gCum[i] < d1), gAtLen(d1)];
    return d1 - d0 < 1 ? '' : `<path class="pipe" d="M${p.map((v) => f1(v[0]) + ' ' + f1(v[1])).join(' L')}"/>`;
  };
  // (with the grid spot on the meter there is no line to break: no X either)
  const gHas = gTot >= 1 && xFree, gridBroken = gHas ? gCut(0, gNear) + gCut(gFar, gTot) : pipe('grid');
  // Where the pulses stand on each conduit (lead, by its path; the drawing's flow() reads it): how far along it the pulse is
  // that leaves the meter, counted from the edge of the meter's box, which hides the rest. The home's conduits side by side
  // take each bend a little shorter or longer than the first one does, so the others' pulses are placed run by run, each
  // level with the first one's: at the same place across on a run that goes mostly across, at the same height on one that goes
  // mostly up or down. ([the run, its place] each; the runs reach a little over the bends, so no gap shows there.) They start
  // where the first one comes out of the box, on that run, or a little before it, where that brings them closer to the box
  // (and go just under it, if they can): drawn from the meter's middle, a bend under the box would show beside it.
  const lead = {}, mFaces = mBox ? mk.meter.match(/points="[^"]*"/g).map((p) => p.match(/-?[0-9]+([.][0-9]+)?/g).map(Number)
    .reduce((q, v, i, a) => (i % 2 ? [...q, [at.meter[0] + (a[i - 1] - mk.meterAt[0]) * mK, at.meter[1] + (v - mk.meterAt[1]) * mK]] : q), [])) : [];
  const runs = (d) => {            // a path's runs: [from, its length, its direction, how far along the path it starts]
    const n = d.match(/-?[0-9]+([.][0-9]+)?/g).map(Number), out = [];
    for (let i = 0, s = 0; i + 3 < n.length; i += 2) {
      const l = Math.hypot(n[i + 2] - n[i], n[i + 3] - n[i + 1]);
      out.push([[n[i], n[i + 1]], l, [(n[i + 2] - n[i]) / (l || 1), (n[i + 3] - n[i + 1]) / (l || 1)], s]);
      s += l;
    }
    return out;
  };
  const inBox = (p) => mFaces.some((q) => inside(p, q)), home = [route('home', false)];
  for (const k of ['home', 'solar', 'battery', 'grid']) {
    const r = runs(route(k, false));
    let hid = 0;
    for (const [p, l, u, s] of r) for (let t = 0; t <= l; t += 0.5) if (s + t - hid < 2 && inBox([p[0] + u[0] * t, p[1] + u[1] * t])) hid = s + t;
    lead[route(k, true)] = r.reduce((t, v) => t + v[1], 0) - hid;
    lead[route(k, false)] = hid;
    if (k === 'home') for (const o of [6, -6]) {
      const m = Math.max(0, r.findIndex(([, l, , s]) => hid < s + l)), d = route(k, false, o, m), [q, long, v] = runs(d)[0], [e, , eu, es] = r[m];
      const on1 = (t) => [q[0] + v[0] * t, q[1] + v[1] * t], out = [0, 1].map((i) => e[i] + eu[i] * (hid - es));      // out: where the first comes out
      const gap = (t) => (inBox(on1(t)) ? 0 : Math.min(...mFaces.flatMap((f) => f.map((c, i) => gSeg(on1(t), c, f[(i + 1) % f.length])))));
      const lvl = Math.max(-30, Math.min(long, (out[0] - q[0]) * v[0] + (out[1] - q[1]) * v[1])), back = [];
      for (let t = lvl; t >= Math.max(-30, lvl - 30); t -= 0.5) back.push([t, gap(t) + (lvl - t) * 0.35]);
      let t0 = back.reduce((c, b) => (b[1] < c[1] ? b : c))[0];
      for (let n = 0; n < 8 && inBox(on1(t0 - 0.5)); n++) t0 -= 0.5;
      home.push(d.replace(/^M[^L]*/, `M${on1(t0).map(f1).join(' ')} `));
      const side = runs(home[home.length - 1]);
      const over = (a, b) => { const c = a[2][0] * b[2][0] + a[2][1] * b[2][1]; return Math.min(4, 2.5 * SIZE * Math.sqrt(Math.max(0, 1 - c) / Math.max(0.01, 1 + c))); };
      lead[home[home.length - 1]] = side.map(([p, l, u], i) => {
        const [p0, l0, u0, s0] = r[m + i], j = Math.abs(u0[0]) >= Math.abs(u0[1]) ? 0 : 1, a = i ? over(side[i - 1], side[i]) : 0, b = l + (i + 1 < side.length ? over(side[i], side[i + 1]) : 0);
        const on = (t) => `${f1(p[0] + u[0] * t)} ${f1(p[1] + u[1] * t)}`;
        return [`M${on(-a)} L${on(b)}`, hid - s0 - l0 / 2 + (p0[j] + u0[j] * l0 / 2 - p[j]) / (u[j] || 1) + a];   // level halfway along
      });
    }
  }
  const pipesOf = (gridPipe) => meterAt(mk.meterShadow) + gridPipe + pipe('home') + (has.solar ? pipe('solar') : '') + (has.battery ? pipe('battery') : '');
  const note = ok || day.loading ? '' : day.url ? 'This picture could not be loaded' : 'Add a picture of your house in the card settings';
  // The garages, under everything else on the picture. Every shut door is drawn before any open garage, so one that overlaps
  // the other shows open while its car is in. A shared one opens for either car (for a charger in it alone only without any
  // car), and is drawn in layers: both bays, both chargers, both cars; one too narrow for two cars has one bay, for the car
  // that is home (if both are, the second and its charger only).
  const b1 = bay(''), b2 = bay('2'), carless = (c.car_none || c.car === 'none') && !c.car2_add;
  const bays = (a, b) => {
    const o1 = b1.open(a), o2 = b2.open(b);
    if (!shared) return (o1 ? '' : b1.shut()) + (o2 ? '' : b2.shut()) + (o1 ? b1.bay(a).join('') : '') + (o2 ? b2.bay(b).join('') : '');
    if (!(a[0] || b[0] || (carless && (o1 || o2)))) return b1.shut();
    const g1 = b1.bay(a), g2 = b2.bay(b);
    if (wideDoor(shared, ratio)) return g1.map((s, i) => s + g2[i]).join('');
    const [back, , car] = b[0] ? g2 : g1;
    return back + (a[0] && b[0] ? '' : g1[1]) + g2[1] + car;
  };
  const none = { view: '', bat: '', back: '', pv2: '', panes2: '', front: '', inside: '', closed: '', frame: '', side: '', frames: '', panes: '', bars: '', roof: '', pv: '', band: '', pvd: '', slide: [0, 0], refl: '<g' };
  return { ...none, bare: true, lead, street: street ? 1 : 0,
    defs: thin + `<filter id="eh-cf" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="7"/></filter><mask id="eh-cm" maskUnits="userSpaceOnUse" x="${x}" y="${y}" width="${w}" height="${h}"><rect x="${x + 14}" y="${y + 14}" width="${w - 28}" height="${h - 28}" rx="10" fill="#fff" filter="url(#eh-cf)"/></mask>`
      + (mk.meterG || ''),
    ground: ok ? `<g mask="url(#eh-cm)">${pic()}</g>`
      : note ? `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="18" fill="#000" fill-opacity=".25" stroke="#fff" stroke-opacity=".35" stroke-width="2" stroke-dasharray="10 8"/><text x="${x + w / 2 + 40}" y="${y + h * 0.92}" text-anchor="middle" fill="#fff" font-size="18" font-weight="500">${note}</text>` : '',
    pipes: pipesOf(pipe('grid')), pipesX: pipesOf(gridBroken),
    gridX: gHas ? `<g style="fill:var(--gxt)" opacity=".5" filter="url(#eh-soft2)">${xTop}</g><g style="fill:var(--gxs)">${xSide}</g><g style="fill:var(--gxt)">${xTop}</g>` : '',
    pwOut: has.battery ? route('battery', true) : 'M0 0', pwIn: has.battery ? route('battery', false) : 'M0 0',
    // the battery: drawn by the card as on the drawn houses, then moved onto the picture (batAt), or not drawn at all
    pw3: street && batOn ? modern.pw3 : null, batAt,
    grid: [route('grid', true), route('grid', false)], home, solar: route('solar', true),
    meter: meterAt(mk.meter),
    // the cars, each with its charger, and their open garages ([here, its picture, its body, wcOnly, plugged, its charge, its
    // charger's light] for each car)
    car: b1.car, carD: b1.carD, car2: b2.car, carD2: b2.carD, bays,
    at: lines };
};
