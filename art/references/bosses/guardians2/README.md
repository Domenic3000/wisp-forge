# Wisp Forge guardian sheets

Use `sprites.json` with paths relative to the pack root. Each sheet has four adjacent columns, one action per row, and transparent unused cells. Each creature also has transparent individual frames, compact action strips and an indexed sheet with transparent palette slot 0.

The creature origin is the bottom-centre edge of every cell. For swimmers and fliers it is a common registration point across movement. Surge rotates about its centre. Timing values in milliseconds are adjustable preview defaults. The game controls movement, summoning, rain and ground effects.

## Projectile release pixels

Coordinates use the release cell’s top-left pixel as (0, 0). On a horizontal flip, use `frame_width - 1 - x`. For integer world placement with an unflipped sprite, add `emitter_pixel - origin` to the actor origin. The viewer’s crosshair can show the recorded point.

| Guardian | Row | Column (zero-based) | Pixel | Shot |
| --- | --- | ---: | --- | --- |
| Thalassor | spit | 1 | (91, 16) | surge |
| Marelle | spit | 1 | (87, 19) | Surge, venom when enraged |
| Basalthor | spit | 1 | (69, 24) | rock |
| Brinemaw | spit | 1 | (62, 21) | sand ball |
| The Rootmother | spit | 1 | (44, 24) | mud ball |
| Prismara | spit | 1 | (63, 30) | ice shard |
| Queen Bombyla | spore_spit | 1 | (64, 31) | spore |

## Preview and source

Open `viewer.html` offline to step through each row, toggle the release marker and compare the native and enlarged frame. `overview.png` and `guardians.gif` show the eight guardians at a common pixel scale. The marker and backgrounds are preview overlays.

To regenerate the PNGs, metadata and previews with Pillow installed, run `python source/build.py path/to/output`.
