THORNVINE JUNGLE + MIRECAP GROVE — NATIVE FOLIAGE PACK

30 plants: 24 still plants plus 6 animated plants, exactly 4 PNG frames each.
48 original native PNGs. Transparent background; alpha is strictly 0 or 255.
Every still uses the requested size. Each animated plant has a fixed canvas and root in every pose.

IMPORT
native/: all individual PNGs at actual game resolution.
strips/: six horizontal four-frame strips, no padding or rescaling between frames.
foliage.json: plant catalogue in the same asset-oriented style as the first forest batch.
assets.json: frame rectangles and generic native-asset metadata.
animation.json: six animation sequences, in the requested four-pose order.
atlas.png: all 48 native frames, with two transparent gutter pixels.
*_atlas.png and biomes.json: optional biome-specific atlases and exact rectangles.
indexed/: L-mode palette-ID atlases; these are data images, not grayscale artwork.
palette.json: transparent ID 0; IDs 1–15 retain the original forest palette; 16–23 add Jungle; 24–31 add Grove.

REGISTRATION
ground_anchor_pixel uses zero-based occupied root-pixel coordinates.
ground_anchor_edge is [root_x + 0.5, frame_height], the root pixel bottom-center.
Every native frame has occupied pixels on its bottom row.

ANIMATION BEHAVIOR
Snapjaw: open, twitch, half shut, snapped shut. Hold closed until the game resets it.
Shyleaf: spread, curling, folding, folded flat. Fold forward / unfold backward; hold endpoints.
Rainlily: closed bud, parting, opening, fully open. Reverse for closing; hold endpoints.
Spore puff: rest, swelling, bursting cloud, burst and flat. One shot; hold spent state. Regrowth is external.
Lantern cap: dim, brighter, brightest, fading. Loop; alpha silhouette and root are fixed.
Moonbloom: closed, parting, opening, fully open. Open at night, reverse by day; game supplies the trigger.
preview_ms values are chosen adjustable review timings, not requirements for the game.
The PNG/strip count is always exactly four per animated plant; endpoint holds never add frames.
The code retains ownership of wind, contact deformation, lighting, digging, burning, growth and damage.

PREVIEWS AND EDITING
viewer.html: standalone viewer with native zoom, frame step, replay and reversible controls.
*_preview.png: labeled 8x nearest-neighbor inspection sheets.
previews/*.gif: inspect animation pacing. One-shot GIFs hold their last pose; only Lantern Cap loops.
The backgrounds and labels in previews are not part of the native images.
source/: exact editable pixel maps, palette contract, and standalone Python renderer.
Image-generated reference sheets informed the shapes; native pixel maps are the authoritative export source.
Only the spore burst pose intentionally contains disconnected particles.

RENDER THE SAME NATIVE PNGS AGAIN
Install Pillow, then: python3 source/render_native.py --out rebuilt_native

VALIDATION
validation.json records dimension, palette, alpha, root, connectivity and export checks.
No game project was modified or runtime integration claimed by this art pack.
