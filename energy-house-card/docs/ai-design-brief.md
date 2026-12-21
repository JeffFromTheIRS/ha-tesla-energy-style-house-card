# Design Brief for AI: Making a House or Car Picture for the Energy House Card

This file is for an AI assistant (an image model, a 3D or coding agent, or a chat assistant) asked to make a **house picture** or a **car picture** for the Tesla-Style Energy House Card (`custom:energy-house-card`), a Home Assistant dashboard card. Follow it exactly. The people's version, with diagrams, is [custom-pictures.md](custom-pictures.md).

## What the card does with the pictures

- **House: Custom** shows one picture of the user's home. On top of it the card draws the conduits with the power flowing along them, a meter box, labels, and optionally its own wall charger and home battery. All of these are drawn from one fixed camera. **The picture must be made from that same camera, or nothing will line up.**
- **Car: Custom** shows one cutout picture of the user's car, at the same camera angle. It is a separate picture: while the car is home, the card parks it inside the garage (when the garage door's corners are set) or lays it over the house at the car spot. While the car is away, nothing is drawn. **Always render the car on its own, never in the house picture** (see "The car picture").
- Never copy pictures, icons or logos from Tesla's app or any other product. Make original art.

## Deliverables

| File | Required | Spec |
|---|---|---|
| `house.webp` (or `.png`) | yes, for a house | 2:1, 2000 × 1000 px (minimum 1600 × 800), RGBA with a transparent background, under about 1 MB |
| `house-night.webp` | optional | Pixel-for-pixel the same camera, framing and size as `house`, with the lights on |
| `car.webp` (or `.png`) | yes, for a car | A render of the car alone, made separately from the house. RGBA, transparent, cropped to the car's own edges (no margin), about 2:1 to 2.3:1, about 800 px wide |
| `car-port-open.webp` | optional | Pixel-for-pixel the same camera, crop and size as `car`, with only the charge port open |
| Card settings (YAML) | yes, for a house | The spots and conduit bends measured on *your* picture (see "Settings to return"), so the user can paste them in |

## The camera (must match)

The camera is the same for the house and the car.

- **Yaw:** the camera stands off the house's **front-right corner** (as seen from the street). Its line of sight is **40° from square-on to the right side wall** and **50° from square-on to the front**. In the picture, the front wall (street side, garage door) faces **down-left** and the side wall faces **down-right** and looks a little wider.
- **Pitch:** looking **down 15°** (a range of 15–20° is acceptable).
- **Lens:** orthographic, or a 10° horizontal field of view from far away (a 200 mm lens on a 36 mm sensor). No wide-angle distortion. Verticals stay vertical, and parallel lines stay parallel.
- **The mirror image is allowed** (camera off the front-left corner) if the user asks or the house reads better that way. Say so in the settings you return: the parts' `*_facing` values then swap.

**Check before you deliver** (measure on the image):
- The foot of the front wall climbs to the **left** at **17° ± 3°**.
- The foot of the side wall climbs to the **right** at **12° ± 3°**.
- Every vertical edge is vertical (within 1°).
- If any check fails, redo the image. Don't explain it away.

### Blender (preferred when you can run 3D)

```python
import bpy, math
from mathutils import Vector
scene = bpy.context.scene
# The house: front (street side) facing -Y, right side facing +X, ground at z = 0, centred near the origin.
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam); scene.camera = cam
cam.rotation_euler = (math.radians(75), 0, math.radians(50))   # 15 deg down, turned 40 deg from the right side
cam.data.type = "ORTHO"; cam.data.ortho_scale = 20.0           # about 20 m across the picture at the house
forward = cam.rotation_euler.to_matrix() @ Vector((0, 0, -1))
target = Vector((4.0, 5.0, 2.0))                                # roughly the house's middle: adjust to frame it
cam.location = target - forward * 60
scene.render.resolution_x, scene.render.resolution_y = 2000, 1000
scene.render.film_transparent = True
scene.render.engine = "CYCLES"                                  # for the house and the car alike (the car's shadow catcher needs it)
```

- With a perspective camera instead: `cam.data.lens = 206` (36 mm sensor) at about 115 m from the target. Use `clip_end = 1000`.
- Frame it: the whole house plus the ground in front of it (driveway, and the strip the grid line comes in over). The house should take 60–75% of the width, the roof's peak should sit 5–10% below the top edge, and the ground should run to the bottom edge. Keep the outer 3% empty or plain: the card fades the edges.
- Render the house with no car in the scene: no car on the driveway and no car shadow. The car is a second render (see "The car picture").
- Scale: about 20 m across at the house. The card draws its meter box, charger, battery and car to that scale. If you frame tighter or wider, tell the user which size settings to change (`meter_size`, `charger_size`, `battery_size`, `car_picture_size`, in percent, default 100).

