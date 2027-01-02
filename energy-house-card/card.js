// Energy House card: the house with its live power flows, and the status column beside it.
// Built by build_card.py from the Energy page's own drawing code. The pictures and the drawing are separate resources
// (Home Assistant limits how much one stored resource holds); this one waits for them.
const VERSION = '__VERSION__';
const PARTS = (window.__energyHouse = window.__energyHouse || {});
const CSS = `__CSS__`;
// The charge bar's other animations ('Flow' is the drawing's own); -in while charging, -out while discharging. They only slide
// and fade, which the browser does by itself without drawing anything again.
const BAR_CSS = `
.es-bar i.sweep { background-color: transparent; }
.es-bar i.sweep::before { content: ''; position: absolute; inset: 0; background: currentColor; opacity: .35; }
.es-bar i.sweep::after { content: ''; position: absolute; inset: 0; border-radius: 3px;
  background: linear-gradient(90deg, transparent calc(100% - 40px), rgba(255, 255, 255, .85)) currentColor; animation: es-fill calc(var(--t, 2s) * 1.5) ease-in-out infinite; }
.es-bar i.sweep-out::after { animation-name: es-drain; }
@keyframes es-fill { 0% { transform: translateX(-100%); opacity: 1; } 70%, 85% { transform: translateX(0); opacity: 1; } 100% { transform: translateX(0); opacity: 0; } }
@keyframes es-drain { 0% { transform: translateX(0); opacity: 0; } 15%, 25% { transform: translateX(0); opacity: 1; } 95%, 100% { transform: translateX(-100%); opacity: 1; } }
.es-bar i.stripes::after { content: ''; position: absolute; inset: 0 auto 0 -23.094px; width: 2000px; background: repeating-linear-gradient(120deg, rgba(255, 255, 255, .55) 0 8px, transparent 8px 20px) 0 0 / 23.094px 100%;
  animation: es-stripes calc(var(--t, 2s) / 2) linear infinite; }
.es-bar i.stripes-out::after { animation-direction: reverse; }
@keyframes es-stripes { from { transform: translateX(0) rotate(var(--eh-tilt, 0deg)); } to { transform: translateX(23.094px) rotate(var(--eh-tilt, 0deg)); } }
.es-bar i.glow { animation: es-glow var(--t, 2s) ease-in-out infinite; }
@keyframes es-glow { 50% { opacity: .35; } }
.es-bar { position: relative; }
.es-bar b { position: absolute; top: -5px; bottom: -5px; width: 2px; margin-left: -1px; border-radius: 1px; background: #f5f5f5; box-shadow: 0 0 0 2px #141517; }
.eh-stat, .eh-links { display: contents; }
/* on a narrower card the status column keeps the room three suppliers' readings need side by side */
@container (900px < width <= 1370px) {
  #container { grid-template-columns: minmax(0, 1fr) max(33.3333%, 392px); }
  .es { padding-right: 20px; }
  .es-cell .es-node { left: 32px; right: 2px; }
  .es-cell .es-node .v { font-size: 22px; }
  .es-cell .es-node .n { font-size: 12px; letter-spacing: .2px; }
  .es-cell .es-node .s { font-size: 13px; }
}
/* Storm Watch, at the end of the System Status line, so nothing below it moves */
.es-storm { float: right; padding-right: 4px; color: #ffb020; letter-spacing: 0; white-space: nowrap; }
.es-storm svg { width: 11px; height: 14px; margin-right: 6px; vertical-align: -2px; fill: currentColor; }
.es-pw-row .r { margin-left: auto; color: #9b9b9b; font-size: 14px; line-height: 20px; }
/* Hide System Status: the house alone, in the middle of a sky as wide as the card, which keeps its height */
#container.alone { grid-template-areas: "scene" !important; grid-template-columns: 100% !important; }
.alone #panel { display: none; }
.alone #scene, .alone .eh-pic { -webkit-mask-image: none; mask-image: none; }
/* Firefox draws everything in a part with a mask again at every frame, the sliding pulses too. There the picture's fade into the
   status column is a strip of the card's own background laid over the edge of the picture instead. */
.eh-edge { display: none; }
.eh-out, .eh-out *, .eh-out *::after { animation: none !important; }
@supports (-moz-appearance: none) {
  .es-bar { --eh-tilt: .01deg; }      /* (pulses.js, TILT) */
  @container (width > 900px) {
    #container:not(.alone) #scene { mask-image: none; overflow: hidden; }
    #container:not(.alone) + .eh-edge { display: block; position: absolute; top: 0; bottom: 0; right: 33.3333%; width: 150px; background: __CARD__; pointer-events: none; mask-image: __EDGE__; }
  }
  @container (900px < width <= 1370px) { #container:not(.alone) + .eh-edge { right: max(33.3333%, 392px); } }
}
`;

// config key -> what it is. The drawing reads its sensors under these keys.
const POWER = ['solar_power', 'battery_power', 'grid_power', 'home_power', 'car_power', 'car2_power'];
const KEYS = [...POWER, 'battery_level', 'battery_reserve', 'month_energy', 'bill_cost', 'bill_forecast', 'grid_status', 'car_plugged_in', 'car_cable',
  'car_location', 'car_battery', 'car_range', 'car_charge_limit', 'car2_plugged_in', 'car2_cable', 'car2_location', 'car2_battery', 'car2_range', 'car2_charge_limit', 'sun', 'weather', 'storm_watch'];
const LABELS = {
  house: 'House', house_picture: 'House Picture', house_picture_night: 'House Picture (Night)',
  ...Object.fromEntries([['Solar', 'solar'], ['Home', 'home'], ['Battery', 'battery'], ['Grid', 'grid'], ['Car', 'car'], ['Meter Box', 'meter']].flatMap(([n, k]) => [[`spot_${k}_x`, `${n} Horizontal`], [`spot_${k}_y`, `${n} Vertical`]])),
  spot_car2_x: 'Second Car Horizontal', spot_car2_y: 'Second Car Vertical', meter_facing: 'Meter Box Faces', meter_size: 'Meter Box Size',
  garage_door: 'Garage Door', garage_door_2: 'Second Garage Door', garage_door_style: 'Garage Door Style', garage_door_picture: 'Your Garage Door Picture',
  ...Object.fromEntries(['Solar', 'Home', 'Battery', 'Grid'].map((n) => [`conduit_${n.toLowerCase()}`, `${n} Conduit Bends`])),
  solar_none: 'No Solar', battery_none: 'No Battery', car_none: 'No Car', charger_none: 'No Charger', solar_power: 'Solar Power', battery_name: 'Battery Model', battery_power: 'Battery Power', battery_level: 'Battery Level', grid_power: 'Grid Power', grid_status: 'Grid Status',
  bar_hide: 'Hide Charge Bar', bar_low: 'Low Color Below', bar_low_color: 'Low Color', bar_middle: 'Middle Color Below', bar_middle_color: 'Middle Color', bar_high_color: 'High Color',
  bar_reserve: 'Reserve Line', battery_reserve: 'Reserve Line Sensor',
  bar_charging: 'While Charging', bar_discharging: 'While Discharging',
  home_power: 'Home Power', month_energy: 'Energy This Month', bill_cost: 'Bill So Far', bill_forecast: 'Bill Forecast', car_name: 'Car Name',
  car: 'Car', car_picture: 'Car Picture', car_picture_port_open: 'Car Picture (Charge Port Open)', car_picture_size: 'Car Size', car_picture_x: 'Move Horizontally', car_picture_y: 'Move Vertically',
  charger_show: 'Wall Charger on House Picture', spot_charger_x: 'Charger Horizontal', spot_charger_y: 'Charger Vertical', charger_size: 'Charger Size', charger_facing: 'Charger Faces', charger_plug_out: 'Plug Horizontal', charger_plug_down: 'Plug Vertical',
  battery_show: 'Battery on House Picture', battery_facing: 'Battery Faces', battery_size: 'Battery Size',
  ...Object.fromEntries([['Solar', 'solar'], ['Home', 'home'], ['Battery', 'battery'], ['Grid', 'grid'], ['Car', 'car'], ['Second Car', 'car2']].flatMap(([n, k]) => [[`label_${k}_x`, `${n} Line End Horizontal`], [`label_${k}_y`, `${n} Line End Vertical`], [`label_${k}_text`, `${n} Text Vertical`], [`label_${k}_side`, `${n} Text Side`]])),
  car2_add: 'Add Second Car', charger2_add: 'Add Second Charger', car2: 'Car', car2_picture: 'Car Picture', car2_picture_port_open: 'Car Picture (Charge Port Open)', car2_picture_size: 'Car Size', car2_picture_x: 'Move Horizontally', car2_picture_y: 'Move Vertically', car2_name: 'Car Name',
  charger2_show: 'Wall Charger on House Picture', spot_charger2_x: 'Charger Horizontal', spot_charger2_y: 'Charger Vertical', charger2_size: 'Charger Size', charger2_facing: 'Charger Faces', charger2_plug_out: 'Plug Horizontal', charger2_plug_down: 'Plug Vertical',
  car2_power: 'Charging Power', car2_plugged_in: 'Charger: Vehicle Connected', car2_cable: 'Car: Charge Cable', car2_location: 'Car Location',
  car2_battery: 'Car Battery', car2_range: 'Car Range', car2_charge_limit: 'Charge Limit',
  car_power: 'Charging Power', car_plugged_in: 'Charger: Vehicle Connected', car_cable: 'Car: Charge Cable', car_location: 'Car Location',
  car_battery: 'Car Battery', car_range: 'Car Range', car_charge_limit: 'Charge Limit',
  sun: 'Sun', weather: 'Weather', storm_watch: 'Storm Watch Sensor',
  status_hide: 'Hide System Status',
  button_1_name: 'First Button Text', button_1_path: 'First Button Opens', button_2_name: 'Second Button Text', button_2_path: 'Second Button Opens',
};
// The houses in PARTS.houses. The first three are laid out like the homes in the Tesla app; Custom is the user's own picture. Anything else draws Classic.
const HOUSES = [['classic', 'Classic'], ['compound', 'Compound'], ['modern', 'Modern'], ['custom', 'Custom']].map(([value, label]) => ({ value, label }));
const CARS = [{ value: 'generic', label: 'Generic Sedan' }, { value: 'suv', label: 'Generic SUV' }, { value: 'custom', label: 'Custom' }];
// Garage Door Style: Default keeps each house's own door (door_styles.js draws the others); Custom is the user's picture
const DOOR_LOOKS = [['default', 'Default'], ['roller', 'Roller'], ['glass', 'Glass'], ['panel', 'Raised Panel'], ['flush', 'Flush'], ['carriage', 'Carriage'], ['custom', 'Custom']]
  .map(([value, label]) => ({ value, label }));
