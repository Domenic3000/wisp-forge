WISP FORGE — VULKHAR THE EMBER GOLEM
Native 40 x 42 pixel animation template; right-facing source art

PACKAGE STRUCTURE
26 unique poses are supplied in two matched palettes: normal and enraged.
That is 52 native frame files, with matching silhouettes, alignment and base
durations. Enraged walking plays faster using the adjustable rate below.
Every frame is exactly 40 x 42 pixels with a transparent background. The native
PNGs require no resizing/downsampling. Use nearest-neighbor texture sampling.

ATLAS AND FRAME FILES
vulkhar_sheet_normal_200x378.png
vulkhar_sheet_enraged_200x378.png

Each atlas is five columns by nine rows of 40 x 42 cells, without spacing or
margins. Read each row left-to-right; unused cells remain transparent:

Row 0: asleep_01, asleep_02 (remaining 3 cells unused)
Row 1: waking_01 to waking_04 (remaining 1 cell unused)
Row 2: idle_01, idle_02 (remaining 3 cells unused)
Row 3: walk_01 to walk_04 (remaining 1 cell unused)
Row 4: leap_01 to leap_03 (remaining 2 cells unused)
Row 5: throw_fire_01, throw_fire_02 (remaining 3 cells unused)
Row 6: smash_01, smash_02 (remaining 3 cells unused)
Row 7: summon_01, summon_02 (remaining 3 cells unused)
Row 8: death_01 to death_05 (all 5 cells used)

Individual frames: frames/normal/<frame_name>.png and
frames/enraged/<frame_name>.png.
Animation strips: strips/normal/<animation>.png and
strips/enraged/<animation>.png; each strip is 40 times its frame count pixels
wide and 42 pixels tall.
animation_spec.json contains atlas rectangles, timings, loops and event hints.
package_manifest.json lists built assets; palettes.json lists both palettes.

QUICK START AND PREVIEWS
Open vulkhar_interactive_preview.html locally, choose an animation and palette,
and use Land to advance from the held airborne leap pose. Replay explicitly
restarts an animation. This self-contained viewer embeds the native PNG atlas
assets, preserves airborne and final-death holds, and uses nearest-neighbor
display scaling. The displayed scale does not change the native asset sizes.

previews/<variant>/vulkhar_<animation>.gif files are review-only previews.
Their airborne hold is 700 ms and final rubble hold is 1600 ms; one-shot
animations then show a 650 ms blank reset card before repeating for review.
Those finite holds and resets do not replace the metadata's indefinite holds.
Enraged walk GIF frames are 130/100/130/100 ms because GIF timing uses 10 ms
increments; the HTML viewer uses the exact adjustable 1.4x walk rate.

PLAYBACK DEFAULTS
All durations below are chosen adjustable defaults.

Asleep (2): Dormant 1100 ms -> Ember pulse 900 ms; loop until an external wake.
Waking (4): Ignite 180 -> Rise 180 -> Roar 300 -> Settle 200 ms; once, then idle.
Idle (2): Rest 420 -> Core pulse 420 ms; loop.
Walk (4): Step A 180 -> Passing A 140 -> Step B 180 -> Passing B 140 ms; loop.
  Normal walk rate: 1.0x. Enraged walk rate: 1.4x (adjustable chosen default).
Leap (3): Crouch 220 ms -> Airborne hold -> Land 180 ms; once, then locomotion.
Throw fire (2): Wind-up 260 -> Release 180 ms; once, then current state/idle.
Smash (2): Wind-up 300 -> Contact 220 ms; once, then current state/idle.
Summon (2): Focus 320 -> Release 250 ms; once, then current state/idle.
Death (5): Recoil 140 -> Buckle 180 -> Collapse 180 -> Settle stones 220 ms ->
  Rubble pile held until the game despawns or resets it.

A null duration means an indefinite hold, not a zero-duration frame.
The airborne leap pose waits for a real landed event from the game. Do not
advance it to the landing frame after an invented fixed flight duration.
All world movement and the leap trajectory remain under game/physics control.

ENRAGED PALETTE
Select enraged when max_hp > 0 and hp/max_hp <0.40. The comparison is strict:
exactly 40 percent health still selects normal. Preserve the current animation,
frame index and normalized frame progress when switching atlas/palette.
Only the walk animation becomes faster: advance its playback clock at 1.4x
in enraged mode instead of the normal 1.0x. The shared base frame durations
stay unchanged, so a walk cycle lasts 640 ms normally and about 457.14 ms
when enraged. All other animation rates remain 1.0x. The 1.4x value is an
adjustable chosen default; movement velocity is still controlled by the game.
Pose dimensions stay unchanged. If max_hp is not valid, use normal until
valid health data is supplied.

FRAME-ENTRY EVENT HINTS
Wake roar and screen-shake hints: start waking_03, 360 ms after wake begins.
Leap launch hint: start leap_02, 220 ms after leap begins; game chooses velocity.
Landing blast hint: start leap_03 after the actual landing event, not at a
  fixed time. It uses the common bottom-center landing origin.
Throw fire: start throw_fire_02, 260 ms after throw begins. Spawn 5 independent
  projectiles in normal mode or 7 in enraged mode, using the variant active at
  release. The game chooses spread, velocity, effects, damage and hitboxes.
Smash contact: start smash_02, 300 ms after smash begins; hit detection and
  impact effects remain external.
Summon imps: start summon_02, 320 ms after summon begins. Count and spawn
  positions are game-defined; imps are separate entities.
Death pile ready: start death_05, 720 ms after death begins. Keep the rubble
  pile visible. The game controls its later despawn and the reward hoard.

Execute a frame-entry hint once. Holding on a frame must not repeatedly fire
its event. A palette switch must not restart a pose or duplicate its event.
The renderer-defined throw emitter is (39,18) on throw_fire_02. The renderer-
defined smash-contact point is (39,28) on smash_02. Both use pixel-center
indices inside the 40 x 42 frame. The landing origin is (20,42) in pixel-edge
coordinates. Transform each local point into world coordinates in the game.

ALIGNMENT
All frames share origin (20,42) in pixel-edge coordinates: bottom-center of the
40 x 42 cell. The last image row is 41 and the ground edge is y=42.
Emitter/contact points use pixel-center indices with the top-
left pixel at (0,0); keep that distinction from the pixel-edge body origin.

SCOPE
This is artwork plus metadata. Blasts, fire projectiles, summoned imps, screen
shake, world physics, collision, damage hitboxes, boss AI, despawning and reward
hoards are external. The package does not integrate into a game repository or
claim those gameplay systems have been implemented.
