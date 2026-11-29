WISP FORGE — MOSS LURKER
Right-facing native 25 x 14 sprites; three back spikes and a short tail

CONTENTS AND ALIGNMENT
14 unique poses occupy a 100 x 98 atlas with four columns and seven rows.
Every frame is a transparent 25 x 14 RGBA PNG. Grounded poses touch pixel row
13; the airborne leap may leave a bottom margin. Sleep has closed eyes.

The shared origin is (12,14): an integer bottom anchor at central pixel column
12 and bottom edge y=14. It is deliberately not the exact half-width geometric
center, which would be x=12.5. Preserve this chosen anchor across all poses.
Use the complete native cell and nearest-neighbor sampling; no downsampling
or native resizing is required.

ATLAS AND FILES
The first six rows retain Cave Crawler state names, frame counts and order.
Leap is appended as row 6. Read left-to-right; unused cells are transparent:

Row 0: idle_01, idle_02; two unused cells.
Row 1: walk_01 to walk_04.
Row 2: wind_up_01; three unused cells.
Row 3: charge_01 to charge_04.
Row 4: recover_01; three unused cells.
Row 5: sleep_01; three unused cells.
Row 6: leap_01; three unused cells.

There are 14 unused atlas cells. Compatibility covers the state/row layout,
not identical pixel rectangles, palette IDs or an integrated game repository.
All rectangles are recalculated for the Lurker's 25 x 14 cells.

Atlas: moss_lurker_sheet_100x98.png
Frames: frames/<pose>.png
Strips: strips/<animation>.png
Native idle: moss_lurker_idle_25x14.png
Indexed source: indexed/moss_lurker_palette_ids_100x98.png
Palette map: palette.json
Preview: moss_lurker_interactive_preview.html
Metadata: animation_spec.json

AUTHORITATIVE PLAYBACK
Timed states use exactly 60 simulation ticks per second. Integer ticks are
authoritative; milliseconds are derived as ticks * 1000 / 60.

Idle: two frames, 30 ticks / 500 ms each; loop.
Walk: four poses selected from speed-driven normalized locomotion phase.
Wind-up: one held pose until the game chooses charge or leap. There is no
  unconditional transition to charge and no imposed tell duration.
Charge: four frames, 4 ticks / exactly 1000/15 ms each; loop.
Recover: one frame, 15 ticks / 250 ms once, then idle.
Sleep: one held pose until the game changes state.
Leap: one airborne pose held until a game-provided landing event selects
  recover. Flight duration and trajectory remain external.

Null walk durations mean phase-controlled. Null wind-up, sleep and leap
values mean held. The walk preview uses 180 ms per frame to show a lumbering
pace, but does not impose a game movement speed or mandatory walk timer.
Any tell overlay is game-controlled; the sprite does not choose an attack.

PALETTE AND INDEXED SOURCE
Seven opaque semantic slots plus transparency are supplied:

ID  Slot       Color
0   transparent
1   outline    #182116
2   shadow     #2b361f
3   body       #3e4a2a
4   belly      #87945a
5   moss       #7ad84a
6   eye        #d8ed72
7   spike      #9aa26a

These exact renderer colors are also recorded in palette.json and the
animation metadata.

The indexed atlas is an eight-bit grayscale data PNG. Index 0 maps to
transparent RGBA; indices 1..7 select their semantic color with alpha 255.
Read IDs without filtering, resizing or color conversion. Native frame PNGs
already contain their finished colors and transparency.

PREVIEW RULES
Idle, walk and charge GIFs review the supplied poses. Three charge cycles
span 48 ticks / exactly 800 ms, using cumulative GIF rounding rather than
rounding every four-tick frame to the same whole millisecond duration.

The slam review reuses wind-up for 400 ms, leap for 500 ms, recover for 250 ms,
and idle for 500 ms: 1650 ms total. Wind-up and leap display times are review
holds only. They neither set the game's tell/airborne durations nor implement
flight movement. Runtime recovery remains 15 ticks followed by idle.

SCOPE
This pack provides native art, palette data and playback metadata. Shared
Crawler state names do not add game integration. AI, world movement, physics,
collision, attack selection, tell timing and damage remain game-controlled.
