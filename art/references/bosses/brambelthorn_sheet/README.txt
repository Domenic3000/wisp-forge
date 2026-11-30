Brambelthorn | Forest guardian

Open viewer.html for offline playback. Switch between normal and enraged during any animation to compare the same phase. Each form has 28 distinct native frames, individual RGBA PNGs, an indexed sheet, animation strips, GIFs, and a labeled contact sheet. All sheet cells are 88 x 92. Read across each of the twelve rows in the listed order. The three effect assets are in effects/.

The art faces right. The anatomical right arm ends in the rose and the left in a wooden claw. The shared art origin is (44,92), measured from the cell's top-left edge. Use the game's existing actor collision volume independently of the sprite. For the optional below-half-health phase, swap the sheet while preserving row, frame, origin, and elapsed time.

sprites.json contains source rectangles, timings and optional frame-entry event hints. The second root-burst pose stays planted while the game creates roots at the target's ground position. The slam impact, cannon bolt, petal release and thorn shot have local attachment coordinates. Keep these gameplay events edge-triggered while a pose is held. Timings are adjustable preview values. Frame 2 of slam is airborne.

The rose bolt has two 10 x 10 frames. The single thorn dart is 7 x 3 and points right. The single petal is 3 x 3. The effect origins are at the centers. The projectile and particle trajectories are game-controlled.

source/brambelthorn.py is the editable native art geometry (Python 3 and Pillow).
