"""Generate complete, consistently colored village guards.

Example: python generate_guard.py --loadout both --seed 123 --count 6 --out ./guards
Requires Pillow. Keep this file with the adjacent source files from the pack.
"""
from pathlib import Path
import argparse
import copy
import json
import secrets
from PIL import Image
import draw_guard as renderer
from draw_guard import W, H, LOADOUTS, PALETTE_IDS, make_palette, palette_selection, render, render_indexed
from package_guard import exported_palette_schema


def generate_person(loadout, seed, output):
    seed=int(seed) & 0xffffffff
    loadouts=list(LOADOUTS) if loadout=='both' else [loadout]
    spec=json.loads((Path(__file__).resolve().parent/'animation_spec.json').read_text())
    directory=Path(output).resolve()/f'{"guard" if loadout=="both" else loadout}_{seed}'
    directory.mkdir(parents=True,exist_ok=True)
    (directory/'indexed').mkdir(exist_ok=True)
    palette=make_palette(seed)
    for selected in loadouts:
        guard=directory/'guards'/selected
        frames=guard/'frames'; strips=guard/'strips'
        frames.mkdir(parents=True,exist_ok=True)
        strips.mkdir(parents=True,exist_ok=True)
        atlas=Image.new('RGBA',tuple(spec['atlas']['size']))
        ids_atlas=Image.new('RGBA',atlas.size)
        for animation in spec['row_order']:
            settings=spec['animations'][animation]
            strip=Image.new('RGBA',(W*settings['frame_count'],H))
            for phase,frame_name in enumerate(settings['sequence']):
                frame=render(animation,phase,selected,seed)
                ids=render_indexed(animation,phase,selected)
                frame.save(frames/f'{frame_name}.png')
                position=(phase*W,settings['row']*H)
                atlas.paste(frame,position);ids_atlas.paste(ids,position)
                strip.paste(frame,(phase*W,0))
            strip.save(strips/f'{animation}.png')
        atlas.save(guard/f'guard_{selected}_sheet_76x231.png')
        ids_atlas.save(directory/'indexed'/f'{selected}_palette_ids_76x231.png')
        (guard/'palette.json').write_text(json.dumps({
            'loadout':selected,'seed':seed,'selection':palette_selection(seed),'colors':palette,
        },indent=2)+'\n')
        render('stand',0,selected,seed).resize((W*12,H*12),Image.Resampling.NEAREST).save(
            directory/f'{selected}_stand_preview.png')
    (directory/'palette_ids.json').write_text(json.dumps(PALETTE_IDS,indent=2)+'\n')
    (directory/'palette_schema.json').write_text(json.dumps(exported_palette_schema(renderer),indent=2)+'\n')
    spec=copy.deepcopy(spec)
    spec['loadouts']=loadouts
    spec['example_loadout_count']=len(loadouts)
    spec['native_frame_file_count']=len(spec['frames'])*len(loadouts)
    spec['person']={'seed':seed,'loadouts':loadouts,'colors_persist_across_all_poses_and_equipment':True}
    spec['palette_randomization']['example_loadout_seeds']={x:seed for x in loadouts}
    spec['palette_randomization']['selected_palette_files']={x:f'guards/{x}/palette.json' for x in loadouts}
    spec['asset_patterns'].pop('generator',None)
    (directory/'animation_spec.json').write_text(json.dumps(spec,indent=2)+'\n')
    (directory/'README.txt').write_text(
        f'VILLAGE GUARD\nSeed: {seed}\nEquipment: {", ".join(loadouts)}\n\n'
        'Body region: 15 x 21 pixels inside a 19 x 21 canvas.\n'
        'Atlas: 76 x 231; four columns and eleven rows; no spacing.\n'
        'Every pose and equipment set uses the same skin, hair and clothing colors.\n'
        'Use animation_spec.json for rectangles, timings, origin and attack cues.\n'
        'Indexed PNGs store palette IDs in the red channel; green/blue are zero.\n'
        'Alpha is either zero or 255. Use nearest-neighbor sampling.\n'
    )
    return directory


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--loadout',choices=(*LOADOUTS,'both'),default='both')
    parser.add_argument('--seed',type=lambda s:int(s,0),help='Integer seed; omit for a fresh random guard.')
    parser.add_argument('--count',type=int,default=1,help='People to make using consecutive stable seeds.')
    parser.add_argument('--out','--output',type=Path,default=Path('generated_guards'))
    args=parser.parse_args()
    if args.count<1:parser.error('--count must be at least 1')
    seed=secrets.randbits(32) if args.seed is None else args.seed & 0xffffffff
    for i in range(args.count):
        person_seed=(seed+i)&0xffffffff
        directory=generate_person(args.loadout,person_seed,args.out)
        print(json.dumps({'loadout':args.loadout,'seed':person_seed,'directory':str(directory)}))


if __name__=='__main__':main()
