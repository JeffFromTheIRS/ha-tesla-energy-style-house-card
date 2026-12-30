<h1 align="center">Tesla Energy-styled House Card</h1>

<p align="center">
  <strong>Import a piece of the Tesla app to your Home Assistant dashboard.</strong><br>
  Track your system at a glance - solar, battery, usage, and EV charging.
</p>

<p align="center">
  <a href="https://github.com/JeffFromTheIRS/ha-tesla-energy-style-house-card/releases"><img alt="Latest release" src="https://img.shields.io/github/v/release/JeffFromTheIRS/ha-tesla-energy-style-house-card"></a>
  <a href="https://github.com/JeffFromTheIRS/ha-tesla-energy-style-house-card/blob/main/LICENSE"><img alt="License" src="https://img.shields.io/badge/License-MIT-yellow.svg"></a>
</p>

<img width="3060" height="1242" alt="The card on a desktop, by day" src="https://raw.githubusercontent.com/JeffFromTheIRS/ha-tesla-energy-style-house-card/main/energy-house-card/previews/desktop-day.webp" />

A Home Assistant dashboard card that draws your home with its power flowing live along the wires, and a System Status column beside it, in the style of the Tesla app's Energy screen. It works with any solar, battery and grid sensors, not only Tesla's.

*Not made by, affiliated with or endorsed by Tesla.*

