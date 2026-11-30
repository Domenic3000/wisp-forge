The Bog Mother | Marsh boss

Open viewer.html for playback and frame stepping. sheet.png is a 192 x 336 RGBA atlas, three 64 x 48 columns and seven rows. Unused trailing cells are transparent. sheet_indexed.png uses ID 0 for transparency. All native poses face right and use a common origin (32,48).

The game controls hop travel. Hop frames 2 and 3 rise and fall. The slam rears up on the hind feet before spreading wide on impact. Frame 2 of spit, summon, and slam provides the corresponding game event hint in sprites.json. Trigger each on first entry; preview timings can be changed.

frames/ contains the native PNGs. strips/ and gifs/ contain each animation. Editable pixel geometry is in source/bog_mother.py (Python and Pillow).
