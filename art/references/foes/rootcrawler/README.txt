ROOTCRAWLER — NATIVE ANIMATION ASSET PACK

11 right-facing poses in seven animation rows. All source poses have their legs
down; game code can flip them vertically for ceilings. Each frame is a transparent
22×8 PNG at native resolution. The atlas rootcrawler_sheet_88x56.png has four
columns and seven rows, with no spacing or padding and 17 transparent unused cells.

Rows: idle (2), crawl (4), wind_up (1), drop (1), bite (1), recover (1), sleep (1).
The common origin is [11,8] in pixel-edge coordinates from the top-left: the cell’s
bottom-center. The resting ground pixel row is y=7. Keep the shared registration
across poses; game code controls how any ceiling flip transforms that registration.
The logical body reference is [11,4] in pixel-center indices from the top-left.
It is separate from the shared bottom-center origin.

PLAYBACK
Animation timing uses 60 simulation ticks per second. Tick durations in
animation_spec.json are authoritative; milliseconds are derived as ticks × 1000/60.

• Idle: two looping poses, 30 ticks / 500 ms each.
• Crawl: four poses selected by speed-driven normalized locomotion phase. No fixed
  runtime frame duration is required. The optional inspection pace is eight ticks
  per pose (133.333… ms), explicitly review-only.
• Wind-up: hold the single pose throughout the external tell. Game code selects
  the next state; the artwork does not specify a fixed tell duration.
• Drop: hold while falling; game motion controls position and when the state ends.
• Bite: one pose, six ticks / 100 ms as an adjustable brief-exposure default.
• Recover: one pose for 15 ticks / 250 ms, then game code selects the next state.
• Sleep: hold until the external sleep state ends.

Bite and recovery are one-shot exposures. Their following state is intentionally
left to the game. These assets add no AI, collision rules, emitters or movement code.

PALETTE
Eight opaque semantic colors, plus transparent index 0:
1  outline   #261b16
2  body      #5a3e24
3  belly     #c8a070
4  mint      #7affc0
5  plate     #855d36
6  shadow    #3d2b1d
7  fang      #eed9b0
8  dim_mint  #426d50
The data atlas indexed/rootcrawler_palette_ids_88x56.png uses 8-bit mode-L IDs.
Index 0 is transparent. Each nonzero index selects a semantic color from palette.json
with alpha 255. Read exact IDs without filtering or color conversion.

Sleep uses dim_mint instead of mint, closes the eyes with shadow, and tucks the
fangs away. Bright mint (ID 4) and fang (ID 7) are absent from the sleep pose.

FILES AND USE
• Open rootcrawler_interactive_preview.html locally to inspect the states.
• Import rootcrawler_sheet_88x56.png as 22×8 cells, or use frames/<pose>.png.
• strips/<animation>.png contains each animation’s used poses consecutively.
• rootcrawler_idle_22x8.png is the native first idle pose.
• animation_spec.json provides rectangles, anchors and timing provenance.
• palette.json and the indexed atlas support exact color edits.
• package_manifest.json lists the packaged files and preview details.

Use nearest-neighbor sampling. Native PNGs are ready to import without resizing;
enlarged contact sheets and GIFs are review images.

PREVIEW RULES
The crawl GIF repeats three cycles (12 exposures) for a total of 1,600 ms.
Cumulative rounding to GIF’s 10 ms grid preserves the eight-tick inspection average.
This preview pace does not set the game’s crawl speed.

The attack review displays wind-up for 400 ms, drop for 500 ms, bite for 100 ms,
then recovery for 250 ms: 1,250 ms total. The tell/drop durations and looping review
sequence are for inspection only. They do not prescribe tell time, falling time
or gameplay transitions.

Editable rendering and packaging sources are included under source/. Their
requirements and rebuild command are recorded in package_manifest.json.
