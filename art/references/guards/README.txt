WISP FORGE — VILLAGE GUARD
15 x 21 pixel main body inside a 19 x 21 transparent frame canvas
Right-facing source art; spear-and-shield and sword-and-shield loadouts

TWO EQUIPPED VARIANTS
One village guard role has two loadouts: spear_shield and sword_shield.
Each loadout contains the same 19 everyday pose IDs plus four attack phases:
23 native frames per loadout, 46 native frame PNGs in total. The pose IDs,
frame sizes, timing and atlas layout are shared between the two loadouts.

The main body region is x=2, y=0, width=15, height=21. Arms and equipment can
use the two-pixel side margins within the full 19 x 21 canvas. Every complete
equipped pose remains inside that canvas, including spear tip, shield and
stowed gear. Do not crop away the margins or resize the native PNGs. The body
region is an art-layout guide, not a collision shape. Use nearest-neighbor
display sampling.

FILES AND ATLAS LAYOUT
Colored atlas: guards/<loadout>/guard_<loadout>_sheet_76x231.png
Individual frames: guards/<loadout>/frames/<pose>.png
Native strips: guards/<loadout>/strips/<animation>.png
Example palette: guards/<loadout>/palette.json
Palette-ID atlas: indexed/<loadout>_palette_ids_76x231.png
Canonical palette schema, families and PRNG: palette_schema.json
Semantic palette-slot-to-ID lookup: palette_ids.json
Palette generator: source/generate_guard.py
Animation metadata: animation_spec.json

Each atlas has four columns and eleven rows of 19 x 21 cells, without gaps or
margins. Its first ten rows retain the villager pose layout. Read left-to-right:

Row 0: stand_01 (three unused cells)
Row 1: breathe_01 (three unused cells)
Row 2: blink_01 (three unused cells)
Row 3: sleep_01 (three unused cells)
Row 4: walk_01 to walk_04
Row 5: talk_01, talk_02 (two unused cells)
Row 6: wave_01, wave_02 (two unused cells)
Row 7: work_01, work_02 (two unused cells)
Row 8: flee_01 to flee_04
Row 9: jab_01 (three unused cells)
Row 10: attack_01 to attack_04

Unused cells are transparent padding. Native strips are 19 times their frame
count pixels wide and 21 pixels tall. The optional idle alias adds no pose
and no atlas row.

PLAYBACK DEFAULTS
All timed durations are chosen adjustable defaults.

Stand (1): hold until the game selects another state.
Breathe (1): hold until the game selects another state.
Blink (1): 100 ms once, then return to the previous gameplay state.
Sleep (1): hold until the game selects another state.
Walk (4): 150 / 120 / 150 / 120 ms; loop.
Talk (2): 180 / 220 ms; loop until the game stops talking.
Wave (2): 220 / 220 ms; loop until the game stops waving.
Work (2): 260 / 180 ms; loop until the game stops working.
Flee (4): 90 / 70 / 90 / 70 ms; loop.
Jab (1): 120 ms once, then return to the previous gameplay state.
Attack (4): Wind-up 160 -> Thrust or cut 90 -> Follow-through 90 -> Recover
  150 ms. Play once, then enter stand and hold until the next game action.

Optional idle alias: stand_01 -> stand_01 -> breathe_01, each 650 ms, looping.
These alias timings temporarily replace the holds of the stand/breathe poses.
A null duration means an indefinite hold, not a zero-length frame. The game
chooses when to blink, start an attack or enter or leave any other state.

ATTACK CUE
The spear loadout uses a thrust; the sword loadout uses a cut. The complete
attack takes 490 ms at the default playback rate. A suggested weapon-hit event
fires once on entry to attack_02, 160 ms after attack starts. The other three
attack phases and the inherited single-frame jab have no weapon-hit event.
This cue does not define a damage window, hitbox, range, targets or knockback.
Those rules, and whether any contact succeeds, belong to the game. Attacks
animate in place; no lunge distance or world movement is encoded.

CONSISTENT WEAPON OWNERSHIP
The near/right combat hand owns the spear or sword. The far/left arm owns the
shield. Keep those assignments across all frames; equipment does not switch
hands when the pose changes.

