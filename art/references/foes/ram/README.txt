ROCK RAM — NATIVE ANIMATION ASSET PACK

19 right-facing poses in transparent 26×20 PNG frames. The main atlas
rock_ram_sheet_104x160.png uses four columns and eight rows, with no spacing or
padding. Thirteen unused cells are transparent.

CURRENT STATE SET
Rows 0–7 are idle (2), walk (4), graze (2), wind_up (2), charge (4), slam (2),
recover (1), sleep (2). The sleep key is displayed as “Rest / sleep”. Slam contains
explicit rear and crash poses. The shared origin is [13,20] in pixel-edge coordinates
from top-left, at the bottom-center of the frame; the logical body reference is
[13,10] in pixel-center indices. All poses contact ground pixel row 19. In the rear
pose, the hind feet stay planted and both forehooves lift. The crash pose brings
the horn bottom to row 19.

USER-PROVIDED BEHAVIOR
The Ram is a sturdy, heavy, slow mountain animal: active by day, grazing and resting,
and territorial. Its described attacks are a charge with a damage reference of 10,
or a rear followed by a slam. These descriptions guide the art and metadata.
AI, attack selection, hit detection, damage calculation and movement are not
implemented by this asset pack; game code supplies them.

PLAYBACK AND TIMING SOURCES
The user supplied the state set and behavior but no frame timings. The values below
are chosen adjustable defaults or inspection profiles. Timed states use a 60 Hz
simulation clock: milliseconds = ticks × 1000 / 60.

• Idle: two looping poses at 30 ticks / 500 ms each, adjustable.
• Walk: four poses driven by normalized movement phase and game speed. Native frame
  durations are unset; the inspection profile uses 180 ms per pose.
• Graze: two looping poses at 12 ticks / 200 ms each, adjustable.
• Wind-up: two poses controlled by external tell progress. The adjustable visual
  mapping uses pose 1 for [0,0.5), then pose 2 for [0.5,1]. Its 250/250 ms inspection
  profile is review-only. The game chooses charge or slam after its tell.
• Charge: four poses driven by normalized movement phase and game speed. Native
  durations are unset; the inspection profile uses 100 ms per pose.
• Slam: rear and crash are chosen by external attack phase. Native durations are
  unset. The 250 ms rear / 150 ms crash profile is for inspection and does not
  schedule an actual impact.
• Recover: one pose for 15 ticks / 250 ms by default, then the game selects the
  following state.
• Rest / sleep: two looping poses at 50 ticks / 833.333… ms each, adjustable.

The artwork animates in place. Preview pace does not establish movement speed,
tell duration, attack timing or gameplay transitions.

PALETTE
Eight opaque semantic colors, plus transparent index 0:
1  outline     #2a2622
2  coat        #8a8478
3  light       #b3ad9f
4  shadow      #655f55
5  belly       #d8d0c0
6  horn        #5a5248
7  horn_light  #8e8270
8  eye         #ffb03a

indexed/rock_ram_palette_ids_104x160.png is an 8-bit mode-L data atlas. Index 0
becomes RGBA(0,0,0,0); IDs 1–8 select palette.json colors with alpha 255. Read exact
IDs without filtering, rescaling or color conversion. Hooves and closed eyes use
the outline slot. Resting poses contain no amber eye-color pixels (ID 8).

FILES AND USE
• Open rock_ram_interactive_preview.html locally to inspect states and frames.
• Import rock_ram_sheet_104x160.png using 26×20 cells, or use frames/<pose>.png.
• strips/<animation>.png contains each animation’s used poses consecutively.
• rock_ram_idle_26x20.png is the native first idle pose.
• animation_spec.json provides rectangles, registration, timing provenance and
  the user’s behavior reference.
• palette.json and the indexed atlas support exact color edits.
• package_manifest.json lists packaged files and preview arrangements.

Use nearest-neighbor sampling. The atlas, strips and individual PNGs are native-size
exports; enlarged contact sheets and GIFs are for inspection.

PREVIEW RULES
The viewer uses the movement inspection profiles for walk and charge. Wind-up and
slam inspect both phases and then hold the final pose. Recovery can stay visible
for inspection; no standalone recovery GIF is required.

Seven state GIFs cover idle, walk, graze, wind-up, charge, slam and Rest / sleep.
Their review totals are 1,000, 720, 400, 500, 400, 400 and 5,000 ms respectively.
Rest uses three cycles; cumulative rounding to GIF’s 10 ms grid preserves the exact
50-tick average. The other state GIFs use one inspection cycle each.

The charge review shows wind-up 500 ms, two charge inspection cycles totaling
800 ms, recovery 250 ms and idle 500 ms: 2,050 ms total. The slam review shows
wind-up 500 ms, rear/crash 400 ms, recovery 250 ms and idle 500 ms: 1,650 ms total.
These phase exposures, cycle counts and looping montages are review arrangements,
not gameplay timers or implemented attack sequences.

Editable rendering and packaging sources are included under source/. Requirements
and rebuild instructions are recorded in package_manifest.json.
