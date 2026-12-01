# Wisp Forge: Generating the planet: structures and terrain

Notes for development sessions on this part of the game. The rules that apply everywhere are in
`CLAUDE.md` at the top of the repo; read it first.

## Structures
- Keep everything modular and procedural: structures are assembled from parts in buildings.gd (`_roof`
  with eaves and ridge, `_window` shapes, `_back_frame` timbering or stone courses, `_chimney`, `_porch`,
  wings, `_landings`, `_carve_inside` for rooms inside a solid mass like a pyramid). Style choices live in
  `_style()`; blueprints are sized with `_roof_h()` so roofs are never cut off.
- Chests: `_chest(bp, i, floor_row, sure)` keeps only CHEST_KEEP of the optional ones; `_place_chests` then
  moves each to a clear spot on the same floor (solid floor, open air around and above, nothing loose
  overhead, indoors if planned indoors) or drops it.
- Dungeons (`_dungeon`, DUNGEONS per planet): a gatehouse blueprint with a shaft down, and a separate
  blueprint of rooms in a grid of slots joined by a random spanning tree plus loops (corridors side by side,
  shafts with landings one above the other). Rooms get themes (`_dungeon_room`); the farthest is a reliquary
  walled in brick or obsidian. `_dungeon_reach` flood-fills from the shaft and stores the result in `bp.meta`
  for the tests.
- Dungeon walls, floors and shafts are `RUNESTONE` (warded stone, hardness 4: only the Core Siphon cuts it), so
  dungeons are explored through their halls; the gatehouse above ground is ordinary stone.
- Props (`scripts/props.gd`): furniture and town details grown procedurally as small pixel grids (chars index
  `Props.PALETTE`, emitted to GLSL as `DECOR_PAL`). buildings.gd stamps them into the BACKGROUND as material
  `DECOR` with the palette index in aux bits 16-23 (`bp.bgv`), so they never block movement; 't' pixels become
  real torches. `_furnish` fills rooms by role (`FURNISH` kits: home, shop, smithy, tavern, inn, tower, keep,
  hut, dwelling), `_dress_yard` adds signs (icon by role), hedges, lamps; `_town_square` fills gaps in villages
  (well, market stall, lamps, flowers). A prop only goes where every pixel lands on open space (`_prop_fits`).
  Digging leaves furniture alone; Shift + right-click (deconstruct) takes it as planks.

## Terrain
- Foundations: two courses of the building's stone, then the biome's own ground layers (`_ground_mats`); yards are
  made of the biome's soil too. `_weather_ground_line` (run by `_finish`) blends masonry at the ground line outside
  buildings: course ends crumble into earth, topsoil drifts over exposed tops (never at doors), and a ruin's
  buried part is half swallowed by the ground.
- Packed ground: gen.comp `settleSafe` generates powder that couldn't rest (over caves, on steep faces, around
  building sites, to a wobbling depth) as its packed solid (sand -> SANDSTONE). render.comp draws SANDSTONE without
  ST_BUILT as natural wavy strata and only built sandstone as dressed blocks; conjured solids are marked built.
- Below-ground masonry (dungeon runestone too) gets ragged, stepped outer edges (`_roughen_underground`, run by
  `_finish`), so shafts and buried halls don't meet the earth with ruler-straight lines. The added cells are written
  outright (anchored, not F_FILL: a fill only lands in open space, so it never showed against solid earth), and only
  ever outward into the blueprint's untouched (255) cells, so halls and shafts stay as built.
- Biome borders: gen.comp picks one of the two neighbouring biomes per cell with noise at three scales (lobes,
  fingers, single grains), so their layers interfinger instead of meeting at a seam. Undergrowth (grass, bushes,
  tufts) picks per COLUMN the same way (`floraType` in main), trees by their own trunk's biome; overlapping
  mushroom caps: the shorter one wins the cells (in front), not the nearer trunk (that split them down a line, each
  its own colour). render.comp: a cave's back wall bands (`wallColor`) have ragged edges, and the far tree line
  (near parallax hills) takes each tree's kind from the biome at that tree (user, 21 Nov: sharp transitions).
- Back walls (and furniture, which is stamped as back wall) rest on settled powder below them (`support.comp`),
  the way front blocks do: a table set on sand or soil stays.
- Biomes: at most 8 per planet (their parameters fill P.p[8..23]). Flora types are numbered in defs.gd; each
  has a tree function in gen.comp (oak, pine, cactus, willow, charred, palm, jungle, acacia, mushroom, mangrove,
  elder) plus undergrowth in `flora()`; plant materials get their look in render.comp's `plantColor`.
