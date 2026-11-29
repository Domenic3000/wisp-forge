WISP FORGE — VILLAGER FAMILY
15 x 21 pixel main bodies inside 19 x 21 transparent frame canvases
Right-facing source art

SIX ROLES, ONE SHARED POSE LAYOUT
The family contains townsfolk, shopkeeper, smith, farmer, trader and outpost
folk. Their machine-readable role IDs are townsfolk, shopkeeper, smith,
farmer, trader and outpost. Each role uses the same 19 pose IDs and atlas
rectangles, with its own example palette and role artwork. Six example people
therefore supply 114 native frame PNGs.

The main body region is x=2, y=0, width=15, height=21. Arms and held work props
may use the two-pixel side margins within the full 19 x 21 canvas. This body
region is an art-layout guide, not a collision shape. Every complete frame is
19 x 21 pixels; do not crop away the margins or resize the PNGs when importing.
Use nearest-neighbor display sampling.

FILES AND ATLAS LAYOUT
Colored atlas: people/<role>/villager_<role>_sheet_76x210.png
Individual frames: people/<role>/frames/<pose>.png
Native animation strips: people/<role>/strips/<animation>.png
Example palette: people/<role>/palette.json
Palette-ID atlas: indexed/<role>_palette_ids_76x210.png
Canonical palette schema, families and PRNG: palette_schema.json
Semantic palette-slot-to-ID lookup: palette_ids.json
Palette generator: source/generate_villager.py
Animation metadata: animation_spec.json

Each atlas has four columns and ten rows of 19 x 21 cells, without gaps or
margins. Read each row left-to-right. Unused cells are transparent padding:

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

Strips are 19 times their frame count pixels wide and 21 pixels tall.
The optional idle alias adds no unique pose and no atlas row.

PLAYBACK DEFAULTS
All timed durations below are chosen adjustable defaults.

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

Optional idle alias: stand_01 -> stand_01 -> breathe_01, each 650 ms, looping.
These alias timings temporarily replace the holds of the stand/breathe poses.
Null duration in a primary state means a hold, not a zero-length frame. The
game chooses when to blink and when to enter or leave an animation. There is
no imposed blink schedule, work schedule or NPC AI behavior.

The single jab frame has a frame-entry impact hint at the start of its 120 ms
pose. Emit that hint only once per jab. It does not define damage, reach,
knockback or a hitbox; the game decides whether and how contact has an effect.

STABLE RANDOM COLORS PER PERSON
Skin, hair, shirt, pants, accessory and leather colors can vary per person.
Outline, eye and metal colors remain fixed. Choose a color seed once
when creating an actor, resolve its palette, and keep that same palette for
all 19 poses. Store the seed or resolved colors with the actor so animation
changes and save/load preserve the person's appearance. Never randomize colors
again on every frame or each time an animation starts.

Fixed example color seeds are townsfolk 1101, shopkeeper 2202, smith 3303,
farmer 4404, trader 5505 and outpost 6606. These are recorded in the metadata's
example_role_seeds mapping. The examples are starting appearances, not a limit
of six possible people.

The generator uses xorshift32 with a uint32 seed. Seed zero uses the defined
fallback 0x6D2B79F5. The full algorithm, palette families and ID-to-slot schema
are exported in palette_schema.json; use that schema to reproduce its choices.
Keep each selected color's shadows and highlights together. Each example
palette.json records its seed and a colors mapping from semantic slot names
to #RRGGBB values.

PALETTE-ID PNG ENCODING
The palette-ID atlases are data PNGs. Each channel is eight bits. For opaque
pixels, red stores the palette index; green and blue are zero; alpha is 255.
Alpha zero marks transparent pixels, whose RGB values can be ignored. Resolve
the red index to its semantic slot using palette_schema.json, then look up
that slot in the selected person's palette.json colors mapping. The auxiliary
palette_ids.json provides the reverse semantic-slot-name-to-ID lookup.

ID atlases have the same layout as colored atlases. Read original integer
channel values without filtering, rescaling, color conversion or lossy
compression. They are recolor input, not display-ready red-tinted artwork.

ALIGNMENT
Every pose uses origin (9.5,21) in pixel-edge coordinates, the bottom-center
of a 19 x 21 canvas. A half-pixel x origin is intentional because the width is
odd. The last image row is 20; the bottom edge is y=21. Preserve this common
origin across every role and animation to avoid alignment shifts.

GENERATING MORE PEOPLE
From the extracted package folder, run:

  python source/generate_villager.py --role farmer --seed 123 --count 6 --out generated_villagers

This creates deterministic per-person assets. Reusing the same inputs
reproduces the same set, and each person's seed keeps their colors consistent
across every pose. The generator changes palettes without changing the native
frame sizes or shared animation layout.

INTERACTIVE AND GIF PREVIEWS
Open villager_interactive_preview.html locally. It offers all six roles and
all primary animations, plus the optional idle sequence. Stand, breathe and
sleep retain their indefinite holds. Enter a uint32 color seed or use Randomize;
the viewer uses the matching xorshift32 palette selection and keeps that palette
across frames. Example resets to the role's supplied example seed. Native atlas
and palette downloads are available from the viewer.

There are 13 GIF review previews: townsfolk idle, walk, talk, wave, flee, jab
and sleep, plus a work loop for each of the six roles. The idle GIF combines
the two identical stand exposures into 1300 ms followed by breathe for 650 ms.
The jab review shows existing stand for 650 ms, jab for 120 ms, then stand for
650 ms. Sleep remains a held pose. These preview arrangements add no poses and
do not alter the animation metadata. package_manifest.json lists the full paths.

SCOPE
This pack provides native art, palette sources and animation metadata.
Walking and fleeing animate in place; the game controls world movement.
Dialogue, interaction, work outcomes, NPC AI, collision, damage and integration
into a game repository remain external.
