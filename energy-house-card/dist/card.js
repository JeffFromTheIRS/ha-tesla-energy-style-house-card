// Energy House card: the house with its live power flows, and the status column beside it.
// Built by build_card.py from the Energy page's own drawing code. The pictures and the drawing are separate resources
// (Home Assistant limits how much one stored resource holds); this one waits for them.
const VERSION = '0.48.0';
const PARTS = (window.__energyHouse = window.__energyHouse || {});
const CSS = `:host { display: block; }
ha-card { display: flex; flex-direction: column; justify-content: center; text-align: center; position: relative; box-sizing: border-box; line-height: normal; font-family: var(--ha-font-family-body, Roboto, 'Helvetica Neue', Arial, sans-serif); }
#container { display: grid; width: 100%; height: 100%; text-align: center; align-items: center; }
#scene, #panel { text-overflow: ellipsis; white-space: nowrap; }
.eh-pic { line-height: 0; }
ha-card { padding: 0; border-radius: 28px; background: linear-gradient(180deg, #0b0d12 0%, #0f1115 40%, #141518 70%, #111214 100%); border: 1px solid rgba(255,255,255,.06); overflow: hidden; cursor: default; height: auto; container-type: inline-size; }
#container { grid-template-areas: "scene panel"; grid-template-columns: 66.6667% 33.3333%; grid-template-rows: auto; position: relative; }
#scene { grid-area: scene; align-self: start; width: 100%; line-height: 0; overflow: visible; }
#panel { grid-area: panel; align-self: stretch; display: flex; width: 100%; min-width: 0; text-align: left; white-space: normal; overflow: visible; }

@keyframes eh-flow { from { stroke-dashoffset: var(--o); } to { stroke-dashoffset: calc(var(--o) - 90px); } }
.pipe { fill: none; stroke: #383838; stroke-width: 5; stroke-linecap: round; stroke-linejoin: round; }
.flow { filter: drop-shadow(0 0 2.5px currentColor); }
.flow path { fill: none; stroke: currentColor; stroke-width: 5; stroke-linecap: butt; stroke-linejoin: round;
             animation: eh-flow 2s linear infinite; }
.eh-pic > svg { display: block; width: 100%; height: auto; max-height: 620px; }
.eh-lbl svg { display: block; width: 100%; height: 100%; }
.eh-lbl text { font-family: var(--ha-font-family-body, Roboto, 'Helvetica Neue', Arial, sans-serif); }
.eh-lbl .n { fill: #9b9b9b; font-size: 16px; font-weight: 500; letter-spacing: .5px; }
.eh-lbl .v { fill: #f5f5f5; font-size: 25px; font-weight: 500; letter-spacing: -.1px; }
.eh-lbl .v.off, .eh-lbl .v .off { fill-opacity: .5; }

@keyframes eh-rain { from { transform: translate(40px, -60px); } to { transform: translate(-160px, 700px); } }
.eh-rain path { fill: none; stroke: #dbe6ff; stroke-opacity: .5; stroke-width: 1.3; stroke-linecap: round; animation: eh-rain .75s linear infinite; }
@keyframes eh-snow { from { transform: translate(0, -20px); } to { transform: translate(60px, 690px); } }
.eh-snow circle { fill: #ffffff; opacity: .85; animation: eh-snow 9s linear infinite; }
@keyframes eh-drift { from { transform: translateX(-28px); } to { transform: translateX(28px); } }
.eh-cloud { animation: eh-drift 120s ease-in-out infinite alternate; }
@keyframes eh-soe { 0% { fill: #54c496; } 6.25% { fill: #37ce90; } 12.5% { fill: #1bd88b; } 18.75% { fill: #07df87; } 25% { fill: #00e286; } 31.25% { fill: #07df87; } 37.5% { fill: #1bd88b; } 43.75% { fill: #37ce90; } 50% { fill: #54c496; } 56.25% { fill: #6cbb9a; } 62.5% { fill: #7bb69d; } 68.75% { fill: #81b39e; } 75% { fill: #82b39e; } 81.25% { fill: #81b39e; } 87.5% { fill: #7bb69d; } 93.75% { fill: #6cbb9a; } 100% { fill: #54c496; } }
.eh-soe { animation: eh-soe 2s linear infinite; }
@keyframes eh-flash { 0%, 86%, 100% { opacity: 0; } 87% { opacity: .85; } 88.5% { opacity: .1; } 90% { opacity: .7; } 93% { opacity: 0; } }
.eh-flash { opacity: 0; animation: eh-flash 7s linear infinite; }
.eh-lbl svg.day { filter: drop-shadow(0 0 1.5px rgba(8, 20, 45, .55)) drop-shadow(0 1px 4px rgba(8, 20, 45, .55)); }
.eh-lbl svg.day .n { fill: #eef2f8; }
.eh-lbl svg.day .v.off, .eh-lbl svg.day .v .off { fill-opacity: .8; }

@keyframes eh-flow { from { stroke-dashoffset: var(--o); } to { stroke-dashoffset: calc(var(--o) - 90px); } }
.pipe { fill: none; stroke: #383838; stroke-width: 5; stroke-linecap: round; stroke-linejoin: round; }
.flow { filter: drop-shadow(0 0 2.5px currentColor); }
.flow path { fill: none; stroke: currentColor; stroke-width: 5; stroke-linecap: butt; stroke-linejoin: round;
             animation: eh-flow 2s linear infinite; }
.es { padding: 26px 28px 24px 24px; text-align: left; white-space: normal; line-height: normal; font-family: var(--ha-font-family-body, Roboto, 'Helvetica Neue', Arial, sans-serif); }
.es-k { color: #9b9b9b; font-size: 13px; font-weight: 500; letter-spacing: .6px; line-height: 18px; padding-left: 4px; }
.es-h { color: #f5f5f5; font-size: 25px; font-weight: 500; letter-spacing: -.1px; line-height: 32px; margin: 2px 0 28px; padding-left: 4px; }
.es-flow { position: relative; padding-left: 42px; }
.es-spine { position: absolute; left: 0; top: 0; overflow: visible; }
.es-dot { fill: #383838; stroke: #101114; stroke-width: 3; }
.es-dot.on { fill: currentColor; filter: drop-shadow(0 0 3px currentColor); }
.es-node { height: 96px; min-width: 0; }
.es-node:last-child { height: auto; }
.es-node .v { color: #f5f5f5; font-size: 24px; font-weight: 500; letter-spacing: -.1px; line-height: 30px; }
.es-node .v.off { opacity: .5; }
.es-node .n { color: #9b9b9b; font-size: 13px; font-weight: 500; letter-spacing: .6px; line-height: 20px; }
.es-node .s { color: #7f7f7f; font-size: 14px; line-height: 20px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

.eh-stack { position: relative; line-height: 0; }
.eh-lbl { position: absolute; inset: 0; line-height: 0; pointer-events: none; }
#scene { -webkit-mask-image: linear-gradient(90deg, rgba(0,0,0,1.000) calc(100% - 150px), rgba(0,0,0,0.962) calc(100% - 131px), rgba(0,0,0,0.854) calc(100% - 112px), rgba(0,0,0,0.691) calc(100% - 94px), rgba(0,0,0,0.500) calc(100% - 75px), rgba(0,0,0,0.309) calc(100% - 56px), rgba(0,0,0,0.146) calc(100% - 38px), rgba(0,0,0,0.038) calc(100% - 19px), rgba(0,0,0,0.000) calc(100% - 0px)); mask-image: linear-gradient(90deg, rgba(0,0,0,1.000) calc(100% - 150px), rgba(0,0,0,0.962) calc(100% - 131px), rgba(0,0,0,0.854) calc(100% - 112px), rgba(0,0,0,0.691) calc(100% - 94px), rgba(0,0,0,0.500) calc(100% - 75px), rgba(0,0,0,0.309) calc(100% - 56px), rgba(0,0,0,0.146) calc(100% - 38px), rgba(0,0,0,0.038) calc(100% - 19px), rgba(0,0,0,0.000) calc(100% - 0px));
         -webkit-mask-repeat: no-repeat; mask-repeat: no-repeat; }
.es { flex: 1 1 auto; min-width: 0; display: flex; flex-direction: column; box-sizing: border-box; padding: 34px 32px 28px 8px; }
.es-pw { margin-top: auto; padding: 26px 0 0 4px; }
.es-pw-row { display: flex; align-items: baseline; gap: 10px; margin: 4px 0 12px; }
.es-pw .v { color: #f5f5f5; font-size: 24px; font-weight: 500; letter-spacing: -.1px; line-height: 30px; }
.es-pw .es-k { padding-left: 0; }
.es-pw .s { color: #7f7f7f; font-size: 14px; line-height: 20px; }
.es-bar { height: 5px; border-radius: 3px; background: #383838; }
.es-bar i { display: block; position: relative; overflow: hidden; height: 100%; min-width: 5px; border-radius: 3px; color: #00e286;
            background-color: currentColor; box-shadow: 0 0 6px -1px currentColor; }
@keyframes es-run { from { background-position-x: 0; } to { background-position-x: 90px; } }
.es-bar i.in::after, .es-bar i.out::after { content: ''; position: absolute; inset: 0; background-size: 90px 100%; background-repeat: repeat-x;
            animation: es-run var(--t, 2s) linear infinite; }
.es-bar i.in::after { background-image: linear-gradient(90deg, rgba(255,255,255,0) 30%, rgba(255,255,255,.3) 70%, rgba(255,255,255,.95) 96%, rgba(255,255,255,0) 100%); }
.es-bar i.out::after { background-image: linear-gradient(270deg, rgba(255,255,255,0) 30%, rgba(255,255,255,.3) 70%, rgba(255,255,255,.95) 96%, rgba(255,255,255,0) 100%);
            animation-direction: reverse; }
.es-links { display: flex; gap: 8px; margin: 26px -4px 0 0; }
.es-links > div { flex: 1; display: flex; align-items: center; justify-content: space-between; height: 46px; padding: 0 12px 0 18px; box-sizing: border-box;
                  border-radius: 23px; border: 1px solid rgba(255, 255, 255, .08); color: #f5f5f5; font-size: 15px; font-weight: 500;
                  pointer-events: auto; cursor: pointer; user-select: none; transition: background .15s; }
.es-links > div:hover, .es-links > div:focus-visible { background: rgba(255, 255, 255, .06); outline: none; }
.es-links svg { flex: none; }
@container (max-width: 900px) {
  #container { grid-template-areas: "scene" "panel" !important; grid-template-columns: 100% !important; }
  #scene { -webkit-mask-image: none; mask-image: none; }
  .eh-pic { -webkit-mask-image: linear-gradient(180deg, #000 calc(100% - 110px), transparent); mask-image: linear-gradient(180deg, #000 calc(100% - 110px), transparent); }
  .es { padding: 4px 24px 24px; }
}

.es-flow.es-star { padding-left: 0; }
.es-cell { position: absolute; top: 0; bottom: 0; box-sizing: border-box; }
.es-cell .es-node { position: absolute; left: 38px; right: 6px; height: auto; }
.es-cell .es-node .v, .es-cell .es-node .n { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.es-bus { position: absolute; left: 14px; overflow: visible; }
.flow line { fill: none; stroke: currentColor; stroke-width: 5; stroke-linecap: butt; animation: eh-flow 2s linear infinite; }
`;
// The charge bar's other animations ('Flow' is the drawing's own); -in while charging, -out while discharging.
const BAR_CSS = `
.es-bar i.sweep { background-color: transparent; }
.es-bar i.sweep::before { content: ''; position: absolute; inset: 0; background: currentColor; opacity: .35; }
.es-bar i.sweep::after { content: ''; position: absolute; inset: 0 auto 0 0; border-radius: 3px;
  background: linear-gradient(90deg, transparent calc(100% - 40px), rgba(255, 255, 255, .85)) currentColor; animation: es-fill calc(var(--t, 2s) * 1.5) ease-in-out infinite; }
.es-bar i.sweep-out::after { animation-name: es-drain; }
@keyframes es-fill { 0% { width: 0; opacity: 1; } 70%, 85% { width: 100%; opacity: 1; } 100% { width: 100%; opacity: 0; } }
@keyframes es-drain { 0% { width: 100%; opacity: 0; } 15%, 25% { width: 100%; opacity: 1; } 95%, 100% { width: 0; opacity: 1; } }
.es-bar i.stripes::after { content: ''; position: absolute; inset: 0; background: repeating-linear-gradient(120deg, rgba(255, 255, 255, .55) 0 8px, transparent 8px 20px) 0 0 / 23.094px 100%;
  animation: es-stripes calc(var(--t, 2s) / 2) linear infinite; }
.es-bar i.stripes-out::after { animation-direction: reverse; }
@keyframes es-stripes { to { background-position-x: 23.094px; } }
.es-bar i.glow { animation: es-glow var(--t, 2s) ease-in-out infinite; }
@keyframes es-glow { 50% { opacity: .35; } }
.es-bar { position: relative; }
.es-bar b { position: absolute; top: -5px; bottom: -5px; width: 2px; margin-left: -1px; border-radius: 1px; background: #f5f5f5; box-shadow: 0 0 0 2px #141517; }
.es-pw-row .r { margin-left: auto; color: #9b9b9b; font-size: 14px; line-height: 20px; }
`;

