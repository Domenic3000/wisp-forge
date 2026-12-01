# Wisp Forge art

Started 28 Nov 2026, with the art pass after the mage's new look. The user: "i do want to eventually redraw all
the art. even if its alot of work i am commited to finishing this project to be a polished game".

## How art is made now

- **Scale stays as it is.** One pixel of art is one cell of the world. The mage was 16 x 24 till 30 Nov, 32 x 32 frames now ("i dont think its size
  thats the problem its using every pixel strategically"). Big things are drawn big: a boss can be 96 tall.
- **Bosses and other complex creatures** go through Codixel (`tools/codixel/pixel.js`, MIT, from
  github.com/mankidev/codixel): the user's reference picture is cut out, turned into pixels, touched up by hand
  where details are lost, given bones, animated and outlined. Every step is shown to the user first. Nothing
  goes into the game until the user approves its preview.
- **Wild creatures, villagers, buildings and props** are still grown from parts by code (boss_art.gd,
  folk_art.gd, buildings.gd...), with the same shading rules: five hue-shifted tones, dither only where tones
  meet, outlines in a deep shade of what they wrap.

## The creature pipeline (agreed 28 Nov, to build)

- The user, 28 Nov, after a pure 3D test ("the 3d one looks worse") and seeing a sprite sheet: "yes i like that" to
  this plan:
  - **The drawn look on a skeleton that knows depth.** Parts are drawn by the drawing code the user approved on
    Brambelthorn (braids, thorns, bands, sap, hand-placed faces and hands, the rose), placed by a skeleton whose
    joints have depth; the parts are drawn back to front, so a creature's far side is always behind it, walking
    either way, with nothing swapped by hand. Front, side and back views of faces, hands and the rose are
    hand-placed pieces chosen by the way it faces.
  - **Drawn inside the game**, ported to GDScript: the game draws each creature's frames once when a world
    loads and keeps them (its own sprite sheets, fresh for each world and seed), so creatures can vary by seed
    and aim at any angle. The JavaScript version (`art/work/`) stays for designing and previews.
  - **Body plans** (two-legged, four-legged, bird, serpent, toad, blob) with walk, idle, hit, death and turning
    made once; a creature is a body plan, its parts and its palette.
  - **What moves to it:** every boss, guardian and warden (Vulkhar too), the 64 wild creatures, and the six small
    foes (slime, bat, imp, skeleton, archer, mimic). **What stays:** the mage (his frames and his own
    rig), and terrain, sky, buildings, ships, story panels and UI (their own systems).
  - **Order:** the pipeline with Brambelthorn as its first creature, coming out unchanged; then into the game with
    his moves, arena and anti-cheese; then the other bosses one at a time with the user's review; then the wild
    creatures in batches by body plan.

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
| The mage (42 frames, staff, eye glow) | the user's own 32 x 32 sheets, cloak drawn in, back and front layers with the staff between (`art/work/mage/build_mage32.py`; before, the hooded reference shrunk to 24 tall, `mage10.py`) | done 30 Nov |
| Villagers | the user's own family (townsfolk, farmer, shopkeeper, smith, trader, outpost folk; 19 poses each), coloured per person from the user's palette families (`art/work/villagers/build_villagers.py`, `folk_sprites.gd`) | done 28 Nov, guards too (spear or sword) |
| Outpost folk, pirates, aliens | code-grown | to do |

### Bosses
| Art | How it's made | Status |
|---|---|---|
| Brambelthorn (forest guardian, was Bramblehorn) | the user's own sheets, 88 x 92, normal and enraged (28 frames each: idle, walk, wind-up, charge, root burst, slam, roar, rose cannon, petal storm, thorn spit, recover, asleep) and his rose bolt, thorn dart and petal, kept as drawn (`art/work/bosses/brambelthorn/build_brambelthorn.py`); the code-drawn version (`art/work/brambelthorn/treant2.js`) set aside | done 30 Nov |
| Ssirra (jungle guardian) | the user's own whole-body 80 x 40 sheet (idle 2, slither 4, wind-up, strike 2, spit 2, recover, asleep): no segments now (`build_guardian_sheet.py`) | done 30 Nov |
| The Dune Wyrm (desert guardian) | the user's own whole-body sheets: 64 x 72 rising out of the sand (emerging 2, reared 2, spraying 2, sinking 2, recover, asleep) and 96 x 32 dug out, thrashing 2 | done 30 Nov |
| Sunmane (savanna guardian) | the user's own 72 x 48 sheet (idle 2, walk 4, wind-up, charge 4, slam 2, roar 2, recover, asleep), kept as drawn (`art/work/bosses/build_guardian_sheet.py`) | done 30 Nov |
| The Mycelord (grove guardian) | the user's own 56 x 72 sheet (idle 2, walk 4, spore cloud 2, ground burst 2, spit 2, recover, asleep), kept as drawn (`build_guardian_sheet.py`) | done 30 Nov |
| Skarn (mountain guardian) | the user's own 72 x 48 sheet (fly 4, glide 2, wind-up 2, dive 2, gust 2, rock drop, perched 2, asleep), kept as drawn (`build_guardian_sheet.py`) | done 30 Nov |
| Rimefang (tundra guardian) | the user's own 72 x 44 sheet (idle 2, walk 4, wind-up, charge 4, howl 2, spit, roar, recover, asleep), kept as drawn (`art/work/bosses/rimefang/build_rimefang.py`) | done 30 Nov |
| The Bog Mother (marsh guardian) | the user's own 64 x 48 sheet (idle 2, hop 3, slam 2, spit 2, summon 2, recover, asleep), kept as drawn (`art/work/bosses/bog_mother/build_bog_mother.py`) | done 30 Nov |
| Kragmor (ashland guardian) | the user's own 72 x 48 sheet (idle 2, walk 4, wind-up, charge 4, erupt 2, spit 2, fire rain 2, recover, asleep) and its 8 x 6 fire bolt (two flickers), kept as drawn (`build_guardian_sheet.py`; references in `art/references/bosses/kragmor/`) | done 30 Nov |
| 8 other biome guardians (Thalassor, Marelle, Basalthor, Brinemaw, the Rootmother, Prismara, Old Mossjaw, Queen Bombyla) and their 5 summoned creatures (Reef Eel, Kelp Serpent, Salt Hopper, Mire Croc, Bumblewing) | the user's own sheets ("Guardian_Sheets"; Thalassor's surge 16 x 8), kept as drawn (`build_guardian_sheet.py`, `build_minions.py`; references in `art/references/bosses/guardians2/`) | done 30 Nov |
| Vulkhar, the Ember Golem (the main villain, temperate worlds' heart) | the user's own two sheets, normal and enraged, 26 frames each (`art/work/vulkhar/build_vulkhar.py`) | done 28 Nov |
| 10 other heart bosses (ocean, desert, marsh, frozen, wild, realm, abyss, giant, star, void) | code-grown now | to do |
| Foes' shots and the wisp | the user's own (venom, mud, ice, rock, sand, spore; the Sentinel's spear in palette slots; the wisp, 4 frames): `art/work/fx_build.py` | done 30 Nov |
| Crypt wardens | the user's Fallen Keepers (Knight, Sentinel, Seer; 48 x 48 palette slots, four crypts, the biome's accent): `art/work/wardens/build_keepers.py` -> keeper_sprites.gd | done 30 Nov |

### Foes
| Art | How it's made | Status |
|---|---|---|
| Slime | redrawn 30 Nov in the row-per-state layout (idle 2, crouch, hop 2, landing, wind-up 2, asleep 2), kept as drawn (`art/work/foes/dungeon/build_dungeon.py`); first the user's six frames on their template's motion (`art/work/foes/slime2`, 28 Nov) | done 30 Nov |
| Bat | redrawn 30 Nov in the birds' rows (fly 4, wind-up 2, dive 2, hanging awake 2, hanging asleep 2), kept as drawn (`art/work/foes/dungeon/build_dungeon.py`); first 2 wingbeats and a hanging frame (`art/work/foes/bat2`, 28 Nov) | done 30 Nov |
| Skeleton swordsman | redrawn 30 Nov (idle 2, walk 4, wind-up 2, slash 2, recover), kept as drawn, cropped round its feet (`art/work/foes/dungeon/build_dungeon.py`); first sheet `art/work/foes/skel2` (28 Nov) | done 30 Nov |
| Skeleton archer and its arrow | redrawn 30 Nov (idle 2, walk 4, draw 3, shot, recover), kept as drawn, cropped round its feet (`art/work/foes/dungeon/build_dungeon.py`); the arrow and first sheet `art/work/foes/arch2` (28 Nov) | done 30 Nov |
| Thornback Boar | the user's own 22 x 17 sheet (idle 2, walk 4, charge 6, sleep 2, graze 4), kept as drawn (`art/work/foes/boar/build_boar.py`) | done 28 Nov |
| Trees, kits 1 and 2 (every flora type) | the user's own "Modular_Biome_Flora_1" and "_2": 37 species grown from the kit's parts, 6 variants each, 372 colours (`art/work/flora/build_trees.py`, `game/scripts/tree_art.gd`; docs/generation.md "Drawn trees", "Kit 2") | done 30 Nov |
| Undergrowth, kit 2 (12 biomes) | the user's own: 120 still plants and 24 animated, 137 colours, `art/references/flora/undergrowth`, as cells (`art/work/flora/build_undergrowth.py`, `game/scripts/undergrowth.gd`; docs/generation.md "Kit 2's undergrowth"); the bog's lily pads and frogbit wait for plants on water | done 30 Nov |
| Foliage, batch 2 (Thornvine Jungle, Mirecap Grove) | the user's own: 24 still plants and 6 animated (Snapjaw, Shyleaf, Rainlily, Puffcap, Lantern Cap, Moonbloom), 16 new colours, `art/references/foliage/thornvine_mirecap`, as cells (`art/work/foliage/build_batch2.py`; docs/generation.md "Drawn foliage") | done 29 Nov |
| Foliage, batch 1 (the starting forest) | the user's own: 17 still plants and 3 animated (Daybloom, Dandelion, Glow Bellflower), 15 colours, `art/references/foliage`, as cells (`game/scripts/foliage.gd`; docs/generation.md "Drawn foliage") | done 29 Nov |
| Magma Hound (the deepest caves) | the user's own 28 x 20 sheet (the Frost Wolf's rows and a spit), kept as drawn (`art/work/foes/magma_hound/build_magma_hound.py`) | done 30 Nov |
| Rime Crawler, Rime Bat, Cinder Slug, Ash Beetle (Frostvein Grottos, Smoldering Vaults) | the user's own sheets (crawler 26 x 11 in the Cave Crawler's rows; bat 18 x 12 in the Shard Bat's, hanging from the roof; slug 16 x 10: idle, crawl, wind-up, spit, recover, asleep; beetle 24 x 13 in the Rock Ram's rows with its slam), kept as drawn (`art/work/foes/frost_smolder/build_frost_smolder.py`) | done 30 Nov |
| Prism Beetle, Shard Bat, Glow Worm (caves) | the user's own sheets (beetle 22 x 13 in the Cave Crawler's rows; bat 18 x 12 in the birds' rows, its perched row hanging from the roof; glow worm 10 x 12 drawn hanging from the roof: dangling, roof crawl, wind-up, spit, recover, curled), kept as drawn (`art/work/foes/prism_deep/build_prism_deep.py`) | done 30 Nov |
| Dust Hyena, Desert Jackal, Vulture, Sand Viper, Dune Skink (savanna, desert) | the user's own sheets (hyena 26 x 16 and jackal 20 x 13 in the Frost Wolf's rows, vulture 26 x 18 in the Crag Hawk's with its glide, sand viper 22 x 12: idle, sidewind, half buried, breach, recover, asleep; skink 12 x 6 in the hare's rows, its grazing row basking), kept as drawn (`art/work/foes/savanna_desert/build_savanna_desert.py`) | done 30 Nov |
| Mire Leech | the user's own 14 x 10 sheet (idle 2, crawl 4, swim 4, wind-up 2, lunge 2: stretched then latched, recover, asleep), kept as drawn; a crawler on ground and water that lunges, as the Vine Viper (`art/work/foes/leech/build_leech.py`) | done 30 Nov |
| Spore Puff, Mycelite (Mirecap Grove) | the user's own sheets (Spore Puff 12 x 12: idle 2, walk 4, wind-up 2, burst 2, recover, asleep 2; Mycelite 10 x 12 in the frogs' rows, its croak a silent cap puff), kept as drawn (`art/work/foes/mirecap/build_mirecap.py`) | done 30 Nov |
| Rock Ram | the user's own 26 x 20 sheet (idle 2, walk 4, graze 2, wind-up 2, charge 4, slam 2: rearing then the crash, recover, rest 2), kept as drawn (`art/work/foes/ram/build_ram.py`) | done 29 Nov |
| Crag Hawk | the user's own 20 x 15 sheet (the Greenwing's rows, and two glide frames it soars on while circling, one wingbeat every 3 s), kept as drawn (`art/work/foes/hawk/build_hawk.py`) | done 29 Nov |
| Snow Owl | the user's own 20 x 15 sheet (the Greenwing's rows: fly 4, wind-up 2, dive 2, perched 2, asleep 2), kept as drawn (`art/work/foes/owl/build_owl.py`) | done 29 Nov |
| Frost Wolf | the user's own 29 x 16 sheet (the Cave Crawler's rows: idle 2, trot 4, wind-up, gallop 4, recover, sleep), kept as drawn (`art/work/foes/wolf/build_wolf.py`) | done 29 Nov |
| Rootcrawler | the user's own 22 x 8 sheet (idle 2, crawl 4, wind-up, drop, bite, recover, sleep), kept as drawn, flipped on a roof (`art/work/foes/rootcrawler/build_rootcrawler.py`) | done 29 Nov |
| Glowcap Moth | the user's own 21 x 16 sheet (the Greenwing's rows: fly 4, wind-up 2, dive 2, perched 2, asleep 2), kept as drawn (`art/work/foes/moth/build_moth.py`) | done 29 Nov |
| Moss Lurker | the user's own 25 x 14 sheet (the Cave Crawler's rows and a leap for its slam), kept as drawn (`art/work/foes/lurker/build_lurker.py`) | done 29 Nov |
| Reed Frog, Ember Frog, Bog Toad, Stone Toad | the user's own sheets (frogs 8 x 7, toads 12 x 12: idle 2, croak 2, crouch, hop 2, mouth open, asleep), kept as drawn (`art/work/foes/frogs/build_frogs.py`) | done 29 Nov |
| Cave Crawler | the user's own 30 x 11 sheet (idle 2, walk 4, wind-up, charge 4, recover, sleep), kept as drawn (`art/work/foes/crawler/build_crawler.py`) | done 29 Nov |
| Glade Deer | the user's own 24 x 29 sheet (idle 2, walk 4, run 4, graze 2, alert, rest 2), kept as drawn (`art/work/foes/deer/build_deer.py`) | done 29 Nov |
| Meadow Hare, Snow Hare | the user's own 16 x 12 sheet (idle 2, hop 4, graze 2, alert, rest 2); the Snow Hare is the same frames in its colours (`art/work/foes/hare/build_hare.py`) | done 29 Nov |
| Vine Viper | the user's own 24 x 16 sheet (idle 2, crawl 4, wind-up 2, lunge, spit, sleep, recover, swallow), kept as drawn (`art/work/foes/viper/build_viper.py`) | done 28 Nov |
| Greenwing | the user's own 18 x 13 sheet (fly 4, wind-up 2, dive 2, perched 2, asleep 2), kept as drawn (`art/work/foes/greenwing/build_greenwing.py`) | done 28 Nov |
| Mimic | the user's own pixel sheet, kept as drawn (`art/work/foes/chest2/build_chest.py`) | done 28 Nov |
| Imp | the user's own: flap 4, cast 6 (+ wings folded), blink out 3, kept as drawn (`art/work/foes/imp/build_imp.py`) | done 28 Nov |
| Chest | the user's own 12 x 9 chest and its 5-frame opening (`art/work/foes/chest2/build_chest.py`) | done 28 Nov |
| 64 wild creatures | code-grown (boss_art.gd) | shading pass done 28 Nov |
| Void life (eels, jellies, mantas) | code-grown | to do |

