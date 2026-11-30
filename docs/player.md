# Wisp Forge: The mage: art, power, health, spells, digging

Notes for development sessions on this part of the game. The rules that apply everywhere are in
`CLAUDE.md` at the top of the repo; read it first.

## The mage
- **The user's own 32 x 32 mage (30 Nov).** After a redesign the user drew (a 32 x 32 sheet, then without the cloak, then
  "Mage_32_Cloaked" with the cloak drawn into every frame, then "Mage_32_Movement_1" with the frames asked for: walking
  backwards, a two-part jump, a looping fall and hover, a stop, four idle frames): "alright put the new mage into the
  game". `art/work/mage/build_mage32.py` turns `art/references/mage/mage32/` into Defs entries: each pose two
  own-outlined sprites, "<pose>" his back layer (the cloak, the far arm behind the staff) and "<pose>_f" his front
  layer (body, near arm, the fingers over the shaft); "mstaff" the user's 7 x 32 staff; `MAGE_ANCHORS` per pose (the
  grip's centre, the staff's authored angle, his eyes: the eye colour's pixels), `MAGE_GEM` (the gem mask),
  `MAGE_GRIP`, `MAGE_EMIT`. Poses: mage, mage_idle2..4, mage_blink, mage_look, mage_walk1..6, mage_back1..6,
  mage_stop1..2, mage_jump, mage_jump2, mage_fall, mage_fall2, mage_float..4, mage_land, mage_cast, mage_cast2,
  mage_castup, mage_castdown, mage_hurt, mage_swim1..2, mage_dig1..2, mage_die1..4.
- mage_rig.gd now simulates only the staff: held at the frame's grip, turned on its spring to the frame's own angle
  (upright walking, down as he digs, falling from his hand as he dies), or while he casts to where he aims
  (`staff_pixels`, every pixel looked up in the staff's own picture; the gem in the spell's colour by the mask). No
  hat tip or cloth cloak any more (the cloak is drawn). What he carries floats on mana in front of him
  (`carry_pixels`, CARRY_X/Y). overlay `_draw_mage`: back layer, staff, front layer, what's carried, the eyes' and
  gem's glow; the frames go a pixel into the ground as every own-outlined sprite does; his hit box is his front
  layer's (not the cloak streaming behind). overlay `_mage_frame` picks the pose with the user's timings (a cast:
  raised 3 ticks then the release, or the high or low cast aiming more than about 60 degrees up or down,
  `_aim_from_up`; the stop once after a walk forward, `rig.was_walk`/`stop_t`). main `_staff`: spells leave from
  his reaching hand. The title screen holds mage_castup (staff to the sky); story_art's camp draws his layers and
  staff. Test: "art" (`_test_art`: every frame 32 x 32 with its front layer, eyes, the staff drawn and aiming, each
  move's frame). Previews made before: `/home/claude/mage_redo/` (not in the repo).
- Zero gravity (30 Nov, the user's frames from the derelict pack: `art/work/derelict/mage_zg_defs.txt` and
  `mage_zg_anchors.txt`, built by `build_derelict_art.py`): mage_zg_drift1..4, mage_zg_thrust1..3, mage_zg_brake1..2,
  mage_zg_cast1..2, each with its `_f`, 64 x 48 with "origin" [24, 40] in `MAGE_ANCHORS` (where his feet are; overlay
  `_draw_mage` places any frame by its origin, (15, 30) for the 32 x 32 ones). space.gd `zero_g` is true on foot in open
  space or in a station's dead room (`_station_move`: not powered), false aboard the skiff or on the ground. overlay
  `_mage_zg_frame`: a cast (cast1 3 ticks, then cast2), the jet (`space.jetting`, thrust 7 ticks a frame), braking 15
  ticks after the jet stops if he's still moving (`rig.zg_jet`/`zg_brake`), else drifting (13 ticks a frame). The
  staff holds the frame's angle while thrusting or braking. Test: "art" checks these frames are 64 x 48.
- (Everything below is the 16 x 24 mage before 30 Nov, kept for history.)
- The look (28 Nov, later): the hooded mage of the user's last reference (`art/references/mage/1_hooded.png`: a
  violet hood with its point flopping back and a gold rim round a dark opening, two violet eyes, an amethyst brooch,
  a gold-edged capelet, a belt with two potions, a robe edged in gold, a cloak flaring behind, brown boots, a
  crooked staff hooked round an amethyst). The user saw it drawn by hand first, then asked "is there a reason its so
  much different than the downsampled version at game size?", and chose the picture shrunk straight to 24 pixels
  tall: "can you just go as close as possible to the downsampled reference image, but just with the eyes the same
  color" ... "yes like that". So the frames are the picture as the shrinking left it (each block's commonest
  colour), both eyes lit the same pale violet, its 188 colours gathered into 46 by median cut.
  (Before this, the same day: a dark wizard steered pixel by pixel from other pictures, a thin bent hat, no gold,
  an indigo robe in folds, a twisted one-pixel staff; `tools/art/mage9.py`, kept.)