// config key -> what it is. The drawing reads its sensors under these keys.
const POWER = ['solar_power', 'battery_power', 'grid_power', 'home_power', 'car_power', 'car2_power'];
const KEYS = [...POWER, 'battery_level', 'battery_reserve', 'month_energy', 'bill_cost', 'bill_forecast', 'grid_status', 'car_plugged_in', 'car_cable',
  'car_location', 'car_battery', 'car_range', 'car_charge_limit', 'car2_plugged_in', 'car2_cable', 'car2_location', 'car2_battery', 'car2_range', 'car2_charge_limit', 'sun', 'weather'];
const LABELS = {
  house: 'House', house_picture: 'Your Picture', house_picture_night: 'Night Picture',
  ...Object.fromEntries(['Solar', 'Home', 'Battery', 'Grid', 'Car', 'Meter'].flatMap((n) => [[`spot_${n.toLowerCase()}_x`, `${n} Across`], [`spot_${n.toLowerCase()}_y`, `${n} Down`]])),
  spot_car2_x: 'Second Car Across', spot_car2_y: 'Second Car Down', meter_facing: 'Meter Box Faces', meter_size: 'Meter Box Size',
  garage_door: 'Garage Door', garage_door_2: 'Second Garage Door', garage_door_style: 'Garage Door Style', garage_door_picture: 'Your Garage Door Picture',
  ...Object.fromEntries(['Solar', 'Home', 'Battery', 'Grid'].map((n) => [`conduit_${n.toLowerCase()}`, `${n} Conduit Bends`])),
  solar_none: 'No Solar', battery_none: 'No Battery', car_none: 'No Car', charger_none: 'No Charger', solar_power: 'Solar Power', battery_name: 'Battery Product', battery_power: 'Battery Power', battery_level: 'Battery Charge', grid_power: 'Grid Power', grid_status: 'Grid Status',
  bar_hide: 'Hide Charge Bar', bar_low: 'Low Below', bar_low_color: 'Low Color', bar_middle: 'Middle Below', bar_middle_color: 'Middle Color', bar_high_color: 'High Color',
  bar_reserve: 'Reserve Line', battery_reserve: 'Reserve Sensor',
  bar_charging: 'Charging Animation', bar_discharging: 'Discharging Animation',
  home_power: 'Home Power', month_energy: 'Energy This Month', bill_cost: 'Bill So Far', bill_forecast: 'Bill Forecast', car_name: 'Name',
  car: 'Car', car_picture: 'Your Car Picture', car_picture_port_open: 'Charge Port Open Picture', car_picture_size: 'Size', car_picture_x: 'Move Across', car_picture_y: 'Move Down',
  charger_show: 'Wall Charger on Your Picture', spot_charger_x: 'Charger Across', spot_charger_y: 'Charger Down', charger_size: 'Charger Size', charger_facing: 'Charger Faces', charger_plug_out: 'Plug Horizontal', charger_plug_down: 'Plug Vertical',
  battery_show: 'Battery on Your Picture', battery_facing: 'Battery Faces', battery_size: 'Battery Size',
  ...Object.fromEntries([['Solar', 'solar'], ['Home', 'home'], ['Battery', 'battery'], ['Grid', 'grid'], ['Car', 'car'], ['Second Car', 'car2']].flatMap(([n, k]) => [[`label_${k}_x`, `${n} Line Across`], [`label_${k}_y`, `${n} Line Down`], [`label_${k}_text`, `${n} Text Down`], [`label_${k}_side`, `${n} Text Side`]])),
  car2_add: 'Second Car', charger2_add: 'Second Charger', car2: 'Car', car2_picture: 'Your Car Picture', car2_picture_port_open: 'Charge Port Open Picture', car2_picture_size: 'Size', car2_picture_x: 'Move Across', car2_picture_y: 'Move Down', car2_name: 'Name',
  charger2_show: 'Wall Charger on Your Picture', spot_charger2_x: 'Charger Across', spot_charger2_y: 'Charger Down', charger2_size: 'Charger Size', charger2_facing: 'Charger Faces', charger2_plug_out: 'Plug Horizontal', charger2_plug_down: 'Plug Vertical',
  car2_power: 'Charging Power', car2_plugged_in: 'Charger: Vehicle Connected', car2_cable: 'Car: Charge Cable', car2_location: 'Car Location',
  car2_battery: 'Car Battery', car2_range: 'Car Range', car2_charge_limit: 'Charge Limit',
  car_power: 'Charging Power', car_plugged_in: 'Charger: Vehicle Connected', car_cable: 'Car: Charge Cable', car_location: 'Car Location',
  car_battery: 'Car Battery', car_range: 'Car Range', car_charge_limit: 'Charge Limit',
  sun: 'Sun', weather: 'Weather',
  button_1_name: 'First Button', button_1_path: 'First Button Opens', button_2_name: 'Second Button', button_2_path: 'Second Button Opens',
};
// The houses in PARTS.houses. The first three are laid out like the homes in the Tesla app; Custom is the user's own picture. Anything else draws Classic,
// but hip_roof: the drawing's own house. It is not offered in the list; a card can have it in its settings.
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
const unitFor = (name) => (/^(tesla )?powerwall( 3)?$/i.test(name) ? undefined : PARTS.units[name.toLowerCase()] || PARTS.units.battery);
const HELP = {
  house: 'Optional - The house drawn on the card.',
  house_picture: 'Needed for Custom. Use a photo, or a cutout with a clear background.',
  house_picture_night: 'Optional - Shown after sunset. Leave empty to darken your picture.',
  ...Object.fromEntries(['solar', 'home', 'battery', 'grid', 'car', 'meter'].flatMap((n) => [[`spot_${n}_x`, 'Optional - From the left.'], [`spot_${n}_y`, 'Optional - From the top.']])),
  meter_facing: "Optional - The wall the meter box hangs on: the one facing left or the one facing right. The card draws it at the meter's spot, over the conduits.",
  meter_size: "Optional - The meter box's size.",
  garage_door: "Optional - The garage door's four corners: across,down in percent, like 21,65 32,71 32,49 21,42. While the car is home, the card opens the door and parks the car inside.",
  garage_door_2: "Optional - The second car's garage door, the same way.",
  garage_door_style: "Optional - How the garage door looks while it is shut. Default: the house's own (on Custom, the door in your picture). On a Custom house, the others need Garage Door set. With No Car, a garage with the charger in it stays open.",
  garage_door_picture: 'Needed for Custom. Your garage door seen straight on, shut, cut to its edges. The card fits it into the door.',
  ...Object.fromEntries(['solar', 'home', 'battery', 'grid'].map((n) => [`conduit_${n}`, 'Optional - Points the conduit bends at on its way to the meter, in order: across,down in percent, like 40,30 45,60. Empty runs it straight.'])),
  battery_name: 'Optional - Sets the name and the battery drawn on the house. Pick one or type your own name.',
  solar_none: 'Optional - For a home without solar panels: hides the panels, their wires and readings.',
  battery_none: 'Optional - For a home without a battery: hides the battery, its wire, its reading and the charge bar.',
  bar_hide: 'Optional - Hides the name, percentage and bar at the bottom of the card.',
  bar_low: 'Optional - The bar takes the low color below this charge.',
  bar_low_color: 'Optional - The bar\'s color at a low charge.',
  bar_middle: 'Optional - The bar takes the middle color below this charge.',
  bar_middle_color: 'Optional - The bar\'s color in between.',
  bar_high_color: 'Optional - The bar\'s color above the middle.',
  bar_reserve: 'Optional - Adds a line to the bar at this charge.',
  battery_reserve: 'Optional - Moves the line with your battery\'s own reserve setting.',
  bar_charging: 'Optional - How the bar moves while the battery charges.',
  bar_discharging: 'Optional - How the bar moves while the battery discharges.',
  grid_power: 'Optional - Leave empty to work it out from Home Power.',
  grid_status: 'Optional - While the grid is down: crosses out the grid line (red for an outage, amber when off-grid by choice), hides the Grid label and says so in System Status.',
  home_power: 'Optional - Everything the house uses, the car included. Leave empty to work it out from Grid Power.',
  car: 'Optional - The car drawn at the house.',
  car_none: 'Optional - For a home without an electric car: hides the car and its readings, keeps the charger.',
  charger_none: 'Optional - For a home without a charger: hides the charger and its cable; the car is still shown parked at home.',
  car_picture: 'Needed for Custom. Use a cutout with a clear background, seen from behind.',
  car_picture_port_open: 'Optional - Shown while your car is plugged in at home. Use the same size and framing as Your Car Picture, so the car stays in place.',
  car_picture_size: 'Optional - The picture\'s size.',
  charger_show: "Optional - For a Custom house: draws the card's wall charger on your picture. When the car is plugged in, its cable hangs from the charger and plugs into the car, and turns round with the charger.",
  spot_charger_x: 'Optional - From the left.', spot_charger_y: 'Optional - From the top.', charger_size: "Optional - The charger's size.",
  charger_facing: 'Optional - The wall the charger hangs on: the one facing left or the one facing right.',
  charger_plug_out: 'Optional - How far out from the charger the charge port is, on the side the charger faces: percent of the picture width.',
  charger_plug_down: 'Optional - How far below the charger the charge port is: percent of the picture height.',
  battery_show: "Optional - For a Custom house: draws the card's battery on your picture, at the battery's spot.",
  battery_facing: 'Optional - The wall the battery stands against: the one facing left or the one facing right.', battery_size: "Optional - The battery's size.",
  ...Object.fromEntries(['solar', 'home', 'battery', 'grid', 'car'].flatMap((n) => [[`label_${n}_x`, "Optional - Where the label's line touches the picture, from the left."],
    [`label_${n}_y`, "Optional - Where the label's line touches the picture, from the top."], [`label_${n}_text`, 'Optional - How far down the card the label sits.'],
    [`label_${n}_side`, "Optional - Which side of its line the label's text sits on."]])),
  car_picture_x: 'Optional - Higher moves it right, below 0 moves it left.',
  car_picture_y: 'Optional - Higher moves it down, below 0 moves it up.',
  car_name: 'Optional - The label on your car.',
  car_power: 'Needed to show charging.',
  car_plugged_in: 'Needed to show a car plugged in.',
  car_cable: 'Needed to tell your car from any other car on the charger.',
  car_location: 'Needed to show your car parked at home, and to know it on the charger.',
  car_battery: 'Optional - Shows how full the car is.',
  car_range: 'Optional - Miles left, shown while charging.',
  car_charge_limit: 'Optional - Shown while charging.',
  car2_add: 'Optional - For Compound and Custom houses: a second car, in the second garage bay or at its own spot.',
  charger2_add: 'Optional - For Compound and Custom houses: a second wall charger, for the second car.',
  month_energy: 'Optional - Shown under Home.',
  bill_cost: 'Optional - Shown under Home, or under Grid while only the grid is in use.',
  bill_forecast: 'Optional - Shown under Grid while only the grid is in use.',
  sun: 'Optional - Sets day, dusk and night.',
  weather: 'Optional - Sets the clouds, rain and snow.',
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
const inWatts = (s, sign) => {
  const v = numOf(s) * (SCALE[unitOf(s)] || 1) * sign;
  return { state: isNaN(v) ? s.state : String(v), attributes: { unit_of_measurement: 'W' } };
};

// The sky follows Home Assistant's own sun and weather; 'sun' and 'weather' in the card's YAML override them.
const skyOf = (hass, config) => ({
  sun: config.sun || 'sun.sun',
  weather: config.weather || (hass.states['weather.forecast_home'] ? 'weather.forecast_home' : Object.keys(hass.states).find((id) => id.startsWith('weather.'))),
});

// For sensors that count the other way, 'battery_invert: true' and 'grid_invert: true' can be set in the card's YAML.
// The sensors the drawing sees: the chosen ones under their config keys, all power in watts, importing and discharging positive.
const view = (hass, config) => {
  const out = {};
  for (const key of KEYS) {
    const s = config[key] && hass.states[config[key]];
    if (!s) continue;
    if (POWER.includes(key)) out[key] = inWatts(s, (key === 'battery_power' && config.battery_invert) || (key === 'grid_power' && config.grid_invert) ? -1 : 1);
    else if (key === 'month_energy' && unitOf(s) === 'Wh') out[key] = { state: String(numOf(s) / 1000), attributes: {} };
    else out[key] = s;
  }
  // no home reading: what the sources put in is what the home uses (while the grid is down, without the grid's reading,
  // which need not be there)
  const down = gridDownOf(config, hass);
  if (isNaN(numOf(out.home_power)) && (down || !isNaN(numOf(out.grid_power)))) {
    const from = ['solar_power', 'battery_power', ...(down ? [] : ['grid_power'])];
    const sum = from.reduce((t, k) => t + (numOf(out[k]) || 0), 0);
    out.home_power = { state: String(Math.max(0, sum)), attributes: { unit_of_measurement: 'W' } };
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
  const sun = hass.states[c.sun], up = parseFloat(((sun && sun.attributes) || {}).elevation);
  return isNaN(up) ? 1 : Math.max(0, Math.min(1, (-1 - Math.round(up * 2) / 2) / 6));
};
// The Custom car, drawn from its lower left corner, or smaller and around a spot on the Custom house; none: the generic car.
// k: a size to draw it at (a Custom house's garage draws it at that house's size). While this car is the one plugged in (as
// draw.js tells it from any other car on the charger), its picture with the charge port open takes its place once that has
// loaded, in the same box, so the car does not move; asked for from the start, so it is ready by then.
const carOf = (c, hass, n = '') => {
  const own = (k) => (c['car' + n] === 'custom' ? pictureOf(c[`car${n}_picture${k}`], hass) : null), p = own(''), port = own('_port_open');
  if (!p || !p.w) return null;
  const is = (k, v) => (hass.states[c[`car${n}_${k}`]] || {}).state === v;
  const now = port && port.w && is('plugged_in', 'on') && is('cable', 'on') && is('location', 'home') ? port : p;
  return (x, y, around, size = 1) => {
    const k = Math.min(360 / p.w, 160 / p.h) * Math.max(10, Math.min(400, percentOf(c[`car${n}_picture_size`], 100))) / 100 * (around ? 0.6 : 1) * size, w = p.w * k, h = p.h * k;
    const left = x - (around ? w / 2 : 0) + percentOf(c[`car${n}_picture_x`], 0), top = y - h / (around ? 2 : 1) + percentOf(c[`car${n}_picture_y`], 0);
    return `<image href="${now.url}"${port ? ' decoding="sync"' : ''} x="${left.toFixed(1)}" y="${top.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" style="filter:brightness(${(1 - 0.45 * darkOf(c, hass)).toFixed(2)})"/>`;
  };
};
const houseOf = (c, hass) => {
  const H = PARTS.houses || {};
  if (c.house === 'hip_roof') return undefined;
  // its garage door in the chosen style (none chosen, Default or its own: the house as drawn)
  const door = c.garage_door_style === 'custom' ? pictureOf(c.garage_door_picture, hass) : null;
  if (c.house !== 'custom') { const key = H[c.house] ? c.house : 'classic'; return PARTS.doors ? PARTS.doors.restyle(H[key], key, c.garage_door_style, door) : H[key]; }
  return H.custom(c, { day: pictureOf(c.house_picture, hass), night: pictureOf(c.house_picture_night, hass), door }, darkOf(c, hass));
};

// What the card uses for a setting left out: the editor shows these as chosen.
const SPOTS = { solar: [50, 22], home: [70, 58], battery: [30, 78], grid: [88, 88], car: [14, 62], meter: [50, 68], charger: [6, 50], car2: [30, 66], charger2: [22, 50] };
// the labels' own spots (across, down, text down), apart from the conduits: the same as LABEL_AT in custom_house.js
const LABEL_AT = { solar: [50, 22, 14.5], home: [70, 58, 14.5], battery: [30, 78, 80.9], grid: [88, 88, 80.9], car: [14, 62, 14.5], car2: [30, 66, 21.8] };
// The middle of a Custom house's garage door (percent of the picture), where its car's label points unless set (the same
// as doorMid in custom_house.js: none for a door under 1 percent wide or high), as the label settings it stands for
const doorMid = (c, n) => {
  const v = (String(c[n ? 'garage_door_2' : 'garage_door'] || '').match(/-?[0-9]+(?:[.][0-9]+)?/g) || []).slice(0, 8).map((s) => Math.max(0, Math.min(100, Number(s))));
  if (v.length < 8) return null;
  const s = [0, 2, 4, 6].map((i) => [v[i], v[i + 1]]).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const [tl, bl] = s.slice(0, 2).sort((a, b) => a[1] - b[1]), [tr, br] = s.slice(2).sort((a, b) => a[1] - b[1]);
  return br[0] - bl[0] < 1 || Math.min(bl[1] - tl[1], br[1] - tr[1]) < 1 ? null : [0, 1].map((i) => Math.round((v[i] + v[i + 2] + v[i + 4] + v[i + 6]) / 4));
};
// a Custom house with this car's garage door set: its generic car parks in the garage, at the car's Size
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
// the card only once it is changed; a setting the card already had stays as it was. A number that is cleared stays empty
// while its box is typed in (a minus sign alone counts as cleared), and shows its default again after that.
class EnergyHouseCardEditor extends HTMLElement {
  setConfig(config) { this._config = config; this._show(); }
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
        this._empty = Object.entries(defaultsFor(this._hass)).filter(([k, v]) => typeof v === 'number' && none(config[k]) && !none(was[k])).map(([k]) => k)[0];
        this._box = this._inUse();
        // what the card uses for each setting left out (with a garage door, the car's label points at its middle)
        for (const [k, v] of Object.entries({ ...defaultsFor(this._hass), ...doorLabels(this._config) })) if (config[k] === v && !(k in this._config)) delete config[k];
        this.dispatchEvent(new CustomEvent('config-changed', { detail: { config }, bubbles: true, composed: true }));
      });
      this.appendChild(this._form);
    }
    const data = { ...defaultsFor(this._hass), ...doorLabels(this._config), ...this._config };
    if (this._empty && this._inUse() !== this._box) this._empty = undefined;
    if (this._empty) delete data[this._empty];
    // a field with `when` shows only while it holds (Solar's sensor without solar, and so on); the form is given a new
    // schema only when that changes
    const holds = [], keep = (schema) => schema.filter((x) => { if (!x.when) return true; holds.push(!!x.when(data)); return holds[holds.length - 1]; })
      .map(({ when, ...x }) => (x.schema ? { ...x, schema: keep(x.schema) } : x));
    const schema = keep(this._f.schema);
    if (holds.join() !== this._holds) { this._holds = holds.join(); this._form.schema = schema; }
    this._form.hass = this._hass;
    this._form.data = this._shown = data;
  }
  // the box being typed in, inside Home Assistant's own elements
  _inUse() { let e = document.activeElement; while (e && e.shadowRoot && e.shadowRoot.activeElement) e = e.shadowRoot.activeElement; return e; }
}
if (!customElements.get('energy-house-card-editor')) customElements.define('energy-house-card-editor', EnergyHouseCardEditor);

