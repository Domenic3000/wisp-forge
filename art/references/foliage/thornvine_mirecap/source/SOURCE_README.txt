Editable native art

Every map row is one native pixel row. Dots and 0 are transparent. Other characters index contract.json pixel_symbols and palette.

Recreate all 48 original native PNGs with Python 3 + Pillow:
  python3 render_native.py --out rebuilt_native

The exact animation order, sizes, biome palettes and rooted registration are in contract.json. Game timing and effects are external.
