FROST WOLF — NATIVE ANIMATION ASSET PACK

13 right-facing poses, six states, transparent 29×16 PNG frames. The native atlas
frost_wolf_sheet_116x96.png has four columns and six rows, with no spacing or padding.
Eleven unused cells remain transparent.

LAYOUT AND REGISTRATION
Rows 0–5 retain the Cave Crawler state keys and counts:
idle (2), walk / trot (4), wind_up (1), charge / gallop (4), recover (1), sleep (1).
Frame IDs also match that layout. This compatibility concerns asset layout only.

The shared origin is [14,16], measured in pixel-edge coordinates from top-left.
It is the bottom anchor at central pixel column 14, not the geometric half-width
14.5. Ground pixel row is y=15. Keep the same registration when changing poses.
The logical body reference is [15,8] in pixel-center indices from the top-left.
The third gallop pose, charge_03, is fully airborne with its lowest paws at row 12.
All other poses contact row 15; individual paws can lift during the gait cycles.

PLAYBACK AND DEFAULTS
The user specified the state layout, not Frost Wolf frame durations. The following
timed values are retained Cave Crawler defaults and remain adjustable. Tick timing
uses 60 simulation ticks per second; convert ticks to milliseconds as ticks×1000/60.

• Idle: two looping poses, 30 ticks / 500 ms each.
• Walk / trot: four poses selected by speed-driven normalized locomotion phase.
  Native frame durations are unset. The retained 140 ms per pose inspection pace
  is review-only and does not set the game’s movement speed.
• Wind-up: a held pose for the externally controlled tell. No fixed tell duration
  or automatic next state is prescribed.
• Charge / gallop: four looping poses, four ticks / 66.666… ms each by default.
• Recover: one pose for 15 ticks / 250 ms, then game code selects the next state.
• Sleep: hold until the external sleep state ends.

World movement, tell timing, AI, collisions and state selection remain in game code.
The asset package supplies artwork and playback metadata.

PALETTE
Eight opaque semantic colors, plus transparent index 0:
1  outline   #4a5a6a
2  fur       #c8d4de
3  belly     #eef4f8
4  ice       #8fe8ff
5  eye       #5cf0ff
6  shadow    #8b9eaf
7  deep      #2d4354
8  mid       #adbcc9
The data atlas indexed/frost_wolf_palette_ids_116x96.png uses 8-bit mode-L IDs.
Index 0 is transparent. Map nonzero IDs through palette.json to semantic colors
with alpha 255. Read exact IDs without filtering, rescaling or color conversion.

Sleep closes the eye using outline/deep and contains no cyan eye pixels (ID 5).
Ice highlights may remain in sleep; no sleep dimming requirement is imposed.

FILES AND USE
• Open frost_wolf_interactive_preview.html locally to inspect the states.
• Import frost_wolf_sheet_116x96.png using 29×16 cells, or use frames/<pose>.png.
• strips/<animation>.png contains each row’s used poses consecutively.
• frost_wolf_idle_29x16.png is the native first idle pose.
• animation_spec.json contains frame rectangles, registration and timing sources.
• palette.json and the indexed atlas support exact color edits.
• package_manifest.json lists the packaged assets and preview details.

Use nearest-neighbor texture sampling. The atlas, strips and individual frames are
native-size exports; enlarged PNG/GIF previews are for inspection.

PREVIEWS
The trot preview uses the separate 140 ms inspection profile. Held wind-up and sleep
states do not acquire a gameplay duration from an inspection preview. A viewer may
hold the recovery pose for inspection even though native recovery completion leaves
the next state to game code.

At the retained charge default, three four-frame cycles last exactly 800 ms.
Cumulative rounding to GIF’s 10 ms timing grid preserves that cycle average.

The attack review shows wind-up for 600 ms, three charge cycles for 800 ms,
recovery for 250 ms, then idle_01 for 500 ms: 2,150 ms total. The tell display
hold, charge cycle count and looping montage are review-only; they do not impose
a gameplay sequence or a fixed tell duration.

Editable rendering and packaging sources are included under source/. Requirements
and the rebuild command are recorded in package_manifest.json.