### The world
| Art | How it's made | Status |
|---|---|---|
| Chests, props, furniture, workshops | code-grown / hand sprites | to do |
| Story panels (4) | code-drawn (story_art.gd) | the camp panel done 28 Nov |
| Title screen | the user's own pack (720 x 180 panorama layers, 17 title poses of the mage, the wordmark): `art/work/title/build_title.py` -> title_art.gd, drawn by title_scene.gd | done 30 Nov |
| Icons, UI | code-drawn | to do |
| Terrain, trees, plants, sky | shaders and code | to do |
| Ships, stations, wrecks | code-grown | to do |

## Brambelthorn

- References: four pictures (the first, a front view, side views, side views with a clearer hand).
- Two versions were made (28 Nov): the picture version (88 x 96 pixels from the side view, `9_d_96.png` in the
  scratch work) and the code version, drawn by `art/work/brambelthorn/treant2.js` on Codixel's shapes with bones,
  so every pose is drawn fresh. The user refined the code version ("ok it looks pretty good", then "thats decent"),
  so that is the one going into the game.
- The code version, as the user shaped it on 28 Nov:
  - **Head:** a carved wooden mask (wide brow, two slanted glowing eyes, a sharp chin) on a thick braided neck with
    a moss collar ("his head looks a little detached from his body", "he has a weird nose").
  - **Antlers:** one curving out to the left and up, the other right and up, with tines ("make the horns look more
    like antlers").
  - **Left hand:** the clawed hand of the first 96-pixel picture ("can we go back to this hand", `pichand.json`),
    hanging at his side when he stands, and turned with the arm like RotSprite (scale2x 8x, then sampled turned;
    "the new hand doesnt rotate with his arm"). A fist and a gripping claw were tried and turned down.
  - **Rose fist:** curled petals round a hot core; a big glowing bolt for the cannon ("his bullet ... is a bit small").
  - **Thorns:** hooked, rooted, crimson to a pale point ("the thorns look a little basic").
  - Outline: rim light toward the light, then a coloured outline from his own bark (selout).
- Moves:
  - **Charge:** a lumbering stampede.
  - **Erupt:** braided thorny roots bursting up under you.
  - **Slam:** a leap and a rose-fist smash.
  - **Roar:** his heart flares, rings and falling leaves.
  - **Rose cannon:** the charged bolt from the rose fist ("can he shoot his cannon as well").
  - **Petal storm:** the rose raised and spun, then flung into a whirlwind of petals sweeping along the ground.
  - **Thorn spit:** the head drawn back, then a fan of thorn darts spat from the mask's mouth, arcing down and
    sticking in the ground.
- Turning: `side` in the pose (0 facing you as he fights, 1 sideways; user, 28 Nov: "can he tor sideways
  somehow?"): shoulders and hips close up, the legs hang straight, the face in profile. He turns to walk and turns
  back to fight (`brambelthorn_turning.png`).
- Walk, turned sideways: both legs swing round the line straight down, passing each other, the swinging foot
  lifted; the far leg (his right) goes behind ("his right leg shoud go behind not in front"); each arm swings
  against its own leg; the rose hangs pointing down.
- His sides (user, 28 Nov: "basically everything on the right side of the character goes to the back when walking
  right and front when walking left"): his right side is the rose arm, the leg in front and the antler sweeping
  right as he faces you. Walking right (`roseFar`) his right side is drawn behind and darker, his left in front;
  walking left he is drawn the other way round and mirrored. Turned sideways the clawed hand is mirrored across the
  arm so its thumb points the way he walks ("when he walks right the thumb should point right"); while he turns
  it turns over with him, narrowing to an edge at half turned and opening out mirrored, never a sudden flip ("the
  sprite flips are a little off when he turns"); with the claw arm near it hangs a little forward, clear of his body
  Walking left the back of the rose is toward you: the ridged backs of its petals, five green sepals from the
  middle, light leaking between the petals at the rim ("when branbelthorn is walking left you see the back of the
  flower") (`brambelthorn_walk_both_ways.png`).
  (`moves2.js`, `brambelthorn_code_moves2.gif`, `brambelthorn_walk_strip.png`).
- Previews: `art/review/brambelthorn/` (`brambelthorn_code_attacks.gif`, `brambelthorn_hand_turning.png`).

## The slime (28 Nov)
The user's pictures didn't shrink well when they were detailed paintings ("none of them look right"), and
frames made by pushing rows of a small sprite about tore it where they cut ("they look fine the problem is
animating them after that"). The slime that went in came from three of the user's pictures:
- **The motion** from a template sheet (`art/references/foes/slime/sheet.png`, "lets try recreating the slime
  using this template"; "yes that template motion looks good"): 8 frames squashing as it lands, 8 stretching as
  it jumps. Each frame's width and height at game size (the rest pose 18 x 10) is all that's taken from it.
- **The look** from the user's six frames (`six_frames.png`, "can we make it look like this"), read back square
  for square (`read6.py`). Each frame's outline is the user's frame closest in shape (the rest, tall or flat one)
  sized to the template's frame; the rest frame's colours (dark face patch, shine, rim bubbles, drip foot) are
  laid over it row for row; the eyes go back in at their own shape so stretching never warps them. Its own dark
  edge is left off: the game draws the outline.
- In the game (`overlay.gd` `_slime_frame`): `slime_j1..3` springing up, `j4..7` round at the top and falling,
  `slime_s1..7` squashing and wobbling back after it lands (`ground_n`, frames since landing), `s1/s2` as it winds
  up a leap, and a slow wobble at rest. The old size-squash is now only the mimic's.

## The bat (28 Nov)
The user's own pixel art at its true size ("here is a bat."): wings up (`bat1`), wings down (`bat2`) and
hanging asleep (`bat_hang`, which was `bat1` turned upside down). Kept pixel for pixel with its own dark outline:
its sprites carry `"own_outline": true`, so `Defs.sprite_texture` leaves off the outline it draws round other
sprites (it would have doubled the edge and swallowed the wings' thin fingers).

## The skeleton swordsman (28 Nov)
The user's own sheet ("skeleton sword guy"), 40 x 36 cells: idle (2), walk (4) and attack (3), drawn once facing
left and once facing right. Only the right-facing frames go in; facing left they're mirrored like every other
foe (user: "maybe we just use mirrored for consistency purposes"). Every frame's canvas is centred on the feet,
not the sword (the game centres a sprite on its body), and every frame says where its feet are (`"gap"`, read by
`overlay.gd`): lined up by its lowest pixel, the follow-through, whose sword tip hangs below the feet, hopped up
3 pixels ("a bounce at the end that im not sure we should keep"). `_skeleton_frame`: sword raised for the
windup (16 frames), swung out for the strike (12, the only frames its blade can hurt: `FoeAI.blade_hits`, 12
cells past its front, about where the drawn sword's tip is), down for the first 12 of its recovery, a 4-frame
walk, a slow 2-frame idle. Own outline kept, as the bat's.

## The skeleton archer and its arrow (28 Nov)
The user's own sheet ("here is a skeleton archer just use the right facing frame, and here is an arrow"), rows of
40 x 32 cells: idle (2), walk (4), drawing the bow with the arrow nocked (3) and just after the shot (1). The
right-facing frames go in, mirrored to face left, centred on the feet like the swordsman's. `_archer_frame`:
`archer_d1..3` through the 38-frame windup, `archer_shot` for 12 frames after the arrow flies, the walk and the
idle. The arrow (14 x 3, bone shaft, red fletching, grey head) is the `arrow` sprite the projectile is drawn
with, turned along its flight, its head at the arrow's point, with the faint spectral green wake behind it.

## The chest and the mimic (28 Nov)
The user's own pixel art ("chest and mimic"), after a bigger chest picture (20 x 16, 23 tall open) that would
have meant a bigger chest box and every world built again: this chest is 12 x 9, the box's own size. Its lid lifts
over the first 16 frames after it's opened (`chest`, `chest_o1..3`, `chest_open`, on a 12 x 12 canvas so the lid
has room). The mimic sheet's 15 x 12 cells: sat shut and now and then peeking its teeth, teeth bared through the
lunge's windup, mouth wide and tongue out in the air, a chomp on its ordinary hops (`_mimic_frame`); its canvas
is centred on its body with room for the tongue in front. The old squash-by-size for its windup is gone. Both keep
their own outlines.

## The mage's edge (28 Nov)
His frames carried his reference's own near-black edge, and the outline the game draws round sprites doubled it
("a few extra black pixels around the edge where there is more than one black pixel on the edge").
`art/work/mage/peel_edge.py` takes the near-black pixels on his outer edge out of the frames (twice, for the few
it uncovers), so the game's outline stands exactly where his edge was, one pixel thick. (Leaving the outline
off beside dark pixels, the first try, broke his hat tip and cloak: they hide their own outline wherever his
body's outline is meant to be; user: "the flopping of the cap and the hat looks broken now".) The cloak's corner
lost its last row and sits a column further in, so at rest only one column of it shows past his back (the user
marked the column behind his back foot). Sprites with their own outline (chest, mimic, bat, skeletons) drop a
pixel so it reaches into the ground as the others' does ("i dont see an outline on the new chest that goes one
pixel into the ground like the rest of the sprites").

## Rim light on his moving parts (28 Nov)
The user drew him standing over the preview's first frame ("i was trying to show you the games physics engine
should have that rim lighting. i drew a yellow circle around the floppy cap bit and a blue line where the cape
started"). In `mage_rig.gd`, not in his frames: the hat tip's pixels with nothing of it behind them are lit; each
row of cloak out past him has its furthest pixel lit; under his back arm the cloak is drawn over his outline, lit,
and his robe's back edge takes its light below that (`_cape_over`, drawn with what's in front); cloak pixels hidden
behind him are dropped, so they leave no stray outline. The staff's foot hangs straight under his fist and is drawn
in front of him, with its outline against his robe (also from the drawing). Three small shading touches of the
drawing (two dark pixels beside the staff, one beside the lit cloak edge) aren't in yet.

## The mage back as he was (28 Nov)
The cloak's rim light, then no cloak and the user's redraw of him without it, came out wrong in play; the user, with
a picture of him from the first Aseprite export: "ok can we go back to the mage looking like this please". His
frames, his cloak's corner and mage_rig.gd are as at commit cb122bb; the Aseprite files are made again from that.
## The Thornback Boar (28 Nov)
The user's own sheet ("here is the thornback boar"): 22 x 17 frames, right-facing, its own outline, read from the
native strip (`art/references/foes/boar_strip.png`; the labelled sheet beside it). The first creature drawn from
hand frames instead of the frames grown for it (overlay `HAND_DRAWN`, `_boar_frame`; boss_art.gd still grows them,
the beast tests use them): braced (`boar_c1`) through its charge's wind-up, driving and gathering (`boar_c2..5`, 4
game frames each) while it runs at you, settling (`boar_c6`) for 16 frames after; the 4-frame walk; breathing
(`boar`, `boar_breathe`) standing and sniffing. The user's second sheet (`boar_strip2.png`, the same frames plus two rows) added lying asleep, breathing (`boar_s1`, `s2`: asleep, resting or sheltering) and rooting with its head down (`boar_g1..4`, 8 game frames each: grazing or drinking); growling at you it braces (`boar_c1`). Its body box
stays 13 x 9; the picture hangs from its feet like every sprite.

## The imp (28 Nov)
The user's own three GIFs (imp_flap, imp_cast, imp_blink_out in `art/references/foes/imp/`, 16 screen pixels a
pixel), cropped together to 16 x 15 so every frame keeps its place, its own outline, `"gap": 0` so they line up as
drawn. overlay `_imp_frame`: the flap, 5 game frames a picture; the cast through the 26-frame wind-up (imp_c1..4, a
quarter each), thrown for 5 frames after the shot and following through for 10 (c5, c6); a blink plays its blink-out
where it was (flash, fireball, ember, 4 frames each: `_imp_blink_out`, from `Enemy.blink_from` / `blink_f` set in
foe_ai `blink`) and the same backwards where it appears. The wings-folded frame (`imp_rest`) is in but unused. Test:
the "imp" section (`_test_imp`, picture imp.png).

## Vulkhar (28 Nov)
The user's own two sheets (`art/references/vulkhar/`, normal and enraged, 40 x 42 a frame, own outline): asleep 2,
waking 4, idle 2, walk 4, leap 3, throw 2, smash 2, summon 2, death 5. Sprites "golem" (idle 1) and golem_s/k/i/m/l/t/
p/c/d, the enraged sheet "golemr" the same; all `"gap": 0` so they keep their places. overlay `_golem_frame`: the
enraged sheet below 40% health; asleep breathing; waking (main `GOLEM_WAKE`, 48 frames: he rises and roars before he
moves, `Enemy.woke_f`); a fist raised then a punch as he smashes a wall (`smash_f`); arms up as he calls imps
(`call_f`); his fire held back through the last 18 frames before he throws and the throw for 14 after (`shot_f`; the
throw keeps its old time, the wind-up only shows it coming); crouched for the last 14 frames before a leap, in the
air, landing hard for 14 (`slam_f`); walking, standing. Beaten, he crumbles where he fell in the normal sheet's death
frames, the cracks cooling, and the heap lies there 15 s then fades (main `golem_fall`, `_draw_golem_fall`). Test:
the "vulkhar" section (`_test_vulkhar`, pictures vulkhar_wake.png, vulkhar.png, vulkhar_fall.png).

## The Greenwing, and hand-drawn birds (28 Nov)
The user's own sheet (`art/references/foes/greenwing/`): 18 x 13 frames, its own outline. Any bird drawn the same way
goes in with one line (overlay `HAND_BIRDS`, `HAND_DRAWN`): `_bird_frame` shows asleep (2, slow), diving at you (2),
the wind-up (wings raised, then tipping over, half each), perched in a tree or standing on the ground (2, slow), else
the four wingbeats (as fast as the grown birds flapped).

## The user's animation specs (28 Nov)
With Vulkhar and the Greenwing the user sent packages (`animation_spec.json` and a README, kept beside each sheet in
`art/references/`): each frame's time, the order, which frame a roar, a throw or a landing falls on. The game now plays
them at those times (60 frames a second): Vulkhar asleep 1100/900 ms, waking 180/180/300/200 (`GOLEM_WAKE` 52 frames,
his roar and the shake on the third, roaring frame), idle 420 each, the crouch 220, the landing 180, the throw's
wind-up 260 and release 180, the punch 220, the summons 320/250, the crumbling 140/180/180/220 then the heap; the
Greenwing flying 100 a frame, the wind-up 220/160 as shares of the game's, the dive 100, perched 800, asleep 1100.
Walking stays tied to how fast he moves (his steps keep to the ground); the throw and the leap keep the game's own
timing, their wind-ups only show them coming.

## The Rock Ram (29 Nov)
The user's own package (`art/references/foes/ram`, from "rock_ram_26x20_assets.zip"): 26 x 20, eight rows, every frame
standing on the bottom row. overlay `_charger_frame` with the Cave Crawler's set and what the ram adds, each only used
where the frames exist: a second wind-up frame from halfway (`_wu2`), its slam (a leap, boss_ai "slam"): rearing while
it rises (`_sl1`), the crash coming down and for 10 ticks after landing (`_sl2`), then the recover frame to 25; grazing
(`pose` "graze", `_g1`/`_g2` at 12 ticks); a second rest frame (`_s2`, 50 ticks each). Test: "crawler" (with the
crawler, the lurker and the wolf; checks the slam, both wind-up frames and grazing; picture ram.png).

## The Crag Hawk (29 Nov)
The user's own package (`art/references/foes/hawk`, from "crag_hawk_20x15_assets.zip"): 20 x 15, the Greenwing's
five rows, its own timings (fly 6 ticks, dive 4, perched 40, asleep 50; the second wind-up frame from halfway). Its
first flying frame is drawn as a broad soaring glide, so while it circles or soars (`doing` "circle"/"soar") overlay
`_bird_frame` shows the user's two glide frames (crag_hawk_glide_40x15.png, sent the same day: `craghawk_g1`/`_g2`,
taking turns every 30 ticks) and gives one wingbeat every 180 ticks (`BIRD_TICKS` "glide", "g"). The birds test runs
it with the others and checks both glide frames show (picture birds.png).

## The Snow Owl (29 Nov)
The user's package (`art/references/foes/owl/`, 80 x 75: 20 x 15 frames, right-facing, its own outline; the second
perched frame turns its head to you), every frame "gap": 0. overlay `_bird_frame` with its own timings (`BIRD_TICKS`,
from its spec: flying 6 ticks a frame, the dive 6, perched 40, asleep 50; the wind-up's second frame from halfway).
Test: "birds" (with the Greenwing and the moth; a night bird, it's kept on the wing there by day).

## The Frost Wolf (29 Nov)
The user's package (`art/references/foes/wolf/`, 116 x 96: 29 x 16 frames, right-facing, its own outline; the third
gallop frame in the air), every frame "gap": 0. overlay `_charger_frame` as the Cave Crawler (`HAND_CHARGERS`), its
charge the four gallop frames. Test: "crawler" (with the crawler and the lurker).

## The Rootcrawler (29 Nov)
The user's package (`art/references/foes/rootcrawler/`, 88 x 56: 22 x 8 frames, right-facing, legs down, its own
outline; asleep with its glow dimmed), every frame "gap": 0. A redesign with its art: a cave centipede on the roof that
drops on you, not a serpent in the air (docs/creatures.md "Ceiling crawlers"). overlay `_rootcrawler_frame`: asleep,
its sleep; winding up, curled with its fangs open; falling, the drop; 6 ticks from a bite, the bite; then 15 of
recovery; climbing (by time) or crawling (by distance), the crawl; still, idle 30 ticks a frame. While it clings to a
roof `_sprite(..., vflip)` draws it upside down, its feet to the roof (and `_note_hit` its hit area the same way).
Test: "rootcrawler".

## The Glowcap Moth (29 Nov)
The user's package (`art/references/foes/moth/`, 84 x 80: 21 x 16 frames, right-facing, its own outline; asleep with its
glow dimmed), the Greenwing's rows, every frame "gap": 0. overlay `_bird_frame` with its own timings (`BIRD_TICKS`, from
its spec: flying 5 ticks a frame, the dive 6, perched 30, asleep 50; the wind-up's second frame from halfway). Test:
"birds" (with the Greenwing).

## The Moss Lurker (29 Nov)
The user's package (`art/references/foes/lurker/`, 100 x 98: 25 x 14 frames, right-facing, its own outline): the Cave
Crawler's rows with a leap appended (row 6), every frame "gap": 0. overlay `_charger_frame` as the crawler, with the leap
(`mosslurker_l`) through its slam and whenever it's off the ground; its charge the four charge frames. Test: "crawler"
(with the crawler; it's provoked for the test, as it only fights when you've stayed in its ground).

## The frogs and toads (29 Nov)
The user's four sheets (`art/references/foes/frogs/`: the Reed Frog and Ember Frog 8 x 7, the Bog Toad and Stone Toad
12 x 12, right-facing, their own outline; two columns by six rows), every frame "gap": 0. overlay `_hopper_frame`
(`HAND_HOPPERS`; any hopper drawn the same way): asleep, flat, eyes shut; the tongue out (main draws the tongue itself
from the mouth), winding up a tongue lash or a spit, or the first 10 ticks after a spit, mouth open; winding up a slam,
crouched; in the air or swimming, the hop rising or falling; crouching to hop or squashed landing, crouched; croaking,
the throat in and out with ecology.gd's croak (14 ticks a puff); else sitting, the throat pulsing, 30 ticks a frame.
Test: "frogs".

## The Cave Crawler (29 Nov)
The user's package (`art/references/foes/crawler/`, 120 x 66: 30 x 11 frames, right-facing, its own outline; the
sleeping frame's eyes dimmed). Every frame "gap": 0. overlay `_charger_frame` (for any walker that charges, drawn the
same way: `HAND_CHARGERS`), timings from its spec in ticks: asleep or resting, its sleep; through the wind-up (or
growling at you), coiled; charging, four frames 4 ticks each; 15 ticks of recovery after; walking, four by distance;
still, idle 30 ticks a frame. Its charge is the game's own (boss_ai "charge", v 3.4). Test: "crawler".

