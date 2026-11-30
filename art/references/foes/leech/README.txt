MIRE LEECH — NATIVE CREATURE PACK

16 distinct, right-facing 14x10 PNG poses across seven states.
Five exact opaque colors plus binary transparency. Every pose is one connected animal.

ROW-BASED GAME SHEET
mire_leech_sheet_56x70.png: 4 columns, 7 rows, 14x10 cells, zero margin/spacing.
Rows (zero-based): 0 idle2, 1 crawl4, 2 swim4, 3 windup2, 4 lunge2, 5 recover1, 6 sleep1.
All 12 unused cells are canonical transparent black. Import with nearest-neighbor sampling.

FILES
native/: all 16 original native PNG poses named mire_leech_<state>_<nn>.png.
strips/: seven horizontal native animation strips.
animations/: per-exposure native cells with unchanged 14x10 canvases and [0,0] offsets.
animation_spec.json: row-sheet rectangles, state order, pose names, timing ownership and mouth attachments.
assets.json / atlas.png: alternative packed atlas with two-pixel transparent gutters.
indexed/: L-mode integer palette-ID images. Decode with palette.json; ID 0 is transparent.
viewer.html: self-contained offline viewer with integer zoom, stepping and explicit replay.
mire_leech_preview.png / contact.png / previews/: labeled inspection image and seven GIFs.
source/: editable combined pixel maps, exact contract, standalone renderer and source notes.
verification.json / validation.json: source, native, derived-export and timing verification.

PALETTE
1 outline #1a1410; 2 body #3a3028; 3 belly #8a5a4a; 4 mouth ring #c83a3a; 5 eye #ff6a3a.
Only previews use the medium-light checkerboard; native PNG backgrounds stay transparent.

REGISTRATION AND ATTACHMENT
Logical origin is [7,10] in pixel-edge coordinates for every frame, including swim and lunge.
Land poses touch native pixel row 9. There is no fixed occupied foot/root anchor.
Swim and lunge are exempt from ground contact; world motion remains external.
mouth_attach_edge stores an authored pixel-edge point. x=14 is valid and is not clamped to pixel 13.
mouth_offset_from_origin is exactly mouth_attach_edge minus [7,10].
lunge_02 has the right-edge mouth attachment; optional points are retained on other authored poses.
To align the right-facing latched mouth, set actor origin to target point minus the scaled mouth offset.
Source occupied bounds are art bounds, not supplied collision or damage geometry.

PLAYBACK
Idle is a two-pose slow pulse. Crawl is a four-pose inchworm cycle; swim is a four-pose body wave.
Crawl and swim previews loop, while the game owns world displacement and phase advance.
Windup runs rearing back then sucker opens in review; the game chooses phase durations and attack transition.
Lunge_01 is full stretch; lunge_02 is latched/clamped and stays held until external detach/recover.
Windup and lunge preview GIFs have no looping extension; the viewer provides explicit replay.
Recover and sleep are single held poses. No automatic return to idle or other state is defined.
Every preview_ms value is a chosen, adjustable review default. Runtime durations are null/external.
GIF timing is represented on its 10 ms grid; exact inputs and any rounding remain in JSON.

REBUILD NATIVE ART
Requires Python 3.10+ and Pillow:
  python3 source/render_native.py --out rebuilt_native
Choose a fresh output directory. Maps reproduce exact native RGBA pixels without resampling.

Validation covers exact source-map dimensions and PNG equality, palette, binary alpha, connectivity,
ground contact, origin and attachment semantics, native/atlas/strip/cell equality, preview loop
semantics, viewer metadata synchronization and ZIP integrity. Visual art review is a separate step.
