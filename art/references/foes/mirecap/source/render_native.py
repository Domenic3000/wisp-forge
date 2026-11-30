#!/usr/bin/env python3
"""Recreate the exact native PNGs from the included authored pixel maps.

Usage: python3 render_native.py --out rebuilt_native
Requires Pillow. No image-generation model or network access is needed.
"""
import argparse
import json
from pathlib import Path
from PIL import Image


def render(source_dir, output):
    source_dir, output = Path(source_dir), Path(output)
    contract = json.loads((source_dir / 'contract.json').read_text())
    maps = json.loads((source_dir / 'pixel_maps.json').read_text())
    symbols = contract['pixel_symbols']
    palette = [(0, 0, 0, 0)]
    for entry in contract['palette']:
        h = entry['hex'].lstrip('#')
        palette.append(tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (255,))
    output.mkdir(parents=True, exist_ok=True)
    for frame in maps['frames']:
        w, h = frame['size']
        rows = frame['rows']
        assert len(rows) == h and all(len(row) == w for row in rows), frame['id']
        ids = [0 if char == '.' else symbols.index(char) for row in rows for char in row]
        image = Image.new('RGBA', (w, h))
        image.putdata([palette[index] for index in ids])
        image.save(output / (frame['id'] + '.png'))
    return len(maps['frames'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=Path('rebuilt_native'))
    args = parser.parse_args()
    print(f'Rendered {render(Path(__file__).resolve().parent, args.out)} native PNG frames to {args.out}')
