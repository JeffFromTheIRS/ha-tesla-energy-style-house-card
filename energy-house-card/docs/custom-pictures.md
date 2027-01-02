# Design Guide: Your Own House and Car Pictures

With **House: Custom** the card shows a picture of your own home. With **Car: Custom** it shows your own car. The card then draws on top: the conduits and the power flowing along them, the meter box, the labels and, if you turn them on, its wall charger and battery.

These pieces are drawn from one fixed camera angle, the same one the built-in houses use. A picture taken from that angle lines up with them. A picture taken from another angle makes the meter box, charger and battery look stuck on. This guide covers how to make a picture that fits:

1. [The camera angle](#1-the-camera-angle)
2. [Framing: zoom and focus](#2-framing-zoom-and-focus)
3. [What to leave out](#3-what-to-leave-out)
4. [Placing the spots](#4-placing-the-spots)
5. [Running the conduits](#5-running-the-conduits)
6. [Placing the labels](#6-placing-the-labels)
7. [The car picture](#7-the-car-picture)
8. [Tips for the Tesla-app look](#8-tips-for-the-tesla-app-look)
9. [Checklist](#9-checklist)

If you'd like an AI to make the pictures for you, give it [ai-design-brief.md](ai-design-brief.md).

---

## 1. The camera angle

<img alt="The camera angle from above, from the side, and as it looks in the picture" src="camera-angle.svg" />

- **Stand off the front corner of the house**, so you see two walls: the front (the street side, with the garage door) and one side.
- **Turn 40° from square-on to the side wall** (50° from square-on to the front). The side wall then looks a little wider than the front.
- **Look down 15–17°**, as if from a second-floor window across the street.
- **Use a long lens from far away.** A zoom lens works, so does a drone that stands well back, or an orthographic camera in a 3D app. Walls should stay upright and parallel lines should stay parallel. A wide-angle shot from close up bends the house and won't line up. The built-in houses use a 10° field of view, which is almost orthographic.

**Check your picture.** The bottom of the front wall should climb to the left at about 17°. The bottom of the side wall should climb to the right at about 12°. Every wall edge should be vertical.

**The mirror image works too.** If your house looks better from the other front corner, shoot it that way. Then the front faces down-right and the side faces down-left. The meter box, charger and battery each have a **Faces** setting (Left or Right) that turns them to either wall.

## 2. Framing: zoom and focus

- **Shape: 2:1**, for example 2000 × 1000 px (at least 1600 × 800). The card fits your picture into a 2:1 area, centred across, with the picture's bottom edge on the bottom of that area. A narrower picture leaves space at the sides. A wider one comes out shorter.
- **What fills the frame:** the whole house, plus a strip of ground in front of it. The ground carries the driveway where the car parks and the line the grid comes in on. Aim for the house to take 60–75% of the width, the roof's peak 5–10% below the top edge, and the ground running to the bottom edge.
- **Scale:** about 20 m (65 ft) of ground should span the picture's width at the house. The card's meter box, charger, battery and car are sized for that. If your picture is zoomed in further or out further, use the size settings (**Meter Box Size**, **Charger Size**, **Battery Size** and **Car Size**) to match.
- **Edges:** keep the outer 3% plain. The card fades the picture's edges into the background. The labels' text sits just above and just below the picture.
- **Focus:** everything sharp, front to back. No depth-of-field blur and no motion blur.
- **File:** PNG or WebP. A cutout with a transparent background looks best, because the card's own sky, sun, clouds and weather then show behind your house. Keep it under about 1 MB (WebP at 85–90% quality is plenty).
- **Night picture (optional):** take it with exactly the same camera, framing and size, so it lines up with the day picture when the card fades between them at sunset. Without one, the card darkens your day picture at night.
- **Privacy:** pictures end up in screenshots. Remove house numbers, licence plates and people.

Add the picture in the card editor under **House → House Picture**, and a night picture under **House Picture (Night)**. You can upload it there, or put it in Home Assistant's `/config/www/` folder and type its link, like `/local/my-house.webp`.

## 3. What to leave out

The card draws these itself, so keep them out of your picture, or they'll show twice:

- the meter box, and the conduits between the meter and the other parts;
- the wall charger (a Tesla Wall Connector), if you turn on **Wall Charger on House Picture**;
- the battery, if you turn on **Battery on House Picture** (it shows once **Battery Power** or **Battery Level** is set);
- the car, if you use a car picture (leave its parking space empty);
- any text, labels or arrows.

Your solar panels stay in the picture: the card doesn't draw panels on a Custom house.

**The garage door:** draw it closed, with straight sides and a flat top. Then give the card its four corners under **Garage Door** (section 4). While the car is home, the card opens the door, darkens the garage behind it and parks the car inside, tail out, as on the built-in houses. While the car is away, your picture shows as drawn, with the door closed. A door on the front wall or on the side wall both work. If the card's wall charger hangs inside the garage (its spot inside the door), it shows only while the door is open. Put it high, on the side of the door where its bottom edge sits higher in the picture, as on the built-in houses: the parked car covers the other side, and up high its cable clears the floor.

**Garage Door Style** (in the House settings) can draw the shut door over the one in your picture: Roller, Glass, Raised Panel, Flush or Carriage, or **Custom** for a picture of your own door. **Default** leaves your picture's door as you drew it. The style needs **Garage Door** set, and it fills exactly the four corners you give, so measure the opening itself, not its trim. For **Custom**, use a picture of the door seen straight on (not at an angle), shut, and cut right at its edges: the card stretches it onto the door's corners and darkens it at night. With **No Car**, a garage with the charger inside stays open, so no style shows on it.

Without **Garage Door**, the card lays your car picture over the house at the car spot while the car is home, so put that spot on the driveway in front of the garage.

## 4. Placing the spots

<img alt="An example picture with each spot, a conduit bend and the percent rulers" src="spots-and-conduits.svg" />

Each part has a spot on your picture, under **House → Spots**. Spots are in percent of **your picture**, not of the card: **Horizontal** from its left edge, **Vertical** from its top edge. Decimals work in every position box, so you can split the difference: 3.5 sits between 3 and 4.

To read a spot, open the picture in any image editor and hover over the point. Note its pixel position, then work out:
`Horizontal = x ÷ picture width × 100` and `Vertical = y ÷ picture height × 100`.

| Spot | Put it | What the card does there |
|---|---|---|
| **Meter Box** | The middle of where the meter box hangs on a wall, about chest height | Draws its meter box there, over the conduits' ends. Set **Meter Box Faces** to the wall it hangs on. |
| **Solar** | Where the panels' wire comes off the roof. The roof edge straight above the meter is the tidiest. | Starts the solar conduit |
| **Home** | Where the house's own line goes into the wall, level with the meter | Starts the home conduit |
| **Battery** | Where the battery's wire leaves it: on its side toward the meter, about meter height | Starts the battery conduit. With **Battery on House Picture**, the card stands its battery here. Set **Battery Faces**. |
| **Grid** | Where the grid comes in: out on the ground towards the street or the pole | Starts the grid conduit |
| **Car** (and **Second Car**) | The middle of the parking space, on the driveway | Centres your car picture here (not used with **Garage Door**) |
| **Garage Door** (and **Second Garage Door**) | The door's four corners as `horizontal,vertical` pairs, in any order, for example `21,65 32,71 32,49 21,42` | Opens the door and parks the car inside while it is home. The car's label line points at the door unless you set it. One wide door for two cars: enter the same corners for both, and they park side by side. Do the same for a second charger that hangs in the first garage: the shut door then hides it |
| **Charger** (and **Second Charger**) | The middle of the charger, on its wall (under **Charger**, or **Charger → Second Charger**) | Draws its wall charger here, a Tesla Wall Connector (Gen 3). Its handle sits in the charger until the car is plugged in. Set **Charger Faces**. **Plug Horizontal** and **Plug Vertical** say where the car's charge port is, counted from the charger: while the car is plugged in, the cable hangs from the charger to the floor and up into the port. The car is drawn over the plug, so it shows best at the car's edge (with a garage door set and the charger outside it, the plug is on top). |

The second car's and second charger's settings appear once **Add Second Car** (under **Car**) and **Add Second Charger** (under **Charger**) are on.

## 5. Running the conduits

Each conduit runs in straight lines from its spot to the meter. Out of the box it goes in one straight line. To bend it, list the points it bends at under **House → Conduits**: `horizontal,vertical` pairs in percent, in order from the part, separated by spaces, for example `66,82` or `40,30 45,60`.

Real conduits run along walls and along the ground, never across a wall at a slant. To make yours look real:

- **Up and down a wall:** keep both ends at the same Horizontal. In the example, solar comes straight down the side wall into the meter.
- **Along a wall at one height:** put the spot level with the meter on the same wall. The run then follows the wall's slant (about 12° on the side, 17° on the front). In the example, the battery and home lines do this.
- **To the ground and out:** add a bend at the foot of the wall straight under the meter. The conduit then runs down the wall, turns, and goes out across the ground, square to the wall. In the example, that's the grid with its bend at `66,82`.
- **Don't cross** one conduit over another, and don't run two along the same line.
- **Give the grid room.** Make the grid's first run (from its spot to its first bend, or to the meter if it has no bends) at least about 10% of the picture long. That's where the card lays its X across the line while the grid is down (with **Grid Status** set). The X sits 60% of the way along that run, moved nearer the grid's spot if the meter box would cover it.

The example in the picture above, as card settings:

```yaml
type: custom:energy-house-card
house: custom
house_picture: /local/my-house.webp
meter_facing: right
spot_meter_x: 66
spot_meter_y: 68
spot_solar_x: 66
spot_solar_y: 42
spot_home_x: 75
spot_home_y: 64
spot_battery_x: 60
spot_battery_y: 71
spot_grid_x: 81
spot_grid_y: 91
conduit_grid: "66,82"
spot_car_x: 15
spot_car_y: 66
battery_show: true
battery_facing: right
label_solar_x: 52
label_solar_y: 40
label_home_x: 86
label_home_y: 60
label_battery_x: 60
label_battery_y: 76
label_battery_side: left
label_grid_x: 76
label_grid_y: 89
```

Add your own sensors too (`solar_power`, `battery_power`, `battery_level`, `grid_power`, `home_power`): the solar and battery conduits, the battery and their labels appear only once their sensors are set.

How it looks on the card, by day and during a grid outage at night:

<img alt="The example house on the card by day, and at night during a grid outage" src="example-on-card.webp" />

## 6. Placing the labels

Each label (Solar, Home, Battery, Grid, Car) has a thin line from its text down (or up) to a point on your picture. These are under **House → Labels**, apart from the conduits:

- **Line End Horizontal** and **Line End Vertical**: where the line touches your picture, in percent of the picture. Pick something that clearly *is* the part: the panels, the battery, the grid line near the street, a wall of the house, the car.
- **Text Vertical**: how far down the card the text sits, in percent of the card. By default the top row is at 14.5% (Solar, Home, Car) and the bottom row at 80.9% (Battery, Grid).
- **Text Side**: which side of its line the text sits on.

Labels in the same row need room: keep their lines about 15% of the picture apart across, or set one's **Text Side** to Left. In the example above, the Battery and Grid lines are only 16% apart, so Battery's text sits on the left of its line.

## 7. The car picture

<img alt="The card's own cars, seen from behind" src="../assets/car.webp" height="150" /> <img alt="" src="../assets/car_suv.webp" height="150" />

*The card's own cars, made to the same angle as its houses.*

- **Same camera as the house:** turned 40°, looking down 15–17°, with a long lens. A car shot from another angle looks pasted on.
- **In a garage** (on Classic, Compound and Modern, or on a Custom house with **Garage Door** set) the car parks nose-first, so it is seen **from behind**: the tail points to the lower left and the right side runs back up to the right. The card puts your picture's lower-left corner at the garage door and cuts it to the door opening, so only the back half shows.
- **On a Custom house without Garage Door**, match how the car stands on your picture: nose in or nose out (turn the car round). The card centres the picture on the car spot.
- **Crop tight** to the car, with no empty margins: the card sizes the picture by its edges. A long, low picture of about 2:1 to 2.3:1 works well.
- **Transparent background**, with no ground and no shadow around it. A soft dark patch right under the tyres is fine.
- **Matte, without reflections** of trees or sky. They give away a photo and don't match the card.
- Fine-tune with **Car Size**, **Move Horizontally** and **Move Vertically** under **Car** (or **Car → Second Car**).

**Car Picture (Charge Port Open)** (optional) takes the place of your car picture while that car is plugged in at home. Make it from the same picture, with only the charge port changed, and save it with the same size in pixels and the same crop. Crop both alike, around whichever needs more room, so the car doesn't move when they swap. Both use the same **Car Size**, **Move Horizontally** and **Move Vertically**. It shows while **Charger: Vehicle Connected** and **Car: Charge Cable** both say plugged in (on, or a charging state like Charging or Stopped) and **Car Location** is home. If **Car: Charge Cable** is your car's charging state, you can leave **Car Location** empty; your car then shows only while it is plugged in. (Without a sensor on the charger itself, set **Car Location** too: it tells charging at home from charging elsewhere.) The first two are under **Charger**, or **Charger → Second Charger** for the second car, so it never shows for a car without its charger. Until it has loaded, and whenever the car is home but unplugged, your normal car picture shows. If the card draws your charger, set **Plug Horizontal** and **Plug Vertical** so that the plug meets the open port.

The Generic Sedan and Generic SUV are drawn only inside a garage: on the built-in houses, or on a Custom house with **Garage Door** set (there, **Car Size** sizes them too). On a Custom house without it, use a car picture of your own.

## 8. Tips for the Tesla-app look

The look to aim for is a softly lit scale model on a dark background, not a photo.

- **Simple and clean.** Plain shapes with crisp edges. Leave out clutter: bins, hoses, trees in front of the house, power lines, street cars, people.
- **Dark, quiet colours.** Charcoal walls, the side in shadow a step darker than the front, a slightly lighter roof, and plain grey windows. The built-in houses use about:
  | | |
  |---|---|
  | Front walls | `#37383c` to `#28292c` |
  | Side walls (in shade) | `#1d1e21` to `#141517` |
  | Roof | `#434448` to `#343538` |
  | Windows | `#73757d` by day, `#3d3f45` in the dark |
  | Solar panels | `#2d2b3b` to `#181820` |
  | Edges and trim | `#5c5e63`, `#4b4c50` |

  Keep accents (a door, a red brick) muted and dark.
- **Soft light** from above and to the left, like a bright overcast sky. Soft shadows, a little darkening where the walls meet the ground, and no harsh sun, flare or glare.
- **Matte everything.** No glossy surfaces and no mirror-like windows.
- **No sky.** Don't paint a sky, clouds or a sun: the card draws its own and changes it with the time of day and the weather. A transparent background is best. Second best is a plain dark ground that fades away towards the edges.
- **Solar panels** dark navy-black, with thin light frame lines.
- **At night:** the same picture with the windows lit warm (around `#f4ecd6`), everything else a step darker.
- **Cars:** the card's own cars are white with dark red tail lights and smoky windows. A white, silver or grey car fits the look best, but any colour works.

### Three ways to make it

- **A 3D model** gives the best result: Blender, SketchUp, Sweet Home 3D or similar. Set the camera as in section 1, or use an orthographic camera at the same angles. Use matte grey materials and render with a transparent background. In Blender, with the house's front facing −Y and its right side facing +X, the camera's rotation is X 75°, Y 0°, Z 50°. Use an orthographic scale of about 20 m, or a 200 mm lens from far away, and turn on Render → Film → Transparent.
- **A photo:** shoot from well back at the front corner with a zoom, from a little above (an upstairs window or a drone), on an overcast day. Remove the background with any background remover, then lower the saturation and darken it to the colours above.
- **An AI image tool:** give it [ai-design-brief.md](ai-design-brief.md), or at least the angle, framing and colours above. Then check the slants from section 1: image tools often get the angle wrong.

## 9. Checklist

- [ ] Seen from a front corner, turned 40° from the side, looking down 15–17°, walls upright
- [ ] Front wall's foot climbs left about 17°, side wall's foot climbs right about 12°
- [ ] 2:1, at least 1600 × 800, house 60–75% of the width, ground to the bottom edge
- [ ] Outer 3% plain, everything sharp, transparent background (or plain dark)
- [ ] No meter box, conduits, charger, battery, car or text in the picture (when the card draws them)
- [ ] Garage door drawn closed with a flat top, and its four corners set in **Garage Door**
- [ ] No house numbers, licence plates or people
- [ ] Night picture (if any) lines up exactly with the day picture
- [ ] Spots set, Meter Box Faces set, conduits run along walls and ground, grid's first run at least 10% long
- [ ] Car picture at the same angle, cropped tight, transparent, matte
- [ ] Car Picture (Charge Port Open), if any, has the same size in pixels and the same crop as the Car Picture
- [ ] After changing pictures, reload the dashboard (Ctrl+F5)
