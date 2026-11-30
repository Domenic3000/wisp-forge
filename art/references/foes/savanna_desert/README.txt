SAVANNA AND DESERT CREATURES

Five creatures, 63 distinct native PNG poses, all facing right.
All native pixels have binary alpha and belong to the shared semantic palette (at most 16 opaque colors).

COUNT CORRECTION
The user lists12 Sand Viper frames. This pack follows the explicit animation list, totaling63 unique native poses.

ROW SHEETS
Dust Hyena: 13 poses at 26x16 pixels.
  dust_hyena_sheet_104x96.png
  Zero-based rows: 0 idle (Idle, 2), 1 walk (Trot, 4), 2 wind_up (Wind-up, 1), 3 charge (Gallop, 4), 4 recover (Recover, 1), 5 sleep (Asleep, 1).
  Aliases: trot -> walk, gallop -> charge, asleep -> sleep, windup -> wind_up.
  Fixed logical pixel-edge origin: [13, 16].
Desert Jackal: 13 poses at 20x13 pixels.
  desert_jackal_sheet_80x78.png
  Zero-based rows: 0 idle (Idle, 2), 1 walk (Trot, 4), 2 wind_up (Wind-up, 1), 3 charge (Gallop, 4), 4 recover (Recover, 1), 5 sleep (Asleep, 1).
  Aliases: trot -> walk, gallop -> charge, asleep -> sleep, windup -> wind_up.
  Fixed logical pixel-edge origin: [10, 13].
Vulture: 14 poses at 26x18 pixels.
  vulture_sheet_104x108.png
  Zero-based rows: 0 fly (Fly, 4), 1 wind_up (Wind-up, 2), 2 dive (Dive, 2), 3 perched (Perched, 2), 4 sleep (Asleep, 2), 5 glide (Glide, 2).
  Aliases: asleep -> sleep, windup -> wind_up.
  Fixed logical pixel-edge origin: [13, 18].
Sand Viper: 12 poses at 22x12 pixels.
  sand_viper_sheet_88x72.png
  Zero-based rows: 0 idle (Idle, 2), 1 sidewind (Sidewind, 4), 2 burrow (Sink / rise, 2), 3 breach (Breach, 2), 4 recover (Recover, 1), 5 sleep (Asleep, 1).
  Aliases: asleep -> sleep, sink -> burrow, rise -> burrow, sinking -> burrow, rising -> burrow.
  Fixed logical pixel-edge origin: [11, 12].
Dune Skink: 11 poses at 12x6 pixels.
  dune_skink_sheet_48x30.png
  Zero-based rows: 0 idle (Idle, 2), 1 hop (Run, 4), 2 graze (Basking, 2), 3 alert (Alert, 1), 4 rest (Resting, 2).
  Aliases: run -> hop, bask -> graze, basking -> graze, resting -> rest.
  Fixed logical pixel-edge origin: [6, 6].

Every row sheet uses four columns, no margins/spacing, and transparent unused cells.
Hyena and Jackal match Frost Wolf row IDs. Vulture matches the final Crag Hawk rows including Glide.
Skink retains the Hare row IDs: hop displays Run; graze displays Basking. It is a scurry, not a rabbit hop.

FILES
native/: all 63 exact individual PNG poses.
strips/: native horizontal strips for all 29 states.
animations/: native animation cells, identical in size and pixels to their source poses.
animation_spec.json: all row layouts, frame rectangles, aliases, origins and timing ownership.
<creature>_animation_spec.json: a separate import specification for each creature.
assets.json and atlas.png: alternative packed atlas and exact rectangles, with transparent gutters.
indexed/: integer palette-ID atlas and per-creature sheets; decode through palette.json.
viewer.html: self-contained offline viewer with creature selector, playback, stepping and integer zoom.
<creature>_animation_preview.png: all poses at an integer enlargement.
savanna_desert_overview.png: selected poses, all five creatures shown at the same 8x scale.
previews/: GIFs for every animation; generated review backgrounds are not native game pixels.
source/: complete editable native pixel maps, contract, portable renderer and available art notes/prompts.

REGISTRATION AND PLAYBACK
Every creature uses its fixed bottom-center origin in every frame, including flight/airborne poses.
Grounded poses touch the last native row; individual foot pixels may move. No collision box is inferred.
All preview timings are chosen adjustable defaults. AI, day/night, travel, charge damage and triggers remain game-controlled.
Trot, gallop, sidewind and Run use movement phases; review loops do not prescribe world speed.
Wind-up and Breach leave through game state selection; Recover, Alert and single-frame Asleep are held.
Sand Viper burrow: play forward to sink and backward to rise, holding either endpoint.
Its two burrow frames intentionally show only the portion above the sand surface; there are no baked sand tiles.
Sand Viper breach_02 has mouth_emit_edge and mouth_offset_from_origin for a separately emitted sand projectile.
All mouth points are authored pixel-edge coordinates. Subtract the stored origin directly; do not add a half pixel.
Vulture Glide uses outstretched wings with restrained feather flex; it is separate from the wingbeat.
Native art contains no terrain, ambient lighting, dust effects or projectiles.

REBUILD
Requires Python 3.10+ and Pillow: python3 source/render_native.py --out rebuilt_native
Use a fresh directory. The renderer recreates all 63 exact native RGBA images.

VALIDATION
Validated source-row sizes and PNG equality, alpha, palette, connectivity, ground contact, fixed origins,
frame counts, packed/row atlas crops, palette-ID decoding, strips/cells, GIF counts/loops and ZIP contents.
Art is reviewed separately at native scale and nearest-neighbor enlargement.
Import native art with nearest-neighbor texture sampling; no resizing is required.
