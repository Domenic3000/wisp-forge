WISP FORGE — VINE VIPER
Right-facing jungle snake predator; native 24 x 16 pixel frames

NATIVE CANVAS AND CONTENTS
The common canvas is 24 pixels wide, matching the requested lunge width.
The 16-pixel height is a chosen canvas height for rearing clearance; it was
not a user-specified height. All 13 poses use the same 24 x 16 transparent
canvas. The atlas is 96 x 128 pixels: four columns by eight animation rows.
Use the native PNGs without downsampling and nearest-neighbor display sampling.

FILES AND ATLAS LAYOUT
Atlas: vine_viper_sheet_96x128.png
Individual frames: frames/<pose>.png
Native strips: strips/<animation>.png
Native idle: vine_viper_idle_24x16.png
Interactive preview: vine_viper_interactive_preview.html
Animation metadata: animation_spec.json
Source documentation: source/README_viper.txt and source/generation_notes.txt

Each cell is 24 x 16 pixels with no margins or gutters. Read left-to-right:

Row 0: idle_01, idle_02 (two unused cells)
Row 1: crawl_01 to crawl_04
Row 2: wind_up_01, wind_up_02 (two unused cells)
Row 3: lunge_01 (three unused cells)
Row 4: spit_01 (three unused cells)
Row 5: sleep_01 (three unused cells)
Row 6: recover_01 (three unused cells)
Row 7: swallow_01 (three unused cells)

Unused cells are transparent padding, not extra animation frames. Strips are
24 times the animation's frame count pixels wide and 16 pixels tall.

SIMULATION-TICK TIMING
The primary timing unit is a simulation tick at 60 ticks per second.
Milliseconds are derived as ticks * 1000 / 60. Use the integer tick durations
for game playback instead of rounding each frame to whole milliseconds. A
monitor's refresh rate does not redefine the simulation timing.

Idle (2): 20 ticks each, about 333.33 ms each; loop.
Crawl (4): 8 ticks each, about 133.33 ms each; loop.
Wind-up (2): 15 ticks each, 250 ms each; 30 ticks / 500 ms total, then the
  game chooses lunge or spit. The 15/15 split is an even split of the
  requested 30-tick total.
Lunge (1): hold the extended pose while airborne; a game-provided landing
  or impact event changes to recover. There is no fixed flight duration.
Spit (1): 10 ticks, about 166.67 ms; then recover.
Sleep (1): hold until the game changes state.
Recover (1): 10 ticks, about 166.67 ms; then crawl. This duration is a
  chosen adjustable default.
Swallow (1): 30 ticks, 500 ms; then a game-selected state. This duration is
  a chosen adjustable default.

Idle, crawl, wind-up total and spit timing follow the requested tick values.
Null duration means an indefinite hold, not zero ticks. The game determines
state changes and the wind-up branch; this template does not select an attack
or a target automatically.

POSE AND EFFECT RULES
The crawl cycle keeps the head level while an S-wave moves rearward through
the body. The lunge is a fully extended pose. Sleep closes the eye and rests
the head on the coil. Swallow shows a belly bulge after a confirmed catch.

Red warning tint is not baked into wind-up frames. The game can apply that
red overlay independently. Venom is also separate: entering spit_01 gives a
single spawn_venom_hint at tick zero. Spawn an independent projectile once;
do not repeat the hint on every update while the spit frame is displayed.
The game controls its target, trajectory, speed, collision and damage.

The renderer-defined mouth center for spit_01 is (20.5,5.5), facing along
unit direction (1,0). These local pixel-center coordinates are measured from
the top-left canvas edge, so the top-left pixel center is (0.5,0.5). They are
not integer pixel indices. An optional outward offset of (1,0) gives suggested
spawn position (21.5,5.5), clearing the body by one pixel. The game controls
whether and how to use that offset; the projectile remains independent.

FROG-CATCH INFORMATION
Swallow is eligible after the game confirms a Reed Frog or Ember Frog catch.
The art does not itself choose prey, chase, capture, remove a frog or apply a
gameplay effect. Those are external predator/AI decisions.

ALIGNMENT
All poses share origin (12,16) in pixel-edge coordinates: bottom-center of the
24 x 16 cell. The final image row is 15 and the ground edge is y=16. Preserve
this common origin across animations. Frames animate in place; the game
controls crawl displacement and the airborne lunge trajectory.

PREVIEW TIMING
Open vine_viper_interactive_preview.html locally to inspect the native poses
and animations. The viewer reads tick durations at 60 Hz. Preview sequences
reuse existing poses and do not implement movement, attacks or prey behavior.

GIFs have a 10 ms timing resolution. The idle review uses three cycles / six
exposures totaling 2000 ms. Crawl uses three cycles / twelve exposures totaling
1600 ms. Cumulative rounding preserves these cycle averages instead of
rounding every 8- or 20-tick frame identically.

A sequence review may bound its lunge display to 600 ms, then show recovery
and idle for inspection. That finite display is a review convenience; the
native lunge metadata waits for a real landing or impact event. Sleep remains
a static held-pose GIF. Any other review pauses or resets are documented in
package_manifest.json and do not change the authoritative tick durations.

SCOPE
This pack supplies native character art and timing metadata. Movement,
physics, red-tint overlays, venom, damage, collision, AI and game repository
integration remain external. No gameplay systems are implemented by the PNGs
or the animation table.
