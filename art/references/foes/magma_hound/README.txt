Magma Hound | Wisp Forge

Open viewer.html for playback and frame stepping. sheet.png is a native RGBA atlas with four columns and seven rows. Each cell is 28 x 20. Blank trailing cells are transparent. sheet_indexed.png uses 0 for transparency and IDs 1 through 5 in the order recorded in sprites.json. Use nearest-neighbor sampling.

The shared art origin is (14,20), measured from the cell's top-left edge. The charge has two suspended poses. Movement, collision, hunting, fire immunity and projectile creation use the game's actor logic. Trigger the fire projectile when entering spit_fire. The open-jaw sprite can be held for the desired duration.

Editable art source is provided in source/magma_hound.py (Python and Pillow).