Wisp Forge | Frostvein Grottos and Smoldering Vaults

Open viewer.html in a browser for playback and frame stepping. contact_sheet.png shows the complete set.

Each creature folder contains one native four-column sheet. Each action occupies one row; unused cells at the end of short rows are transparent. Coordinates in animations.json are relative to that creature folder. sprites.json combines all four creatures; resolve its frame paths relative to the corresponding creature folder. Use nearest-neighbor sampling and no sprite trimming. The second, indexed sheet reserves palette ID 0 for transparency.

Origins are pixel-edge coordinates from the cell's top left. Ground creatures use bottom center. The flying bat uses center; hanging rows use a ceiling anchor at (9, 0). Position that anchor when attaching to a ceiling.

Preview timings are adjustable. Movement and AI own phase transitions. Slam frame 1 rears, frame 2 hits the ground. The slug's spit pose is a release cue for a game-spawned projectile.

Source geometry is in source/creature_art.py (Python 3 and Pillow).
