Kragmor, the Cinder Beast | Ashland guardian

Import sheet.png as four columns and nine rows of 72 x 48 pixels. All rows begin
in column zero. There is no spacing or padding between cells. The fixed origin
is the bottom-center cell edge (36,48). All poses face right. Use nearest
sampling. sheet_indexed.png contains the same artwork with transparent index 0.

  Row    State          Frames       Pose or cue
   0     idle             2          Breathing and ebbing ember glow
   1     walk             4          Heavy alternating stride
   2     wind_up          1          Brace with horns lowered
   3     charge           4          Gallop; root motion belongs to game
   4     erupt            2          Rear, then foreleg impact on frame 2
   5     spit             2          Inhale, then release three bolts on frame 2
   6     fire_rain        2          Rear and roar; cue rain on frame 2
   7     recover          1          Settle with smoke above the spine
   8     asleep           1          Curl up with low embers

Frame numbers in the cue descriptions start at 1. The rect and row fields in
sprites.json are zero-based and use the same native row schema as the other
guardians. The magma burst targets the player's world position. The fire bolts
share the lip emitter in spit frame 2. Mirror that pixel's x as 71-x when
flipping the body. The game controls projectile spread, rain, damage and timing.

The optional projectile lives in bolt/strip.png: two 8 x 6 right-facing cells.
Rotate around the (4,3) edge-coordinate center for the travel direction.

Open viewer.html offline to play or step through each state. actions.gif is
a combined preview. Each native body frame and row strip is also supplied.
To rebuild with Python and Pillow: python source/build.py output_folder
