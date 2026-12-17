<h1 align="center">Tesla Energy-styled House Card</h1>

<p align="center">
  <strong>Import a piece of the Tesla app to your Home Assistant dashboard.</strong><br>
  Track your system at a glance - solar, battery, usage, and EV charging.
</p>

<p align="center">
  <a href="https://github.com/JeffFromTheIRS/ha-tesla-energy-style-house-card/releases"><img alt="Latest release" src="https://img.shields.io/github/v/release/JeffFromTheIRS/ha-tesla-energy-style-house-card"></a>
  <a href="LICENSE"><img alt="License" src="https://img.shields.io/badge/License-MIT-yellow.svg"></a>
</p>



A Home Assistant dashboard card that draws your home with its power flowing live along the wires, and a System Status column beside it, in the style of the Tesla app's Energy screen. It works with any solar, battery and grid sensors, not only Tesla's.

*Not made by, affiliated with or endorsed by Tesla.*

## What It Shows

- **The house:** solar, battery, grid, home and car, joined by wires. Pulses run along each wire in the colour of where the power comes from: yellow for solar, green for the battery, grey for the grid.
- **Three houses to choose from**, Classic, Compound and Modern, or a picture of your own home.
- **Your battery:** pick from Tesla Powerwall 2 and 3, EcoFlow Ocean Pro, FranklinWH aPower 2, Enphase IQ Battery 5P and 10C, SolarEdge Nexis, Anker Solix X1, Sigenergy SigenStor, or a generic one. Any other name can be typed in.
- **Your car:** a generic sedan or SUV at the charger, or a picture of your own. It shows when the car is home, plugged in and charging. A home without an electric car or without a charger can hide either one.
- **The sky:** day, dusk and night follow Home Assistant's sun, and clouds, rain and snow follow your weather. Both can be changed in the Sun and Weather tab.
- **System Status:** what powers the home right now, each source with its power and what it is doing, and the battery's charge bar with an optional reserve line.
- **Extras:** energy used this month, the bill so far and its forecast, and up to two buttons that open other dashboard pages.

## Previews

<img alt="The Classic, Compound and Modern houses by day and by night" src="energy-house-card/previews/houses.webp" />

<br> *The Classic, Compound and Modern houses, by day and by night*

<img alt="The Generic Sedan and the Generic SUV in the garage" src="energy-house-card/previews/cars.webp" />

<br> *The Generic Sedan and the Generic SUV*

<img alt="The ten batteries the card can draw" src="energy-house-card/previews/batteries.webp" />

<br> *The batteries to choose from*

<img width="300" alt="The card on a narrow screen" src="energy-house-card/previews/narrow.webp" />

<br> *On a narrow screen, the status column moves below the house*

## Customizable

Create your own house by importing your own home picture and adjust the conduits as needed.

<img width="1508" height="609" alt="msedge_qbTCLHjH5x" src="https://github.com/user-attachments/assets/d68b852f-42c2-4e30-a546-3ad483ccc8de" />

<br> *Example 1: personalized house and vehicle*

## Installing

### HACS/Marketplace

Currently not in HACS/marketplace. TBD

### Manual
1. Copy the five files from [`energy-house-card/dist`](energy-house-card/dist) (`art.js`, `units.js`, `houses.js`, `draw.js` and `card.js`) into `/config/www/energy-house-card/` on your Home Assistant.
2. In **Settings → Dashboards**, open the menu (top right) and choose **Resources**. Add each of the five files as a **JavaScript module**:
   ```
   /local/energy-house-card/art.js
   /local/energy-house-card/units.js
   /local/energy-house-card/houses.js
   /local/energy-house-card/draw.js
   /local/energy-house-card/card.js
   ```
   All five are needed; the order does not matter.
3. Reload the page (Ctrl+F5), edit a dashboard, add a card and search for **Tesla-Style Energy House Card**.

The card is drawn for desktop widths. When you add it, it looks for Tesla's sensor names (`..._percentage_charged`, `..._battery_power`, `..._solar_power`, `..._grid_power`, `..._load_power`) and fills them in if it finds them.

After updating to a new version, reload the page with Ctrl+F5.

## Options

| Tab | Settings |
|---|---|
| Home | Classic, Compound, Modern or Custom (with bends for the conduits on your own picture) and the house consumption entity |
| Solar | No Solar (for a home without solar panels), solar production |
| Battery | No Battery (for a home without a battery), battery product, battery power, battery charge |
| Charge Bar | Charge level bar colors, reserve line and reserve sensor |
| Battery Animation | Animates the charge level bar: Fill Up, Flow, Stripes, Glow, Drain Down or None |
| Grid | Grid power |
| Car and Charger | No Car (the charger stays, in an empty garage), No Charger (the car still shows parked at home), Generic Sedan, Generic SUV or Custom car (your own picture, its size and position), the car's name, charging power, charger and cable sensors, car location, battery, range and charge limit |
| Energy and Bill | Energy this month, bill so far, bill forecast |
| Sun and Weather | The sun the sky follows for day, dusk and night (default `sun.sun`), and the weather it follows for clouds, rain and snow (default `weather.forecast_home`, or the first weather entity) |
| Buttons | Up to two buttons, each with its text and the page it opens |

Power sensors can be in W, kW or MW. Importing from the grid and discharging the battery count as positive.

### Example

```yaml
type: custom:energy-house-card
house: modern
battery_name: Powerwall 3
solar_power: sensor.my_home_solar_power
battery_power: sensor.my_home_battery_power
battery_level: sensor.my_home_percentage_charged
grid_power: sensor.my_home_grid_power
home_power: sensor.my_home_load_power
car_name: My Car
car_power: sensor.my_charger_power
car_plugged_in: binary_sensor.my_charger_vehicle_connected
car_location: device_tracker.my_car_location
car_battery: sensor.my_car_battery_level
```

### Settings Only in YAML

| Setting | What it does |
|---|---|
| `battery_invert: true` | For a battery sensor that counts charging as positive |
| `grid_invert: true` | For a grid sensor that counts exporting as positive |

*Generated with Claude Opus 5.5 and Fable 5.2*