class EnergyHouseCard extends HTMLElement {
  static getConfigElement() { return document.createElement('energy-house-card-editor'); }

  static getConfigForm() {
    const entity = (name, filter) => ({ name, selector: { entity: filter ? { filter } : {} } });
    const power = (name) => entity(name, { domain: 'sensor', device_class: 'power' });
    const color = (name, normal) => ({ name, selector: { ui_color: { default_color: normal } } });
    const box = (name, min, max, unit, more) => ({ name, selector: { number: { min, max, mode: 'box', ...(unit ? { unit_of_measurement: unit } : {}), ...more } } });
    const percent = (name) => box(name, 0, 100, '%');
    const place = (name, min = 0, max = 100, unit = '%') => box(name, min, max, unit, { step: 'any' });   // where something goes: decimals too
    const picture = (name) => ({ name, selector: { media: { accept: ['image/*'], clearable: true, image_upload: true, hide_content_type: true, content_id_helper: 'A link to a picture works too.' } } });
    const facing = (name) => ({ name, selector: { select: { mode: 'dropdown', options: [{ value: 'left', label: 'Left' }, { value: 'right', label: 'Right' }] } } });
    const move = (name, names) => ({ name, selector: { select: { mode: 'dropdown', options: movesFor(names) } } });
    const group = (title, icon, schema, more) => ({ type: 'expandable', name: '', flatten: true, title, icon, schema, ...more });
    const forCustom = { visible: { field: 'house', value: 'custom' } };   // shown only while House is Custom; such a field needs a name
    const forCustomCar = { visible: { field: 'car', value: 'custom' } };  // the same for Car
    return {
      schema: [
        group('Home', 'mdi:home', [
          { name: 'house', selector: { select: { mode: 'dropdown', options: HOUSES } } },
          { name: 'garage_door_style', selector: { select: { mode: 'dropdown', options: DOOR_LOOKS } }, when: (d) => d.house !== 'hip_roof' },
          { ...picture('garage_door_picture'), visible: { field: 'garage_door_style', value: 'custom' }, when: (d) => d.house !== 'hip_roof' },
          { ...picture('house_picture'), ...forCustom }, { ...picture('house_picture_night'), ...forCustom },
          power('home_power'),
          group('Spots on Your Picture', 'mdi:map-marker', ['solar', 'home', 'battery', 'grid', 'car', 'car2', 'meter'].map((k) => ({ type: 'grid', name: '', schema: [place(`spot_${k}_x`), place(`spot_${k}_y`)], ...(k === 'car2' ? { when: car2On } : {}) })).concat([{ type: 'grid', name: '', schema: [facing('meter_facing'), box('meter_size', 10, 400, '%')] },
            { name: 'garage_door', selector: { text: {} } }, { name: 'garage_door_2', selector: { text: {} }, when: (d) => car2On(d) || charger2On(d) }]), { name: 'spots', ...forCustom }),
          group('Conduits on Your Picture', 'mdi:vector-polyline', ['solar', 'home', 'battery', 'grid'].map((k) => ({ name: `conduit_${k}`, selector: { text: {} } })), { name: 'conduits', ...forCustom }),
          group('Labels on Your Picture', 'mdi:label-outline', ['solar', 'home', 'battery', 'grid', 'car', 'car2'].map((k) => ({ type: 'grid', name: '', column_min_width: '90px', schema: [place(`label_${k}_x`), place(`label_${k}_y`), place(`label_${k}_text`), facing(`label_${k}_side`)], ...(k === 'car2' ? { when: car2On } : {}) })), { name: 'labels', ...forCustom }),
        ]),
        group('Solar', 'mdi:solar-power', [{ name: 'solar_none', selector: { boolean: {} } }, { ...power('solar_power'), when: (d) => !d.solar_none }]),
        group('Battery', 'mdi:home-battery', [
          { name: 'battery_none', selector: { boolean: {} } },
          { name: 'battery_name', when: (d) => !d.battery_none, selector: { select: { mode: 'dropdown', custom_value: true, options: BATTERIES } } },
          { name: 'battery_show', selector: { boolean: {} }, when: (d) => !d.battery_none && (d.house || 'classic') === 'custom' },
          ...[facing('battery_facing'), box('battery_size', 10, 400, '%')].map((f) => ({ ...f, when: (d) => !d.battery_none && (d.house || 'classic') === 'custom' && !!d.battery_show })),
          ...[power('battery_power'), entity('battery_level', { domain: 'sensor', device_class: 'battery' }), group('Charge Bar', 'mdi:battery-60', [
            { name: 'bar_hide', selector: { boolean: {} } }, color('bar_low_color', 'red'), percent('bar_low'), color('bar_middle_color', 'amber'), percent('bar_middle'), color('bar_high_color', 'green'),
            percent('bar_reserve'), entity('battery_reserve', { domain: ['number', 'sensor', 'input_number'] }),
          ]),
          group('Battery Animation', 'mdi:battery-charging', [move('bar_charging', {}), move('bar_discharging', { sweep: 'Drain Down' })])]
            .map((f) => ({ ...f, when: (d) => !noBattery(d) })),
        ]),
        group('Grid', 'mdi:transmission-tower', [power('grid_power'), entity('grid_status', { domain: ['binary_sensor', 'sensor'] })]),
        group('Car and Charger', 'mdi:car-electric', [
          { name: 'car_none', selector: { boolean: {} } }, { name: 'charger_none', selector: { boolean: {} } },
          ...[{ name: 'car2_add', selector: { boolean: {} } }, { name: 'charger2_add', selector: { boolean: {} } }].map((f) => ({ ...f, when: two })),
          { ...group('Car', 'mdi:car', [
            { name: 'car', selector: { select: { mode: 'dropdown', options: CARS } } },
            { ...picture('car_picture'), ...forCustomCar }, { ...picture('car_picture_port_open'), ...forCustomCar }, { ...box('car_picture_size', 10, 400, '%'), when: (d) => d.car === 'custom' || inGarage(d, '') },
            ...[place('car_picture_x', -300, 300, ''), place('car_picture_y', -300, 300, '')].map((f) => ({ ...f, ...forCustomCar })),
            { name: 'car_name', selector: { text: {} } },
            entity('car_location', { domain: 'device_tracker' }), entity('car_battery', { domain: 'sensor', device_class: 'battery' }),
            entity('car_range', { domain: 'sensor' }), entity('car_charge_limit', { domain: ['number', 'sensor'] }),
          ]), when: (d) => !noCar(d) },
          { ...group('Charger', 'mdi:ev-station', [
            ...[power('car_power'), entity('car_plugged_in', { domain: 'binary_sensor' }), entity('car_cable', { domain: 'binary_sensor' })]
              .map((f) => ({ ...f, when: (d) => !noCar(d) })),
            { name: 'charger_show', selector: { boolean: {} }, when: (d) => (d.house || 'classic') === 'custom' },
            ...[{ type: 'grid', name: '', schema: [place('spot_charger_x'), place('spot_charger_y')] }, facing('charger_facing'), { type: 'grid', name: '', schema: [place('charger_plug_out', -100), place('charger_plug_down')] }, box('charger_size', 10, 400, '%')]
              .map((f) => ({ ...f, when: (d) => (d.house || 'classic') === 'custom' && !!d.charger_show })),
          ]), when: (d) => !noCharger(d) && (!noCar(d) || (d.house || 'classic') === 'custom') },
          // the second car and its charger, laid out like the first's
          { ...group('Second Car', 'mdi:car-multiple', [
            { name: 'car2', selector: { select: { mode: 'dropdown', options: CARS } } },
            ...[picture('car2_picture'), picture('car2_picture_port_open'), box('car2_picture_size', 10, 400, '%'), place('car2_picture_x', -300, 300, ''), place('car2_picture_y', -300, 300, '')]
              .map((f) => ({ ...f, when: (d) => d.car2 === 'custom' || (f.name === 'car2_picture_size' && inGarage(d, '2')) })),
            { name: 'car2_name', selector: { text: {} } },
            entity('car2_location', { domain: 'device_tracker' }), entity('car2_battery', { domain: 'sensor', device_class: 'battery' }),
            entity('car2_range', { domain: 'sensor' }), entity('car2_charge_limit', { domain: ['number', 'sensor'] }),
          ]), when: car2On },
          { ...group('Second Charger', 'mdi:ev-station', [
            ...[power('car2_power'), entity('car2_plugged_in', { domain: 'binary_sensor' }), entity('car2_cable', { domain: 'binary_sensor' })]
              .map((f) => ({ ...f, when: car2On })),
            { name: 'charger2_show', selector: { boolean: {} }, when: (d) => (d.house || 'classic') === 'custom' },
            ...[{ type: 'grid', name: '', schema: [place('spot_charger2_x'), place('spot_charger2_y')] }, facing('charger2_facing'), { type: 'grid', name: '', schema: [place('charger2_plug_out', -100), place('charger2_plug_down')] }, box('charger2_size', 10, 400, '%')]
              .map((f) => ({ ...f, when: (d) => (d.house || 'classic') === 'custom' && !!d.charger2_show })),
          ]), when: (d) => charger2On(d) && (car2On(d) || (d.house || 'classic') === 'custom') },
        ]),
        group('Energy and Bill', 'mdi:cash', [
          entity('month_energy', { domain: 'sensor', device_class: 'energy' }), entity('bill_cost', { domain: 'sensor' }), entity('bill_forecast', { domain: 'sensor' }),
        ]),
        group('Sun and Weather', 'mdi:weather-partly-cloudy', [entity('sun', { domain: 'sun' }), entity('weather', { domain: 'weather' })]),
        group('Buttons', 'mdi:gesture-tap-button', [
          { name: 'button_1_name', selector: { text: {} } }, { name: 'button_1_path', selector: { navigation: {} } },
          { name: 'button_2_name', selector: { text: {} } }, { name: 'button_2_path', selector: { navigation: {} } },
        ]),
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
    };
    return Object.fromEntries(Object.entries(guess).filter(([, id]) => id));
  }

  setConfig(config) {
    if (!config) throw new Error('Invalid configuration');
    this._config = config;
    this._last = null;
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
  }

  disconnectedCallback() { window.removeEventListener('energy-house-part', this._onPart); }
  getCardSize() { return 11; }
  getGridOptions() { return { columns: 'full', rows: 'auto' }; }

  _build() {
    const root = this.attachShadow({ mode: 'open' });
    root.innerHTML = `<style>${CSS}${BAR_CSS}</style><ha-card><div id="container"><div id="scene"><div class="eh-stack"><div class="eh-pic"></div><div class="eh-lbl"></div></div></div><div id="panel"></div></div></ha-card>`;
    this._at = { scene: root.querySelector('.eh-pic'), labels: root.querySelector('.eh-lbl'), panel: root.querySelector('#panel') };
    const open = (ev) => {
      const b = ev.target.closest && ev.target.closest('[data-path]');
      if (!b || (ev.type === 'keydown' && ev.key !== 'Enter' && ev.key !== ' ')) return;
      ev.preventDefault();
      history.pushState(null, '', b.dataset.path);
      window.dispatchEvent(new CustomEvent('location-changed', { detail: { replace: false } }));
    };
    root.addEventListener('click', open);
    root.addEventListener('keydown', open);
  }

  _draw() {
    if (!this._config || !this._hass || !PARTS.art || !PARTS.units || !PARTS.houses || !PARTS.draw) return;
    const c = { ...this._config, ...skyOf(this._hass, this._config) };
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
    this._last = used;
    if (!this._at) this._build();
    const links = [1, 2].filter((n) => c[`button_${n}_name`] && c[`button_${n}_path`])
      .map((n) => `<div role="link" tabindex="0" data-path="${esc(c[`button_${n}_path`])}"><span>${esc(c[`button_${n}_name`])}</span><svg width="18" height="18" viewBox="0 0 18 18" xmlns="http://www.w3.org/2000/svg"><path d="M7 4 L12 9 L7 14" fill="none" stroke="#858585" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></div>`).join('');
    const battery = String(c.battery_name || '').trim().replace(/^generic$/i, '') || 'Battery';  // Generic reads "Battery" on the card
    const look = { house: houseOf(c, this._hass), carPic: carOf(c, this._hass), unit: unitFor(battery), car: esc(String(c.car_name || 'Car').toUpperCase()), battery: esc(battery), batteryCaps: esc(battery.toUpperCase()), links: links ? `<div class="es-links"${c.bar_hide || noBattery(c) ? ' style="margin-top:auto;padding-top:26px"' : ''}>${links}</div>` : '',
      car2, charger2, carPic2: carOf(c, this._hass, '2'), body2: c.car2 === 'suv' ? 'suv' : 'sedan', car2Name: esc(String(c.car2_name || 'Car 2').toUpperCase()),
      body: c.car === 'suv' ? 'suv' : 'sedan', noCar: carGone, noCharger: chargerGone, noSolar: !!c.solar_none, noBattery: noBattery(c), gridDown: gridDownOf(c, this._hass), bar: !c.bar_hide && !noBattery(c), barColor: barColor(c), barMove: barMove(c), reserve: reserveOf(c, this._hass) };
    const states = view(this._hass, c);
    for (const part of ['scene', 'labels', 'panel']) {
      const html = PARTS.draw[part](states, look);
      if (html === this._shown[part]) continue;            // unchanged: leave it, so its pulses keep running smoothly
      this._shown[part] = html;
      this._at[part].innerHTML = html.replace(/@@ART(\d+)@@/g, (_, n) => PARTS.art[+n]);
    }
    // the status column is drawn again whenever a figure changes: keep the bar's animation running on, not starting over
    const bar = this._at.panel.querySelector('.es-bar i');
    if (bar && bar.getAnimations) bar.getAnimations({ subtree: true }).forEach((a) => { a.startTime = 0; });
  }
}

if (!customElements.get('energy-house-card')) customElements.define('energy-house-card', EnergyHouseCard);
window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === 'energy-house-card')) {
  window.customCards.push({ type: 'energy-house-card', name: 'Tesla-Style Energy House Card', preview: true,
    description: 'The house with live solar, battery, grid and car power, and the system status beside it.' });
}
console.info(`Tesla-Style Energy House Card ${VERSION}`);
