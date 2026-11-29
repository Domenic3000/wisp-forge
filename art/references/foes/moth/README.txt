GLOWCAP MOTH — NATIVE ANIMATION ASSET PACK

12 right-facing poses, five states, one eight-color palette. Every exported frame
is a transparent 21×16 PNG at native resolution. No resizing is required.
The atlas is glowcap_moth_sheet_84x80.png: four columns, five rows, no padding or
spacing. Eight unused cells remain fully transparent.

LAYOUT AND ANCHORS
Rows 0–4 are fly (4), wind_up (2), dive (2), perched (2), sleep (2).
The sleep state is displayed as “Asleep”; its key remains sleep to preserve the
Greenwig state, row, frame-ID and count layout. This is asset layout compatibility,
not a claim that any game code has been integrated.

All frame origins are [10,16], measured in pixel-edge coordinates from the top-left.
This is the bottom anchor at central pixel column 10, not the geometric half-width
10.5. Perched and asleep poses touch bottom pixel row 15. Flight and dive poses may
leave bottom margin. Use the shared origin when changing states to avoid shifting
registration with each pose’s visible bounds.

The renderer-defined flight body / wing-hinge reference is [12,8], expressed as
pixel-center indices from the top-left. It is a logical registration reference,
not a collision shape or projectile emitter.

NATIVE PLAYBACK
The animation JSON is authoritative. Timed loops use a 60 Hz simulation clock;
convert ticks to milliseconds as ticks × 1000 / 60 rather than rounding each frame.

• Fly: four poses, 5 ticks each (83.333… ms); loops. User-specified tick default.
• Wind-up: two ordered poses selected by external tell progress; no fixed duration.
  The adjustable visual mapping shows pose 1 for progress [0,0.5), then pose 2 for
  [0.5,1]. The game’s tell_complete event can enter dive once. Merely reaching a
  preview timer or showing the second pose must not trigger gameplay.
• Dive: two looping poses, 6 ticks each (100 ms). This is the retained Greenwig
  adjustable default because a dive frame duration was not specified for the Moth.
• Perched: two poses, 30 ticks each (500 ms); loops. User-specified tick default.
• Asleep / sleep: two poses, 50 ticks each (833.333… ms); loops. User tick default.

The game controls world motion, tell interruption, target selection, dive path,
contact, damage, collision and state entry/exit. The artwork animates in place.
No AI, gameplay movement, red tell overlay or game repository changes are included.

PALETTE AND SLEEP GLOW
The semantic index atlas is indexed/glowcap_moth_palette_ids_84x80.png, an 8-bit
mode-L grayscale data image. Index 0 means transparent; IDs 1–8 map to outline,
body, wing, belly, spot, eye, shadow and dim_glow. Decode nonzero IDs using
palette.json with alpha 255; decode zero as RGBA(0,0,0,0). Read exact integer
values without image filtering, color conversion or rescaling.

Exact palette (semantic ID, slot, hex):
1  outline   #0e2422
2  body      #2a5a56
3  wing      #377c73
4  belly     #a0fff0
5  spot      #3fffe0
6  eye       #d2fff8
7  shadow    #183b38
8  dim_glow  #4f9587

WING DEPTH
The dark far wing sits behind the body. The near hindwing and forewing overlap
the abdomen, thorax and tucked leg roots; the face remains visible. This depth
order is consistent across all five states.

Both asleep poses have closed eyes and subdued glow. Bright belly, spot and eye
slots (IDs 4,5,6) are absent in sleep; dim_glow and shadow provide the muted accents.
Changing colors should preserve semantic IDs and sprite geometry across frames.

FILES AND QUICKSTART
• Open glowcap_moth_interactive_preview.html locally to choose a state, inspect
  individual frames, adjust display zoom or show the pixel grid.
• Import glowcap_moth_sheet_84x80.png using 21×16 cells, or use frames/<pose>.png.
• strips/<animation>.png contains each row’s used poses without unused cells.
• glowcap_moth_perched_21x16.png is the native first perched pose.
• animation_spec.json contains frame rectangles, origins, timing sources and hints.
• palette.json and the indexed atlas support exact palette edits.
• package_manifest.json lists all packaged files and preview arrangements.

Use nearest-neighbor texture sampling. Enlarged PNG/GIF previews are for reviewing
pixels; the atlas, strips and individual frames are already native-size exports.

PREVIEW TIMING
The HTML preserves native tick timing for fly, dive, perched and asleep. Wind-up
uses a labelled 200 ms per pose inspection pace, then holds its final pose. This
inspection pace is not a mandatory tell duration or an automatic game transition.

GIFs are provided for all five states plus a wind-up/dive review. Cumulative
rounding to GIF’s 10 ms timing grid preserves the exact cycle average: three fly
cycles total 1,000 ms; three asleep cycles total 5,000 ms. Dive uses its adjustable
100 ms per pose default. The standalone wind-up GIF repeats two 200 ms review
exposures; that repetition does not make the actual tell a loop.

The combined review displays wind-up 200/200 ms, two dive cycles at 100 ms per pose,
then fly_01 held 400 ms as a review reset: 1,200 ms total. Those tell/reset display
holds do not prescribe gameplay. No flight trajectory is baked into the sprites.

REBUILD
Editable renderer, packaging script and this specification are included under
source/. Install source/requirements.txt, then run python source/package_moth.py.
The package keeps native frames separate from enlarged review images.
