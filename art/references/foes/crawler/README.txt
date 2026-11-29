WISP FORGE — CAVE CRAWLER
Right-facing native 30 x 11 dark grey lizard predator

CONTENTS AND ALIGNMENT
13 unique poses cover six animations. The long-tailed crawler has four back
spikes and mint eyes; sleep uses the dim_mint slot instead of normal mint.
Every frame is a transparent 30 x 11 RGBA PNG. Ground pixel row is y=10;
the common origin is (15,11) in pixel-edge coordinates, at the bottom-center
edge. Keep the complete cell and shared origin. Use nearest-neighbor sampling;
no native resizing or downsampling is needed.

ATLAS AND FILES
The 120 x 66 atlas has four columns and six rows of 30 x 11 cells, without
spacing. Read left-to-right; unused cells remain transparent:

Row 0: idle_01, idle_02; two unused cells.
Row 1: walk_01 to walk_04.
Row 2: wind_up_01; three unused cells.
Row 3: charge_01 to charge_04.
Row 4: recover_01; three unused cells.
Row 5: sleep_01; three unused cells.

Atlas: cave_crawler_sheet_120x66.png
Frames: frames/<pose>.png
Strips: strips/<animation>.png
Native idle: cave_crawler_idle_30x11.png
Indexed source: indexed/cave_crawler_palette_ids_120x66.png
Palette map: palette.json
Preview: cave_crawler_interactive_preview.html
Metadata: animation_spec.json

PLAYBACK
Timed states use exactly 60 simulation ticks per second. Milliseconds are
derived as ticks * 1000 / 60; integer tick durations are authoritative.

Idle: two frames, 30 ticks / 500 ms each; loop.
Walk: four poses selected from speed-driven normalized locomotion phase.
Wind-up: one pose held through an externally controlled tell. The game can
  transition to charge when its tell completes; no fixed tell time is imposed.
Charge: four frames, 4 ticks each, exactly 1000/15 ms each (about 66.67 ms);
  loop until the game changes state.
Recover: one frame, 15 ticks / 250 ms once, then idle.
Sleep: one held pose until the game changes state; uses dim_mint eyes.

Walk has no mandatory native frame duration. Equal quarter-cycle phase ranges
are an adjustable mapping; the game controls actual speed and displacement.
Its 140 ms-per-frame profile is preview-only. Null walk durations mean
phase-controlled, while null wind-up and sleep durations mean held.

Red tell color is not baked into the wind-up art. The game applies any warning
overlay and owns its timing. Charge's frame clock does not implement motion,
collision, target selection or damage.

PALETTE
ID  Slot          Color
0   transparent
1   outline       #1a1a20
2   scales        #4a4a52
3   belly         #7a7a84
4   mint          #7affd0
5   dark_scales   #34343c
6   spike         #a1a1ad
7   dim_mint      #3b806c

The indexed atlas is an eight-bit grayscale data PNG. Index 0 becomes
transparent RGBA; indices 1..7 select the palette color with alpha 255. Read
IDs without filtering or color conversion. Native frame PNGs already contain
finished colors and transparency.

PREVIEW RULES
GIF reviews include idle, walk and charge. Charge repeats three cycles:
12 exposures / 48 ticks / exactly 800 ms. GIF timings use cumulative rounding
to 10 ms increments, preserving this total rather than rounding every frame
to the same whole number of milliseconds.

The labelled attack review reuses existing poses: wind-up held 600 ms for
inspection, three charge cycles totaling 800 ms, recover 250 ms, then idle
500 ms; total 2150 ms. This adds no pose or gameplay timer. Individual recover
playback in the viewer holds its final pose for inspection; native metadata
still specifies recover for 15 ticks followed by idle. Sleep remains held.

SCOPE
This pack contains idle, walk, wind-up, charge, recover and sleep only. There
are no hit or death frames. No predator AI, movement, physics, collision,
damage, red-tell scheduling or game repository integration is added.