## The Glade Deer (29 Nov)
The user's sheet (`art/references/foes/deer/`, 96 x 174: 24 x 29 frames, right-facing, its own outline), every frame
"gap": 0 (the third run frame is drawn in the air). It goes through overlay `_grazer_frame` with the hares; having a
walk (`deer_w1..4`), it walks when it ambles and runs (`deer_h1..4`) when it flees or goes faster than its speed.
Test: "hare" (with the hares; a deer is shy, so the check keeps it calm while it looks at the grazing and the walk).
(29 Nov, user: "theres one fram when the tail goes up where the tail is a litte mesed up") the second idle frame's raised
tail floated apart from the rump with a stray pixel behind it; `build_deer.py` gives it the first frame's rump with the
tail standing straight up out of it (`FIX_I2`; the fixed sheet is `deer_sheet_96x174_fixed.png`).

## The Meadow Hare and the Snow Hare (29 Nov)
The user's sheet (`art/references/foes/hare/`, 64 x 60: 16 x 12 frames, right-facing, its own outline; five colours).
`build_hare.py` names the five colours by what they are (outline, markings, fur, belly, eye) so the Snow Hare is the same
frames in defs.gd's snowhare colours. Every frame is "gap": 0 (the cell's bottom row is the ground; the third hop frame
is drawn in the air). overlay `_grazer_frame`: resting or asleep, tucked in, 50 ticks a frame; startled and not yet up to
speed, or sniffing round, the alert frame (up on its haunches); moving, the four-frame bound by distance (quicker as it
flees); grazing, nibbling, 12; else sitting, its nose twitching, 30. Test: "hare" (tests/creatures.gd `_test_hare`).