- Frames (16 x 24) come from `/home/claude/tools/art/mage10.py` (a copy in `art/work/mage/`): it lifts the staff
  out of the shrunk picture (`art/work/mage/mage_from_ref24.png`) and makes the poses from the body: breathing
  (hood and shoulders up a pixel), blinking and hurt (the eyes shut or dimmed), six steps of walking (the boots
  shuffle, the one going forward lifts), in the air, casting. `tools/art/emit_mage10.py` writes them and
  `Defs.MAGE_ANCHORS` (the hood's point, the glove on the staff, the eyes) into defs.gd. Preview: `m10_show.py`.
- `scripts/mage_rig.gd` simulates the hood's tip (a short Verlet chain from its point: rest shape, gravity, the
  body's inertia, air drag) and the staff (an angular spring that points where he casts). The staff is the
  picture's own, copied pixel for pixel into `STAFF_SHAPE` (u up it from the fist, v across: wood colours, and for
  the jewel steps of the gem's ramp so it takes the chosen spell's colour), and turned the way a sprite is turned
  (each pixel looks back into the staff's frame, `_staff_pixels`), so it has no gaps at a lean. Below the fist it
  is in `back_pixels` (drawn before the body), the rest in `front_pixels`; a violet glove closes over it. Its
  shaft is 4 pixels longer above the fist than the picture's, so the crook stands over his hood (user: "extend his
  staff higher just a bit since i rarely see the bottom of it which makes it look a bit stubby").
- More moves (user, 28 Nov: "can he move his arm a bit too and have a walking backwards animation, and any other
  animations the new character is missing"): his back arm (the gold cuff and brown fist at his front, `ARM` in
  mage10.py) swings against his steps, rises jumping and casting, flies back when he's hit (the hood thrown back a
  pixel too); `mage_land` (a squash after a fall of more than 14 frames: `rig.air_t`, `rig.land_t`, set in
  overlay `_mage_frame`), `mage_swim1`/`2` in water off the ground (kicking, an arm stroking), `mage_look` (a
  glance back now and then standing). He always faces the cursor, so walking away from it the step cycle runs
  backwards (overlay `_mage_frame`). Preview: `m10_moves.py` (`art/review/mage/mage_moves.gif`).
- Digging and dying (user, 28 Nov: "yea ok, lets do that. a death animation would be nice too"): standing and
  digging, `mage_dig1`/`2` (leaning into it, the free hand forward, a heave between the two). Falling (hp to 0) he
  stays drawn until the death screen (overlay draws the player when `game.dead` too): `mage_die1`..`4` by
  `rig.dead_t` (he staggers, sinks to his knees, folds forward, lies in a heap of his cloak with his eyes out),
  `mage10.py`'s `fall` (everything over the hem sinks and slumps forward, cloth pooled either side); the rig lets
  the staff fall from his hand to lie on the ground, and no cloak or eye glow from the second frame on.