### Image-generation models

Image models rarely hit an exact angle, so state it plainly, generate several, and keep only one that passes the checks above. A prompt that works:

> Original 3D architectural scale model of [the house: storeys, roof shape, garage position, materials], seen from its front-right corner, three-quarter view: the camera is turned 40 degrees from square-on to the right side wall and looks down 15 degrees, with an orthographic, telephoto look (no perspective distortion, vertical walls). The front with the garage door faces down-left, the right side wall faces down-right. A clean matte clay-model look: charcoal-grey walls, the side wall in soft shade, a slightly lighter dark-grey roof, near-black windows with a faint violet tint, dark navy solar panels with thin light frames [if the house has them]. Soft overcast light from the upper left, soft contact shadows. The whole house with a strip of empty driveway and ground in front, centred, filling about 70% of the width. Transparent background [or: a plain flat very dark background, #1c1c1e]. No sky, no clouds, no sun, no trees in front, no people, no cars, no text, no logos, no meter box, no cables or conduits. 2:1 aspect ratio, everything in sharp focus.

If the tool can't output transparency, use the plain dark background, then remove it.

Make the car in an image of its own, with its own prompt (see "The car picture"). Never generate the house and the car together and cut the car out: that leaves a hole in the driveway, and the car's shadow and reflections stay behind on the house.

## Look (Tesla-app style)

- A softly lit scale model, not a photo. Plain shapes, crisp edges, no clutter (bins, hoses, plants in front of walls, power lines, street furniture, people).
- **Palette** (the card's built-in houses):

  | Part | Colour |
  |---|---|
  | Front walls | `#37383c` → `#28292c` (top → bottom) |
  | Side walls (in shade) | `#1d1e21` → `#141517` |
  | Roof | `#434448` → `#343538` |
  | Windows | `#2d2b3b` → `#181820` |
  | Edges and trim | `#5c5e63`, `#4b4c50`, fascia `#26272a` |
  | Window light (night only) | warm `#f4ecd6` |

  The user's real colours are fine if they ask for them, but keep them desaturated and dark, close to these values.
- **Light:** soft key light from the upper left and slightly behind the camera, plus soft ambient light. Gentle contact shadows and ambient occlusion where walls meet the ground. No hard sun shadows, no bloom, no lens flare.
- **Materials:** matte (roughness about 0.6–0.9). No mirror reflections on windows, the car or the ground.
- **Night version:** the same render with the windows lit warm and the rest about one step darker. Change nothing else, not even by a pixel.

## Keep out of the picture

The card draws these, so they must not be in the picture:

- the electrical meter box and any conduits or cables between the parts;
- a wall charger (EV charger) and its cable, when the user wants the card's own, a Tesla Wall Connector (Gen 3) (`charger_show: true`);
- a home battery, when the user wants the card's own (`battery_show: true`);
- the car and its shadow (leave its parking space on the driveway empty: the car is its own picture). If you start from a photo with the user's car in it, take the car out and fill in the driveway behind it;
- text, labels, arrows, watermarks.

Draw the garage door **closed**, with straight sides and a flat top, and return its four corners as `garage_door`. While the car is home, the card opens the door, darkens the garage behind it and parks the car inside, tail out. While the car is away, the picture shows as drawn. A door on the front wall or on the side wall both work. A charger hung inside the garage (`spot_charger_x/y` inside the door) shows only while the door is open. Place it high, beside the jamb whose foot is higher in the picture (the parked car covers the other jamb), so the car does not hide it and its cable clears the floor.

The card can also draw the shut door itself over the picture's (`garage_door_style`: `roller`, `glass`, `panel`, `flush` or `carriage`), or lay a straight-on picture of the user's own door on it (`garage_door_style: custom` with `garage_door_picture`). Either way it fills exactly the four corners in `garage_door`, so they must be the opening's. If asked for that door picture, make it seen straight on, shut, cut right at the door's edges, with no frame, wall or shadow around it.

**Privacy:** if you start from a photo of a real home, remove house numbers, licence plates, people and anything else that identifies the place.

## The car picture

Render the car **on its own, as a separate picture**: never inside the house picture, and never cut out of a house render. The card lays the car over the house only while it is home, so the house picture needs an empty parking space, and the car picture holds nothing but the car and its soft shadow.

- The same camera as the house (yaw 40°, pitch 15°, orthographic or a 10° field of view).
- **For a garage (Classic, Compound, Modern, or a Custom house with `garage_door`):** the car is parked nose-first, so it is seen **from behind**. The tail points down-left and the car's right side runs back up to the right. In the Blender frame above, the car's nose points **+Y**. The card puts the picture's lower-left corner at the garage door and cuts it to the door opening.
- **For a Custom house without `garage_door`:** match the parking space in the user's picture, nose in (nose +Y) or nose out (turned 180°, nose −Y). The card centres the picture on the car spot.
- **Crop to the car's own edges:** find the bounding box of the alpha channel and crop to it, with no margin. The card sizes the picture to fit a 360 × 160 box (then by `car_picture_size`), so empty margins make the car small and off-centre.
- Transparent background, with no ground showing (a shadow-catcher ground, which leaves only the shadow, is fine). A soft dark contact shadow under the tyres only.
- Paint as the user asks. If they don't say, use white or light grey (the card's own cars are white with dark red tail lights and smoky glass). Use matte paint: no environment reflections.
- No licence plate text.
- **Optional, the charge port open** (`car_picture_port_open`): the card shows this picture instead of `car_picture` while the car is plugged in at home. Change only the charge port, with no cable (the card can draw one). Crop both pictures with **one** box, around whichever needs more room, so they have the same size in pixels and the car does not move when the card swaps them.

**Check the angle** (on the car itself): the line along the foot of the tail (or of the nose, for nose out) climbs to the **left** at **17° ± 3°**, the line through the near side's two tyre contact points climbs to the **right** at **12° ± 3°**, and vertical edges are vertical. These are the house's slants. If they fail, redo the car.

### Rendering the car on its own in Blender

Render the house first, with every part of the car hidden, so the driveway is empty and has no car shadow. Then render the car in a second render:

- **The same camera rotation and the same lights** as the house. Aim at the car's middle and zoom in. The card sizes the picture by its edges, so the angle must match the house but the zoom need not.
- **The house gone from the render** (`hide_render`), not just hidden from the camera. Then none of it shows in the car's windows or paint, or shades the car, and the car looks right wherever the user parks it.
- **A shadow-catcher ground** under a transparent film: the render keeps the car and its soft shadow on the ground, and nothing else.

```python
# Following on from the house camera above (cam, forward, scene).
car_root = bpy.data.objects["Car"]                    # the car's top object
car_parts = [car_root] + list(car_root.children_recursive)

# 1. The house, with no car.
for o in car_parts:
    o.hide_render = True
scene.render.filepath = "//house.png"
bpy.ops.render.render(write_still=True)

# 2. The car on its own: the house gone from the render, the lights kept.
for o in scene.objects:
    if o.type == "MESH":
        o.hide_render = o not in car_parts
pts = [o.matrix_world @ Vector(c) for o in car_parts if o.type == "MESH" for c in o.bound_box]
middle = sum(pts, Vector()) / len(pts)
bpy.ops.mesh.primitive_plane_add(size=20, location=(middle.x, middle.y, 0))
bpy.context.active_object.is_shadow_catcher = True    # the ground keeps only the car's shadow
cam.location = middle - forward * 60                  # aim at the car
cam.data.ortho_scale = 7.0                            # zoom in: a 5 m car comes out about 870 px wide
scene.render.resolution_x, scene.render.resolution_y = 1200, 600
scene.render.film_transparent = True
scene.render.filepath = "//car-full.png"
bpy.ops.render.render(write_still=True)
```

Then crop it to the car's own edges and save it (Python with Pillow):

```python
from PIL import Image
im = Image.open("car-full.png").convert("RGBA")
solid = im.getchannel("A").point(lambda a: 255 if a > 8 else 0)   # ignore the shadow's faintest edge
im.crop(solid.getbbox()).save("car.webp", quality=90)
```

With a charge-port-open picture too, render it from the same camera and resolution, then crop **both** with one shared box instead:

```python
from PIL import Image, ImageChops
pair = [Image.open(f).convert("RGBA") for f in ("car-full.png", "car-port-open-full.png")]
solid = [im.getchannel("A").point(lambda a: 255 if a > 8 else 0) for im in pair]
box = ImageChops.lighter(*solid).getbbox()        # around whichever picture needs more room
for im, name in zip(pair, ("car.webp", "car-port-open.webp")):
    im.crop(box).save(name, quality=90)
```

### Making the car with an image model

Make the car in an image of its own. A prompt that works:

> Original 3D scale model of a [colour] [car type], on its own, seen from its right rear corner [for nose out: its left front corner]: the camera is turned 40 degrees from square-on to the car's side and looks down 15 degrees, with an orthographic, telephoto look (no perspective distortion). The tail [nose] faces down-left, and the right [left] side faces down-right and runs back up to the right. Matte paint with no reflections, dark smoky windows, dark red tail lights. Soft light from the upper left, a soft contact shadow under the tyres only. Transparent background [or: a plain flat very dark background, #1c1c1e]. No ground, no road, no house, no garage, no people, no text, no badges or logos, no licence plate text. The whole car in frame and in sharp focus, wide 2:1 aspect ratio.

Generate several, keep one that passes the angle check, remove the background if needed, and crop it to the car's edges.

**From a photo of the user's own car:** only a photo taken from this angle works (from well back at the right rear corner, or the left front corner for nose out, slightly above, with a zoom lens). Cut the car out, remove the plate text, make the paint matte, and crop it.

## Settings to return (house)

Measure every spot on **your finished picture** in percent: `horizontal = x / width × 100` from the left edge, `vertical = y / height × 100` from the top edge. One decimal is enough (`3.5`). In Blender, use `bpy_extras.object_utils.world_to_camera_view(scene, cam, point)`: it returns `(u, v)` with v counted from the bottom, so `horizontal = u × 100` and `vertical = (1 − v) × 100`.

| Setting | Put it at |
|---|---|
| `spot_meter_x/y` | The middle of where the meter box hangs on a wall, about 1.4 m up. Set `meter_facing: right` for a wall facing down-right (the side), `left` for one facing down-left (the front). |
| `spot_solar_x/y` | Where the panels' wire leaves the roof. Best: the roof edge straight above the meter. |
| `spot_home_x/y` | Where the house's own line enters the wall, on the meter's wall, level with the meter. |
| `spot_battery_x/y` | Where the battery's wire leaves it, on its side toward the meter, level with the meter. Also `battery_facing`. |
| `spot_grid_x/y` | On the ground where the grid comes in, toward the street or the pole, 3–5 m out from the wall. |
| `spot_car_x/y` | The middle of the parking space. Not used with `garage_door`. |
| `garage_door_style` | Optional. `default` (the picture's own door), `roller`, `glass`, `panel`, `flush`, `carriage`, or `custom` with `garage_door_picture`: the shut door drawn over the picture's. Needs `garage_door`. |
| `garage_door` | The garage door's four corners, as `"horizontal,vertical horizontal,vertical horizontal,vertical horizontal,vertical"`, in any order. Measure the opening itself, not its trim. For a second car's door, `garage_door_2`. |
| `spot_charger_x/y` | The middle of where the charger hangs, on a wall beside the parking space. Also `charger_facing`. |
| `charger_plug_out`, `charger_plug_down` | The car's charge port, counted from the charger in percent of the house picture: out on the side the charger faces, and down. While the car is plugged in, the cable hangs from the charger to the floor and up into the port. |
| `conduit_<solar|home|battery|grid>` | Bend points, in order from the part, as `"horizontal,vertical horizontal,vertical"`. Leave it out for a straight run. |
| `label_<part>_x/y` | Where each label's thin line touches the picture: on the panels, the battery, the grid line near the street, a wall, the car. Labels in one row (Solar, Home, Car on top; Battery, Grid below) need their lines about 15% apart across; otherwise set one's `label_<part>_side: left`. |

**Conduit rules:** runs go straight up or down a wall, or along a wall at one height (following the wall's slant), or along the ground square to a wall. Never diagonally across a wall face. The usual grid route is a bend at the foot of the wall straight under the meter: from the grid spot along the ground to that bend, then up into the meter. Make the grid's first run (from its spot to its first bend) at least 10% of the picture long, because the card lays an X across it during a grid outage. Conduits must not cross or overlap.

Return the settings as YAML the user can paste into the card's code editor:

```yaml
type: custom:energy-house-card
house: custom
house_picture: /local/house.webp
house_picture_night: /local/house-night.webp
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
garage_door: "21,65 32,71 32,49 21,42"
label_solar_x: 52
label_solar_y: 40
label_home_x: 86
label_home_y: 60
label_battery_x: 60
label_battery_y: 76
label_battery_side: left
label_grid_x: 76
label_grid_y: 89
car: custom
car_picture: /local/car.webp
car_picture_port_open: /local/car-port-open.webp   # leave out if you made none
```

Tell the user to copy the files into Home Assistant's `/config/www/` folder (or upload them in the card editor), and to reload the dashboard with Ctrl+F5.

## Final check (do it, then report it)

1. The slants pass: front foot 17° ± 3° climbing left, side foot 12° ± 3° climbing right, verticals vertical.
2. 2:1, at least 1600 × 800, transparent, everything sharp, outer 3% plain.
3. No meter box, conduits, charger, battery, car, text or logos in the house picture. The garage door is drawn closed and its corners are returned.
4. The night picture (if made) matches the day picture exactly, apart from the lighting.
5. The car is its own picture, rendered on its own (not in or cut out of the house picture), at the same angle, cropped to its edges, transparent and matte. The port-open picture (if made) matches it exactly, apart from the charge port.
6. Every spot is on the right feature of *this* picture, the conduits follow walls and ground, and the grid's first run is at least 10% long.
7. Nothing identifies a real address or person.