- Roots (`ROOT`, background only): gen.comp `treeRoots` draws a taproot and a few side roots under each tree
  (`rootWidth` per flora type), into the ground below the surface and into the air where a slope drops away
  under the trunk, so no tree shows a flat underside. Roots score lowest in `flora` (every other part of any
  tree wins a cell), aren't tree-flagged in the collision grid (build over them freely), and dig up as Wood.
- Mud (`MUD`, a liquid): a biome's liquid ground layer (marsh top, jungle subsoil) is only liquid in bogs
  (gen.comp `bogDepth`: hollows the ground rises around, or under standing water, never on building sites or
  over caves); everywhere else it is generated as grass over dirt, so ground never hides a pool you sink into.
  render.comp draws mud dark and glossy with a wet top sheen and bubbles. react.comp: loose (unanchored) dirt
  touching water turns to mud; unanchored mud in the open with no water near dries back to dirt.

## Terrain 2 (user, 26 Nov: "the top layer of a planet is a bit too thin. i want to really feel the ambiance of each biome, and i think we should make the cave shapes more realistic ... more height variation to the planets and just more detailed surfaces in general with more natural land shapes going deeper and higher"; chose "Only on new journeys")
- Per save: `Defs.TERRAIN_SET` (2) is the set a new journey gets; `Defs.terrain` is the one in play, saved as "tset"
  (old saves have none and keep 1, so their unvisited planets generate as before). gpu_world `build_surface` sends
  it as P.p[26].x; gen.comp's `TV2` and surface.comp branch on it. Set 1 stays exactly as it was.
