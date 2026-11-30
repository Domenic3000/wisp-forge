# Wisp Forge: Wild life, creatures, foe AI and pathfinding

Notes for development sessions on this part of the game. The rules that apply everywhere are in
`CLAUDE.md` at the top of the repo; read it first.

## Wild life (scripts/ecology.gd; user, 21 Nov: "make the worlds more realistic, like the enemies fit into the world")
- Every wild creature's life outside a fight. boss_ai.gd's `tick` calls `Ecology.tick` first for a creature (not a
  guardian): HUNT (0: it's after you, boss_ai's moves as before), DONE (1: ecology moved it), WANDER (2: boss_ai's
  `_wander`). Data per `Defs.CREATURES` entry: "temper" (predator: hunts you on sight; territorial: `warn_t` faces you
  and growls (pose "wind") within `TERR` + its width, charges after `WARN` frames; neutral: only once `provoked`; prey:
  never fights, runs from you and its hunters, a herd runs together), "eats" (creature ids it hunts: `_find_prey`,
  `_chase` at `CHASE` x speed (prey runs at `FLEE` x), `_bite`, `slay` leaves a carcass in `main.eco_carcasses` drawn
  on its back by overlay `_draw_carcasses`; it eats there, `eat_t`; a predator busy with prey ignores you past 50
  cells unless provoked), "scavenge" (vultures circle a carcass, then land and eat), "active" (day/night/any: out of
  its hours it goes to its `den` (spawn point; birds a perch) and sleeps, `asleep`, pose "sleep", "z"s; wakes to you
  within 30, a spell, digging (`brushes`) or a blast), "idle" (weights over wander, graze, sniff, rest, drink
  (`find_water`), sit, croak (sfx "croak"), flick (a frog's tongue at a fly), hop, perch (`find_perch`: a tree's
  crown, collision grid bg 3), circle, soar, coil, lurk, roost (`find_ceiling`), bask, follow (pack/herd `leader`,
  set in `_try_spawn`); `_idle_of` has defaults per plan), "habitat" (water: `habitat_ok` needs water within ~240
  columns by the surface table; soft: burrowers; trees; ceiling), "fireproof".
- Reacting to the world: `_sense` every `SENSE_EVERY` frames (fire within ~16 cells via `box_count` FIRE -> runs;
  `storm` = rain > 0.45 or a squall/hail/sandstorm under the open sky -> `find_shelter` (an overhang, a roof or a tree
  over it) and it huddles; birds perch), `Ecology.scare` from main `_explode` and `lightning_strike` (prey and the
  neutral run; the rest flinch), wounded below a quarter health run (not predators), `guard_lava` (main, before
  `move_body`) stops walkers stepping into lava. `harmful(e)` (main's contact damage): prey, unroused neutral or
  territorial ones and sleepers don't hurt to touch.
- Spawning (`main._wild_pick`): weighed by `spawn_weight` (habitat, and out of its hours 0.3: met asleep, `on_spawn`);
  prey counts apart (3 at most) from the rest. A burrower only spawns over soft ground.
- Fewer, farther foes (user, 22 Nov: too many, too often on the first planet; one fell in from the top of the
  screen; "breathing room" after clearing an area): `_try_spawn` every `SPAWN_EVERY` (150) ticks / (wild x
  `spawn_mult`), x `FIRST_CALM` (1.7) on planet 0; at most `spawn_cap(night)` (planet 0: 3 by day, 5 at night;
  else 5 / 7; a blood moon 12). Every spawn is at least `SPAWN_MIN_DIST` (160) cells to the side, past the
  screen's edge: on the ground by the surface table; in caves and for fliers by `gpu.read_rect` (40 x 90 cells
  beside you, three tries; underground 120 x 200 and five tries, and the row is the look's own: until 28 Nov
  `_spawn_finish` left the look's top row out, so whatever came in that way was put near the top of the sky over where
  it was found, and the caves stayed empty; user: "i still dont see any creatures down there in the cave systems";
  `_spawn_col_run` works out only the columns looked at; test "underground, creatures come into the caves round you") for an open box the size of the foe (water for swimmers), walkers with a floor under
  it, surface fliers above the ground (the collision grid is only about as wide as the view, so a spot in it was
  always over or under the screen). Killing the last roused foe within 320 (`_check_cleared`, from `_kill_enemy`)
  makes the area quiet: no spawns for `QUIET_TICKS` (90 s) within `QUIET_R` (450) of there (a blood moon
  ignores it), toast "The area falls quiet". Test: `_test_spawns` ("spawns").
