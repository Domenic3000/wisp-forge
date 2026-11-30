EDITABLE MIRE LEECH NATIVE ART

pixel_maps.json contains all 16 authored native poses in seven-state order.
Every frame has exactly 10 rows of 14 symbols. Dot or 0 is transparent;
IDs 1..5 map to the exact colors and semantic roles in contract.json.
No downsampling, smoothing, compositing background or palette conversion is needed.

Rebuild all native PNGs with Python 3.10+ and Pillow:
  python3 render_native.py --out rebuilt_native
Use a fresh output directory. This renderer is standalone and has no network dependency.

mouth_attach_edge, when authored, uses pixel-edge coordinates: x may equal 14.
The logical origin stays [7, 10]; the mouth offset is mouth point minus that origin.
The latched lunge pose has a required right-edge attachment point.
Other poses may omit a mouth point, including a hidden/occluded sleeping mouth.

Preview timings are chosen adjustable review values. The game owns movement,
wind-up/lunge phase selection, attachment, detachment, recovery and sleep changes.