- Height (surface.comp): a broad swell (fbm /420), the hills (fbm /120, x3.8 of the biome's relief, more for
  mountain biomes), ridged crests (1-|2n-1| at /70, centred on its mean 0.77 so ridges don't sink the ground),
  knolls (/24) and fine roughness (/7). Meadows and plateaus (`flt`, fbm /260) fade the knolls and roughness and
  soften the hills between rougher stretches, so level ground to build on is about as common as in terrain 1
  (/home/claude/tools/level_measure.py: without them a 40-wide spot within 3 rows was a fifth as common, and the
  tests' `_clear_stretch` found none). A bog's pond level and a lava lake's (surface.comp `swell`) rise and fall
  with the broad swell, so only the hills' own hollows fill: about as much of the marsh and jungle under water as
  terrain 1 (measured offline: marsh 19%, jungle 40%; a flat level drowned half of them). Seas stay flat.
- Bogs: on terrain 2 a hollow must be up to a cell deeper to be a bog (more on hilly ground: gen.comp
  `bogDepth`'s `amp`), so the jungle stays about as firm as before and the marsh keeps its bogs.
- Layers (gen.comp strata): the top layer is about 1.6x deeper, the subsoil 2.6x plus 6 with a wandering lower edge
  (fbm along the arc, +-7) and lobes of stone reaching into its lower part; on steep slopes both thin out
  (`steep` from the surface's slope), so cliffs show rock.
- Caves (`caves2`): tunnels on a domain-warped noise, varying in width, looping and branching, a second, finer set
  below 40 cells deep; caverns are wide and low (the radial axis stretched x1.8), kept below a lid that wobbles
  ~30 cells under the mean surface (so mountains stay solid, not hollow). `caveSpike`: stalactites hang from cavern
  ceilings and stalagmites rise from floors as tapering cones, one chance per 11 columns. Overall about as much
  rock is hollow as in terrain 1 (~25%, /home/claude/tools/cave_measure.py), in fewer, bigger shapes.
- Trees (all sets, gen.comp `trunkIn`, `limbIn`, `twigsIn`): oak, elder and jungle trunks taper toward the top,
  limbs taper toward their ends and end in twig forks, so big trees no longer end in square stubs (user, 26 Nov:
  "very large trees that look very square at the end of the branches ... the trunk and branches end too abruptly
  for how thick they are"). Trees already generated on a visited planet stay as they were saved.
- Previews: /home/claude/tools/terrain_preview.py (v1 against v2 per biome) and tree_preview.py, if present.

## Each kind of world's own biome (user, 26 Nov: "do other worlds have unique biomes and unique enemies?"; chose a set of seven, each with its own ground, plants, 2-3 creatures and a guardian, showing up mostly on its kind of world)
- `Defs.BIOMES`: basalt (Basalt Columns, volcanic), kelp (Kelp Isles, ocean), saltflats (Saltglass Flats, desert),
  mangrove (Sunken Mangroves, marsh), crystalfields (Crystal Fields, frozen), elder (Elder Canopy, wild), meadow
  (Flower Meadows, realm). Each kind's `pool` in `Defs.KINDS` weights its own one in (and the others rarely,
  0.5, anywhere); the sea rule covers kelp as well as ocean (kelp: off 34, amp 16, so sand bars stand above the sea
  and channels run deep enough for Marelle).
- World materials are full (64), so the new biomes reuse materials: their look is gen.comp flora 11-17 and
  render-only touches keyed by the column's flora. gen.comp `flora()`: 11 basalt column clusters (DEEPSTONE,
  OBSIDIAN caps), 12 palms on the bars and kelp strands in the water, 13 salt pillars and knee-high salt heaps
  (SANDSTONE), 14 `mangroveTree` (arched stilt roots, trunks may stand in up to 12 cells of water), 15 ice spires
  tipped with FROST, 16 `elderTree` (a flared trunk, a wide crown of overlapping masses) with ferns, 17 hedgerows
  (LEAF), dry-stone walls (MASONRY), flowers and a lone oak. Scenery stone is background with floraId 0, so
  support.comp leaves it standing. render.comp: meadow petals on hedge tops and in the grass, the salt flats'
  sand and pillars whitened and cracked, basalt fissures glowing, glints on the crystal fields' snow; the far tree
  line maps elder/mangrove to jungle trees and meadow to sparse oaks.
- Old saves keep their planets: `Defs.BIOME_SET` (2) is saved as "bset"; a save from before (or the
  `world_N.wfw` files beside one) fills `Defs.legacy_biomes`, and `make_planet_for` grows those planets from
  each kind's `pool_v1` (cache key "ws:i:v1"), so a planet already generated gets the same biomes (`_grown_planet`
  draws one randf per biome pick whatever the pool, so radius, name and the rest never move). New journeys clear it.
- Anything that looks up a biome's buildings, dungeons or styles goes through `Defs.base_biome(b)` (`BASE_BIOME`:
  basalt -> ashland, kelp -> ocean, saltflats -> desert, mangrove -> marsh, crystalfields -> tundra, elder ->
  forest, meadow -> forest).
- Test: `_test_newbiomes` (tests/exotic.gd, section "newbiomes"): an old planet keeps its biomes; then a planet
  with all seven (cache entry "0:7:v2" overridden), a picture of each (`saves/shots/newbiome_<b>.png`), plant
  and scenery counts, its creatures, and `_test_guardians` for the seven (a swimmer's altar on the seabed where
  the water is deepest).

## Ore is rarer (user, 25 Nov: "ore is much too abundant. it is very easy to find ore. i dont want it to be be super hard to find but currently it is everywhere")
- gen.comp `ORE_T` (0.025) raises every common ore's threshold (copper, coal, crystal, frost, ember, wisp): about
  half the veins. Under the test planet's start (600 x 300 cells): copper 1772 -> 934, coal 1629 -> 870, wisp ore
  149 -> 92, frost 58 -> 25, prism crystal 54 -> 18 (`_test_quest` prints it). Each kind's own ore is as it was.
  Only worlds made from now on: saved worlds keep their cells.


## Terrain 3 (27 Nov; user: "the ocean isnt nearly deep enough on the water world i went to. how do we make it really feel like a deep dark vast ocean. same thing with other worlds. they feel a bit shallow still i can dig away the entire surface very easily. Underground feels vast, but i want the biomes to feel vast as well. i also feel a lack of enemies digging underground, we need developed cave systel with underground foliage and creatures living there as well."; chose "New journeys only", "Abyssal", and all of "Deeper biome ground", "A cave layer per biome", "Wider biomes")
- `Defs.TERRAIN_SET` 3: new journeys only (a journey saved with "tset" 2 keeps terrain 2; 1 keeps 1). Everything of
  terrain 2 holds as well (gen.comp `TV2` is true on 3; `TV3` adds).
- Abyssal seas (surface.comp): an "ocean" biome gets flags 32 from gpu_world `build_surface` on terrain 3 (not
  on the exotic worlds: the deep ocean world's "ocean" biomes are its shallow shelves round its own abyss). Its
  columns keep the sandy shelf for `shelf` cells (120 +-45) out from each shore, dip 20 toward the lip, then drop off
  over 60-100 cells into the abyss: 500-800 cells of water (fbm /330), with trenches a few hundred cells across (a ridged fbm /420 to the
  6th power) up to 280 deeper. The deep ground under it follows (deepR = rs - 40). The floor's plants are the deep
  ocean world's (gen.comp flora 6 on terrain 3 takes flora 10's branch: kelp above 170 down, then glowing coral fans,
  tube worms and glowcaps). Deep in that water (150+ under the sea's top) main `_try_spawn` brings the abyss's own
  (lantern eels, abyss jellies, gulpers). Water darkens with depth as every sea does.
- Deeper ground (gen.comp `strata`): the top layer (sand, snow, ash, mud, mycelium) 3x + 2 deep, the subsoil 6x + 20
  (+-13): about 70-110 cells of the biome's own ground under most biomes (grass stays one cell; stone biomes stay
  stone). Below terrain 2's depth, sand has packed into sandstone (a tunnel through it doesn't pour a hundred cells
  of sand). The deep soil has its own boulders (fbm /8 > 0.74), gravel, and a little copper and coal (thresholds 0.85
  + ORE_T), so the first ore isn't a hundred cells down.
