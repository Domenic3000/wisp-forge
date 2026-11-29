WISP FORGE — GREENWIG
Native 18 x 13 pixel animation template; right-facing forest/jungle bird

PACKAGE STRUCTURE
12 distinct native poses cover five animations: fly, wind_up, dive, perched
and sleep. Every PNG frame is exactly 18 x 13 pixels with transparency. No
resizing or downsampling is required. Use nearest-neighbor texture sampling.

ATLAS AND FRAME FILES
greenwig_sheet_72x65.png is four columns by five rows of 18 x 13 cells.
There are no margins or gutters. Read each row from left to right:

Row 0: fly_01, fly_02, fly_03, fly_04
Row 1: wind_up_01, wind_up_02 (remaining two cells unused)
Row 2: dive_01, dive_02 (remaining two cells unused)
Row 3: perched_01, perched_02 (remaining two cells unused)
Row 4: sleep_01, sleep_02 (remaining two cells unused)

Unused cells are transparent padding and are not additional frames.
Individual frames use frames/<frame_name>.png.
strips/fly.png is 72 x 13 pixels; the other four strips are 36 x 13 pixels.
animation_spec.json records frame rectangles, timing, loops and event hints.

PLAYBACK DEFAULTS
All timings are chosen adjustable defaults. They are animation-time values;
the game can choose its own world movement speed independently.

Fly (4): 100 / 100 / 100 / 100 ms; loop, a 400 ms wing cycle.
Wind-up (2): Brake 220 ms -> Draw back 160 ms; play once, then enter dive.
Dive (2): 100 / 100 ms; loop while gameplay keeps the dive state active.
Perched (2): Rest 800 ms -> Breathe 800 ms; loop.
Sleep (2): Doze 1100 ms -> Sleep breath 1100 ms; loop.

There are no indefinite frame holds in this template. The game decides when
to select or leave a state. The dive loop does not prescribe its duration,
trajectory, speed, collision response or attack timing.

WIND-UP AND DIVE
Wind-up shows braking and drawing back before the attack. Its start_dive
completion hint fires once after wind_up_02 finishes, 380 ms after wind-up
begins at the default playback rate. Enter dive at that point. If gameplay
interrupts wind-up early, skip its completion hint. Do not emit the hint again
on every dive-loop iteration.

The dive poses face diagonally down-right with wings swept back. These frames
animate in place. The engine controls the actual attack trajectory and any
impact, damage, velocity or recovery behavior. Drawn preparation does not
create world-space movement on its own.

ALIGNMENT AND ART
All frames share origin (9,13) in pixel-edge coordinates: bottom-center of the
18 x 13 cell. The last image row is 12; the ground edge is y=13. A logical body
reference is supplied at (9,7) in pixel-center indices, where the top-left
pixel is (0,0). It is a registration point, not a collision box or emitter.

During flight, the feet keep a steady pose relative to the body while the
wings flap. Sleep folds the wings and closes the eye in both frames. Perched
and sleep remain separate states. Every complete pose fits inside its own
18 x 13 native cell.

PREVIEW USE
The package includes enlarged review previews alongside the native PNGs.
Display enlargement is for inspection; import the native frames or atlas into
the game. The interactive preview can play the five states, and wind-up can
transition to dive. It supplies visual playback only, without world motion.

SCOPE
This is an art and animation template. Collision, damage, attack motion,
physics, AI state choices and game integration remain external. No gameplay
systems are implemented by these images or metadata.