// No Car: the card draws as if it had no car sensors (no car, no car in the status column) but keeps the charger on its
// wall, its cable stowed. No Charger: no charger and no charging; the car is still drawn parked when it is home. Car: None
// (older settings) is both.
const noCar = (c) => !!c.car_none || c.car === 'none', noCharger = (c) => !!c.charger_none || c.car === 'none';
const CHARGER_KEYS = ['car_power', 'car_plugged_in', 'car_cable'];
const CAR_KEYS = ['car_power', 'car_plugged_in', 'car_cable', 'car_location', 'car_battery', 'car_range', 'car_charge_limit'];
// A second car and a second charger, where the house has room for them: Compound's second garage bay, or a Custom house.
const TWO = ['compound', 'custom'], two = (c) => TWO.includes(c.house || 'classic');
const car2On = (c) => two(c) && !!c.car2_add, charger2On = (c) => two(c) && !!c.charger2_add;
const CAR2_KEYS = CAR_KEYS.map((k) => k.replace('car_', 'car2_')), CHARGER2_KEYS = CHARGER_KEYS.map((k) => k.replace('car_', 'car2_'));
// Names offered for the battery; any other name can be typed in.
const BATTERIES = [
  ['Generic', 'Generic'], ['Powerwall 2', 'Tesla Powerwall 2'], ['Powerwall 3', 'Tesla Powerwall 3'], ['Ocean Pro', 'EcoFlow Ocean Pro'], ['aPower 2', 'FranklinWH aPower 2'],
  ['IQ Battery 5P', 'Enphase IQ Battery 5P'], ['IQ Battery 10C', 'Enphase IQ Battery 10C'],
  ['SolarEdge Nexis', 'SolarEdge Nexis'], ['Solix X1', 'Anker Solix X1'], ['SigenStor', 'Sigenergy SigenStor'],
].map(([value, label]) => ({ value, label }));
// The battery to draw: Powerwall 3 is part of the house drawing, the rest are in PARTS.units, any other name gets the plain one.
// None: a home without a battery, drawn without one.
const noBattery = (c) => !!c.battery_none || /^none$/i.test(String(c.battery_name || '').trim());
// The grid from Grid Status: 'outage' (marked red) or 'off' (amber: off-grid by choice), '' while it is connected or not known.
// An on/off sensor is off while the grid is down (on, for a problem sensor); an island status reads on_grid, off_grid,
// off_grid_intentional or off_grid_unintentional.
const gridDownOf = (c, hass) => {
  const s = c.grid_status && hass.states[c.grid_status];
  if (!s) return '';
  const v = String(s.state).toLowerCase();
  if (String(c.grid_status).startsWith('binary_sensor.')) return (s.attributes && s.attributes.device_class === 'problem' ? v === 'on' : v === 'off') ? 'outage' : '';
  if (/(^|_)intentional/.test(v)) return 'off';
  return /off.grid|island|outage|disconnected|^down$|^off$/.test(v) && !/^island_status_unknown$/.test(v) ? 'outage' : '';
};
// Charger: Vehicle Connected and Car: Charge Cable take an on/off sensor or a charging state (the car's, or a charger's status):
// charging, stopped, complete, waiting for the car and so on mean plugged in. Disconnected, idle, an error or anything else: not.
// A Tesla Wall Connector is 'ready' with a car on it; a Wallbox is 'Ready', with a capital, without one. A VIN is the car on it.
const onOff = (id) => String(id).startsWith('binary_sensor.');
const connected = (id, s) => {
  const v = String(s.state).toLowerCase().replace(/[^a-z0-9]+/g, '_');
  if (v === 'on' || onOff(id)) return v === 'on';
  if (/(dis|un)connect|unplug|(not|no)_?(ev_)?(connected|plugged|cable|vehicle|car)|unavail|^unknown|unspecif|invalid|^waiting_for_schedule$/.test(v)) return false;
  return s.state === 'ready' || /connect(ed|$)|plugged|^[a-hj-npr-z0-9]{17}$/.test(v) || (!/error|fault|idle|(^|_)no(t|_|charg)(?!_?(power$|full))/.test(v)
    && /charg(?!er)|wait|pending|start(?!_?up)|stop|complet|finish|done|reached|paus|suspend|prepar|schedul|negotiat|calibrat|conserv|no_?power$|(vehicle|ev|car)_detected|^vehicle_locked$|auth|insert|_end$|in_progress|^(sleep|active)_mode$|^(sae|iec|gb)(_|$)/.test(v));
};
const saysPlugged = (c, hass, key) => { const s = c[key] && hass.states[c[key]]; return !!s && connected(c[key], s); };
const saysOff = (c, hass, key) => { const s = c[key] && hass.states[c[key]]; return !!s && !['unknown', 'unavailable'].includes(s.state) && !connected(c[key], s); };
// Where a car ('car' or 'car2') is. Without a Car Location (Sentry USB has none), a car whose own charging state says plugged in
// while the charger has a car on it is home; so is one whose Car Location has no reading just now, by either kind of cable
// sensor.
const placeOf = (c, hass, car) => {
  const id = c[car + '_location'], at = id && (hass.states[id] || {}).state;
  if (at && at !== 'unknown' && at !== 'unavailable') return at;
  return (id || !onOff(c[car + '_cable'])) && saysPlugged(c, hass, car + '_cable') && saysPlugged(c, hass, car + '_plugged_in') ? 'home' : '';
};
// The same sensor in both settings is the car's own. Plugged in while that car is away, it is plugged in somewhere else: not
// here, and its power is not this home's.
const elsewhere = (c, hass, car) => c[car + '_plugged_in'] === c[car + '_cable'] && saysPlugged(c, hass, car + '_cable')
  && !['', 'home'].includes(placeOf(c, hass, car));