- Wider biomes (defs.gd `_grown_planet`): about two thirds as many biomes round a grown planet (never fewer than its
  must-haves and one), so each is half again as wide. The classic system's hand-made lists are unchanged. The
  planet cache key carries the terrain (`make_planet_for`).
- The cave layer per biome: under each biome's ground, in the stone, the rock takes its `ug`'s look (gen.comp
  `caveLayerRock`): Glowroot Caverns (ug 0) moss-grown stone (MOSSBLOCK) and root-soil pockets; Prism Hollows (1)
  banded sandstone; Frostvein Grottos (2) ice lenses and snow; Smoldering Vaults (3) magma rock and obsidian streaks.
  So every cave wall in it shows it. Its plants (`caveFlora`, background, keyed by the floor or roof they grow from):
  Glowroot: glowcap clusters, tall glowing stalks, moss and ferns on floors, roots and vines (some with a glowing
  bud) hanging from roofs; Prism: crystal clusters up and down; Frostvein: frost blooms, snow, icicles; Smoldering:
  ember vents, ash, glowing drips. Deeper than the stone, glowcaps now and then. The glowing ones are kept about as sparse as
  terrain 2's cave plants (whatever lights rock counts as seen and lifts the fog there: the fog check failed at 3x
  the density); the plain ones (moss, ferns, roots, sand, snow, ash, icicles) carry the look. Materials reused (no new world
  materials: they stay under 64).