## The Vine Viper (28 Nov)
The user's sheet (`art/references/foes/viper/`, 24 x 16, right-facing, its own outline; timings in ticks in its spec).
It's a ground crawler now (defs.gd: `go` "walk", 10 x 4 body, its idle wander / coil / rest), not the old serpent of 16
one-pixel segments slithering through the air. Its moves: "lunge" (boss_ai: a low leap, `LUNGE_H` 5 cells high, aimed
just past you from within 64 cells on its own level, no faster than its `v` 3.6, biting once on touching; it lands
into a 10-tick recovery) and "spit" (one venom glob). overlay `_viper_frame`: asleep or resting, coiled; the wind-up
in two halves (drawn back, reared); the lunge held through the leap; after a spit, the spit frame 10 ticks then the
recovery; after a lunge, the recovery 10; for 30 ticks after it catches a frog (ecology.gd sets `eat_t` 360), the bulge;
crawling, four frames by distance; still, the two idle frames 20 ticks each. Test: "viper" (tests/creatures.gd
`_test_viper`).

## The villagers (28 Nov; 23 x 24 since 30 Nov)
**At 23 x 24 (30 Nov).** With the doors at 28 and the mage's redesign at about 25 tall, the user: "do you tnink the
villagers, and door ways are a little short now?", then "give me the new table for the villagers", and sent both
families redrawn at 23 x 24 (the standing figure 23 tall, soles on the bottom row, the same 19 poses, palette slots
and schema; `art/references/villagers/23x24/`, `art/references/guards/23x24/`). `build_villagers24.py` writes
folk_sprites.gd from them; the guards' attack is the user's own now (31 wide, the weapon reaching out on the right;
padded 8 on the left so it's centred on the same feet, 39 wide), not guard_draw.py's. A villager's body stays 17 tall
(towns.gd `_add`; at 20, two folk put on one spot never stepped apart); the picture stands on its feet. The 19 x 21 sets and their notes below are kept for history.

The user's own family (`art/references/villagers/`: six roles, 19 x 21 frames, the same 19 poses each, palette-ID
atlases and a palette schema). `build_villagers.py` writes `game/scripts/folk_sprites.gd` (each pose as rows of
palette slots) and the palette families; folk_art.gd `frames` draws a person in their own colours from their seed
(`palette_for`: the user's xorshift32 choice, checked against their six samples), so everyone keeps their look.
Which role's art: ordinary folk townsfolk (a third of them farmers, by seed), keepers by trade (shop and inn the
shopkeeper, smithy the smith, tavern the trader), outposts' and stations' folk the outpost folk (`ROLE_ART`); guards
the user's guard (below). The sleeping frame lies down already: overlay `_lying(..., flat)` lays it on
the blanket as drawn, turned the way the head lies. Times from the user's spec: talking 180/220 ms, waving 220,
a blink 100, standing twice then breathing, 650 ms each; walking and fleeing keep to their steps, the smith's
hammer to the sparks.