- Always a threat, never an instant replacement (user, 29 Nov: "I want enemies to always be threatening the player,
  but not [respawn] instantly if they kill them with a short break if they kill them all"):
  - the cap counts foes only (`_foe_count`: not bosses, not the calm ones). The calm ones have their own room (below;
    a herd's mates by it too), so hares and deer never keep the foes away (until 29 Nov they filled the cap: three
    hares on the first planet by day and nothing else could come).
  - with no foe round you (`lonely` in `_try_spawn`), a try always brings one, and one that'll come for you:
    `_wild_pick(..., foes_only)` leaves out prey and neutral creatures, the random empty tries are skipped, the
    surface falls back to a slime and the caves to a bat.
  - a kill puts the next try off `KILL_PAUSE` (2) spawn intervals (`_spawn_interval`: about 9 s on the first planet's
    surface, 5 s in its caves), so a foe you kill isn't replaced at once; killing all of them still quiets the area
    for `QUIET_TICKS`.
  The cap is round you, not the planet's: a foe farther than 420 cells is let go (`_update_enemies`) and new ones come
  in near you as you go.
- All round you underground (user, 29 Nov: "it should spawn all around the player so if they are digging down they
  will still see enemies"): each underground look (`_spawn_ask`, `way`) is to one of the four sides: left or right as
  before (120 x 200, past the view's side edge), or above or below (the block on its side, 200 x 120, past the view's
  top or bottom edge, `reach_y`, and never nearer than `SPAWN_MIN_DIST`). A spot a look above you finds in the open air
  is skipped: a cave's creature stays in the caves. On the surface it's still left or right. Test: "spawns" counts
  which way they came from (150 down: beside and below; above is the open sky there).
- More of them while digging, some together (user, 29 Nov: "I want to make sure the player encounters creatures while
  digging around. Sometimes multiple creatures at a time especially non hostile ones"):
  - the underground cap is 8 on the first planet, 10 elsewhere (was 6 / 8): two or three each way.
  - one out past `FAR_LET_GO` (300 cells) for `FAR_LET_GO_T` (20 s) is let go (`_update_enemies`, `far_t`): out
    there it's frozen and never reaches you, and its place goes to one ahead of you.
  - the calm ones are prey and unprovoked neutral creatures (`_is_calm`): their own room, `CALM_MOST` 3 on the surface
    and `CALM_MOST_UG` 5 in the caves (`_calm_room`, `_room_for`); a try still comes when the foes are full if there's
    calm room.
  - in the caves (`_spawn_finish`) a calm one often comes with one or two more (two times in three), a foe now and
    then with one more (one in five; a bat one in two), each on the same floor a stride or two along where it fits,
    following the first (`leader`).
  Test "spawns" (one foe kept about, as in play: alone, only a foe comes): under the forest the glowcap moths come,
  some together.
- A beast asleep ("_sleep": lie, graze 0.9) rests its head low in front, long ears laid back along its body and
  antlers tilted back (user, 22 Nov: held up over a body flat on the ground they read as legs in the air, and
  deer and hares looked upside down until they woke). `_test_ecology` saves `eco_prey_sleep.png` / `_woke.png`.
- Asleep means asleep (user: birds frozen in their attack pose until woken): falling asleep clears `e.act`, and
  overlay `_boss_frame` picks the "_sleep" frame (or the pose, or standing / flying) before any attack frame.
- Burrowers (user, 21 Nov: "the holes they pop out of are floating way above the ground"): under the ground they're
  always IN soft ground (`soft`: dirt, grass, sand, mud, gravel, snow, ash, sandstone, litter, mycelium, dry grass):
  `burrow_toward` follows the surface (`surface_under`) at `depth` (6, a guardian 14) and stops at rock, floors,
  water or the air; `keep_under` sinks one found in the open (a creature with no soft ground near is gone); a
  breach's `spot` is the surface over the burrower, only begun over `diggable_under` ground, a creature's lunge
  low (0.3 of `BREACH_H`) toward you; `dig_in` back into the ground where it lands or down its hole.
- Frogs (user: "glitchy, flicker between jump and not jumping"): `Enemy.off_t` (frames off the ground, main after
  `move_body`) and `air_on` (set by a jump, vy < -0.3, or a fall past 8 frames; held at least 3 frames) pick "_air"; `Ecology.hop` crouches 6 frames first (boss_ai `tick` plays
  `crouch_t` out, frame "_crouch"), `land_t` squashes on landing; a frog never shows walk frames. They float in
  water (`_fall`). Move "tongue" (boss_ai: out at you and back, stings and pulls; `e.tongue` along `e.aim`, drawn by
  overlay `_eco_marks`). New frames: beast "_graze", "_sleep" (26 Nov, the art pass: a six-step walk "_walk0".."_walk5" with each
  foot lifted as it swings forward and the body a pixel down as the feet land, overlay picks `int(anim * 0.9) % 6`;
  standing, `_beast_idle` shows "_breathe" (the body a pixel up, the tail flicked) half of each 90 frames and
  "_blink" (eyes shut) 7 frames in 230, each creature in its own time by `phase`; the walk cycles are drawn into
  saves/shots/beasts_walk.png by `_test_ui`); toad "_croak", "_crouch", "_sleep"; bird "_perch",
  "_sleep" (`BossArt.bird_feet` puts it on its branch). Bats roost on cave roofs (`main._bat_roost`, "bat_hang").
- Cornered (user, 21 Nov: prey chased into a wall kept running at it, some went up a house wall): `_flee` turns a
  walker or hopper round when it meets a wall it can't clear (`jump_reach`: about its own height, at most 24) or
  makes no headway for 40 frames, and keeps that way (`flee_dir`, `flee_lock` 150-240 frames, `flee_cd`) so it
  bolts back past you (a leap if you're close) instead of turning back into the corner at each look round.
  `walk_to` jumps a wall only from the ground (jumping again at the top of each jump walked it up walls).
  Test: `_test_corner` (in "ecology": a course in open air with a 56-high wall).
- A tongue shows only while a frog flicks at a fly or lashes at you (`Ecology.tick` clears it otherwise: one roused
  mid-flick kept it standing up). Carcasses fall to the ground or rise to the top of water (`update_world`: "rest",
  re-checked every 30 frames). Mire Leech rad 2.3, Sand Viper rad 2.4, Glow Worm 1.9 (user: the small worms were tiny).
- Mirecap Grove's creatures (30 Nov, the user's own sheets; user: "Alright whats next for creatures and enemies? Lets do
  some more of those"): the Spore Puff (overlay `_puffer_frame`: swells through its cloud's wind-up, bursts as it lets
  the cloud go, deflates) and the Mycelite (a hopper, `_hopper_frame`, in the frogs' rows; its idle "croak" puffs its
  cap without the croak's sound, ecology.gd). The plant that was the Spore Puff is the Puffcap. Tests: "sporepuff",
  "frogs".
- The Magma Hound (30 Nov, the user's own sheet): `_charger_frame`, which now shows a charger's `_sp` (jaws open) for
  12 ticks after it spits, where it has one. Test "deepcaves". Every creature of the first planet is the user's art now.
- The early foes redrawn (30 Nov, the user's own sheets; user: "are there any ealier enemies that we did in the
  beggining that could use a re-work to the new sprite configuration"): the cave bat (overlay `_bat_frame`: hanging
  awake while you're within 110 cells, asleep otherwise, drawn with its grip on the roof; its wind-up, dive and
  wingbeat), the slime (`_slime_frame`: hop by its rise and fall, landing, its leap's wind-up, crouched as its hop
  timer runs down while it sees you, dozing after 5 s alone), the skeleton swordsman (`_skeleton_frame`: two wind-up
  and two slash frames, a recover) and the archer (`_archer_frame`: the bow lowered after the shot). Test "dungeon".
- The Frostvein Grottos' and the Smoldering Vaults' creatures (30 Nov, the user's own sheets): the Rime Crawler charges
  in the Cave Crawler's frames, the Ash Beetle charges and slams in the Rock Ram's; the Rime Bat roosts hanging from
  the roof as the Shard Bat does; the Cinder Slug is no longer a serpent swimming through the air: it crawls on the
  ground and spits fire (overlay `_spitter_frame`, which the Glow Worm's frames now go through too). Test "deepcaves".
- Prism Hollows' and the deeper caves' creatures (30 Nov, the user's own sheets): the Prism Beetle charges in the Cave
  Crawler's frames; the Shard Bat now roosts between hunts (idle "roost": `find_ceiling`), hanging upside down from the
  roof (overlay `_roosting`, HAND_HANGERS: its picture drawn with its top row on the roof), dozing for the last 400
  ticks; the Glow Worm is no longer a serpent swimming through the air: it clings to the roof as the Rootcrawler does
  ("cling", main `_cling_move`), dangles on its thread, crawls along the roof and spits its spores from there
  (`_glowworm_frame`; its frames are stored turned over, as a clinging creature is drawn turned over). Test "caves".
- The savanna's and the desert's creatures (30 Nov, the user's own sheets): the Dust Hyena and Desert Jackal charge in
  the Frost Wolf's frames (`_charger_frame`), the Vulture soars in the Crag Hawk's with its glide (`_bird_frame`,
  BIRD_TICKS), the Dune Skink runs and basks in the hare's (`_grazer_frame`: "bask" shows its grazing row). The Sand
  Viper is drawn whole now, not a serpent of segments (boss_ai `_trail` keeps no segments for a burrower that isn't a
  serpent): under the sand only its mound shows, and its head as it rises to breach and sinks back in (`_burrow_peek`);
  out of the ground, `_burrower_frame`. So its coiled frames show, it now and then comes up to bask on the sand
  (idle "bask", ecology.gd `surface`: only out of your sight, 70 cells off, and over ground it can dig back into),
  lies out as a dug-out burrower does (`_stranded`, with `basking`), dozes for its last 4 s, and digs back in when its
  time's up or you come within 40 cells. Test "savanna".
- The Mire Leech (30 Nov, the user's own sheet): no longer a serpent weaving through the air (go "slither"); it walks
  (inches) along the ground, floats and swims at the top of the water (`_fall`: habitat "water"), and lunges to latch
  on as the Vine Viper does (boss_ai "lunge", which now marks `bite_f` when it bites). overlay `_leech_frame`. Test
  "leech".
- Prey creatures: hare (forest, savanna, mountain), snowhare, deer (a herd of 3), skink, reedfrog. Test: `_test_ecology`
  ("ecology").
- Sizes true to life (user, 21 Nov: "accurate to size compared to the player"): a cell is about 10 cm (the mage's
  body is 17 tall). Wolves, hyenas, hounds ~12 x 9, boars and rams ~13 x 9-10, deer 13 x 14, jackals 8 x 6, hares
  6 x 4, skinks 5 x 2, frogs 4-8 wide, hawks/owls/gulls len 5-6 (wing 7), vultures 9 (wing 11), snakes rad 1 (2 cells
  thick, 12-16 segments), fungi ~5. boss_art.gd scales its fixed-size details by `minf(1, size / design size)`
  (beast L/18, toad L/15, bird L/12, fungus L/12), so guardians (larger) are drawn as before; a serpent's segments
  thin to 0.6 x rad, its head at least 1.4. `_test_ui` saves `lineup.png` (the mage and every creature, feet on one
  line). Treasure chests lean with the ground like doors (`_sprite(..., turn)`).

## Wild creatures and foes
- Wild creatures (`Defs.CREATURES`, foe type "c_<id>", `Defs.creature_enemy` / `creatures_of(where)`): two or so per
  biome and per depth underground ("cave1" upper caves, "cave2" middle, "cave3" the deep), grown by boss_art.gd's
  body plans (beast with tusks/horns too) and moved by boss_ai.gd's moves, with `e.boss` false: foe_ai.gd `think`
  gives them sight/hearing/memory; with nothing to hunt they `_wander` near `home`; moves are half size (`_sz`:
  slam/breach heights), charges shorter, and they never break the land (`_burst(..., wreck=false)`, `_clear_way`
  turns them back instead of smashing). Optional `pack` (wolves, hyenas, jackals), `pace`, `cd`, `drops`. `_try_spawn`:
  the biome's creatures by day and night on the surface (`_wild_pick`, `_biome_name_at`; fliers come in through
  the air, serpents and burrowers on the ground), each depth band's underground. Test: every creature hunts,
  stays on screen and moves (`saves/shots/creatures_N.png`). Test mode sets `test_no_wild` so none come by
  themselves into the other checks.
- The new biomes' own (26 Nov, see generation.md): basalt: basaltmonitor, steammoth; kelp: tideotter,
  kelpserpent (plus stormgull); saltflats: salthopper, miragefox (plus vulture); mangrove: mirecroc, heron (plus
  reedfrog); crystalfields: crystalstag, shardlynx (plus snowhare); elder: mossbackelk, fernstalker (plus hare,
  deer); meadow: meadowsheep, bumblewing, hedgefox (plus hare).
- The exotic worlds' (26 Nov, docs/exotic-worlds.md): a dying star: flare wisp, slag crawler (and the basalt
  monitor); a black hole's rifts: rift ray, null stalker (its shards of worlds keep their own biomes' creatures).
- Foe AI (`scripts/foe_ai.gd`, static behaviours; each foe's `ai` entry in `Defs.ENEMY` picks and tunes them):
  `think` (line of sight through the collision grid every few frames, spells heard nearby, memory of where you
  were, `rally` alerts foes within 90 cells), `goal`, and attacks as small state machines on `Enemy.act`
  ("windup" -> "strike" / "air" / "dive" -> "recover"): `leap` (slimes, mimics, aimed ballistic jump), `melee`
  (skeleton lunge + blade reach), `ranged` (archers' arrows, imps' fire; `shoot` leads the target and allows for
  drop), `swoop` (bats), `blink` (imps). Every wind-up is a tell: overlay.gd tints the foe (`FoeAI.tell`).
  Foes with `ai.doors` open doors by walking into them (`move_body` -> `_door_bump`, `door_t` stops them turning
  back). Powder in doorways (27 Nov; user: "snow and sand and loose solids like that block some doorways and make
  it so the skeletons get stuck since they cant fit through the doors on the buildings anymore"): a walking foe held
  up by loose powder kicks it away (`_shove_powder`, brush.comp mode 12, every SHOVE_EVERY frames: what's ahead if
  that's only powder, else the powder under its feet ahead so it sinks under a lintel); every 40 frames an open
  door with a door-opening foe within 160 is swept (`_sweep_doorways`: the door brush, opening, clears unbuilt
  powder in its doorway); shutting a door fills over unbuilt powder (brush mode 9, and the shut-as-it-is stamp's
  bit 28 in stamp.comp). Never what was built. Tested in `_test_terrain4`. Archers are a third of structure guards (hooded, cloaked, a quiver and a long bow; sprite "archer_draw" while
  winding up, picked by overlay `_foe_frame` for any `<spr>_draw`; their arrows are drawn bone-pale with red fletching
  and a spectral green head, wake and faint light; picked by position in `_guard`); the dead walk at night.
  Other levels (`FoeAI.climb`, used by skeletons/archers, slimes/mimics and wild walking/hopping creatures, never
  guardians): when its goal is well above or below and not far to the side, a foe looks about (`_plan_up`: tops within
  `CLIMB_LOOK` columns and its jump; `_plan_down`: the platform it stands on, or a gap/edge wide enough) at most every
  half second, keeps the plan in `Enemy.climb_*` (world points: `climb_from` take-off at its FEET, `climb_to` landing),
  walks (hoppers hop, `climb_gap`) to the take-off and jumps straight up just high enough (up through a one-way
  platform, or beside a solid ledge, moving over once its feet clear the top) or drops (`drop_t`); on landing it
  looks again at once. With you above, walkers won't step off their level (`edge_ahead`). An archer that sees you
  shoots instead; a creature only charges on its own level. The collision grid is FLAT around the mage, so level
  ground curves away in it (a row every 10-15 cells far out): never assume a floor is on one row; follow it
  (`_ground`, `_walk_to`, `_standable3`). `Enemy.climb_why` says why the last look found no way up (tests print it).
  Test: `_test_climb`, a course in open air (floor, platform 22 up, ledge 22 above), up and back down.
- A burrower whose ground is dug away round it (`Enemy.was_in`: it was in its ground last frame) is not
  deleted: `Ecology.unearth` throws it out onto the ground (`stranded_t` = `STRANDED` 150), `_stranded`
  writhes it there (hittable), then digs back into soft ground under it, or crawls (`goal_p`) to the
  nearest ground deep enough within ~48 cells (the bottom of your hole may be too shallow), tunnelling
  straight into it when it's within 14 (a pit's side), or stays out on rock and looks again. A burrower spawned in the open still sinks as before.

- Hit areas match the pictures (user, 28 Nov: "can you fix the hit area for all sprites to match the sprite"): as
  any body is drawn (overlay `_sprite`, `_sprite_mid`, `_draw_mage`), `_note_hit` keeps on it where its picture's
  pixels are in the world, less their outline (`_bounds`, worked out as each picture is made): `hit_off`,
  `hit_up`, `hit_half`, `hit_f`. main `hit_box(b)` gives that while it's no more than 2 frames old, else the body
  box. It's used by what hits a body: spells (`_overlaps`, `_overlaps_r`), blasts (`_explode`), a core spell's
  area, a foe's touch (`boxes_touch`, and boss_ai `_touching` for charges and the like), a blade's reach to you
  (foe_ai `blade_hits`: the blade still reaches from the foe's body) and arrows at you. The body box (`w`, `h`) is
  still what a body stands, walks, climbs and fits through gaps with; the mage's box is his frame without the staff.

## Pathfinding (scripts/nav.gd)
- `shaders/navmap.comp` runs after grid.comp: one byte per 4 x 4 grid cells per mage (bit 0 blocks, 1 platform, 2
  liquid, 3 all blocked, 4 a door), read back in the same buffer as the grids (`gpu.nav_off`, `NG` blocks a side,
  `NGP` bytes a row). `main.nav_of_slot(k)` keeps a Nav per mage; `_take_gpu_results` ticks it: every `EVERY` frames,
  while any foe has `ask`ed for a class, the map goes to a WorkerThreadPool task that builds a graph per class:
  walkers `w<wb>x<hb>j<jh>[d]` (AStar2D: stand nodes; edges walk/step, drop off an edge or through a platform, jump
  straight up within jh blocks then over at the top, jump a gap of up to 4; "d" opens doors), fliers `f..`/swimmers
  `s..` (AStarGrid2D of where the body plus a block of room fits; swimmers in water only). Queries on the main
  thread: `walk_path`, `fly_path`, `fly_clear` (world points; the graphs keep the grid frame they were built in).
- foe_ai.gd `nav_walk(g, e, feet_goal, jump_v, gacc, tol, doors)`: the heading (-1/0/1) and it makes the jumps and
  drops itself (`Enemy.path`, `path_i`, `path_t`, `nav_air`, `nav_dx` for hoppers' hop size); 0 = there or as near as
  it gets (it stands, never pushing: `wall_t` > 50 drops the way and waits); NAN = no graph yet, or swimming / in the
  air with no way (callers fall back on the old `climb`/`_walker_nav`). Standing where the graph has no room for it
  (a shaft a little narrower than its 4-cell blocks think it needs) it stands and jumps straight up every 75 frames
  (`lost_t`), never running at the walls (a creature fallen down a shaft did). `nav_fly` (straight when `fly_clear`, else along the grid, cutting corners);
  `fly_line` (a bat only dives with a clear line); `can_reach` (could it stand within a quarter of its width + 10 of
  you). Used by skeletons/archers (doors), slimes/mimics, creatures and guardians (`BossAI._nav_around`), and every
  flier through main's `_flier_steer`.
- Guardians out of reach: `unreach_t` counts while `can_reach` fails (charge and slam are then left out of `_suits`);
  past 150 frames, within 110 and on its level, a walking guardian with a charge does a breach (`Enemy.breach`): the
  charge blasts a hole of its own size (power 2: brick and stone, not obsidian or runestone) in one go, at most twice.
  Wardens don't breach (their halls are warded). Test: `_test_nav` ("nav").

## The cave layers' own, and the caves lived in (27 Nov; user: "i also feel a lack of enemies digging underground, we need developed cave systel with underground foliage and creatures living there as well")
- Nine new creatures, `where` "ug0".."ug3" (the cave layer of the biome above, its `ug`): Glowroot Caverns:
  Rootcrawler (a centipede on the roofs), Glowcap Moth, Moss Lurker; Prism Hollows: Prism Beetle, Shard Bat; Frostvein
  Grottos: Rime Crawler, Rime Bat; Smoldering Vaults: Cinder Slug (spits fire), Ash Beetle. All journeys (spawning
  isn't generation).
- main `_try_spawn` underground: the timer runs at 0.55 of the surface's, the cap is higher there (`spawn_cap`: 6
  on the first planet, 8 elsewhere, day or night), and fewer tries come to nothing. Upper caves: 60% the cave
  layer's own, then bats, then "cave1"; the middle: bats, imps, the layer's own, "cave2"; the deep: imps, "cave3".
- Deep in an abyssal sea (terrain 3): "abyss" swimmers (see generation.md).
- A serpent's body follows its head whatever its life is doing (boss_ai `tick`: Ecology DONE now runs `_trail` for
  slither and burrow creatures; 27 Nov; user: after a Starfall blast near a marsh worm "the body stopped moving with
  the head of the worm for a short period": running from the blast skipped it).

## The Vine Viper on the ground (28 Nov)
(user, 28 Nov, planning its art: "the specs look a bit weird ... maybe these creatures need a redesign if we are making
sprites") The Vine Viper is a ground crawler drawn from the user's sheet: `go` "walk" (walk_to, climbing like the other
walkers), idle wander / coil / rest, and two moves, boss_ai "lunge" (a low leap at you, `LUNGE_H`) and "spit". The
other small snakes and worms (Mire Leech, Glow Worm, Rootcrawler, Cinder Slug) still slither as serpents until their art
comes. art/README.md "The Vine Viper" has its frames and timings.

## Ceiling crawlers (29 Nov)
(user, 29 Nov, the Rootcrawler's art: "a glowing cave centipede that crawls along cave ceilings and drops onto you")
A creature with `"cling": true` in its definition (the Rootcrawler: `go` "walk") lives upside down on cave roofs:
- met (`_cling_life`, its first tick in the grid), it's put up on the roof over it if one is within `CLING_REACH` (48);
- on the roof (`e.cling`) main `_cling_move` moves it by `vx` along the roof, its back kept to it (up two steps where
  the roof rises, down two under an overhang), stopping where the roof ends (`hit_wall`); with the roof dug away from
  over it, it falls. Gravity is set aside and it counts as on the ground. The nav graph only knows floors, so on the
  roof boss_ai `_roof_walk` steers it straight for you (hunting) or along to its spot (`_wander`);
- over you (within 12 to the side, 8 to 110 below, seeing you) its move "drop" (boss_ai): a 30-tick wind-up, it lets
  go, falls drifting your way, bites as it lands on or by you (1.5 times its damage; `bite_f`), and recovers 21 ticks;
  "lunge" never from a roof;
- on the floor it hunts you as a walker; left alone a while (not seeing you, every 4 s or so) it climbs back straight
  up to a roof within reach (`_climb_move`, a cell a tick) and clings again.
Test: "rootcrawler" (a room built in the sky: it clings, crawls along the roof to over you, drops, bites, climbs back).

## Sleeping birds and a springing snake (30 Nov; user: "i noticed a bird sleeping mid air, and a snake jumping without using a jumping animation")
- A bird met out of its hours (ecology.gd `on_spawn`) was put to sleep where it was, in mid-air, and one with no perch
  near "dozed on the wing". Out under the sky (`in_open_air`) it's met on its perch now (`find_perch`, which looks from
  110 above it since the user's kit trees stand ~100 tall), or on the ground under it (`ground_perch`); over water it's
  awake, flying. Going to sleep later, the same: no perch, it lands on the ground under it; underground (a cave's
  fliers) it still dozes where it is. Test: "birds" ("a bird met asleep sleeps on a perch or the ground").
- The Vine Viper (a walker) hops up steps; in the air it was drawn in a crawl frame. Now its lunge frame, stretched out
  (`_viper_frame`). The viper test's bulge check clears any attack first (it failed now and then when the watch ended
  mid-wind-up).
