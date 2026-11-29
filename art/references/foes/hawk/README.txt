CRAG HAWK — NATIVE ANIMATION ASSET PACK

12 right-facing hawk poses in transparent 20×15 PNG frames. The atlas
crag_hawk_sheet_80x75.png has four columns and five rows, no spacing or padding,
and eight transparent unused cells.

LAYOUT AND REGISTRATION
Rows 0–4 are fly (4), wind_up (2), dive (2), perched (2), sleep (2). The sleep key
is displayed as “Asleep”. Frame IDs and layout retain the shared five-state bird
format. The common origin is [10,15] in pixel-edge coordinates from top-left, at
the bottom-center of the frame. Resting ground pixel row is y=14. The logical
body reference is [12,8], expressed as pixel-center indices.

HAWK POSES
The sharply hooked beak and body profile identify the hawk. fly_01 is a broad
soaring glide; the flight cycle provides a strong wingbeat while body anatomy stays
fixed. Wind-up folds the wings and tips into a stoop. The two dive poses show the
tight tucked stoop and talons out. perched_02 turns the head toward the camera with
two eyes and a centered beak; its body remains fixed and right-facing. Asleep poses
hunch with the head tucked against the shoulder and no awake eye pixels.

PLAYBACK AND TIMING SOURCES
All timed values use a 60 Hz simulation clock. Integer ticks in animation_spec.json
are authoritative; milliseconds are derived as ticks × 1000 / 60.

• Fly: four looping poses at six ticks / 100 ms each, chosen within the requested
  five-to-six-tick range.
• Wind-up: two ordered poses over external tell progress. The adjustable visual
  mapping uses pose 1 for [0,0.5), then pose 2 for [0.5,1]. External tell_complete
  may enter dive; displaying the second pose or finishing a review timer does not
  trigger gameplay. No fixed native tell duration is specified.
• Dive: two looping poses at four ticks / 66.666… ms each as a chosen adjustable
  default. The user specified a loop without its frame duration. This cadence does
  not set the game’s actual flight speed.
• Perched: two looping poses at 40 ticks / 666.666… ms each; pose 2 is the head turn.
• Asleep: two looping poses at 50 ticks / 833.333… ms each.

The user’s bird behavior descriptions guide these poses. Flight paths, targeting,
attack decisions, tells, collisions and other behavior are not implemented by this
asset pack; they remain in game code.

PALETTE
Eight opaque semantic colors, plus transparent index 0:
1  outline  #2e2018
2  plumage  #7a5a3a
3  belly    #c8a878
4  gold     #e8c040
5  eye      #ffea3a
6  shadow   #503a29
7  deep     #1b1714
8  light    #a78354

The data atlas indexed/crag_hawk_palette_ids_80x75.png uses 8-bit mode-L IDs.
Index 0 decodes to RGBA(0,0,0,0); IDs 1–8 select colors in palette.json with alpha
255. Read exact IDs without filtering, rescaling or color conversion. Sleeping
poses contain no eye-color pixels (ID 5); gold feather markings remain visible.

FILES AND USE
• Open crag_hawk_interactive_preview.html locally to inspect states and frames.
• Import crag_hawk_sheet_80x75.png using 20×15 cells, or use frames/<pose>.png.
• strips/<animation>.png contains the used frames from each row consecutively.
• crag_hawk_perched_20x15.png is the native first perched pose.
• animation_spec.json records rectangles, registration, timing and provenance.
• palette.json and the indexed atlas support exact palette edits.
• package_manifest.json lists packaged assets and preview details.

Use nearest-neighbor sampling. The atlas, strips and individual PNG frames are
native-size exports; enlarged PNG/GIF previews are for inspection.

PREVIEWS
The HTML preserves native ticks for timed loops. Wind-up uses a labeled 200 ms
per pose inspection pace, then holds the final pose. This inspection pace does not
impose a gameplay tell duration or transition.

GIF reviews preserve timing averages through cumulative rounding to the 10 ms GIF
grid: one flight cycle lasts 400 ms, three dive cycles 400 ms, three perched cycles
4,000 ms, and three asleep cycles 5,000 ms. The standalone wind-up GIF repeats its
two inspection poses only for review.

The nine-frame combined review shows wind-up at 200/200 ms, three four-tick dive
cycles totaling 400 ms, then fly_01 held 400 ms as a labeled reset: 1,200 ms total.
Tell/reset holds and review cycle counts do not prescribe gameplay behavior. Exact
fractional dive durations are included in the metadata to avoid accumulated rounding.

Editable rendering and packaging sources are included under source/. Requirements
and the rebuild command are recorded in package_manifest.json.
