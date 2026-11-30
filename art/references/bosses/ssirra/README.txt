Ssirra & the Dune Wyrm | Whole-body edition

Open viewer.html locally to play and step through any state. pose_sheet.png shows all 25 native poses enlarged. dune_wyrm/surface_attack.gif plays the five phases of one breach in order.

Import the three sheet.png files with nearest-neighbor sampling. Each action occupies one row and starts in column zero. sprites.json gives exact rectangles, action order, frame-entry cues and editable preview timings. Individual transparent PNGs, indexed atlases, action strips and GIFs are included.

Ssirra uses 80 x 40 cells and a (40,40) origin. Place this point on ground or branch. Use slither while moving. Strike reaches furthest in the second frame. Spit releases the venom on the second frame.

The Dune Wyrm uses 64 x 72 cells and a (32,72) origin at the sand surface. Underground travel hides the sprite entirely. The game owns the stirring sand. On surfacing play emerging, reared, spraying, sinking, then recover. Recover shows the last sliver of crown. Asleep is a separate half-buried resting head.

If digging exposes the Wyrm, use stranded/sheet.png. Both 96 x 32 cells show the entire animal. Use a (48,32) origin at the same world ground point, and repeat the two poses while vulnerable. The game controls how long exposure lasts and when it burrows again.

source/whole_serpents.py contains the editable pose paths and material rendering. Its companion segmented_serpents.py supplies the original head artwork and palette. Python 3 and Pillow are required to render the source. render(sheet_key, action, zero_based_frame) returns one native indexed image.