- Creatures: see creatures.md (each cave layer's own, and more of them underground).
- Test: `_test_terrain3` (the "worlds" section): fewer biomes a planet over 20 seeds; a new game's planet made on
  terrain 3: the soil's depth at 12 columns, the cave layer's themed rock and plants (picture cave_layer.png); an
  ocean world made: its deepest water, the share past 300, a shelf (picture abyss.png).

## Terrain 4 (27 Nov; user: "there are some mountain areas that go up and down a bit too aggresively in the mountain areas. i wanted more height variation in the sense of higher mountains and lower valleys but over a bit larger distances than that, and also if we could make it so that trees dont grow on super steep slopes, maybe we could make different foliage for that. also i would like to see caves going into the sides of mountains. you might have to raise the upper atmosphere a bit too."; new worlds only)
- Per world, not per journey: on a journey of terrain 3, every world first made from now on is terrain 4
  (`Defs.terrain_of(i)`); the worlds that had a world file when the save was first loaded after this came in keep
  terrain 3 (`Defs.t3_worlds`, saved as "t3_worlds" with "t4set"; a new journey clears it). Exotic worlds keep the
  journey's. The planet dict carries "terrain" and "atmo"; gpu_world `build_surface` sends the planet's terrain in
  P[26].x (surface.comp and gen.comp's TV4 is > 3.5); `planet_key` includes it.
- Broad mountains (surface.comp): the height moves out of the short hills (n1b at /120, n2b at /24) into massifs
  ~900 across, ranges ~220 and broad ridgelines ~260; tall biomes about half again higher with deeper valleys, the
  low biomes as gentle as before. Rounded off (tanh) inside the surface shell: peaks top out near RS0 + 290.
- A higher sky: `Defs.ATMO` is per planet now (`set_geometry(rs, atmo)`, `Defs.atmo_of(pl)`; 496, or ATMO_HIGH 640 on
  terrain 4); main re-runs the geometry when a world's atmosphere differs as well as its radius; space.gd and
  map_view use the planet's. The upper cloud layer (inc/clouds.comp `cloudHigh`) sits 130 higher on terrain 4.
- Steep slopes (gen.comp `slopeAt`: the rise over 8 cells): no tree where it is over 0.75; scrub grows there instead
  (low mounds of leaf, each column of one standing on its own ground so none hangs loose, and tufts of leaf and dry
  grass), but in deserts, oceans and a few others.
- Caves into mountainsides (gen.comp `sideCave`, from `carvedAt`): per SIDE_SLOT (260) columns, 70% of slots look at
  five places for tall land (biome amp >= 26) whose side is steep (>= 0.45); the first opens a tunnel uphill into the
  hill, 9-16 tall, wandering and dipping a little, 90-180 long, ending in a chamber. Kept 40 from village sites.
- Test: `_test_terrain4` ("terrain4"; in the full run after terrain 3): the test planet made on terrain 3 and 4 from
  the same seed: its mountains' roughness at 12 columns and height span, the sky, trunks and scrub on the steepest
  columns, hollows under steep mountain ground (picture side_cave.png); then the doorway check (creatures.md).

## Places to discover and roots (27 Nov; see exploration.md)
- places.gd plans an archive, a sanctum and a fallen starship per 8192 columns on worlds made from now on (after
  everything else, its own RNG). gen.comp `rootlets` threads front ROOT cells under the small plants; gen.comp's
  mend mode (pc.a.w = 1) puts the made world back for mending.gd. docs/exploration.md.

## Drawn foliage (29 Nov; user: "can we do some foliage for the first areas too maybe we can do them in batches with animations", then "Both" to real cells that sway plus a few animated sprite plants, and "lets starty with the starting areas and then work our ways deeper")
- The user draws plants (batch 1: the starting forest, flora type 1); `scripts/foliage.gd` holds them: `PLANTS` (each
  "set", "weight", "rows" from the top, the bottom row on the ground, and "pal" its letters' colours) and `SETS` (flora
  type -> set and density). All their colours share one palette (`palette()`, at most 63). `Foliage.glsl()` (in
  `Defs.glsl_prefix`) gives every shader FOL_PAL, FOL_DIM, FOL_PX (four palette indices a word), FOL_SET_* and FOL_ITEM.
  Batch 1 (29 Nov, the user's "forest_foliage_batch_1", art/references/foliage, converted by
  art/work/foliage/build_batch1.py with the weights there): 17 still plants (grasses, ferns, bushes, wildflowers,
  mushrooms "still", a stump and a fallen log "still" + "wood") and 3 animated ones (Daybloom, Dandelion, Glow
  Bellflower), 15 colours.
  Batch 2 (29 Nov, the user's "thornvine_mirecap_foliage" from the spec they asked for, "ok can you write a spec for
  batch 2", then "just give me the description of all the sprites you need"; art/references/foliage/thornvine_mirecap,
  converted by art/work/foliage/build_batch2.py): the undergrowth of the two biomes either side of the start, Thornvine
  Jungle (set "jungle", flora 7, density 0.75) and Mirecap Grove (set "grove", flora 9, density 0.6), 12 still plants
  and 3 animated ones each, 16 new colours (31 in all). New in this batch: the "near" (Snapjaw, Shyleaf), "rain"
  (Rainlily) and "night" (Moonbloom) triggers (the user's `spore_puff` drawing is the Puffcap, 30 Nov, so it doesn't share the Spore Puff creature's name: "Ok yea make the plant puffcap") (`ANIM_KINDS`, FOL_FLAG bits 3-5) and "glow", a plant's colours that shine
  in the dark (Teal Tendrils, Lantern Cap, Moonbloom: FOL_GLOW_S for still plants, FOL_GLOW_A per animated one; see
  rendering.md). A piece of an animated plant that no frame joins to the rest (the Puffcap's highest spores, flying in
  its burst frame) is bridged to the nearest joined pixel by a line of cells no frame draws (`_rooted`, 30 Nov; user:
  "Is there a way to fix the missing spore pixels?"), so it has cells to be drawn in and still nothing hangs loose.
- A "wood" plant's cells are FOLIWOOD (85: drawn wood, falls as TIMBER, collected as Wood); "still" ones keep height
  0, so they never sway. An animated plant's cells are FOLIANIM (86) wherever any of its four frames has a pixel (the
  fifth frame in FOL_PX), each keeping where in its picture it is: x (bits 16-19), mirrored (20), spent (21), y from
  the top (22-25), which animated plant (26-29, FOL_ANIM). render.comp `folAnimPx` draws the frame of the moment;
  plants.comp marks a dandelion spent (bit 21) once the mage is within 3.5 cells of its root (worked out from the cell's
  place in the picture, so the whole plant turns at once). Every animated plant's frames together are one connected
  piece, so it stands (a puffcap is marked spent the same way).
- gen.comp `flora()`: for a flora type with a set, its undergrowth (in place of the old bushes and tufts) is the drawn
  plants, one or none per 6-cell slot (`FOL_SLOT`, density `FOL_SET_DENS`, picked by weight, `folSlot`), jittered,
  mirrored at random, every column of the picture on that column's own ground (it follows a slope; nothing hangs
  loose). The cells are FOLIAGE (Defs, 84: background only, so above 64 is fine) with the plant id's 16 bits holding
  the colour (0-5), the height above the plant's foot (6-9, up to 15) and which plant (10-13), 0xC000 a bush's. So in
  the background layer: bits 16-21 colour, 22-25 height, 26-29 plant, 30-31 = 3. `rootlets()` threads a root 1-4 cells
  down under each plant. The Worldsong's regrowth runs `flora()`, so a healed patch regrows the drawn plants.
- plants.comp `plantId`: for FOLIAGE and FOLIWOOD only bits 26-31 name the plant (| 0x10000, apart from every other id;
  FOLIANIM | 0x20000), so a plant's cells hold each other up whatever their colours; knitting only gives a drawn cell
  another drawn plant's name, keeping its colour and height, and never touches an animated plant's cells. plants.comp
  now has the params buffer (gpu_world `sets["plants"]`, binding 1) for the mage's place. Burning, falling (LITTER) and digging (collected as Leaves, `collectAs`) are leaves'.
- GEN_VERSION 39 (29 Nov, with batch 1; user: "im not worried about save files alot is going to keep changing"): every
  world made before regenerates with the drawn plants; 40 with batch 2, the same way; 41 for the bridged spores (30 Nov). Test: `_test_foliage` ("foliage", tests/world.gd).

## Drawn trees (30 Nov; user: "can we use this for the foliage?" with the "Modular_Biome_Flora_1" kit, then "yes i agree to gen-version bump, i would like to start implementing this type of trees")
- The kit (art/references/flora: 18 species, each a set of parts, trunk bases, limbs, crowns, whorls, pads, roots, with
  sockets where each joins the last) is read as data by art/work/flora/build_trees.py (the kit's own scripts are not run):
  its placement rule (layout.js: a seeded pick per socket, mirroring down a limb, "behind" parts first), its join
  softening (`join_inks`), only what joins the root pixel kept. 6 variants a species (108), every pixel a colour of one
  palette (189, `TreeArt.PAL`) and what it is: the trunk's colours (the base parts') wood, roots (any root part, or the
  trunk, below the ground row) roots, a saguaro's and a prickly pear's body cactus, the spruce's snow snow, the rest
  leaves (flowers too); a root part above the ground is wood (mangrove stilts). game/scripts/tree_art.gd holds them
  deflated (`data()`), UP 101 / DOWN 41 / SIDE 65 their reach, `glsl()` the palette (TREE_PAL) and species numbers (TS_*).
- gpu_world `tree_buf` (binding 13 of gen): gen.comp `flora` reaches 6 slots each way now (TREE_SIDE), and per tree
  `drawnSpecies(flora type, snowy, hash)`: forest (oak, silver birch, sugar maple), mountain (windswept pine, golden larch,
  mountain birch, spruce; on snowy ground spruce and birch), desert (saguaro, prickly pear, Joshua tree, ocotillo; the odd
  palm still code-grown), marsh (willow, bald cypress), jungle (kapok), savanna (acacia, hawthorn, prickly pear),
  mangroves (red mangrove), meadow (cottonwood, hawthorn). Fewer of them (forest 0.3 of a slot, was 0.62) as they're two
  or three times as broad. Charred trees, palms, giant mushrooms and elder giants are still code-grown (the kit has none).
  The tree's picture stands with its root pixel at the trunk's foot (row 0 the last above the ground), mirrored by a hash;
  building sites keep 0.6 of its reach clear.
- Cells: background WOOD, LEAF, ROOT, CACTUS or SNOW as before (they dig, burn, fall and are collected as those), the id
  0xA000 | colour << 5 | (slot % 31) + 1 (bits 16-31; the colour is bits 21-28 of the cell). So bit 29 (0x2000 of the
  id) now marks a drawn colour: bushes' ids are % 8000 (were % 16000), a lair tree's % 0x1FFF (stamp.comp). plants.comp
  `drawnTree`/`plantId`: only bits 16-20 and the top three name the tree, and knitting gives a drawn tree's cell only
  another drawn tree's name, keeping its colour. render.comp `plantColor` draws it in TREE_PAL (coal once burnt).
  chunks.gd `_pkey` the same for a felled tree; its crown landing keeps each cell's colour (0xE000 | colour, a fallen
  plant held by any part, as bushes); other fallen crowns are 0xC000 | 13 bits now (were 0xF000).
