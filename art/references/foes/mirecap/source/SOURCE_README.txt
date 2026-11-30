Editable native creature art

Rows in pixel_maps.json are exact native pixel rows. Dot or0 is transparent; other characters index contract.json pixel_symbols and palette.

Rebuild all22 nativePNG frames with Python3 and Pillow:
  python3 render_native.py --out rebuilt_native

Image-generation prompts record the morphology references. The indexed pixel maps are the authoritative export source. All animation triggers and world motion remain game-controlled.
