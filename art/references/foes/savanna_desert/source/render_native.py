#!/usr/bin/env python3
"""Rebuild exact native PNGs from the included indexed pixel maps.

Requires Python 3.10+ and Pillow. Choose a fresh output directory:
    python3 render_native.py --out rebuilt_native
"""
import argparse
import json
from pathlib import Path
from PIL import Image


def render(source, output):
    source, output = Path(source), Path(output)
    contract = json.loads((source / 'contract.json').read_text())
    maps = json.loads((source / 'pixel_maps.json').read_text())['frames']
    symbols = contract['pixel_symbols']
    colors = [(0, 0, 0, 0)] + [tuple(int(e['hex'][i:i+2], 16) for i in (1, 3, 5)) + (255,) for e in contract['palette']]
    expected = {f"{c['id']}_{s['id']}_{i:02d}": c['size'] for c in contract['creatures'] for s in c['animations'] for i in range(1, s['count'] + 1)}
    assert len(maps) == len(expected) == contract['expected_native_frames']
    assert {m['id'] for m in maps} == set(expected)
    assert not output.exists() and not output.is_symlink(), 'Choose a fresh output directory.'
    prepared = []
    for m in maps:
        w, h = expected[m['id']]
        assert m['size'] == [w, h]
        assert len(m['rows']) == h and all(len(row) == w for row in m['rows'])
        assert all(symbol in '.' + symbols for row in m['rows'] for symbol in row)
        indices = [0 if symbol == '.' else symbols.index(symbol) for row in m['rows'] for symbol in row]
        image = Image.new('RGBA', (w, h))
        image.putdata([colors[i] for i in indices])
        prepared.append((m['id'], image))
    output.mkdir(parents=True, exist_ok=False)
    for fid, image in prepared:
        target = output / (fid + '.png')
        image.save(target)
        with Image.open(target) as saved:
            assert saved.mode == 'RGBA' and saved.size == image.size and saved.tobytes() == image.tobytes()
    return len(prepared)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    print(f"Rendered {render(Path(__file__).resolve().parent, args.out)} exact native PNGs to {args.out}")