- GEN_VERSION 43. Test "trees" (`_test_trees`, moved out of `run`: every biome's trees stand as you come near; a forest
  tree cut falls whole, has roots, lies where it fell; `_tkey` reads a drawn tree's id without its colour). Not yet: the
  kit's wind (its crowns' nine poses; the cells hold still for now) and its falling leaves (user: "the particles are a
  little much though i dont want tons of them, especially the prickly pear", "the ones with flowers can have a few flower
  particles rarely").

## Structures a fifth bigger (30 Nov; user: "i think we need to increase the size of buildings a little bit with the increased sprite sizes from originally", then "ok yea, also the same thing with the tunels that go down and the underground dungeons/structures" and "i think the doors can stay the same size")
- buildings.gd: `STOREY` 48 (was 40), `GAP` 17 (14), `YARD` 14 (12); `DOOR` stays 28. Inside, torches 29 above the floor
  (24), windows set `(STOREY - 40) / 2` higher (`_window`), the timber frame's beam at half a storey and its braces
  9/20 of one, stone courses 13 up. Cottages 55-74 wide (46-62), their wings 29-36; village houses 53-70 with gaps
  17-48 (a square from 24); a grown house 53-67; towers 38-46 (32-38); castles: towers 38, curtains 17, courts 34-48,
  keep 91-115; temples half 55-70 with a sanctum 39 wide and 53 high; stilt huts 38-50 on stilts 12-19 high.
- Underground: mines' shafts 24 wide (20), 72-156 deep, drifts 48-96 long and 48 high (40), props every 19; catacombs'
  shrine 43, stairwell 84-144 deep, corridors 48 high (40) and 72-132 long, burial rooms 65 wide and 60 high, niches
  every 21; the sealed vault 72 x 53 (60 x 44); dungeons' slots 134 x 103 (112 x 86), rooms 79-116 wide and 65-87
  tall, shafts 26 wide (22), corridors 48 high (40), the gatehouse 48 wide, the halls 96-156 under the ground; places.gd's
  Wisp Archive 148 x 76 with its gallery at 38 (its storeys were shorter than the mage), the Sealed Sanctum 54 high.
  Scaffold landings stay 22 apart (a jump). Lairs and the exotic worlds' halls (the Eye, sun wells, the Drowned
  Choir's temple) are as they were.
- main `build_rise` 48 (a staircase you build is a storey high; zoom keys step a storey). The structures you build
  (build.gd) take `Buildings.STOREY`, so they're taller too. GEN_VERSION 44.

## Kit 2: every flora type's trees are the user's (30 Nov; "Modular_Biome_Flora_2": 37 species, undergrowth for 12 biomes, better particles)
- build_trees.py reads kit 2 (art/references/flora now holds it, with its `undergrowth/` and `particles/` for later): 222
  variants, 372 colours, so a cell's colour is 9 bits: the id is 0xA000 | colour << 4 | (slot % 15) + 1 (15 names: trees
  15 slots, 210 cells, apart can't overlap); plants.comp, render.comp, chunks.gd `_pkey`, tests `_tkey` mask 0xE00F.
  Pixels are colour | what << 9 (6 a mushroom's stalk, STALK; 7 its cap or shelf, CAP); each variant's word 3 is its
  crown's mean column (+ 32768), kept for later. UP 129, SIDE 73: the loop reaches 7 slots, trees are grown up to
  TREE_UP + 2 over the ground and roots TREE_DOWN + 2 under it (they stopped at 115 and 18).
- `drawnSpecies` now: charred (5) snag, ember-veined; shore (6) and kelp isles (12) coconut palm, and under their water
  giant kelp (`twet`: a trunk under water grows kelp, density 0.35); jungle kapok, strangler fig, vine-draped canopy;
  savanna adds the baobab; grove (9) Mirecap tower, shelf-fungus column, glowing stalk; basalt (11) scrub tree; salt
  flats (13) salt-crusted tree, saltbush; mangroves red and black; crystal fields (15) crystal spires, frost-glass tree;
  elder (16) elder giant, mossy understorey; meadow adds the blossom tree; a desert's odd palm is the coconut palm.
- A drawn tree keeps its whole reach (+ 4) clear of a building's plot (was 0.6 of it).
- Knitting (plants.comp): a drawn tree's piece held only a long way round (support 30+) joins a drawn neighbour that holds
  it 12 better. Two palms' leaning trunks overlapped in a desert grove; the one whose trunk went to the other kept its
  crown by a 57-cell path, and it fell as you came near (found with the trees test's map of the lost cells: the test now
  says which materials were lost, `_plants_by`).

## Caves near the surface (30 Nov; user: "i see some weird cave voids that dont look very natural becauve they have very flat end points, and come right up to the surface without making a hole. i dont think small cave structures should come that close to the surface, and should not end with very pointy or squared off ends")
- gen.comp `carvedAt`: tunnels fade from 12 under the ground over 10 cells (they ran full width to 2 under it in the old
  "entrance" patches, `entr`, under a crust, and thinned to needles from 6), and every fade is a square root (a rounded
  cap about a tunnel's width long, not a long S-shaped taper to a point): `ks` by depth, `kt` by a site's distance.
- Side caves (terrain 4): near a building site they narrow to a rounded end (`sideCave(..., fade)`, from 24 to 50 columns
  off a site) instead of stopping in a straight wall at 40; a mouth is taken only 30+ from a site (the first steep spot
  in a slot could be by a site, and the slot's cave was lost). Test "terrain4" now counts hollows 2-9 under steep mountain
  ground away from sites (only a side cave's mouth is that shallow now): 5 against terrain 3's 0.

## Kit 2's undergrowth (30 Nov; the user's "Modular_Biome_Flora_2", its `undergrowth/`: 12 biomes, each ten still plants and two animated; user of kit 1: "can we use this for the foliage?", of kit 2's particles: "the particles on this flora set look much better")
- art/work/flora/build_undergrowth.py writes game/scripts/undergrowth.gd: 142 plants (the bog's split lily pads and
  frogbit raft float on water: left for plants on water), one palette of 137 colours, each plant's pixels, how it plays,
  and each biome's set. The pixels and palette are a buffer (gpu_world `ug_buf`, binding 14, for gen, render and light:
  shaders/inc/ugart.comp `ugPx`, `ugCol`, `ugGlows`); only the small tables (UG_DIM, UG_OFF, UG_FLAG, UG_ANIM, the sets)
  are in the GLSL prefix (`Undergrowth.glsl()`).
- Sets by flora type: desert (3) Sunscar Dunes, marsh (4) Murkfen Bog, mountain and tundra (2, the same type) Greyspire
  Peaks off the snow and Rimefrost Steppe on it (the biome's top is snow), ashland and the Cloud Sea (5) Cinderwaste,
  savanna (8), basalt and slag (11) Basalt Columns, salt flats (13), mangroves (14), crystal fields (15), elder (16),
  meadow (17). Densities 0.35 (dunes, salt) to 0.75 (meadow) a 9-cell slot (`UG_SLOT`, reach 2: the widest is 31); an
  animated plant has under half a still's weight, and the termite mound, nurse log, blackened stump, crab burrow and
  smoking vent are rarer.
- gen.comp `flora()`: where the column's flora type has a set, its undergrowth is these (in place of the old bushes and
  tufts), each plant taking its set from the biome at its own middle (`ugSetAt`), so one over a border stays whole; as
  the drawn foliage, every column of the picture on its own ground, mirrored at random; `rootlets()` threads a root
  under each one's root column (not under stone).
- Four new background materials, so worlds made before keep reading their old cells (no new GEN_VERSION: their
  undergrowth is the old until the Worldsong regrows it): FOLIAGE2 87 (leaves), FOLIWOOD2 88 (logs, stumps, driftwood,
  roots: Timber), FOLISTONE2 89 (crystal clusters, salt crust and knuckles, living stones, scoria, a termite mound:
  Gravel), FOLIANIM2 90. A still's cell: colour bits 16-25, height above the foot 26-29 (0 for what holds still: wood,
  stone, cacti, fungi), its slot's name 30-31; an animated one's: x 16-20 and y 21-25 in its picture (mirrored already),
  which animated plant 26-30, mirrored 31. Those top bits aren't a plant id, so whatever reads bit 31 or bits 30-31 as
  one skips them (common.comp `ugM`): plants.comp `plantId` (0x100000 | the slot's name; 0x200000 | the animated
  plant), its tree test, knitting (they're never knit), its trimming and crumbling (they crumble: nothing lifts them),
  grid.comp (no felling, not a tree to build over), chunks.gd `_pkey` and `_loose_bg`, tests `_tkey`.
- render.comp: a FOLIAGE2 cell's colour from the palette, swaying as the drawn foliage (`folSways`, `folShift` reads its
  height); FOLIANIM2 draws the moment's frame (inc/foliage.comp `ugAnimPx`): the kit's "reversible" flowers (crocus,
  poppy, edelweiss, pitcher, anemone, torch aloe, brine pink) open with the daylight, its loops go round and its
  ping-pongs play 1 2 3 4 3 2, at the kit's timings (the mean, in ticks), each plant on its own beat. Glow: the bright
  colours only cinderwaste's embers (banked buds, ember shrub, smoking vent, scoria rosette, sulfur cups), the heat
  calyx and the singing quartz use shine (light.comp too).
- Test "undergrowth" (`_test_undergrowth`): each biome of the test planet with a set has its own plants in its own
  colours, standing; a picture of each (saves/shots/undergrowth_<biome>.png).