// The charger's own sensor says nothing is plugged in while the car is somewhere else: if there is a charging power, it is the
// car's own sensor's, at another charger.
const chargesAway = (c, hass, car) => {
  return c[car + '_plugged_in'] !== c[car + '_cable'] && saysOff(c, hass, car + '_plugged_in') && !['', 'home'].includes(placeOf(c, hass, car));
};
const pluggedIn = (c, hass, key) => saysPlugged(c, hass, key) && !elsewhere(c, hass, key.split('_')[0]);
// A battery is known by its name in the list, by that name with its maker's before it, as the list shows it, and by that one
// without the maker's ('Nexis').
const UNIT_FOR = new Map(BATTERIES.flatMap(({ value, label }) => [value, label, label.replace(/^[^ ]+ /, '')].map((n) => [n.toLowerCase(), value.toLowerCase()])));
const unitFor = (name) => {
  const key = UNIT_FOR.get(name.toLowerCase()) || name.toLowerCase();
  return /^(tesla )?powerwall( 3)?$/.test(key) ? undefined : (Object.prototype.hasOwnProperty.call(PARTS.units, key) && PARTS.units[key]) || PARTS.units.battery;
};
const HELP = {
  house: 'Optional - The house drawn on the card.',
  house_picture: 'Needed for Custom. Use a photo, or a cutout with a clear background.',
  house_picture_night: 'Optional - Shown after sunset. Leave empty to darken the House Picture.',
  ...Object.fromEntries(['solar', 'home', 'battery', 'grid', 'car', 'meter'].flatMap((n) => [[`spot_${n}_x`, 'Optional - From the left.'], [`spot_${n}_y`, 'Optional - From the top.']])),
  meter_facing: "Optional - The wall the meter box hangs on: the one facing left or the one facing right. The card draws it at the meter's spot, over the conduits.",
  meter_size: "Optional - The meter box's size.",
  garage_door: "Optional - The garage door's four corners: horizontal,vertical in percent, like 21,65 32,71 32,49 21,42. While the car is home, the card opens the door and parks the car inside.",
  garage_door_2: "Optional - The second car's garage door, the same way. For one wide door, enter the same corners: the cars park side by side. Do the same for a second charger that hangs in the first garage: the shut door then hides it.",
  garage_door_style: "Optional - How the garage door looks while it is shut. Default: the house's own (on Custom, the door in your picture). On a Custom house, the others need Garage Door set. With No Car, a garage with the charger in it stays open.",
  garage_door_picture: 'Needed for Custom. Your garage door seen straight on, shut, cut to its edges. The card fits it into the door.',
  ...Object.fromEntries(['solar', 'home', 'battery', 'grid'].map((n) => [`conduit_${n}`, 'Optional - Points the conduit bends at on its way to the meter, in order: horizontal,vertical in percent, like 40,30 45,60. Empty runs it straight.'])),
  battery_name: 'Optional - Sets the name and the battery drawn on the house. Pick one or type your own name.',
  solar_power: 'Needed to show solar power.',
  battery_power: 'Needed to show the battery charging and discharging. Discharging counts as positive.',
  battery_level: "Needed for the charge bar and the battery's percentage.",
  solar_none: 'Optional - For a home without solar panels: hides the panels, their wires and readings.',
  battery_none: 'Optional - For a home without a battery: hides the battery, its wire, its reading and the charge bar.',
  bar_hide: 'Optional - Hides the name, percentage and bar at the bottom of the card.',
  bar_low: 'Optional - Below this battery level, the bar shows the Low Color.',
  bar_low_color: 'Optional - The bar\'s color at a low battery level.',
  bar_middle: 'Optional - Between Low Color Below and this battery level, the bar shows the Middle Color.',
  bar_middle_color: 'Optional - The bar\'s color in between.',
  bar_high_color: 'Optional - The bar\'s color at Middle Color Below and above.',
  bar_reserve: 'Optional - Adds a line to the bar at this battery level.',
  battery_reserve: 'Optional - Moves the line with your battery\'s own reserve setting.',
  bar_charging: 'Optional - How the bar moves while the battery charges.',
  bar_discharging: 'Optional - How the bar moves while the battery discharges.',
  grid_power: 'Optional - Leave empty to work it out from Home Power.',
  grid_status: 'Optional - While the grid is down: crosses out the grid line (red for an outage, amber when off-grid by choice), hides the Grid label and says so in System Status.',
  home_power: 'Optional - Everything the house uses, the car included. Leave empty to work it out from Grid Power.',
  car: 'Optional - The car drawn at the house.',
  car_none: 'Optional - For a home without an electric car: hides the car, its readings and the charging sensors. The charger itself stays.',
  charger_none: 'Optional - For a home without a charger: hides the charger and its cable; the car is still shown parked at home.',
  car_picture: 'Needed for Custom. Use a cutout with a clear background, seen from behind.',
  car_picture_port_open: 'Optional - Shown while your car is plugged in at home. Use the same size and framing as the Car Picture, so the car stays in place.',
  car_picture_size: 'Optional - The car\'s size.',
  charger_show: "Optional - For a Custom house: draws the card's wall charger on the House Picture. When the car is plugged in, its cable hangs from the charger and plugs into the car, and turns round with the charger.",
  spot_charger_x: 'Optional - From the left.', spot_charger_y: 'Optional - From the top.', charger_size: "Optional - The charger's size.",
  charger_facing: 'Optional - The wall the charger hangs on: the one facing left or the one facing right.',
  charger_plug_out: 'Optional - How far out from the charger the charge port is, on the side the charger faces: percent of the picture width.',
  charger_plug_down: 'Optional - How far below the charger the charge port is: percent of the picture height.',
  battery_show: "Optional - For a Custom house: draws the card's battery on the House Picture, at the battery's spot. Needs Battery Power or Battery Level.",
  battery_facing: 'Optional - The wall the battery stands against: the one facing left or the one facing right.', battery_size: "Optional - The battery's size.",
  ...Object.fromEntries(['solar', 'home', 'battery', 'grid', 'car'].flatMap((n) => [[`label_${n}_x`, "Optional - Where the label's line touches the picture, from the left."],
    [`label_${n}_y`, "Optional - Where the label's line touches the picture, from the top."], [`label_${n}_text`, 'Optional - How far down the card the label sits.'],
    [`label_${n}_side`, "Optional - Which side of its line the label's text sits on."]])),
  car_picture_x: 'Optional - Higher moves it right, below 0 moves it left.',
  car_picture_y: 'Optional - Higher moves it down, below 0 moves it up.',
  car_name: 'Optional - The label on your car.',
  car_power: 'Needed to show charging.',
  car_plugged_in: "Needed to show a car plugged in. No charger sensor? Use the same one as in Car: Charge Cable.",
  car_cable: "Needed to tell your car from any other car on the charger. No cable sensor? Use your car's charging state.",
  car_location: 'Needed to show your car parked at home and, with Charger: Vehicle Connected, to leave out charging done elsewhere. Also needed to know it on the charger, unless Car: Charge Cable (under Charger) is its charging state.',
  car_battery: 'Optional - Shows how full the car is.',
  car_range: 'Optional - Range left, shown while charging.',
  car_charge_limit: 'Optional - Shown while charging.',
  car2_add: 'Optional - For Compound and Custom houses: a second car, in the second garage bay or at its own spot.',
  charger2_add: 'Optional - For Compound and Custom houses: a second wall charger, for the second car.',
  month_energy: 'Optional - Shown under Home.',
  bill_cost: 'Optional - Shown under Home, or under Grid while only the grid is in use.',
  bill_forecast: 'Optional - Shown under Grid while only the grid is in use.',
  status_hide: 'Optional - Shows the house alone, across the whole card. The status, the charge bar, the bill, Storm Watch and the buttons are hidden, and their settings with them.',
  sun: 'Optional - Sets day, dusk and night.',
  weather: 'Optional - Sets the clouds, rain and snow.',
  storm_watch: 'Optional - While this sensor is on, System Status shows Storm Watch Active.',
  button_1_name: 'Optional - The text on the button. It shows once it has a page to open.',
  button_1_path: 'Optional - The page the button opens.',
  button_2_name: 'Optional - The text on the button. It shows once it has a page to open.',
  button_2_path: 'Optional - The page the button opens.',
};
// the second car's and second charger's fields say what the first's do
for (const k of Object.keys(HELP)) { const k2 = k.replace(/^(spot_|label_)?(car|charger)_/, '$1$22_'); if (k2 !== k && !(k2 in HELP)) HELP[k2] = HELP[k]; }
Object.assign(HELP, { car2: HELP.car });

