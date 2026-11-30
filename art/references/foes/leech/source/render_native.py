#!/usr/bin/env python3
"""Recreate the exact 14x10 Mire Leech PNGs from the included editable maps.

Requires Python 3.10+ and Pillow. Run:
    python3 render_native.py --out rebuilt_native
The output directory must be fresh, so existing artwork cannot be overwritten.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from PIL import Image


def require(condition, message):
    if not condition:
        raise ValueError(message)


def render(source_dir, output):
    source_dir, output = Path(source_dir), Path(output)
    contract = json.loads((source_dir / 'contract.json').read_text(encoding='utf-8'))
    data = json.loads((source_dir / 'pixel_maps.json').read_text(encoding='utf-8'))
    frames = data['frames']
    symbols = contract['pixel_symbols']
    require(symbols == '012345', 'Expected transparent ID 0 and five opaque IDs')
    require(contract['size'] == [14, 10], 'Expected 14x10 native frames')
    entries = contract['palette']
    require([entry['id'] for entry in entries] == [1, 2, 3, 4, 5], 'Palette IDs must be 1..5')
    palette = [(0, 0, 0, 0)] + [tuple(int(entry['hex'][i:i+2], 16) for i in (1, 3, 5)) + (255,) for entry in entries]
    expected = [f"mire_leech_{state['id']}_{i:02d}" for state in contract['animations'] for i in range(1, state['count'] + 1)]
    require(len(frames) == 16 and len(expected) == 16, 'Expected 16 frames')
    require([frame['id'] for frame in frames] == expected, 'Frame IDs/order differ from contract')
    require(not output.exists() and not output.is_symlink(), 'Choose a fresh output directory')
    prepared = []
    for frame in frames:
        name = frame['id']
        require(frame['size'] == [14, 10], f'{name}: wrong size')
        rows = frame['rows']
        require(isinstance(rows, list) and len(rows) == 10, f'{name}: expected 10 rows')
        require(all(isinstance(row, str) and len(row) == 14 for row in rows), f'{name}: every row must be 14 pixels')
        require(all(c in '.012345' for row in rows for c in row), f'{name}: unknown pixel symbol')
        ids = [0 if c == '.' else symbols.index(c) for row in rows for c in row]
        image = Image.new('RGBA', (14, 10))
        image.putdata([palette[index] for index in ids])
        prepared.append((name, image))
    output.mkdir(parents=True, exist_ok=False)
    for name, image in prepared:
        target = output / (name + '.png')
        image.save(target, format='PNG')
        with Image.open(target) as saved:
            require(saved.mode == 'RGBA' and saved.size == image.size and saved.tobytes() == image.tobytes(), f'{name}: PNG round-trip differs')
    return len(prepared)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True, help='Fresh directory for the 16 native PNGs')
    args = parser.parse_args()
    count = render(Path(__file__).resolve().parent, args.out)
    print(f'Rendered {count} exact native PNGs to {args.out}')