For waving, stow the selected weapon close to the body so the near/right hand
is free, while the shield stays on the far/left arm. For work, stow both items
close to the body while the hands perform the work pose. For sleep, rest the
same weapon and shield beside the sleeping guard inside the same 19 x 21 frame.
The chosen loadout remains consistent in each of these everyday states.

Gear-state metadata describes the equipped drawing. These are complete
sprites, without separate weapon layers or runtime hand-pivot coordinates.
Compact spear proportions and poses keep the complete tip and shaft visible
within the native canvas.

STABLE RANDOM COLORS PER GUARD
Skin, hair, shirt, pants, accessory and leather colors can vary per guard.
Outline, eye and metal colors remain fixed. Choose a uint32 color seed once
per guard, resolve the complete palette, and reuse it for every pose and both
loadouts. Preserve the seed or resolved palette across save/load. Do not
randomize on every frame, animation change or equipment change.

Both example loadouts use color seed 7731 so changing equipment keeps the same
person's appearance. This is an adjustable example seed, not a limit on the
number of guards. xorshift32 selects the palette; seed zero uses fallback
0x6D2B79F5. The full algorithm, color families and ID-to-slot mapping are in
palette_schema.json. Keep each color's shadows and highlights together.
Each example palette.json records its seed and semantic slot colors as
#RRGGBB values. The source generator creates reproducible palette variations.

PALETTE-ID PNG ENCODING
Palette-ID atlases are data PNGs with eight-bit channels. For an opaque pixel,
red stores the palette index, green and blue are zero, and alpha is 255. Alpha
zero marks transparency; ignore those pixels' RGB values. Resolve each red
index to a semantic slot using palette_schema.json, then read that slot from
the guard's palette.json colors mapping. palette_ids.json provides the reverse
semantic-slot-to-ID lookup.

ID atlases use the same rectangles and alignment as colored atlases. Read
original channel values without filtering, rescaling, color conversion or
lossy compression. They are recolor data, not display-ready red-tinted art.

ALIGNMENT
Every pose uses origin (9.5,21) in pixel-edge coordinates, the bottom-center
of the 19 x 21 canvas. The half-pixel x origin is intentional for this odd
width. The final image row is 20 and the bottom edge is y=21. Preserve the
same origin across every pose and loadout to avoid alignment shifts.

GENERATING MORE GUARDS
From the extracted package folder, run:

  python source/generate_guard.py --loadout spear_shield --seed 123 --count 6 --out generated_guards

This creates deterministic per-guard assets. Reusing the same inputs
reproduces the same set, and each guard keeps the same colors across all poses.
Use the same seed with sword_shield to retain the person's appearance when
changing equipment. The canonical palette schema remains
wisp-forge-villager-palette/1 because guards use the same seeded color model.

INTERACTIVE AND GIF PREVIEWS
Open guard_interactive_preview.html locally. It supports both loadouts, all
11 primary animations and the optional idle sequence. Enter a uint32 color
seed or use Randomize; native 76 x 231 atlas and palette downloads are also
available. Switching the weapon preserves the current seed and playback
progress. Loadout example resets the selected example to seed 7731.

Timed actions hold their final frame in the viewer for inspection. That review
behavior does not replace the gameplay metadata: Attack plays once, returns
to Stand and then holds there until the game selects another action.

There are 12 GIF review previews: idle, walk, wave, flee, attack and sleep for
each loadout. Idle combines the repeated stand exposures into 1300 ms followed
by breathe for 650 ms. Attack review shows stand for 400 ms, the four exact
attack durations of 160 / 90 / 90 / 150 ms, then stand for 650 ms. Sleep remains
a held pose. These review arrangements add no native frames and leave the
animation metadata unchanged. package_manifest.json lists the full paths.

SCOPE
This pack supplies equipped art, palette sources and animation metadata.
Walking, fleeing and attacking animate in place. Movement, patrol behavior,
NPC AI, collision, combat, damage, interaction, work outcomes and integration
into a game repository remain external.