// The charge bar: its color at a charge level. A color is a name from Home Assistant's color picker or a hex code.
const colorOf = (v, normal) => (/^#[0-9a-f]{3,8}$/i.test(v) ? v : /^[a-z-]+$/.test(v || '') ? `var(--${v}-color, ${normal})` : normal);
const percentOf = (v, normal) => (v === undefined || v === null || v === '' || isNaN(v) ? normal : Number(v));
const barColor = (c) => (level) => (isNaN(level) ? '' : level < percentOf(c.bar_low, 20) ? colorOf(c.bar_low_color, '#ff453a')
  : level < percentOf(c.bar_middle, 50) ? colorOf(c.bar_middle_color, '#ffc107') : colorOf(c.bar_high_color, '#00e286'));
// The reserve line: where the reserve sensor says, else at the set charge; none without either.
const reserveOf = (c, hass) => {
  const at = percentOf(numOf(hass.states[c.battery_reserve]), percentOf(c.bar_reserve, NaN));
  return at >= 0 && at <= 100 ? at : null;
};
// Its animation: the chosen one's class names for 'in' (charging) or 'out' (discharging), none while the battery rests.
const MOVES = { flow: 'Flow', sweep: 'Fill Up', stripes: 'Stripes', glow: 'Glow', none: 'None' };
const movesFor = (names) => Object.entries({ ...MOVES, ...names }).map(([value, label]) => ({ value, label }));
const barMove = (c) => (dir) => {
  const set = dir === 'in' ? c.bar_charging : c.bar_discharging, move = MOVES[set] ? set : dir === 'in' ? 'sweep' : 'flow';
  return !dir || move === 'none' ? '' : move === 'flow' ? dir : `${move} ${move}-${dir}`;
};

const esc = (s) => String(s).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const unitOf = (s) => ((s && s.attributes) || {}).unit_of_measurement || '';
const numOf = (s) => (s ? parseFloat(s.state) : NaN);
const SCALE = { W: 1, kW: 1000, MW: 1e6 };
const IN_KWH = { Wh: 0.001, kWh: 1, MWh: 1000, GWh: 1e6 };
// a bill in whole units of its sensor's currency (dollars, if it has none): $42, -$12, €42, 42 kr (a currency's own way of
// writing is kept: making one is slow)
const MONEY = {};
const moneyOf = (s) => {
  const n = Math.round(numOf(s)) || 0, unit = unitOf(s), code = !unit || unit === '$' ? 'USD' : unit;
  if (isNaN(numOf(s))) return '';
  if (/^[A-Z]{3}$/.test(code)) return esc((MONEY[code] = MONEY[code] || new Intl.NumberFormat('en', { style: 'currency', currency: code, currencyDisplay: 'narrowSymbol', minimumFractionDigits: 0, maximumFractionDigits: 0, useGrouping: false })).format(n));
  return esc(code.length === 1 ? (n < 0 ? '-' : '') + code + Math.abs(n) : `${n} ${code}`);
};
const inWatts = (s, sign) => {
  const v = numOf(s) * (SCALE[unitOf(s)] || 1) * sign;
  return { state: isNaN(v) ? s.state : String(v), attributes: { unit_of_measurement: 'W' } };
};

const sunOf = (c, hass) => (hass.states[c.sun] || {}).attributes || {};
// Whether the sun passes north of the home at noon, as it does south of the tropics (and in them for part of the year):
// worked out from where it stands now. The drawing then follows it by way of the north.
const sunNorth = (c, hass) => {
  const rad = Math.PI / 180, { elevation, azimuth } = sunOf(c, hass), up = elevation * rad, lat = (hass.config || {}).latitude * rad;
  return Math.sin(lat) * Math.sin(up) + Math.cos(lat) * Math.cos(up) * Math.cos(azimuth * rad) > Math.sin(lat);
};

// The sky follows Home Assistant's own sun and weather; 'sun' and 'weather' in the card's YAML override them. Without
// weather.forecast_home it is the first weather Home Assistant has: the one found before (known) while it is still there; after
// a look that found none (known is null) there is none until the card looks again (_draw).
const anyWeather = (hass) => Object.keys(hass.states).find((id) => id.startsWith('weather.'));
const skyOf = (hass, config, known) => ({
  sun: config.sun || 'sun.sun',
  weather: config.weather || (hass.states['weather.forecast_home'] ? 'weather.forecast_home' : known && hass.states[known] ? known : known === null ? undefined : anyWeather(hass)),
});

// A battery, or solar with the sun well up, that is chosen but has no reading just now: a figure worked out from the other
// sensors would leave its power out, so it is not known. (A solar inverter sleeps while the sun is low: no reading is then
// no solar power.)
const lost = (c, hass) => ['battery_power', 'solar_power'].some((k) => c[k] && isNaN(numOf(hass.states[c[k]])) && (k === 'battery_power' || sunOf(c, hass).elevation >= 10));

// For sensors that count the other way, 'battery_invert: true' and 'grid_invert: true' can be set in the card's YAML.
// The sensors the drawing sees: the chosen ones under their config keys, all power in watts, importing and discharging positive.
const view = (hass, config) => {
  const out = {};
  for (const key of KEYS) {
    const s = config[key] && hass.states[config[key]], car = key.split('_')[0];
    if (/^car2?_location$/.test(key)) { if (placeOf(config, hass, car)) out[key] = { state: placeOf(config, hass, car), attributes: {} }; continue; }
    if (!s || (/^car2?_power$/.test(key) && (elsewhere(config, hass, car) || chargesAway(config, hass, car)))) continue;
    if (POWER.includes(key)) out[key] = inWatts(s, (key === 'battery_power' && config.battery_invert) || (key === 'grid_power' && config.grid_invert) ? -1 : 1);
    else if (/_(plugged_in|cable)$/.test(key)) out[key] = { state: pluggedIn(config, hass, key) ? 'on' : 'off', attributes: {} };
    else if (key === 'month_energy') out[key] = { state: String(numOf(s) * (IN_KWH[unitOf(s)] || 1)), attributes: {} };
    else out[key] = s;
  }
  // no home reading: what the sources put in is what the home uses (while the grid is down, without the grid's reading,
  // which need not be there); nothing is made up when none of them has a reading either, or when one is lost
  const down = gridDownOf(config, hass);
  let sure = !isNaN(numOf(out.home_power));      // whether it is all the home uses
  if (isNaN(numOf(out.home_power)) && (down || !isNaN(numOf(out.grid_power)))) {
    const from = ['solar_power', 'battery_power', ...(down ? [] : ['grid_power'])];
    const sum = from.reduce((t, k) => t + (numOf(out[k]) || 0), 0), set = from.filter((k) => config[k]);
    sure = !lost(config, hass) && set.some((k) => !isNaN(numOf(out[k])));
    if (!set.length || (!lost(config, hass) && set.some((k) => !isNaN(numOf(out[k]))))) out.home_power = { state: String(Math.max(0, sum)), attributes: { unit_of_measurement: 'W' } };
  }
  // One sensor in both plug settings says plugged in, and no Car Location says where: power far beyond all the home uses (the
  // car included) is not taken here.
  for (const car of ['car', 'car2']) {
    const w = numOf(out[car + '_power']), at = (hass.states[config[car + '_location']] || {}).state;
    if (sure && w >= 50 && numOf(out.home_power) < w / 2 && (!at || at === 'unknown' || at === 'unavailable')
      && config[car + '_plugged_in'] === config[car + '_cable'] && saysPlugged(config, hass, car + '_cable')) delete out[car + '_power'];
    // A charging power with no charger sensor to say a car is plugged in, or before it says so of a car that is home: one is.
    // It is this car, unless the car's own cable sensor says it is not plugged in. (Not where nothing says the car is home and
    // the power is far beyond all this home uses, or is given, or beyond any home charger while that is not known.)
    const plug = car + '_plugged_in', cable = car + '_cable', place = placeOf(config, hass, car), off = saysOff(config, hass, cable), on = { state: 'on', attributes: {} };
    const most = Math.max(...[['home_power'], ['solar_power', 'battery_power', ...(down ? [] : ['grid_power'])]].map((l) => l.reduce((t, k) => t + (numOf(out[k]) || 0), 0)));
    if (!place && (sure ? most < w / 2 : w > 25000)) continue;
    if (numOf(out[car + '_power']) >= 50 && !pluggedIn(config, hass, plug) && (saysOff(config, hass, plug) ? place === 'home' && !off : place === 'home' || !place)) {
      Object.assign(out, { [plug]: on, [car + '_location']: { state: 'home', attributes: {} } }, off ? {} : { [cable]: on });
    }
  }
  return out;
};

// The Custom house and car need their picture's size: it is looked up once, then every card draws again. The loaded picture
// is kept (img), so one that is not on the card yet shows at once when it is called for.
const PICTURES = {};
const pictureOf = (value, hass) => {
  const id = value && typeof value === 'object' ? value.media_content_id : value;
  if (!id || typeof id !== 'string') return null;
  if (PICTURES[id] && !(PICTURES[id].again < Date.now())) return PICTURES[id];
  const p = (PICTURES[id] = { url: esc(id), loading: true });
  const done = (w, h) => { Object.assign(p, { loading: false, w, h, again: w ? Infinity : Date.now() + 30000 }); window.dispatchEvent(new Event('energy-house-part')); };
  const load = (url) => {
    const img = new Image();
    img.onload = () => { Object.assign(p, { url: esc(url), img }); done(img.naturalWidth || 1600, img.naturalHeight || 900); };
    img.onerror = () => { if (url.startsWith('blob:')) URL.revokeObjectURL(url); done(0, 0); };
    img.src = url;
  };
  // an uploaded picture or a media file: Home Assistant gives its address for a limited time, so the picture is kept here
  if (id.startsWith('media-source://')) hass.callWS({ type: 'media_source/resolve_media', media_content_id: id })
    .then((r) => fetch(r.url)).then((r) => (r.ok ? r.blob() : Promise.reject())).then((b) => load(URL.createObjectURL(b))).catch(() => done(0, 0));
  else load(id);
  return p;
};
// 0 by day to 1 at night
const darkOf = (c, hass) => {
  const up = parseFloat(sunOf(c, hass).elevation);
  return isNaN(up) ? 1 : Math.max(0, Math.min(1, (-1 - Math.round(up * 2) / 2) / 6));
};
// The Custom car, drawn from its lower left corner, or smaller and around a spot on the Custom house; none: the generic car.
// k: a size to draw it at (a Custom house's garage draws it at that house's size). While this car is the one plugged in (as
// draw.js tells it from any other car on the charger), its picture with the charge port open takes its place once that has
// loaded, in the same box, so the car does not move; asked for from the start, so it is ready by then.
const carOf = (c, hass, states, n = '') => {
  const own = (k) => (c['car' + n] === 'custom' ? pictureOf(c[`car${n}_picture${k}`], hass) : null), p = own(''), port = own('_port_open');
  if (!p || !p.w) return null;
  const is = (k, v) => (states[`car${n}_${k}`] || {}).state === v, now = port && port.w && is('location', 'home') && is('plugged_in', 'on') && is('cable', 'on') ? port : p;
  return (x, y, around, size = 1) => {
    const k = Math.min(360 / p.w, 160 / p.h) * Math.max(10, Math.min(400, percentOf(c[`car${n}_picture_size`], 100))) / 100 * (around ? 0.6 : 1) * size, w = p.w * k, h = p.h * k;
    const left = x - (around ? w / 2 : 0) + percentOf(c[`car${n}_picture_x`], 0), top = y - h / (around ? 2 : 1) + percentOf(c[`car${n}_picture_y`], 0);
    return `<image href="${now.url}"${port ? ' decoding="sync"' : ''} x="${left.toFixed(1)}" y="${top.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" style="filter:brightness(${(1 - 0.45 * darkOf(c, hass)).toFixed(2)})"/>`;
  };
};
const houseOf = (c, hass, kept) => {
  const H = PARTS.houses || {};
  // its garage door in the chosen style (none chosen, Default or its own: the house as drawn)
  const door = c.garage_door_style === 'custom' ? pictureOf(c.garage_door_picture, hass) : null;
  if (c.house !== 'custom') { const key = typeof c.house === 'string' && Object.prototype.hasOwnProperty.call(H, c.house) ? c.house : 'classic'; return PARTS.doors ? PARTS.doors.restyle(H[key], key, c.garage_door_style, door) : H[key]; }
  // worked out again only when one of its pictures or the light changes (kept: what it was, for these settings)
  const pics = { day: pictureOf(c.house_picture, hass), night: pictureOf(c.house_picture_night, hass), door }, dark = darkOf(c, hass);
  const made = dark + Object.values(pics).map((p) => (p ? `|${p.url} ${p.w} ${p.h} ${p.loading}` : '|')).join('');
  if (kept.made !== made) Object.assign(kept, { made, house: H.custom(c, pics, dark) });
  return kept.house;
};

// What the card uses for a setting left out: the editor shows these as chosen.
const SPOTS = { solar: [50, 22], home: [70, 58], battery: [30, 78], grid: [88, 88], car: [14, 62], meter: [50, 68], charger: [6, 50], car2: [30, 66], charger2: [22, 50] };
// the labels' own spots (line end horizontal, vertical, text vertical), apart from the conduits: the same as LABEL_AT in custom_house.js
const LABEL_AT = { solar: [50, 22, 14.5], home: [70, 58, 14.5], battery: [30, 78, 80.9], grid: [88, 88, 80.9], car: [14, 62, 14.5], car2: [30, 66, 21.8] };
// The middle of a Custom house's garage door, or of this car's half of one both cars share (percent of the picture; from
// custom_house.js), where its car's label points unless set, as the label settings it stands for
const doorMid = (c, n) => {
  const { custom } = PARTS.houses || {}, v = c.house_picture, p = PICTURES[(v && v.media_content_id) || v];
  return custom && custom.doorMid ? custom.doorMid(c, n, p && p.w ? p.w / p.h : undefined) : null;
};
// a Custom house with this car's garage door set: its generic car parks in the garage, at its Car Size
const inGarage = (c, n) => (c.house || 'classic') === 'custom' && !!doorMid(c, n);
const doorLabels = (c) => Object.fromEntries(['', '2'].flatMap((n) => { const m = doorMid(c, n); return m ? [[`label_car${n}_x`, m[0]], [`label_car${n}_y`, m[1]]] : []; }));
const defaultsFor = (hass) => ({
  house: 'classic', garage_door_style: 'default', battery_name: 'Generic', bar_low: 20, bar_middle: 50, bar_charging: 'sweep', bar_discharging: 'flow',
  car: 'generic', car_picture_size: 100, car_picture_x: 0, car_picture_y: 0, charger_size: 100, battery_size: 100,
  car2: 'generic', car2_picture_size: 100, car2_picture_x: 0, car2_picture_y: 0, charger2_size: 100,
  car_name: 'Car', car2_name: 'Car 2', charger_facing: 'right', charger2_facing: 'right', charger_plug_out: 8, charger_plug_down: 12, charger2_plug_out: 8, charger2_plug_down: 16, battery_facing: 'right', meter_facing: 'right', meter_size: 100,
  ...Object.fromEntries(Object.entries(LABEL_AT).flatMap(([k, [x, y, t]]) => [[`label_${k}_x`, x], [`label_${k}_y`, y], [`label_${k}_text`, t], [`label_${k}_side`, 'right']])),
  ...Object.fromEntries(Object.entries(SPOTS).flatMap(([k, [x, y]]) => [[`spot_${k}_x`, x], [`spot_${k}_y`, y]])),
  ...Object.fromEntries(Object.entries(skyOf(hass && hass.states ? hass : { states: {} }, {})).filter(([, v]) => v)),
});

// The editor: Home Assistant's own form with the card's settings, every default shown as chosen. A default is written into
// the card only once it is changed; a setting the card already had stays as it was. A number or a car's name that is
// cleared stays empty while its box is typed in (a minus sign alone counts as cleared), and shows its default again after that.
class EnergyHouseCardEditor extends HTMLElement {
  // 'car: none' is how older cards said No Car and No Charger: shown, and from then on saved, as those two switches
  setConfig(config) {
    const { car, ...rest } = config || {};
    this._config = car === 'none' ? { ...rest, car_none: true, charger_none: true } : config;
    // where each setting stands in the card, also one emptied a moment ago: typed in again, it goes back to its place
    // (only while the card that comes in is the one this editor sent last: another card, or one edited in YAML, starts anew)
    const order = Object.keys(this._config || {});
    (this._sent && JSON.stringify(config) === this._sent ? this._order : []).forEach((k, i, was) => { if (!order.includes(k)) order.splice(order.indexOf(was[i - 1]) + 1, 0, k); });
    this._order = order;
    this._show();
  }
  set hass(hass) { this._hass = hass; this._show(); }
  _show() {
    if (!this._config || !this._hass) return;
    if (!this._form) {
      const f = (this._f = EnergyHouseCard.getConfigForm());
      this._form = Object.assign(document.createElement('ha-form'), { computeLabel: f.computeLabel, computeHelper: f.computeHelper });
      this._form.addEventListener('value-changed', (ev) => {
        ev.stopPropagation();
        const config = { ...ev.detail.value };
        const none = (v) => v === undefined || v === null || v === '', was = this._shown;
        this._empty = Object.entries(defaultsFor(this._hass)).filter(([k, v]) => (typeof v === 'number' || /^car2?_name$/.test(k)) && none(config[k]) && !none(was[k])).map(([k]) => k)[0];
        this._box = this._inUse(); this._shown = { ...config };
        // what the card uses for each setting left out (with a garage door, the car's label points at its middle)
        for (const [k, v] of Object.entries(this._normal)) if (config[k] === v && !(k in this._config)) delete config[k];
        const place = (k, i) => (this._order.includes(k) ? this._order.indexOf(k) : this._order.length + i);
        const placed = Object.fromEntries(Object.entries(config).map((e, i) => [place(e[0], i), e]).sort((a, b) => a[0] - b[0]).map((e) => e[1]));
        this._sent = JSON.stringify(placed);
        this.dispatchEvent(new CustomEvent('config-changed', { detail: { config: placed }, bubbles: true, composed: true }));
      });
      this.appendChild(this._form);
    }
    this._normal = { ...defaultsFor(this._hass), ...doorLabels(this._config) };
    // (the card's own settings first, in their order, so that they keep it when the card is saved; then what it leaves out)
    const data = { ...this._config, ...Object.fromEntries(Object.entries(this._normal).filter(([k]) => !(k in this._config))) };
    if (this._empty && this._inUse() !== this._box) this._empty = undefined;
    if (this._empty) delete data[this._empty];
    // a field with `when` shows only while it holds (Solar's sensor without solar, and so on); the form is given a new
    // schema only when that changes. A hidden field with others after it leaves an empty place: the form knows its fields
    // by their order, and would close an open section further down
    const holds = [], keep = (schema) => {
      const out = schema.map(({ when, ...x }) => {
        const on = !when || !!when(data);
        if (when) holds.push(on);
        return on && (x.schema ? { ...x, schema: keep(x.schema) } : x);
      });
      while (out.length && !out[out.length - 1]) out.pop();
      return out.map((x, i) => x || { type: 'grid', name: `off_${i}`, schema: [], visible: { field: 'house', value: '' } });
    };
    const schema = keep(this._f.schema);
    if (holds.join() !== this._holds) { this._holds = holds.join(); this._form.schema = schema; }
    this._form.hass = this._hass;
    this._form.data = this._shown = data;
  }
  // the box being typed in, inside Home Assistant's own elements
  _inUse() { let e = document.activeElement; while (e && e.shadowRoot && e.shadowRoot.activeElement) e = e.shadowRoot.activeElement; return e; }
}
if (!customElements.get('energy-house-card-editor')) customElements.define('energy-house-card-editor', EnergyHouseCardEditor);

const FIREFOX = !!window.CSS && window.CSS.supports('-moz-appearance', 'none');

// The clouds of a card that is scrolled away rest (the browser rests all else that moves by itself). One that was hidden
// starts all its animations anew when it is shown.
const seen = new IntersectionObserver((all) => all.forEach((e) => { e.target._away = !e.isIntersecting; if (e.isIntersecting) e.target._beat(); else e.target._run(); }));

class EnergyHouseCard extends HTMLElement {
  static getConfigElement() { return document.createElement('energy-house-card-editor'); }

  static getConfigForm() {
    const entity = (name, filter) => ({ name, selector: { entity: filter ? { filter } : {} } });
    const power = (name) => entity(name, { domain: 'sensor', device_class: 'power' });
    const plug = (name) => entity(name, { domain: ['binary_sensor', 'sensor'] });
    const color = (name, normal) => ({ name, selector: { ui_color: { default_color: normal } } });
    const box = (name, min, max, unit, more) => ({ name, selector: { number: { min, max, mode: 'box', ...(unit ? { unit_of_measurement: unit } : {}), ...more } } });
    const percent = (name) => box(name, 0, 100, '%');
    const place = (name, min = 0, max = 100, unit = '%') => box(name, min, max, unit, { step: 'any' });   // where something goes: decimals too
    const picture = (name) => ({ name, selector: { media: { accept: ['image/*'], clearable: true, image_upload: true, hide_content_type: true, content_id_helper: 'A link to a picture works too.' } } });
    const facing = (name) => ({ name, selector: { select: { mode: 'dropdown', options: [{ value: 'left', label: 'Left' }, { value: 'right', label: 'Right' }] } } });
    const move = (name, names) => ({ name, selector: { select: { mode: 'dropdown', options: movesFor(names) } } });
    const group = (title, icon, schema, more) => ({ type: 'expandable', name: '', flatten: true, title, icon, schema, ...more });
    const only = (test, fields) => fields.map((f) => ({ ...f, when: (d) => test(d) && (!f.when || f.when(d)) }));   // fields that show only while test holds
    const onStatus = (d) => !d.status_hide;                               // for what only System Status shows: gone while it is hidden
    const forCustom = { visible: { field: 'house', value: 'custom' } };   // shown only while House is Custom; such a field needs a name
    const forCustomCar = { visible: { field: 'car', value: 'custom' } };  // the same for Car
    // a Custom house's settings for a part the home does not have are left out
    const partOn = { solar: (d) => !d.solar_none, battery: (d) => !noBattery(d), car: (d) => !noCar(d), car2: car2On };
    const shown = (test) => (test ? { when: test } : {});
    return {
      schema: [
        group('House', 'mdi:home', [
          { name: 'house', selector: { select: { mode: 'dropdown', options: HOUSES } } },
          { name: 'garage_door_style', selector: { select: { mode: 'dropdown', options: DOOR_LOOKS } } },
          { ...picture('garage_door_picture'), visible: { field: 'garage_door_style', value: 'custom' } },
          { ...picture('house_picture'), ...forCustom }, { ...picture('house_picture_night'), ...forCustom },
          power('home_power'),
          group('Spots', 'mdi:map-marker', ['solar', 'home', 'battery', 'grid', 'car', 'car2', 'meter'].map((k) => ({ type: 'grid', name: '', schema: [place(`spot_${k}_x`), place(`spot_${k}_y`)], ...shown(partOn[k]) })).concat([{ type: 'grid', name: '', schema: [facing('meter_facing'), box('meter_size', 10, 400, '%')] },
            { name: 'garage_door', selector: { text: {} } }, { name: 'garage_door_2', selector: { text: {} }, when: (d) => car2On(d) || charger2On(d) }]), { name: 'spots', ...forCustom }),
          group('Conduits', 'mdi:vector-polyline', ['solar', 'home', 'battery', 'grid'].map((k) => ({ name: `conduit_${k}`, selector: { text: {} }, ...shown(partOn[k]) })), { name: 'conduits', ...forCustom }),
          group('Labels', 'mdi:label-outline', ['solar', 'home', 'battery', 'grid', 'car', 'car2'].flatMap((k) => [[place(`label_${k}_x`), place(`label_${k}_y`)], [place(`label_${k}_text`), facing(`label_${k}_side`)]].map((schema) => ({ type: 'grid', name: '', schema, ...shown(partOn[k]) }))), { name: 'labels', ...forCustom }),
        ]),
        group('Solar', 'mdi:solar-power', [{ name: 'solar_none', selector: { boolean: {} } }, { ...power('solar_power'), when: (d) => !d.solar_none }]),
        group('Battery', 'mdi:home-battery', [
          { name: 'battery_none', selector: { boolean: {} } },
          { name: 'battery_name', when: (d) => !d.battery_none, selector: { select: { mode: 'dropdown', custom_value: true, options: BATTERIES } } },
          { name: 'battery_show', selector: { boolean: {} }, when: (d) => !noBattery(d) && (d.house || 'classic') === 'custom' },
          ...[facing('battery_facing'), box('battery_size', 10, 400, '%')].map((f) => ({ ...f, when: (d) => !noBattery(d) && (d.house || 'classic') === 'custom' && !!d.battery_show })),
          ...[power('battery_power'), entity('battery_level', { domain: 'sensor', device_class: 'battery' }), ...only(onStatus, [group('Charge Bar', 'mdi:battery-60', [
            { name: 'bar_hide', selector: { boolean: {} } },
            ...only((d) => !d.bar_hide, [color('bar_low_color', 'red'), percent('bar_low'), color('bar_middle_color', 'amber'), percent('bar_middle'), color('bar_high_color', 'green'),
              percent('bar_reserve'), entity('battery_reserve', { domain: ['number', 'sensor', 'input_number'] })]),
          ]),
          { ...group('Charge Bar Animation', 'mdi:battery-charging', [move('bar_charging', {}), move('bar_discharging', { sweep: 'Drain Down' })]), when: (d) => !d.bar_hide }])]
            .map((f) => ({ ...f, when: (d) => !noBattery(d) && (!f.when || f.when(d)) })),
        ]),
        group('Grid', 'mdi:transmission-tower', [power('grid_power'), entity('grid_status', { domain: ['binary_sensor', 'sensor'] })]),
        group('Car', 'mdi:car-electric', [
          { name: 'car_none', selector: { boolean: {} } },
          ...only((d) => !noCar(d), [
            { name: 'car', selector: { select: { mode: 'dropdown', options: CARS } } },
            { ...picture('car_picture'), ...forCustomCar }, { ...picture('car_picture_port_open'), ...forCustomCar }, { ...box('car_picture_size', 10, 400, '%'), when: (d) => d.car === 'custom' || inGarage(d, '') },
            ...[place('car_picture_x', -300, 300, ''), place('car_picture_y', -300, 300, '')].map((f) => ({ ...f, ...forCustomCar })),
            { name: 'car_name', selector: { text: {} } },
            entity('car_location', { domain: 'device_tracker' }), entity('car_battery', { domain: 'sensor', device_class: 'battery' }),
            ...only((d) => onStatus(d) && !noCharger(d), [entity('car_range', { domain: 'sensor' }), entity('car_charge_limit', { domain: ['number', 'sensor'] })]),   // (shown while charging)
          ]),
          // the second car, laid out like the first
          { name: 'car2_add', selector: { boolean: {} }, when: two },
          { ...group('Second Car', 'mdi:car-multiple', [
            { name: 'car2', selector: { select: { mode: 'dropdown', options: CARS } } },
            ...[picture('car2_picture'), picture('car2_picture_port_open'), box('car2_picture_size', 10, 400, '%'), place('car2_picture_x', -300, 300, ''), place('car2_picture_y', -300, 300, '')]
              .map((f) => ({ ...f, when: (d) => d.car2 === 'custom' || (f.name === 'car2_picture_size' && inGarage(d, '2')) })),
            { name: 'car2_name', selector: { text: {} } },
            entity('car2_location', { domain: 'device_tracker' }), entity('car2_battery', { domain: 'sensor', device_class: 'battery' }),
            ...only((d) => onStatus(d) && charger2On(d), [entity('car2_range', { domain: 'sensor' }), entity('car2_charge_limit', { domain: ['number', 'sensor'] })]),
          ]), when: car2On },
        ]),
        group('Charger', 'mdi:ev-station', [
          { name: 'charger_none', selector: { boolean: {} } },
          ...only((d) => !noCharger(d), [
            ...only((d) => !noCar(d), [power('car_power'), plug('car_plugged_in'), plug('car_cable')]),
            { name: 'charger_show', selector: { boolean: {} }, when: (d) => (d.house || 'classic') === 'custom' },
            ...[{ type: 'grid', name: '', schema: [place('spot_charger_x'), place('spot_charger_y')] }, facing('charger_facing'), { type: 'grid', name: '', schema: [place('charger_plug_out', -100), place('charger_plug_down')], when: (d) => !noCar(d) }, box('charger_size', 10, 400, '%')]
              .map((f) => ({ ...f, when: (d) => (d.house || 'classic') === 'custom' && !!d.charger_show && (!f.when || f.when(d)) })),
          ]),
          // the second charger, laid out like the first
          { name: 'charger2_add', selector: { boolean: {} }, when: two },
          { ...group('Second Charger', 'mdi:ev-station', [
            ...[power('car2_power'), plug('car2_plugged_in'), plug('car2_cable')]
              .map((f) => ({ ...f, when: car2On })),
            { name: 'charger2_show', selector: { boolean: {} }, when: (d) => (d.house || 'classic') === 'custom' },
            ...[{ type: 'grid', name: '', schema: [place('spot_charger2_x'), place('spot_charger2_y')] }, facing('charger2_facing'), { type: 'grid', name: '', schema: [place('charger2_plug_out', -100), place('charger2_plug_down')], when: car2On }, box('charger2_size', 10, 400, '%')]
              .map((f) => ({ ...f, when: (d) => (d.house || 'classic') === 'custom' && !!d.charger2_show && (!f.when || f.when(d)) })),
          ]), when: (d) => charger2On(d) && (car2On(d) || (d.house || 'classic') === 'custom') },
        ]),
        group('System Status', 'mdi:page-layout-sidebar-right', [{ name: 'status_hide', selector: { boolean: {} } }]),
        group('Energy and Bill', 'mdi:cash', [
          entity('month_energy', { domain: 'sensor', device_class: 'energy' }), entity('bill_cost', { domain: 'sensor' }), entity('bill_forecast', { domain: 'sensor' }),
        ], { when: onStatus }),
        group('Sun and Weather', 'mdi:weather-partly-cloudy', [entity('sun', { domain: 'sun' }), entity('weather', { domain: 'weather' }),
          group('Storm Watch', 'mdi:weather-lightning', [entity('storm_watch', { domain: 'binary_sensor' })], { when: onStatus })]),
        group('Buttons', 'mdi:gesture-tap-button', [
          { name: 'button_1_name', selector: { text: {} } }, { name: 'button_1_path', selector: { navigation: {} } },
          { name: 'button_2_name', selector: { text: {} } }, { name: 'button_2_path', selector: { navigation: {} } },
        ], { when: onStatus }),
      ],
      computeLabel: (s) => LABELS[s.name] || s.title || s.name,
      computeHelper: (s) => HELP[s.name],
    };
  }

  // A first guess for a new card, from the names Tesla's integrations use.
  static getStubConfig(hass) {
    const ids = Object.keys((hass && hass.states) || {});
    const find = (re, unit) => ids.find((id) => re.test(id) && (!unit || unit.test(unitOf(hass.states[id]))));
    const level = find(/^sensor\..*_percentage_charged$/, /^%$/);
    const site = level ? level.replace(/_percentage_charged$/, '') : '';
    const near = (end) => (site && hass.states[site + end] ? site + end : undefined);
    const guess = {
      battery_level: level, battery_power: near('_battery_power'), grid_power: near('_grid_power'), home_power: near('_load_power'),
      solar_power: near('_solar_power') || find(/^sensor\..*_solar_power$/, /^k?W$/),
      storm_watch: find(/^binary_sensor[.].*_storm_watch_active$/),
    };
    return Object.fromEntries(Object.entries(guess).filter(([, id]) => id));
  }

  setConfig(config) {
    if (!config) throw new Error('Invalid configuration');
    this._config = config;
    this._last = null;
    this._house = {};
    this._weather = undefined;
    this._shown = {};
    this._draw();
  }

  set hass(hass) {
    this._hass = hass;
    this._draw();
  }

  connectedCallback() {
    this._onPart = () => { this._last = null; this._draw(); };
    window.addEventListener('energy-house-part', this._onPart);
    this._onPart();      // a picture may have loaded while the card was off the page
    seen.observe(this);
    document.addEventListener('visibilitychange', this._onShow = () => { this._draw(); this._run(); });
    if (this._at) { this._crisp(); this._beat(); }      // (put back on the page, all its animations start anew)
  }

  disconnectedCallback() {
    window.removeEventListener('energy-house-part', this._onPart);
    seen.unobserve(this);
    document.removeEventListener('visibilitychange', this._onShow);
    this._away = false;
    this._run();
    if (FIREFOX) setTimeout(() => this._free(), 1000);
  }

  // Firefox never lets go of an animation that was running when its card was taken off the page, nor of the card with it. It
  // does once the card has been on the page again with nothing moving: here for a moment, outside its style sheet, unseen.
  _free() {
    if (this.isConnected || !this._at) return;
    const { box } = this._at, at = box.parentNode, next = box.nextSibling;
    document.documentElement.append(box);
    getComputedStyle(box).display;
    at.insertBefore(box, next);
  }

  getCardSize() { return 11; }
  getGridOptions() { return { columns: 'full', rows: 'auto' }; }

  _build() {
    const root = this.attachShadow({ mode: 'open' });
    this._pieces = {};
    root.innerHTML = `<style>${CSS}${BAR_CSS}</style><ha-card><div id="container"><div id="scene"><div class="eh-stack"><div class="eh-pic"></div><div class="eh-lbl"></div></div></div><div id="panel"><div class="es"><div class="eh-stat"></div><div class="eh-links"></div></div></div></div><div class="eh-edge"></div></ha-card>`;
    this._at = { box: root.querySelector('#container'), scene: root.querySelector('.eh-pic'), labels: root.querySelector('.eh-lbl'), panel: root.querySelector('.eh-stat'), links: root.querySelector('.eh-links') };
    const open = (ev) => {
      const b = ev.target.closest && ev.target.closest('[data-path]');
      if (!b || (ev.type === 'keydown' && ev.key !== 'Enter' && ev.key !== ' ')) return;
      ev.preventDefault();
      const to = new URL(b.dataset.path, location.href);
      if (to.origin !== location.origin && /^https?:$/.test(to.protocol)) { window.open(to.href, '_blank', 'noopener'); return; }   // another site: in its own tab
      history.pushState(null, '', b.dataset.path);
      window.dispatchEvent(new CustomEvent('location-changed', { detail: { replace: false } }));
    };
    root.addEventListener('click', open);
    root.addEventListener('keydown', open);
  }

  _draw() {
    if (!this._config || !this._hass || !PARTS.art || !PARTS.units || !PARTS.houses || !PARTS.draw) return;
    if (document.hidden && this._at) return;          // in a tab at the back: drawn once it is in front again (_onShow)
    const c = { ...this._config, ...skyOf(this._hass, this._config, this._weather) };
    const carGone = noCar(c), chargerGone = noCharger(c);
    if (carGone) CAR_KEYS.forEach((k) => delete c[k]);
    if (chargerGone) CHARGER_KEYS.forEach((k) => delete c[k]);
    const car2 = car2On(c), charger2 = charger2On(c);
    if (!car2) CAR2_KEYS.forEach((k) => delete c[k]);
    if (!charger2) CHARGER2_KEYS.forEach((k) => delete c[k]);
    if (c.solar_none) delete c.solar_power;
    if (noBattery(c)) ['battery_power', 'battery_level', 'battery_reserve'].forEach((k) => delete c[k]);
    const used = KEYS.map((k) => (c[k] ? this._hass.states[c[k]] : undefined));
    if (this._last && used.every((s, i) => s === this._last[i])) return;
    // without a weather, the card looks for one again only now that it draws anyway: going through every entity at each change
    // of any of them is slow
    if (!c.weather && this._weather === null && (this._weather = anyWeather(this._hass))) { this._draw(); return; }
    this._weather = c.weather || null;
    let fresh = !this._last;                               // put on the page just now, perhaps: its animations start over
    this._last = used;
    if (!this._at) this._build();
    const links = [1, 2].filter((n) => c[`button_${n}_name`] && c[`button_${n}_path`])
      .map((n) => `<div role="link" tabindex="0" data-path="${esc(c[`button_${n}_path`])}"><span>${esc(c[`button_${n}_name`])}</span>__CHEVRON__</div>`).join('');
    const states = view(this._hass, c), rangeUnit = (k) => esc(unitOf(states[k]) || 'mi');
    const noHome = POWER.some((k) => c[k]) && isNaN(numOf(states.home_power));
    const battery = String(c.battery_name || '').trim().replace(/^generic$/i, '') || 'Battery';  // Generic reads "Battery" on the card
    const look = { house: houseOf(c, this._hass, this._house), carPic: carOf(c, this._hass, states), unit: unitFor(battery), car: esc(String(c.car_name || 'Car').toUpperCase()), battery: esc(battery), batteryCaps: esc(battery.toUpperCase()), 
      car2, charger2, carPic2: carOf(c, this._hass, states, '2'), body2: c.car2 === 'suv' ? 'suv' : 'sedan', car2Name: esc(String(c.car2_name || 'Car 2').toUpperCase()),
      body: c.car === 'suv' ? 'suv' : 'sedan', noCar: carGone, noCharger: chargerGone, noSolar: !!c.solar_none, noBattery: noBattery(c), gridDown: gridDownOf(c, this._hass), storm: !!states.storm_watch && states.storm_watch.state === 'on', bar: !c.bar_hide && !noBattery(c), barColor: barColor(c), barMove: barMove(c), reserve: reserveOf(c, this._hass),
      money: (k) => moneyOf(states[k]), range: rangeUnit('car_range'), range2: rangeUnit('car2_range'),
      north: sunNorth(c, this._hass), noHome, noGrid: isNaN(numOf(states.grid_power)) && (noHome || lost(c, this._hass)) };       // what the home uses, or the grid gives, is not known
    // the buttons are kept apart from the figures above them, which are written again at every change: a button being
    // pressed, or chosen with the keyboard, stays
    const alone = !!c.status_hide;
    this._at.box.classList.toggle('alone', alone);
    const parts = { ...PARTS.draw, ...(alone ? { panel: () => '' } : {}), links: () => (links && !alone ? `<div class="es-links"${c.bar_hide || noBattery(c) ? ' style="margin-top:auto;padding-top:26px"' : ''}>${links}</div>` : '') };
    let every = 0;                                         // how long a pulse takes to the next one's place, in ms (0: no pulses)
    for (const part of ['scene', 'labels', 'panel', 'links']) {
      const html = parts[part](states, look).replace(/ data-t="([^"]*)"/g, (_, t) => { every = 1000 * t; return ''; });
      if (html === this._shown[part]) continue;            // unchanged: leave it, so its pulses keep running smoothly
      this._shown[part] = html;
      fresh = fresh || part === 'scene' || part === 'panel';
      this._fill(part, html.replace(/@@ART(\d+)@@/g, (_, n) => PARTS.art[+n]));
    }
    if (fresh || (every && every !== this._every)) this._beat(every);
  }

  // Puts in the pieces that are not there yet and takes out those no longer wanted; the rest stays as it is. Most of all the
  // clouds, the rain and the snow: put in again at every reading, their many animations pile up in Firefox's memory. The
  // pieces of the house are those of its picture, one level down. What goes is first stopped (.eh-out): Firefox never lets go of
  // an animation whose element is taken off the page while it runs.
  _fill(part, html) {
    const box = document.createElement('template');
    box.innerHTML = html;
    const svg = part === 'scene' ? box.content.firstElementChild : null, shell = svg ? svg.cloneNode().outerHTML : '';
    let old = this._pieces[part], i = 0;
    const gone = [], out = (node) => { gone.push(node); if (node.classList) node.classList.add('eh-out'); };
    if (!old || old.shell !== shell) {
      [...this._at[part].childNodes].forEach(out);
      if (svg) this._at[part].append(svg.cloneNode());
      old = [];
    }
    const into = svg ? this._at[part].lastElementChild : this._at[part];
    const now = [...(svg || box.content).childNodes].map((node) => ({ node, text: node.outerHTML || node.data }));
    now.forEach((p) => {
      const at = old.findIndex((o, k) => k >= i && o.text === p.text);
      if (at < 0) { into.insertBefore(p.node, i < old.length ? old[i].node : null); return; }
      while (i < at) out(old[i++].node);
      p.node = old[i++].node;
    });
    while (i < old.length) out(old[i++].node);
    const first = gone.find((node) => node.classList);
    if (first) getComputedStyle(first).animationName;          // (read so that the browser does stop them now)
    gone.forEach((node) => node.remove());
    now.shell = shell;
    this._pieces[part] = now;
    if (svg) this._crisp();
  }

  // (pulses.js; once the card is on the page: before that nothing in the picture has a size)
  _crisp() {
    const svg = this._at.scene.firstElementChild;
    if (svg && this.isConnected && PARTS.draw.crisp) PARTS.draw.crisp(svg);
  }

  // Whatever has been drawn again goes on from where it was, not starting over: the pulses on every wire, in the house and in
  // the status column, run on one clock, in step (when their speed changes they carry on from where they are); the sky, the
  // battery's light and the charge bar run on the page's own (in a tab at the back they are set once it is in front again:
  // Firefox would keep every one that is set before).
  _beat(every) {
    if (!this._at) return;
    const now = (document.timeline || {}).currentTime || 0;
    if (every && every !== this._every) {
      this._start = this._every ? Math.round(now - ((now - this._start) % this._every) / this._every * every) : 0;
      this._every = every;
      this._at.box.style.setProperty('--eh-t', `${every}ms`);
    }
    const set = () => {
      const all = this.shadowRoot.getAnimations ? this.shadowRoot.getAnimations() : [];
      this._clouds = all.filter((a) => a.animationName === 'eh-drift');
      all.forEach((a) => {
        const start = a.animationName === 'eh-p' ? this._start : a.effect.target.closest('.eh-pic, .es-bar') ? 0 : null;
        if (start !== null && a.startTime !== start && !this._clouds.includes(a)) a.startTime = start;
      });
      this._run();
    };
    if (!document.hidden) set();
    else if (!this._set) this._set = requestAnimationFrame(() => { this._set = 0; set(); });
  }

  // The clouds drift so slowly that two places a second are enough
  _run() {
    clearInterval(this._timer);
    if (!this._clouds || !this._clouds.length || !this.isConnected || this._away || document.hidden) return;
    const drift = () => { const now = document.timeline.currentTime; this._clouds.forEach((a) => { a.currentTime = now; }); };
    drift();
    this._timer = setInterval(drift, 500);
  }
}

if (!customElements.get('energy-house-card')) customElements.define('energy-house-card', EnergyHouseCard);
window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === 'energy-house-card')) {
  window.customCards.push({ type: 'energy-house-card', name: 'Tesla-Style Energy House Card', preview: true,
    description: 'The house with live solar, battery, grid and car power, and the system status beside it.' });
}
console.info(`Tesla-Style Energy House Card ${VERSION}`);
