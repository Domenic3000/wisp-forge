PRISM HOLLOWS AND DEEPER CAVES — EDITABLE NATIVE ART

pixel_maps.json contains all 36 exact native poses. Contract.json defines frame dimensions,
state order and semantic palette IDs. Dot and 0 are transparent. Symbols 1..9,A..G map
to the sixteen opaque palette slots. No resampling or palette conversion is required.

Rebuild with Python 3.10+ and Pillow: python3 render_native.py --out rebuilt_native
Use a fresh output directory. All 36 PNGs reproduce the exact packaged RGBA pixels.

Logical origins use pixel-edge coordinates and are separate from occupied foot pixels.
Optional mouth_emit_edge points use the same coordinate system; x may equal frame width.
Native art has no baked terrain, ambient lighting, projectile or detached particles.
Glow Worm thread is included and attaches to ceiling pixel [5,0]. The Shard Bat
hangs from pixel [9,0] in its perched and sleep rows. Ceiling tiles are not drawn.
All preview timings are chosen adjustable review defaults; the game owns gameplay.