- His hands (user, 28 Nov: "his front hand bothers me a little it looks backwards like his thumb is in the back
  ... can you make his hand a little smaller looking"): the free fist two by two with its light on the front
  (mage10.py), and the grip on the staff two pixels, the thumb lit on the shaft's front (`front_pixels`).
- More life (user, 28 Nov: "can you animate him a little more though he is still very stiff ... also if you could
  make his cape flow around"): walking, his body rides up a pixel as each foot passes under him (`BOB` in
  mage10.py, the anchors with it); his cloak is lifted out of the frames (`Defs.MAGE_CAPE`, hung from the anchors'
  "cape") and drawn by the rig behind him (`_cape_pixels`): a damped spring sweeps it back as he runs (and forward
  as he stops), billows it as he falls, a ripple runs down it, a breeze sways it standing. It hangs from his back
  all the way from the shoulders (`CAPE_TOP`) to the hem (user: "his cape needs parts that fill in the empty
  space when it flows backwards since just a corner was showing in the reference"): each row's cloth reaches from
  his back (`_back_edge`, the frame's first pixel in that row) to the swept edge in `CLOAK` colours with folds
  running down it and a lit edge, the picture's corner riding on the end; its edge runs in one line from the
  shoulder down (user: "it doesnt look like its coming from his shoulder"), and the frame's outline ring is drawn
  over it, so its outline joins his.
- Back as he was (user, 28 Nov, with a picture of him from the first Aseprite export: "ok can we go back to the
  mage looking like this please"): after a cloak with rim light, then no cloak and the user's redraw without it,
  his frames, `Defs.MAGE_CAPE` and mage_rig.gd are as they were at commit cb122bb (the cloak's corner in the
  picture's colours, flowing; the staff beside him; no rim light on the hat tip).
- Under his back arm a little slimmer (user, 28 Nov: "fix this section of the sprite that isnt part of the cloak.
  its a little too fat under his arm", "it needs to taper in under his arm a bit"): the left side of the user's own
  redraw (rows 16-21: a column off below the arm, darker under it) carried into every frame with the same rows, and
  the stray pixel under it in the walk, jump, fall, float and swim frames taken off.
- The cloak as one cloth (user, 28 Nov: "fix the cape physics a bit so they dont split the cloak into pieces",
  "maybe if you track it behind the mage as a cloth object", "and only show what comes out the side"): mage_rig.gd
  `cloth`, a chain of points for its trailing edge hung inside his back at the shoulder (`CLOTH_REST` flares to the
  hem so its corner shows standing), held behind his back; `_cape_pixels` fills the shape between the edge and his
  back as one polygon behind him and keeps only cloth joined to him. Its rows can't come apart any more.
- (user, 28 Nov, after the bulge under his casting arm and the cloak's lone edge pixel were taken off: "ok nevermind
  can you put it back": back as it was, commit 892211d.)
- His eyes and the jewel glow (overlay `_draw_mage`, `_pixel_glow`: whole pixels, not dimmed by the dark, a slow
  pulse, a flare while casting); `rig.eyes()` and `rig.crystal()` say where. The title screen draws the eye glow too.
- What's in your hand (Conjure held) is carried in his near arm, drawn by the rig too (`carry`, `_carry_pixels`;
  docs/building.md "The hand").
- Test: the "art" section (`_test_art`: the frames' size, two eyes standing and none blinking, the staff below
  the fist; pictures art_mage_day.png and art_mage_night.png). (An automatic shading pass, `pixel_kit.gd` with
  `Defs.kit_sprites`, was tried first the same day and barely changed him; it's off.)

## Power, health, spells and digging
- A modest start (user, 21 Nov: "make the starting power of the player lower"): a new journey knows only the
  Wisp Mote (`Defs.SPELLS` "mote": single, 8 mana, slow, short, 6 damage, never touches terrain) and Conjure;
  Spark Bolt is forged (recipe "spark": stone, coal, a little copper). Levitation is forged too (recipe
  "levitate", `items["levitate"]`; needs Wisp, so the Copper Focus first) or comes with the Roc Feather;
  `_update_player`'s `floating` checks it. A save from before ("start" < 1 in progress.json) keeps levitation.
  The test mode starts with spark and levitation (tests.gd sets them), and `_test_start` ("start") checks the gate.
  Digging: the excavation brush's rate is scaled by the staff's tier (`tier_rate` 0.55, 0.8, 1.0, 1.2), so a plain
  staff digs about half as fast. Ores are a little rarer (gen.comp `strata` thresholds +0.015, each planet
  kind's own ore +0.012 in `gpu.build_surface`).
- Spells with "single" in `Defs.SPELLS` cast once a click (user, 21 Nov: the start was too strong): `Mage.cast_latch`
  is set by `_cast` and cleared when the button is let go. Spark Bolt is single, 12 mana, 30 ticks, reaches 220
  cells (it was 4 mana every 9 ticks while held). Test: in `_test_vfx`.
- Each spell has its own cooldown (user, 23 Nov: "healing cooldown locks other spells"): `Mage.spell_cd` (id ->
  ticks), main `spell_ready(m, id)` / `spell_used(m, id, cd)` / `tick_spell_cds(m)` (space.gd's tick too); `cast_cd`
  is now only the short gap after any cast (`SPELL_GAP` 10). The spell bar darkens each slot by its own.
- Digging speed grows (user, 23 Nov: "Mining is a little slow and i dont see anyway to upgrade it"): main
  `dig_speed(m)` = `DIG_TIER` by staff tier (0.55, 0.55, 0.9, 1.3, 1.8) x `DIG_PACE` (0.7 on a planet; asteroids,
  which cost no mana, `dig_speed(m, false)`) x `DELVE` (1.3) per Delver's Rune
  (`items["delve"]`, recipes delve1-3: copper ingots, then wisp ingots and obsidian, then star iron and core;
  each learned on first finding its ingot / star iron) x gear "dig_rate". Used by the excavation brush and
  asteroid mining (space `_mine_at`), not the Remove tool. Test: in `_test_start`.
- Health doesn't regenerate. Healing Draughts (`items["potion"]`, H to drink, `_drink`; forged or found in chests,
  two at the start) and the Mending spell (its scroll is a rare find) heal over a moment (`Mage.heal_left`).
  `heal_tick` runs the healing and the draught's wait (`potion_cd`) every tick: on foot in `_update_player`, seated
  in the skiff in `_ride` (27 Nov; user: "i used a healing draught while inside the whisp skiff seat and i dont
  think it healed me and then it stayed on 10 seconds for cooldown until i got out"), in space in space.gd's tick.
  Tested in the pocket section (a draught seated aboard heals, its wait runs).
- Falling rock hurts only after falling `ROCK_HURT_FALL` cells and only through your upper half (grid.comp), so
  digging a pit under yourself doesn't.
- The wind (`_update_player`) no longer pushes you while you stand still on the ground; it still slows you
  walking into it and carries you in the air.
