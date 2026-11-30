Open viewer.html to inspect every pose, choose a colour seed and step through the animations.

Each base atlas is 92 x 240 pixels: four columns by ten rows of 23 x 24. The standing figure occupies 23 rows, and the soles sit on pixel row 23. Use the (11.5,24) bottom origin in pixel-edge coordinates, measured from top left, for every frame. Main body x = 3..19. Hands and held gear can enter the side margins. The fixed row order is stand, breathe, blink, sleep, walk, talk, wave, work, flee, jab. Read left to right. Empty cells are transparent.

palette_schema.json and palette_ids.json carry the original 24 slots. ID atlases use RGBA8 with the integer ID in red, green and blue zero, and alpha 0 or 255. Choose the seed once per actor. The original xorshift32, ramp order, zero-seed fallback and example palettes are preserved. Use nearest-neighbor sampling with lossless textures. Visible atlas paths, ID atlas paths, frame rectangles and playback timings are in animation_spec.json.

Individual frame PNGs and per-action strips are included for each character. Native poses are editable in source/village24.py. The recoloring script takes --seed, --count and --out and uses Pillow.

Example: python source/generate_villager.py --role smith --seed 3303 --out generated
