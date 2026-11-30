Fallen Keepers

Open viewer.html locally to inspect the poses, select a crypt and try a biome accent. overview.png shows the builds and the four default palettes. memory_verse.gif shows their awakening and the four-stage death.

Native sprites face right in transparent 48 x 48 cells. For every pose use (24,48) as its world origin in pixel-edge coordinates. The feet align with pixel row 47 in standing frames. Each atlas is four columns wide, one action per row, and frames play left to right. Unused cells are transparent. Sample all sheets with nearest-neighbor filtering.

knight/ contains 25 poses in 12 rows; sentinel/ contains 24 in 14 rows; seer/ contains 22 in 11 rows. The explicit frame counts in the requested action rows determine these totals. Each folder contains bone.png, shade.png, rot.png and ember.png, the matching palette_ids.png, individual bone-crypt PNGs under frames/, and a labeled pose_sheet.png.

Palette-ID atlases use the villager encoding. An opaque RGBA8 pixel stores its material ID in red, zero in green and blue, and 255 in alpha. Transparent pixels are zero in all channels. The keeper schema has 17 opaque slots. Outline and face void come first, then shadow, base and light for cloth, armour, bone, trim metal and accent. Apply one crypt palette to every pose of a keeper. Accent IDs 15 through 17 drive eye lights, runes, weapon edges and spectral effects. Use them as an emissive mask if desired.

keepers.json gives exact rectangles, pose labels, preview durations and frame-entry cues. Kneeling is the dormant state. Play rising once when the player enters, then switch to idle or movement. Finish death on frame four, where a detached spark of the keeper's light returns its verse. The return_verse cue can award the memory once. Treat it as an entry event so a held final pose does not repeat it.

To bake a custom accent with Python and Pillow:
    python source/recolor.py knight/palette_ids.png knight_jungle.png --crypt rot --accent "#77CDA2"

The three build modules under source/ contain the editable native pose geometry. Their render(action, zero_based_frame) functions return a single-channel image of semantic palette IDs.
