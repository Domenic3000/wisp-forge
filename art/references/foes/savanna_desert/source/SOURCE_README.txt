SAVANNA AND DESERT CREATURES — EDITABLE NATIVE ART

pixel_maps.json contains all 63 exact native poses. Contract.json defines frame dimensions,
state order and semantic palette IDs. Dot and 0 are transparent. Symbols 1..9,A..G map
to the sixteen opaque palette slots. No resampling or palette conversion is required.

Rebuild with Python 3.10+ and Pillow: python3 render_native.py --out rebuilt_native
Use a fresh output directory. All 63 PNGs reproduce the exact packaged RGBA pixels.

The Sand Viper list adds up to 12 poses, so the complete five-creature set has 63.
Logical origins use pixel-edge coordinates and are separate from occupied foot pixels.
Optional mouth_emit_edge points use the same coordinate system; x may equal frame width.
Native art has no baked terrain, lighting, projectile or detached particles. Sand Viper
burrow poses intentionally depict only the body visible above the sand surface.
All preview timings are chosen adjustable review defaults; the game owns gameplay.