**The user's second packages (28 Nov).** The first packages' bodies read as turned away (user: "on all the villagers
their torso looks backwards. it looks like ther front arm is on the right when they are walking to the right"); the user
fixed the art themselves ("here i fixedf the art"): a true side profile, shoulders and hips overlapping, the near arm
across the side. `build_villagers.py` reads their new palette-ID atlases as drawn.

## The guard (28 Nov)
The user's guard (`art/references/guards/`: the villager family with a metal cap, two loadouts, spear and shield or
sword and shield, the 19 everyday poses plus a four-frame attack). The everyday poses are as drawn; the attack is
redone (user, 28 Nov: "the gaurd attacks need improvement. he looks like he swings the wrong end of the spear", and
with the fixed art "if you could fix the attacks for this one same way"): the user's thrust swung the spear round a hand
held behind the body, so the shaft swept out behind him. `art/work/villagers/guard_draw.py` ports the user's guard
drawing (read, not run; `build_villagers.py --check` confirms it draws their attack frames exactly with the fix off) and
draws the attack: a step back with the spear drawn back level, tip first; a lunge driving it straight out through the
hand; held; back upright. The sword is raised behind the head, cut down in front, followed through low and brought
back up. Attack frames are 27 wide (`WIDE` 4 spare columns each side, the feet where they were) so the weapon reaches
out of the 19. folk_sprites.gd "guard_spear" and "guard_sword";
folk_art `art_role` gives a guard one by its seed (`(fseed >> 3) % 2`), coloured from the seed like anyone else. The
attack's times (160/90/90/150 ms) are towns.gd `SWING_HIT` 10 and `SWING_END` 29 ticks: the swing starts in reach,
the blow lands on the thrust (frame 2), and overlay `_folk_frame` shows "attack0".."attack3" by `swing_t`.

## The derelict pack (30 Nov)
The user's `Derelict_Spaceships_1.zip` (`art/references/derelict/`): five aliens and a zero-gravity mage. 
`art/work/derelict/build_derelict_art.py` makes alien_art.gd (the aliens' sheets, frames, pivots) and the mage's
zero-g sprites and anchors. Only the looks went in ("without changing the cells or how the game behaves"):
docs/space-places.md and docs/player.md say how. The pack's power fixtures and parallax are not used yet.