## Table of Contents
1. [Overview](https://github.com/JeffFromTheIRS/ha-tesla-energy-style-house-card#tesla-energy-styled-house-card)
2. [Features](https://github.com/JeffFromTheIRS/ha-tesla-energy-style-house-card#features)
3. [Previews](https://github.com/JeffFromTheIRS/ha-tesla-energy-style-house-card#previews)
4. [Customizable](https://github.com/JeffFromTheIRS/ha-tesla-energy-style-house-card#customizable)
5. [Installing](https://github.com/JeffFromTheIRS/ha-tesla-energy-style-house-card#installing)
6. [Options](https://github.com/JeffFromTheIRS/ha-tesla-energy-style-house-card#options)

## Features

- **System:** your whole energy system and what's powering your home - solar, battery, and/or grid. The power source is color coded like Tesla's app: yellow for solar, green for battery, grey for grid.
- **House:** Classic, Compound, Modern, or a picture of your own home.
- **Battery:** pick from Tesla Powerwalls 2 and 3, EcoFlow Ocean Pro, FranklinWH aPower 2, Enphase IQ Battery 5P and 10C, SolarEdge Nexis, Anker Solix X1, Sigenergy SigenStor, or a generic one.
- **Car:** a generic sedan or SUV, or a picture of your own. Use the entity options to show when the car is home, plugged in and/or charging.
- **Weather:** track time of day and your local weather using Home Assistant's sun and weather entities, and show when your battery's Storm Watch is active.
- **System Status:** what powers the home right now, each source with its power and what it is doing, and the battery's current state of charge with an optional reserve limit line.
- **Extras:** energy used this month, the bill so far and its forecast, and up to two buttons that open other dashboard pages.

## Previews

<img alt="The Classic, Compound and Modern houses by day and by night" src="https://raw.githubusercontent.com/JeffFromTheIRS/ha-tesla-energy-style-house-card/main/energy-house-card/previews/houses.webp" />

<img alt="The Generic Sedan and the Generic SUV in the garage" src="https://raw.githubusercontent.com/JeffFromTheIRS/ha-tesla-energy-style-house-card/main/energy-house-card/previews/cars.webp" />

<img alt="The ten batteries the card can draw" src="https://raw.githubusercontent.com/JeffFromTheIRS/ha-tesla-energy-style-house-card/main/energy-house-card/previews/batteries.webp" />

<img width="300" alt="The card on a narrow screen" src="https://raw.githubusercontent.com/JeffFromTheIRS/ha-tesla-energy-style-house-card/main/energy-house-card/previews/narrow.webp" />

## Customizable

Create your own house by importing your own home picture and adjust the conduits as needed. Add your own car to the garage

<img width="3060" height="1250" alt="The card with a personalized house and car" src="https://raw.githubusercontent.com/JeffFromTheIRS/ha-tesla-energy-style-house-card/main/energy-house-card/previews/custom.webp" />

*Example 1: personalized house and vehicle*

To make your own house and car pictures, follow the [design guide](energy-house-card/docs/custom-pictures.md): the camera angle, framing, where to put the spots and conduits, and tips for the Tesla-app look.

Asking an AI tool to make them? Give it the [design brief for AI](energy-house-card/docs/ai-design-brief.md). Include photos of your house from your desired angle with your prompt, either your own photos or screenshots from Google Maps and/or Street View.

## Installing

If you installed an earlier version with five separate files, first remove those five resources: **Settings → Dashboards**, menu (top right), **Resources**.

### HACS/Marketplace

1. Open HACS, click the three dots (top right) and choose **Custom repositories**
<br>Repository: [https://github.com/JeffFromTheIRS/ha-tesla-energy-style-house-card](https://github.com/JeffFromTheIRS/ha-tesla-energy-style-house-card)
<br>Type: Dashboard
2. Search for **Tesla-Style Energy House Card**, open it and click **Download**
3. Reload the page (Ctrl+F5), edit a dashboard, add a card and search for **Tesla-Style Energy House Card**

### Manual
1. Copy [`ha-tesla-energy-style-house-card.js`](dist/ha-tesla-energy-style-house-card.js) from the `dist` folder into `/config/www/` on your Home Assistant. If you had to create the `www` folder, restart Home Assistant.
2. In **Settings → Dashboards**, open the menu (top right) and choose **Resources**. Add it as a **JavaScript module**:
   ```
   /local/ha-tesla-energy-style-house-card.js
   ```
3. Reload the page (Ctrl+F5), edit a dashboard, add a card and search for **Tesla-Style Energy House Card**.

## Options

| Tab | Settings |
|---|---|
| House | Classic, Compound, Modern or Custom and the house consumption entity. Garage Door Style: Roller, Glass, Raised Panel, Flush, Carriage or a picture of your own door. On Custom, the Garage Door's corners: while the car is home, the card opens the door and parks the car inside |
| Solar | No Solar, solar production |
| Battery | No Battery, battery model, battery power, battery level |
| Charge Bar | State of charge bar colors, reserve line and reserve line sensor |
| Charge Bar Animation | Animates the charge bar while charging and discharging: Fill Up, Flow, Stripes, Glow, Drain Down or None |
| Grid | Grid power, and Grid Status (an on/off grid sensor or an island status sensor): while the grid is down, an X crosses out the grid line, red for an outage or amber when off-grid by choice |
| Car | No Car, Generic Sedan, Generic SUV or Custom image (with an optional second picture, charge port open, shown while the car is plugged in), the car's name, location, battery, range and charge limit. Add Second Car (Compound and Custom houses) |
| Charger | No Charger, charging power, charger and cable sensors (on/off sensors, or the car's charging state, as with Sentry USB). The cable sensor, with the car's location, is what tells your car from another one on the charger. Add Second Charger (Compound and Custom houses) |
| Energy and Bill | Energy this month, bill so far, bill forecast |
| Sun and Weather | The sun the sky follows for day, dusk and night (default `sun.sun`), and the weather it follows for clouds, rain and snow (default `weather.forecast_home`, or the first weather entity). Storm Watch: an on/off sensor; while it is on, System Status shows Storm Watch Active |
| Buttons | Up to two buttons, each with its text and the page (or web address) it opens |

Power sensors can be in W, kW or MW. Range and bills are shown in their sensors' own unit and currency. Importing from the grid and discharging the battery count as positive.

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
car_cable: binary_sensor.my_car_charge_cable
car_location: device_tracker.my_car_location
car_battery: sensor.my_car_battery_level
```

### Settings Only in YAML

| Setting | What it does |
|---|---|
| `battery_invert: true` | For a battery sensor that counts charging as positive |
| `grid_invert: true` | For a grid sensor that counts exporting as positive |

*Generated with Claude Opus 5.5 and Fable 5.2*
