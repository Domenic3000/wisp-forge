SNOW OWL — NATIVE ANIMATION ASSET PACK

12 right-facing poses in transparent 20×15 PNG frames. The native atlas
snow_owl_sheet_80x75.png has four columns and five rows, no spacing or padding,
and eight fully transparent unused cells.

LAYOUT AND REGISTRATION
Rows 0–4 are fly (4), wind_up (2), dive (2), perched (2), sleep (2). State keys,
frame IDs, row order and counts match the Greenwig / Glowcap Moth layout. The
sleep state is displayed as “Asleep”; its key remains sleep.

The common origin is [10,15] in pixel-edge coordinates from top-left, at the
bottom-center of the frame. Resting ground pixel row is y=14. Keep this shared
registration when switching frames. The logical body reference is [12,8], in
pixel-center indices from the top-left.

PLAYBACK
Timed animation uses 60 simulation ticks per second. Tick values in the JSON are
authoritative; milliseconds are derived as ticks × 1000 / 60.

• Fly: four looping poses, six ticks / 100 ms each, as specified.
• Wind-up: two ordered poses controlled by external tell progress. The adjustable
  visual mapping uses the first pose for progress [0,0.5), then the second for
  [0.5,1]. Only an external tell_complete event can request entry into dive.
  There is no fixed native tell duration; the inspection pace is 200 ms per pose.
• Dive: two looping poses at six ticks / 100 ms each as an inherited adjustable
  default. Dive timing was not specified; this default comes from the shared
  Greenwig / Glowcap Moth reference.
• Perched: two looping poses, 40 ticks / 666.666… ms each, as specified. The second
  frame turns the head toward the camera, with two visible eyes and a centered
  beak. The body remains right-facing and fixed relative to the first perched pose.
• Asleep: two looping poses, 50 ticks / 833.333… ms each, as specified. Both show
  fluffed feathers and closed eyes.

World movement, tell timing, state selection, AI and collisions remain in game code.
The asset package supplies artwork and playback metadata without code integration.

PALETTE
Eight opaque semantic colors, plus transparent index 0:
1  outline     #6a7a8a
2  plumage     #e8eef4
3  belly       #ffffff
4  gold        #e8b03a
5  eye         #ffd23a
6  shadow      #b4c2ce
7  deep        #354754
8  gold_shadow #ad812d
The data atlas indexed/snow_owl_palette_ids_80x75.png uses 8-bit mode-L IDs.
Index 0 is transparent; nonzero IDs select semantic colors in palette.json with
alpha 255. Read exact IDs without filtering, rescaling or color conversion.

Asleep poses have closed eyes and contain no eye-color pixels (ID 5). Their gold
plumage markings remain visible.

FILES AND USE
• Open snow_owl_interactive_preview.html locally to choose a state and inspect frames.
• Import snow_owl_sheet_80x75.png using 20×15 cells, or use frames/<pose>.png.
• strips/<animation>.png contains the used frames from each row consecutively.
• snow_owl_perched_20x15.png is the native first perched pose.
• animation_spec.json contains rectangles, registration, timing and provenance.
• palette.json and the indexed atlas support exact palette edits.
• package_manifest.json lists all assets and preview details.

Use nearest-neighbor texture sampling. The atlas, strips and individual frames are
native-size exports; enlarged PNG/GIF previews are for inspection.

PREVIEW RULES
The HTML uses native ticks for the timed loops. Wind-up uses a labelled 200 ms
per pose inspection pace, then holds its final pose. This does not force a tell
completion event or impose a fixed gameplay duration.

GIFs cover all five states plus a wind-up/dive review. Flight uses one exact
400 ms cycle. Perched and asleep use three cycles totaling 4,000 and 5,000 ms,
respectively; cumulative 10 ms GIF rounding preserves their exact average timing.
The standalone wind-up GIF’s repetition is only for viewing the two tell poses.

The combined review shows wind-up at 200/200 ms, two dive cycles at 100 ms per
pose, then fly_01 held 400 ms as a labelled review reset: 1,200 ms total. The tell
exposures, reset hold and looping montage do not prescribe gameplay transitions.

Editable rendering and packaging sources are included under source/. Requirements
and the rebuild command are recorded in package_manifest.json.
