PRISM HOLLOWS AND DEEPER CAVES

Three creatures, 36 native PNG poses and 17 animation states.
Exact native dimensions; binary transparency and a shared semantic palette of at most 16 opaque colors.

ROW SHEETS
Prism Beetle: 22x13 per frame; 13 poses; sheet 88x78.
  Rows: Idle(2), Walk(4), Wind-up(1), Charge(4), Recover(1), Asleep(1)
Shard Bat: 18x12 per frame; 12 poses; sheet 72x60.
  Rows: Fly(4), Wind-up(2), Dive(2), Hanging(2), Asleep hanging(2)
Glow Worm: 10x12 per frame; 11 poses; sheet 40x72.
  Rows: Dangling(2), Roof crawl(4), Wind-up(2), Spit(1), Recover(1), Asleep(1)

Each row sheet has four columns, zero margins and zero spacing. Unused cells are transparent.
Prism Beetle row IDs match Cave Crawler: idle, walk, wind_up, charge, recover, sleep.
Shard Bat keeps the bird/moth row positions: fly, wind_up, dive, perched, sleep.
Its perched row depicts HANGING UPSIDE DOWN, with wings folded. hanging/hang/roost alias perched.
Glow Worm rows: dangling, crawl, wind_up, spit, recover, sleep. idle aliases dangling; walk aliases crawl.

FILES
native/: all 36 exact individual transparent PNG poses.
strips/: native horizontal strips for all 17 states.
animations/: native cells, identical in size and pixels to source poses.
animation_spec.json: row layouts, phase names, aliases, origins, attachment points and timing ownership.
<creature>_animation_spec.json: separate import specification for each creature.
assets.json and atlas.png: packed atlas and exact rectangles with transparent gutters.
indexed/: integer palette-ID atlas and per-creature sheets, decoded through palette.json.
viewer.html: self-contained offline viewer with creature selection, playback, stepping and integer zoom.
<creature>_animation_preview.png: every pose at an integer enlargement.
prism_deep_overview.png: selected poses of all three creatures at the same 8x scale.
previews/: GIFs for every state; checkerboards and labels belong only to previews.
source/: editable indexed maps, contract, portable renderer, art notes and generation prompts.

REGISTRATION
Origins use pixel-edge coordinates from the top-left, and remain fixed for every state of each creature.
Prism Beetle: origin [11,13]; all frames grounded on pixel row 12.
Shard Bat: origin [9,6]; hanging and sleep attach through occupied ceiling pixel [9,0].
Glow Worm: origin [5,0], with occupied ceiling pixel [5,0] in EVERY frame, including roof crawling.
The short sticky thread is included in the Glow Worm hanging poses; keep it when importing.
Native art contains no cave tile, terrain, ambient halo or attack projectile.
Ground support and attachment pixels are separate from collision bounds. No collision box is inferred.

PLAYBACK AND EFFECTS
Every preview duration is a chosen adjustable review default, not a prescribed gameplay duration.
Movement advances walking, charging and roof crawling. AI owns travel, damage and state transitions.
Wind-up phases play once for inspection and hold their endpoint; the game selects the next state.
Spit, recover and one-frame sleep are held poses. Looping states repeat only while selected.
The Glow Worm spit frame records mouth_emit_edge and mouth_offset_from_origin for emitted spores.
Mouth coordinates use pixel edges: subtract the stored origin directly; do not add half a pixel.
Wing crystals and wing shading are part of their wing poses. Bat feet remain tucked during flight.

REBUILD
Requires Python 3.10+ and Pillow: python3 source/render_native.py --out rebuilt_native
Choose a fresh output directory. The renderer recreates all 36 exact native RGBA PNGs.

VALIDATION
Checked native dimensions, indexed-source equality, palette, binary alpha, connectivity,
ground and ceiling contact, fixed origins, counts, packed/row atlas crops, strips/cells,
palette-ID decoding, GIF counts/loop policy, viewer metadata and ZIP contents.
Visual review is separate from mechanical validation. Import with nearest-neighbor sampling.
The files are an art/animation template; no gameplay integration is claimed.
