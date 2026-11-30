# Derelict spaceships for Wisp Forge

Open **viewer.html** after extracting the ZIP. Use **Visit** to jump directly to the hangar, then cut or restore room power to compare an encounter in both gravity modes. The preview opens on ship 731 with the Siphon Matron. Ship 1001 has the Choir Bloom in an unpowered arena.

| Control | Powered | Unpowered |
| --- | --- | --- |
| Left / Right | Walk | Thrust sideways |
| Up / Down | Climb a ladder | Thrust up or down |
| Space | Jump | Brake |
| F | Fire staff | Fire staff in drift |

Released thrust carries momentum. Restoring power reintroduces downward acceleration. Geometry shows the collision rectangles. Practice targets respawn, and bosses take three hits. Touch controls follow the active gravity mode.

**previews/deck_plan.png** maps ship 731. **previews/assembled_ship.png** shows the full ship at native scale. The preview folder includes an encounter close-up, room and furniture catalogs, a lighting and pump comparison, and separate animated galleries for robots, aliens, bosses and zero-g.

## Make a new wreck

From the extracted pack, run:

```sh
python generator.py --seed 2045 --out layouts/ship_2045.json
```

Add `--boss hull_reaver`, `--boss siphon_matron`, or `--boss choir_bloom` to select a boss. Use `--no-boss` for a ship without the hangar encounter. The generator uses the Python standard library. A seed fixes the room order, branch, equipment and enemy placements. Use `--no-upper` for a single-deck wreck. Each main deck starts at the transfer lock, passes a junction and ends at the bridge. Two-deck plans add one or two rooms above the junction. Seed 1008 is a single-deck example.

The offline viewer embeds its data. To include another saved layout in its selector, run the following from the pack root with Python and Pillow:

```sh
python -c "import sys; sys.path.insert(0,'source'); import viewer; viewer.build('.')"
```

## Fit and collision

The room art uses a 16-pixel grid. Rooms are 160–384 pixels wide and 128 pixels high. The original open halls have 96 pixels of headroom. Stepped hull profiles in the four new rooms change flight clearance while preserving the continuous passage. Standard side entrances and vertical hatches allow a 48-pixel passage. The mage is about 25 pixels tall, so that leaves 23 pixels of spare clearance at the narrowest connection.

Layout coordinates are native pixels with +X right and +Y down. Rectangles use [x, y, width, height]. Room positions refer to their top-left corner. Furniture positions identify their bottom-center anchor. Enemy positions identify their individual sheet pivot. Use the world's player_spawn and exit as foot positions.

1. Draw the 512 × 192 space field and wreckage layers repeating horizontally. Use the factors in parallax/parallax.json with a common camera. Transparent panes and breaches reveal the space behind the ship.
2. Draw the PNG selected by the room instance’s background field at its x/y position. Each of the 13 room types has a powered image and an unpowered image. Apply its local cutouts to a copy of the room art. Cutouts are instance-specific so the same room can serve as an intact hall or as an upper ladder landing.
3. Draw furniture at its socket, then connector art, enemies, the mage and effects. Furniture sits against the back wall and can be passed in front of. Side caps, floors and ceilings use the generated solids. Some large machinery belongs to the room's back wall.
4. Use global solids for collision, ladders for climb volumes and ports for adjacency. The upper ladder exit can be crossed as a one-way landing while walking. Allow Down to enter the shaft. Unconnected outside ends have both cap sprites and collision.

## Power and shapes

Every instance records its power zone, power state, gravity multiplier and selected background path. The airlock is powered at entry. A ship contains powered and unpowered sections, with encounter placement checked in both. A separate fixture list places status strips, control boxes and salvage relays. Use the off_state field for the individual emergency or dark appearance. The viewer's power button overrides the current room locally.

Each new module supplies collision rectangles that follow its hull: the nacelle tapers, the service well has raised maintenance galleries, the observatory has a domed crown, and the 384 × 128 boss hangar has chamfered shoulders. Use the assembled plan's solids, including join struts and hatch cutouts, for collision in both modes. Keep the world hull in place when switching power.

## Enemies and bosses

| Actor | Native cell | Attack |
| --- | --- | --- |
| Cutter Drone | 31 × 23 | Sweeping cutting wheel |
| Cable Crawler | 34 × 18 | Extending jaws |
| Hollow EVA | 33 × 32 | Suit-arm strike |
| Vacuum Jelly | 31 × 25 | Contracting bell and cilia |
| Hull Mite | 35 × 21 | Lunging bite |
| Ribbon Eel | 35 × 23 | Venom spit |
| Hull Reaver | 72 × 48 | Unfolding scythe forelimbs |
| Siphon Matron | 72 × 56 | Grasping tentacles |
| Choir Bloom | 64 × 58 | A lashing bloom atop a root cluster |

The six regular enemies have 21 poses each: idle, movement, wind-up, attack, recovery, death, and dedicated zero-g drift, turn and attack. Each boss has 20 poses including its own drift and turn; the boss attack also plays in zero-g. Read the individual JSONs under enemies/, aliens/ and bosses/ for each frame rectangle, duration, pivot and hitbox. Mirror right-facing art about its pivot. Regular enemies and bosses share the generated enemies array, with a boss flag and initial_action.

## Mage in zero gravity

mage_zero_g.json describes 4 drift, 3 thrust, 2 brake and 2 casting frames. All use 64 × 48 cells with body origin (24,40). For direct use, select the equipped sheet. To aim or tint the staff separately, compose back, rotated staff and front, aligning the staff pivot with the recorded grip. The gem mask and per-frame emitter offsets are supplied. Spawn the bolt from the release cue.

## Edit and rebuild

The original native room, furniture, enemy, connector and parallax drawing sources are under source/. After editing the kit, run `python source/build.py` from the extracted pack with a current Pillow installation. It regenerates the native assets, nine example plans, catalogs and the standalone viewer. Mage preview PNGs are included as references.
