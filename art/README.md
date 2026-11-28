# Wisp Forge art

Started 28 Nov 2026, with the art pass after the mage's new look. The user: "i do want to eventually redraw all
the art. even if its alot of work i am commited to finishing this project to be a polished game".

## How art is made now

- **Scale stays as it is.** One pixel of art is one cell of the world. The mage is 16 x 24 ("i dont think its size
  thats the problem its using every pixel strategically"). Big things are drawn big: a boss can be 96 tall.
- **Bosses and other complex creatures** go through Codixel (`tools/codixel/pixel.js`, MIT, from
  github.com/mankidev/codixel): the user's reference picture is cut out, turned into pixels, touched up by hand
  where details are lost, given bones, animated and outlined. Every step is shown to the user first. Nothing
  goes into the game until the user approves its preview.
- **Wild creatures, villagers, buildings and props** are still grown from parts by code (boss_art.gd,
  folk_art.gd, buildings.gd...), with the same shading rules: five hue-shifted tones, dither only where tones
  meet, outlines in a deep shade of what they wrap.

## Folders

- `references/<subject>/`: the user's pictures, numbered in the order they came.
- `work/<subject>/`: the scripts that make it (Codixel steps, hand fixes, bones, animations) and the
  approved pixels.
- `review/<subject>/`: previews for the user (GIFs and frame sheets). On the laptop they're in
  `C:\Wisp Forge\art\review`, so they can be opened in Aseprite.

## What there is to make

Status: **done**, **in progress**, **to do** (code-grown means it's drawn by code, and its look comes from that
code).

### Characters
| Art | How it's made | Status |
|---|---|---|
| The mage (14 frames, staff, eye glow) | hand-placed pixels, tools/art/mage9.py | done 28 Nov |
| Villagers | code-grown (folk_art.gd) | to do |
| Outpost folk, pirates, aliens | code-grown | to do |

### Bosses
| Art | How it's made | Status |
|---|---|---|
| Brambelthorn (forest guardian, was Bramblehorn) | Codixel from the user's pictures | in progress: pixels and hand fixes done; bones, walk and moves next |
| 16 other biome guardians (jungle, marsh, tundra, mountain, savanna, desert, grove, ashland, ocean, basalt, kelp, saltflats, mangrove, crystalfields, elder, meadow) | code-grown now; Codixel when the user has pictures | to do |
| Vulkhar, the Ember Golem (the main villain, temperate worlds' heart) | hand sprite now | to do |
| 10 other heart bosses (ocean, desert, marsh, frozen, wild, realm, abyss, giant, star, void) | code-grown now | to do |
| Crypt wardens | code-grown from the guardians' plans | to do |

### Foes
| Art | How it's made | Status |
|---|---|---|
| Slime, bat, imp, skeleton, archer, mimic | hand sprites | to do |
| 64 wild creatures | code-grown (boss_art.gd) | shading pass done 28 Nov |
| Void life (eels, jellies, mantas) | code-grown | to do |

### The world
| Art | How it's made | Status |
|---|---|---|
| Chests, props, furniture, workshops | code-grown / hand sprites | to do |
| Story panels (4) | code-drawn (story_art.gd) | the camp panel done 28 Nov |
| Title screen, icons, UI | code-drawn | to do |
| Terrain, trees, plants, sky | shaders and code | to do |
| Ships, stations, wrecks | code-grown | to do |

## Brambelthorn

- References: four pictures (the first, a front view, side views, side views with a clearer hand).
- Pixels: 88 x 96, from the side view facing right (the game mirrors it for left).
- Hand fixes:
  - **Antlers:** put back from the picture.
  - **The leaf between his legs:** pointed, with a midrib and veins.
  - **The rose:** its lower petals brought to points.
  - **The clawed hand:** redrawn after the user's picture.
- Outline: the user's choice is still to come (none, outline only, or rim light and outline).
- Moves, as the user wants them:
  - **Charge:** a lumbering stampede.
  - **Erupt:** thorny roots bursting up under you.
  - **Slam:** a rose-fist smash.
  - **Roar:** his heart flares as he roars.
  - **Rose cannon:** shoots from the rose fist. The user asked "can he shoot his cannon as well".
  - **Petal storm** and **thorn spit:** proposed.
