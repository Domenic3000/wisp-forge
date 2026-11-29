"""Generate complete, consistently colored NPCs from a role and stable seed.

Example: python generate_villager.py --role farmer --seed 123 --count 6 --out ./people
Requires Pillow. Keep this file with the adjacent source files from the pack.
"""
from pathlib import Path
import argparse
import copy
import json
import secrets
from PIL import Image
import draw_villager as renderer
from draw_villager import W, H, ROLES, PALETTE_IDS, make_palette, palette_selection, render, render_indexed
from package_villagers import exported_palette_schema


def generate_person(role, seed, output):
    seed = int(seed) & 0xffffffff
    spec = json.loads((Path(__file__).resolve().parent / 'animation_spec.json').read_text())
    directory = Path(output).resolve() / f'{role}_{seed}'
    person = directory / 'people' / role
    frames = person / 'frames'
    strips = person / 'strips'
    frames.mkdir(parents=True, exist_ok=True)
    strips.mkdir(parents=True, exist_ok=True)
    (directory / 'indexed').mkdir(exist_ok=True)
    atlas = Image.new('RGBA', (76, 210))
    ids_atlas = Image.new('RGBA', atlas.size)
    palette = make_palette(seed)
    for animation in spec['row_order']:
        settings = spec['animations'][animation]
        strip = Image.new('RGBA', (W * settings['frame_count'], H))
        for phase, frame_name in enumerate(settings['sequence']):
            frame = render(animation, phase, role, seed)
            ids = render_indexed(animation, phase, role)
            frame.save(frames / f'{frame_name}.png')
            position = (phase * W, settings['row'] * H)
            atlas.paste(frame, position)
            ids_atlas.paste(ids, position)
            strip.paste(frame, (phase * W, 0))
        strip.save(strips / f'{animation}.png')
    atlas.save(person / f'villager_{role}_sheet_76x210.png')
    ids_atlas.save(directory / 'indexed' / f'{role}_palette_ids_76x210.png')
    (person / 'palette.json').write_text(json.dumps({
        'role': role, 'seed': seed, 'selection': palette_selection(seed), 'colors': palette,
    }, indent=2) + '\n')
    (directory / 'palette_ids.json').write_text(json.dumps(PALETTE_IDS, indent=2) + '\n')
    (directory / 'palette_schema.json').write_text(json.dumps(exported_palette_schema(renderer), indent=2) + '\n')
    spec = copy.deepcopy(spec)
    spec['roles'] = [role]
    spec['example_role_count'] = 1
    spec['native_frame_file_count'] = len(spec['frames'])
    spec['person'] = {'role': role, 'seed': seed, 'colors_persist_across_all_poses': True}
    spec['palette_randomization']['example_seeds'] = {role: seed}
    # The full palette family schema is not needed to consume this selected person.
    spec['palette_randomization']['selected_palette_file'] = f'people/{role}/palette.json'
    (directory / 'animation_spec.json').write_text(json.dumps(spec, indent=2) + '\n')
    render('stand', 0, role, seed).resize((W * 12, H * 12), Image.Resampling.NEAREST).save(directory / 'stand_preview.png')
    (directory / 'README.txt').write_text(
        f'VILLAGER: {role}\nSeed: {seed}\n\n'
        'Body region: 15 x 21 pixels inside a 19 x 21 canvas.\n'
        'Atlas: 76 x 210; four columns and ten rows; no spacing.\n'
        'The person uses the same skin, hair and clothing colors in every pose.\n'
        'Use animation_spec.json for rectangles, timing and the idle alias.\n'
        'Indexed PNGs store palette IDs in the red channel; green/blue are zero.\n'
        'Alpha is either zero or 255. Use nearest-neighbor sampling.\n'
    )
    return directory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--role', choices=ROLES, default='townsfolk')
    parser.add_argument('--seed', type=lambda s: int(s, 0), help='Integer seed; omit for a fresh random person.')
    parser.add_argument('--count', type=int, default=1, help='People to make, using consecutive stable seeds.')
    parser.add_argument('--out', '--output', type=Path, default=Path('generated_villagers'))
    args = parser.parse_args()
    if args.count < 1:
        parser.error('--count must be at least 1')
    seed = secrets.randbits(32) if args.seed is None else args.seed & 0xffffffff
    for i in range(args.count):
        person_seed = (seed + i) & 0xffffffff
        directory = generate_person(args.role, person_seed, args.out)
        print(json.dumps({'role': args.role, 'seed': person_seed, 'directory': str(directory)}))


if __name__ == '__main__':
    main()
