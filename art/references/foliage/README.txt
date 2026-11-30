FOREST FOLIAGE · BATCH 1

17 Cell still plants + 3 animated plants; 29 individual native frame PNGs.
All native art uses the same 15 opaque colors plus transparent ID0. Nearest-neighbor scaling only.

FILES
stills/: one native PNG per Cell plant.
animations/: four native PNGs for each animated plant.
strips/: four frames in left-to-right order, no padding.
forest_foliage_atlas.png: RGBA atlas with transparent gutters; exact rectangles are in assets.json.
indexed/forest_foliage_palette_ids.png: identical geometry as mode-L palette IDs0–15.
palette.json: exact shared colors and slot IDs. assets.json: dimensions, frames, rectangles and root anchors.
animation_spec.json: reversible, one-shot and loop playback semantics with adjustable inspection timing.
forest_foliage_interactive_preview.html: self-contained viewer for all 20 plants.
previews/: three enlarged inspection GIFs. Dandelion plays once and holds its final frame.

ANCHORS
ground_anchor_pixel uses zero-based x/y pixel indices and identifies the actual root on the bottom row.
ground_anchor_edge is [root_x+0.5, frame_height], the same root pixel's bottom center in pixel-edge units.
All four frames of an animated plant share their size and root anchor.

PLANTS
grass_01: Grass · small — 5×3, still, root pixel [2, 2]
grass_02: Grass · tall blades — 7×5, still, root pixel [3, 4]
grass_03: Grass · broad tuft — 9×7, still, root pixel [4, 6]
grass_04: Grass · leaning tuft — 8×6, still, root pixel [4, 5]
fern_01: Fern · fan fronds — 9×7, still, root pixel [4, 6]
fern_02: Fern · arching fronds — 9×7, still, root pixel [4, 6]
bush_small: Bush · small — 9×6, still, root pixel [4, 5]
bush_medium: Bush · medium — 13×9, still, root pixel [6, 8]
bush_large: Bush · large — 17×11, still, root pixel [8, 10]
wildflower_white: Wildflower · white — 3×5, still, root pixel [1, 4]
wildflower_blue: Wildflower · blue — 5×6, still, root pixel [2, 5]
wildflower_coral: Wildflower · coral — 5×7, still, root pixel [2, 6]
wildflower_purple: Wildflower · purple — 4×6, still, root pixel [2, 5]
mushroom_01: Mushroom · coral cap — 4×4, still, root pixel [2, 3]
mushroom_02: Mushroom · tan cap — 4×4, still, root pixel [2, 3]
stump: Cut stump — 9×7, still, root pixel [4, 6]
fallen_log: Fallen log · moss — 15×7, still, root pixel [7, 6]
daybloom: Daybloom — 9×9, 4 poses, root pixel [4, 8]
dandelion: Dandelion — 13×13, 4 poses, root pixel [6, 12]
glow_bellflower: Glow Bellflower — 9×11, 4 poses, root pixel [4, 10]

PLAYBACK
Daybloom: open forward or close backward through four poses, then hold the endpoint. No automatic day/night behavior.
Dandelion: release once and hold the spent head. Replay is for inspection, not an automatic regrowth rule.
Glow bellflower: four-pose pulse loop. All colors are shown in daylight; no additive glow or lighting layer.
Timing values are adjustable inspection defaults. The game chooses state changes and movement.
Dandelion release/drift art intentionally includes detached seed clusters; other silhouettes remain attached.

REBUILD
Install Pillow, then run python source/package_foliage.py. Source art is authored on exact native grids.
