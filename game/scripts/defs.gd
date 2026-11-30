extends Node
## Wisp Forge — shared game data (autoload singleton "Defs").
const Props := preload("res://scripts/props.gd")
const Foliage := preload("res://scripts/foliage.gd")
## Materials are defined once here; the GPU shaders get the same tables
## through glsl_prefix(), so CPU and GPU always agree.

const NM := 87
const K_EMPTY := 0
const K_SOLID := 1
const K_POWDER := 2
const K_LIQUID := 3
const K_GAS := 4
const K_FIRE := 5

const AIR := 0
const STONE := 1
const DIRT := 2
const GRASS := 3
const SAND := 4
const WATER := 5
const LAVA := 6
const WOOD := 7
const LEAF := 8
const FIRE := 9
const SMOKE := 10
const STEAM := 11
const OBSIDIAN := 12
const DEEPSTONE := 13
const COPPER := 14
const COAL := 15
const EMBER := 16
const FROST := 17
const WISP := 18
const MUD := 19
const ICE := 20
const MAGMAROCK := 21
const CORE := 22
const SHROOM := 23
const GRAVEL := 24
const BRICK := 25
const GLASS := 26
const SNOW := 27
const CRYSTAL := 28
const ASH := 29
const PLANK := 30
const CACTUS := 31
const TIMBER := 32
const LITTER := 33
const MASONRY := 34
const SANDSTONE := 35
const TILE := 36
const MOSSBLOCK := 37
const TREASURE := 38
const TORCH := 39
const OPENCHEST := 40
const SCAFFOLD := 41      # a one-way platform: you jump up through it and drop down through it
const RUNESTONE := 42     # warded stone: dungeon walls, only the Core Siphon cuts it
const DECOR := 43         # props (furniture, signs, lamps...): background pixels, colour from Props.PALETTE
const WOODDOOR := 44      # a closed door in a doorway (its cells know which part they are: row << 2 | column)
const CAP := 45           # a giant mushroom's cap (each mushroom has its own colour, from its plant id)
const STALK := 46         # a giant mushroom's pale stem
const MYCELIUM := 47      # fungal ground (the Mirecap Grove)
const DRYGRASS := 48      # golden savanna grass: the ground's top and the tall tufts on it
const ROOT := 49          # a tree's roots (background): they give way to every other part of a tree, and
                          # building over them is fine (it can't fell the tree); dug up they give Wood
const STARIRON := 50      # star iron: found only in asteroids (the metallic ones, deep in), for the skiff's fittings
# each kind of planet's own ore (KIND_ORES): found only on planets of that kind, for its gear
const FIREOPAL := 51      # volcanic
const ABYSSPEARL := 52    # ocean: in the seabed, deep under the sea
const SUNSTONE := 53      # desert
const BOGIRON := 54       # marsh
const RIMECRYSTAL := 55   # frozen
const AMBER := 56         # wild
const SILVER := 57        # realm
# refined in a workshop's Smelter (workshops.gd): never found in the ground
const COPPERBAR := 58     # Copper Ingot
const WISPBAR := 59       # Wisp Ingot
const HULL := 60          # Hull Plating: salvaged from derelict wrecks in deep space (wreck.gd)
const XENITE := 61        # Xenite: the glowing chitin of the aliens in derelict stations (alien.gd)
const WISPCELL := 62      # Wisp Cell: the skiff's fuel for the long hauls (the Starsail, journeys between planets)
const VOIDESS := 63       # Void Essence: what space's own life is made of (voidlife.gd: mantas, eels, jellies, wells, monoliths)
# each kind of planet's own core (user, 24 Nov: "Different types of cores for different types of planet allow
# crafting powerful spells and gear ... Rare planet types have rarer core materials"): the heart of a world is
# CORE cells everywhere, and what the Core Siphon takes from it counts as that world's kind of core (main
# `_apply_counts`, KIND_CORE); a temperate world's is the plain Planet Core. The Wisp Forge's "Core Arts".
const EMBERCORE := 64     # volcanic
const TIDECORE := 65      # ocean
const SUNCORE := 66       # desert
const MIRECORE := 67      # marsh
const RIMECORE := 68      # frozen
const WILDCORE := 69      # wild
const CROWNCORE := 70     # realm
const ABYSSCORE := 71     # the deep ocean world: the rarest
# world-bound finds (27 Nov; user: "what else can we add content wise to make finding and exploring distant worlds have
# meaning ... it seems very easy to get the new gear once you find a recipe"): each kind of world's own, found only
# there (its places to discover, its deep caves' creatures, its guardians and its heart), never cells in the world;
# the better gear and reforging want them (KIND_REAGENT, `gear_cost`)
const PHOENIXASH := 72    # volcanic
const SIRENSCALE := 73    # ocean
const MIRAGEGLASS := 74   # desert
const BOGLOTUS := 75      # marsh
const EVERFROST := 76     # frozen
const HEARTSAP := 77      # wild
const KINGSGILT := 78     # realm
const LEVIINK := 79       # the deep ocean world
# parts made at the workshops from what you gather (multi-step crafting: gear wants them; Defs.PROCESS)
const LENS := 80          # Cut Lens (Kiln): foci and anything that aims a spell
const FRAME := 81         # Runed Frame (Smelter): armour and what stands against blows
const THREAD := 82        # Spellthread (Still): what you wear to move, breathe and channel
const SETTING := 83       # Star Setting (Smelter): the mount a world's heart is set in (core gear)
const FOLIAGE := 84       # drawn plants (foliage.gd): background cells in the art's own colours (29 Nov). Only ever in
                          # the background, so above 64 is fine (the collision grid never holds it); collected as Leaves
const FOLIWOOD := 85      # drawn wood (foliage.gd "wood": a stump, a log): FOLIAGE's colours, wood's ways; never sways
const FOLIANIM := 86      # an animated drawn plant's cell: which plant, where in its picture (render.comp draws the frame)
## The GPU's counters, CNT per player: one per material (what the staff collected this frame) below
## C_HARD, then the rest. (They used to start at 50, so star iron counted as "too hard".)
const CNT := 128
const C_HARD := 112        # cells the staff was too weak for
const C_PLACED := 113      # cells placed by conjuring
const C_FALL_N := 114      # falling blocks overlapping the mage
const C_FALL_MAX := 115    # the longest fall among them
const C_CHEST_OPEN := 116  # chest cells opened (brush mode 7)
const C_CHEST := 117       # the nearest chest: (4095 - dist^2) << 20 | j << 10 | i
const C_CREAK_N := 118     # creaking blocks nearby
const C_CREAK := 119       # one of them: random << 20 | j << 10 | i
const C_FOG := 120         # how deep in cloud the mage stands (0-1000)
const C_FELL_N := 121      # cells of a felled tree or bush nearby
const C_FELL := 122        # one of them
const C_TREASURE := 123    # treasure cells dug
## The back walls a piece of furniture can stand in front of (see behind_index). 0 is none.
const BEHIND := [0, PLANK, WOOD, MASONRY, BRICK, SANDSTONE, GLASS, MOSSBLOCK, STONE, TILE, OBSIDIAN,
	RUNESTONE, DRYGRASS, CAP, STALK, DIRT, DEEPSTONE, ICE, LEAF, SCAFFOLD]

const MAT_NAMES := {
	0: "AIR", 1: "STONE", 2: "DIRT", 3: "GRASS", 4: "SAND", 5: "WATER", 6: "LAVA", 7: "WOOD", 8: "LEAF",
	9: "FIRE", 10: "SMOKE", 11: "STEAM", 12: "OBSIDIAN", 13: "DEEPSTONE", 14: "COPPER", 15: "COAL",
	16: "EMBER", 17: "FROST", 18: "WISP", 19: "MUD", 20: "ICE", 21: "MAGMAROCK", 22: "CORE",
	23: "SHROOM", 24: "GRAVEL", 25: "BRICK", 26: "GLASS", 27: "SNOW", 28: "CRYSTAL", 29: "ASH",
	30: "PLANK", 31: "CACTUS", 32: "TIMBER", 33: "LITTER", 34: "MASONRY", 35: "SANDSTONE", 36: "TILE",
	37: "MOSSBLOCK", 38: "TREASURE", 39: "TORCH", 40: "OPENCHEST", 41: "SCAFFOLD", 42: "RUNESTONE", 43: "DECOR", 44: "WOODDOOR", 45: "CAP", 46: "STALK", 47: "MYCELIUM", 48: "DRYGRASS", 49: "ROOT", 50: "STARIRON",
	51: "FIREOPAL", 52: "ABYSSPEARL", 53: "SUNSTONE", 54: "BOGIRON", 55: "RIMECRYSTAL", 56: "AMBER", 57: "SILVER", 58: "COPPERBAR", 59: "WISPBAR", 60: "HULL", 61: "XENITE", 62: "WISPCELL", 63: "VOIDESS",
	64: "EMBERCORE", 65: "TIDECORE", 66: "SUNCORE", 67: "MIRECORE", 68: "RIMECORE", 69: "WILDCORE", 70: "CROWNCORE", 71: "ABYSSCORE",
	72: "PHOENIXASH", 73: "SIRENSCALE", 74: "MIRAGEGLASS", 75: "BOGLOTUS", 76: "EVERFROST", 77: "HEARTSAP", 78: "KINGSGILT", 79: "LEVIINK",
	80: "LENS", 81: "FRAME", 82: "THREAD", 83: "SETTING", 84: "FOLIAGE", 85: "FOLIWOOD", 86: "FOLIANIM",
}

# ---- planet geometry: rings ("shells") of cells, set per planet by set_geometry(radius) ----
# Rows count down from the top of the atmosphere (row 0, radius R_TOP) to the heart; the orbit band
# above the atmosphere has negative rows (-ORBIT_ROWS .. -1). The rows are cut into shells, each with
# its own number of columns, stored top to bottom. The surface shell (SURF, NS columns, square cells at
# the mean surface) reaches SURF_HALF rows up and down so the ground and nearly every structure lie in
# it. Above and below it the shells are thin, with square cells, and each has at most ~2% more or
# fewer columns than its neighbour: the view (one column of the camera's shell per pixel) changes
# too little at a seam to be seen, and a building that straddles one stays straight to a pixel.
#
# Stamps (blueprints, laid out in surface columns) go into every shell cell for cell, centred on
# their anchor (`stamp_x`): a building is the same, pixel for pixel, at any depth. Generated
# structures anchor on themselves; things placed or picked up near you anchor on `anchor_c`, your
# column (main sets it every tick), and so does `Build.cell_pos`/`cell_of`. In the surface shell
# the mapping is just the surface column, whatever the anchor.
var ATMO := 496.0            # the atmosphere's height above the mean surface (this planet's: `set_geometry`)
const ATMO_BASE := 496.0
const ATMO_HIGH := 640.0     # (terrain 4's worlds: taller peaks, the upper weather higher, more sky over it)
const ORBIT_ROWS := 256      # the orbit band's height: room to build into space
const R_IN := 80.0           # the planet's heart (not simulated)
const SURF_HALF := 330.0     # the surface shell reaches this far above and below the mean surface
const SEAM_STEP := 0.021     # the most a shell's columns differ from its neighbour's (away from the heart)
var RS0 := 1304.0            # mean surface radius (cells are ~square here)
var R_TOP := 1800.0          # top of the atmosphere: row 0
var R_SPACE := 2056.0        # the orbit band's ceiling: nothing above is cells
var ROWS := 1720             # rows from the top of the atmosphere to the heart
var NSH := 5                 # shells
var SURF := 0                # the surface shell
var SH_Y0 := []              # each shell's first row (shells top to bottom; SH_Y0 always even)
var SH_Y1 := []              # one past each shell's last row
var SH_N := []               # columns per shell
var NS := 8192               # columns of the surface shell (the surface table, blueprints), typed for scripts
var SURF_Y0 := 0             # the surface shell's rows (typed, for the quick paths)
var SURF_Y1 := 0

var KIND := PackedInt32Array()
var DENS := PackedInt32Array()
var HARD := PackedInt32Array()
var FUEL := PackedInt32Array()
var IGN := PackedFloat32Array()
var SELF := PackedInt32Array()
var ALPHA := PackedFloat32Array()
var GLOW := []          # Vector3 per material
var PAL := PackedInt32Array()   # NM*4 colours, 0xRRGGBB
var COLLECT := PackedInt32Array()
var PLACE := PackedInt32Array()
var NAMES := PackedStringArray()
var SPAN := PackedInt32Array()     # how far a solid can reach out from support before it gives way
var DEBRIS := PackedInt32Array()   # what a solid breaks into when it lands after a long fall (itself = stays whole)
var BGDEBRIS := PackedInt32Array() # what a background object crumbles into when nothing holds it up
var COLOR := []         # Color per material (UI swatch)
var SH_OFF := []

func _init() -> void:
	KIND.resize(NM); DENS.resize(NM); HARD.resize(NM); FUEL.resize(NM); IGN.resize(NM)
	SELF.resize(NM); ALPHA.resize(NM); PAL.resize(NM * 4); COLLECT.resize(NM); PLACE.resize(NM); NAMES.resize(NM)
	SPAN.resize(NM); DEBRIS.resize(NM); BGDEBRIS.resize(NM)
	GLOW.resize(NM); COLOR.resize(NM)
	for i in NM:
		ALPHA[i] = 1.0
		GLOW[i] = Vector3.ZERO
		COLOR[i] = Color.BLACK
		NAMES[i] = ""
		SPAN[i] = 32
		DEBRIS[i] = i
		BGDEBRIS[i] = 0
	_def(AIR, "Air", K_EMPTY, ["#000000"], {})
	_def(STONE, "Stone", K_SOLID, ["#6b6f7a", "#626672", "#737786", "#5b5f6a"], {"hard": 1})
	_def(DIRT, "Dirt", K_SOLID, ["#7a5234", "#6e4a2f", "#845a39", "#704c30"], {})
	# (fire, 27 Nov; user: "fire is a little crazy. it will burn whole houses and forest down from one fireball"):
	# "fuel" is how many ticks a cell burns and "ign" its chance a tick to catch from fire beside it; together they
	# say how often fire passes on. Kept low enough that a fire burns what it hits and some way round it, then dies
	# down: one fireball takes a tree, or about a third of a wooden house (measured: /home/claude/tools/fire_sim.py)
	_def(GRASS, "Grass", K_SOLID, ["#4f9a3a", "#5aa842", "#478f34", "#62b04a"], {"fuel": 12, "ign": 0.15})
	_def(SAND, "Sand", K_POWDER, ["#e0c27a", "#d6b66c", "#e8cc88", "#d0ad62"], {"dens": 5})
	_def(WATER, "Water", K_LIQUID, ["#2d6fd1", "#3478dc", "#2a68c6", "#3a80e0"], {"dens": 2, "alpha": 0.72})
	_def(LAVA, "Lava", K_LIQUID, ["#ff6a1a", "#ff8c22", "#f2501a", "#ffa531"], {"dens": 3, "hard": 2, "self": 1, "glow": Vector3(1.0, 0.42, 0.1)})
	_def(WOOD, "Wood", K_SOLID, ["#6b4423", "#5f3c1f", "#774b27", "#633f20"], {"fuel": 70, "ign": 0.02})
	_def(LEAF, "Leaves", K_SOLID, ["#2f7a32", "#37883a", "#29702c", "#3f9442"], {"fuel": 14, "ign": 0.09})
	_def(FIRE, "Fire", K_FIRE, ["#ffd23a", "#ff9a1f", "#ff6a12", "#fff07a"], {"self": 1, "glow": Vector3(1.0, 0.55, 0.18)})
	_def(SMOKE, "Smoke", K_GAS, ["#555555", "#4a4a4a", "#606060", "#525252"], {"alpha": 0.55})
	_def(STEAM, "Steam", K_GAS, ["#d8e4ee", "#c8d6e2", "#e6eef4", "#bfcfdc"], {"alpha": 0.45})
	_def(OBSIDIAN, "Obsidian", K_SOLID, ["#2a1f3d", "#231a33", "#33264a", "#1e1630"], {"hard": 3})
	_def(DEEPSTONE, "Deepstone", K_SOLID, ["#474258", "#3f3a50", "#4f4962", "#3a3549"], {"hard": 2})
	_def(COPPER, "Copper Ore", K_SOLID, ["#c8743a", "#e09a5a", "#6b6f7a", "#b8652e"], {"hard": 1})
	_def(COAL, "Coal", K_SOLID, ["#2b2b2e", "#38383c", "#222224", "#55575e"], {"hard": 1, "fuel": 250, "ign": 0.015})
	_def(EMBER, "Ember Crystal", K_SOLID, ["#ff3d2e", "#ff7a3d", "#c22a20", "#ffb14a"], {"hard": 2, "self": 1, "glow": Vector3(0.9, 0.22, 0.12)})
	_def(FROST, "Frost Shard", K_SOLID, ["#8fe8ff", "#c4f4ff", "#5ccfee", "#e6fcff"], {"hard": 1, "self": 1, "glow": Vector3(0.3, 0.7, 0.95)})
	_def(WISP, "Wisp Ore", K_SOLID, ["#7a8cff", "#a9b6ff", "#5c66e8", "#d4dbff"], {"hard": 2, "self": 1, "glow": Vector3(0.4, 0.45, 1.0)})
	_def(MUD, "Mud", K_LIQUID, ["#2b2318", "#382d20", "#45382a", "#7a6a52"], {"dens": 4})   # dark to light; render.comp gives it a wet sheen
	_def(ICE, "Ice", K_SOLID, ["#a8d8f0", "#bfe4f6", "#96cce8", "#cfeefa"], {"hard": 1, "alpha": 0.85})
	_def(MAGMAROCK, "Magma Rock", K_SOLID, ["#3a1e1a", "#44211a", "#331a16", "#55261a"], {"hard": 3, "glow": Vector3(0.07, 0.015, 0.005)})
	_def(CORE, "Planet Core", K_SOLID, ["#fff2b0", "#ffe066", "#ffd23a", "#ffffff"], {"hard": 4, "self": 1, "glow": Vector3(1.0, 0.85, 0.45)})
	_def(SHROOM, "Glowshroom", K_SOLID, ["#3fe0c8", "#6ff5dc", "#2bb8a6", "#a0fff0"], {"self": 1, "fuel": 30, "ign": 0.05, "glow": Vector3(0.15, 0.85, 0.75)})
	_def(GRAVEL, "Gravel", K_POWDER, ["#7d7a78", "#6a6866", "#8a8784", "#5e5c5a"], {"dens": 6})
	_def(BRICK, "Brick", K_SOLID, ["#9c4a3a", "#a85440", "#8e4234", "#6d625a"], {"hard": 2})
	_def(GLASS, "Glass", K_SOLID, ["#bfe6f0", "#d2f0f8", "#aee0ec", "#e4f8ff"], {"alpha": 0.4})
	_def(SNOW, "Snow", K_POWDER, ["#f0f6ff", "#e4eefa", "#ffffff", "#dae6f4"], {"dens": 3})
	_def(CRYSTAL, "Prism Crystal", K_SOLID, ["#e070ff", "#f2a6ff", "#b84cf0", "#ffd6ff"], {"hard": 1, "self": 1, "glow": Vector3(0.75, 0.3, 0.95)})
	_def(ASH, "Ash", K_POWDER, ["#5a5552", "#4e4a48", "#686260", "#454240"], {"dens": 3})
	_def(PLANK, "Planks", K_SOLID, ["#b07a44", "#a06c3a", "#bc864e", "#966434"], {"fuel": 50, "ign": 0.012})
	_def(CACTUS, "Cactus", K_SOLID, ["#4e8a3a", "#5a9a44", "#447c32", "#66a64e"], {"fuel": 30, "ign": 0.03})
	# debris from collapsing background plants (collected as Wood / Leaves)
	_def(TIMBER, "Timber", K_POWDER, ["#8a5a2e", "#6b4423", "#9c6a38", "#5f3c1f"], {"dens": 4, "fuel": 60, "ign": 0.015})
	_def(LITTER, "Leaf Litter", K_POWDER, ["#3f8a38", "#2f7a32", "#58a048", "#6a5a2a"], {"dens": 1, "fuel": 16, "ign": 0.12})
	# building materials (found in ruins, castles and towns; some can be forged)
	_def(MASONRY, "Stone Block", K_SOLID, ["#8a8c96", "#7c7e88", "#989aa4", "#6e707a"], {"hard": 1})
	_def(SANDSTONE, "Sandstone", K_SOLID, ["#d8b878", "#c8a868", "#e4c88a", "#b8985c"], {"hard": 1})
	_def(TILE, "Roof Tile", K_SOLID, ["#a8483a", "#94402f", "#bc5a44", "#7c3428"], {"hard": 1})
	_def(MOSSBLOCK, "Mossy Block", K_SOLID, ["#6e7a62", "#5e6a54", "#7e8a70", "#526048"], {"hard": 1})
	_def(TREASURE, "Treasure", K_SOLID, ["#e8b830", "#ffd85a", "#b8862a", "#fff2a0"], {"self": 1, "glow": Vector3(0.35, 0.28, 0.08)})
	_def(TORCH, "Torch", K_SOLID, ["#ffd23a", "#ff9a1f", "#ff6a12", "#fff07a"], {"self": 1, "fuel": 60, "ign": 0.02, "glow": Vector3(7.0, 3.6, 1.2)})
	# an opened chest stays behind as a background decoration
	_def(OPENCHEST, "Opened Chest", K_SOLID, ["#6b4423", "#3a2416", "#e8b830", "#1a120c"], {})
	PLACE[OPENCHEST] = 0
	# a one-way platform (landings, walkways): solid to sand and water, but you and the foes
	# jump up through it and can drop down through it (down + jump)
	_def(SCAFFOLD, "Scaffold", K_SOLID, ["#a87442", "#8a5c32", "#bc864e", "#4a2e18"], {"fuel": 45, "ign": 0.012})
	SPAN[SCAFFOLD] = 20
	# props: furniture and town details stamped into the background (props.gd); each cell keeps its
	# palette colour. Harvesting one gives planks.
	_def(DECOR, "Furnishings", K_SOLID, ["#6b4423", "#3a2412", "#8f5f33", "#b07a44"], {"fuel": 50, "ign": 0.015})
	PLACE[DECOR] = 0
	BGDEBRIS[DECOR] = TIMBER
	# doors: walk into one (or press F) to open it, F again to close it; the open door is drawn by the
	# overlay, the closed one is cells that block like a wall
	_def(WOODDOOR, "Door", K_SOLID, ["#5a3a1e", "#7a4e28", "#9a6634", "#b98048"], {"hard": 1, "fuel": 60, "ign": 0.01})
	PLACE[WOODDOOR] = 0
	SPAN[WOODDOOR] = 40
	# the new biomes' plants and ground: giant mushrooms (caps glow faintly), fungal ground, dry grass
	_def(CAP, "Mushroom Cap", K_SOLID, ["#8a2a3a", "#b83a4a", "#d8586a", "#5a1a2a"], {"fuel": 25, "ign": 0.02, "glow": Vector3(0.012, 0.006, 0.016)})
	_def(STALK, "Mushroom Stalk", K_SOLID, ["#cfc4a8", "#b8ab8c", "#e4dcc4", "#9a8e72"], {"fuel": 30, "ign": 0.02})
	_def(MYCELIUM, "Mycelium", K_SOLID, ["#4a3a58", "#5e4a70", "#7a6290", "#3a2c46"], {"glow": Vector3(0.004, 0.002, 0.008)})
	_def(DRYGRASS, "Dry Grass", K_SOLID, ["#9a7a2a", "#c8a040", "#e0c060", "#7a5a1e"], {"fuel": 20, "ign": 0.05})
	_def(ROOT, "Roots", K_SOLID, ["#4a2e18", "#5a3820", "#6a4428", "#3e2614"], {"fuel": 60, "ign": 0.015})
	# star iron: no planet has it; it comes from the hearts of metallic asteroids
	_def(STARIRON, "Star Iron", K_SOLID, ["#8fa4c8", "#c4d4ee", "#64789e", "#eef4ff"], {"hard": 2, "self": 1, "glow": Vector3(0.25, 0.32, 0.5)})
	# each kind of planet's own ore (KIND_ORES says where it lies)
	_def(FIREOPAL, "Fire Opal", K_SOLID, ["#e8582a", "#ff9a3a", "#c8304a", "#ffd070"], {"hard": 2, "self": 1, "glow": Vector3(0.7, 0.25, 0.1)})
	_def(ABYSSPEARL, "Abyss Pearl", K_SOLID, ["#e4ecf4", "#c4d4ec", "#f4dcea", "#9cb8d8"], {"hard": 1, "self": 1, "glow": Vector3(0.3, 0.38, 0.5)})
	_def(SUNSTONE, "Sunstone", K_SOLID, ["#f0b030", "#ffd860", "#c88420", "#fff0a0"], {"hard": 2, "self": 1, "glow": Vector3(0.75, 0.55, 0.12)})
	_def(BOGIRON, "Bog Iron", K_SOLID, ["#7a4a2a", "#9a5e34", "#553220", "#b4743e"], {"hard": 1})
	_def(RIMECRYSTAL, "Rime Crystal", K_SOLID, ["#8ae8ff", "#c8f8ff", "#58bce8", "#ffffff"], {"hard": 2, "self": 1, "glow": Vector3(0.35, 0.75, 1.0)})
	_def(AMBER, "Amber", K_SOLID, ["#d88a20", "#f0a838", "#a86418", "#ffc860"], {"hard": 1, "self": 1, "glow": Vector3(0.35, 0.2, 0.04)})
	_def(SILVER, "Silver Ore", K_SOLID, ["#b8c0c8", "#e0e8f0", "#6e767e", "#ffffff"], {"hard": 2})
	# warded stone: the walls of dungeons, carved with faintly glowing runes. Too hard for any staff
	# but the Core Siphon, so a dungeon is explored through its halls, not dug around.
	_def(RUNESTONE, "Warded Stone", K_SOLID, ["#2c3044", "#353a52", "#3f4560", "#24283a"], {"hard": 4, "glow": Vector3(0.025, 0.045, 0.06)})
	# ingots (Smelter): kept in the satchel, not set down as blocks
	_def(COPPERBAR, "Copper Ingot", K_SOLID, ["#d8844a", "#f0a868", "#a85c2a", "#ffd0a0"], {"hard": 2})
	_def(WISPBAR, "Wisp Ingot", K_SOLID, ["#8a9cff", "#b8c4ff", "#5a64d8", "#e4e8ff"], {"hard": 2, "self": 1, "glow": Vector3(0.3, 0.35, 0.8)})
	PLACE[COPPERBAR] = 0
	PLACE[WISPBAR] = 0
	_def(HULL, "Hull Plating", K_SOLID, ["#5c6470", "#76808c", "#3e444e", "#9aa4ae"], {"hard": 2})
	_def(XENITE, "Xenite", K_SOLID, ["#7a3cc8", "#9cf05a", "#4a1e88", "#d8ffa0"], {"hard": 2, "self": 1, "glow": Vector3(0.45, 0.8, 0.3)})
	PLACE[XENITE] = 0
	_def(WISPCELL, "Wisp Cell", K_SOLID, ["#3c7ad8", "#7ec8ff", "#2a4ea8", "#e0f6ff"], {"hard": 1, "self": 1, "glow": Vector3(0.3, 0.6, 1.0)})
	PLACE[WISPCELL] = 0
	_def(VOIDESS, "Void Essence", K_SOLID, ["#5a2a9a", "#b070ff", "#2c1466", "#f2dcff"], {"hard": 1, "self": 1, "glow": Vector3(0.6, 0.35, 1.0)})
	PLACE[VOIDESS] = 0
	for kc in [[EMBERCORE, "Ember Core", ["#ff6a2a", "#ffb347", "#d23a10", "#fff0c0"], Vector3(1.0, 0.45, 0.15)],
			[TIDECORE, "Tide Core", ["#2a8cff", "#7ac8ff", "#1450c8", "#e0f6ff"], Vector3(0.25, 0.6, 1.0)],
			[SUNCORE, "Sun Core", ["#ffd23a", "#fff07a", "#e0a010", "#ffffff"], Vector3(1.0, 0.9, 0.4)],
			[MIRECORE, "Mire Core", ["#4a8a3a", "#8ad060", "#2a5a22", "#d8ffb0"], Vector3(0.4, 0.85, 0.3)],
			[RIMECORE, "Rime Core", ["#9ae8ff", "#d8faff", "#5ab8e0", "#ffffff"], Vector3(0.6, 0.9, 1.0)],
			[WILDCORE, "Wild Core", ["#e08a2a", "#ffd070", "#a85a14", "#fff2c8"], Vector3(0.95, 0.65, 0.25)],
			[CROWNCORE, "Crown Core", ["#c0c8e0", "#f0f4ff", "#8890b0", "#ffffff"], Vector3(0.85, 0.88, 1.0)],
			[ABYSSCORE, "Abyss Core", ["#3a2a8a", "#7a5aff", "#1a1050", "#e8deff"], Vector3(0.45, 0.3, 1.0)]]:
		_def(int(kc[0]), String(kc[1]), K_SOLID, kc[2], {"hard": 4, "self": 1, "glow": kc[3]})
		PLACE[int(kc[0])] = 0
	# (world-bound finds and workshop parts: only ever in the satchel)
	for rf in [[PHOENIXASH, "Phoenix Ash", ["#ff7a2a", "#ffc860", "#b83a10", "#fff2c0"]],
			[SIRENSCALE, "Siren Scale", ["#3ac8c0", "#9af0e0", "#1a7a8a", "#e8fff8"]],
			[MIRAGEGLASS, "Mirage Glass", ["#f0d890", "#fff6d0", "#c8a050", "#ffffff"]],
			[BOGLOTUS, "Bog Lotus", ["#e07aa8", "#ffc0d8", "#7a3a6a", "#9ad060"]],
			[EVERFROST, "Everfrost", ["#b8f0ff", "#ffffff", "#6ab0e0", "#e0fbff"]],
			[HEARTSAP, "Heartwood Sap", ["#e0a030", "#ffd878", "#8a5a18", "#fff0b0"]],
			[KINGSGILT, "Kingsgilt", ["#e8c050", "#fff0a0", "#a07820", "#ffffff"]],
			[LEVIINK, "Leviathan Ink", ["#3a2a7a", "#8a6aff", "#140c3a", "#d8ccff"]],
			[LENS, "Cut Lens", ["#a8e0f0", "#f0ffff", "#5a98b8", "#ffffff"]],
			[FRAME, "Runed Frame", ["#a87850", "#d8b088", "#6a4a30", "#9ab8ff"]],
			[THREAD, "Spellthread", ["#8a7aff", "#c8c0ff", "#4a3aa8", "#f0ecff"]],
			[SETTING, "Star Setting", ["#c8d0e8", "#ffffff", "#7a84a8", "#ffe890"]]]:
		_def(int(rf[0]), String(rf[1]), K_SOLID, rf[2], {"hard": 2})
		PLACE[int(rf[0])] = 0
	# (drawn foliage: leaves in every way but its look, which is each cell's own colour from foliage.gd)
	_def(FOLIAGE, "Foliage", K_SOLID, ["#2f7a32", "#37883a", "#29702c", "#3f9442"], {"fuel": 14, "ign": 0.09})
	PLACE[FOLIAGE] = 0
	_def(FOLIWOOD, "Drawn wood", K_SOLID, ["#75543b", "#6b4c35", "#7d5a40", "#704f38"], {"fuel": 70, "ign": 0.02})
	PLACE[FOLIWOOD] = 0
	_def(FOLIANIM, "Drawn flower", K_SOLID, ["#2f7a32", "#37883a", "#29702c", "#3f9442"], {"fuel": 14, "ign": 0.09})
	PLACE[FOLIANIM] = 0
	PLACE[TIMBER] = 0
	PLACE[LITTER] = 0
	PLACE[TREASURE] = 0
	# structural strength: how many cells a solid can reach sideways (or hang) from something
	# (a chest reaches further than its 8-cell width, so it never breaks in pieces: any part
	# resting on something holds the whole chest, and with nothing under it, it drops whole)
	# resting on the ground before it breaks loose. Stacking straight up is always fine.
	for kv in [[STONE, 40], [DEEPSTONE, 48], [MAGMAROCK, 56], [OBSIDIAN, 60], [CORE, 63], [DIRT, 10], [GRASS, 10],
			[ICE, 14], [FROST, 24], [WOOD, 16], [LEAF, 4], [FOLIAGE, 4], [FOLIANIM, 4], [FOLIWOOD, 16], [PLANK, 12], [BRICK, 24], [GLASS, 6], [CACTUS, 8],
			[SHROOM, 6], [CAP, 6], [STALK, 14], [MYCELIUM, 10], [DRYGRASS, 10], [MASONRY, 28], [MOSSBLOCK, 22], [SANDSTONE, 20], [TILE, 14], [TREASURE, 14], [TORCH, 4],
			[STARIRON, 40], [FIREOPAL, 30], [ABYSSPEARL, 20], [SUNSTONE, 30], [BOGIRON, 24], [RIMECRYSTAL, 26], [AMBER, 18], [SILVER, 40]]:
		SPAN[kv[0]] = kv[1]
	for kv in [[STONE, GRAVEL], [DEEPSTONE, GRAVEL], [MAGMAROCK, GRAVEL], [BRICK, GRAVEL], [MASONRY, GRAVEL],
			[MOSSBLOCK, GRAVEL], [TILE, GRAVEL], [SANDSTONE, SAND], [WOOD, TIMBER], [PLANK, TIMBER], [LEAF, LITTER], [FOLIAGE, LITTER], [FOLIANIM, LITTER], [FOLIWOOD, TIMBER],
			[CACTUS, LITTER], [ICE, SNOW], [GLASS, AIR], [TORCH, AIR], [MYCELIUM, DIRT], [DRYGRASS, DIRT]]:
		DEBRIS[kv[0]] = kv[1]
	for kv in [[WOOD, TIMBER], [PLANK, TIMBER], [LEAF, LITTER], [FOLIAGE, LITTER], [FOLIANIM, LITTER], [FOLIWOOD, TIMBER], [CACTUS, LITTER], [SHROOM, LITTER], [CAP, LITTER], [STALK, TIMBER], [DRYGRASS, LITTER], [CRYSTAL, GRAVEL],
			[ICE, SNOW], [EMBER, GRAVEL], [MASONRY, GRAVEL], [MOSSBLOCK, GRAVEL], [BRICK, GRAVEL], [STONE, GRAVEL],
			[SANDSTONE, SAND], [TILE, GRAVEL], [OBSIDIAN, GRAVEL]]:
		BGDEBRIS[kv[0]] = kv[1]
	set_geometry(RS0)

## Lays out the shells for a planet of mean surface radius `rs`. The surface shell gets as many
## columns as fit square cells at the surface (a multiple of 64, so every shell inward halves evenly).
func set_geometry(rs: float, atmo := ATMO_BASE) -> void:
	RS0 = rs
	ATMO = atmo
	R_TOP = rs + ATMO
	R_SPACE = R_TOP + ORBIT_ROWS
	ROWS = int(R_TOP - R_IN)
	NS = int(round(TAU * rs / 64.0)) * 64
	var top := _even(R_TOP - (rs + SURF_HALF))
	var bot := _even(R_TOP - (rs - SURF_HALF))
	var shells := [[top, bot, NS]]            # [first row, end row, columns]
	# inward: thin shells, each as many columns as make its cells square at its middle, but never more
	# than SEAM_STEP fewer than the shell above (so a seam is a ~2% step, too little to see: where the
	# surface shell's narrowed cells meet them, they drift back to square over several shells); near
	# the heart the radius falls so fast that the step has to be bigger
	var y := bot
	var n := NS
	while y < ROWS:
		var r := R_TOP - float(y)
		var t := maxi(8, _even(r * SEAM_STEP * 0.75))
		if y + t >= ROWS - 8:
			t = ROWS - y
		var cap := maxf(SEAM_STEP, 1.25 * float(t) / r)
		var want := TAU * (r - float(t) * 0.5)
		var nb := _r16(clampf(want, float(n) * (1.0 - cap), float(n) * 0.998))
		if nb >= n:
			nb = n - 16
		shells.append([y, y + t, nb])
		y += t
		n = nb
	# outward, the same up to the orbit band's ceiling
	y = top
	n = NS
	var up := []
	while y > -ORBIT_ROWS:
		var r2 := R_TOP - float(y)
		var t2 := maxi(8, _even(r2 * SEAM_STEP * 0.75))
		if y - t2 <= -ORBIT_ROWS + 8:
			t2 = y + ORBIT_ROWS
		var cap2 := maxf(SEAM_STEP, 1.25 * float(t2) / r2)
		var want2 := TAU * (r2 + float(t2) * 0.5)
		var na := _r16(clampf(want2, float(n) * 1.002, float(n) * (1.0 + cap2)))
		if na <= n:
			na = n + 16
		up.append([y - t2, y, na])
		y -= t2
		n = na
	up.reverse()
	shells = up + shells
	SURF = up.size()
	SH_Y0 = []
	SH_Y1 = []
	SH_N = []
	for sh in shells:
		SH_Y0.append(int(sh[0]))
		SH_Y1.append(int(sh[1]))
		SH_N.append(int(sh[2]))
	NSH = SH_N.size()
	SURF_Y0 = int(SH_Y0[SURF])
	SURF_Y1 = int(SH_Y1[SURF])
	SH_OFF = []
	var off := 0
	for k in NSH:
		SH_OFF.append(off)
		off += (int(SH_Y1[k]) - int(SH_Y0[k])) * int(SH_N[k])
	SH_OFF.append(off)

func _even(v: float) -> int:
	return int(round(v * 0.5)) * 2

func _r16(v: float) -> int:
	return int(round(v / 16.0)) * 16

## the shell holding a row (rows outside the planet's cells: the nearest shell)
func shell_of_row(row: int) -> int:
	var lo := 0
	var hi := NSH - 1
	while lo < hi:
		var mid := (lo + hi + 1) / 2
		if row >= int(SH_Y0[mid]):
			lo = mid
		else:
			hi = mid - 1
	return lo

## the shell just outward of shell s, or -1 at the orbit band's ceiling
func shell_above(s: int) -> int:
	return s - 1

## the shell just inward of shell s, or -1 at the heart
func shell_below(s: int) -> int:
	return s + 1 if s + 1 < NSH else -1

var anchor_c := 0             # the surface column stamps and cell lookups near you are centred on

## A stamp's column k (counted from its anchor column `ax`, of an anchor `aw` wide) in row `row`:
## the cell of that row's shell, one cell per blueprint column, centred on the anchor's middle
## (GLSL stampX does the same). In the surface shell it is column ax + k.
func stamp_x(row: int, ax: int, aw: int, k: int) -> int:
	var n: int = SH_N[shell_of_row(row)]
	return posmod(stamp_left(n, ax, aw) + k, n)

## the stamp's left edge (k = 0) in a shell of n columns: the cell nearest half its width left of
## the anchor's middle (GLSL stampLeft); column ax itself in the surface shell
func stamp_left(n: int, ax: int, aw: int) -> int:
	return ((2 * posmod(ax, NS) + aw) * n + (1 - aw) * NS + 2 * NS * aw) / (2 * NS) - aw

## where that cell's middle is
func stamp_pos(row: int, ax: int, aw: int, k: int) -> Vector2:
	var n: int = SH_N[shell_of_row(row)]
	var a := (float(posmod(stamp_left(n, ax, aw) + k, n)) + 0.5) / float(n) * TAU
	return Vector2(cos(a), sin(a)) * (R_TOP - (float(row) + 0.5))

## the cell holding world point p, as (stamp column k from the anchor, row)
func stamp_k(p: Vector2, ax: int, aw: int) -> Vector2i:
	var row := int(floor(R_TOP - p.length()))
	var s := shell_of_row(row)
	var n: int = SH_N[s]
	var x := int(fposmod(atan2(p.y, p.x), TAU) / TAU * float(n))
	var k := posmod(x - stamp_left(n, ax, aw), n)
	if k > n / 2:
		k -= n                                 # (the nearer way round)
	return Vector2i(k, row)

## a surface column's offset from an anchor, the short way round
func k_of(col: int, ax: int) -> int:
	var k := posmod(col - ax, NS)
	return k - NS if k > NS / 2 else k

## the column in shell `to` (next to shell `from`) over column x of shell `from`: the cell whose
## middle is nearest to x's middle (GLSL colTo does the same)
func col_to(from: int, to: int, x: int) -> int:
	return ((2 * x + 1) * int(SH_N[to])) / (2 * int(SH_N[from]))

## The shell table the shaders read (binding 10, common.comp SH_Y0(s) etc.): the planet's geometry,
## then (first row, end row, columns, offset) per shell, and one more entry whose offset is the total. A buffer, not constant
## arrays in the shaders: with ~50 shells, indexing constant arrays per cell made the GPU copy them
## for every cell (the simulation ran ten times slower).
func shell_table() -> PackedByteArray:
	# first the planet's geometry, two vec4 (common.comp R_TOP, RS0, R_SPACE, ROWS; NSH, SURF, NS)
	var head := PackedFloat32Array([R_TOP, RS0, R_SPACE, float(ROWS), float(NSH), float(SURF), float(NS), 0.0])
	var t := PackedInt32Array()
	for k in NSH:
		t.append(int(SH_Y0[k]))
		t.append(int(SH_Y1[k]))
		t.append(int(SH_N[k]))
		t.append(int(SH_OFF[k]))
	for v in [ROWS, ROWS, 0, int(SH_OFF[NSH])]:
		t.append(v)
	var out := head.to_byte_array()
	out.append_array(t.to_byte_array())
	return out

## the index of a cell (row, surface column, placed as a stamp anchored at `ax` / `aw`: by default the
## one near you) in the world buffer as read back (read_world; the background layer follows the
## cells); 0 outside the planet's cells
func raw_idx(row: int, col: int, ax := -1, aw := 1) -> int:
	if row < -ORBIT_ROWS or row >= ROWS:
		return 0
	var s := shell_of_row(row)
	var a := anchor_c if ax < 0 else ax
	return int(SH_OFF[s]) + (row - int(SH_Y0[s])) * int(SH_N[s]) + stamp_x(row, a, aw, k_of(col, a))

## a column of the surface shell (blueprints, the surface table) in shell s
func col_in(s: int, c: int) -> int:
	return ((2 * c + 1) * int(SH_N[s])) / (2 * NS)

## the row of a cell at radius r (negative in the orbit band)
func row_at(r: float) -> int:
	return int(floor(R_TOP - r))

func _def(id: int, nm: String, kind: int, cols: Array, o: Dictionary) -> void:
	KIND[id] = kind
	DENS[id] = int(o.get("dens", 0))
	HARD[id] = int(o.get("hard", 0))
	FUEL[id] = int(o.get("fuel", 0))
	IGN[id] = float(o.get("ign", 0.0))
	SELF[id] = int(o.get("self", 0))
	ALPHA[id] = float(o.get("alpha", 1.0))
	GLOW[id] = o.get("glow", Vector3.ZERO)
	NAMES[id] = nm
	# store the four colours as a ramp from darkest to lightest (used for 16-bit style shading)
	var ramp := []
	for k in 4:
		ramp.append(Color.html(cols[k % cols.size()]))
	ramp.sort_custom(func(a, b): return a.get_luminance() < b.get_luminance())
	for k in 4:
		var c: Color = ramp[k]
		PAL[id * 4 + k] = (int(c.r8) << 16) | (int(c.g8) << 8) | int(c.b8)
	COLOR[id] = Color.html(cols[0])
	var collect := kind != K_EMPTY and kind != K_GAS and kind != K_FIRE
	COLLECT[id] = 1 if collect else 0
	PLACE[id] = 1 if collect else 0

func total_cells() -> int:
	return SH_OFF[NSH]

## GLSL constants injected in front of every compute shader.
func glsl_prefix() -> String:
	var s := "#version 450\n#define NM %d\n#define TAU 6.28318530718\n" % NM
	# (the planet's own geometry, R_TOP, NS, the shells..., is in the shell table, not here: the
	# shaders are then the same for every planet and a planet of another size needs no new compile)
	s += "#define R_IN %.1f\n#define ORBIT_ROWS %d\n" % [R_IN, ORBIT_ROWS]
	s += "#define CNT %du\n" % CNT
	for cn in ["C_HARD", "C_PLACED", "C_FALL_N", "C_FALL_MAX", "C_CHEST_OPEN", "C_CHEST", "C_CREAK_N", "C_CREAK", "C_FOG", "C_FELL_N", "C_FELL", "C_TREASURE"]:
		s += "#define %s %du\n" % [cn, get(cn)]
	s += "#define K_EMPTY 0u\n#define K_SOLID 1u\n#define K_POWDER 2u\n#define K_LIQUID 3u\n#define K_GAS 4u\n#define K_FIRE 5u\n"
	for id in MAT_NAMES:
		s += "#define M_%s %du\n" % [MAT_NAMES[id], id]
	var dp := []
	for k in 64:
		var c := Color.html(Props.PALETTE[k % Props.PALETTE.size()])
		dp.append("vec3(%.4f, %.4f, %.4f)" % [c.r, c.g, c.b])
	s += "const vec3 DECOR_PAL[64] = vec3[64](%s);\n" % ", ".join(dp)
	s += Foliage.glsl()
	s += "const uint KIND[NM] = uint[NM](%s);\n" % _join_u(KIND)
	s += "const uint DENS[NM] = uint[NM](%s);\n" % _join_u(DENS)
	s += "const uint HARD[NM] = uint[NM](%s);\n" % _join_u(HARD)
	s += "const uint FUEL[NM] = uint[NM](%s);\n" % _join_u(FUEL)
	s += "const uint SELFL[NM] = uint[NM](%s);\n" % _join_u(SELF)
	s += "const uint COLLECT[NM] = uint[NM](%s);\n" % _join_u(COLLECT)
	s += "const float IGN[NM] = float[NM](%s);\n" % _join_f(IGN)
	s += "const float ALPHA[NM] = float[NM](%s);\n" % _join_f(ALPHA)
	var g := []
	for v in GLOW:
		g.append("vec3(%.4f,%.4f,%.4f)" % [v.x, v.y, v.z])
	s += "const vec3 GLOW[NM] = vec3[NM](%s);\n" % ", ".join(g)
	s += "const uint PAL[%d] = uint[%d](%s);\n" % [NM * 4, NM * 4, _join_u(PAL)]
	s += "const uint SPAN[NM] = uint[NM](%s);\n" % _join_u(SPAN)
	s += "const uint DEBRIS[NM] = uint[NM](%s);\n" % _join_u(DEBRIS)
	s += "const uint BGDEBRIS[NM] = uint[NM](%s);\n" % _join_u(BGDEBRIS)
	var bh := []
	for k in 32:
		bh.append(str(BEHIND[k]) + "u" if k < BEHIND.size() else "0u")
	s += "const uint BEHIND[32] = uint[32](%s);\n" % ", ".join(bh)
	return s

## The back walls a piece of furniture can stand in front of. Furniture is stamped into the
## background layer, and each of its cells remembers which of these walls is behind it (an index,
## in background bits 22-23 and 28-30), so when the piece burns, is taken whole or broken up for
## planks, the wall behind it is still there: furniture is a layer in front of the wall. 0 is none.
func behind_index(m: int) -> int:
	return maxi(BEHIND.find(m), 0)

func _join_i(a) -> String:
	var p := []
	for v in a:
		p.append(str(int(v)))
	return ", ".join(p)

func _join_u(a) -> String:
	var p := []
	for v in a:
		p.append(str(int(v)) + "u")
	return ", ".join(p)

func _join_f(a) -> String:
	var p := []
	for v in a:
		p.append("%.4f" % float(v))
	return ", ".join(p)

# ---------------------------------------------------------------- biomes ----
# flora: 0 none, 1 trees, 2 pines, 3 cactus, 4 reeds, 5 dead trees, 6 kelp, 7 jungle, 8 acacia, 9 giant mushrooms,
#   10 the deep sea floor; and each kind of world's own biome's (26 Nov): 11 basalt columns, 12 kelp forests and palm
#   bars, 13 salt pillars, 14 mangroves, 15 ice crystal spires, 16 elder trees and ferns, 17 flowers and hedgerows
# (a planet has at most 8 biomes: their parameters fill P.p[8..23])
# ug (underground): 0 fungal, 1 crystal, 2 ice, 3 ember
# flags: 1 snowcap, 2 pond, 4 lava lake, 8 spawn ok
const BIOMES := {
	"forest": {"name": "Whisperwood", "under": "Glowroot Caverns", "off": 0.0, "amp": 14.0, "top": GRASS, "topD": 1, "sub": DIRT, "subD": 12, "weather": "rain", "flora": 1, "ug": 0, "flags": 8},
	"desert": {"name": "Sunscar Dunes", "under": "Prism Hollows", "off": 14.0, "amp": 9.0, "top": SAND, "topD": 5, "sub": SAND, "subD": 14, "weather": "clear", "flora": 3, "ug": 1, "flags": 8},
	"marsh": {"name": "Murkfen Bog", "under": "Glowroot Caverns", "off": 22.0, "amp": 4.0, "top": MUD, "topD": 3, "sub": DIRT, "subD": 8, "weather": "rain", "flora": 4, "ug": 0, "flags": 2 | 8},
	"mountain": {"name": "Greyspire Peaks", "under": "Frostvein Grottos", "off": -75.0, "amp": 48.0, "top": STONE, "topD": 0, "sub": STONE, "subD": 0, "weather": "snow", "flora": 2, "ug": 2, "flags": 1},
	"tundra": {"name": "Rimefrost Steppe", "under": "Frostvein Grottos", "off": -6.0, "amp": 8.0, "top": SNOW, "topD": 3, "sub": DIRT, "subD": 8, "weather": "snow", "flora": 2, "ug": 2, "flags": 8},
	"ashland": {"name": "Cinderwaste", "under": "Smoldering Vaults", "off": 6.0, "amp": 20.0, "top": ASH, "topD": 4, "sub": STONE, "subD": 0, "weather": "ash", "flora": 5, "ug": 3, "flags": 4},
	"jungle": {"name": "Thornvine Jungle", "under": "Glowroot Caverns", "off": 4.0, "amp": 16.0, "top": GRASS, "topD": 1, "sub": MUD, "subD": 10, "weather": "rain", "flora": 7, "ug": 0, "flags": 2 | 8},
	"savanna": {"name": "Goldgrass Savanna", "under": "Prism Hollows", "off": 8.0, "amp": 6.0, "top": DRYGRASS, "topD": 1, "sub": DIRT, "subD": 10, "weather": "clear", "flora": 8, "ug": 1, "flags": 8},
	"grove": {"name": "Mirecap Grove", "under": "Glowroot Caverns", "off": 2.0, "amp": 11.0, "top": MYCELIUM, "topD": 2, "sub": DIRT, "subD": 10, "weather": "rain", "flora": 9, "ug": 0, "flags": 8},
	"ocean": {"name": "Drowned Shelf", "under": "Abyssal Grottos", "off": 62.0, "amp": 18.0, "top": SAND, "topD": 3, "sub": SAND, "subD": 8, "weather": "rain", "flora": 6, "ug": 0, "flags": 0},
	# a deep ocean world's sea floor, hundreds of cells down (user, 23 Nov: "are there super deep ocean worlds?")
	"giant": {"name": "The Cloud Sea", "under": "The Crushing Deep", "off": 560.0, "amp": 30.0, "top": GRAVEL, "topD": 3, "sub": STONE, "subD": 20, "weather": "rain", "flora": 5, "ug": 3, "flags": 0},
	# a dying star's (26 Nov): rafts of slag crust (basalt columns on them) on a sea of molten light (flags 16: the
	# sea is lava), and the molten sea itself over a floor of obsidian
	"slag": {"name": "Slag Crust", "under": "The Furnace", "off": -4.0, "amp": 9.0, "top": MAGMAROCK, "topD": 4, "sub": DEEPSTONE, "subD": 30, "weather": "ash", "flora": 11, "ug": 3, "flags": 8 | 16},
	"corona": {"name": "The Molten Sea", "under": "The Furnace", "off": 90.0, "amp": 16.0, "top": OBSIDIAN, "topD": 3, "sub": MAGMAROCK, "subD": 20, "weather": "ash", "flora": 0, "ug": 3, "flags": 16},
	# a black hole's Hollow (26 Nov): the rifts between the shards of the worlds it swallowed, their floor far down
	# in the dark
	"rift": {"name": "The Rift", "under": "The Unmaking", "off": 560.0, "amp": 30.0, "top": OBSIDIAN, "topD": 3, "sub": DEEPSTONE, "subD": 20, "weather": "clear", "flora": 0, "ug": 1, "flags": 0},
	"abyss": {"name": "The Abyss", "under": "Hadal Vaults", "off": 430.0, "amp": 26.0, "top": GRAVEL, "topD": 2, "sub": SAND, "subD": 10, "weather": "rain", "flora": 10, "ug": 1, "flags": 0},
	# each kind of world's own biome (user, 26 Nov: "do other worlds have unique biomes and unique enemies?"; chose
	# Basalt Columns, Kelp Isles, Salt Flats, Sunken Mangroves, Crystal Fields, Elder Canopy, Flower Meadows, each with a
	# guardian). Made of the materials there are (world materials are full at 64): their look is their plants
	# (gen.comp flora 11-17) and render.comp's touches by flora (salt-white crust, flowers, glowing fissures and snow)
	"basalt": {"name": "Basalt Columns", "under": "Smoldering Vaults", "off": 2.0, "amp": 16.0, "top": DEEPSTONE, "topD": 0, "sub": STONE, "subD": 0, "weather": "ash", "flora": 11, "ug": 3, "flags": 0},
	"kelp": {"name": "Kelp Isles", "under": "Abyssal Grottos", "off": 34.0, "amp": 16.0, "top": SAND, "topD": 3, "sub": SAND, "subD": 8, "weather": "rain", "flora": 12, "ug": 0, "flags": 0},
	"saltflats": {"name": "Saltglass Flats", "under": "Prism Hollows", "off": 16.0, "amp": 1.5, "top": SANDSTONE, "topD": 2, "sub": SAND, "subD": 12, "weather": "clear", "flora": 13, "ug": 1, "flags": 8},
	"mangrove": {"name": "Sunken Mangroves", "under": "Glowroot Caverns", "off": 18.0, "amp": 3.0, "top": MUD, "topD": 3, "sub": DIRT, "subD": 8, "weather": "rain", "flora": 14, "ug": 0, "flags": 2 | 8},
	"crystalfields": {"name": "Crystal Fields", "under": "Frostvein Grottos", "off": -4.0, "amp": 7.0, "top": SNOW, "topD": 3, "sub": DIRT, "subD": 8, "weather": "snow", "flora": 15, "ug": 2, "flags": 8},
	"elder": {"name": "Elder Canopy", "under": "Glowroot Caverns", "off": 0.0, "amp": 16.0, "top": GRASS, "topD": 1, "sub": DIRT, "subD": 14, "weather": "rain", "flora": 16, "ug": 0, "flags": 8},
	"meadow": {"name": "Flower Meadows", "under": "Glowroot Caverns", "off": 6.0, "amp": 5.0, "top": GRASS, "topD": 1, "sub": DIRT, "subD": 10, "weather": "rain", "flora": 17, "ug": 0, "flags": 8},
}

## Where the planets hang (world units, the home planet of the system at the centre): space travel
## flies between them. Each further round of five planets lies far off along x. The classic system
## (world_seed 0, the test mode) uses SYSTEM; every game's own system is grown from its seed.
const SYSTEM := [Vector2(0, 0), Vector2(-52000, 18000), Vector2(41000, 47000), Vector2(66000, -24000), Vector2(-30000, -61000)]

## ---- the galaxy (user, 22 Nov: "eventually i want space to be infinite with content in space") ----
## Every round of five planets is a star system, and the systems lie without end on a jittered grid
## SYS_GAP apart, numbered outward in a square spiral from the first (system r holds planets 5r..5r+4,
## so a Core Drive's reach, index + 1, leads on to the next system out). Galaxy positions are kept as
## pairs of doubles (`planet_g`, `system_g`): a Vector2 is single precision, a cell off a few million
## cells out; `g_rel` gives one point relative to another exactly, and space.gd keeps its origin near
## you (its `org`), so nothing on screen ever needs a big number.
const SYS_GAP := 600000.0
const SYS_JITTER := 0.28
var _sys_cache := {}

## the grid cell of system r: 0 at (0, 0), then round and round outward
func spiral_cell(r: int) -> Vector2i:
	if r <= 0:
		return Vector2i.ZERO
	var k := int(ceil((sqrt(float(r + 1)) - 1.0) * 0.5))
	while (2 * k + 1) * (2 * k + 1) <= r:
		k += 1
	while k > 1 and (2 * k - 1) * (2 * k - 1) > r:
		k -= 1
	var i := r - (2 * k - 1) * (2 * k - 1)
	var side := 2 * k
	var s := i / side
	var o := i % side
	match s:
		0: return Vector2i(k, -k + 1 + o)
		1: return Vector2i(k - 1 - o, k)
		2: return Vector2i(-k, k - 1 - o)
	return Vector2i(-k + 1 + o, -k)

## the system in grid cell c (the inverse of spiral_cell)
func spiral_index(c: Vector2i) -> int:
	var k := maxi(absi(c.x), absi(c.y))
	if k == 0:
		return 0
	var base := (2 * k - 1) * (2 * k - 1)
	var side := 2 * k
	if c.x == k and c.y > -k:
		return base + (c.y + k - 1)
	if c.y == k and c.x < k:
		return base + side + (k - 1 - c.x)
	if c.x == -k and c.y < k:
		return base + 2 * side + (k - 1 - c.y)
	return base + 3 * side + (c.x + k - 1)

## where system r lies (its first planet), in galaxy cells, as doubles
func system_g(r: int) -> PackedFloat64Array:
	var key := "%d:%d" % [world_seed, r]
	if _sys_cache.has(key):
		return _sys_cache[key]
	var out := PackedFloat64Array([0.0, 0.0])
	if r > 0:
		var c := spiral_cell(r)
		var jr := RandomNumberGenerator.new()
		jr.seed = hash([world_seed, r, 5])
		out[0] = (float(c.x) + jr.randf_range(-SYS_JITTER, SYS_JITTER)) * SYS_GAP
		out[1] = (float(c.y) + jr.randf_range(-SYS_JITTER, SYS_JITTER)) * SYS_GAP
	_sys_cache[key] = out
	return out

## ---- exotic worlds (user, 23 Nov: "different types of planets ... with different mysteries to solve, along
## with different hazards to traverse to get to" them; chose: optional, big rewards). A system's exotics are
## planets beside its round of five, numbered EXOTIC + r * EXO_SLOTS + k (so `index / 5` means nothing for
## them: use `system_of`). Each is reached through its barrier (BARRIERS, space.gd `reachable`). The first kind: the deep ocean world ("abyss": a sea hundreds of cells deep, a maelstrom round
## it that only the Tempest Keel rides out, and a sunken mystery at the bottom). Every system's first has one;
## the others half the time. The second (user, 24 Nov: "maybe some gas giants with no ground or only clouds"):
## the gas giant ("giant": slot 1; islands of rock floating over a sea of cloud with no ground to be found, the
## crushing depths under it, a Thunderhead round it that only the Storm Lattice grounds, and five beacons to
## light at once). Every system's first has one; the others two times in five. The third (26 Nov, the roadmap's
## "stars (a heat shield to land)"): a dying star ("star": slot 2; rafts of slag crust on a sea of molten light,
## solar flares that sear everything under the open sky, a corona that only the Heat Shield passes, and the Sun
## Relay: lenses to turn until the well's light reaches the sanctum). The fourth: a black hole ("void": slot 3;
## inside its horizon the Hollow, shards of the worlds it swallowed over rifts that unmake you, five echo shrines
## whose guardians' echoes give up their shards, and the Singularity Gate). Every system's first has both; the
## others a star one time in three, a black hole one in four.
const EXOTIC := 100000
const EXO_SLOTS := 8

## ---- BARRIERS round the planets (user, 24 Nov: "only gate the planets in types not individually ... if you
## have the item to traverse storms it unlocks all storm covered planets"; chose: by planet kind, keep it
## procedural and thematic). A kind with none ("") is open to the skiff alone. Each barrier's key is a Travel
## recipe (an `items` key): forged once, it opens every planet behind that kind of barrier, in every system.
## space.gd `_storm` gives each its own way of keeping you out (all of them throw you back; a storm belt
## strikes with lightning, a radiation belt burns through the hull, a shard ring holes it, a maelstrom spins
## you round and out) and `_draw_belts` its own look. A new kind of planet names its barrier in KIND_BARRIER.
const BARRIERS := {
	"storm": {"name": "storm belt", "key": "lattice", "key_name": "Storm Lattice", "col": Color(0.55, 0.75, 1.0),
		"tell": "is wrapped in a storm belt of lightning and gales"},
	"radiation": {"name": "radiation belt", "key": "radward", "key_name": "Radiation Ward", "col": Color(0.72, 1.0, 0.42),
		"tell": "is wrapped in a radiation belt whose light burns through a hull"},
	"shards": {"name": "shard ring", "key": "rimeprow", "key_name": "Rime Prow", "col": Color(0.82, 0.92, 1.0),
		"tell": "is ringed by tumbling shards of ice and rock that hole a hull"},
	"maelstrom": {"name": "maelstrom", "key": "keel", "key_name": "Tempest Keel", "col": Color(0.3, 0.7, 0.8),
		"tell": "spins inside a maelstrom that hurls you round and out"},
	"corona": {"name": "corona", "key": "heatshield", "key_name": "Heat Shield", "col": Color(1.0, 0.62, 0.22),
		"tell": "burns inside a corona of fire that sears through any hull"},
	"horizon": {"name": "event horizon", "key": "voidanchor", "key_name": "Void Anchor", "col": Color(0.7, 0.45, 1.0),
		"tell": "pulls everything that comes near into its horizon and tears it apart"},
}
const KIND_BARRIER := {"temperate": "", "wild": "", "realm": "", "marsh": "", "ocean": "storm", "giant": "storm",
	"volcanic": "radiation", "desert": "radiation", "frozen": "shards", "abyss": "maelstrom",
	"star": "corona", "void": "horizon"}
const OPEN_KINDS := ["wild", "realm", "marsh"]      # (the kinds a first system always has one of: `_planet_kind`)

## what kind planet i of this journey's world is (no planet is made for it)
func planet_kind(i: int) -> String:
	if i >= EXOTIC:
		return exotic_kind(i)
	if world_seed == 0:
		return ["temperate", "volcanic", "ocean", "desert", "marsh"][i % 5]
	return _planet_kind(world_seed, i)

## the barrier round planet i ("" none)
func barrier_of(i: int) -> String:
	return String(KIND_BARRIER.get(planet_kind(i), ""))
func is_exotic(i: int) -> bool:
	return i >= EXOTIC

func system_of(i: int) -> int:
	return (i - EXOTIC) / EXO_SLOTS if i >= EXOTIC else i / SYSTEM.size()

var _exo_of := {}             # (world seed, system) -> its exotics: asked for every frame by space and the chart
var _exo_at := {}             # (world seed, planet) -> an exotic's place: each one is worked out from the ones before
func exotics_of(r: int) -> Array:
	if r == 0:
		return [EXOTIC, EXOTIC + 1, EXOTIC + 2, EXOTIC + 3]
	var ck := Vector2i(world_seed, r)
	if _exo_of.has(ck):
		return _exo_of[ck]
	var got := _exotics_of(r)
	if _exo_of.size() > 4096:
		_exo_of.clear()
	_exo_of[ck] = got
	return got

func _exotics_of(r: int) -> Array:
	var er := RandomNumberGenerator.new()
	er.seed = hash([world_seed, r, 41])
	var out := [EXOTIC + r * EXO_SLOTS] if er.randf() < 0.5 else []
	var gr := RandomNumberGenerator.new()          # (its own draw: the deep ocean worlds stay where they were)
	gr.seed = hash([world_seed, r, 49])
	if gr.randf() < 0.4:
		out.append(EXOTIC + r * EXO_SLOTS + 1)
	var sr := RandomNumberGenerator.new()          # (each kind its own draw)
	sr.seed = hash([world_seed, r, 59])
	if sr.randf() < 0.34:
		out.append(EXOTIC + r * EXO_SLOTS + 2)
	var vr := RandomNumberGenerator.new()
	vr.seed = hash([world_seed, r, 61])
	if vr.randf() < 0.25:
		out.append(EXOTIC + r * EXO_SLOTS + 3)
	return out

## every planet of system r: its round of five, then its exotics
func planets_of(r: int) -> Array:
	var out := []
	for k in SYSTEM.size():
		out.append(r * SYSTEM.size() + k)
	out.append_array(exotics_of(r))
	return out

const EXO_KINDS := ["abyss", "giant", "star", "void"]
func exotic_kind(i: int) -> String:
	if i < EXOTIC:
		return ""
	return String(EXO_KINDS[mini(posmod(i - EXOTIC, EXO_SLOTS), EXO_KINDS.size() - 1)])

## which of eight ways `to` lies from `from`, in the frame of the ground under `from` (0 along main's basis_r,
## 2 straight up, 4 the other way along, 6 straight down): a dying star's sun lenses (mystery.gd "lenses")
static func octant(from: Vector2, to: Vector2) -> int:
	var a := atan2(from.y, from.x)
	var up := Vector2(cos(a), sin(a))
	var r := Vector2(sin(a), -cos(a))
	var d := to - from
	var ang := atan2(d.dot(up), d.dot(r))
	return posmod(int(round(ang / (PI / 4.0))), 8)

## how far (radians, signed) the way to `to` lies from the middle of its eighth
static func octant_off(from: Vector2, to: Vector2) -> float:
	var a := atan2(from.y, from.x)
	var up := Vector2(cos(a), sin(a))
	var r := Vector2(sin(a), -cos(a))
	var d := to - from
	var ang := atan2(d.dot(up), d.dot(r))
	return ang - round(ang / (PI / 4.0)) * (PI / 4.0)

## the way eighth f points from p (a unit vector)
static func octant_dir(p: Vector2, f: int) -> Vector2:
	var a := atan2(p.y, p.x)
	var up := Vector2(cos(a), sin(a))
	var r := Vector2(sin(a), -cos(a))
	var t := float(f) * PI / 4.0
	return r * cos(t) + up * sin(t)

## an exotic's place in its system: 92-118 thousand cells from the first planet, on the bearing farthest from
## the others (so no journey toward it begins by another)
func _exotic_local(i: int) -> Vector2:
	var ck := Vector2i(world_seed, i)
	if _exo_at.has(ck):
		return _exo_at[ck]
	var got := _exotic_local_now(i)
	if _exo_at.size() > 4096:
		_exo_at.clear()
	_exo_at[ck] = got
	return got

func _exotic_local_now(i: int) -> Vector2:
	var r := system_of(i)
	var xr := RandomNumberGenerator.new()
	xr.seed = hash([world_seed, i, 43])
	var d := xr.randf_range(92000.0, 118000.0)
	var a0 := xr.randf() * TAU
	var best := Vector2.ZERO
	var best_d := -1.0
	for q in 36:
		var a := a0 + float(q) / 36.0 * TAU
		var p := Vector2(cos(a), sin(a)) * d
		var md := 1e12
		for k in SYSTEM.size():
			md = minf(md, p.distance_to(planet_local(r * SYSTEM.size() + k)))
		# (a later exotic keeps clear of the ones before it in its system; the first is placed as it always was)
		for k2 in posmod(i - EXOTIC, EXO_SLOTS):
			var j := EXOTIC + r * EXO_SLOTS + k2
			if exotics_of(r).has(j):
				md = minf(md, p.distance_to(_exotic_local(j)) * 0.6)
		if md > best_d:
			best_d = md
			best = p
	return best

## planet i's place in its system, from the system's first planet
func planet_local(i: int) -> Vector2:
	if i >= EXOTIC:
		return _exotic_local(i)
	var k := i % SYSTEM.size()
	if world_seed == 0 or k == 0:
		return SYSTEM[k] if world_seed == 0 else Vector2.ZERO
	# this game's round: the planets spread round the home one, each at its own distance
	var prng := RandomNumberGenerator.new()
	prng.seed = hash([world_seed, i / SYSTEM.size(), 11])
	var a0 := prng.randf() * TAU
	var p := Vector2.ZERO
	for q in range(1, SYSTEM.size()):
		var a := a0 + float(q - 1) / float(SYSTEM.size() - 1) * TAU + prng.randf_range(-0.35, 0.35)
		var d := prng.randf_range(46000.0, 74000.0)
		if q == k:
			p = Vector2(cos(a), sin(a)) * d
	return p

## planet i in galaxy cells (doubles)
func planet_g(i: int) -> PackedFloat64Array:
	var sg := system_g(system_of(i))
	var l := planet_local(i)
	return PackedFloat64Array([sg[0] + l.x, sg[1] + l.y])

## a - b, exactly (both galaxy points as doubles), as a Vector2
func g_rel(a: PackedFloat64Array, b: PackedFloat64Array) -> Vector2:
	return Vector2(a[0] - b[0], a[1] - b[1])

## planet i in galaxy cells as a Vector2 (single precision: only exact near the first system; use
## planet_g and g_rel for anything far out)
func planet_pos(i: int) -> Vector2:
	var g := planet_g(i)
	return Vector2(g[0], g[1])

## ---- the planets ----
## Every planet is half as wide again as the first designs (PLANET_SCALE). The classic system is
## the hand-made table (PLANETS: the test mode plays it, so its checks stay repeatable); every game
## (world_seed, picked when a journey starts and kept in its save) grows a system of its own:
## the first planet always a temperate world to start on, the others of kinds (PLANET_KINDS) in a
## random order, each with a name from parts, its own mix of biomes in an order and widths of its
## own, its size, sea, lava, wealth, sky and place in the system.
const PLANET_SCALE := 1.5
var world_seed := 0
## Planets of this journey made before each kind of world got its own biome (26 Nov): their biomes are grown from
## the old pools (`pool_v1`), as their saved ground was (index -> true; main sets it from the save, `bset`)
var legacy_biomes := {}
const BIOME_SET := 2
## The terrain a journey's planets are grown with (26 Nov; user chose "only on new journeys"): 2 is the deeper ground,
## taller relief and new caves (surface.comp, gen.comp TV2); a journey saved before it keeps 1 ("tset" in its save)
## 3 (27 Nov; user chose "New journeys only"): abyssal oceans (surface.comp, flags 32), the biome's ground far deeper,
## a cave layer per biome with its own rock and plants (gen.comp TV3), wider biomes (`_grown_planet`)
const TERRAIN_SET := 3
var terrain := TERRAIN_SET
var _planet_cache := {}

## Each planet has its own size: "radius" is its mean surface radius in cells (classic Verdance
## 1304 before PLANET_SCALE).
const PLANETS := [
	{"name": "Verdance", "radius": 1304.0, "desc": "A temperate cradle world of woods, bogs and peaks.", "biomes": ["forest", "jungle", "marsh", "tundra", "mountain", "savanna", "desert", "grove"], "magmaR": 600.0, "sea": -1.0, "rich": 1.0, "lava": 1.0, "sky": Color(1, 1, 1)},
	{"name": "Cindrel", "radius": 1100.0, "desc": "A volcanic world. The mantle is close to the surface, and the air scorches.", "biomes": ["ashland", "mountain", "desert", "ashland", "ashland"], "magmaR": 780.0, "sea": -1.0, "rich": 1.4, "lava": 2.6, "sky": Color(1.25, 0.78, 0.7)},
	{"name": "Thalassa", "radius": 1600.0, "desc": "A water world: scattered islands over drowned shelves, and storms.", "biomes": ["ocean", "forest", "ocean", "marsh", "ocean", "tundra", "ocean"], "magmaR": 580.0, "sea": 26.0, "rich": 1.2, "lava": 0.8, "sky": Color(0.85, 1.05, 1.15)},
	{"name": "Sere", "radius": 1450.0, "desc": "An endless desert world baked under twin suns, swept by dust storms.", "biomes": ["desert", "mountain", "desert", "desert", "ashland"], "magmaR": 640.0, "sea": -1.0, "rich": 1.5, "lava": 1.5, "sky": Color(1.15, 1.0, 0.8)},
	{"name": "Fenhollow", "radius": 950.0, "desc": "A drowned marsh world with deep black lakes under the fog.", "biomes": ["marsh", "grove", "marsh", "tundra", "marsh", "jungle"], "magmaR": 600.0, "sea": 18.0, "rich": 1.6, "lava": 1.0, "sky": Color(0.85, 1.0, 0.85)},
]

## What each kind of planet is like to be on (Defs.climate): how often storms come ("storm", x the
## temperate chance), the wind ("wind", 0-1: gusts that push you in the air and blow snow, sand or
## embers across the view), ground fog ("fog"), scorching air ("heat": hurts under the open sky without
## the Heat Ward or the Cinderheart), lakes that ice over ("freeze"), dust storms instead of rain
## ("dust"), and how many wild creatures roam ("wild"). And how settled it is: "settle" scales how many
## structures it has (towns and the rest), "towns" how many of those are towns and castles, "ruin" how
## many more of them lie in ruins.
## Its hazards (HAZARDS: "cold", "sun", "miasma", "deep", each 0-1) hurt you slowly unless a ward or a
## guardian's relic bears them. "belt": the colour of the storm belt round it while it's out of reach.
const CLIMATES := {
	"temperate": {"settle": 0.5, "towns": 0.6, "belt": Color(0.45, 0.7, 1.0)},
	"volcanic": {"storm": 0.6, "wind": 0.3, "heat": 1.0, "settle": 0.25, "towns": 0.2, "ruin": 0.3, "belt": Color(1.0, 0.45, 0.2)},
	"ocean": {"storm": 1.8, "wind": 0.5, "deep": 1.0, "settle": 0.35, "towns": 0.5, "belt": Color(0.3, 0.85, 0.95)},
	# a deep ocean world (an exotic: see EXOTIC): the deep and, far down, the crushing deep; a few island folk
	"abyss": {"storm": 1.7, "wind": 0.6, "deep": 1.0, "crush": 1.0, "settle": 0.35, "towns": 0.4, "belt": Color(0.25, 0.5, 1.0)},
	"giant": {"storm": 2.2, "wind": 1.0, "pressure": 1.0, "settle": 0.0, "towns": 0.0, "wild": 1.3, "belt": Color(1.0, 0.78, 0.42)},
	# a dying star: its air scorches (the Heat Ward), and its flares sear everything under the open sky
	"star": {"storm": 0.0, "wind": 0.3, "heat": 1.5, "flare": 1.0, "settle": 0.0, "towns": 0.0, "wild": 0.9, "belt": Color(1.0, 0.62, 0.22)},
	# a black hole's Hollow: still air, and the rifts unmake whatever falls too far into them
	"void": {"storm": 0.0, "wind": 0.0, "void": 1.0, "settle": 0.0, "towns": 0.0, "wild": 0.8, "belt": Color(0.7, 0.45, 1.0)},
	"desert": {"storm": 0.8, "wind": 0.7, "dust": 1.0, "sun": 1.0, "settle": 0.35, "towns": 0.3, "ruin": 0.25, "belt": Color(1.0, 0.8, 0.35)},
	"marsh": {"storm": 1.3, "fog": 1.0, "miasma": 1.0, "settle": 0.3, "towns": 0.3, "ruin": 0.15, "belt": Color(0.55, 0.95, 0.45)},
	"frozen": {"storm": 1.4, "wind": 0.8, "freeze": 1.0, "cold": 1.0, "settle": 0.3, "towns": 0.5, "belt": Color(0.7, 0.9, 1.0)},
	"wild": {"wild": 1.7, "settle": 0.3, "towns": 0.4, "ruin": 0.2, "belt": Color(0.75, 1.0, 0.4)},
	"realm": {"storm": 0.9, "settle": 1.35, "towns": 3.0, "ruin": -0.2, "belt": Color(0.8, 0.55, 1.0)},
}

## The slow hazards of a kind of planet (its CLIMATES key, 0-1), and what bears each: a ward forged at
## the Wisp Forge (its `items` key) or a guardian's relic (keys past the hazard, found on earlier
## worlds). Where: "cold" under the open sky (worse at night and in a blizzard; a fire, torch or lava
## close by warms you), "sun" under the open sky near midday, "miasma" in a marsh world's low fog,
## "deep" 35+ cells under the sea's level (its pearl beds). dmg: health a tick. (Volcanic heat stays with the Heat Ward, which also
## bears the mantle and lava.)
const HAZARDS := {
	"cold": {"ward": "hearth", "relic": "rimefang", "dmg": 0.011, "name": "The cold",
		"msg": "The cold of %s bites under the open sky: forge the Hearth Charm, warm yourself by a fire, or keep to shelter"},
	"sun": {"ward": "sunveil", "relic": "sunidol", "dmg": 0.010, "name": "The sun",
		"msg": "The midday sun of %s scorches you in the open: forge the Sun Veil, or keep to the shade until it's lower"},
	"miasma": {"ward": "fenmask", "relic": "pearl", "dmg": 0.012, "name": "The miasma",
		"msg": "The fog of %s chokes you: forge the Fen Mask, or climb high above the land, out of the mist"},
	"deep": {"ward": "tidecharm", "relic": "tidefin", "dmg": 0.03, "name": "The deep",
		"msg": "The deep sea of %s crushes you: forge the Tide Charm, or stay nearer the surface"},
	# (a deep ocean world's: 160+ under the sea, past where the Tide Charm holds)
	"crush": {"ward": "depthseal", "relic": "tideheart", "dmg": 0.05, "name": "The crushing deep",
		"msg": "The abyss of %s crushes you: forge the Depth Seal (Wards), or rise toward the light"},
	# (a gas giant's: under its cloud deck the air grows too heavy to bear; main `_hazard_level`)
	"pressure": {"ward": "depthseal", "relic": "stormcrown", "dmg": 0.045, "name": "The crushing air",
		"msg": "Under the cloud deck of %s the air crushes you: climb back up, or forge the Depth Seal (Wards)"},
	# (a dying star's: while it flares, its light sears everything under the open sky; main `_hazard_level`)
	"flare": {"ward": "solarshroud", "relic": "sunheart", "dmg": 0.07, "name": "The flare",
		"msg": "The flare of %s sears you under the open sky: get under rock until it passes, or forge the Solar Shroud (Wards)"},
	# (a black hole's Hollow: from VOID_D down into a rift, the dark unmakes you)
	"void": {"ward": "voidmantle", "relic": "voidheart", "dmg": 0.06, "name": "The unmaking",
		"msg": "The rifts of %s unmake whatever sinks into them: climb back out, or wear the Mantle of the Void"},
}

## Sky events (main `_update_sky_events`): now and then something happens in the sky, picked by the
## planet's kind ("kinds": a weight per kind; a kind not listed never has it) and the time of day ("when":
## night, day or any). dur: how long, in ticks [from, to]. "msg" is shown as it begins.
const SKY_EVENTS := {
	"meteors": {"name": "Meteor shower", "when": "night", "dur": [2400, 3600],
		"kinds": {"temperate": 3.0, "desert": 1.5, "wild": 1.0, "realm": 1.0, "frozen": 1.0, "ocean": 0.6, "marsh": 0.6, "volcanic": 0.6},
		"msg": "Shooting stars streak across the sky. Some come down nearby: a meteorite carries a little star iron."},
	"eruption": {"name": "Eruption", "when": "any", "dur": [1500, 2400], "kinds": {"volcanic": 4.0},
		"msg": "The ground shakes: a volcano nearby is erupting. Lava bombs are falling, so take cover."},
	"squall": {"name": "Squall", "when": "any", "dur": [1800, 3000], "kinds": {"ocean": 4.0, "marsh": 0.8, "temperate": 0.5},
		"msg": "A squall sweeps in: gales, and lightning striking the ground."},
	"sandstorm": {"name": "Great sandstorm", "when": "day", "dur": [1800, 3000], "kinds": {"desert": 4.0},
		"msg": "A great sandstorm rolls in. It pushes you about and hides what's far off: wait it out in shelter."},
	"wisps": {"name": "Will-o'-wisps", "when": "night", "dur": [3000, 4200], "kinds": {"marsh": 4.0, "wild": 0.6, "temperate": 0.4},
		"msg": "Will-o'-wisps drift through the dark. Catch one and it leaves its wisp ore behind."},
	"aurora": {"name": "Aurora", "when": "night", "dur": [3600, 5400], "kinds": {"frozen": 4.0, "temperate": 0.5, "realm": 0.4},
		"msg": "An aurora lights the night. Under the open sky your mana comes back twice as fast."},
	"hail": {"name": "Hailstorm", "when": "any", "dur": [1200, 2000], "kinds": {"frozen": 2.0, "temperate": 0.3},
		"msg": "Hail is falling, and it stings in the open: find a roof."},
	"bloodmoon": {"name": "Blood moon", "when": "night", "dur": [4800, 6000], "kinds": {"wild": 4.0, "volcanic": 0.4},
		"msg": "A blood moon rises. The wild things are restless tonight: far more of them are about."},
	"fireworks": {"name": "Fireworks", "when": "night", "dur": [2400, 3600], "kinds": {"realm": 4.0},
		"msg": "Fireworks burst over the kingdom: a festival tonight."},
	"flare": {"name": "Solar flare", "when": "any", "dur": [900, 1500], "kinds": {"star": 4.0},
		"msg": "The star flares! Its light sears everything under the open sky: get under rock until it passes."},
}
const SKY_EVENT_EVERY := 600       # ticks between chances of one starting
const SKY_EVENT_CHANCE := 0.035    # (about one a day)

## Living towns (scripts/towns.gd): what each kind of shop in a village sells and buys, by its keeper's
## role. "sell": what you can buy ({"name", "price" in coins, and one of "give": {material: how many},
## "potion": draughts, "meal": health now, "rest": a night's sleep (full health, morning), "chart": the
## planet's guardian lairs and dungeons marked on your map}); "buy": material -> [how many, coins paid].
## "ores": the smith also buys every world's own ore, [how many, coins].
const SHOPS := {
	"shop": {"title": "General Store", "sell": [
			{"name": "Healing Draught", "price": 40, "potion": 1},
			{"name": "Torches x6", "price": 6, "give": {TORCH: 6}},
			{"name": "Glass x6", "price": 8, "give": {GLASS: 6}},
			{"name": "Planks x10", "price": 6, "give": {PLANK: 10}}],
		"buy": {WOOD: [8, 2], LEAF: [10, 1], SHROOM: [4, 2], SAND: [12, 1], CACTUS: [6, 1]}},
	"smithy": {"title": "Smithy", "sell": [
			{"name": "Bricks x8", "price": 10, "give": {BRICK: 8}},
			{"name": "Stone Blocks x8", "price": 8, "give": {MASONRY: 8}},
			{"name": "Copper Ore x10", "price": 18, "give": {COPPER: 10}},
			{"name": "Coal x10", "price": 10, "give": {COAL: 10}}],
		"buy": {COPPER: [5, 2], COAL: [5, 2], STONE: [20, 1], DEEPSTONE: [10, 3], OBSIDIAN: [4, 3], EMBER: [2, 3], FROST: [2, 3]}, "ores": [2, 5]},
	"tavern": {"title": "Tavern", "sell": [
			{"name": "Hearty Meal (30 health)", "price": 10, "meal": 30.0},
			{"name": "Rumours: the dungeons, on your map", "price": 30, "chart": true}],
		"buy": {SHROOM: [4, 3], LEAF: [10, 2], WATER: [20, 2]}},
	"inn": {"title": "Inn", "sell": [
			{"name": "A night's rest (full health, till morning)", "price": 15, "rest": true},
			{"name": "Hearty Meal (30 health)", "price": 12, "meal": 30.0}],
		"buy": {PLANK: [10, 3], WOOD: [8, 2]}},
	# a trading outpost in space (outpost.gd; space.gd open_trade), a keeper behind each counter of its lowest
	# deck. The MARKET (role "outpost"): salvage bought, ingots and stock sold, and its trade goods (crates for
	# the hold: towns.gd adds them). The SHIPWRIGHT: the skiff mended at the dock ("repair"), plating, fuel,
	# ship's parts for those who never found them in a wreck ("part": the part's id). The CANTINA: meals and
	# draughts, and the job board (space.gd `job_offers`: towns.gd adds them). The CARTOGRAPHER: charts of the
	# stars ("star_chart": that many uncharted systems) and the Scanner Lens.
	"outpost": {"title": "Market", "sell": [
			{"name": "Hull Plating x12", "price": 30, "give": {HULL: 12}},
			{"name": "Wisp Ingots x4", "price": 32, "give": {WISPBAR: 4}},
			{"name": "Copper Ingots x6", "price": 20, "give": {COPPERBAR: 6}},
			{"name": "Star Iron x3", "price": 60, "give": {STARIRON: 3}},
			{"name": "Healing Draught", "price": 45, "potion": 1}],
		"buy": {HULL: [10, 12], XENITE: [4, 14], VOIDESS: [3, 16], STARIRON: [2, 22], WISPBAR: [4, 10], COPPERBAR: [6, 8], CRYSTAL: [3, 9], ICE: [10, 3],
			FROST: [3, 4], COPPER: [8, 3], COAL: [8, 2]}, "ores": [2, 7]},
	"shipwright": {"title": "Shipwright", "sell": [
			{"name": "Mend the skiff's hull at the dock", "price": 35, "repair": true},
			{"name": "Hull Plating x12", "price": 30, "give": {HULL: 12}},
			{"name": "Wisp Cells x10 (fuel for the long hauls)", "price": 28, "give": {WISPCELL: 10}},
			{"name": "Wisp Ore x12 (engine cells)", "price": 30, "give": {WISP: 12}},
			{"name": "Glass x12 (canopies)", "price": 14, "give": {GLASS: 12}},
			{"name": "Shield Emitter (a ship's part)", "price": 160, "part": "shield"},
			{"name": "Cannon Coil (a ship's part)", "price": 200, "part": "cannon"}],
		"buy": {HULL: [10, 13], STARIRON: [2, 24], WISPCELL: [10, 20]}},
	"cantina": {"title": "Cantina", "sell": [
			{"name": "Nebula Stew (30 health)", "price": 12, "meal": 30.0},
			{"name": "Healing Draught", "price": 45, "potion": 1}],
		"buy": {ICE: [10, 4], SHROOM: [4, 3], LEAF: [10, 2]}},
	"cartographer": {"title": "Cartographer", "sell": [
			{"name": "Star charts: the two nearest uncharted systems", "price": 50, "star_chart": 2},
			{"name": "Star charts: the five nearest uncharted systems", "price": 110, "star_chart": 5},
			{"name": "Scanner Lens (a ship's part)", "price": 260, "part": "scanner"}],
		"buy": {CRYSTAL: [3, 10], XENITE: [4, 15], VOIDESS: [3, 18]}},
}
## Trade goods (user, 23 Nov: a cargo hold "for big things only": crates that ride in your ship's hold, never
## the satchel). Every outpost sells a few cheaply and pays well for a few others (`trade_of`), so carrying them
## between systems pays. base: the middle price of a crate.
const GOODS := {
	"ore": {"name": "Smelted Ore", "base": 20, "col": Color(0.72, 0.52, 0.36)},
	"silk": {"name": "Nebula Silk", "base": 45, "col": Color(0.8, 0.5, 0.95)},
	"preserves": {"name": "Starfruit Preserves", "base": 25, "col": Color(1.0, 0.7, 0.3)},
	"parts": {"name": "Machine Parts", "base": 35, "col": Color(0.6, 0.66, 0.74)},
	"tonics": {"name": "Healing Tonics", "base": 40, "col": Color(0.9, 0.3, 0.4)},
	"curios": {"name": "Xeno Curios", "base": 60, "col": Color(0.6, 1.0, 0.45)},
	"timber": {"name": "Fine Timber", "base": 18, "col": Color(0.62, 0.42, 0.24)},
	"lanterns": {"name": "Wisp Lanterns", "base": 30, "col": Color(0.55, 0.8, 1.0)},
}

## an outpost's trade (from its seed): {"sells": {good: price} (three, cheap), "wants": {good: price} (three
## others, dear), "pays": {good: price} (what it gives for any crate: dear for what it wants, little for what it
## sells, a fair price for the rest)}
static func trade_of(sd: int) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = sd ^ 0x7A4D
	var ids: Array = GOODS.keys()
	for k in range(ids.size() - 1, 0, -1):
		var j := rng.randi_range(0, k)
		var t = ids[k]
		ids[k] = ids[j]
		ids[j] = t
	var sells := {}
	var wants := {}
	var pays := {}
	for k2 in ids.size():
		var g: String = ids[k2]
		var base := float(int(GOODS[g]["base"]))
		if k2 < 3:
			sells[g] = int(round(base * rng.randf_range(0.55, 0.72)))
			pays[g] = int(round(float(sells[g]) * 0.8))
		elif k2 < 6:
			wants[g] = int(round(base * rng.randf_range(1.5, 1.9)))
			pays[g] = wants[g]
		else:
			pays[g] = int(round(base * 0.85))
	return {"sells": sells, "wants": wants, "pays": pays}

## What a village's shops add on each kind of planet (towns.gd `shop_def` merges it into SHOPS): the ward its
## danger calls for, its own fare, building stock it's known for. Entries as in SHOPS, plus "item": an
## `items` key you then own (a ward), "heat_ward": the Heat Ward, "spell": a spell you then know. On every
## world but the first, the smithy also sells a few of another world's ore ("import", picked by the planet's
## seed) and pays better for this world's own ore ("own_ore": [how many, coins]).
const KIND_TRADE := {
	"volcanic": {"smithy": [{"name": "Heat Ward", "price": 120, "heat_ward": true}, {"name": "Obsidian x6", "price": 12, "give": {OBSIDIAN: 6}}],
		"tavern": [{"name": "Fire-roasted Feast (45 health)", "price": 16, "meal": 45.0}]},
	"ocean": {"shop": [{"name": "Tide Charm", "price": 90, "item": "tidecharm"}], "tavern": [{"name": "Fish Stew (45 health)", "price": 16, "meal": 45.0}]},
	"abyss": {"shop": [{"name": "Tide Charm", "price": 90, "item": "tidecharm"}, {"name": "Depth Seal", "price": 160, "item": "depthseal"}],
		"tavern": [{"name": "Fish Stew (45 health)", "price": 16, "meal": 45.0}]},
	"desert": {"shop": [{"name": "Sun Veil", "price": 90, "item": "sunveil"}, {"name": "Glass x12", "price": 12, "give": {GLASS: 12}}],
		"tavern": [{"name": "Date Cakes (45 health)", "price": 16, "meal": 45.0}]},
	"marsh": {"shop": [{"name": "Fen Mask", "price": 90, "item": "fenmask"}], "tavern": [{"name": "Bog Tea (45 health)", "price": 16, "meal": 45.0}]},
	"frozen": {"shop": [{"name": "Hearth Charm", "price": 90, "item": "hearth"}], "tavern": [{"name": "Hot Cider (45 health)", "price": 16, "meal": 45.0}]},
	"wild": {"shop": [{"name": "Healing Draught x2", "price": 70, "potion": 2}], "tavern": [{"name": "Hunter's Stew (45 health)", "price": 16, "meal": 45.0}]},
	"realm": {"shop": [{"name": "Scroll of Mending", "price": 150, "spell": "mend"}], "smithy": [{"name": "Silver Ore x4", "price": 40, "give": {SILVER: 4}}],
		"inn": [{"name": "A royal suite (full health, till morning)", "price": 25, "rest": true}]},
}
const IMPORT := [3, 45]          # (an imported ore: how many, coins)
const OWN_ORE := [2, 8]          # (what a smith pays for this world's own ore)

## What villagers ask of you (towns.gd `_request`): bring them something ("fetch": [material, how many]),
## thin out a creature that troubles them ("hunt": 2-4 of a creature of the village's biome), or carry a
## letter to a keeper in another village ("deliver"). Rewards in coins, now and then a draught too.
const FETCH := [[WOOD, 20], [LEAF, 30], [COPPER, 12], [COAL, 12], [SHROOM, 6], [STONE, 40], [GLASS, 6], [PLANK, 16], [SAND, 30], [TORCH, 6], [BRICK, 10]]
const MAX_REQUESTS := 3

const FOLK_FIRST := ["Ada", "Bram", "Cora", "Dell", "Edda", "Finn", "Gwen", "Hob", "Ida", "Jory", "Kit", "Lene", "Mags", "Ned",
	"Orla", "Pip", "Rosk", "Sela", "Tam", "Una", "Vik", "Wynn", "Yara", "Zeb", "Bess", "Col", "Dov", "Ena", "Hale", "Moll"]
const FOLK_LAST := ["Miller", "Thatcher", "Brook", "Ashdown", "Fletcher", "Cooper", "Hale", "Reed", "Marsh", "Stone", "Wright", "Farrow", "Tanner", "Shaw"]

## Each kind of planet's own ore: where gen.comp lays it (`hosts`: the ground it forms in, `depth`: cells
## under the surface, `thr`: the vein noise's threshold, higher = rarer; `sea`: only in the seabed, well
## under the sea). The gear made from it needs it.
## each kind of planet's core (what its heart gives the Core Siphon; a kind not listed: the plain Planet Core)
const KIND_CORE := {"volcanic": EMBERCORE, "ocean": TIDECORE, "desert": SUNCORE, "marsh": MIRECORE, "frozen": RIMECORE,
	"wild": WILDCORE, "realm": CROWNCORE, "abyss": ABYSSCORE}
func kind_core(pl: Dictionary) -> int:
	return int(KIND_CORE.get(String(pl.get("kind", "temperate")), CORE))

func is_kind_core(m: int) -> bool:
	return m >= EMBERCORE and m <= ABYSSCORE

const KIND_ORES := {
	"volcanic": {"mat": FIREOPAL, "hosts": [MAGMAROCK, OBSIDIAN, STONE, DEEPSTONE], "depth": [6.0, 900.0], "thr": 0.80},
	"ocean": {"mat": ABYSSPEARL, "hosts": [SAND, GRAVEL, STONE, MUD], "depth": [0.0, 70.0], "thr": 0.77, "sea": true},
	"abyss": {"mat": ABYSSPEARL, "hosts": [SAND, GRAVEL, STONE, MUD], "depth": [0.0, 90.0], "thr": 0.75, "sea": true},
	"desert": {"mat": SUNSTONE, "hosts": [SANDSTONE, STONE, SAND, GRAVEL], "depth": [8.0, 320.0], "thr": 0.80},
	"marsh": {"mat": BOGIRON, "hosts": [MUD, DIRT, STONE, MOSSBLOCK], "depth": [3.0, 200.0], "thr": 0.79},
	"frozen": {"mat": RIMECRYSTAL, "hosts": [ICE, STONE, DEEPSTONE, SNOW], "depth": [10.0, 520.0], "thr": 0.80},
	"wild": {"mat": AMBER, "hosts": [DIRT, STONE, MOSSBLOCK, MYCELIUM], "depth": [4.0, 260.0], "thr": 0.80},
	"realm": {"mat": SILVER, "hosts": [STONE, DEEPSTONE, GRAVEL, SANDSTONE], "depth": [20.0, 700.0], "thr": 0.81},
}

## Gear forged from each kind of planet's own ore (the Wisp Forge's "Ore Gear"; `gear_recipes`). What a
## piece does is its "mods": stat -> a multiplier, or for the stats in GEAR_ADD an amount added; main
## `gear(stat)` combines what you own, and each stat is used in one place (dig_rate: the excavation brush;
## breath; dmg_taken and knock: `hurt`; mana_cost: `_cast`; lava_dmg; swim; speed; jump; levitate;
## reach: `_reach`; draught_heal: `_drink`; spell_spark / spell_fireball / spell_frost: their impacts;
## undead_dmg: `_hurt_enemy`; calm_wild: foe_ai `think`; light: a light that goes with you). max_hp, max_mana,
## mana_regen and dig_r are applied once, when it's forged (they are saved numbers). A piece shows at the
## forge once you've held some of its ore; the first of each ore shows sooner, locked, saying where it's found.
const GEAR_ADD := ["light", "max_hp", "max_mana", "mana_regen"]
const GEAR := {
	"opal": {"name": "Fire Opal Focus", "ore": FIREOPAL, "cost": {FIREOPAL: 14, OBSIDIAN: 6, GLASS: 4}, "mods": {"dig_rate": 1.5}, "desc": "Your staff digs half again as fast."},
	"opalflame": {"name": "Opal Flamecore", "ore": FIREOPAL, "cost": {FIREOPAL: 10, EMBER: 8, COAL: 10}, "mods": {"spell_fireball": 1.5}, "desc": "Fireball blasts half again as wide and hard."},
	"firetreads": {"name": "Firewalker Treads", "ore": FIREOPAL, "cost": {FIREOPAL: 12, OBSIDIAN: 8, PLANK: 4}, "mods": {"lava_dmg": 0.15}, "desc": "Lava hurts you far less."},
	"pearlcharm": {"name": "Pearl Lung", "ore": ABYSSPEARL, "cost": {ABYSSPEARL: 12, GLASS: 4, COPPER: 6}, "mods": {"breath": 3.0}, "desc": "Your breath lasts three times as long."},
	"pearlfins": {"name": "Pearl Fins", "ore": ABYSSPEARL, "cost": {ABYSSPEARL: 10, LEAF: 10, GLASS: 2}, "mods": {"swim": 1.6}, "desc": "You swim much faster."},
	"pearlvial": {"name": "Pearl Vial", "ore": ABYSSPEARL, "cost": {ABYSSPEARL: 8, GLASS: 6, CRYSTAL: 1}, "mods": {"draught_heal": 1.6}, "desc": "Your Healing Draughts heal 60% more."},
	"sunstone": {"name": "Sunstone Circlet", "ore": SUNSTONE, "cost": {SUNSTONE: 12, COPPER: 8, CRYSTAL: 2}, "mods": {"max_mana": 60.0, "mana_regen": 0.08}, "desc": "+60 max mana, and it comes back faster."},
	"sunlantern": {"name": "Sun Lantern", "ore": SUNSTONE, "cost": {SUNSTONE: 8, GLASS: 6, COPPER: 4}, "mods": {"light": 44.0}, "desc": "A warm light goes with you, in caves and at night."},
	"sunspark": {"name": "Sunspark Focus", "ore": SUNSTONE, "cost": {SUNSTONE: 12, COPPER: 10, WISP: 4}, "mods": {"spell_spark": 1.6}, "desc": "Your Spark Bolts hit 60% harder."},
	"bogmail": {"name": "Bog Iron Mail", "ore": BOGIRON, "cost": {BOGIRON: 16, COPPER: 8, PLANK: 6}, "mods": {"dmg_taken": 0.8}, "desc": "You take a fifth less damage."},
	"bogshield": {"name": "Bog Iron Bulwark", "ore": BOGIRON, "cost": {BOGIRON: 14, PLANK: 6, COPPER: 4}, "mods": {"knock": 0.3}, "desc": "Blows barely knock you about."},
	"bogspade": {"name": "Bog Iron Spade", "ore": BOGIRON, "cost": {BOGIRON: 12, WOOD: 10, COPPER: 4}, "mods": {"reach": 1.4}, "desc": "You dig from further away."},
	"rimelens": {"name": "Rime Lens", "ore": RIMECRYSTAL, "cost": {RIMECRYSTAL: 12, GLASS: 6, WISP: 4}, "mods": {"dig_r": 14.0}, "needs": "wide", "desc": "A still wider excavation (radius 11 to 14). Needs Wide Excavation."},
	"rimeheart": {"name": "Rime Heart", "ore": RIMECRYSTAL, "cost": {RIMECRYSTAL: 10, FROST: 8, SNOW: 12}, "mods": {"spell_frost": 1.6}, "desc": "Frostbite freezes wider and slows foes longer."},
	"rimewings": {"name": "Rime Wings", "ore": RIMECRYSTAL, "cost": {RIMECRYSTAL: 12, GLASS: 4, LEAF: 8}, "mods": {"levitate": 0.5}, "desc": "Levitating costs half the mana."},
	"amber": {"name": "Amber Heart", "ore": AMBER, "cost": {AMBER: 12, SHROOM: 8, LEAF: 10}, "mods": {"max_hp": 40.0}, "desc": "+40 max health."},
	"ambertotem": {"name": "Amber Totem", "ore": AMBER, "cost": {AMBER: 10, WOOD: 12, LEAF: 8}, "mods": {"calm_wild": 2.0}, "desc": "Wild creatures leave you be unless you strike them first."},
	"amberanklet": {"name": "Amber Anklet", "ore": AMBER, "cost": {AMBER: 8, COPPER: 6, LEAF: 6}, "mods": {"speed": 1.15}, "desc": "You run a little faster."},
	"silver": {"name": "Silver Sigil", "ore": SILVER, "cost": {SILVER: 14, CRYSTAL: 2, WISP: 6}, "mods": {"mana_cost": 0.75}, "desc": "Your spells cost a quarter less mana."},
	"silverbane": {"name": "Silverbane Charm", "ore": SILVER, "cost": {SILVER: 10, BRICK: 6, WISP: 4}, "mods": {"undead_dmg": 2.0}, "desc": "Your spells hurt the dead (skeletons, archers and wardens) twice as hard."},
	"silverthread": {"name": "Silver-Thread Cloak", "ore": SILVER, "cost": {SILVER: 12, LEAF: 10, PLANK: 4}, "mods": {"jump": 1.2}, "desc": "You jump higher."},
	# space's own: Void Essence, from the creatures and anomalies between the stars (voidlife.gd)
	"voidmantle": {"name": "Mantle of the Void", "ore": VOIDESS, "cost": {VOIDESS: 18, XENITE: 4, CRYSTAL: 4}, "mods": {"max_mana": 40.0, "space_mana": 2.0}, "desc": "+40 max mana, and out in space your mana comes back twice as fast."},
	# core gear: a world's heart ("core": the forge's "Core Arts", next to the core spells; user, 24 Nov)
	"cindercrown": {"name": "Cinder Crown", "ore": EMBERCORE, "core": true, "cost": {EMBERCORE: 12, STARIRON: 4, WISPBAR: 4}, "mods": {"spell_fireball": 1.5, "lava_dmg": 0.25, "fire_dmg": 0.5}, "desc": "Fireballs half again as strong; lava and fire barely touch you."},
	"tidegreaves": {"name": "Tidewalker's Greaves", "ore": TIDECORE, "core": true, "cost": {TIDECORE: 12, STARIRON: 4, WISPBAR: 4}, "mods": {"swim": 1.6, "breath": 2.5, "draught_heal": 1.3}, "desc": "Swim far faster, hold your breath two and a half times as long, and draughts heal more."},
	"sundiadem": {"name": "Sunforged Diadem", "ore": SUNCORE, "core": true, "cost": {SUNCORE: 12, STARIRON: 4, WISPBAR: 4}, "mods": {"max_mana": 100.0, "light": 30.0, "spell_spark": 1.4}, "desc": "+100 max mana, a sun's glow about you, and Spark Bolts hit harder."},
	"bogheart": {"name": "Bogheart Plate", "ore": MIRECORE, "core": true, "cost": {MIRECORE: 12, STARIRON: 4, WISPBAR: 4}, "mods": {"dmg_taken": 0.7, "knock": 0.5}, "desc": "You take less damage, and blows barely move you."},
	"rimelens2": {"name": "Rimeglass Lens", "ore": RIMECORE, "core": true, "cost": {RIMECORE: 12, STARIRON: 4, WISPBAR: 4}, "mods": {"dig_rate": 1.5, "spell_frost": 1.5, "levitate": 0.7}, "desc": "Dig half again as fast, Frostbite half again as strong, and levitating costs less."},
	"wildheart": {"name": "Heart of the Wild", "ore": WILDCORE, "core": true, "cost": {WILDCORE: 12, STARIRON: 4, WISPBAR: 4}, "mods": {"max_hp": 60.0, "speed": 1.15, "jump": 1.1}, "desc": "+60 max health, and you run and jump further."},
	"crownages": {"name": "Crown of Ages", "ore": CROWNCORE, "core": true, "cost": {CROWNCORE: 12, STARIRON: 4, WISPBAR: 4}, "mods": {"mana_cost": 0.75, "max_mana": 60.0, "undead_dmg": 1.5}, "desc": "Spells cost a quarter less, +60 max mana, and the dead fear you."},
	"abyssheart": {"name": "Abyssal Heart", "ore": ABYSSCORE, "core": true, "cost": {ABYSSCORE: 10, STARIRON: 6, WISPBAR: 6}, "mods": {"max_hp": 80.0, "dmg_taken": 0.8, "breath": 3.0, "mana_regen": 0.1}, "desc": "The rarest heart: +80 max health, less damage taken, three times your breath, and faster mana."},
	# alloys: two worlds' ores bound in star iron ("ore" is then a list; the forge's "Alloys")
	"steamheart": {"name": "Steamheart Focus", "ore": [FIREOPAL, RIMECRYSTAL], "cost": {FIREOPAL: 10, RIMECRYSTAL: 10, STARIRON: 6}, "mods": {"spell_fireball": 1.3, "spell_frost": 1.3, "mana_cost": 0.9}, "desc": "Fire and frost in one stone: Fireball and Frostbite a third stronger, every spell a tenth cheaper."},
	"solarlens": {"name": "Solar Forge Lens", "ore": [FIREOPAL, SUNSTONE], "cost": {FIREOPAL: 10, SUNSTONE: 10, STARIRON: 6}, "mods": {"dig_rate": 1.35, "spell_spark": 1.3, "light": 24.0}, "desc": "Your staff digs faster, your Spark Bolts hit harder, and its tip glows."},
	"diverharness": {"name": "Diver's Harness", "ore": [ABYSSPEARL, BOGIRON], "cost": {ABYSSPEARL: 10, BOGIRON: 10, STARIRON: 6}, "mods": {"swim": 1.4, "breath": 2.0, "knock": 0.6}, "desc": "Swim faster, hold your breath twice as long, and stand firm against blows."},
	"tidefrost": {"name": "Tidefrost Mantle", "ore": [ABYSSPEARL, RIMECRYSTAL], "cost": {ABYSSPEARL: 10, RIMECRYSTAL: 10, STARIRON: 6}, "mods": {"levitate": 0.6, "swim": 1.3, "draught_heal": 1.3}, "desc": "Levitate cheaper, swim faster, and draughts heal more."},
	"sunsilver": {"name": "Sunsilver Crown", "ore": [SUNSTONE, SILVER], "cost": {SUNSTONE: 10, SILVER: 10, STARIRON: 6}, "mods": {"max_mana": 80.0, "mana_cost": 0.85}, "desc": "+80 max mana, and spells cost less."},
	"ironbarkplate": {"name": "Ironwood Plate", "ore": [AMBER, BOGIRON], "cost": {AMBER: 10, BOGIRON: 10, STARIRON: 6}, "mods": {"dmg_taken": 0.75, "max_hp": 30.0}, "desc": "You take a quarter less damage, and +30 max health."},
	"moonsilver": {"name": "Moonsilver Charm", "ore": [SILVER, AMBER], "cost": {SILVER: 10, AMBER: 10, STARIRON: 6}, "mods": {"undead_dmg": 1.6, "speed": 1.1, "jump": 1.1}, "desc": "Hunt the dead harder, and move quicker on your feet."},
	"emberamber": {"name": "Emberamber Heart", "ore": [FIREOPAL, AMBER], "cost": {FIREOPAL: 10, AMBER: 10, STARIRON: 6}, "mods": {"max_hp": 30.0, "lava_dmg": 0.5}, "desc": "+30 max health, and lava hurts you half as much."},
}

## each kind of world's own find (none for a temperate world, a gas giant, a dying star or the Hollow)
const KIND_REAGENT := {"volcanic": PHOENIXASH, "ocean": SIRENSCALE, "desert": MIRAGEGLASS, "marsh": BOGLOTUS,
	"frozen": EVERFROST, "wild": HEARTSAP, "realm": KINGSGILT, "abyss": LEVIINK}
func is_reagent(m: int) -> bool:
	return m >= PHOENIXASH and m <= LEVIINK
func is_part(m: int) -> bool:
	return m >= LENS and m <= SETTING
func reagent_kind(m: int) -> String:
	for k in KIND_REAGENT:
		if int(KIND_REAGENT[k]) == m:
			return k
	return ""
## a planet's own find, or -1
func kind_reagent(pl: Dictionary) -> int:
	return int(KIND_REAGENT.get(String(pl.get("kind", "temperate")), -1))
## where a find comes from, for its tooltip and a recipe card
func reagent_where(m: int) -> String:
	var k := reagent_kind(m)
	if k == "":
		return ""
	var wn := {"volcanic": "volcanic", "ocean": "ocean", "desert": "desert", "marsh": "marsh", "frozen": "frozen", "wild": "wild",
		"realm": "realm", "abyss": "deep ocean"}
	return "Found only on %s worlds: in their places to discover, from creatures deep in their caves, and in their guardians' hoards" % String(wn.get(k, k))

## Gear as a project (27 Nov; user chose "multi-step crafting"): what a piece is made of beyond its ore. Its TIER:
## an ore's first piece 0, its second 1, its third 2; an alloy 2; a world's heart's gear 3 (space's own 1). Its PART
## by what it does (`gear_part`): foci and spells a Cut Lens, armour a Runed Frame, what you wear to move a Spellthread.
## Tier 0 wants a part; 1 two parts and 2 of its world's find; 2 two parts and 4 (an alloy 3 of each world's);
## 3 two parts, a Star Setting and 5 of its world's find. (`gear_cost`: the forge's cost; GEAR "cost" is the base.)
const PART_STATS := {
	"dig_rate": LENS, "spell_fireball": LENS, "spell_spark": LENS, "spell_frost": LENS, "mana_cost": LENS, "light": LENS,
	"reach": LENS, "dig_r": LENS, "undead_dmg": LENS,
	"dmg_taken": FRAME, "knock": FRAME, "max_hp": FRAME, "lava_dmg": FRAME, "fire_dmg": FRAME,
	"swim": THREAD, "speed": THREAD, "jump": THREAD, "levitate": THREAD, "breath": THREAD, "calm_wild": THREAD,
	"draught_heal": THREAD, "max_mana": THREAD, "mana_regen": THREAD, "space_mana": THREAD,
}
func gear_tier(id: String) -> int:
	var gd: Dictionary = GEAR[id]
	if gd.has("core"):
		return 3
	var ores := gear_ores(id)
	if ores.size() > 1:
		return 2
	if int(ores[0]) == VOIDESS:
		return 1
	var n := 0
	for gid in GEAR:
		if gid == id:
			break
		if gear_ores(gid).size() == 1 and int(gear_ores(gid)[0]) == int(ores[0]):
			n += 1
	return mini(n, 2)

func gear_part(id: String) -> int:
	for st in (GEAR[id]["mods"] as Dictionary):
		if PART_STATS.has(st):
			return int(PART_STATS[st])
	return LENS

## the world kinds a piece belongs to (its ores' worlds, or its heart's): its finds, and where it forges best
func gear_kinds(id: String) -> Array:
	var out := []
	for om in gear_ores(id):
		var k := ""
		if is_kind_core(int(om)):
			for kk in KIND_CORE:
				if int(KIND_CORE[kk]) == int(om):
					k = kk
		else:
			k = ore_kind(int(om))
		if k != "" and not out.has(k):
			out.append(k)
	return out

var _gear_cost := {}
func gear_cost(id: String) -> Dictionary:
	if _gear_cost.has(id):
		return _gear_cost[id]
	var c: Dictionary = (GEAR[id]["cost"] as Dictionary).duplicate()
	var t := gear_tier(id)
	var pt := gear_part(id)
	c[pt] = int(c.get(pt, 0)) + (1 if t == 0 else 2)
	if t == 3:
		c[SETTING] = int(c.get(SETTING, 0)) + 1
	var kinds := gear_kinds(id)
	var each: int = [0, 2, 4, 5][t]
	if kinds.size() > 1:
		each = 3
	for k in kinds:
		var rg := int(KIND_REAGENT.get(k, -1))
		if rg >= 0 and each > 0:
			c[rg] = int(c.get(rg, 0)) + each
	_gear_cost[id] = c
	return c

## the ores a piece of gear is made from (one, or two for an alloy)
func gear_ores(id: String) -> Array:
	var o = GEAR[id]["ore"]
	return o if typeof(o) == TYPE_ARRAY else [o]

## the forge's recipes for the ore gear (main appends them to its `recipes`)
func gear_recipes() -> Array:
	var out := []
	for id in GEAR:
		var gd: Dictionary = GEAR[id]
		var ores := gear_ores(id)
		out.append({"id": id, "cat": "Core Arts" if gd.has("core") else ("Ore Gear" if ores.size() == 1 else "Alloys"), "name": gd["name"], "cost": gear_cost(id), "ore": ores[0], "ores": ores, "desc": gd["desc"], "gear": true})
	return out

# ------------------------------------------------------- learning recipes ---
## How each recipe is learned (user, 21 Nov: "recipes you discover"). A journey starts knowing a handful;
## the rest are learned: "start" known from the first; "find" [materials]: the first time you hold any of
## them (its plain uses: first sand teaches glass); "scroll" 1-3: a recipe scroll in a chest (1 anywhere,
## 2 deep down or in ruins, keeps and mines, 3 in dungeons and temples); "shop" role (+ "kind" of planet,
## "price"): a village keeper sells it, and teaches one as a request's reward; "hoard": a guardian's hoard or
## a warden's reliquary. A recipe may have several. Furniture and anything not listed is known from the start.
## The ore gear: each ore's first piece on finding the ore, its second at a smithy on that ore's world, its
## third (and every alloy) in a hoard.
const LEARN := {
	"plank": {"start": true}, "torch": {"start": true}, "brick": {"start": true}, "masonry": {"start": true},
	"door": {"start": true}, "tier2": {"start": true}, "tier4": {"start": true},
	"sandstone": {"find": [SAND]},
	"obsid": {"find": [LAVA, OBSIDIAN]}, "spark": {"find": [COPPER]}, "levitate": {"find": [WISP]},
	"potion": {"find": [CRYSTAL]}, "vital": {"find": [SHROOM]}, "frost": {"find": [FROST]},
	"ward": {"find": [EMBER]}, "tier3": {"find": [OBSIDIAN]}, "drive": {"find": [CORE]}, "radward": {"find": [HULL]}, "rimeprow": {"find": [XENITE]}, "beam": {"find": [STARIRON]}, "delve1": {"find": [COPPERBAR]}, "delve2": {"find": [WISPBAR]}, "mana": {"find": [WISPBAR]}, "delve3": {"find": [STARIRON]}, "sail": {"find": [STARIRON]}, "harness": {"find": [VOIDESS]},
	"cinder": {"find": [EMBERCORE]}, "tidal": {"find": [TIDECORE]}, "sunlance": {"find": [SUNCORE]}, "mire": {"find": [MIRECORE]},
	"glacier": {"find": [RIMECORE]}, "thorns": {"find": [WILDCORE]}, "sovereign": {"find": [CROWNCORE]}, "leviathan": {"find": [ABYSSCORE]},
	"fireball": {"scroll": 1}, "tide": {"scroll": 1}, "wide": {"scroll": 1},
	"quake": {"scroll": 2}, "blink": {"scroll": 2}, "mend": {"scroll": 2}, "starfall": {"scroll": 3},
	"skiff": {"guardians": PLAN_HALVES},     # (user, 24 Nov: a quest, sure to come: two guardians' halves of its plans)
	"hearth": {"shop": "shop", "kind": "frozen", "price": 45, "hoard": true},
	"sunveil": {"shop": "shop", "kind": "desert", "price": 45, "hoard": true},
	"fenmask": {"shop": "shop", "kind": "marsh", "price": 45, "hoard": true},
	"tidecharm": {"shop": "shop", "kind": "ocean", "price": 45, "hoard": true},
	"wisplight": {"find": [WISP]},
	"depthseal": {"find": [ABYSSPEARL]}, "keel": {"find": [ABYSSPEARL]}, "lattice": {"find": [STARIRON]},
	"heatshield": {"find": [FIREOPAL]}, "solarshroud": {"find": [FIREOPAL, SUNSTONE]}, "voidanchor": {"find": [VOIDESS]},
	# (the ship classes, user 25 Nov: "you can get recipes for different ships"): the Cutter and Hauler from an
	# outpost's shipwright (the Cutter's plans in a chest now and then), the Corvette from a hoard or a reliquary
	"ship_cutter": {"shop": "shipwright", "price": 140, "scroll": 2}, "ship_hauler": {"shop": "shipwright", "price": 180},
	"ship_corvette": {"hoard": true},
	"engine": {"hoard": true},
}

## how a recipe is learned (LEARN, or worked out for gear and furniture)
func learn_of(r: Dictionary) -> Dictionary:
	var id := String(r["id"])
	if LEARN.has(id):
		return LEARN[id]
	if r.has("learn"):
		return r["learn"]                 # (a plan's own: Build.plans)
	if r.has("gear"):
		# (27 Nov, the user chose "study artifacts" for how the better recipes are learned: an artifact of the piece's
		# world, studied at a Lectern, teaches it; `game.study_pool`)
		var kinds := gear_kinds(id)
		var sk := String(kinds[0]) if not kinds.is_empty() else ""
		var ores: Array = r["ores"]
		if GEAR[id].has("core"):
			return {"study": sk, "hoard": true}
		if ores.size() > 1:
			return {"hoard": true, "study": sk}
		var n := 0
		for gid in GEAR:
			if gid == id:
				break
			if gear_ores(gid).size() == 1 and int(gear_ores(gid)[0]) == int(ores[0]):
				n += 1
		if n == 0:
			return {"find": [int(ores[0])]}
		if n == 1:
			return {"shop": "smithy", "kind": ore_kind(int(ores[0])), "price": 70, "study": sk}
		return {"hoard": true, "study": sk}
	return {"start": true}

const PLAN_HALVES := 2      # the Wisp Skiff's plans: a half from each guardian beaten, two halves teach it
const LEARN_WHO := {"smithy": "smiths", "shop": "shopkeepers", "tavern": "tavern keepers", "inn": "innkeepers"}
## where a recipe you don't know yet is learned, for the recipe book
func learn_hint(r: Dictionary) -> String:
	var L := learn_of(r)
	var ways := []
	if L.has("find"):
		var nm := []
		for m in L["find"]:
			nm.append(NAMES[int(m)])
		ways.append("learned the first time you find %s" % " or ".join(nm))
	if L.has("scroll"):
		ways.append(["a recipe scroll in chests", "a recipe scroll in chests deep down, or in ruins, keeps and mines", "a recipe scroll in dungeons and temples"][clampi(int(L["scroll"]) - 1, 0, 2)])
	if L.has("shop"):
		var kd := String(L.get("kind", ""))
		ways.append("sold by village %s%s" % [LEARN_WHO.get(String(L["shop"]), "keepers"), (" on %s worlds" % kd) if kd != "" else ""])
	if L.has("hoard"):
		ways.append("in a guardian's hoard or a crypt's reliquary")
	if L.has("study"):
		var skd := String(L["study"])
		ways.append("studied from an artifact%s at a Lectern" % ((" found on a %s world" % ("deep ocean" if skd == "abyss" else skd)) if skd != "" else ""))
	if L.has("guardians"):
		ways.append("its plans are torn in halves that the guardians keep: summon and beat %d of them" % int(L["guardians"]))
	var t := "; or ".join(ways)
	return t.substr(0, 1).to_upper() + t.substr(1)

## a planet's own ore (KIND_ORES), or -1 (a temperate world has none of its own)
func kind_ore(pl: Dictionary) -> int:
	var ko: Dictionary = KIND_ORES.get(String(pl.get("kind", "temperate")), {})
	return int(ko["mat"]) if not ko.is_empty() else -1

## which kind of planet an ore comes from ("" for none)
func ore_kind(mat: int) -> String:
	for k in KIND_ORES:
		if int(KIND_ORES[k]["mat"]) == mat:
			return k
	return ""

## a planet's climate and settlement (see CLIMATES), every key filled in
func climate(pl: Dictionary) -> Dictionary:
	var out := {"storm": 1.0, "wind": 0.0, "fog": 0.0, "heat": 0.0, "freeze": 0.0, "dust": 0.0, "wild": 1.0,
		"cold": 0.0, "sun": 0.0, "miasma": 0.0, "deep": 0.0, "crush": 0.0, "pressure": 0.0, "flare": 0.0, "void": 0.0, "settle": 1.0, "towns": 1.0, "ruin": 0.0,
		"belt": Color(0.45, 0.7, 1.0)}
	var c: Dictionary = CLIMATES.get(String(pl.get("kind", "temperate")), {})
	for k in c:
		out[k] = c[k]
	return out

## The kinds of planet a system grows (sizes before PLANET_SCALE; magma: the mantle's top as a share
## of the radius; sea: its level in cells under the mean surface, -1 for none; must: biomes it always
## has). A planet with any ocean always has a sea.
const PLANET_KINDS := {
	"temperate": {"pool": {"forest": 3, "jungle": 2, "marsh": 2, "tundra": 2, "mountain": 2, "savanna": 2, "desert": 2, "grove": 2},
		"n": [6, 8], "must": ["forest"], "radius": [1250, 1450], "sea": [-1, -1], "lava": [0.8, 1.2], "rich": [0.9, 1.1],
		"magma": [0.42, 0.5], "sky": Color(1, 1, 1), "adj": ["temperate cradle", "green", "gentle", "living"]},
	"volcanic": {"pool": {"ashland": 5, "basalt": 3, "mountain": 2, "desert": 1}, "pool_v1": {"ashland": 6, "mountain": 2, "desert": 1},
		"n": [4, 6], "must": ["ashland", "ashland"], "radius": [1000, 1200], "sea": [-1, -1], "lava": [2.2, 3.0], "rich": [1.3, 1.5],
		"magma": [0.6, 0.72], "sky": Color(1.25, 0.78, 0.7), "adj": ["volcanic", "smouldering", "burning"]},
	"ocean": {"pool": {"ocean": 5, "kelp": 3, "forest": 1, "marsh": 1, "tundra": 1, "jungle": 1}, "pool_v1": {"ocean": 6, "forest": 1, "marsh": 1, "tundra": 1, "jungle": 1},
		"n": [5, 8], "must": ["ocean", "ocean", "ocean"], "radius": [1450, 1700], "sea": [20, 32], "lava": [0.6, 1.0], "rich": [1.1, 1.3],
		"magma": [0.36, 0.44], "sky": Color(0.85, 1.05, 1.15), "adj": ["water", "storm-swept", "island"]},
	"desert": {"pool": {"desert": 5, "saltflats": 3, "mountain": 2, "savanna": 2, "ashland": 1}, "pool_v1": {"desert": 6, "mountain": 2, "savanna": 2, "ashland": 1},
		"n": [4, 6], "must": ["desert", "desert"], "radius": [1300, 1550], "sea": [-1, -1], "lava": [1.2, 1.8], "rich": [1.4, 1.6],
		"magma": [0.42, 0.5], "sky": Color(1.15, 1.0, 0.8), "adj": ["desert", "sun-baked", "parched"]},
	"marsh": {"pool": {"marsh": 4, "mangrove": 3, "grove": 2, "jungle": 2, "tundra": 1}, "pool_v1": {"marsh": 5, "grove": 2, "jungle": 2, "tundra": 1},
		"n": [5, 7], "must": ["marsh", "marsh"], "radius": [900, 1100], "sea": [14, 20], "lava": [0.8, 1.2], "rich": [1.5, 1.7],
		"magma": [0.6, 0.66], "sky": Color(0.85, 1.0, 0.85), "adj": ["marsh", "drowned", "misty"]},
	"frozen": {"pool": {"tundra": 5, "crystalfields": 3, "mountain": 3, "grove": 1, "forest": 1}, "pool_v1": {"tundra": 6, "mountain": 3, "grove": 1, "forest": 1},
		"n": [4, 7], "must": ["tundra", "tundra"], "radius": [1100, 1400], "sea": [-1, -1], "lava": [0.6, 1.0], "rich": [1.3, 1.5],
		"magma": [0.42, 0.5], "sky": Color(0.9, 0.97, 1.12), "adj": ["frozen", "ice-bound", "wind-scoured"]},
	"wild": {"pool": {"elder": 4, "forest": 1, "jungle": 1, "marsh": 1, "tundra": 1, "mountain": 1, "savanna": 1, "desert": 1, "grove": 1, "ashland": 1, "ocean": 1,
		"basalt": 0.5, "kelp": 0.5, "saltflats": 0.5, "mangrove": 0.5, "crystalfields": 0.5, "meadow": 0.5},
		"pool_v1": {"forest": 1, "jungle": 1, "marsh": 1, "tundra": 1, "mountain": 1, "savanna": 1, "desert": 1, "grove": 1, "ashland": 1, "ocean": 1},
		"n": [6, 8], "must": [], "radius": [1200, 1600], "sea": [-1, -1], "lava": [0.9, 1.6], "rich": [1.3, 1.6],
		"magma": [0.42, 0.55], "sky": Color(1.05, 0.95, 1.1), "adj": ["strange", "wild", "patchwork"]},
	# a world of kingdoms: towns, castles and keeps on every good stretch of land (CLIMATES "realm")
	"realm": {"pool": {"meadow": 4, "forest": 3, "savanna": 3, "mountain": 2, "tundra": 1, "desert": 1, "grove": 1}, "pool_v1": {"forest": 3, "savanna": 3, "mountain": 2, "tundra": 1, "desert": 1, "grove": 1},
		"n": [5, 7], "must": ["forest", "savanna"], "radius": [1300, 1550], "sea": [-1, -1], "lava": [0.8, 1.1], "rich": [1.2, 1.4],
		"magma": [0.42, 0.5], "sky": Color(1.04, 1.0, 0.95), "adj": ["settled", "crowded", "kingdom", "old"]},
}
const PLANET_ORDER := ["volcanic", "ocean", "desert", "marsh", "frozen", "wild", "realm"]
const BIOME_WORDS := {"forest": "woods", "jungle": "jungle", "marsh": "bogs", "tundra": "snowfields", "mountain": "peaks",
	"savanna": "grasslands", "desert": "dunes", "grove": "mushroom groves", "ashland": "ash plains", "ocean": "seas", "abyss": "abyssal deeps", "giant": "cloud seas", "slag": "slag crusts", "corona": "molten seas", "rift": "rifts",
	"basalt": "basalt columns", "kelp": "kelp isles", "saltflats": "salt flats", "mangrove": "mangroves", "crystalfields": "crystal fields", "elder": "elder forests", "meadow": "flower meadows"}
const NAME_A := ["Ver", "Cin", "Thal", "Ser", "Fen", "Ar", "Bel", "Cor", "Dra", "El", "Gal", "Hal", "Ith", "Kel", "Lor", "Mor",
	"Nev", "Or", "Pyr", "Quel", "Ryn", "Syl", "Tor", "Ul", "Vel", "Wyn", "Zar", "Ash", "Brim", "Cal", "Del", "Em", "Fal", "Gry",
	"Hes", "Ka", "Mal", "Nim", "Oss", "Per", "Rhe", "Sol", "Tav", "Va", "Yr"]
const NAME_B := ["", "", "", "a", "e", "i", "o", "an", "el", "or", "is", "en", "ar", "u"]
const NAME_C := ["dance", "drel", "lassa", "re", "hollow", "mere", "holm", "dor", "eth", "ion", "ara", "ox", "une", "ys", "ath",
	"eil", "ant", "ora", "is", "ul", "wyn", "mar", "thas", "vane", "ris", "gard", "phe", "dun", "nor", "lis"]

func make_planet(i: int) -> Dictionary:
	return make_planet_for(world_seed, i)

## the cache's key for planet i of system ws (its biome set and its terrain set: a planet grows differently by both)
func planet_key(ws: int, i: int) -> String:
	return "%d:%d:%s:%d:%s" % [ws, i, "v1" if legacy_biomes.has(i) else "v2", terrain_of(i), "s" if small_worlds.has(i) else "g"]

## Terrain 4 (27 Nov; user: "higher mountains and lower valleys but over a bit larger distances ... trees dont grow on
## super steep slopes ... caves going into the sides of mountains. you might have to raise the upper atmosphere"): on a
## journey of terrain 3, every world first made from now on; one made before keeps terrain 3 (`t3_worlds`: the worlds
## with a world file when its save was first loaded after this came in; saved as "t3_worlds", "t4set"). Exotic worlds
## keep the journey's.
const T4_SET := 1
var t3_worlds := {}
func terrain_of(i: int) -> int:
	if terrain >= 3 and i < EXOTIC and not t3_worlds.has(i):
		return 4
	return mini(terrain, 3) if terrain >= 3 else terrain
## a planet's atmosphere height (terrain 4's is higher)
func atmo_of(pl: Dictionary) -> float:
	return float(pl.get("atmo", ATMO_BASE))

## Bigger worlds (27 Nov; user: "make the worlds larger still while not making it to hard to find key quest and
## progression enemies"; chose 1.5x with the wisp's guidance): a world first made from now on is WORLD_GROWTH times as
## big round (the exotic ones as they were); one made before keeps its size (`small_worlds`: the journey's planets with
## a world file when the save was first loaded after this came in; saved as "small_worlds", GROWTH_SET "gset").
const WORLD_GROWTH := 1.5
const GROWTH_SET := 1
var small_worlds := {}
func growth_of(i: int) -> float:
	return 1.0 if small_worlds.has(i) or i >= EXOTIC else WORLD_GROWTH

## planet i of the system grown from ws (0: the classic one); a fresh copy each time
func make_planet_for(ws: int, i: int) -> Dictionary:
	var key := planet_key(ws, i)
	if not _planet_cache.has(key):
		var npl: Dictionary = _exotic_planet(ws, i) if i >= EXOTIC else (_classic_planet(i) if ws == 0 else _grown_planet(ws, i))
		npl["terrain"] = terrain_of(i)
		npl["atmo"] = ATMO_HIGH if terrain_of(i) >= 4 else ATMO_BASE
		_planet_cache[key] = npl
	return (_planet_cache[key] as Dictionary).duplicate(true)

func _classic_planet(i: int) -> Dictionary:
	var base: Dictionary = PLANETS[i % PLANETS.size()].duplicate(true)
	var cycle := i / PLANETS.size()
	base["index"] = i
	base["seed"] = 1337 + i * 7919
	base["kind"] = ["temperate", "volcanic", "ocean", "desert", "marsh"][i % PLANETS.size()]
	if cycle > 0:
		base["name"] = "%s %d" % [base["name"], cycle + 1]
	base["rich"] = float(base["rich"]) * (1.0 + cycle * 0.25)
	# depths were set for a planet of Verdance's size: the mantle sits as deep in proportion
	base["radius"] = float(base["radius"]) * PLANET_SCALE * growth_of(i)
	base["magmaR"] = float(base["magmaR"]) * float(base["radius"]) / 1304.0
	return base

## which kind planet i of the system grown from ws is (the first always temperate)
func _planet_kind(ws: int, i: int) -> String:
	if i == 0:
		return "temperate"
	var krng := RandomNumberGenerator.new()
	krng.seed = hash([ws, i / 5, 3])
	var order := PLANET_ORDER.duplicate()
	for q in range(order.size() - 1, 0, -1):
		var r := krng.randi_range(0, q)
		var t = order[q]
		order[q] = order[r]
		order[r] = t
	if i < 5:
		# (the first system always has a planet the skiff alone can reach: user, 24 Nov)
		var open_one := false
		for q0 in 4:
			if OPEN_KINDS.has(order[q0]):
				open_one = true
		if not open_one:
			for q1 in range(4, order.size()):
				if OPEN_KINDS.has(order[q1]):
					var t1 = order[3]
					order[3] = order[q1]
					order[q1] = t1
					break
		return order[(i - 1) % order.size()]
	# later rounds: any kind, a temperate one now and then
	return "temperate" if i % 5 == 0 else order[(i % 5 - 1) % order.size()]

## A deep ocean world: the abyss most of the way round (its floor 400-480 cells under the sea), a shelf or
## two, and a couple of narrow islands (where you come down, and where the tide-stones stand)
func _exotic_planet(ws: int, i: int) -> Dictionary:
	if exotic_kind(i) == "giant":
		return _giant_planet(ws, i)
	if exotic_kind(i) == "star":
		return _star_planet(ws, i)
	if exotic_kind(i) == "void":
		return _void_planet(ws, i)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([ws, i, 47])
	var r := system_of(i)
	var bl := ["abyss", "ocean", "jungle", "ocean", "abyss", "abyss", "forest", "abyss"]
	var wd := [1.9, 0.55, 0.32, 0.5, 1.5, 1.7, 0.36, 1.6]
	var rot := rng.randi_range(0, bl.size() - 1)
	var bl2 := []
	var ws_ := PackedFloat32Array()
	var wt := 0.0
	for q in bl.size():
		bl2.append(bl[(q + rot) % bl.size()])
		var w := float(wd[(q + rot) % bl.size()]) * rng.randf_range(0.85, 1.15)
		ws_.append(w)
		wt += w
	var starts := PackedFloat32Array()
	var acc := 0.0
	for q in bl2.size():
		starts.append(acc / wt)
		acc += ws_[q]
	var nrng := RandomNumberGenerator.new()
	nrng.seed = hash([ws, i, 13])
	var pname := String(NAME_A[nrng.randi_range(0, NAME_A.size() - 1)]) + String(NAME_C[nrng.randi_range(0, NAME_C.size() - 1)]) + " Deep"
	var radius := rng.randf_range(1450.0, 1650.0) * PLANET_SCALE
	return {"name": pname, "index": i, "kind": "abyss", "exotic": "abyss", "seed": 1 + posmod(hash([ws, i, 5]), 0xFFFFFE),
		"guardians": ["ocean"], "radius": radius,
		"desc": "A deep ocean world: a sea hundreds of fathoms deep over a drowned land, a few islands, and a storm that never ends.",
		"biomes": bl2, "starts": starts, "magmaR": radius * rng.randf_range(0.34, 0.4), "sea": rng.randf_range(8.0, 12.0),
		"rich": 1.3 * (1.0 + r * 0.25), "lava": 0.5, "sky": Color(0.8, 0.98, 1.15)}

## A gas giant: one biome all round (the cloud sea, its floor far under the deck, out of reach), big, banded
## amber and rust; buildings.gd grows its floating islands, beacons and the Eye.
const GIANT_NAMES := ["Thunder", "Gale", "Storm", "Tempest", "Squall", "Halo"]
func _giant_planet(ws: int, i: int) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([ws, i, 53])
	var r := system_of(i)
	var bl := []
	var starts := PackedFloat32Array()
	for q in 8:
		bl.append("giant")
		starts.append(float(q) / 8.0)
	var nrng := RandomNumberGenerator.new()
	nrng.seed = hash([ws, i, 13])
	var pname := String(NAME_A[nrng.randi_range(0, NAME_A.size() - 1)]) + String(NAME_C[nrng.randi_range(0, NAME_C.size() - 1)]) + " " + String(GIANT_NAMES[nrng.randi_range(0, GIANT_NAMES.size() - 1)])
	var radius := rng.randf_range(1500.0, 1700.0) * PLANET_SCALE
	return {"name": pname, "index": i, "kind": "giant", "exotic": "giant", "seed": 1 + posmod(hash([ws, i, 5]), 0xFFFFFE),
		"guardians": [], "radius": radius,
		"desc": "A gas giant: islands of rock adrift over an endless sea of cloud, no ground to be found under it, and a storm that never sleeps.",
		"biomes": bl, "starts": starts, "magmaR": radius * 0.3, "sea": -1.0,
		"rich": 1.4 * (1.0 + r * 0.25), "lava": 0.3, "sky": Color(1.18, 0.96, 0.74)}

## A dying star: rafts of slag crust on a sea of molten light, small and bright. Its biggest raft but the one
## you land on ("sanctum": its biome index) carries the Sun Relay (buildings.gd `_star_relay`).
const STAR_NAMES := ["Pyre", "Ember", "Cinder", "Brand", "Flare", "Kindle"]
func _star_planet(ws: int, i: int) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([ws, i, 59])
	var r := system_of(i)
	# (the landing raft first of the slag, so you come down on it; the sanctum's raft the widest)
	var bl := ["slag", "corona", "slag", "corona", "slag", "corona", "slag", "corona"]
	var wd := [0.55, 0.8, 1.5, 0.75, 0.42, 0.7, 0.38, 0.6]
	var ws_ := PackedFloat32Array()
	var wt := 0.0
	for q in bl.size():
		var w := float(wd[q]) * rng.randf_range(0.88, 1.12)
		ws_.append(w)
		wt += w
	var starts := PackedFloat32Array()
	var acc := 0.0
	for q in bl.size():
		starts.append(acc / wt)
		acc += ws_[q]
	var nrng := RandomNumberGenerator.new()
	nrng.seed = hash([ws, i, 13])
	var pname := String(NAME_A[nrng.randi_range(0, NAME_A.size() - 1)]) + String(NAME_C[nrng.randi_range(0, NAME_C.size() - 1)]) + " " + String(STAR_NAMES[nrng.randi_range(0, STAR_NAMES.size() - 1)])
	var radius := rng.randf_range(1300.0, 1480.0) * PLANET_SCALE
	return {"name": pname, "index": i, "kind": "star", "exotic": "star", "seed": 1 + posmod(hash([ws, i, 5]), 0xFFFFFE),
		"guardians": [], "radius": radius, "sanctum": 2,
		"desc": "A dying star: its fire has crusted over in rafts of slag that drift on a sea of molten light, and flares burst up from below.",
		"biomes": bl, "starts": starts, "magmaR": radius * rng.randf_range(0.5, 0.56), "sea": rng.randf_range(9.0, 13.0),
		"rich": 1.5 * (1.0 + r * 0.25), "lava": 1.6, "sky": Color(1.3, 0.86, 0.58)}

## A black hole's Hollow: shards of the worlds it swallowed (forest, desert, tundra, jungle, a mushroom grove)
## over rifts whose floors lie far down in the dark, under a sky of bent starlight
const VOID_NAMES := ["Hollow", "Maw", "Abyss", "Silence", "Null", "Eclipse"]
func _void_planet(ws: int, i: int) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([ws, i, 61])
	var r := system_of(i)
	var bl := ["forest", "rift", "desert", "tundra", "rift", "jungle", "rift", "grove"]
	var wd := [0.62, 0.42, 0.5, 0.48, 0.4, 0.52, 0.38, 0.5]
	var ws_ := PackedFloat32Array()
	var wt := 0.0
	for q in bl.size():
		var w := float(wd[q]) * rng.randf_range(0.88, 1.12)
		ws_.append(w)
		wt += w
	var starts := PackedFloat32Array()
	var acc := 0.0
	for q in bl.size():
		starts.append(acc / wt)
		acc += ws_[q]
	var nrng := RandomNumberGenerator.new()
	nrng.seed = hash([ws, i, 13])
	var pname := String(NAME_A[nrng.randi_range(0, NAME_A.size() - 1)]) + String(NAME_C[nrng.randi_range(0, NAME_C.size() - 1)]) + " " + String(VOID_NAMES[nrng.randi_range(0, VOID_NAMES.size() - 1)])
	var radius := rng.randf_range(1150.0, 1300.0) * PLANET_SCALE
	return {"name": pname, "index": i, "kind": "void", "exotic": "void", "seed": 1 + posmod(hash([ws, i, 5]), 0xFFFFFE),
		"guardians": [], "radius": radius,
		"desc": "A black hole. Inside its horizon lies the Hollow: shards of the worlds it swallowed, adrift over rifts that unmake whatever falls in.",
		"biomes": bl, "starts": starts, "magmaR": radius * 0.3, "sea": -1.0,
		"rich": 1.6 * (1.0 + r * 0.25), "lava": 0.2, "sky": Color(0.42, 0.32, 0.66)}

func _grown_planet(ws: int, i: int) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([ws, i, 7])
	var kind := _planet_kind(ws, i)
	var kd: Dictionary = PLANET_KINDS[kind]
	var cycle := i / 5
	# biomes: the kind's must-haves, filled from its pool, then shuffled round the planet
	var n := rng.randi_range(int(kd["n"][0]), int(kd["n"][1]))
	if terrain >= 3:
		# (terrain 3, 27 Nov; user: chose "Wider biomes": each stretches farther round before the next starts) about
		# two thirds as many biomes round a planet, each half again as wide; never fewer than its must-haves and one
		n = maxi((kd["must"] as Array).size() + 1, int(round(float(n) * 0.65)))
	var bl: Array = (kd["must"] as Array).duplicate()
	var pool: Dictionary = kd["pool_v1"] if legacy_biomes.has(i) and kd.has("pool_v1") else kd["pool"]
	var tot := 0.0
	for bp_ in pool:
		tot += float(pool[bp_])
	while bl.size() < n:
		var r := rng.randf() * tot
		for bq in pool:
			r -= float(pool[bq])
			if r <= 0.0:
				bl.append(bq)
				break
	for q in range(bl.size() - 1, 0, -1):
		var r2 := rng.randi_range(0, q)
		var t = bl[q]
		bl[q] = bl[r2]
		bl[r2] = t
	# widths: each biome its own share of the way round (0.6 to 1.5 of an even share)
	var ws_ := PackedFloat32Array()
	var wt := 0.0
	for q in bl.size():
		ws_.append(rng.randf_range(0.6, 1.5))
		wt += ws_[q]
	var starts := PackedFloat32Array()
	var acc := 0.0
	for q in bl.size():
		starts.append(acc / wt)
		acc += ws_[q]
	var radius := rng.randf_range(float(kd["radius"][0]), float(kd["radius"][1])) * PLANET_SCALE * growth_of(i)
	var sea := -1.0
	if float(kd["sea"][0]) >= 0.0:
		sea = rng.randf_range(float(kd["sea"][0]), float(kd["sea"][1]))
	if (bl.has("ocean") or bl.has("kelp")) and sea < 0.0:
		sea = rng.randf_range(20.0, 30.0)
	var sky: Color = kd["sky"]
	sky = Color(sky.r + rng.randf_range(-0.06, 0.06), sky.g + rng.randf_range(-0.06, 0.06), sky.b + rng.randf_range(-0.06, 0.06))
	# a name from parts, never one another planet of the round already has
	var pname := ""
	for tries in 20:
		var nrng := RandomNumberGenerator.new()
		nrng.seed = hash([ws, i, 13, tries])
		pname = String(NAME_A[nrng.randi_range(0, NAME_A.size() - 1)]) + String(NAME_B[nrng.randi_range(0, NAME_B.size() - 1)]) + String(NAME_C[nrng.randi_range(0, NAME_C.size() - 1)])
		var clash := false
		for o in range(i - i % 5, i):
			if String(make_planet_for(ws, o)["name"]).begins_with(pname):
				clash = true
		if not clash:
			break
	if cycle > 0:
		pname = "%s %s" % [pname, ["", "II", "III", "IV", "V", "VI"][mini(cycle, 5)]]
	# what it's like, from its kind and its commonest biomes
	var counts := {}
	for bc in bl:
		counts[bc] = int(counts.get(bc, 0)) + 1
	var common: Array = counts.keys()
	common.sort_custom(func(ca, cb): return int(counts[ca]) > int(counts[cb]))
	var words := []
	for cw in common.slice(0, 3):
		words.append(BIOME_WORDS[cw])
	var list := String(words[0]) if words.size() == 1 else ", ".join(words.slice(0, words.size() - 1)) + " and " + String(words[-1])
	var adjs: Array = kd["adj"]
	var adj := String(adjs[rng.randi_range(0, adjs.size() - 1)])
	var desc := "%s %s world of %s." % ["An" if "aeiou".contains(adj.left(1)) else "A", adj, list]
	# which biomes have a guardian: not all of them; more on the planets further on (2 on the first,
	# 2-4 on the rest of its round, two more each round after)
	var distinct := []
	for bd_ in bl:
		if not distinct.has(bd_) and BOSSES.has(bd_):
			distinct.append(bd_)
	for q2 in range(distinct.size() - 1, 0, -1):
		var r3 := rng.randi_range(0, q2)
		var t3 = distinct[q2]
		distinct[q2] = distinct[r3]
		distinct[r3] = t3
	var ng: int = 2 if i == 0 else int([2, 3, 3, 4, 4][i % 5]) + cycle * 2 + rng.randi_range(-1, 0)
	var guardians: Array = distinct.slice(0, clampi(ng, 1, distinct.size()))
	return {"name": pname, "index": i, "kind": kind, "seed": 1 + posmod(hash([ws, i, 5]), 0xFFFFFE), "guardians": guardians,
		"radius": radius, "desc": desc, "biomes": bl, "starts": starts,
		"magmaR": radius * rng.randf_range(float(kd["magma"][0]), float(kd["magma"][1])), "sea": sea,
		"rich": rng.randf_range(float(kd["rich"][0]), float(kd["rich"][1])) * (1.0 + cycle * 0.25),
		"lava": rng.randf_range(float(kd["lava"][0]), float(kd["lava"][1])), "sky": sky}

## where each of a planet's biomes starts, as a share of the way round (an even share each unless
## the planet says otherwise)
func biome_starts(pl: Dictionary) -> PackedFloat32Array:
	if pl.has("starts"):
		return pl["starts"]
	var st := PackedFloat32Array()
	var n: int = (pl["biomes"] as Array).size()
	for q in n:
		st.append(float(q) / float(n))
	return st

## the middle of a planet's biome b, as an angle
func biome_mid(pl: Dictionary, b: int) -> float:
	var st := biome_starts(pl)
	var hi := st[b + 1] if b + 1 < st.size() else 1.0
	return (st[b] + hi) * 0.5 * TAU

## which of a planet's biomes is at angle a (its index)
func biome_index_at(pl: Dictionary, a: float) -> int:
	var st := biome_starts(pl)
	var u := fposmod(a, TAU) / TAU
	var bi := st.size() - 1
	for q in range(1, st.size()):
		if u < st[q]:
			bi = q - 1
			break
	return bi

# ---------------------------------------------------------------- spells ----
const SPELL_ORDER := ["mote", "spark", "conjure", "unmake", "fireball", "tide", "frost", "quake", "blink", "starfall", "mend", "recall",
	"cinder", "tidal", "sunlance", "mire", "glacier", "thorns", "sovereign", "leviathan"]
## "single": one cast a click (let go and click again; holding the button doesn't repeat it: main `cast_latch`)
const SPELLS := {
	"mote": {"name": "Wisp Mote", "mana": 8.0, "cd": 34, "single": true, "color": Color(0.62, 0.9, 1.0), "desc": "A little drifting light a click. Stings foes; too weak to chip stone."},
	"spark": {"name": "Spark Bolt", "mana": 12.0, "cd": 30, "single": true, "color": Color(1.0000, 0.9020, 0.5020), "desc": "One crackling bolt a click. Chips terrain, stings foes."},
	"conjure": {"name": "Conjure", "mana": 0.0, "cd": 2, "color": Color(0.7451, 1.0000, 0.7451), "desc": "Place what's in your hand. Q/E step along the belt."},
	"unmake": {"name": "Unmake", "mana": 0.0, "cd": 2, "color": Color(1.0, 0.55, 0.45), "desc": "Take away what's built or grown: press, drag, let go. G: line, rectangle, frame or level the ground; V: blocks, back walls, furniture or everything; [ ] thickness."},
	"fireball": {"name": "Fireball", "mana": 18.0, "cd": 28, "color": Color(1.0000, 0.4706, 0.1569), "desc": "Explodes and ignites anything that burns."},
	"tide": {"name": "Tidecall", "mana": 14.0, "cd": 22, "color": Color(0.3529, 0.6275, 1.0000), "desc": "Bursts into water. Cools lava into obsidian."},
	"frost": {"name": "Frostbite", "mana": 12.0, "cd": 18, "color": Color(0.6667, 0.9412, 1.0000), "desc": "Freezes water and lava. Slows foes."},
	"quake": {"name": "Quake Orb", "mana": 40.0, "cd": 60, "color": Color(0.7843, 0.5490, 1.0000), "desc": "A heavy orb that shatters a huge cavity."},
	"blink": {"name": "Blink", "mana": 22.0, "cd": 30, "color": Color(0.55, 0.95, 1.0), "desc": "Step through space to the cursor."},
	"starfall": {"name": "Starfall", "mana": 45.0, "cd": 70, "color": Color(1.0, 0.82, 0.45), "desc": "Calls a star down from the sky onto where you aim: a huge blast of starlight."},
	"mend": {"name": "Mending", "mana": 60.0, "cd": 600, "color": Color(0.55, 1.0, 0.62), "desc": "Knit your wounds: 30 health over a second. Ten seconds to recover."},
	# (26 Nov, "more kinds of light (... a light spell)"): main `_wisplight`
	"wisplight": {"name": "Wisplight", "mana": 10.0, "cd": 20, "single": true, "color": Color(0.7, 0.92, 1.0), "desc": "Hangs a light of wisp-fire where you point, and it stays (up to ten; the oldest goes out). Cast it on one again and it goes out."},
	"recall": {"name": "Wisp Recall", "mana": 30.0, "cd": 1200, "single": true, "color": Color(0.8, 0.62, 1.0), "desc": "Hold still a moment and the wisp carries you into your ship's pocket, from anywhere. Its arch takes you back where you were. Being hurt breaks it. Twenty seconds to recover."},
	# the core spells ("art": the glyph they share; "snd": their sound)
	"cinder": {"name": "Cinderstorm", "mana": 30.0, "cd": 40, "single": true, "color": Color(1.0, 0.45, 0.12), "art": "fireball", "snd": "fire", "desc": "Three fireballs in a fan, each bursting into flame."},
	"tidal": {"name": "Tidal Surge", "mana": 28.0, "cd": 45, "single": true, "color": Color(0.25, 0.6, 1.0), "art": "tide", "snd": "water", "desc": "A great wave: floods where it lands and hurls every foe near it back."},
	"sunlance": {"name": "Sunlance", "mana": 24.0, "cd": 26, "single": true, "color": Color(1.0, 0.88, 0.35), "art": "spark", "snd": "spark", "desc": "A lance of sunlight, fast and straight: a heavy blow, and fire where it strikes."},
	"mire": {"name": "Mire Grasp", "mana": 22.0, "cd": 40, "single": true, "color": Color(0.45, 0.75, 0.3), "art": "mire", "snd": "water", "desc": "A bog wells up where it lands: every foe near it is mired and slowed."},
	"glacier": {"name": "Glacier Nova", "mana": 32.0, "cd": 50, "single": true, "color": Color(0.65, 0.92, 1.0), "art": "frost", "snd": "frost", "desc": "A burst of deep cold: freezes water and lava wide around and slows every foe in it a long while."},
	"thorns": {"name": "Thornburst", "mana": 20.0, "cd": 30, "single": true, "color": Color(0.6, 0.85, 0.3), "art": "thorns", "snd": "spark", "desc": "Five thorns in a wide fan: deadly up close."},
	"sovereign": {"name": "Sovereign Bolt", "mana": 30.0, "cd": 36, "single": true, "color": Color(0.85, 0.88, 1.0), "art": "sovereign", "snd": "rare", "desc": "A silver bolt of royal will: a heavy blow that heals you as it strikes."},
	"leviathan": {"name": "Leviathan's Wrath", "mana": 55.0, "cd": 80, "single": true, "color": Color(0.5, 0.35, 1.0), "art": "quake", "snd": "boom", "desc": "The abyss in an orb: a crushing blast that tears the ground and floods it."},
}
## How each spell LOOKS (scripts/vfx.gd): "core" its white-hot heart, "glow" its halo and light, "glow_r" the
## halo's size, and a style for each part: "trail" (spark, flame, frost, water, rocks, star, ember: what it leaves
## as it flies, and how it's drawn), "impact" (zap, shatter, splash, quake, nova; explosions add vfx `blast`),
## "cast" (flick, burst, rune: a circle of runes round the caster). A new spell needs only an entry here.
const SPELL_FX := {
	"mote": {"core": Color(0.9, 1.0, 1.0), "glow": Color(0.45, 0.8, 1.0), "glow_r": 4.0, "trail": "spark", "impact": "zap", "cast": "flick"},
	"spark": {"core": Color(1.0, 1.0, 0.85), "glow": Color(1.0, 0.82, 0.3), "glow_r": 6.0, "trail": "spark", "impact": "zap", "cast": "flick"},
	"fireball": {"core": Color(1.0, 0.95, 0.7), "glow": Color(1.0, 0.42, 0.1), "glow_r": 11.0, "trail": "flame", "impact": "", "cast": "burst"},
	"frost": {"core": Color(0.92, 1.0, 1.0), "glow": Color(0.45, 0.8, 1.0), "glow_r": 8.0, "trail": "frost", "impact": "shatter", "cast": "flick"},
	"tide": {"core": Color(0.75, 0.9, 1.0), "glow": Color(0.2, 0.5, 1.0), "glow_r": 8.0, "trail": "water", "impact": "splash", "cast": "flick"},
	"quake": {"core": Color(0.95, 0.85, 1.0), "glow": Color(0.6, 0.3, 1.0), "glow_r": 12.0, "trail": "rocks", "impact": "quake", "cast": "rune"},
	"starfall": {"core": Color(1.0, 1.0, 0.95), "glow": Color(1.0, 0.75, 0.35), "glow_r": 12.0, "trail": "falling", "impact": "starburst", "cast": "starcall"},
	"blink": {"core": Color(0.9, 1.0, 1.0), "glow": Color(0.45, 0.9, 1.0)},
	"mend": {"core": Color(0.9, 1.0, 0.9), "glow": Color(0.45, 1.0, 0.55)},
	"wisplight": {"core": Color(0.95, 1.0, 1.0), "glow": Color(0.55, 0.85, 1.0)},
	"efire": {"core": Color(1.0, 0.85, 0.5), "glow": Color(1.0, 0.4, 0.15), "glow_r": 7.0, "trail": "ember"},
	"lavabomb": {"core": Color(1.0, 0.8, 0.4), "glow": Color(1.0, 0.35, 0.05), "glow_r": 9.0, "trail": "flame"},
	"meteor": {"core": Color(1.0, 0.95, 0.8), "glow": Color(1.0, 0.55, 0.2), "glow_r": 12.0, "trail": "star"},
	"cinder": {"core": Color(1.0, 0.95, 0.7), "glow": Color(1.0, 0.45, 0.12), "glow_r": 9.0, "trail": "flame", "impact": "", "cast": "rune"},
	"tidal": {"core": Color(0.8, 0.95, 1.0), "glow": Color(0.2, 0.55, 1.0), "glow_r": 12.0, "trail": "water", "impact": "splash", "cast": "rune"},
	"sunlance": {"core": Color(1.0, 1.0, 0.9), "glow": Color(1.0, 0.82, 0.3), "glow_r": 9.0, "trail": "star", "impact": "nova", "cast": "rune"},
	"mire": {"core": Color(0.75, 0.9, 0.6), "glow": Color(0.35, 0.65, 0.25), "glow_r": 9.0, "trail": "water", "impact": "splash", "cast": "rune"},
	"glacier": {"core": Color(0.95, 1.0, 1.0), "glow": Color(0.5, 0.85, 1.0), "glow_r": 11.0, "trail": "frost", "impact": "shatter", "cast": "rune"},
	"thorns": {"core": Color(0.9, 1.0, 0.7), "glow": Color(0.5, 0.8, 0.25), "glow_r": 5.0, "trail": "spark", "impact": "zap", "cast": "rune"},
	"sovereign": {"core": Color(1.0, 1.0, 1.0), "glow": Color(0.8, 0.85, 1.0), "glow_r": 9.0, "trail": "star", "impact": "nova", "cast": "rune"},
	"leviathan": {"core": Color(0.9, 0.85, 1.0), "glow": Color(0.45, 0.3, 1.0), "glow_r": 15.0, "trail": "rocks", "impact": "quake", "cast": "rune"},
}

## Health doesn't come back by itself: Healing Draughts (H to drink; forged, or found in chests) and
## the Mending spell are the only ways back up. Both heal over a moment, not at once.
const POTION_HEAL := 35.0
const POTION_CD := 600         # frames between draughts
const MEND_HEAL := 30.0
const HEAL_RATE := 0.5         # health per frame while healing
const PROJ := {
	"mote": {"speed": 3.6, "g": 0.0, "life": 34, "dmg": 6.0, "light": 12.0},
	"spark": {"speed": 5.5, "g": 0.0, "life": 40, "dmg": 11.0, "light": 18.2},
	"fireball": {"speed": 3.9, "g": 0.035, "life": 140, "dmg": 0.0, "light": 33.8},
	"tide": {"speed": 3.5, "g": 0.07, "life": 120, "dmg": 6.0, "light": 15.6},
	"frost": {"speed": 4.7, "g": 0.0, "life": 80, "dmg": 14.0, "light": 20.8},
	"quake": {"speed": 3.0, "g": 0.09, "life": 160, "dmg": 0.0, "light": 28.6},
	"starfall": {"speed": 3.4, "g": 0.02, "life": 160, "dmg": 0.0, "light": 41.6},
	"efire": {"speed": 2.2, "g": 0.0, "life": 200, "dmg": 12.0, "light": 18.2},
	# the core spells: "arts" is what one does where it lands (main `_arts_impact`, space.gd `_sbolt_impact`):
	# "hit" damage to what it struck, "blast" r / "bkind" / "bdmg" / "bpow" (+ the staff's tier) an explosion,
	# "splat" + "sr" matter laid there, "freeze" r frozen, "area" damage to every foe within "area_r" (thrown
	# back by "knock"), "slow" ticks to every foe within "slow_r", "heal" health back to you, "chip" r of rock
	# chipped; "multi" n of them in a fan "spread" (radians apart)
	"cinder": {"speed": 4.2, "g": 0.03, "life": 130, "dmg": 0.0, "light": 30.0, "multi": 3, "spread": 0.16, "arts": {"blast": 8.0, "bkind": 1, "bdmg": 32.0, "bpow": 0}},
	"tidal": {"speed": 3.6, "g": 0.05, "life": 130, "dmg": 0.0, "light": 22.0, "arts": {"splat": WATER, "sr": 14.0, "area": 22.0, "area_r": 22.0, "knock": 4.0}},
	"sunlance": {"speed": 9.0, "g": 0.0, "life": 60, "dmg": 0.0, "light": 36.0, "arts": {"hit": 60.0, "splat": FIRE, "sr": 2.5, "chip": 2.6}},
	"mire": {"speed": 3.4, "g": 0.06, "life": 130, "dmg": 0.0, "light": 14.0, "arts": {"splat": MUD, "sr": 9.0, "area": 14.0, "area_r": 20.0, "knock": 0.5, "slow": 320, "slow_r": 22.0}},
	"glacier": {"speed": 4.0, "g": 0.0, "life": 90, "dmg": 0.0, "light": 26.0, "arts": {"freeze": 16.0, "area": 34.0, "area_r": 24.0, "knock": 1.0, "slow": 420, "slow_r": 26.0}},
	"thorns": {"speed": 5.0, "g": 0.02, "life": 45, "dmg": 0.0, "light": 8.0, "multi": 5, "spread": 0.18, "arts": {"hit": 16.0, "chip": 1.6}},
	"sovereign": {"speed": 6.0, "g": 0.0, "life": 70, "dmg": 0.0, "light": 28.0, "arts": {"hit": 48.0, "heal": 10.0}},
	"leviathan": {"speed": 3.2, "g": 0.06, "life": 160, "dmg": 0.0, "light": 40.0, "arts": {"blast": 20.0, "bkind": 2, "bdmg": 95.0, "bpow": 1, "splat": WATER, "sr": 12.0}},
	"arrow": {"speed": 4.4, "g": 0.05, "life": 130, "dmg": 10.0, "light": 9.0, "col": Color(0.45, 1.0, 0.5)},   # (spectral: a faint green light)
	# the biome guardians' (scripts/boss_ai.gd): "col" their glow, "splat" what they leave where they land
	"venom": {"speed": 3.0, "g": 0.05, "life": 160, "dmg": 11.0, "light": 14.0, "col": Color(0.55, 1.0, 0.3)},
	"mudball": {"speed": 3.2, "g": 0.08, "life": 160, "dmg": 10.0, "light": 0.0, "col": Color(0.42, 0.32, 0.2), "splat": MUD},
	"ice": {"speed": 3.6, "g": 0.06, "life": 200, "dmg": 12.0, "light": 12.0, "col": Color(0.7, 0.92, 1.0), "splat": SNOW},
	"rock": {"speed": 3.0, "g": 0.09, "life": 220, "dmg": 16.0, "light": 0.0, "col": Color(0.55, 0.52, 0.5), "splat": GRAVEL},
	"sandball": {"speed": 3.4, "g": 0.07, "life": 160, "dmg": 9.0, "light": 0.0, "col": Color(0.93, 0.8, 0.5), "splat": SAND},
	"spore": {"speed": 1.6, "g": 0.0, "life": 260, "dmg": 9.0, "light": 16.0, "col": Color(0.8, 0.5, 1.0), "home": 0.03},
	"surge": {"speed": 3.2, "g": 0.03, "life": 180, "dmg": 11.0, "light": 10.0, "col": Color(0.4, 0.8, 1.0), "splat": WATER},
	# sky events' (main `_update_sky_events`): a meteorite coming down, an eruption's lava bombs
	"meteor": {"speed": 4.5, "g": 0.02, "life": 260, "dmg": 22.0, "light": 44.0, "col": Color(1.0, 0.75, 0.4)},
	"lavabomb": {"speed": 4.0, "g": 0.06, "life": 260, "dmg": 14.0, "light": 26.0, "col": Color(1.0, 0.4, 0.1), "splat": LAVA},
}

# ---------------------------------------------------------------- recipes ---
const RECIPES := [
	{"id": "plank", "cat": "Materials", "name": "Planks x4", "cost": {WOOD: 2}, "give": {PLANK: 4}, "desc": "Flammable building boards."},
	# (user, 25 Nov: "is there a way to get sand if there is no desert biome?" and no village to buy glass: a world
	# without a desert, an ocean or a village had no sand and so no glass, which the skiff needs)
	{"id": "sand", "cat": "Materials", "name": "Sand x4", "cost": {STONE: 4}, "give": {SAND: 4}, "desc": "Stone ground fine by the forge: fire it into glass in a Kiln."},
	{"id": "brick", "cat": "Materials", "name": "Bricks x4", "cost": {STONE: 3, DIRT: 1}, "give": {BRICK: 4}, "desc": "Tough blocks (staff tier 2 to carve)."},
	{"id": "masonry", "cat": "Materials", "name": "Stone Blocks x4", "cost": {STONE: 4}, "give": {MASONRY: 4}, "desc": "Strong building blocks (span 28)."},
	{"id": "torch", "cat": "Materials", "name": "Torches x4", "cost": {WOOD: 1, COAL: 1}, "give": {TORCH: 4}, "desc": "Light that never goes out."},
	{"id": "sandstone", "cat": "Materials", "name": "Sandstone x4", "cost": {SAND: 6}, "give": {SANDSTONE: 4}, "desc": "Pressed sand, for desert houses."},
	{"id": "obsid", "cat": "Materials", "name": "Obsidian x4", "cost": {LAVA: 4, WATER: 4}, "give": {OBSIDIAN: 4}, "desc": "Quench lava in water."},
	{"id": "spark", "cat": "Spells", "name": "Spark Bolt", "cost": {STONE: 24, COAL: 6, COPPER: 4}, "spell": "spark"},
	{"id": "levitate", "cat": "Staff & Body", "name": "Levitation", "cost": {COPPERBAR: 3, WISP: 4, LEAF: 10}, "desc": "Hold jump in the air to float on your mana. Wisp is cut with the Copper Focus; copper ingots come from a Smelter."},
	{"id": "fireball", "cat": "Spells", "name": "Fireball", "cost": {COAL: 12, COPPERBAR: 2}, "spell": "fireball"},
	{"id": "tide", "cat": "Spells", "name": "Tidecall", "cost": {WATER: 40, COPPERBAR: 1}, "spell": "tide"},
	{"id": "frost", "cat": "Spells", "name": "Frostbite", "cost": {FROST: 10, SNOW: 10}, "spell": "frost"},
	{"id": "quake", "cat": "Spells", "name": "Quake Orb", "cost": {WISP: 10, STONE: 40, COAL: 10}, "spell": "quake"},
	{"id": "blink", "cat": "Spells", "name": "Blink", "cost": {WISP: 6, CRYSTAL: 6}, "spell": "blink", "scroll": "scroll_blink"},
	{"id": "wisplight", "cat": "Spells", "name": "Wisplight", "cost": {WISP: 4, CRYSTAL: 2, GLASS: 2}, "spell": "wisplight"},
	{"id": "mend", "cat": "Spells", "name": "Mending", "cost": {WISP: 8, SHROOM: 12, CRYSTAL: 4}, "spell": "mend", "scroll": "scroll_mend"},
	{"id": "potion", "cat": "Potions", "name": "Healing Draught", "cost": {CRYSTAL: 2, SHROOM: 6, GLASS: 2}, "potion": 1, "desc": "Drink with H: 35 health over a moment."},
	{"id": "starfall", "cat": "Spells", "name": "Starfall", "cost": {EMBER: 12, OBSIDIAN: 6, COAL: 10}, "spell": "starfall", "scroll": "scroll_starfall"},
	# core spells: each kind of world's heart (the forge's "Core Arts"; learned on finding that core)
	{"id": "cinder", "cat": "Core Arts", "name": "Cinderstorm", "cost": {EMBERCORE: 10, EMBER: 8, COAL: 10}, "spell": "cinder"},
	{"id": "tidal", "cat": "Core Arts", "name": "Tidal Surge", "cost": {TIDECORE: 10, ABYSSPEARL: 4, GLASS: 6}, "spell": "tidal"},
	{"id": "sunlance", "cat": "Core Arts", "name": "Sunlance", "cost": {SUNCORE: 10, CRYSTAL: 6, GLASS: 6}, "spell": "sunlance"},
	{"id": "mire", "cat": "Core Arts", "name": "Mire Grasp", "cost": {MIRECORE: 10, MUD: 20, SHROOM: 8}, "spell": "mire"},
	{"id": "glacier", "cat": "Core Arts", "name": "Glacier Nova", "cost": {RIMECORE: 10, FROST: 10, ICE: 10}, "spell": "glacier"},
	{"id": "thorns", "cat": "Core Arts", "name": "Thornburst", "cost": {WILDCORE: 10, WOOD: 12, LEAF: 12}, "spell": "thorns"},
	{"id": "sovereign", "cat": "Core Arts", "name": "Sovereign Bolt", "cost": {CROWNCORE: 10, CRYSTAL: 6, WISPBAR: 4}, "spell": "sovereign"},
	{"id": "leviathan", "cat": "Core Arts", "name": "Leviathan's Wrath", "cost": {ABYSSCORE: 10, ABYSSPEARL: 10, STARIRON: 6}, "spell": "leviathan"},
	{"id": "tier2", "cat": "Staff & Body", "name": "Copper Focus", "cost": {COPPERBAR: 6, STONE: 20}, "desc": "Staff tier 2: Deepstone, Ember, Wisp, Brick, Lava; you dig faster for less mana, and mana comes back quicker. Copper ingots come from a Smelter (forged at the Wisp Forge, Workshops)."},
	# Delver's Runes (user, 23 Nov: "Mining is a little slow and i dont see anyway to upgrade it ... slow is fine in the
	# beggining but should get more powerful through progression"): each digs 30% faster (main `dig_speed`), the
	# second and third building on the one before
	{"id": "delve1", "cat": "Staff & Body", "name": "Delver's Rune", "cost": {COPPERBAR: 4, STONE: 30, COAL: 10}, "desc": "Bound into your staff: you dig 30% faster (the ground and asteroids, not the Remove tool)."},
	{"id": "delve2", "cat": "Staff & Body", "name": "Delver's Rune II", "cost": {WISPBAR: 4, OBSIDIAN: 6, CRYSTAL: 2}, "desc": "Another 30% faster digging, on top of the first rune."},
	{"id": "delve3", "cat": "Staff & Body", "name": "Delver's Rune III", "cost": {STARIRON: 4, WISPBAR: 4, CORE: 2}, "desc": "Another 30% faster digging, on top of the second rune."},
	{"id": "wide", "cat": "Staff & Body", "name": "Wide Excavation", "cost": {COPPERBAR: 3, CRYSTAL: 10}, "desc": "Bigger excavation radius (7.5 to 11)."},
	{"id": "vital", "cat": "Staff & Body", "name": "Vital Bloom", "cost": {SHROOM: 16, LEAF: 12}, "desc": "+50 max health."},
	{"id": "mana", "cat": "Staff & Body", "name": "Mana Crystal", "cost": {WISPBAR: 3, CRYSTAL: 8}, "desc": "+70 max mana, and it comes back almost half again as fast."},
	{"id": "ward", "cat": "Staff & Body", "name": "Heat Ward", "cost": {EMBER: 15, FROST: 10, OBSIDIAN: 6}, "desc": "Survive the mantle heat."},
	{"id": "tier3", "cat": "Staff & Body", "name": "Obsidian Focus", "cost": {OBSIDIAN: 15, EMBER: 12, WISPBAR: 2}, "desc": "Staff tier 3: Obsidian and Magma Rock; faster and cheaper digging still, and quicker mana."},
	{"id": "tier4", "cat": "Staff & Body", "name": "Core Siphon", "cost": {OBSIDIAN: 20, WISPBAR: 5}, "desc": "Staff tier 4: harvest the Planet Core; the fastest, cheapest digging and the quickest mana. Needs the Ember Heart."},
	# wards: each bears one kind of planet's hazard (HAZARDS); a guardian's relic can do it instead
	{"id": "hearth", "cat": "Wards", "name": "Hearth Charm", "cost": {EMBER: 10, COAL: 16, COPPERBAR: 2}, "desc": "Keeps a frozen world's cold off you under the open sky."},
	{"id": "sunveil", "cat": "Wards", "name": "Sun Veil", "cost": {GLASS: 10, LEAF: 12, COPPERBAR: 2}, "desc": "Shades you from a desert world's midday sun."},
	{"id": "fenmask", "cat": "Wards", "name": "Fen Mask", "cost": {SHROOM: 10, LEAF: 10, GLASS: 4}, "desc": "Lets you breathe a marsh world's choking fog."},
	{"id": "tidecharm", "cat": "Wards", "name": "Tide Charm", "cost": {WISPBAR: 3, GLASS: 6, COPPERBAR: 3}, "desc": "Bears the crushing deep of an ocean world's sea."},
	{"id": "solarshroud", "cat": "Wards", "name": "Solar Shroud", "cost": {FIREOPAL: 8, SUNSTONE: 8, OBSIDIAN: 10, CRYSTAL: 6}, "desc": "A shroud of opal and sunstone glass: a dying star's flares can't sear you under the open sky."},
	{"id": "depthseal", "cat": "Wards", "name": "Depth Seal", "cost": {ABYSSPEARL: 8, GLASS: 6, WISPBAR: 2}, "desc": "Bears the abyss of a deep ocean world, far below where the Tide Charm holds (wear both)."},
	{"id": "drive", "cat": "Travel", "name": "Core Drive", "cost": {CORE: 30, WISP: 10, COPPERBAR: 4}, "desc": "Your world's heart, bound in copper and wisp ore: the engine a ship is built round. Forge it before the Wisp Skiff. Needs the Core Siphon (to harvest the Planet Core)."},
	{"id": "skiff", "cat": "Travel", "name": "Wisp Skiff", "cost": {PLANK: 60, WOOD: 24, WISP: 20, WISPBAR: 4, COPPERBAR: 3, GLASS: 12}, "desc": "Your first ship, a Core Drive at its heart: a planked hull under a glass canopy, room for three crates. K calls it, F boards it; landed, G aboard goes below into its pocket dimension. It flies out into space and on to other worlds: any without a barrier round it."},
	{"id": "ship_cutter", "cat": "Travel", "name": "Wisp Cutter", "cost": {PLANK: 70, GLASS: 14, WISPBAR: 6, COPPERBAR: 6, STARIRON: 8}, "ship": "cutter", "desc": "A long, slim hull on swept wings: the fastest ship (speed x1.35), lightly built (armour x0.8), two crates, one gun."},
	{"id": "ship_hauler", "cat": "Travel", "name": "Wisp Hauler", "cost": {PLANK: 120, WOOD: 60, WISPBAR: 8, COPPERBAR: 10, HULL: 20}, "ship": "hauler", "desc": "A deep-bellied freighter with cargo pods: slow (x0.75) and sturdy (armour x1.3), twelve crates, no guns."},
	{"id": "ship_corvette", "cat": "Travel", "name": "Wisp Corvette", "cost": {HULL: 60, STARIRON: 16, WISPBAR: 10, XENITE: 8, GLASS: 12}, "ship": "corvette", "desc": "A plated warship with a turret: armour x1.7, its cannon fires two bolts at once, five crates."},
	{"id": "engine", "cat": "Travel", "name": "Star-Iron Engine", "cost": {STARIRON: 10, WISPBAR: 4, COPPERBAR: 5}, "desc": "Your skiff flies half again as fast, in the air and in space. Needs the skiff."},
	{"id": "shield", "cat": "Travel", "name": "Wisp Shield", "part": "part_shield", "cost": {HULL: 20, WISPBAR: 6, CRYSTAL: 8, COPPERBAR: 4}, "desc": "A bubble of wisp-light round your skiff, built round a Shield Emitter salvaged from a wreck: out in space it takes a lightning strike for you, then needs eight seconds to charge again."},
	{"id": "cannon", "cat": "Travel", "name": "Wisp Cannon", "part": "part_cannon", "cost": {HULL: 16, STARIRON: 6, WISPBAR: 5, COPPERBAR: 6}, "desc": "A bolt-thrower on your skiff, built round a Cannon Coil salvaged from a wreck: out in space the cast button fires it toward the cursor (6 mana a shot; the keys steer). Its bolts blast rock and hull apart."},
	{"id": "scanner", "cat": "Travel", "name": "Wisp Scanner", "part": "part_scanner", "cost": {XENITE: 12, CRYSTAL: 10, WISPBAR: 6, HULL: 10}, "desc": "A lens of alien glass fitted to your skiff, built round a Scanner Lens from a derelict station's vault: what you see round you reaches three times as far, systems are charted from farther off, and the nearest wreck and derelict station within reach are marked at the edge of the screen."},
	{"id": "keel", "cat": "Travel", "name": "Tempest Keel", "cost": {ABYSSPEARL: 12, STARIRON: 6, HULL: 10}, "desc": "A keel of pearl and star iron that rides out a maelstrom: the skiff passes every maelstrom (round the deep ocean worlds). Needs the skiff."},
	{"id": "lattice", "cat": "Travel", "name": "Storm Lattice", "cost": {COPPERBAR: 12, STARIRON: 6, GLASS: 8}, "desc": "A cage of copper and star iron round the skiff that grounds lightning: it carries the skiff through every storm belt (ocean worlds, and the Thunderhead round a gas giant). Needs the skiff."},
	{"id": "heatshield", "cat": "Travel", "name": "Heat Shield", "cost": {FIREOPAL: 10, OBSIDIAN: 20, STARIRON: 6, HULL: 12}, "desc": "A prow of obsidian and fire opal over plating: the skiff passes through a star's corona and down onto its crust. Needs the skiff."},
	{"id": "voidanchor", "cat": "Travel", "name": "Void Anchor", "cost": {VOIDESS: 20, XENITE: 8, STARIRON: 10, HULL: 10}, "desc": "An anchor of void essence that holds the skiff whole through a black hole's horizon: down into the Hollow inside. Needs the skiff."},
	{"id": "radward", "cat": "Travel", "name": "Radiation Ward", "cost": {HULL: 12, WISPBAR: 8, CRYSTAL: 6, STARIRON: 4}, "desc": "Hull plating salvaged from wrecks, lined with wisp and crystal: it turns the burning light of every radiation belt (desert and volcanic worlds), and a star's flares out in space, from the skiff. Needs the skiff."},
	{"id": "rimeprow", "cat": "Travel", "name": "Rime Prow", "cost": {XENITE: 8, STARIRON: 10, HULL: 16}, "desc": "A ram of star iron and alien chitin on the skiff's bow: it shoulders through every shard ring (frozen worlds) without holing the hull. Needs the skiff."},
	{"id": "sail", "cat": "Travel", "name": "Starsail", "cost": {STARIRON: 8, WISPBAR: 6, CRYSTAL: 6, PLANK: 20}, "desc": "A sail of wisp-light for the skiff: hold Shift while you fly it in open space and it runs up to eight times as fast, slowing by itself near planets and rock. For crossing between the stars; it burns a Wisp Cell every few seconds (refined at a smelter from wisp ore and coal, or bought at an outpost). Needs the skiff."},
	{"id": "beam", "cat": "Travel", "name": "Prospector's Beam", "cost": {STARIRON: 6, CRYSTAL: 3, GLASS: 8}, "desc": "Fitted to the skiff: hold dig while you fly it in space to mine asteroids at the cursor from aboard. Needs the skiff."},
	{"id": "harness", "cat": "Travel", "name": "Void Harness", "cost": {VOIDESS: 16, STARIRON: 6, WISPBAR: 4}, "desc": "Bands of void essence round your skiff's keel: a gravity well can never drag it past its edge, and skimming one flings you out much faster. Needs the skiff."},
]

# -------------------------------------------------------------- workshops ---
## Workshops (user, 22 Nov: "stations that process materials in the world with real fuel and fire ... and
## some secrets that can be discovered through experimenting"). A station is an object standing in the
## world (main `Station`, workshops.gd), forged at the Wisp Forge (Workshops) into the satchel and set down from it: load what it should work
## and feed its fire (F opens it), and it works batch after batch while you do other things. Its fire is
## real: it throws sparks that catch anything that burns beside it, and water puts it out. "burn": fuel
## used a tick while it works; "spark": how likely a check (every SPARK_EVERY ticks) lights what's next to it.
const STATIONS := {
	"kiln": {"name": "Kiln", "w": 16, "h": 17, "burn": 1.0, "spark": 0.3, "cost": {STONE: 24, DIRT: 12},
		"desc": "Fires sand into glass, clay into tiles and bricks, wood into charcoal."},
	"smelter": {"name": "Smelter", "w": 16, "h": 23, "burn": 2.0, "spark": 0.35, "cost": {STONE: 30, BRICK: 12, COPPER: 4},
		"desc": "Melts ore down into ingots. It eats fuel: coal burns longest."},
	"still": {"name": "Still", "w": 15, "h": 15, "burn": 0.6, "spark": 0.1, "cost": {GLASS: 6, COPPER: 8, PLANK: 6},
		"desc": "Steeps herbs and crystals in water over a low flame: draughts."},
	"anvil": {"name": "Anvil", "w": 13, "h": 8, "burn": 0.0, "spark": 0.0, "cost": {COPPERBAR: 6, STONE: 10},
		"desc": "Upgrade the gear you've forged here (F), level by level, each one making every effect of it stronger."},
	"altar": {"name": "Summoning Altar", "w": 22, "h": 15, "burn": 0.0, "spark": 0.0, "cost": {MASONRY: 24, STONE: 20, CRYSTAL: 2},
		"desc": "Lay a guardian's sigil on it (F) to call the guardian of the land it stands in. Build it where there's room to fight."},
	# (27 Nov: the better recipes are learned by studying artifacts found on far worlds)
	"lectern": {"name": "Lectern", "w": 12, "h": 17, "burn": 0.0, "spark": 0.0, "cost": {PLANK: 12, GLASS: 2, CRYSTAL: 1},
		"desc": "Lay an artifact you've found on it (F) and study it: in a little while it teaches you what its makers knew. It studies while you're on this world."},
}

## Summoning (user, 22 Nov: "maybe we move away from guardian lairs and go to a summoning them mechanic";
## chose an altar you build, and an offering you forge): each guardian's sigil is forged from its own
## land's matter (and a little copper and crystal), and laid on a Summoning Altar standing in that biome.
const SIGIL_MATS := {
	"forest": {LEAF: 20, WOOD: 12}, "jungle": {LEAF: 24, MUD: 10}, "marsh": {MUD: 16, SHROOM: 8},
	"tundra": {SNOW: 20, FROST: 8}, "mountain": {STONE: 30, FROST: 4}, "savanna": {DRYGRASS: 20, WOOD: 8},
	"desert": {SAND: 30, CACTUS: 8}, "grove": {MYCELIUM: 16, SHROOM: 10}, "ashland": {ASH: 20, EMBER: 8},
	"ocean": {WATER: 30, SAND: 10},
	"basalt": {DEEPSTONE: 24, EMBER: 4}, "kelp": {SAND: 20, LEAF: 16}, "saltflats": {SANDSTONE: 24, SAND: 10},
	"mangrove": {MUD: 16, WOOD: 12}, "crystalfields": {SNOW: 16, FROST: 10}, "elder": {WOOD: 24, LEAF: 16}, "meadow": {LEAF: 20, DIRT: 10},
}

## the older biome each new one borrows its buildings, dungeons and wardens' colours from (26 Nov)
const BASE_BIOME := {"basalt": "ashland", "kelp": "ocean", "saltflats": "desert", "mangrove": "marsh", "crystalfields": "tundra",
	"elder": "forest", "meadow": "forest"}
static func base_biome(b: String) -> String:
	return String(BASE_BIOME.get(b, b))
const SIGIL_COMMON := {COPPER: 4, CRYSTAL: 2}

## a guardian's sigil: its name for the forge and the satchel
static func sigil_name(biome: String) -> String:
	var n: String = BOSSES[biome]["name"]
	return "Sigil of " + (n.substr(4) if n.begins_with("The ") else n)

## the Wisp Forge's "Summoning" recipes: an altar's sigil for each guardian there is
func sigil_recipes() -> Array:
	var out := []
	for b in SIGIL_MATS:
		if not BOSSES.has(b):
			continue
		var cost: Dictionary = (SIGIL_MATS[b] as Dictionary).duplicate()
		for m in SIGIL_COMMON:
			cost[m] = int(cost.get(m, 0)) + int(SIGIL_COMMON[m])
		var bd: Dictionary = BOSSES[b]
		out.append({"id": "sigil_" + b, "cat": "Summoning", "name": sigil_name(b), "cost": cost, "sigil": b,
			"desc": "Lay it on a Summoning Altar in the %s to call %s, %s." % [String(BIOMES[b]["name"]) if BIOMES.has(b) else b, bd["name"], bd["title"]]})
	return out
## fuel for a station's fire: ticks of burning per unit
const FUEL_TICKS := {COAL: 900, WOOD: 300, PLANK: 300, TIMBER: 200, LEAF: 60, ROOT: 300}
const ANVIL_REACH := 48.0     # (cells from you to an anvil, to upgrade gear at it)
## What the stations make. A batch starts when what's loaded is EXACTLY the kinds of "in" (enough of each):
## a mix it doesn't know does nothing, so trying a mix out is how a secret is found. "give": materials, or
## "item": an items key (draughts, "potion") or "gear:<id>" (WORK_GEAR); "ticks" at full heat (a cold
## station warms up first); "night": only after dark; "secret": hidden until made once (its "hint" is
## heard from villagers or read in notes found in chests, `game.secret_hints`); "once": made only once.
## (27 Nov, user: "i think we should make the materials created with the workshops take more raw materials to make":
## glass, tiles and bricks two of the raw for one, ingots four ore, charcoal five wood for two; draughts and gear as before)
const PROCESS := [
	{"id": "k_glass", "at": "kiln", "in": {SAND: 6}, "give": {GLASS: 3}, "ticks": 240},
	{"id": "k_tile", "at": "kiln", "in": {DIRT: 5}, "give": {TILE: 3}, "ticks": 240},
	{"id": "k_brick", "at": "kiln", "in": {MUD: 5}, "give": {BRICK: 3}, "ticks": 240},
	{"id": "k_charcoal", "at": "kiln", "in": {WOOD: 5}, "give": {COAL: 2}, "ticks": 300},
	{"id": "k_obsidian", "at": "kiln", "in": {ASH: 4, SAND: 3}, "give": {OBSIDIAN: 2}, "ticks": 360, "secret": true,
		"name": "Kiln Obsidian", "hint": "Ash of a hearth fired with the stuff of glass sets black and hard as a vault's walls."},
	{"id": "k_prism", "at": "kiln", "in": {GLASS: 4, SHROOM: 2}, "give": {CRYSTAL: 1}, "ticks": 420, "secret": true,
		"name": "Grown Prism", "hint": "Glass fired round a glowing cap grows a prism of its own."},
	# (26 Nov, "more secrets per station")
	{"id": "k_kindled", "at": "kiln", "in": {STONE: 4, EMBER: 1}, "give": {MAGMAROCK: 2}, "ticks": 360, "secret": true,
		"name": "Kindled Stone", "hint": "Plain stone fired round an ember crystal wakes with the glow of the deep rock."},
	{"id": "s_copper", "at": "smelter", "in": {COPPER: 4}, "give": {COPPERBAR: 1}, "ticks": 200},
	{"id": "s_reclaim", "at": "smelter", "in": {HULL: 5, COAL: 2}, "give": {STARIRON: 1}, "ticks": 480, "secret": true,
		"name": "Reclaimed Star Iron", "hint": "A dead ship's plating, melted down hot enough, gives back the star iron it was made with."},
	{"id": "s_seal", "at": "smelter", "in": {OBSIDIAN: 3, EMBER: 2, COPPERBAR: 1}, "item": "gear:emberseal", "ticks": 540,
		"secret": true, "once": true, "name": "Ember Seal", "hint": "Obsidian and embers bound in a copper ring keep fire and lava off whoever wears it."},
	{"id": "s_wisp", "at": "smelter", "in": {WISP: 4}, "give": {WISPBAR: 1}, "ticks": 260},
	{"id": "s_cell", "at": "smelter", "in": {WISP: 3, COAL: 1}, "give": {WISPCELL: 2}, "ticks": 240},
	{"id": "s_band", "at": "smelter", "in": {COPPERBAR: 2, WISPBAR: 2, CRYSTAL: 1}, "item": "gear:wispband", "ticks": 480,
		"secret": true, "once": true, "name": "Wispsteel Band", "hint": "Copper and wisp melted into one ring with a prism set between them: spells come cheaper."},
	{"id": "s_edge", "at": "smelter", "in": {STARIRON: 2, COAL: 2, MAGMAROCK: 2}, "item": "gear:staredge", "ticks": 600,
		"secret": true, "once": true, "name": "Starsteel Edge", "hint": "Star iron melted with coal and the rock that glows in the deep takes an edge that sharpens every spell."},
	# the parts gear is built from (27 Nov, "multi-step crafting"; Defs.gear_cost)
	{"id": "k_lens", "at": "kiln", "in": {GLASS: 4, CRYSTAL: 1}, "give": {LENS: 1}, "ticks": 420},
	{"id": "s_frame", "at": "smelter", "in": {COPPERBAR: 2, WISPBAR: 1}, "give": {FRAME: 1}, "ticks": 420},
	{"id": "s_setting", "at": "smelter", "in": {STARIRON: 1, WISPCELL: 2, CRYSTAL: 1}, "give": {SETTING: 1}, "ticks": 600},
	{"id": "t_thread", "at": "still", "in": {LEAF: 6, WISP: 2, WATER: 2}, "give": {THREAD: 1}, "ticks": 420},
	{"id": "t_heal", "at": "still", "in": {SHROOM: 4, LEAF: 4, WATER: 4}, "item": "potion", "ticks": 300},
	{"id": "t_ember", "at": "still", "in": {SHROOM: 2, EMBER: 2, WATER: 4}, "item": "d_ember", "ticks": 360, "secret": true,
		"name": "Ember Draught", "hint": "A glowcap steeped with an ember crystal: drink it and fire forgets you."},
	{"id": "t_swift", "at": "still", "in": {CACTUS: 3, LEAF: 3, WATER: 4}, "item": "d_swift", "ticks": 360, "secret": true,
		"name": "Swiftfoot Draught", "hint": "Desert flesh and green leaves, stilled together, put a spring in your step."},
	{"id": "t_mana", "at": "still", "in": {WISP: 2, SHROOM: 2, WATER: 4}, "item": "d_mana", "ticks": 360, "secret": true,
		"name": "Mana Draught", "hint": "Wisp ore stilled with a glowcap fills the head with light: spells cost less."},
	{"id": "t_stone", "at": "still", "in": {GRAVEL: 3, SHROOM: 2, WATER: 4}, "item": "d_stone", "ticks": 360, "secret": true,
		"name": "Stoneskin Draught", "hint": "Gravel and a glowcap stilled together set the skin like stone: blows land softer."},
	{"id": "t_delve", "at": "still", "in": {COAL: 2, DRYGRASS: 3, WATER: 4}, "item": "d_delve", "ticks": 360, "secret": true,
		"name": "Delver's Brew", "hint": "The miners' brew: coal and dry grass stilled black. The staff bites deeper for it."},
	{"id": "t_moon", "at": "still", "in": {CRYSTAL: 1, SNOW: 4}, "item": "d_moon", "ticks": 420, "secret": true, "night": true,
		"name": "Moonlit Draught", "hint": "Snow and a prism stilled under the night sky keep a light about you, and only then."},
]
## gear only a workshop makes (a secret's "gear:<id>"): read by main `gear()` with Defs.GEAR's
const WORK_GEAR := {
	"wispband": {"name": "Wispsteel Band", "mods": {"mana_cost": 0.8, "max_mana": 40.0}, "desc": "Spells cost a fifth less mana; +40 mana."},
	"emberseal": {"name": "Ember Seal", "mods": {"fire_dmg": 0.5, "lava_dmg": 0.6}, "desc": "Fire hurts you half as much, and lava less."},
	"staredge": {"name": "Starsteel Edge", "mods": {"spell_spark": 1.35, "spell_fireball": 1.25, "spell_frost": 1.25}, "desc": "Spark, Fireball and Frostbite hit a quarter harder or more."},
}
## draughts from the Still, drunk from the satchel (click): each works for "dur" ticks through `gear()`
const DRAUGHTS := {
	"d_ember": {"name": "Ember Draught", "col": Color(1.0, 0.45, 0.15), "dur": 3600, "mods": {"lava_dmg": 0.2, "fire_dmg": 0.2}, "desc": "Fire and lava hurt you a fifth as much, for a minute."},
	"d_swift": {"name": "Swiftfoot Draught", "col": Color(0.5, 0.95, 0.35), "dur": 3600, "mods": {"speed": 1.35, "jump": 1.2}, "desc": "Run faster and jump higher, for a minute."},
	"d_mana": {"name": "Mana Draught", "col": Color(0.45, 0.55, 1.0), "dur": 3600, "mods": {"mana_cost": 0.6}, "desc": "Spells cost 40% less mana, for a minute."},
	"d_stone": {"name": "Stoneskin Draught", "col": Color(0.62, 0.6, 0.55), "dur": 3600, "mods": {"dmg_taken": 0.7, "knock": 0.4}, "desc": "You take less damage and are barely knocked about, for a minute."},
	"d_delve": {"name": "Delver's Brew", "col": Color(0.35, 0.28, 0.22), "dur": 3600, "mods": {"dig_rate": 1.5}, "desc": "Your staff digs half again as fast, for a minute."},
	"d_moon": {"name": "Moonlit Draught", "col": Color(0.8, 0.85, 1.0), "dur": 7200, "mods": {"light": 60.0, "dig_rate": 1.2}, "desc": "A soft light goes with you and you dig faster, for two minutes."},
}
const MASTERWORK := 1.25      # (gear forged at an anvil before 27 Nov: its items["q_<id>"], counted as level 2)
## Upgrading forged gear at the anvil (27 Nov; user: "instead of giving gear created near it powers, maybe we can do an
## upgrading of already forged gear at the anvil ... multiple levels of upgrading as you progress through the game"):
## each level makes every effect of the piece bigger ("q", as `gear()` reads items["q_<id>"]), one level after
## another, each paid in what that stage of the journey brings (ingots, then obsidian, star iron, a world's core,
## the void's essence)
const UPGRADES := [
	{"name": "Tempered", "q": 1.12, "cost": {COPPERBAR: 2, COAL: 4}},
	{"name": "Masterwork", "q": 1.25, "cost": {WISPBAR: 2, OBSIDIAN: 3}},
	{"name": "Starforged", "q": 1.4, "cost": {STARIRON: 3, CRYSTAL: 2}},
	{"name": "Heartbound", "q": 1.6, "cost": {CORE: 4, STARIRON: 3}},
	{"name": "Voidwrought", "q": 1.8, "cost": {VOIDESS: 3, XENITE: 4, STARIRON: 4}},
]

## Rolled traits (27 Nov; user chose "gear with rolled traits"): a piece comes out of the forge with up to three of
## these, each at its own strength ("v" at full; strength 0.6..1.0, more for a better forging), so there's always a
## better piece to chase; the anvil reforges them (`reforge_cost`). "add": an amount added (else a multiplier, 1 + v x
## strength, or 1 - v x strength for "less"); max_hp, max_mana and mana_regen are given once, like gear's own.
const TRAITS := {
	"swift": {"name": "Swift", "stat": "speed", "v": 0.08, "say": "runs %d%% faster"},
	"keen": {"name": "Keen", "stat": "dig_rate", "v": 0.14, "say": "digs %d%% faster"},
	"thrifty": {"name": "Thrifty", "stat": "mana_cost", "v": 0.08, "less": true, "say": "spells cost %d%% less"},
	"warded": {"name": "Warded", "stat": "dmg_taken", "v": 0.07, "less": true, "say": "%d%% less damage"},
	"steady": {"name": "Steady", "stat": "knock", "v": 0.22, "less": true, "say": "knocked about %d%% less"},
	"deep": {"name": "Deep-lunged", "stat": "breath", "v": 0.35, "say": "breath lasts %d%% longer"},
	"bright": {"name": "Bright", "stat": "light", "v": 16.0, "add": true, "say": "a light of %d about you"},
	"springy": {"name": "Springy", "stat": "jump", "v": 0.07, "say": "jumps %d%% higher"},
	"hardy": {"name": "Hardy", "stat": "max_hp", "v": 14.0, "add": true, "say": "+%d max health"},
	"brimming": {"name": "Brimming", "stat": "max_mana", "v": 20.0, "add": true, "say": "+%d max mana"},
	"far": {"name": "Far-reaching", "stat": "reach", "v": 0.12, "say": "reaches %d%% further"},
	"tidal": {"name": "Tidal", "stat": "swim", "v": 0.18, "say": "swims %d%% faster"},
	"cooled": {"name": "Cooled", "stat": "lava_dmg", "v": 0.2, "less": true, "say": "lava hurts %d%% less"},
	"fiery": {"name": "Fiery", "stat": "spell_fireball", "v": 0.14, "say": "Fireball %d%% stronger"},
	"crackling": {"name": "Crackling", "stat": "spell_spark", "v": 0.14, "say": "Spark Bolt %d%% stronger"},
	"biting": {"name": "Biting", "stat": "spell_frost", "v": 0.14, "say": "Frostbite %d%% stronger"},
}
const TRAIT_ONCE := ["max_hp", "max_mana", "mana_regen"]
## how many traits a forging gets, by its quality 0..3 (`game.forge_quality`): weights for 0, 1, 2, 3
const TRAIT_ODDS := [[45, 45, 10, 0], [20, 50, 27, 3], [8, 40, 40, 12], [2, 28, 45, 25]]
const GRADES := ["", "Fine", "Superior", "Exquisite"]
## what a trait does at a strength: its value for gear() (a multiplier, or an amount for an added stat)
func trait_value(tid: String, strength: float) -> float:
	var td: Dictionary = TRAITS[tid]
	if td.get("add", false):
		return float(td["v"]) * strength
	if td.get("less", false):
		return 1.0 - float(td["v"]) * strength
	return 1.0 + float(td["v"]) * strength
## in words: "Swift (runs 7% faster)"
func trait_text(tid: String, strength: float) -> String:
	var td: Dictionary = TRAITS[tid]
	var n := float(td["v"]) * strength
	var shown := int(round(n)) if td.get("add", false) else int(round(n * 100.0))
	return "%s (%s)" % [td["name"], String(td["say"]) % shown]
## reforging a piece's traits at the anvil: two of its world's finds and a Wisp Cell (space's own: void essence)
func reforge_cost(id: String) -> Dictionary:
	var c := {WISPCELL: 1}
	var kinds := gear_kinds(id)
	var any := false
	for k in kinds:
		var rg := int(KIND_REAGENT.get(k, -1))
		if rg >= 0:
			c[rg] = int(c.get(rg, 0)) + (2 if kinds.size() == 1 else 1)
			any = true
	if not any:
		c[VOIDESS] = 3 if int(gear_ores(id)[0]) == VOIDESS else 0
		if int(c[VOIDESS]) == 0:
			c.erase(VOIDESS)
			c[CRYSTAL] = 2
	return c

## Artifacts (27 Nov; user chose "study artifacts"): strange things left by those who lived on a world before, found
## in its places to discover and its bosses' hoards; studied at a Lectern they teach a recipe from that kind of world
## (`game.study_pool`). Kept in items["artifacts"]: [{k: world kind, n: name, s: seed}]. Named from parts.
const ART_STUFF := {
	"volcanic": ["Obsidian", "Scorched", "Cinder-glass", "Basalt"], "ocean": ["Coral", "Pearl-inlaid", "Tide-worn", "Shell"],
	"desert": ["Sandstone", "Sun-bleached", "Gilded", "Glass"], "marsh": ["Bog-oak", "Mossy", "Reed-woven", "Peat-dark"],
	"frozen": ["Rime-cased", "Ice-clear", "Frostbitten", "Whalebone"], "wild": ["Amber", "Root-bound", "Antler", "Thorned"],
	"realm": ["Silver", "Crowned", "Heraldic", "Marble"], "abyss": ["Abyssal", "Ink-black", "Drowned", "Lantern-eyed"],
	"temperate": ["Old", "Weathered", "Copper", "Carved"],
}
const ART_THING := ["Idol", "Tablet", "Mask", "Orrery", "Reliquary", "Censer", "Astrolabe", "Codex"]
const ART_COL := {"volcanic": Color(1.0, 0.5, 0.2), "ocean": Color(0.3, 0.8, 0.85), "desert": Color(0.95, 0.82, 0.45),
	"marsh": Color(0.55, 0.75, 0.35), "frozen": Color(0.7, 0.92, 1.0), "wild": Color(0.9, 0.65, 0.25), "realm": Color(0.85, 0.85, 0.95),
	"abyss": Color(0.5, 0.4, 1.0), "temperate": Color(0.75, 0.62, 0.45)}
const STUDY_TICKS := 2700        # (45 s of study at a Lectern)
static func make_artifact(kind: String, seed_v: int) -> Dictionary:
	var stuff: Array = ART_STUFF.get(kind, ART_STUFF["temperate"])
	var a := posmod(seed_v * 2654435761, 2147483647)
	return {"k": kind, "s": seed_v, "n": "%s %s" % [stuff[a % stuff.size()], ART_THING[(a / 7) % ART_THING.size()]]}
static func artifact_thing(a: Dictionary) -> int:
	var nm := String(a.get("n", ""))
	for k in ART_THING.size():
		if nm.ends_with(String(ART_THING[k])):
			return k
	return 0

func process_by_id(id: String) -> Dictionary:
	for pr in PROCESS:
		if pr["id"] == id:
			return pr
	return {}

## what a process makes, for the UI: [name, icon key ("m<mat>" or an item key), count]
func process_out(pr: Dictionary) -> Array:
	if pr.has("give"):
		for m in pr["give"]:
			return [NAMES[int(m)], "m%d" % int(m), int(pr["give"][m])]
	var it := String(pr["item"])
	if it == "potion":
		return ["Healing Draught", "potion", 1]
	if DRAUGHTS.has(it):
		return [DRAUGHTS[it]["name"], it, 1]
	if it.begins_with("gear:"):
		return [WORK_GEAR[it.substr(5)]["name"], "gear", 1]
	return [it, "", 1]

# ---------------------------------------------------------------- sprites ---
# ---- sprites (drawn as text; tools/sprites.py checks them). The mage is 16x24 with animation
# frames: idle (2), walk (4), jump, fall, levitate (float), cast and hurt, drawn 16 wide (a slim
# cape behind, an arm and hand in front). Enemies have 2 frames each.
const CHEST_W := 12  # treasure chests are 12 x 9 objects (sprites "chest", its lid lifting "chest_o1..3", "chest_open"; the user's own, 28 Nov), not cells
const CHEST_H := 9
const SPRITES := {
	"chest": {"own_outline": true, "rows": [
			"............",
			"............",
			"............",
			"..bbbbbbbb..",
			".bhggggghfb.",
			"bhegggggehfb",
			"bhddeeddehfb",
			"bhhhhihhhhfb",
			"bfedhahdehfb",
			"bfeehhheehfb",
			"bigddddggifb",
			".bbbbbbbbbb.",
		],
		"pal": {"a": "#21131a", "b": "#321b22", "c": "#4c2523", "d": "#603023", "e": "#9b482b", "f": "#b97823", "g": "#c26a37", "h": "#f6bb3e", "i": "#ffe594"}},
	"chest_o1": {"own_outline": true, "rows": [
			"............",
			"............",
			"..bbbbbbbb..",
			".bhggggghfb.",
			"bhegggggehfb",
			"bhddeeddehfb",
			"bhhhhihhhhfb",
			"bdaaaaaaaacb",
			"bfhhhihhhhfb",
			"bfeehhheehfb",
			"bigddddggifb",
			".bbbbbbbbbb.",
		],
		"pal": {"a": "#21131a", "b": "#321b22", "c": "#4c2523", "d": "#603023", "e": "#9b482b", "f": "#b97823", "g": "#c26a37", "h": "#f6bb3e", "i": "#ffe594"}},
	"chest_o2": {"own_outline": true, "rows": [
			"............",
			"..bbbbbbbb..",
			".bhggggghfb.",
			"bhegggggehfb",
			"bhddeeddehfb",
			"bhhhhihhhhfb",
			".daaaaaaaac.",
			"bdaaaaaaaacb",
			"bfhhhihhhhfb",
			"bfeehhheehfb",
			"bigddddggifb",
			".bbbbbbbbbb.",
		],
		"pal": {"a": "#21131a", "b": "#321b22", "c": "#4c2523", "d": "#603023", "e": "#9b482b", "f": "#b97823", "g": "#c26a37", "h": "#f6bb3e", "i": "#ffe594"}},
	"chest_o3": {"own_outline": true, "rows": [
			"............",
			"..bbbbbbbb..",
			".bhggggghfb.",
			"bhedddddehfb",
			"bhhhhihhhhfb",
			".daaaaaaaac.",
			"bdaaaaaaaacb",
			"bdaaaaaaaacb",
			"bfhhhihhhhfb",
			"bfeehhheehfb",
			"bigddddggifb",
			".bbbbbbbbbb.",
		],
		"pal": {"a": "#21131a", "b": "#321b22", "c": "#4c2523", "d": "#603023", "e": "#9b482b", "f": "#b97823", "g": "#c26a37", "h": "#f6bb3e", "i": "#ffe594"}},
	"chest_open": {"own_outline": true, "rows": [
			"..bbbbbbbb..",
			".bhggggghfb.",
			"bhedddddehfb",
			"bhhhhihhhhfb",
			".daaaaaaaac.",
			".daaaaaaaac.",
			"bdaaaaaaaacb",
			"bdaaaaaaaacb",
			"bfhhhihhhhfb",
			"bfeehhheehfb",
			"bigddddggifb",
			".bbbbbbbbbb.",
		],
		"pal": {"a": "#21131a", "b": "#321b22", "c": "#4c2523", "d": "#603023", "e": "#9b482b", "f": "#b97823", "g": "#c26a37", "h": "#f6bb3e", "i": "#ffe594"}},
	"mage": {"rows": [
			"................",
			"................",
			"......III.......",
			"....JIyAGIK.....",
			"...JuyyCCGER....",
			"....sruACPQk....",
			"......uyyOkkk...",
			".....swwMlSmS...",
			".....stuHklll...",
			"......stfcik....",
			".....QJJDrRS....",
			".....rRPEObSO...",
			"....yADhsCbabRA.",
			"....CJJjtyblcOv.",
			"...MPRRpxzBBrH..",
			"....BHppaaebcn..",
			"....BBmfaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNN.MNNM..",
			"......pp.q.Mfn..",
			"......Hz...xB...",
			"......HH...xzH..",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_idle2": {"rows": [
			"................",
			"......III.......",
			"....JIyAGIK.....",
			"...JuyyCCGER....",
			"....sruACPQk....",
			"......uyyOkkk...",
			".....swwMlSmS...",
			".....stuHklll...",
			"......stfcik....",
			".....QJJDrRS....",
			".....rRPEObSO...",
			"....yADhsCbabRA.",
			"....CJJjtyblcOv.",
			"...MPRRpxzBBrH..",
			"....BHppaaebcn..",
			"....BHppaaebcn..",
			"....BBmfaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNN.MNNM..",
			"......pp.q.Mfn..",
			"......Hz...xB...",
			"......HH...xzH..",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_blink": {"rows": [
			"................",
			"................",
			"......III.......",
			"....JIyAGIK.....",
			"...JuyyCCGER....",
			"....sruACPQk....",
			"......uyyOkkk...",
			".....swwMlUmU...",
			".....stuHklll...",
			"......stfcik....",
			".....QJJDrRS....",
			".....rRPEObSO...",
			"....yADhsCbabRA.",
			"....CJJjtyblcOv.",
			"...MPRRpxzBBrH..",
			"....BHppaaebcn..",
			"....BBmfaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNN.MNNM..",
			"......pp.q.Mfn..",
			"......Hz...xB...",
			"......HH...xzH..",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_walk1": {"rows": [
			"................",
			"................",
			"......III.......",
			"....JIyAGIK.....",
			"...JuyyCCGER....",
			"....sruACPQk....",
			"......uyyOkkk...",
			".....swwMlSmS...",
			".....stuHklll...",
			"......stfcik....",
			".....QJJDrRS....",
			".....rRPEObSO...",
			"....yADhsCbabRA.",
			"....CJJjtyblcOv.",
			"....MPRRxzBBrH..",
			"....pBHpaaebcn..",
			".....BBfaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNN.MNNM..",
			".....epp.q.Mfn..",
			".....Hz.....xB..",
			".....HH.....xzH.",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_walk2": {"rows": [
			"................",
			"......III.......",
			"....JIyAGIK.....",
			"...JuyyCCGER....",
			"....sruACPQk....",
			"......uyyOkkk...",
			".....swwMlSmS...",
			".....stuHklll...",
			"......stfcik....",
			".....QJJDrRS....",
			".....rRPEObSO...",
			"....yADhsCbabRA.",
			"....CJJjtyblcOv.",
			"...MPRRpxzBBrH..",
			"....BHppaaebcn..",
			"....BBmfaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNN.MNNM..",
			"......Hz.q.Mfn..",
			"......HH...xB...",
			"...........xzH..",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_walk3": {"rows": [
			"................",
			"................",
			"......III.......",
			"....JIyAGIK.....",
			"...JuyyCCGER....",
			"....sruACPQk....",
			"......uyyOkkk...",
			".....swwMlSmS...",
			".....stuHklll...",
			"......stfcik....",
			".....QJJDrRS....",
			".....rRPEObSO...",
			"....yADhsCbabRA.",
			"....CJJjtyblcOv.",
			"..MPRRppxzBBrH..",
			"...BHpppaaebcn..",
			"...BBfffaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNN.MNNM..",
			"......pHzqfM.n..",
			".......HH.xB....",
			"..........xzH...",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_walk4": {"rows": [
			"................",
			"................",
			"......III.......",
			"....JIyAGIK.....",
			"...JuyyCCGER....",
			"....sruACPQk....",
			"......uyyOkkk...",
			".....swwMlSmS...",
			".....stuHklll...",
			"......stfcik....",
			".....QJJDrRS....",
			".....rRPEObSO...",
			"....yADhsCbabRA.",
			"....CJJjtyblcOv.",
			"..MPRRppxzBBrH..",
			"...BHpppaaebcn..",
			"...BBfffaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNN.MNNM..",
			"......ppcqfM.n..",
			".......Hz.xB....",
			".......HH.xzH...",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_walk5": {"rows": [
			"................",
			"......III.......",
			"....JIyAGIK.....",
			"...JuyyCCGER....",
			"....sruACPQk....",
			"......uyyOkkk...",
			".....swwMlSmS...",
			".....stuHklll...",
			"......stfcik....",
			".....QJJDrRS....",
			".....rRPEObSO...",
			"....yADhsCbabRA.",
			"....CJJjtyblcOv.",
			"...MPRRpxzBBrH..",
			"....BHppaaebcn..",
			"....BBmfaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNN.MNNM..",
			"......pp.q.xB...",
			"......Hz...xzH..",
			"......HH........",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_walk6": {"rows": [
			"................",
			"................",
			"......III.......",
			"....JIyAGIK.....",
			"...JuyyCCGER....",
			"....sruACPQk....",
			"......uyyOkkk...",
			".....swwMlSmS...",
			".....stuHklll...",
			"......stfcik....",
			".....QJJDrRS....",
			".....rRPEObSO...",
			"....yADhsCbabRA.",
			"....CJJjtyblcOv.",
			"....MPRRxzBBrH..",
			"....pBHpaaebcn..",
			".....BBfaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNN.MNNM..",
			".....epp.q.MxB..",
			".....Hz.....xzH.",
			".....HH.........",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_jump": {"rows": [
			"................",
			"................",
			"......III.......",
			"....JIyAGIK.....",
			"...JuyyCCGER....",
			"....sruACPQk....",
			"......uyyOkkk...",
			".....swwMlSmS...",
			".....stuHklll...",
			"......stfcik....",
			".....QJJDrRS....",
			".....rRPEObSO...",
			"....yADhsCbabRA.",
			"...MPRRjtyblcOv.",
			"...pBHppxzBBrH..",
			"....BBfpaaebcn..",
			".....fffaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNN.MNNM..",
			"......Hz.q.xB...",
			"......HH...xzH..",
			"................",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_fall": {"rows": [
			"................",
			"................",
			"......III.......",
			"....JIyAGIK.....",
			"...JuyyCCGER....",
			"....sruACPQk....",
			"......uyyOkkk...",
			".....swwMlSmS...",
			".....stuHklll...",
			"......stfcik....",
			".....QJJDrRS....",
			".....rRPEObSO...",
			"....yADhsCbabRA.",
			"..MPRRJjtyblcOv.",
			"...BHpppxzBBrH..",
			"...BBfppaaebcn..",
			".....fffaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNN.MNNM..",
			".....epp.q.Mfn..",
			".....Hz.....xB..",
			".....HH.....xzH.",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_float": {"rows": [
			"................",
			"................",
			"......III.......",
			"....JIyAGIK.....",
			"...JuyyCCGER....",
			"....sruACPQk....",
			"......uyyOkkk...",
			".....swwMlSmS...",
			".....stuHklll...",
			"......stfcik....",
			".....QJJDrRS....",
			".....rRPEObSO...",
			"....yADhsCbabRA.",
			"....CJJjtyblcOv.",
			"...MPRRpxzBBrH..",
			"....BHppaaebcn..",
			"....BBmfaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNN.MNNM..",
			"......Hz.qxBjn..",
			"......HH..xzH...",
			"................",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_cast": {"rows": [
			"................",
			"................",
			"......III.......",
			"....JIyAGIK.....",
			"...JuyyCCGER....",
			"....sruACPQk....",
			"......uyyOkkk...",
			".....swwMlSmS...",
			".....stuHklll...",
			"......stfcik....",
			".....QJJDrRS....",
			".....rRPEObSO...",
			"....yADhsCbabRA.",
			"....MPRRtyblcOv.",
			"....pBHpxzBBrH..",
			".....BBfaaebcn..",
			"......ffaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNN.MNNM..",
			"......pp.q.Mfn..",
			"......Hz...xB...",
			"......HH...xzH..",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_hurt": {"rows": [
			"................",
			"................",
			".....III........",
			"...JIyAGIK......",
			"..JuyyCCGER.....",
			"...sruACPQk.....",
			".....uyyOkkk....",
			"....swwMlSTST...",
			"....stuHklll....",
			".....stfcik.....",
			"....QJJDrRS.....",
			"....rRPEObSO....",
			"...yADhsCbabRA..",
			"....CJJjtyblcOv.",
			"..MPRRppxzBBrH..",
			"...BHpppaaebcn..",
			"...BBfffaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNN.MNNM..",
			"......pp.q.Mfn..",
			"......Hz...xB...",
			"......HH...xzH..",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_land": {"rows": [
			"................",
			"................",
			"................",
			"......III.......",
			"....JIyAGIK.....",
			"...JuyyCCGER....",
			"....sruACPQk....",
			"......uyyOkkk...",
			".....swwMlSmS...",
			".....stuHklll...",
			"......stfcik....",
			".....QJJDrRS....",
			".....rRPEObSO...",
			"....yADhsCbabRA.",
			"....CJJjtyblcOv.",
			"...MPRRpxzBBrH..",
			"....BHppaaebcn..",
			"....BBmfaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNNqMNNM..",
			".....Hz.....xB..",
			".....HH.....xzH.",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_swim1": {"rows": [
			"................",
			"................",
			"......III.......",
			"....JIyAGIK.....",
			"...JuyyCCGER....",
			"....sruACPQk....",
			"......uyyOkkk...",
			".....swwMlSmS...",
			".....stuHklll...",
			"......stfcik....",
			".....QJJDrRS....",
			".....rRPEObSO...",
			"....yADhsCbabRA.",
			"....MPRRtyblcOv.",
			"....pBHpxzBBrH..",
			".....BBfaaebcn..",
			"......ffaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNN.MNNM..",
			".....Hzp.q.Mfn..",
			".....HH....xB...",
			"...........xzH..",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_swim2": {"rows": [
			"................",
			"................",
			"......III.......",
			"....JIyAGIK.....",
			"...JuyyCCGER....",
			"....sruACPQk....",
			"......uyyOkkk...",
			".....swwMlSmS...",
			".....stuHklll...",
			"......stfcik....",
			".....QJJDrRS....",
			".....rRPEObSO...",
			"....yADhsCbabRA.",
			"....CJJjtyblcOv.",
			"..MPRRppxzBBrH..",
			"...BHpppaaebcn..",
			"...BBfffaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNN.MNNM..",
			"......pp.q.MxB..",
			"......Hz....xzH.",
			"......HH........",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_look": {"rows": [
			"................",
			"................",
			"......III.......",
			"....JIyAGIK.....",
			"...JuyyCCGER....",
			"....sruACPQk....",
			"......uyyOkkk...",
			".....swwMSUSU...",
			".....stuHklll...",
			"......stfcik....",
			".....QJJDrRS....",
			".....rRPEObSO...",
			"....yADhsCbabRA.",
			"....CJJjtyblcOv.",
			"...MPRRpxzBBrH..",
			"....BHppaaebcn..",
			"....BBmfaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNN.MNNM..",
			"......pp.q.Mfn..",
			"......Hz...xB...",
			"......HH...xzH..",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_die1": {"rows": [
			"................",
			"................",
			"................",
			".......III......",
			".....JIyAGIK....",
			"....JuyyCCGER...",
			".....sruACPQk...",
			".......uyyOkkk..",
			"......swwMTSTS..",
			"......stuHklll..",
			".......stfcik...",
			"......QJJDrRS...",
			"......rRPEObSO..",
			".....yADhsCbabRA",
			"....CJJjtyblcOv.",
			"...pppppxzBBrH..",
			"...MPRRpaaebcn..",
			"....BHpfaSDJRnn.",
			"....BBftteOGFnn.",
			".....tDGFMDEFn..",
			".....HMNN.MNNM..",
			"......pp.q.Mfn..",
			"......Hz...xB...",
			"......HH...xzH..",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_die2": {"rows": [
			"................",
			"................",
			"................",
			"................",
			"................",
			"................",
			".......III......",
			".....JIyAGIK....",
			"....JuyyCCGER...",
			".....sruACPQk...",
			".......uyyOkkk..",
			"......swwMlTmT..",
			"......stuHklll..",
			".......stfcik...",
			".....QJJDrRS....",
			".....rRPEObSO...",
			"....yADhsCbabRA.",
			"....CJJjtyblcOv.",
			"...pppppxzBBrH..",
			"...MPRRp...bcn..",
			".....HMNN.MNNM..",
			"......pp.q.Mfn..",
			"......Hz...xB...",
			"......HH...xzH..",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_die3": {"rows": [
			"................",
			"................",
			"................",
			"................",
			"................",
			"................",
			"................",
			"................",
			"................",
			"........III.....",
			"......JIyAGIK...",
			".....JuyyCCGER..",
			"......sruACPQk..",
			"........uyyOkkk.",
			".......swwMlTmT.",
			"......stuHklll..",
			".......stfcik...",
			"......QJJDrRS...",
			"......rRPEObSO..",
			".....yADhsCbabRA",
			".....HMNN.MNNM..",
			"......pp.q.Mfn..",
			"......Hz...xB...",
			".AAA..HH...xzHE.",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_die4": {"rows": [
			"................",
			"................",
			"................",
			"................",
			"................",
			"................",
			"................",
			"................",
			"................",
			"................",
			"................",
			".........III....",
			".......JIyAGIK..",
			"......JuyyCCGER.",
			".......sruACPQk.",
			"........uyyOkkk.",
			".......swwMlUmU.",
			".......stuHklll.",
			"........stfcik..",
			".......QJJDrRS..",
			".....HMNN.MNNM..",
			"......pp.q.Mfn..",
			"......Hz...xB...",
			".AAA..HH...xzHE.",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_dig1": {"rows": [
			"................",
			"................",
			".......III......",
			".....JIyAGIK....",
			"....JuyyCCGER...",
			".....sruACPQk...",
			".......uyyOkkk..",
			"......swwMlSmS..",
			"......stuHklll..",
			".......stfcik...",
			"......QJJDrRS...",
			"......rRPEObSO..",
			".....yADhsCbabRA",
			"....MPRRtyblcOv.",
			"....pBHpxzBBrH..",
			".....BBfaaebcn..",
			"......ffaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNN.MNNM..",
			"......pp.q.Mfn..",
			"......Hz...xB...",
			"......HH...xzH..",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"mage_dig2": {"rows": [
			"................",
			".......III......",
			".....JIyAGIK....",
			"....JuyyCCGER...",
			".....sruACPQk...",
			".......uyyOkkk..",
			"......swwMlSmS..",
			"......stuHklll..",
			".......stfcik...",
			"......QJJDrRS...",
			"......rRPEObSO..",
			".....yADhsCbabRA",
			"....CJJjtyblcOv.",
			"....MPRRxzBBrH..",
			"....pBHpaaebcn..",
			".....BBfaSDJRnn.",
			"....mmmtteOGFnn.",
			".....tDGFMDEFn..",
			".....tDGFMDEFn..",
			".....tFGF.EEPL..",
			".....HMNN.MNNM..",
			"......pp.q.Mfn..",
			"......Hz...xB...",
			"......HH...xzH..",
		],
		"pal": {"a": "#0c070f", "b": "#0d0910", "c": "#0e0b11", "d": "#0f0c11", "e": "#0f0b12", "f": "#0f0c12", "g": "#0e0c13", "h": "#0f0c13", "i": "#100c12", "j": "#100d13", "k": "#1a141c", "l": "#1f1322", "m": "#201623", "n": "#241e27", "o": "#281b2c", "p": "#3c211d", "q": "#341939", "r": "#361c3b", "s": "#381a3d", "t": "#391c3d", "u": "#3d1c40", "v": "#532638", "w": "#492049", "x": "#5a2b2e", "y": "#53224f", "z": "#6c3237", "A": "#682959", "B": "#82412b", "C": "#6a2a5b", "D": "#6c2b5b", "E": "#6f2c5c", "F": "#722d5c", "G": "#753060", "H": "#934736", "I": "#7c3165", "J": "#7f3364", "K": "#a35359", "L": "#c16e69", "M": "#ce884d", "N": "#d38d4e", "O": "#dd9752", "P": "#e59b52", "Q": "#e9a154", "R": "#f6af59", "S": "#f8bfa8", "T": "#5a3a6a", "U": "#231626"}},
	"slime": {"rows": [
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			".......pskjiq.....",
			".....psspqijji....",
			"....qqqqmmibdci...",
			"....nnnnghhgggh...",
			"...qnnnggerchfrk..",
			"..aqheggebrshsrk..",
			".ppmlecmccbccckkk.",
			".nssoqnmnqqlllksp.",
			"......p...........",
		],
		"pal": {"a": "#073219", "b": "#073a1b", "c": "#083a1d", "d": "#073c1d", "e": "#083b1d", "f": "#093a1e", "g": "#083c1d", "h": "#093d1e", "i": "#4ca710", "j": "#4da811", "k": "#4ca713", "l": "#4ea912", "m": "#52ac10", "n": "#59b30f", "o": "#72c315", "p": "#99e21c", "q": "#9be51d", "r": "#c7ed57", "s": "#fbf9f2"}},
	"slime_s1": {"rows": [
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"...ppsskkjjiiqq...",
			"..ppssspqqijjjii..",
			"..qqqqqmmmibdcci..",
			".qnnnngggerchfcrk.",
			"aqhheggeebrshcsrk.",
			"ppmlecmcccbccckkk.",
			"nssoqnmnnqqlllksp.",
			"......p...........",
		],
		"pal": {"a": "#073219", "b": "#073a1b", "c": "#083a1d", "d": "#073c1d", "e": "#083b1d", "f": "#093a1e", "g": "#083c1d", "h": "#093d1e", "i": "#4ca710", "j": "#4da811", "k": "#4ca713", "l": "#4ea912", "m": "#52ac10", "n": "#59b30f", "o": "#72c315", "p": "#99e21c", "q": "#9be51d", "r": "#c7ed57", "s": "#fbf9f2"}},
	"slime_s2": {"rows": [
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"...ppsskkjjiiqq...",
			".qqqqqqmmmibbdcii.",
			"aqqnnngggercchfrck",
			"ppmllecmccbcccckkk",
			"nssooqnmnqqllllksp",
			"......p...........",
		],
		"pal": {"a": "#073219", "b": "#073a1b", "c": "#083a1d", "d": "#073c1d", "e": "#083b1d", "f": "#093a1e", "g": "#083c1d", "h": "#093d1e", "i": "#4ca710", "j": "#4da811", "k": "#4ca713", "l": "#4ea912", "m": "#52ac10", "n": "#59b30f", "o": "#72c315", "p": "#99e21c", "q": "#9be51d", "r": "#c7ed57", "s": "#fbf9f2"}},
	"slime_s3": {"rows": [
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"...ppsskkjjiiqq...",
			"ppmllecmccrccccrkk",
			"nssooqnmnqqllllksp",
			"......p...........",
		],
		"pal": {"a": "#073219", "b": "#073a1b", "c": "#083a1d", "d": "#073c1d", "e": "#083b1d", "f": "#093a1e", "g": "#083c1d", "h": "#093d1e", "i": "#4ca710", "j": "#4da811", "k": "#4ca713", "l": "#4ea912", "m": "#52ac10", "n": "#59b30f", "o": "#72c315", "p": "#99e21c", "q": "#9be51d", "r": "#c7ed57", "s": "#fbf9f2"}},
	"slime_s4": {"rows": [
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"...ppsskkjjiiqq...",
			".nnnnnnghhhggggh..",
			"ppmllecmccrccccrkk",
			"nssooqnmnqqllllksp",
			"......p...........",
		],
		"pal": {"a": "#073219", "b": "#073a1b", "c": "#083a1d", "d": "#073c1d", "e": "#083b1d", "f": "#093a1e", "g": "#083c1d", "h": "#093d1e", "i": "#4ca710", "j": "#4da811", "k": "#4ca713", "l": "#4ea912", "m": "#52ac10", "n": "#59b30f", "o": "#72c315", "p": "#99e21c", "q": "#9be51d", "r": "#c7ed57", "s": "#fbf9f2"}},
	"slime_s5": {"rows": [
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"...ppsskkjjiiqq...",
			".ppsssppqqiijjjii.",
			".nnnnnnghhhgggghh.",
			"aqqhegggebrcchcrck",
			"ppmllecmccrsccsrkk",
			"nssooqnmnqqllllksp",
			"......p...........",
		],
		"pal": {"a": "#073219", "b": "#073a1b", "c": "#083a1d", "d": "#073c1d", "e": "#083b1d", "f": "#093a1e", "g": "#083c1d", "h": "#093d1e", "i": "#4ca710", "j": "#4da811", "k": "#4ca713", "l": "#4ea912", "m": "#52ac10", "n": "#59b30f", "o": "#72c315", "p": "#99e21c", "q": "#9be51d", "r": "#c7ed57", "s": "#fbf9f2"}},
	"slime_s6": {"rows": [
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			".......pskjiq.....",
			".....psspqijji....",
			"....qqqqmmibdci...",
			"....nnnnghhgggh...",
			"...qnnnggerchfrk..",
			"..aqheggebrshsrk..",
			".ppmlecmccbccckkk.",
			".nssoqnmnqqlllksp.",
			"......p...........",
		],
		"pal": {"a": "#073219", "b": "#073a1b", "c": "#083a1d", "d": "#073c1d", "e": "#083b1d", "f": "#093a1e", "g": "#083c1d", "h": "#093d1e", "i": "#4ca710", "j": "#4da811", "k": "#4ca713", "l": "#4ea912", "m": "#52ac10", "n": "#59b30f", "o": "#72c315", "p": "#99e21c", "q": "#9be51d", "r": "#c7ed57", "s": "#fbf9f2"}},
	"slime_s7": {"rows": [
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			".......pskjiq.....",
			".....psspqijji....",
			"....qqqqmmibdci...",
			"....nnnnghhgggh...",
			"...qnnnggerchfrk..",
			"..aqheggebrshsrk..",
			".ppmlecmccbccckkk.",
			".nssoqnmnqqlllksp.",
			"......p...........",
		],
		"pal": {"a": "#073219", "b": "#073a1b", "c": "#083a1d", "d": "#073c1d", "e": "#083b1d", "f": "#093a1e", "g": "#083c1d", "h": "#093d1e", "i": "#4ca710", "j": "#4da811", "k": "#4ca713", "l": "#4ea912", "m": "#52ac10", "n": "#59b30f", "o": "#72c315", "p": "#99e21c", "q": "#9be51d", "r": "#c7ed57", "s": "#fbf9f2"}},
	"slime_j1": {"rows": [
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"......pskjjiq.....",
			"....psspqqijji....",
			"...qqqqmmmibdci...",
			"...nnnnghhhgggh...",
			"...nnnnghhhgggh...",
			"..aqnnnggerchfrk..",
			"..aqheggebrshsrk..",
			".ppmlecmccbccckkk.",
			".nssoqnmnqqlllksp.",
			"......p...........",
		],
		"pal": {"a": "#073219", "b": "#073a1b", "c": "#083a1d", "d": "#073c1d", "e": "#083b1d", "f": "#093a1e", "g": "#083c1d", "h": "#093d1e", "i": "#4ca710", "j": "#4da811", "k": "#4ca713", "l": "#4ea912", "m": "#52ac10", "n": "#59b30f", "o": "#72c315", "p": "#99e21c", "q": "#9be51d", "r": "#c7ed57", "s": "#fbf9f2"}},
	"slime_j2": {"rows": [
			"..................",
			"..................",
			"..................",
			".......psjiq......",
			".....psspijji.....",
			"....psspqijji.....",
			"....qqqmmibci.....",
			"....qqqqmibdci....",
			"....nnnnghgggh....",
			"...nnnnghhgggh....",
			"...aqnnggrccfrk...",
			"...aqnnggrscsrk...",
			"...aqhggebcccck...",
			"...aqhggebcccck...",
			"..ppmlecmcbccckkk.",
			"..nssoqnmnqlllksp.",
			"......p...........",
		],
		"pal": {"a": "#073219", "b": "#073a1b", "c": "#083a1d", "d": "#073c1d", "e": "#083b1d", "f": "#093a1e", "g": "#083c1d", "h": "#093d1e", "i": "#4ca710", "j": "#4da811", "k": "#4ca713", "l": "#4ea912", "m": "#52ac10", "n": "#59b30f", "o": "#72c315", "p": "#99e21c", "q": "#9be51d", "r": "#c7ed57", "s": "#fbf9f2"}},
	"slime_j3": {"rows": [
			".......psjiq......",
			".....psskjiiq.....",
			".....psspijji.....",
			"....psspqijji.....",
			"....qqqqmibdci....",
			"....qqqqmibdci....",
			"....nnnnghgggh....",
			"...nnnnghhgggh....",
			"...nnnnghrgggr....",
			"...aqnnggrscsrk...",
			"...aqnnggeccfck...",
			"...aqhggebcccck...",
			"...aqhggebcccck...",
			"...pmlemccbcckk...",
			"..ppmecmccbcckkk..",
			"..nssqnmnqqllksp..",
			"......p...........",
		],
		"pal": {"a": "#073219", "b": "#073a1b", "c": "#083a1d", "d": "#073c1d", "e": "#083b1d", "f": "#093a1e", "g": "#083c1d", "h": "#093d1e", "i": "#4ca710", "j": "#4da811", "k": "#4ca713", "l": "#4ea912", "m": "#52ac10", "n": "#59b30f", "o": "#72c315", "p": "#99e21c", "q": "#9be51d", "r": "#c7ed57", "s": "#fbf9f2"}},
	"slime_j4": {"rows": [
			"..................",
			"..................",
			"..................",
			".......psjiq......",
			".....psspijji.....",
			"....psspqijji.....",
			"....qqqmmibci.....",
			"....qqqqmibdci....",
			"....nnnnghgggh....",
			"...nnnnghhgggh....",
			"...aqnnggrccfrk...",
			"...aqnnggrscsrk...",
			"...aqhggebcccck...",
			"...aqhggebcccck...",
			"..ppmlecmcbccckkk.",
			"..nssoqnmnqlllksp.",
			"......p...........",
		],
		"pal": {"a": "#073219", "b": "#073a1b", "c": "#083a1d", "d": "#073c1d", "e": "#083b1d", "f": "#093a1e", "g": "#083c1d", "h": "#093d1e", "i": "#4ca710", "j": "#4da811", "k": "#4ca713", "l": "#4ea912", "m": "#52ac10", "n": "#59b30f", "o": "#72c315", "p": "#99e21c", "q": "#9be51d", "r": "#c7ed57", "s": "#fbf9f2"}},
	"slime_j5": {"rows": [
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"......pskjjiq.....",
			"....psspqqijji....",
			"...pssspqqijjji...",
			"...qqqqmmmibdci...",
			"...nnnnghhhgggh...",
			"..aqnnnggrchfrk...",
			"..aqheggerscsrck..",
			"..aqheggebcchcck..",
			".ppmlecmcbccckkk..",
			".nssoqnmnqqlllksp.",
			"......p...........",
		],
		"pal": {"a": "#073219", "b": "#073a1b", "c": "#083a1d", "d": "#073c1d", "e": "#083b1d", "f": "#093a1e", "g": "#083c1d", "h": "#093d1e", "i": "#4ca710", "j": "#4da811", "k": "#4ca713", "l": "#4ea912", "m": "#52ac10", "n": "#59b30f", "o": "#72c315", "p": "#99e21c", "q": "#9be51d", "r": "#c7ed57", "s": "#fbf9f2"}},
	"slime_j6": {"rows": [
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			".......pskjiq.....",
			".....psspqijji....",
			"....qqqqmmibdci...",
			"....nnnnghhgggh...",
			"...qnnnggerchfrk..",
			"..aqheggebrshsrk..",
			".ppmlecmccbccckkk.",
			".nssoqnmnqqlllksp.",
			"......p...........",
		],
		"pal": {"a": "#073219", "b": "#073a1b", "c": "#083a1d", "d": "#073c1d", "e": "#083b1d", "f": "#093a1e", "g": "#083c1d", "h": "#093d1e", "i": "#4ca710", "j": "#4da811", "k": "#4ca713", "l": "#4ea912", "m": "#52ac10", "n": "#59b30f", "o": "#72c315", "p": "#99e21c", "q": "#9be51d", "r": "#c7ed57", "s": "#fbf9f2"}},
	"slime_j7": {"rows": [
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			"..................",
			".......pskjiq.....",
			".....psspqijji....",
			"....qqqqmmibdci...",
			"....nnnnghhgggh...",
			"...qnnnggerchfrk..",
			"..aqheggebrshsrk..",
			".ppmlecmccbccckkk.",
			".nssoqnmnqqlllksp.",
			"......p...........",
		],
		"pal": {"a": "#073219", "b": "#073a1b", "c": "#083a1d", "d": "#073c1d", "e": "#083b1d", "f": "#093a1e", "g": "#083c1d", "h": "#093d1e", "i": "#4ca710", "j": "#4da811", "k": "#4ca713", "l": "#4ea912", "m": "#52ac10", "n": "#59b30f", "o": "#72c315", "p": "#99e21c", "q": "#9be51d", "r": "#c7ed57", "s": "#fbf9f2"}},
	"bat1": {"own_outline": true, "rows": [
			".....aaa..............",
			"...ahhhha.......aaa...",
			"..ahfbddha.....adeda..",
			".ahfffbdbha...adedeea.",
			".hffffbfbdh..adbdddada",
			"adaaaabfbfhaadadbaa.a.",
			"a....abbffhaaafdag....",
			".....adbfffhaafaaga...",
			".....aaadffhaaafeea...",
			".....a..ddaaeeehheaia.",
			"........aeeeeeceeeecaa",
			"........aceeecceeeaaja",
			"........accccccaecjga.",
			".........aeaeaa..aaa..",
			".........aa.aa........",
		],
		"pal": {"a": "#21132e", "b": "#40204f", "c": "#543667", "d": "#6e2d78", "e": "#76548f", "f": "#a83b92", "g": "#d54c8e", "h": "#9e76b4", "i": "#ff75ee", "j": "#fff0ba"}},
	"bat2": {"own_outline": true, "rows": [
			"......................",
			"......................",
			".................a....",
			"...............dag....",
			"..............aaaga...",
			".............aafeea...",
			"...........aeeehheaia.",
			"........aeeeeeceeeecaa",
			".......eaceeecceeeaaja",
			"....eeefaccccccaecjga.",
			".aeefffefaeaeaadeaaaaa",
			".edfaaefdaadaaadeadada",
			"aeda.aeda.aaa.aadaaa.a",
			"ada..ada..a....ada.a..",
			"aaa..aaa........aa....",
		],
		"pal": {"a": "#21132e", "b": "#40204f", "c": "#543667", "d": "#6e2d78", "e": "#76548f", "f": "#a83b92", "g": "#d54c8e", "h": "#9e76b4", "i": "#ff75ee", "j": "#fff0ba"}},
	"bat_hang": {"own_outline": true, "rows": [
			"...aa.aa..",
			"...ea.ae..",
			"...aaaaa..",
			"..abccba..",
			".ahebbeha.",
			".aedcbdda.",
			"ahfdcbdfha",
			"aefdcbdfea",
			"aefdabdfda",
			".aedaadeaa",
			".aaacccaaa",
			".agceceega",
			".agaacaaga",
			"..aahaaaa.",
			"....aaa...",
		],
		"pal": {"a": "#21132e", "b": "#40204f", "c": "#543667", "d": "#6e2d78", "e": "#76548f", "f": "#a83b92", "g": "#d54c8e", "h": "#9e76b4", "i": "#ff75ee", "j": "#fff0ba"}},
	# the imp, the user's own (28 Nov: its flap, its cast and its blink out; overlay `_imp_frame`)
	"imp": {"own_outline": true, "gap": 0, "rows": [
			"..aa....e....aa.",
			"aaebaa.ef.a.abea",
			"aeeeacafgac.aeea",
			"aeeeaaccdccaaeea",
			"aeeea.agagcaeeea",
			"a..aeaacecaae..a",
			"...abaaacaaaa...",
			"....aaccdcdaa...",
			"...aacaafaadaa..",
			".e..faacecaaf...",
			"ag...aacdcaa....",
			"aca...caaac.....",
			".accaaca.aca....",
			"....caea.afa....",
			"................",
		],
		"pal": {"a": "#370a19", "b": "#7d1928", "c": "#be282f", "d": "#ed442c", "e": "#ff7c1a", "f": "#ffb22b", "g": "#ffe043"}},
	"imp_f1": {"own_outline": true, "gap": 0, "rows": [
			"........e.......",
			".....a.ef.a.....",
			".....cafgac.....",
			".....accdcca....",
			".aaa..agagca.a..",
			"aeeeaaacecaaaeaa",
			"aeeeeaaacaaaeeea",
			"aeaeaaccdcdaabea",
			"a..aacaafaadaa.a",
			".e..faacecaaf...",
			"ag...aacdcaa....",
			"aca...caaac.....",
			".accaaca.aca....",
			"....caea.afa....",
			"................",
		],
		"pal": {"a": "#370a19", "b": "#7d1928", "c": "#be282f", "d": "#ed442c", "e": "#ff7c1a", "f": "#ffb22b", "g": "#ffe043"}},
	"imp_f2": {"own_outline": true, "gap": 0, "rows": [
			"........e.......",
			".....a.ef.a.....",
			".....cafgac.....",
			".....accdcca....",
			"......agagca....",
			"......aceca.....",
			"....aaaacaaaa...",
			"...aaaccdcdaaa..",
			"..aaacaafaadaaa.",
			".ebefaacecaafeba",
			"ageaeaacdcaaeaea",
			"acaaa.caaac.aaa.",
			".accaaca.aca..a.",
			"....caea.afa....",
			"................",
		],
		"pal": {"a": "#370a19", "b": "#7d1928", "c": "#be282f", "d": "#ed442c", "e": "#ff7c1a", "f": "#ffb22b", "g": "#ffe043"}},
	"imp_f3": {"own_outline": true, "gap": 0, "rows": [
			"........e.......",
			".....a.ef.a.....",
			".....cafgac.....",
			"...a.accdcca....",
			".aeea.agagcaaaa.",
			"abeebaacecaaeeea",
			"aeeeeaaacaaaeeea",
			"aeaeaaccdcdaaaea",
			".aaaacaafaadaaa.",
			".e..faacecaaf.a.",
			"ag...aacdcaa....",
			"aca...caaac.....",
			".accaaca.aca....",
			"....caea.afa....",
			"................",
		],
		"pal": {"a": "#370a19", "b": "#7d1928", "c": "#be282f", "d": "#ed442c", "e": "#ff7c1a", "f": "#ffb22b", "g": "#ffe043"}},
	"imp_rest": {"own_outline": true, "gap": 0, "rows": [
			"........e.......",
			".....a.ef.a.....",
			".....cafgac.....",
			"..aaaaccdccaa...",
			".aeebaagagcaeaa.",
			".aeebaacecaaeea.",
			".aeeeaaacaaaeeba",
			".aaeaaccdcdaaaea",
			".a.aacaafaadaa.a",
			".e..faacecaaf...",
			"ag...aacdcaa....",
			"aca...aaaaa.....",
			".accaaca.aca....",
			"....caca.aca....",
			".....aea.afa....",
		],
		"pal": {"a": "#370a19", "b": "#7d1928", "c": "#be282f", "d": "#ed442c", "e": "#ff7c1a", "f": "#ffb22b", "g": "#ffe043"}},
	"imp_c1": {"own_outline": true, "gap": 0, "rows": [
			"........e.......",
			".....a.ef.a.....",
			".....cafgac.....",
			".....accdcca....",
			"......agagcaa...",
			"....aaacecaaea..",
			"...aeaaacaaaea..",
			"...aaaccaadaaa..",
			"...aacaagddd.a..",
			".e.afaacaaaa....",
			"ag...aacdcaa....",
			"aca..acaaaca....",
			".accaaca.acaa...",
			"....ccaa.aac....",
			"....aea...afa...",
		],
		"pal": {"a": "#370a19", "b": "#7d1928", "c": "#be282f", "d": "#ed442c", "e": "#ff7c1a", "f": "#ffb22b", "g": "#ffe043"}},
	"imp_c2": {"own_outline": true, "gap": 0, "rows": [
			".......e........",
			"....a.ef.a......",
			"....cafgac......",
			"....accdcca.....",
			"...egagagca.a...",
			"....faceca.aea..",
			"...aadacaaaeea..",
			"...aaaddddabea..",
			"...aaaaaaaaa.a..",
			".e.afaaceca.....",
			"ag...aacdcaa....",
			"aca..acaaaca....",
			".accaaca.acaa...",
			"....ccaa.aac....",
			"....aea...afa...",
		],
		"pal": {"a": "#370a19", "b": "#7d1928", "c": "#be282f", "d": "#ed442c", "e": "#ff7c1a", "f": "#ffb22b", "g": "#ffe043"}},
	"imp_c3": {"own_outline": true, "gap": 0, "rows": [
			".......e........",
			"....a.ef.a......",
			"...egafgac......",
			"...fgccdcca.....",
			"...adagagca.a...",
			"....aaceca.aea..",
			"...aadacaaaeea..",
			"...aaaaaddabea..",
			"...aacafcaaa.a..",
			".e.afaaceca.....",
			"ag...aacdcaa....",
			"aca..acaaaca....",
			".accaaca.acaa...",
			"....ccaa.aac....",
			"....aea...afa...",
		],
		"pal": {"a": "#370a19", "b": "#7d1928", "c": "#be282f", "d": "#ed442c", "e": "#ff7c1a", "f": "#ffb22b", "g": "#ffe043"}},
	"imp_c4": {"own_outline": true, "gap": 0, "rows": [
			"........e.......",
			".....a.ef.a.....",
			".....cafgacef...",
			".....accdccgg...",
			"......agagcaa...",
			"....aaacecaada..",
			"...aeaaacaadaa..",
			"...aaaccdcdaaa..",
			"...aacaafcca.a..",
			".e.afaaceca.....",
			"ag...aacdcaa....",
			"aca..acaaaca....",
			".accaaca.acaa...",
			"....ccaa.aac....",
			"....aea...afa...",
		],
		"pal": {"a": "#370a19", "b": "#7d1928", "c": "#be282f", "d": "#ed442c", "e": "#ff7c1a", "f": "#ffb22b", "g": "#ffe043"}},
	"imp_c5": {"own_outline": true, "gap": 0, "rows": [
			".........e......",
			"......a.ef.a....",
			"......cafgac....",
			"......accdcca...",
			".......agagca...",
			"....aa.acecaea..",
			"...aebaaacaaaaef",
			"...aaaaccdcdddgg",
			"...aaccacfcaaae.",
			".e.afaaaecca....",
			"ag...aaadcaa....",
			"aca..acaaaca....",
			".accaaca.acaa...",
			"....ccaa.aac....",
			"....aea...afa...",
		],
		"pal": {"a": "#370a19", "b": "#7d1928", "c": "#be282f", "d": "#ed442c", "e": "#ff7c1a", "f": "#ffb22b", "g": "#ffe043"}},
	"imp_c6": {"own_outline": true, "gap": 0, "rows": [
			".........e......",
			"......a.ef.a....",
			"......cafgac....",
			"......accdcca...",
			".......agagca...",
			"....aa.acecaea..",
			"...aebaaacaaea..",
			"...aaaaccdadaa..",
			"...aaccacfcada..",
			".e.afaaaeccadaa.",
			"ag...aaadcaaaf..",
			"aca..acaaacaa...",
			".accaaca.acaa...",
			"....ccaa.aac....",
			"....aea...afa...",
		],
		"pal": {"a": "#370a19", "b": "#7d1928", "c": "#be282f", "d": "#ed442c", "e": "#ff7c1a", "f": "#ffb22b", "g": "#ffe043"}},
	"imp_b1": {"own_outline": true, "gap": 0, "rows": [
			"........g.......",
			".....c.gg.c.....",
			".....ecggce.....",
			"..cccceefeecc...",
			".cggdccgcgecgcc.",
			".cggdccegeccggc.",
			".cgggcccecccggdc",
			".ccgcceefefcccgc",
			".c.cceccgccfcc.c",
			".g..gccegeccg...",
			"cg...ccefecc....",
			"cec...ccccc.....",
			".ceeccec.cec....",
			"....ecec.cec....",
			".....cgc.cgc....",
		],
		"pal": {"a": "#370a19", "b": "#7d1928", "c": "#be282f", "d": "#ed442c", "e": "#ff7c1a", "f": "#ffb22b", "g": "#ffe043"}},
	"imp_b2": {"own_outline": true, "gap": 0, "rows": [
			"................",
			"................",
			"........c.......",
			"........cc......",
			"......c.edc.....",
			"......ccec......",
			".....cdeedc.....",
			"....cddegedc....",
			"....cdeegedc....",
			"....cdeggeec....",
			"....cdeegedc....",
			".....cddedc.....",
			"......cccc......",
			"................",
			"................",
		],
		"pal": {"a": "#370a19", "b": "#7d1928", "c": "#be282f", "d": "#ed442c", "e": "#ff7c1a", "f": "#ffb22b", "g": "#ffe043"}},
	"imp_b3": {"own_outline": true, "gap": 0, "rows": [
			"................",
			"................",
			"................",
			"................",
			"................",
			"................",
			"........c.......",
			".......cec......",
			".......cedc.....",
			"......cegec.....",
			".......cec......",
			"................",
			"................",
			"................",
			"................",
		],
		"pal": {"a": "#370a19", "b": "#7d1928", "c": "#be282f", "d": "#ed442c", "e": "#ff7c1a", "f": "#ffb22b", "g": "#ffe043"}},
	"skeleton": {"own_outline": true, "gap": 3, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".............gggga......................",
			"...........gdddddbajjja.................",
			"..........gddddddaffffj.................",
			".........adddbaacffafafa................",
			"..........adaa.acjfffaaf................",
			"..........aa...aaaaaakaa................",
			"................hhhaakam................",
			"................hhhmaaaa................",
			"...............maahaama.................",
			"..............mjfjddddda................",
			"..............afcfaaaad.................",
			".............aaaaahmmaa.................",
			".............agamfaaama.................",
			".............dgamjfeaac.................",
			"............agdaafjjaaa.aa..............",
			"...........agdaaaaafamaeaaa.............",
			"..........ggddamaadgaa.eaaaa............",
			".........adaadammadgaajafafll...........",
			".........aa.ddaaaadidaaaafjjfla.........",
			"...........adbaffaaada...affjjla........",
			"...........aaaaacaaaaa....aaffjjla......",
			"...........a..aaaaaaaaa.....aaffjla.....",
			"...............ajjjafffa.....aaaffl.....",
			"...............aaaaaaaaa.......aaaaa....",
			"........................................",
			"........................................",
			"........................................",
		],
		"pal": {"a": "#211321", "b": "#601735", "c": "#3d344c", "d": "#a51f46", "e": "#80503b", "f": "#70637c", "g": "#e24860", "h": "#b88e73", "i": "#dba56b", "j": "#a99ab2", "k": "#ff45dc", "l": "#e4c9b7", "m": "#f8deb0"}},
	"skeleton_i2": {"own_outline": true, "gap": 3, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".............gggga......................",
			"...........gdddddbajjja.................",
			"..........gddddddaffffj.................",
			".........adddbaacffafafa................",
			"..........adaa.acjfffaaf................",
			"..........aa...aaaaaakaa................",
			"................hhhaakam................",
			"................hhhmaaaa................",
			"...............maahaama.................",
			"..............mjfjddddda................",
			"..............afcfaaaad.................",
			".............aaaaahmmaa.................",
			".............agamfaaama.................",
			".............dgamjfeaac.................",
			"............agdaafjjaaa.aa..............",
			"...........agdaaaaafamaeaaa.............",
			"..........ggddamaadgaa.eaaaa............",
			".........adaadaaaadgaajafafll...........",
			".........aa.ddaffadidaaaafjjfla.........",
			"...........adbaacaaada...affjjla........",
			"...........aaaaaaaaaaaa...aaffjjla......",
			"...........a...ajjjaaffa....aaffjla.....",
			"...............aaaaaaaaa.....aaaffl.....",
			"...............................aaaaa....",
			"........................................",
			"........................................",
		],
		"pal": {"a": "#211321", "b": "#601735", "c": "#3d344c", "d": "#a51f46", "e": "#80503b", "f": "#70637c", "g": "#e24860", "h": "#b88e73", "i": "#dba56b", "j": "#a99ab2", "k": "#ff45dc", "l": "#e4c9b7", "m": "#f8deb0"}},
	"skeleton_w1": {"own_outline": true, "gap": 3, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".............gggga......................",
			"...........gdddddbajjja.................",
			"..........gddddddaffffj.................",
			".........adddbaacffafafa................",
			"..........adaa.acjfffaaf................",
			"..........aa...aaaaaakaa................",
			"................hhhaakam................",
			"................hhhmaaaa................",
			"...............maahaama.................",
			"..............mjfjddddda................",
			"..............afcfaaaad.................",
			".............aaaaahmmaa.................",
			".............agamfaaama.................",
			".............dgamjfeaa..................",
			"...........aagdaafjjaaa.aa..............",
			"..........gggdaaaaafamaeaaa.............",
			".........addddamaadgaaaeafaaaa..........",
			".........aaaaammaadgahjafajllllaaaa.....",
			"............daaaaadidaaafafjjjjlllaa....",
			"...........adafffaaadafaaaaaaffjjfla....",
			"...........aaaacaa..aaaa.....aaaaffla...",
			"...........aaaaaa...aaaa.........a......",
			".............ajjja...aff................",
			".............aaaaa...aaa................",
			"........................................",
			"........................................",
			"........................................",
		],
		"pal": {"a": "#211321", "b": "#601735", "c": "#3d344c", "d": "#a51f46", "e": "#80503b", "f": "#70637c", "g": "#e24860", "h": "#b88e73", "i": "#dba56b", "j": "#a99ab2", "k": "#ff45dc", "l": "#e4c9b7", "m": "#f8deb0"}},
	"skeleton_w2": {"own_outline": true, "gap": 3, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".............gggga......................",
			"...........gdddddbajjja.................",
			"..........gddddddaffffj.................",
			".........adddbaacffafafa................",
			"..........adaa.acjfffaaf................",
			"..........aa...aaaaaakaa................",
			"................hhhaakam................",
			"................hhhmaaaa................",
			"...............maahaama.................",
			"..............mjfjddddda................",
			"..............afcfaaaad.................",
			".............aaaaahmmaa.................",
			".............agamfaaama.................",
			".............dgamjfeaac.................",
			"............agdaafjjaaa.aa..............",
			"...........agdaaaaafamaeaaa.............",
			"..........ggddamaadgaa.eafaaaa..........",
			".........adaadaaaadgaajafajllllaaaa.....",
			".........aa.ddaffadidaaafafjjjjlllaa....",
			"...........adbaacaaada..aaaaaffjjfla....",
			"...........aaaaaaaaaaaa......aaaaffla...",
			"...........a...ajjjaaffa.........a......",
			"...............aaaaaaaaa................",
			"........................................",
			"........................................",
			"........................................",
		],
		"pal": {"a": "#211321", "b": "#601735", "c": "#3d344c", "d": "#a51f46", "e": "#80503b", "f": "#70637c", "g": "#e24860", "h": "#b88e73", "i": "#dba56b", "j": "#a99ab2", "k": "#ff45dc", "l": "#e4c9b7", "m": "#f8deb0"}},
	"skeleton_w3": {"own_outline": true, "gap": 3, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".............gggga......................",
			"...........gdddddbajjja.................",
			"..........gddddddaffffj.................",
			".........adddbaacffafafa................",
			"..........adaa.acjfffaaf................",
			"..........aa...aaaaaakaa................",
			"................hhhaakam................",
			"................hhhmaaaa................",
			"...............maahaama.................",
			"..............mjfjddddda................",
			"..............afcfaaaad.................",
			".............aaaaahmmaaa................",
			".............agamfaaamac................",
			".............dgamjfeaafc................",
			"...........aagdaafjjaaaaaa..............",
			"..........gggdaaaaafamaeaaa.............",
			".........addddamaadgaaaeafaaaa..........",
			".........aaaaddamadgaajafajllllaaaa.....",
			"............ddbaaadidaaafafjjjjlllaa....",
			"...........adbaafaaada..aaaaaffjjfla....",
			"...........aaaabaaaaaa.......aaaaffla...",
			"...........a...aaaaaa............a......",
			"...............a.ajjja..................",
			".................aaaaa..................",
			"........................................",
			"........................................",
			"........................................",
		],
		"pal": {"a": "#211321", "b": "#601735", "c": "#3d344c", "d": "#a51f46", "e": "#80503b", "f": "#70637c", "g": "#e24860", "h": "#b88e73", "i": "#dba56b", "j": "#a99ab2", "k": "#ff45dc", "l": "#e4c9b7", "m": "#f8deb0"}},
	"skeleton_w4": {"own_outline": true, "gap": 3, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".............gggga......................",
			"...........gdddddbajjja.................",
			"..........gddddddaffffj.................",
			".........adddbaacffafafa................",
			"..........adaa.acjfffaaf................",
			"..........aa...aaaaaakaa................",
			"................hhhaakam................",
			"................hhhmaaaa................",
			"...............maahaama.................",
			"..............mjfjddddda................",
			"..............afcfaaaad.................",
			".............aaaaahmmaa.................",
			".............agamfaaama.................",
			".............dgamjfeaac.................",
			"............agdaafjjaaa.aa..............",
			"...........agdaaaaafamaeaaa.............",
			"..........ggddamaadgaa.eafaaaa..........",
			".........adaadaaaadgaajafajllllaaaa.....",
			".........aa.ddaffadidaaafafjjjjlllaa....",
			"...........adbaacaaada..aaaaaffjjfla....",
			"...........aaaaaaaaaaaa......aaaaffla...",
			"...........a...ajjjaaffa.........a......",
			"...............aaaaaaaaa................",
			"........................................",
			"........................................",
			"........................................",
		],
		"pal": {"a": "#211321", "b": "#601735", "c": "#3d344c", "d": "#a51f46", "e": "#80503b", "f": "#70637c", "g": "#e24860", "h": "#b88e73", "i": "#dba56b", "j": "#a99ab2", "k": "#ff45dc", "l": "#e4c9b7", "m": "#f8deb0"}},
	"skeleton_a1": {"own_outline": true, "gap": 3, "rows": [
			".............................a..........",
			"............................ll..........",
			"..........................alff..........",
			"..........................alff..........",
			".........................aljfa..........",
			".........................aljf...........",
			".............gggga......aljfa...........",
			"...........gdddddbajjja.aljf............",
			"..........gddddddaffffaaljfa............",
			".........adddbaacffafafaljf.............",
			"..........adaa.acjffafjfjfa.............",
			"..........aa...aaaaaeaflfa..............",
			"................hhaaaeamaaa.............",
			"................hhamaaaa.a..............",
			"...............maaaaama.................",
			"..............mjfjjfadda................",
			"..............afcfaaaad.................",
			".............aaaaafamaa.................",
			".............agaamhhama.................",
			".............dgaaahmmac.................",
			"............agdaaaaiaaa.................",
			"...........agdaaaaaiaaa.................",
			"..........ggddamaadgaa..................",
			".........adaadammadgaa..................",
			".........aa.ddaaaadida..................",
			"...........adbaffaaada..................",
			"...........aaaaacaaaaa..................",
			"...........a..aaaaaaaaa.................",
			"...............ajjjafffa................",
			"...............aaaaaaaaa................",
			"........................................",
			"........................................",
			"........................................",
		],
		"pal": {"a": "#211321", "b": "#601735", "c": "#3d344c", "d": "#a51f46", "e": "#80503b", "f": "#70637c", "g": "#e24860", "h": "#b88e73", "i": "#dba56b", "j": "#a99ab2", "k": "#ff45dc", "l": "#e4c9b7", "m": "#f8deb0"}},
	"skeleton_a2": {"own_outline": true, "gap": 3, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".............gggga......................",
			"...........gdddddbajjja.................",
			"..........gddddddaffffj.................",
			".........adddbaacffafafa................",
			"..........adaa.acjfffaaf................",
			"..........aa...aaaaaakaa................",
			"................hhhaakam............a...",
			"................hhhmaaaa........aaalllla",
			"...............maahaama......aaalljjffa.",
			"..............mjfjadddda.aaaalljjjfffaa.",
			"..............afcfaaaaaaaaelljjfffaaaa..",
			".............aaaaamffffaaaeajffaaaa.....",
			".............agaaamjjjeamajaaaa.........",
			".............dgaaaafffjaa.aaa...........",
			"............agdaaaaiaaa.................",
			"...........agdaaaaaiaaa.................",
			"..........ggddamaadgaaa.................",
			".........adaadammadgaha.................",
			".........aa.ddaaaadidaa.................",
			"...........adbaffaaadafa................",
			"...........aaaaaca..aaaa................",
			"...........a..aaaaa.aaaaa...............",
			"...............ajjja.afffa..............",
			"...............aaaaa.aaaaa..............",
			"........................................",
			"........................................",
			"........................................",
		],
		"pal": {"a": "#211321", "b": "#601735", "c": "#3d344c", "d": "#a51f46", "e": "#80503b", "f": "#70637c", "g": "#e24860", "h": "#b88e73", "i": "#dba56b", "j": "#a99ab2", "k": "#ff45dc", "l": "#e4c9b7", "m": "#f8deb0"}},
	"skeleton_a3": {"own_outline": true, "gap": 3, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".............gggga......................",
			"...........gdddddbajjja.................",
			"..........gddddddaffffj.................",
			".........adddbaacffafafa................",
			"..........adaa.acjfffaaf................",
			"..........aa...aaaaaakaa................",
			"................hhhaakam................",
			"................hhhmaaaa................",
			"...............maahaama.................",
			"..............mjfjddddda................",
			"..............afcfaaaad.................",
			".............aaaaaammaa.................",
			".............agaamfaama.................",
			".............dgaamjjfeaa................",
			"............agdaaaffjjaaa.a.............",
			"...........agdaaaaaiafamaeaa............",
			"..........ggddamaadgaaaaaeaa............",
			".........adaadammadgaa.afafla...........",
			".........aa.ddaaaadida.aafjfla..........",
			"...........adbaffaaada..affjfla.........",
			"...........aaaaacaaaaa...affjfla........",
			"...........a..aaaaaaaaa...affjfla.......",
			"...............ajjjafffa...affjfla......",
			"...............aaaaaaaaa....affjfl......",
			".............................afffl......",
			"..............................affla.....",
			"..................................a.....",
		],
		"pal": {"a": "#211321", "b": "#601735", "c": "#3d344c", "d": "#a51f46", "e": "#80503b", "f": "#70637c", "g": "#e24860", "h": "#b88e73", "i": "#dba56b", "j": "#a99ab2", "k": "#ff45dc", "l": "#e4c9b7", "m": "#f8deb0"}},
	# the skeleton archer (28 Nov, the user's own sheet: "here is a skeleton archer just use the right facing
	# frame, and here is an arrow"): idle, walk, drawing the bow (archer_d1..3) and just after the shot
	# (archer_shot); "arrow" is the arrow it shoots
	"archer": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"...............h...aaaaa................",
			".............hhg.aafhhhha...............",
			"............hghgafhhffkkfa..............",
			"............h.gacfffkkobka..............",
			"..............aafffkboapla.a............",
			"..............kgaccaboaaao.naa..........",
			"..............ggaoaaaoiaoi.nmma.........",
			"..............gdajjjhaaaa..naga.........",
			".............gdaaooaahhha..n.aga........",
			".............gddaooaaaaaa..n.aga........",
			".............gddaooakbobaa.n.aga........",
			".............adaaejeddibaeanaga.........",
			"..............aaaejedddbaeenhha.........",
			"...............haaooodiaaeeniia.........",
			"..............ahaioodkkd...nhha.........",
			"..............acdaaadakd...n.ag.........",
			"..............afdkdaaaaa...n.aga........",
			".............acfdddafhaa...n.aga........",
			".............affaejakhae...n.aga........",
			"............afaaaeeafhae...naga.........",
			"............aa.aeeeafaae...nama.........",
			"..............aaaaaaaaaaa..nma..........",
			"..............aaajjjaammma.a............",
			"................aaaaaaaaaa..............",
		],
		"pal": {"a": "#211622", "b": "#2b2030", "c": "#731e3a", "d": "#714130", "e": "#5c5069", "f": "#a82b4c", "g": "#ae7147", "h": "#db4560", "i": "#b69170", "j": "#99869e", "k": "#e5aa59", "l": "#f02bd7", "m": "#c4afba", "n": "#e8c88d", "o": "#f7d9a7", "p": "#ffc3fa"}},
	"archer_i2": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"...............h...aaaaa................",
			".............hhg.aafhhhha...............",
			"............hghgafhhffkkfa..............",
			"............h.gacfffkkobka..............",
			"..............aafffkboapla.a............",
			"..............kgaccaboaaao.naa..........",
			"..............ggaoaaaoiaoi.nmma.........",
			"..............gdajjjhaaaa..naga.........",
			".............gdaaooaahhha..n.aga........",
			".............gddaooaaaaaa..n.aga........",
			".............gddaooakbobaa.n.aga........",
			".............adaaejeddibaeanaga.........",
			"..............aaaejedddbaeenhha.........",
			"..............ahaaooodiaaeeniia.........",
			"..............ahaioodkkd...nhha.........",
			".............accdaaadakd...n.ag.........",
			".............acfdkdaaaaa...n.aga........",
			"............acffdddafhaa...n.aga........",
			"............afffaejakhae...n.aga........",
			"...........afaaaeeeafhae...naga.........",
			"...........aa..aaaaafaaaa..nama.........",
			"..............aaajjjaaamma.nma..........",
			"..............a.aaaaaaaaaa.a............",
		],
		"pal": {"a": "#211622", "b": "#2b2030", "c": "#731e3a", "d": "#714130", "e": "#5c5069", "f": "#a82b4c", "g": "#ae7147", "h": "#db4560", "i": "#b69170", "j": "#99869e", "k": "#e5aa59", "l": "#f02bd7", "m": "#c4afba", "n": "#e8c88d", "o": "#f7d9a7", "p": "#ffc3fa"}},
	"archer_w1": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"...............h...aaaaa................",
			".............hhg.aafhhhha...............",
			"............hghgafhhffkkfa..............",
			"............h.gacfffkkobka..............",
			"..............aafffkboapla.a............",
			"..............kgaccaboaaao.naa..........",
			"..............ggaoaaaoiaoi.nmma.........",
			"..............gdajjjhaaaa..naga.........",
			".............gdaaooaahhha..n.aga........",
			".............gddaooaaaaaa..n.aga........",
			".............gddaooakbobaa.n.aga........",
			".............adaaejeddibaeanaga.........",
			"..............aaaejedddbaeenhha.........",
			"...............haaooodiaaeeniia.........",
			"..............ahaioodkkd...nhha.........",
			"..............acdaaadakd...n.ag.........",
			"..............afdkdaaaaa...n.aga........",
			".............acadddafhaoa..n.aga........",
			".............afaejeakhame..n.aga........",
			"............afaaeeaafhaee..naga.........",
			"............aaeeeeaafaajj..nama.........",
			"..............aaaaa.a.aaaaanma..........",
			".............aajjja...aammma............",
			"..............aaaaa....aaaaa............",
		],
		"pal": {"a": "#211622", "b": "#2b2030", "c": "#731e3a", "d": "#714130", "e": "#5c5069", "f": "#a82b4c", "g": "#ae7147", "h": "#db4560", "i": "#b69170", "j": "#99869e", "k": "#e5aa59", "l": "#f02bd7", "m": "#c4afba", "n": "#e8c88d", "o": "#f7d9a7", "p": "#ffc3fa"}},
	"archer_w2": {"own_outline": true, "gap": 0, "rows": [
			"...............h...aaaaa................",
			".............hhg.aafhhhha...............",
			"............hghgafhhffkkfa..............",
			"............h.gacfffkkobka..............",
			"..............aafffkboapla..............",
			"..............kgaccaboaaao.a............",
			"..............ggaoaaaoiaoi.naa..........",
			"..............gdajjjhaaaa..nmma.........",
			".............gdaaooaahhha..naga.........",
			".............gddaooaaaaaa..n.aga........",
			".............gddaooakbobaa.n.aga........",
			".............adaaejeddibaean.aga........",
			"..............aaaejedddbaeenaga.........",
			"..............ahaejeodiaaeenhha.........",
			"..............ahaaoodkkd..aniia.........",
			".............accaioodakd...nhha.........",
			".............acfdaaaaaaa...n.ag.........",
			"............acffdddafhaa...n.aga........",
			"............afffaejakhae...n.aga........",
			"...........afaaaaeeafhae...n.aga........",
			"...........aa..aeeeafaae...naga.........",
			"..............aaaaaaajae...nama.........",
			"..............aaajjjaaaaa..nma..........",
			"................aaaaaammma.a............",
			".....................aaaaa..............",
		],
		"pal": {"a": "#211622", "b": "#2b2030", "c": "#731e3a", "d": "#714130", "e": "#5c5069", "f": "#a82b4c", "g": "#ae7147", "h": "#db4560", "i": "#b69170", "j": "#99869e", "k": "#e5aa59", "l": "#f02bd7", "m": "#c4afba", "n": "#e8c88d", "o": "#f7d9a7", "p": "#ffc3fa"}},
	"archer_w3": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"...............h...aaaaa................",
			".............hhg.aafhhhha...............",
			"............hghgafhhffkkfa..............",
			"............h.gacfffkkobka..............",
			"..............aafffkboapla.a............",
			"..............kgaccaboaaao.naa..........",
			"..............ggaoaaaoiaoi.nmma.........",
			"..............gdajjjhaaaa..naga.........",
			".............gdaaooaahhha..n.aga........",
			".............gddaooaaaaaa..n.aga........",
			".............gddaooakbobaa.n.aga........",
			".............adaaejeddibaeanaga.........",
			"..............aaaejedddbaeenhha.........",
			"..............ahaaooodiaaeeniia.........",
			".............achaioodkkd...nhha.........",
			".............accdaaadakd...n.ag.........",
			"............accfdkdaaaa....n.aga........",
			"...........accffdddafha....n.aga........",
			"...........afffffaaakha....n.aga........",
			"..........afcaaafcaafha....naga.........",
			"..........aaa..acjjafaa....nama.........",
			"..............aaaaaaaaaa...nma..........",
			"..............a.aammmajja..a............",
			".................aaaaaaaa...............",
		],
		"pal": {"a": "#211622", "b": "#2b2030", "c": "#731e3a", "d": "#714130", "e": "#5c5069", "f": "#a82b4c", "g": "#ae7147", "h": "#db4560", "i": "#b69170", "j": "#99869e", "k": "#e5aa59", "l": "#f02bd7", "m": "#c4afba", "n": "#e8c88d", "o": "#f7d9a7", "p": "#ffc3fa"}},
	"archer_w4": {"own_outline": true, "gap": 0, "rows": [
			"...............h...aaaaa................",
			".............hhg.aafhhhha...............",
			"............hghgafhhffkkfa..............",
			"............h.gacfffkkobka..............",
			"..............aafffkboapla..............",
			"..............kgaccaboaaao.a............",
			"..............ggaoaaaoiaoi.naa..........",
			"..............gdajjjhaaaa..nmma.........",
			".............gdaaooaahhha..naga.........",
			".............gddaooaaaaaa..n.aga........",
			".............gddaooakbobaa.n.aga........",
			".............adaaejeddibaean.aga........",
			"..............aaaejedddbaeenaga.........",
			"...............haejeodiaaeenhha.........",
			"..............ahaaoodkkd..aniia.........",
			"..............acaioodakd...nhha.........",
			"..............afdaaaaaa....n.ag.........",
			".............acfdddafha....n.aga........",
			".............afffaeakha....n.aga........",
			"............afaafaeafha....n.aga........",
			"............aa.acaeafaa....naga.........",
			"..............aaaaaaaaa....nama.........",
			"..............a..aaammma...nma..........",
			".................aaaaaaa...a............",
			"..................aaaaa.................",
		],
		"pal": {"a": "#211622", "b": "#2b2030", "c": "#731e3a", "d": "#714130", "e": "#5c5069", "f": "#a82b4c", "g": "#ae7147", "h": "#db4560", "i": "#b69170", "j": "#99869e", "k": "#e5aa59", "l": "#f02bd7", "m": "#c4afba", "n": "#e8c88d", "o": "#f7d9a7", "p": "#ffc3fa"}},
	"archer_d1": {"own_outline": true, "gap": 0, "rows": [
			".............................a..........",
			"...............h...aaaaa.....naa........",
			".............hhg.aafhhhha....nmma.......",
			"............hghgafhhffkkfa..n.aga.......",
			"............h.gacfffkkobka..n..aga......",
			"..............aafffkboapla.n...aga......",
			"..............kgaccaboaaao.n...aga......",
			"..............ggaoaaaoiaoian...ga.......",
			"..............gdajjjhaaaaaohaahha....m..",
			".............gdaaooaaaeejinnnnnnnnnnnnnm",
			".............gddaoeejjjjeaaaeehha....m..",
			".............gddaojjeeeba.en...ag.......",
			".............adafaedddiba..n...aga......",
			"..............aafabodddba...n..aga......",
			"...............hfabbodia....n..aga......",
			"..............ahfddddkkd....n.aga.......",
			"..............acdddddakd.....nama.......",
			"..............afdkdaaaaa.....nma........",
			".............acfdddafhaa.....a..........",
			".............affaejakhae................",
			"............afaaaeeafhae................",
			"............aa.aeeeafaae................",
			"..............aaaaaaaaaaa...............",
			"..............aaajjjaammma..............",
			"................aaaaaaaaaa..............",
		],
		"pal": {"a": "#211622", "b": "#2b2030", "c": "#731e3a", "d": "#714130", "e": "#5c5069", "f": "#a82b4c", "g": "#ae7147", "h": "#db4560", "i": "#b69170", "j": "#99869e", "k": "#e5aa59", "l": "#f02bd7", "m": "#c4afba", "n": "#e8c88d", "o": "#f7d9a7", "p": "#ffc3fa"}},
	"archer_d2": {"own_outline": true, "gap": 0, "rows": [
			".............................a..........",
			"...............h...aaaaa.....naa........",
			".............hhg.aafhhhha...namma.......",
			"............hghgafhhffkkfa..n.aga.......",
			"............h.gacfffkkobka.n...aga......",
			"..............aafffkboaplan....aga......",
			"..............kgaccaboaaaon....aga......",
			"..............ggaaaaaaaaai.....ga.......",
			"..............gdaeeeeeeaohaaaahha..m....",
			".............gdajjjjjjjinnnnnnnnnnnnnm..",
			".............gddaeeeeeeaaaeeeehha..m....",
			".............gddaaadkbobane....ag.......",
			".............adafabdddiba.n....aga......",
			"..............aafabodddba..n...aga......",
			"..............ahfabbodia...n...aga......",
			"..............ahfddddkkd....n.aga.......",
			".............accdddddakd....naama.......",
			".............acfdkdaaaaa.....nma........",
			"............acffdddafhaa.....a..........",
			"............afffaejakhae................",
			"...........afaaaaeeafhae................",
			"...........aa..aeeeafaae................",
			"..............aaaaaaaaaaa...............",
			"..............aaajjjaammma..............",
			"................aaaaaaaaaa..............",
		],
		"pal": {"a": "#211622", "b": "#2b2030", "c": "#731e3a", "d": "#714130", "e": "#5c5069", "f": "#a82b4c", "g": "#ae7147", "h": "#db4560", "i": "#b69170", "j": "#99869e", "k": "#e5aa59", "l": "#f02bd7", "m": "#c4afba", "n": "#e8c88d", "o": "#f7d9a7", "p": "#ffc3fa"}},
	"archer_d3": {"own_outline": true, "gap": 0, "rows": [
			".............................a..........",
			"...............h...aaaaa.....naa........",
			".............hhg.aafhhhha...namma.......",
			"............hghgafhhffkkfa.n..aga.......",
			"............h.gacfffkkobkan....aga......",
			"..............aafffkboapla.....aga......",
			"..............kgaccaboaaao.....aga......",
			"..............ggaaaaaaaaoi.....ga.......",
			"..............gdaeeeeaohaaaaaahham......",
			".............gdajjjjjinnnnnnnnnnnnnm....",
			".............gddaeeeeaaaaaeeeehham......",
			".............gddaaadkboba.e....ag.......",
			".............adafabdddiban.....aga......",
			"..............aafabodddba.n....aga......",
			"...............hfabbodia..n....aga......",
			"..............ahfddddkkd...n..aga.......",
			"..............acdddddakd....naama.......",
			"..............afdkdaaaaa.....nma........",
			".............acfdddafhaa.....a..........",
			".............affaejakhae................",
			"............afaaaeeafhae................",
			"............aa.aeeeafaae................",
			"..............aaaaaaaaaaa...............",
			"..............aaajjjaammma..............",
			"................aaaaaaaaaa..............",
		],
		"pal": {"a": "#211622", "b": "#2b2030", "c": "#731e3a", "d": "#714130", "e": "#5c5069", "f": "#a82b4c", "g": "#ae7147", "h": "#db4560", "i": "#b69170", "j": "#99869e", "k": "#e5aa59", "l": "#f02bd7", "m": "#c4afba", "n": "#e8c88d", "o": "#f7d9a7", "p": "#ffc3fa"}},
	"archer_shot": {"own_outline": true, "gap": 0, "rows": [
			".............................a..........",
			"...............h...aaaaa.....naa........",
			".............hhg.aafhhhha....nmma.......",
			"............hghgafhhffkkfa...naga.......",
			"............h.gacfffkkobka...n.aga......",
			"..............aafffkboapla...n.aga......",
			"..............kgaccaboaaao...n.aga......",
			"..............ggaoaaaoiaoi...n.ga.......",
			"..............gdajaooaaaaaaaanhha.......",
			".............gdaaoiooahhaieeeniia.......",
			".............gddaoaaaaaaaaeeenhha.......",
			".............gddaejeaboba.e..n.ag.......",
			".............adafabdddiba....n.aga......",
			"..............aafabodddba....n.aga......",
			"..............ahfabbodia.....n.aga......",
			"..............ahfddddkkd.....naga.......",
			".............accdddddakd.....nama.......",
			".............acfdkdaaaaa.....nma........",
			"............acffdddafhaa.....a..........",
			"............afffaejakhae................",
			"...........afaaaaeeafhae................",
			"...........aa..aeeeafaae................",
			"..............aaaaaaaaaaa...............",
			"..............aaajjjaammma..............",
			"................aaaaaaaaaa..............",
		],
		"pal": {"a": "#211622", "b": "#2b2030", "c": "#731e3a", "d": "#714130", "e": "#5c5069", "f": "#a82b4c", "g": "#ae7147", "h": "#db4560", "i": "#b69170", "j": "#99869e", "k": "#e5aa59", "l": "#f02bd7", "m": "#c4afba", "n": "#e8c88d", "o": "#f7d9a7", "p": "#ffc3fa"}},
	"arrow": {"own_outline": true, "rows": [
			"..a.........b.",
			".ccccccccccccb",
			"..a.........b.",
		],
		"pal": {"a": "#db4560", "b": "#c4afba", "c": "#e8c88d"}},
	"mimic": {"own_outline": true, "rows": [
			"..................",
			"..................",
			"..................",
			".....bbbbbbbb.....",
			"....bjhhhhhjgb....",
			"...bjehhhhhejgb...",
			"...bjddeeddejgb...",
			"...bjjjjkjjjjgb...",
			"...bgedjajdejgb...",
			"...bgeejjjeejgb...",
			"...bkhddddhhkgb...",
			"....bbbbbbbbbb....",
		],
		"pal": {"a": "#21131a", "b": "#321b22", "c": "#4c2523", "d": "#603023", "e": "#9b482b", "f": "#ab3a42", "g": "#b97823", "h": "#c26a37", "i": "#e66a62", "j": "#f6bb3e", "k": "#ffe594", "l": "#f8e5b3"}},
	"mimic_peek": {"own_outline": true, "rows": [
			"..................",
			"..................",
			".....bbbbbbbb.....",
			"....bjhhhhhjgb....",
			"...bjehhhhhejgb...",
			"...bjddeeddejgb...",
			"...bjjjjkjjjjgb...",
			"...bdalalalalcb...",
			"...bgjjjkjjjjgb...",
			"...bgeejjjeejgb...",
			"...bkhddddhhkgb...",
			"....bbbbbbbbbb....",
		],
		"pal": {"a": "#21131a", "b": "#321b22", "c": "#4c2523", "d": "#603023", "e": "#9b482b", "f": "#ab3a42", "g": "#b97823", "h": "#c26a37", "i": "#e66a62", "j": "#f6bb3e", "k": "#ffe594", "l": "#f8e5b3"}},
	"mimic_w1": {"own_outline": true, "rows": [
			"..................",
			"..................",
			".....bbbbbbbb.....",
			"....bjhhhhhjgb....",
			"...bjehhhhhejgb...",
			"...bjddeeddejgb...",
			"...bjjjjkjjjjgb...",
			"...bdalalalalcb...",
			"...bgjjjkjjjjgb...",
			"...bgeejjjeejgb...",
			"...bkhddddhhkgb...",
			"....bbbbbbbbbb....",
		],
		"pal": {"a": "#21131a", "b": "#321b22", "c": "#4c2523", "d": "#603023", "e": "#9b482b", "f": "#ab3a42", "g": "#b97823", "h": "#c26a37", "i": "#e66a62", "j": "#f6bb3e", "k": "#ffe594", "l": "#f8e5b3"}},
	"mimic_w2": {"own_outline": true, "rows": [
			"..................",
			".....bbbbbbbb.....",
			"....bjhhhhhjgb....",
			"...bjehhhhhejgb...",
			"...bjddeeddejgb...",
			"...bjjjjkjjjjgb...",
			"....dalalalalc....",
			"...bdlalalalalb...",
			"...bgjjjkjjjjgb...",
			"...bgeejjjeejgb...",
			"...bkhddddhhkgb...",
			"....bbbbbbbbbb....",
		],
		"pal": {"a": "#21131a", "b": "#321b22", "c": "#4c2523", "d": "#603023", "e": "#9b482b", "f": "#ab3a42", "g": "#b97823", "h": "#c26a37", "i": "#e66a62", "j": "#f6bb3e", "k": "#ffe594", "l": "#f8e5b3"}},
	"mimic_leap": {"own_outline": true, "rows": [
			".....bbbbbbbb.....",
			"....bjhhhhhjgb....",
			"...bjedddddejgb...",
			"...bjjjjkjjjjgb...",
			"....dalalalalc....",
			"....dalaaaiiiiffii",
			"...bdaaaaiffffiiff",
			"...bdlalafalalff..",
			"...bgjjjkjjjjgb...",
			"...bgeejjjeejgb...",
			"...bkhddddhhkgb...",
			"....bbbbbbbbbb....",
		],
		"pal": {"a": "#21131a", "b": "#321b22", "c": "#4c2523", "d": "#603023", "e": "#9b482b", "f": "#ab3a42", "g": "#b97823", "h": "#c26a37", "i": "#e66a62", "j": "#f6bb3e", "k": "#ffe594", "l": "#f8e5b3"}},
	"mimic_leap2": {"own_outline": true, "rows": [
			"..................",
			".....bbbbbbbb.....",
			"....bjhhhhhjgb....",
			"...bjedddddejgb...",
			"...bjjjjkjjjjgb...",
			"....dalalaiiiif...",
			"...bdalaaiffffii..",
			"...bdlalafalalff..",
			"...bgjjjkjjjjgb...",
			"...bgeejjjeejgb...",
			"...bkhddddhhkgb...",
			"....bbbbbbbbbb....",
		],
		"pal": {"a": "#21131a", "b": "#321b22", "c": "#4c2523", "d": "#603023", "e": "#9b482b", "f": "#ab3a42", "g": "#b97823", "h": "#c26a37", "i": "#e66a62", "j": "#f6bb3e", "k": "#ffe594", "l": "#f8e5b3"}},
	"mimic_c1": {"own_outline": true, "rows": [
			"..................",
			"..................",
			".....bbbbbbbb.....",
			"....bjhhhhhjgb....",
			"...bjehhhhhejgb...",
			"...bjddeeddejgb...",
			"...bjjjjkjjjjgb...",
			"...bdalalalalcb...",
			"...bgjjjkjjjjgb...",
			"...bgeejjjeejgb...",
			"...bkhddddhhkgb...",
			"....bbbbbbbbbb....",
		],
		"pal": {"a": "#21131a", "b": "#321b22", "c": "#4c2523", "d": "#603023", "e": "#9b482b", "f": "#ab3a42", "g": "#b97823", "h": "#c26a37", "i": "#e66a62", "j": "#f6bb3e", "k": "#ffe594", "l": "#f8e5b3"}},
	"mimic_c2": {"own_outline": true, "rows": [
			"..................",
			".....bbbbbbbb.....",
			"....bjhhhhhjgb....",
			"...bjedddddejgb...",
			"...bjjjjkjjjjgb...",
			"....dalalalalc....",
			"...bdalaaalaacb...",
			"...bdlalalalalb...",
			"...bgjjjkjjjjgb...",
			"...bgeejjjeejgb...",
			"...bkhddddhhkgb...",
			"....bbbbbbbbbb....",
		],
		"pal": {"a": "#21131a", "b": "#321b22", "c": "#4c2523", "d": "#603023", "e": "#9b482b", "f": "#ab3a42", "g": "#b97823", "h": "#c26a37", "i": "#e66a62", "j": "#f6bb3e", "k": "#ffe594", "l": "#f8e5b3"}},
	"mimic_hop": {"own_outline": true, "rows": [
			".....bbbbbbbb.....",
			"....bjhhhhhjgb....",
			"...bjedddddejgb...",
			"...bjjjjkjjjjgb...",
			"....dalalalalc....",
			"....dalaaaiiiif...",
			"...bdaaaaiffffii..",
			"...bdlalafalalff..",
			"...bgjjjkjjjjgb...",
			"...bgeejjjeejgb...",
			"...bkhddddhhkgb...",
			"....bbbbbbbbbb....",
		],
		"pal": {"a": "#21131a", "b": "#321b22", "c": "#4c2523", "d": "#603023", "e": "#9b482b", "f": "#ab3a42", "g": "#b97823", "h": "#c26a37", "i": "#e66a62", "j": "#f6bb3e", "k": "#ffe594", "l": "#f8e5b3"}},
	"mimic_hop2": {"own_outline": true, "rows": [
			"..................",
			".....bbbbbbbb.....",
			"....bjhhhhhjgb....",
			"...bjehhhhhejgb...",
			"...bjddeeddejgb...",
			"...bjjjjkjjjjgb...",
			"....dalalalalc....",
			"...bdlalalalalb...",
			"...bgjjjkjjjjgb...",
			"...bgeejjjeejgb...",
			"...bkhddddhhkgb...",
			"....bbbbbbbbbb....",
		],
		"pal": {"a": "#21131a", "b": "#321b22", "c": "#4c2523", "d": "#603023", "e": "#9b482b", "f": "#ab3a42", "g": "#b97823", "h": "#c26a37", "i": "#e66a62", "j": "#f6bb3e", "k": "#ffe594", "l": "#f8e5b3"}},
	# the Thornback Boar, the user's own (28 Nov: "here is the thornback boar"): drawn by overlay `_boar_frame`
	# in place of the frames grown for it (boss_art.gd)
	"boar": {"own_outline": true, "rows": [
			"..........a...........",
			".......a..ga..........",
			".......ga.ga.a........",
			"....a..gcacgaga.......",
			"....gaacgacgaag.......",
			"....agacgaccaaffa.....",
			"aa.accccccidcaaaea....",
			"aeaacaiiieeedaiaada...",
			"a.aeeieeeeeeeaeiaja.h.",
			".aaddddeeeeeeadeeeakaa",
			"..abdeddeeeeeadeeeakfb",
			"...addeddbbbbeaakhkaaa",
			"....adedbbbbbaeeakaaa.",
			"...aaaddaaaaaaeeaaa...",
			"....dadaa..adaadaa....",
			"...aaaai...aaaaai.....",
			"......aaa......aaa....",
		],
		"pal": {"a": "#2d2027", "b": "#51333b", "c": "#53633d", "d": "#824837", "e": "#b56a41", "f": "#ad665a", "g": "#94a064", "h": "#b9a17d", "i": "#df9b60", "j": "#ffc86a", "k": "#ffe6b2"}},
	"boar_breathe": {"own_outline": true, "rows": [
			"......................",
			"..........a...........",
			".......a..ga..........",
			".......ga.ga.a........",
			"....a..gcacgaga.......",
			"....gaacgacgaag.......",
			"....agacgaccaaffa.....",
			"aa.accccccidcaaaea....",
			"aeaacaiiieeedaiaada...",
			"a.aeeieeeeeeeaeiaja.h.",
			".aaddddeeeeeeadeeeakaa",
			"..abdeddeeeeeadeeeakfb",
			"...addeddbbbbeaakhkaaa",
			"...aadedbbbbbbeeakaaa.",
			"....daddaaaaaaeeaaa...",
			"...aaaai...aaaaai.....",
			"......aaa......aaa....",
		],
		"pal": {"a": "#2d2027", "b": "#51333b", "c": "#53633d", "d": "#824837", "e": "#b56a41", "f": "#ad665a", "g": "#94a064", "h": "#b9a17d", "i": "#df9b60", "j": "#ffc86a", "k": "#ffe6b2"}},
	"boar_walk1": {"own_outline": true, "rows": [
			"..........a...........",
			".......a..ga..........",
			".......ga.ga.a........",
			"....a..gcacgaga.......",
			"....gaacgacgaag.......",
			"....agacgaccaaffa.....",
			"aa.accccccidcaaaea....",
			"aeaacaiiieeedaiaada...",
			"a.aeeieeeeeeeaeiaja.h.",
			".aaddddeeeeeeadeeeakaa",
			"..abdeddeeeeeadeeeakfb",
			"...addeddbbbbeaakhkaaa",
			"....adedbbbbbaeeakaaa.",
			"....adadaaaaaaeeaaa...",
			"...aadad...adaaadaa...",
			"....iaaaa..aaa.aadi...",
			"...aaa...........aaa..",
		],
		"pal": {"a": "#2d2027", "b": "#51333b", "c": "#53633d", "d": "#824837", "e": "#b56a41", "f": "#ad665a", "g": "#94a064", "h": "#b9a17d", "i": "#df9b60", "j": "#ffc86a", "k": "#ffe6b2"}},
	"boar_walk2": {"own_outline": true, "rows": [
			"......................",
			"..........a...........",
			".......a..ga..........",
			".......ga.ga.a........",
			"....a..gcacgaga.......",
			"....gaacgacgaag.......",
			"....agacgaccaaffa.....",
			"aa.accccccidcaaaea....",
			"aeaacaiiieeedaiaada...",
			"a.aeeieeeeeeeaeiaja.h.",
			".aaddddeeeeeeadeeeakaa",
			"..abdeddeeeeeadeeeakfb",
			"...addeddbbbbeaakhkaaa",
			"....adedbbbbbaeeakaaa.",
			".....addaaaaaaeeaaa...",
			".....aai.....aai......",
			"......aaa.....aaa.....",
		],
		"pal": {"a": "#2d2027", "b": "#51333b", "c": "#53633d", "d": "#824837", "e": "#b56a41", "f": "#ad665a", "g": "#94a064", "h": "#b9a17d", "i": "#df9b60", "j": "#ffc86a", "k": "#ffe6b2"}},
	"boar_walk3": {"own_outline": true, "rows": [
			"..........a...........",
			".......a..ga..........",
			".......ga.ga.a........",
			"....a..gcacgaga.......",
			"....gaacgacgaag.......",
			"....agacgaccaaffa.....",
			"aa.accccccidcaaaea....",
			"aeaacaiiieeedaiaada...",
			"a.aeeieeeeeeeaeiaja.h.",
			".aaddddeeeeeeadeeeakaa",
			"..abdeddeeeeeadeeeakfb",
			"...addeddbbbbeaakhkaaa",
			"...aadedbbbbbaeeakaaa.",
			"..aabaadaaaaadeeaaa...",
			"...daaadaa.aadabd.....",
			"..aaa..adi..iaaaaa....",
			"........aaaaaa........",
		],
		"pal": {"a": "#2d2027", "b": "#51333b", "c": "#53633d", "d": "#824837", "e": "#b56a41", "f": "#ad665a", "g": "#94a064", "h": "#b9a17d", "i": "#df9b60", "j": "#ffc86a", "k": "#ffe6b2"}},
	"boar_walk4": {"own_outline": true, "rows": [
			"......................",
			"..........a...........",
			".......a..ga..........",
			".......ga.ga.a........",
			"....a..gcacgaga.......",
			"....gaacgacgaag.......",
			"....agacgaccaaffa.....",
			"aa.accccccidcaaaea....",
			"aeaacaiiieeedaiaada...",
			"a.aeeieeeeeeeaeiaja.h.",
			".aaddddeeeeeeadeeeakaa",
			"..abdeddeeeeeadeeeakfb",
			"...addeddbbbbeaakhkaaa",
			"....adedbbbbbaeeakaaa.",
			"....aaddaaaaaaeeaaa...",
			".....aia.....aaia.....",
			".....aaa......aaa.....",
		],
		"pal": {"a": "#2d2027", "b": "#51333b", "c": "#53633d", "d": "#824837", "e": "#b56a41", "f": "#ad665a", "g": "#94a064", "h": "#b9a17d", "i": "#df9b60", "j": "#ffc86a", "k": "#ffe6b2"}},
	"boar_c1": {"own_outline": true, "rows": [
			"......................",
			"..........a...........",
			".......a..ga..........",
			".......ga.ga.a........",
			"....a..gcacgaga.......",
			"....gaacgacgacg.......",
			"....agacgaccaaga......",
			"aa.accccccidcaffa.....",
			"aeaacaiiieeedaaaea....",
			"a.aeeieeeeeeeaiaada...",
			".aaddddeeeeeeaeiaja.h.",
			"..abdeddeeeeeadeeeakaa",
			"...addeddbbbbadeeeakfb",
			"....adedbbbbbaaakhkaaa",
			"....aaddaaaaaaeeakaaa.",
			"....aaai....aaai.aa...",
			"......aaa.....aaa.....",
		],
		"pal": {"a": "#2d2027", "b": "#51333b", "c": "#53633d", "d": "#824837", "e": "#b56a41", "f": "#ad665a", "g": "#94a064", "h": "#b9a17d", "i": "#df9b60", "j": "#ffc86a", "k": "#ffe6b2"}},
	"boar_c2": {"own_outline": true, "rows": [
			"..........a...........",
			".......a..ga..........",
			".......ga.ga.a........",
			"....a..gcacgaga.......",
			"....gaacgacgacg.......",
			"....agacgaccaaga......",
			"aa.accccccidcaffa.....",
			"aeaacaiiieeedaaaea....",
			"a.aeeieeeeeeeaiaada...",
			".aaddddeeeeeeaeiaja.h.",
			"..abdeddeeeeeadeeeakaa",
			"...aadeddbbbbadeeeakfb",
			"....adedbbbbbaaakhkaaa",
			"...aadadaaaaaaeeakaaa.",
			"..aadaad...adaaadaaa..",
			"...iaaaaa..aaa.aaadi..",
			"..aaa.............aaa.",
		],
		"pal": {"a": "#2d2027", "b": "#51333b", "c": "#53633d", "d": "#824837", "e": "#b56a41", "f": "#ad665a", "g": "#94a064", "h": "#b9a17d", "i": "#df9b60", "j": "#ffc86a", "k": "#ffe6b2"}},
	"boar_c3": {"own_outline": true, "rows": [
			"......................",
			"..........a...........",
			".......a..ga..........",
			".......ga.ga.a........",
			"....a..gcacgaga.......",
			"....gaacgacgacg.......",
			"....agacgaccaaga......",
			"aa.accccccidcaffa.....",
			"aeaacaiiieeedaaaea....",
			"a.aeeieeeeeeeaiaada...",
			".aaddddeeeeeeaeiaja.h.",
			"..abdeddeeeeeadeeeakaa",
			"...addeddbbbbadeeeakfb",
			"....adedbbbbbbaakhkaaa",
			"....aaddaaaaaaeeakaaa.",
			"....aaai......aaiaa...",
			"......aaa......aaa....",
		],
		"pal": {"a": "#2d2027", "b": "#51333b", "c": "#53633d", "d": "#824837", "e": "#b56a41", "f": "#ad665a", "g": "#94a064", "h": "#b9a17d", "i": "#df9b60", "j": "#ffc86a", "k": "#ffe6b2"}},
	"boar_c4": {"own_outline": true, "rows": [
			"..........a...........",
			".......a..ga..........",
			".......ga.ga.a........",
			"....a..gcacgaga.......",
			"....gaacgacgacg.......",
			"....agacgaccaaga......",
			"aa.accccccidcaffa.....",
			"aeaacaiiieeedaaaea....",
			"a.aeeieeeeeeeaiaada...",
			".aaddddeeeeeeaeiaja.h.",
			"..abdeddeeeeeadeeeakaa",
			"...addeddbbbaadeeeakfb",
			"...aadedbbbbadaakhkaaa",
			"..aabaadaaaaadeeakaaa.",
			"...daaadaaaadaaabaa...",
			"..aaa..adi.iaa..aaa...",
			"........aaaaa.........",
		],
		"pal": {"a": "#2d2027", "b": "#51333b", "c": "#53633d", "d": "#824837", "e": "#b56a41", "f": "#ad665a", "g": "#94a064", "h": "#b9a17d", "i": "#df9b60", "j": "#ffc86a", "k": "#ffe6b2"}},
	"boar_c5": {"own_outline": true, "rows": [
			"......................",
			"..........a...........",
			".......a..ga..........",
			".......ga.ga.a........",
			"....a..gcacgaga.......",
			"....gaacgacgacg.......",
			"....agacgaccaaga......",
			"aa.accccccidcaffa.....",
			"aeaacaiiieeedaaaea....",
			"a.aeeieeeeeeeaiaada...",
			".aaddddeeeeeeaeiaja.h.",
			"..abdeddeeeeeadeeeakaa",
			"...addeddbbbbadeeeakfb",
			"....adedbbbbbbaakhkaaa",
			"....adadaaaaaaeeakaaa.",
			"....aia.....aaaaiaa...",
			"....aaa........aaa....",
		],
		"pal": {"a": "#2d2027", "b": "#51333b", "c": "#53633d", "d": "#824837", "e": "#b56a41", "f": "#ad665a", "g": "#94a064", "h": "#b9a17d", "i": "#df9b60", "j": "#ffc86a", "k": "#ffe6b2"}},
	"boar_c6": {"own_outline": true, "rows": [
			"..........a...........",
			".......a..ga..........",
			".......ga.ga.a........",
			"....a..gcacgaga.......",
			"....gaacgacgaag.......",
			"....agacgaccaaffa.....",
			"aa.accccccidcaaaea....",
			"aeaacaiiieeedaiaada...",
			"a.aeeieeeeeeeaeiaja.h.",
			".aaddddeeeeeeadeeeakaa",
			"..abdeddeeeeeadeeeakfb",
			"...addeddbbbbeaakhkaaa",
			"....adedbbbbbaeeakaaa.",
			"...aaaddaaaaaaeeaaa...",
			"....dadaa..adaadaa....",
			"...aaaai...aaaaai.....",
			"......aaa......aaa....",
		],
		"pal": {"a": "#2d2027", "b": "#51333b", "c": "#53633d", "d": "#824837", "e": "#b56a41", "f": "#ad665a", "g": "#94a064", "h": "#b9a17d", "i": "#df9b60", "j": "#ffc86a", "k": "#ffe6b2"}},
	"boar_s1": {"own_outline": true, "rows": [
			"......................",
			"......................",
			"......................",
			"......................",
			"..........a...........",
			".......a..ga..........",
			".......ga.ga.a........",
			"....a..agacgaga.......",
			"....gaacgacgacga......",
			"aa.aacccccccaaga......",
			"aeaacgaaieeeeffaa.....",
			"a.aaaaeeeeeeeaaaea....",
			".aaededeeeeeeaeaaea...",
			"..abddedeeeeeadeaaakaa",
			"..adddeddbbbbadeeehkfb",
			"...aadddiibbbdaadkkada",
			".....aaaaaaaaaaaaaaaa.",
		],
		"pal": {"a": "#2d2027", "b": "#51333b", "c": "#53633d", "d": "#824837", "e": "#b56a41", "f": "#ad665a", "g": "#94a064", "h": "#b9a17d", "i": "#df9b60", "j": "#ffc86a", "k": "#ffe6b2"}},
	"boar_s2": {"own_outline": true, "rows": [
			"......................",
			"......................",
			"......................",
			"..........a...........",
			".......a..ga..........",
			".......ga.ga.a........",
			"....a..agacgaga.......",
			"....gaacgacgacga......",
			"...aaccccccccaga......",
			"aa.acgaaieeeaccaa.....",
			"aeaaaaeeeeeeeffaa.....",
			"a.aeeeeeeeeeeaaaea....",
			".aaededeeeeeeaeaaea...",
			"..abddedeeeeeadeaaakaa",
			"..adddeddbbbbadeeehkfb",
			"...aadddiibbbdaadkkada",
			".....aaaaaaaaaaaaaaaa.",
		],
		"pal": {"a": "#2d2027", "b": "#51333b", "c": "#53633d", "d": "#824837", "e": "#b56a41", "f": "#ad665a", "g": "#94a064", "h": "#b9a17d", "i": "#df9b60", "j": "#ffc86a", "k": "#ffe6b2"}},
	"boar_g1": {"own_outline": true, "rows": [
			"..........a...........",
			".......a..ga..........",
			".......ga.ga.a........",
			"....a..gcacgaga.......",
			"....gaacgacgacg.......",
			"....agacgaccaaga......",
			"aa.accccccidcfaaa.....",
			"aeaacaiiieeedafaa.....",
			"a.aeeieeeeeeeaaaaa....",
			".aaddddeeeeeeaeieaa...",
			"..abdeddeeeeeaeeaja...",
			"...addeddbbbbadeeedakh",
			"....adedbbbbbaaaeeeakh",
			"...aaaddaaaaaaeeakhkaa",
			"....dadaa..adaadaakafb",
			"...aaaai...aaaaai.aaaa",
			"......aaa......aaa....",
		],
		"pal": {"a": "#2d2027", "b": "#51333b", "c": "#53633d", "d": "#824837", "e": "#b56a41", "f": "#ad665a", "g": "#94a064", "h": "#b9a17d", "i": "#df9b60", "j": "#ffc86a", "k": "#ffe6b2"}},
	"boar_g2": {"own_outline": true, "rows": [
			"..........a...........",
			".......a..ga..........",
			".......ga.ga.a........",
			"....a..gcacgaga.......",
			"....gaacgacgacg.......",
			"....agacgaccaaga......",
			"aa.accccccidacaaa.....",
			"aeaacaiiieeedfaaa.....",
			"a.aeeieeeeeeeafaaa....",
			".aaddddeeeeeeaaaaa....",
			"..abdeddeeeeeaeieaa...",
			"...addeddbbbbaeeaja...",
			"....adedbbbbbadeeedakh",
			"...aaaddaaaaaaaaeeeakh",
			"....dadaa..adaadakhkaa",
			"...aaaai...aaaaaiakafb",
			"......aaa......aaaaaaa",
		],
		"pal": {"a": "#2d2027", "b": "#51333b", "c": "#53633d", "d": "#824837", "e": "#b56a41", "f": "#ad665a", "g": "#94a064", "h": "#b9a17d", "i": "#df9b60", "j": "#ffc86a", "k": "#ffe6b2"}},
	"boar_g3": {"own_outline": true, "rows": [
			"..........a...........",
			".......a..ga..........",
			".......ga.ga.a........",
			"....a..gcacgaga.......",
			"....gaacgacgacg.......",
			"....agacgaccaaga......",
			"aa.accccccidacaaa.....",
			"aeaacaiiieeedfaaa.....",
			"a.aeeieeeeeeeafaaa....",
			".aaddddeeeeeeaaaaa....",
			"..abdeddeeeeeaeieaa...",
			"...addeddbbbbaeeaja...",
			"....adedbbbbbadeeedakh",
			"...aaaddaaaaaaaaieeakh",
			"....dadaa..adaadakhkaa",
			"...aaaai...aaaaaiakabb",
			"......aaa......aaaaafa",
		],
		"pal": {"a": "#2d2027", "b": "#51333b", "c": "#53633d", "d": "#824837", "e": "#b56a41", "f": "#ad665a", "g": "#94a064", "h": "#b9a17d", "i": "#df9b60", "j": "#ffc86a", "k": "#ffe6b2"}},
	"boar_g4": {"own_outline": true, "rows": [
			"..........a...........",
			".......a..ga..........",
			".......ga.ga.a........",
			"....a..gcacgaga.......",
			"....gaacgacgacg.......",
			"....agacgaccaaga......",
			"aa.accccccidcfaaa.....",
			"aeaacaiiieeedafaa.....",
			"a.aeeieeeeeeeaaaaa....",
			".aaddddeeeeeeaeieaa...",
			"..abdeddeeeeeaeeaaa...",
			"...addeddbbbbadeeedakh",
			"....adedbbbbbaaaeeeakh",
			"...aaaddaaaaaaeeakhkaa",
			"....dadaa..adaadaadafb",
			"...aaaai...aaaaai.aaaa",
			"......aaa......aaa....",
		],
		"pal": {"a": "#2d2027", "b": "#51333b", "c": "#53633d", "d": "#824837", "e": "#b56a41", "f": "#ad665a", "g": "#94a064", "h": "#b9a17d", "i": "#df9b60", "j": "#ffc86a", "k": "#ffe6b2"}},
	# the Greenwing, the user's own (28 Nov; overlay `_bird_frame`)
	"greenwing": {"own_outline": true, "rows": [
			".....aa...........",
			".....fcaa..a......",
			"....afhfca.faa....",
			".....ffhcaaaaaaa..",
			".....afhfeaafffa..",
			"aa....afhceaejagg.",
			".aeaaaeaafeaebedgg",
			".aaeeaeefaafaeea.a",
			"...hhhaafiiieaa...",
			".ahcaa..aadad.....",
			"..aa..............",
			"..................",
			"..................",
		],
		"pal": {"a": "#092b24", "b": "#10543a", "c": "#1a7849", "d": "#99562b", "e": "#39974b", "f": "#79bd4c", "g": "#e79a38", "h": "#b5d95e", "i": "#e2e98a", "j": "#f7f4d8"}},
	"greenwing_f2": {"own_outline": true, "rows": [
			"..................",
			"...........a......",
			".........a.faa....",
			"...aaa...aaaaaaa..",
			"..ahccaaaaaafffa..",
			"aa.ahhhcaaeaejagg.",
			".aeaeeehheaaebedgg",
			".aaeaaeeeeaaaeea.a",
			"...hhhaaaaiieaa...",
			".ahcaa..aadad.....",
			"..aa..............",
			"..................",
			"..................",
		],
		"pal": {"a": "#092b24", "b": "#10543a", "c": "#1a7849", "d": "#99562b", "e": "#39974b", "f": "#79bd4c", "g": "#e79a38", "h": "#b5d95e", "i": "#e2e98a", "j": "#f7f4d8"}},
	"greenwing_f3": {"own_outline": true, "rows": [
			"..................",
			"...........a......",
			".........a.faa....",
			".........aaaaaaa..",
			"........aaaafffa..",
			"aa....aaeeeaejagg.",
			".aeaaaeeffaaebedgg",
			".aaeeaeeaecaaeea.a",
			"...hhhaaeheaeaa...",
			".ahcaaaehedad.....",
			"..aa.acheaa.......",
			".....ahaa.........",
			".....aa...........",
		],
		"pal": {"a": "#092b24", "b": "#10543a", "c": "#1a7849", "d": "#99562b", "e": "#39974b", "f": "#79bd4c", "g": "#e79a38", "h": "#b5d95e", "i": "#e2e98a", "j": "#f7f4d8"}},
	"greenwing_f4": {"own_outline": true, "rows": [
			"..................",
			"...........a......",
			".........a.faa....",
			".........aaaaaaa..",
			"........aaaafffa..",
			"aa....aaeeeaejagg.",
			".aeaaaeaaaaaebedgg",
			".aaeeaaceccaaeea.a",
			"...haceheecaeaa...",
			".ahahhhecadad.....",
			"..aaaaaaa.........",
			"..................",
			"..................",
		],
		"pal": {"a": "#092b24", "b": "#10543a", "c": "#1a7849", "d": "#99562b", "e": "#39974b", "f": "#79bd4c", "g": "#e79a38", "h": "#b5d95e", "i": "#e2e98a", "j": "#f7f4d8"}},
	"greenwing_w1": {"own_outline": true, "rows": [
			"...aa......a......",
			"...hcaa..a.faa....",
			"..afhfcaaaaaaaaa..",
			"...afhfccaaafffa..",
			"aa..afhfccaaejagg.",
			".aeaaaaafcaaebedgg",
			".aaeeaeeaaffaeea.a",
			"...hhhaafiiieaa...",
			".ahcaa..aadad.....",
			"..aa..............",
			"..................",
			"..................",
			"..................",
		],
		"pal": {"a": "#092b24", "b": "#10543a", "c": "#1a7849", "d": "#99562b", "e": "#39974b", "f": "#79bd4c", "g": "#e79a38", "h": "#b5d95e", "i": "#e2e98a", "j": "#f7f4d8"}},
	"greenwing_w2": {"own_outline": true, "rows": [
			"..................",
			".a.a..............",
			".aahaa..aa........",
			"..aaaaaaefaa......",
			"..aheecaafffaa....",
			"..achheeeafafaa...",
			"...acehheeaaeffa..",
			"....aacecaaaeejaa.",
			"......aaaaaaeeedg.",
			"...........aaaadgd",
			"................dg",
			"..................",
			"..................",
		],
		"pal": {"a": "#092b24", "b": "#10543a", "c": "#1a7849", "d": "#99562b", "e": "#39974b", "f": "#79bd4c", "g": "#e79a38", "h": "#b5d95e", "i": "#e2e98a", "j": "#f7f4d8"}},
	"greenwing_d1": {"own_outline": true, "rows": [
			"..................",
			".a.aa.............",
			".aahaaa...........",
			"..aaahca..........",
			"....aahhaa........",
			"......achaaa......",
			"......aaahafaa....",
			".......aeaaafaa...",
			"........aeiaeffa..",
			"........aefaeejaa.",
			".........aaaeeedg.",
			"...........aaaadgd",
			"................dg",
		],
		"pal": {"a": "#092b24", "b": "#10543a", "c": "#1a7849", "d": "#99562b", "e": "#39974b", "f": "#79bd4c", "g": "#e79a38", "h": "#b5d95e", "i": "#e2e98a", "j": "#f7f4d8"}},
	"greenwing_d2": {"own_outline": true, "rows": [
			"..................",
			".a.a..............",
			".aaaaa............",
			"..aahaaa..........",
			"....ahhaaa........",
			"......ahcaaa......",
			"......aahhafaa....",
			".......aeaaafaa...",
			"........aeiaeffa..",
			"........aefaeejaa.",
			".........aaaeeedg.",
			"...........aaaadgd",
			"................dg",
		],
		"pal": {"a": "#092b24", "b": "#10543a", "c": "#1a7849", "d": "#99562b", "e": "#39974b", "f": "#79bd4c", "g": "#e79a38", "h": "#b5d95e", "i": "#e2e98a", "j": "#f7f4d8"}},
	"greenwing_p1": {"own_outline": true, "rows": [
			"..................",
			"...........a......",
			".........a.faa....",
			".........aaaaaaa..",
			"..........aafffa..",
			".........aaaejagg.",
			".......aaeeaebedgg",
			"......afcaaiaeea.a",
			".....aacffcaiaa...",
			"...ahhaaafcaiia...",
			"..ahaaaaeaaiea....",
			"..aa....aaaaa.....",
			"........aadaad....",
		],
		"pal": {"a": "#092b24", "b": "#10543a", "c": "#1a7849", "d": "#99562b", "e": "#39974b", "f": "#79bd4c", "g": "#e79a38", "h": "#b5d95e", "i": "#e2e98a", "j": "#f7f4d8"}},
	"greenwing_p2": {"own_outline": true, "rows": [
			"...........a......",
			".........a.faa....",
			".........aaaaaaa..",
			"..........aafffa..",
			".........aaaejagg.",
			".......aaeeaebedgg",
			"......afcaaiaeea.a",
			"......acffcaiaa...",
			".....aaaafcaiia...",
			"...ahhhaeaaiea....",
			"..ahaaaaaaaaa.....",
			"..aa.....d..d.....",
			"........aadaad....",
		],
		"pal": {"a": "#092b24", "b": "#10543a", "c": "#1a7849", "d": "#99562b", "e": "#39974b", "f": "#79bd4c", "g": "#e79a38", "h": "#b5d95e", "i": "#e2e98a", "j": "#f7f4d8"}},
	"greenwing_s1": {"own_outline": true, "rows": [
			"..................",
			"..................",
			"..................",
			"..................",
			"..........a.......",
			".........afaa.....",
			"........aafaaaa...",
			".......aaaaaeaaa..",
			"...aaaafccaaeegd..",
			".aahhhacffcaaea...",
			"..aaccaaaaaiiaa...",
			"..aaaaa.aaaaaa....",
			"........aadaad....",
		],
		"pal": {"a": "#092b24", "b": "#10543a", "c": "#1a7849", "d": "#99562b", "e": "#39974b", "f": "#79bd4c", "g": "#e79a38", "h": "#b5d95e", "i": "#e2e98a", "j": "#f7f4d8"}},
	"greenwing_s2": {"own_outline": true, "rows": [
			"..................",
			"..................",
			"..................",
			"..................",
			"..........a.......",
			"........aafaa.....",
			".......aaafaaaa...",
			"......afccaaeaaa..",
			"...aaaacffcaeegd..",
			".aahhhacccaaaea...",
			"..aaccaaaaeiiaa...",
			"..aaaaa.aaaaaa....",
			"........aadaad....",
		],
		"pal": {"a": "#092b24", "b": "#10543a", "c": "#1a7849", "d": "#99562b", "e": "#39974b", "f": "#79bd4c", "g": "#e79a38", "h": "#b5d95e", "i": "#e2e98a", "j": "#f7f4d8"}},
	# the Vine Viper, the user's own (28 Nov: 24 x 16, a ground crawler; overlay `_viper_frame`)
	"viper": {"own_outline": true, "rows": [
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			".................aaa....",
			"................agghaa..",
			"......aaaaa....aaiiiia..",
			".....aagggga...adaaaa...",
			"....agbiiibga.agdia.....",
			"..aagdii.iigaagdii......",
			"..addii...iiggbiia......",
			"..aaaa.....aiiiia.......",
			"........................",
		],
		"pal": {"a": "#1e302c", "b": "#2b563c", "c": "#513245", "d": "#3c8a50", "e": "#bd527c", "f": "#819b73", "g": "#7bbb72", "h": "#ee995b", "i": "#c2cda3", "j": "#e7e2c7"}},
	"viper_i2": {"own_outline": true, "rows": [
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			".................aaa....",
			"................agghaa.e",
			"......aaaaa....aaiiiieee",
			".....aagggga...adaaaa..e",
			"....agbiiibga.agdia.....",
			"..aagdii.iigaagdii......",
			"..addii...iiggbiia......",
			"..aaaa.....aiiiia.......",
			"........................",
		],
		"pal": {"a": "#1e302c", "b": "#2b563c", "c": "#513245", "d": "#3c8a50", "e": "#bd527c", "f": "#819b73", "g": "#7bbb72", "h": "#ee995b", "i": "#c2cda3", "j": "#e7e2c7"}},
	"viper_c1": {"own_outline": true, "rows": [
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			".................aaa....",
			"................agghaa..",
			"............aaaaaiiiia..",
			"..........aagbggdaaaa...",
			"..aaaa...aggiiiiiia.....",
			"..dddaaaagbiia..........",
			"..aiibgggbia............",
			"...aiibiiia.............",
			".....aaaa...............",
		],
		"pal": {"a": "#1e302c", "b": "#2b563c", "c": "#513245", "d": "#3c8a50", "e": "#bd527c", "f": "#819b73", "g": "#7bbb72", "h": "#ee995b", "i": "#c2cda3", "j": "#e7e2c7"}},
	"viper_c2": {"own_outline": true, "rows": [
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			".................aaa....",
			"................agghaa..",
			"........aaaaa..aaiiiia..",
			"......aaggbgaaaadaaaa...",
			".....aagdiiigdgaiia.....",
			"...aagbiiiaiiibdia......",
			"..aaggiia...aiiii.......",
			"..dddiia................",
			"...aaa..................",
		],
		"pal": {"a": "#1e302c", "b": "#2b563c", "c": "#513245", "d": "#3c8a50", "e": "#bd527c", "f": "#819b73", "g": "#7bbb72", "h": "#ee995b", "i": "#c2cda3", "j": "#e7e2c7"}},
	"viper_c3": {"own_outline": true, "rows": [
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			".................aaa....",
			"................agghaa..",
			".....aaaa......aaiiiia..",
			"...aagbggaa....adaaaa...",
			"..aagiiiigga..aaiia.....",
			"..ddiiaaiibgaaadia......",
			"..aaaa...aiiggbii.......",
			"..........aiiibia.......",
			"............aaaa........",
		],
		"pal": {"a": "#1e302c", "b": "#2b563c", "c": "#513245", "d": "#3c8a50", "e": "#bd527c", "f": "#819b73", "g": "#7bbb72", "h": "#ee995b", "i": "#c2cda3", "j": "#e7e2c7"}},
	"viper_c4": {"own_outline": true, "rows": [
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			".................aaa....",
			"................agghaa..",
			"...aaa........aaaiiiia..",
			"..dddgaa.....aaddaaaa...",
			"..aaidbaa...aagiiia.....",
			"...aiibggaaagbbia.......",
			".....aiigggggiia........",
			"......aiiibiiia.........",
			"........aaaaa...........",
		],
		"pal": {"a": "#1e302c", "b": "#2b563c", "c": "#513245", "d": "#3c8a50", "e": "#bd527c", "f": "#819b73", "g": "#7bbb72", "h": "#ee995b", "i": "#c2cda3", "j": "#e7e2c7"}},
	"viper_w1": {"own_outline": true, "rows": [
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"..............aaa.......",
			".............agghaa.....",
			".............aiiiia.....",
			"........afffffaaaa......",
			".......fffgdgbbia.......",
			".......fgggggdidi.......",
			".....daiibgdiiigi.......",
			".....addgiibbdiia.......",
			".....aaiiiiiiiia........",
		],
		"pal": {"a": "#1e302c", "b": "#2b563c", "c": "#513245", "d": "#3c8a50", "e": "#bd527c", "f": "#819b73", "g": "#7bbb72", "h": "#ee995b", "i": "#c2cda3", "j": "#e7e2c7"}},
	"viper_w2": {"own_outline": true, "rows": [
			"........................",
			"................aaa.....",
			"...............agghda...",
			"...............adddda...",
			"..............aadccca...",
			"..............aaafiia...",
			".............aggaaaa....",
			".............adia.......",
			".............gdi........",
			".............gdi........",
			"........afffffgia.......",
			"........ffbbggbia.......",
			"........fggagbidi.......",
			".....daaiidgiiigi.......",
			".....addggiibbiia.......",
			".....aaiiiiiiiia........",
		],
		"pal": {"a": "#1e302c", "b": "#2b563c", "c": "#513245", "d": "#3c8a50", "e": "#bd527c", "f": "#819b73", "g": "#7bbb72", "h": "#ee995b", "i": "#c2cda3", "j": "#e7e2c7"}},
	"viper_l": {"own_outline": true, "rows": [
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"...................aaa..",
			"..................agghda",
			"....aaaaagaaaaaaaaadddda",
			".aaagbggdbbdgdbbdgadccjc",
			"adgdbiiiiiiiiiiiiiaficcc",
			".aiiia.............aiiia",
			"....................aaa.",
			"........................",
			"........................",
		],
		"pal": {"a": "#1e302c", "b": "#2b563c", "c": "#513245", "d": "#3c8a50", "e": "#bd527c", "f": "#819b73", "g": "#7bbb72", "h": "#ee995b", "i": "#c2cda3", "j": "#e7e2c7"}},
	"viper_sp": {"own_outline": true, "rows": [
			"........................",
			"................aaa.....",
			"...............agghda...",
			"...............adddda...",
			"..............aadccjc...",
			"..............aaficcc...",
			".............aggaiiia...",
			".............adiaaaa....",
			".............gdi........",
			".............gdi........",
			"........afffffgia.......",
			"........ffbbggbia.......",
			"........fggagbidi.......",
			".....daaiidgiiigi.......",
			".....addggiibbiia.......",
			".....aaiiiiiiiia........",
		],
		"pal": {"a": "#1e302c", "b": "#2b563c", "c": "#513245", "d": "#3c8a50", "e": "#bd527c", "f": "#819b73", "g": "#7bbb72", "h": "#ee995b", "i": "#c2cda3", "j": "#e7e2c7"}},
	"viper_s": {"own_outline": true, "rows": [
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			".............aaa........",
			".......affffagaaaa......",
			"......ffbdgdaiiiia......",
			"......fbgaaadaaaai......",
			"......iiggggiiaagi......",
			".....ddiiiiiiaaggi......",
			"......dddggdbbdiii......",
			"......aiiiiiiiiia.......",
		],
		"pal": {"a": "#1e302c", "b": "#2b563c", "c": "#513245", "d": "#3c8a50", "e": "#bd527c", "f": "#819b73", "g": "#7bbb72", "h": "#ee995b", "i": "#c2cda3", "j": "#e7e2c7"}},
	"viper_r": {"own_outline": true, "rows": [
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"..................aaa...",
			".................agghaa.",
			".......aaaaa....aaiiiia.",
			".....aaaggbggaaaadaaaa..",
			"..aaagbgiiiidggagdia....",
			".adgdibiiaaiiibbdii.....",
			"..aiiiaa.....aiiia......",
			"........................",
		],
		"pal": {"a": "#1e302c", "b": "#2b563c", "c": "#513245", "d": "#3c8a50", "e": "#bd527c", "f": "#819b73", "g": "#7bbb72", "h": "#ee995b", "i": "#c2cda3", "j": "#e7e2c7"}},
	"viper_sw": {"own_outline": true, "rows": [
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			".................aaa....",
			"................agghaa..",
			"......aaaaa....aaiiiia..",
			".....addgggga..adaaaa...",
			"....agdffddga.addia.....",
			"..aagdiiifddfffdii......",
			"..addiaaiiffiiiiia......",
			"..aaaa..aiiiiaiia.......",
			".........aaa............",
		],
		"pal": {"a": "#1e302c", "b": "#2b563c", "c": "#513245", "d": "#3c8a50", "e": "#bd527c", "f": "#819b73", "g": "#7bbb72", "h": "#ee995b", "i": "#c2cda3", "j": "#e7e2c7"}},
	# the Meadow Hare, the user's own (29 Nov: 16 x 12; overlay `_grazer_frame`)
	"hare": {"own_outline": true, "gap": 0, "rows": [
			"................",
			".......a...a....",
			".......ab.aca...",
			".......abaaca...",
			"........abccaa..",
			"......aabccecda.",
			"....aabccccdda..",
			"...abcccccdda...",
			"..abccbccdda....",
			".adcccbbdcda....",
			"..abcccaaada....",
			"...aaaaa.aaa....",
		],
		"pal": {"a": "#2a2018", "b": "#6a5038", "c": "#9a7a58", "d": "#e8dcc8", "e": "#11100e"}},
	"hare_i2": {"own_outline": true, "gap": 0, "rows": [
			"................",
			"......a....a....",
			"......aba.aca...",
			".......abaaca...",
			"........abccaa..",
			"......aabccecda.",
			"....aabccccdda..",
			"...abcccccdda...",
			"..abccbccdda....",
			".adcccbbdcda....",
			"..abcccaaada....",
			"...aaaaa.aaa....",
		],
		"pal": {"a": "#2a2018", "b": "#6a5038", "c": "#9a7a58", "d": "#e8dcc8", "e": "#11100e"}},
	"hare_h1": {"own_outline": true, "gap": 0, "rows": [
			"................",
			"................",
			"................",
			".........a......",
			".......a.aca....",
			".......abaaca...",
			"....aaaabccaa...",
			"...abccccbccca..",
			"..adccccbccecda.",
			"..abcccbccddda..",
			"...abccccadda...",
			"....aaaaaaaa....",
		],
		"pal": {"a": "#2a2018", "b": "#6a5038", "c": "#9a7a58", "d": "#e8dcc8", "e": "#11100e"}},
	"hare_h2": {"own_outline": true, "gap": 0, "rows": [
			"......a...a.....",
			"......abaaca....",
			".......abccca...",
			"........abccaa..",
			".......abccecda.",
			".....aabcccdda..",
			"....abccccdda...",
			"...abccccdada...",
			"...abccda..ada..",
			"...abda.....aa..",
			"..abda..........",
			".aaaa...........",
		],
		"pal": {"a": "#2a2018", "b": "#6a5038", "c": "#9a7a58", "d": "#e8dcc8", "e": "#11100e"}},
	"hare_h3": {"own_outline": true, "gap": 0, "rows": [
			"................",
			".......aaaa.....",
			"......abbbcaa...",
			".......aacccba..",
			"....aaabccecda..",
			"..adbcccccddda..",
			".abcccccdddca...",
			"abbcaaaaadcaaa..",
			"aaaa.......addda",
			"................",
			"................",
			"................",
		],
		"pal": {"a": "#2a2018", "b": "#6a5038", "c": "#9a7a58", "d": "#e8dcc8", "e": "#11100e"}},
	"hare_h4": {"own_outline": true, "gap": 0, "rows": [
			"................",
			"......aa..a.....",
			"......abaaca....",
			".......abccca...",
			"....aaaabcaa....",
			"...abccccbccaa..",
			"..adccccbccecda.",
			"..abcccccddda...",
			"...abcccaadda...",
			"....aacca.adda..",
			".....aaa..ada...",
			"..........aaaa..",
		],
		"pal": {"a": "#2a2018", "b": "#6a5038", "c": "#9a7a58", "d": "#e8dcc8", "e": "#11100e"}},
	"hare_g1": {"own_outline": true, "gap": 0, "rows": [
			"................",
			"................",
			"................",
			".....aaa........",
			".....abcaa......",
			"......abccaa....",
			"....aaabccaa....",
			"...abccccbccaa..",
			"..adccccbccca...",
			"..abcccbccceca..",
			"...abcccaddcdda.",
			"....aaaaa.aaaa..",
		],
		"pal": {"a": "#2a2018", "b": "#6a5038", "c": "#9a7a58", "d": "#e8dcc8", "e": "#11100e"}},
	"hare_g2": {"own_outline": true, "gap": 0, "rows": [
			"................",
			"................",
			"................",
			".....aaa........",
			".....abcaa......",
			"......abccaa....",
			"....aaabccaa....",
			"...abccccbccaa..",
			"..adccccbccca...",
			"..abcccbccceca..",
			"...abcccaddcbda.",
			"....aaaaa.aaaa..",
		],
		"pal": {"a": "#2a2018", "b": "#6a5038", "c": "#9a7a58", "d": "#e8dcc8", "e": "#11100e"}},
	"hare_a": {"own_outline": true, "gap": 0, "rows": [
			"........a...a...",
			"........abaaca..",
			"........abaaca..",
			".........abccaa.",
			"........abccecda",
			"........abccdda.",
			".......abccdda..",
			"......abccddda..",
			".....abccdada...",
			"....adccbcaa....",
			".....abccdada...",
			"......aaaaaaa...",
		],
		"pal": {"a": "#2a2018", "b": "#6a5038", "c": "#9a7a58", "d": "#e8dcc8", "e": "#11100e"}},
	"hare_r1": {"own_outline": true, "gap": 0, "rows": [
			"................",
			"................",
			"................",
			"................",
			".....aaaaa......",
			"....abbbcaa.....",
			"....aaccccbaa...",
			"...abccccbccaa..",
			"..adccccbccbca..",
			"..abcccbccddda..",
			"...abcccaddddda.",
			"....aaaaaaaaaa..",
		],
		"pal": {"a": "#2a2018", "b": "#6a5038", "c": "#9a7a58", "d": "#e8dcc8", "e": "#11100e"}},
	"hare_r2": {"own_outline": true, "gap": 0, "rows": [
			"................",
			"................",
			"................",
			"................",
			".....aaaaa......",
			"....abbbcaa.....",
			"....aaccccbaa...",
			"..abcccccbccaa..",
			"..adccccbccbca..",
			"..abcccbccddda..",
			"...abcccaddddda.",
			"....aaaaaaaaaa..",
		],
		"pal": {"a": "#2a2018", "b": "#6a5038", "c": "#9a7a58", "d": "#e8dcc8", "e": "#11100e"}},
	# the Snow Hare, the user's own (29 Nov: 16 x 12, the Meadow Hare's frames in its colours; overlay `_grazer_frame`)
	"snowhare": {"own_outline": true, "gap": 0, "rows": [
			"................",
			".......a...a....",
			".......ab.aca...",
			".......abaaca...",
			"........abccaa..",
			"......aabccecda.",
			"....aabccccdda..",
			"...abcccccdda...",
			"..abccbccdda....",
			".adcccbbdcda....",
			"..abcccaaada....",
			"...aaaaa.aaa....",
		],
		"pal": {"a": "#4a5460", "b": "#a8b4c0", "c": "#e8eef2", "d": "#ffffff", "e": "#1a1a1a"}},
	"snowhare_i2": {"own_outline": true, "gap": 0, "rows": [
			"................",
			"......a....a....",
			"......aba.aca...",
			".......abaaca...",
			"........abccaa..",
			"......aabccecda.",
			"....aabccccdda..",
			"...abcccccdda...",
			"..abccbccdda....",
			".adcccbbdcda....",
			"..abcccaaada....",
			"...aaaaa.aaa....",
		],
		"pal": {"a": "#4a5460", "b": "#a8b4c0", "c": "#e8eef2", "d": "#ffffff", "e": "#1a1a1a"}},
	"snowhare_h1": {"own_outline": true, "gap": 0, "rows": [
			"................",
			"................",
			"................",
			".........a......",
			".......a.aca....",
			".......abaaca...",
			"....aaaabccaa...",
			"...abccccbccca..",
			"..adccccbccecda.",
			"..abcccbccddda..",
			"...abccccadda...",
			"....aaaaaaaa....",
		],
		"pal": {"a": "#4a5460", "b": "#a8b4c0", "c": "#e8eef2", "d": "#ffffff", "e": "#1a1a1a"}},
	"snowhare_h2": {"own_outline": true, "gap": 0, "rows": [
			"......a...a.....",
			"......abaaca....",
			".......abccca...",
			"........abccaa..",
			".......abccecda.",
			".....aabcccdda..",
			"....abccccdda...",
			"...abccccdada...",
			"...abccda..ada..",
			"...abda.....aa..",
			"..abda..........",
			".aaaa...........",
		],
		"pal": {"a": "#4a5460", "b": "#a8b4c0", "c": "#e8eef2", "d": "#ffffff", "e": "#1a1a1a"}},
	"snowhare_h3": {"own_outline": true, "gap": 0, "rows": [
			"................",
			".......aaaa.....",
			"......abbbcaa...",
			".......aacccba..",
			"....aaabccecda..",
			"..adbcccccddda..",
			".abcccccdddca...",
			"abbcaaaaadcaaa..",
			"aaaa.......addda",
			"................",
			"................",
			"................",
		],
		"pal": {"a": "#4a5460", "b": "#a8b4c0", "c": "#e8eef2", "d": "#ffffff", "e": "#1a1a1a"}},
	"snowhare_h4": {"own_outline": true, "gap": 0, "rows": [
			"................",
			"......aa..a.....",
			"......abaaca....",
			".......abccca...",
			"....aaaabcaa....",
			"...abccccbccaa..",
			"..adccccbccecda.",
			"..abcccccddda...",
			"...abcccaadda...",
			"....aacca.adda..",
			".....aaa..ada...",
			"..........aaaa..",
		],
		"pal": {"a": "#4a5460", "b": "#a8b4c0", "c": "#e8eef2", "d": "#ffffff", "e": "#1a1a1a"}},
	"snowhare_g1": {"own_outline": true, "gap": 0, "rows": [
			"................",
			"................",
			"................",
			".....aaa........",
			".....abcaa......",
			"......abccaa....",
			"....aaabccaa....",
			"...abccccbccaa..",
			"..adccccbccca...",
			"..abcccbccceca..",
			"...abcccaddcdda.",
			"....aaaaa.aaaa..",
		],
		"pal": {"a": "#4a5460", "b": "#a8b4c0", "c": "#e8eef2", "d": "#ffffff", "e": "#1a1a1a"}},
	"snowhare_g2": {"own_outline": true, "gap": 0, "rows": [
			"................",
			"................",
			"................",
			".....aaa........",
			".....abcaa......",
			"......abccaa....",
			"....aaabccaa....",
			"...abccccbccaa..",
			"..adccccbccca...",
			"..abcccbccceca..",
			"...abcccaddcbda.",
			"....aaaaa.aaaa..",
		],
		"pal": {"a": "#4a5460", "b": "#a8b4c0", "c": "#e8eef2", "d": "#ffffff", "e": "#1a1a1a"}},
	"snowhare_a": {"own_outline": true, "gap": 0, "rows": [
			"........a...a...",
			"........abaaca..",
			"........abaaca..",
			".........abccaa.",
			"........abccecda",
			"........abccdda.",
			".......abccdda..",
			"......abccddda..",
			".....abccdada...",
			"....adccbcaa....",
			".....abccdada...",
			"......aaaaaaa...",
		],
		"pal": {"a": "#4a5460", "b": "#a8b4c0", "c": "#e8eef2", "d": "#ffffff", "e": "#1a1a1a"}},
	"snowhare_r1": {"own_outline": true, "gap": 0, "rows": [
			"................",
			"................",
			"................",
			"................",
			".....aaaaa......",
			"....abbbcaa.....",
			"....aaccccbaa...",
			"...abccccbccaa..",
			"..adccccbccbca..",
			"..abcccbccddda..",
			"...abcccaddddda.",
			"....aaaaaaaaaa..",
		],
		"pal": {"a": "#4a5460", "b": "#a8b4c0", "c": "#e8eef2", "d": "#ffffff", "e": "#1a1a1a"}},
	"snowhare_r2": {"own_outline": true, "gap": 0, "rows": [
			"................",
			"................",
			"................",
			"................",
			".....aaaaa......",
			"....abbbcaa.....",
			"....aaccccbaa...",
			"..abcccccbccaa..",
			"..adccccbccbca..",
			"..abcccbccddda..",
			"...abcccaddddda.",
			"....aaaaaaaaaa..",
		],
		"pal": {"a": "#4a5460", "b": "#a8b4c0", "c": "#e8eef2", "d": "#ffffff", "e": "#1a1a1a"}},
	# the Glade Deer, the user's own (29 Nov: 24 x 29; overlay `_grazer_frame`)
	"deer": {"own_outline": true, "gap": 0, "rows": [
			"........................",
			"........................",
			"..............e...e..e..",
			"..............e...e..e..",
			"..............eee.eeee..",
			"............bbddeee..b..",
			".............bddde.bbb..",
			".............bbbfdbccb..",
			"................bdddb...",
			"................bddab...",
			"...............bdddffbbb",
			"...............bfdfffffb",
			"..............bdfddbfbbb",
			".............bddffb.b...",
			".......bbbbb.bdfffb.....",
			"..bbbbbcccccbddffb......",
			"..bddcffdfdddddffb......",
			".bfddddddddfddfffb......",
			"..bbcdddfdddcdfffb......",
			"....bcdfffffcdffb.......",
			".....cddffffcddbb.......",
			".....bddbbbbbcdcc.......",
			".....bd..c...bd.c.......",
			"....bdd.cc...bd.c.......",
			"....bd..c....bd.c.......",
			"....bdd.c....bd.cc......",
			".....bd.cc...bd..c......",
			".....bd..c...bd..c......",
			"......bb.b....bb.b......",
		],
		"pal": {"a": "#17130f", "b": "#3a2414", "c": "#7a5a3a", "d": "#a0683a", "e": "#c39b68", "f": "#e8d0a8"}},
	"deer_i2": {"own_outline": true, "gap": 0, "rows": [
			"........................",
			"........................",
			"..............e...e..e..",
			"..............e...e..e..",
			"..............eee.eeee..",
			"............bbddeee..b..",
			".............bddde.bbb..",
			".............bbbfdbccb..",
			"................bdddb...",
			"................bddab...",
			"..b............bdddffbbb",
			".bfb...........bfdfffffb",
			".bdb..........bdfddbfbbb",
			"..bfb........bddffb.b...",
			"..bdb..bbbbb.bdfffb.....",
			"..bbbbbcccccbddffb......",
			"..bddcffdfdddddffb......",
			"..bddddddddfddfffb......",
			"..bbcdddfdddcdfffb......",
			"....bcdfffffcdffb.......",
			".....cddffffcddbb.......",
			".....bddbbbbbcdcc.......",
			".....bd..c...bd.c.......",
			"....bdd.cc...bd.c.......",
			"....bd..c....bd.c.......",
			"....bdd.c....bd.cc......",
			".....bd.cc...bd..c......",
			".....bd..c...bd..c......",
			"......bb.b....bb.b......",
		],
		"pal": {"a": "#17130f", "b": "#3a2414", "c": "#7a5a3a", "d": "#a0683a", "e": "#c39b68", "f": "#e8d0a8"}},
	"deer_w1": {"own_outline": true, "gap": 0, "rows": [
			"........................",
			"........................",
			"..............e...e..e..",
			"..............e...e..e..",
			"..............eee.eeee..",
			"............bbddeee..b..",
			".............bddde.bbb..",
			".............bbbfdbccb..",
			"................bdddb...",
			"................bddab...",
			"...............bdddffbbb",
			"...............bfdfffffb",
			"..............bdfddbfbbb",
			".............bddffb.b...",
			".......bbbbb.bdfffb.....",
			"..bbbbbcccccbddffb......",
			"..bddcffdfdddddffb......",
			".bfddddddddfddfffb......",
			"..bbcdddfdddcddffb......",
			"....bcddfffffcdfb.......",
			".....bcddffffcdbb.......",
			"......cddbbbbcddc.......",
			"......bdcc...bddc.......",
			".....bddc....bd.c.......",
			".....bddc....bd.c.......",
			"......bd......bbc.......",
			"......bdd.......c.......",
			"......cbd.......c.......",
			"......b.bb......b.......",
		],
		"pal": {"a": "#17130f", "b": "#3a2414", "c": "#7a5a3a", "d": "#a0683a", "e": "#c39b68", "f": "#e8d0a8"}},
	"deer_w2": {"own_outline": true, "gap": 0, "rows": [
			"........................",
			"..............e...e..e..",
			"..............e...e..e..",
			"..............eee.eeee..",
			"............bbddeee..b..",
			".............bddde.bbb..",
			".............bbbfdbccb..",
			"................bdddb...",
			"................bddab...",
			"...............bdddffbbb",
			"...............bfdfffffb",
			"..............bdfddbfbbb",
			".............bddffb.b...",
			".......bbbbb.bdfffb.....",
			"..bbbbbcccccbddffb......",
			"..bddcffdfdddddffb......",
			".bfddddddddfddfffb......",
			"..bbcdddfdddcdfffb......",
			"....bcdfffffcdffb.......",
			".....cddffffcddbb.......",
			".....bddbbbbbcdc........",
			".....bd.cc...bdc........",
			"....bdd.c....bdc........",
			"....bd..c....bdd........",
			"....bdd.c.....bd........",
			".....bd.b.....bdd.......",
			".....bd.......cbd.......",
			".....bd.......cbd.......",
			"......bb......b.bb......",
		],
		"pal": {"a": "#17130f", "b": "#3a2414", "c": "#7a5a3a", "d": "#a0683a", "e": "#c39b68", "f": "#e8d0a8"}},
	"deer_w3": {"own_outline": true, "gap": 0, "rows": [
			"........................",
			"........................",
			"..............e...e..e..",
			"..............e...e..e..",
			"..............eee.eeee..",
			"............bbddeee..b..",
			".............bddde.bbb..",
			".............bbbfdbccb..",
			"................bdddb...",
			"................bddab...",
			"...............bdddffbbb",
			"...............bfdfffffb",
			"..............bdfddbfbbb",
			".............bddffb.b...",
			".......bbbbb.bdfffb.....",
			"..bbbbbcccccbddffb......",
			"..bddcffdfdddddffb......",
			".bfddddddddfddfffb......",
			"..bbcdddfdddcdfffb......",
			"....cddfffffcdffb.......",
			".....cdfffffcddbbc......",
			"....bddbbbbbbcd..cc.....",
			"....bd....c..bd..cc.....",
			"...bdd...cc..bd.cc......",
			"...bd....c...bd.c.......",
			"...bd....cc..bd.b.......",
			"...bd.....c..bd.........",
			"...bd.....c..bd.........",
			"....bb....b...bb........",
		],
		"pal": {"a": "#17130f", "b": "#3a2414", "c": "#7a5a3a", "d": "#a0683a", "e": "#c39b68", "f": "#e8d0a8"}},
	"deer_w4": {"own_outline": true, "gap": 0, "rows": [
			"........................",
			"..............e...e..e..",
			"..............e...e..e..",
			"..............eee.eeee..",
			"............bbddeee..b..",
			".............bddde.bbb..",
			".............bbbfdbccb..",
			"................bdddb...",
			"................bddab...",
			"...............bdddffbbb",
			"...............bfdfffffb",
			"..............bdfddbfbbb",
			".............bddffb.b...",
			".......bbbbb.bdfffb.....",
			"..bbbbbcccccbddffb......",
			"..bddcffdfdddddffb......",
			".bfddddddddfddfffb......",
			"..bbcdddfdddcdfffb......",
			"....bcddffffcdffb.......",
			".....bcddfffcdbbb.......",
			"......cddbbbcd..c.......",
			"....bdddcc..bd..cc......",
			"....bdd.c...bd...c......",
			".....bdcc...bd...c......",
			".....bdc...bdd...cc.....",
			"......bbc..bd.....c.....",
			"........c..bd.....c.....",
			"........c..bd.....c.....",
			"........b...bb....b.....",
		],
		"pal": {"a": "#17130f", "b": "#3a2414", "c": "#7a5a3a", "d": "#a0683a", "e": "#c39b68", "f": "#e8d0a8"}},
	"deer_h1": {"own_outline": true, "gap": 0, "rows": [
			"........................",
			"........................",
			"........................",
			"..............e...e..e..",
			"..............e...e..e..",
			"..............eee.eeee..",
			"............bbddeee..b..",
			".............bddde.bbb..",
			".............bbbfdbccb..",
			"................bdddb...",
			"................bddab...",
			"...............bdddffbbb",
			"...............bfdfffffb",
			"..............bdfddbfbbb",
			"..............bdffb.b...",
			".............bdfffb.....",
			".......bbbbb.bdffb......",
			"..bbbbbcccccbddffb......",
			"..bddcffdfddddfffb......",
			".bfddddddddfddfffb......",
			"..bbcdddfdddcddfb.......",
			"....bcddfffffcddbc......",
			".....bcddfffffcddc......",
			"......cddbbbbbbddc......",
			".....bdd.cc..bdd.b......",
			".....bdd.cc...bb........",
			"......bdd.cc............",
			".......bd..c............",
			"........bb.b............",
		],
		"pal": {"a": "#17130f", "b": "#3a2414", "c": "#7a5a3a", "d": "#a0683a", "e": "#c39b68", "f": "#e8d0a8"}},
	"deer_h2": {"own_outline": true, "gap": 0, "rows": [
			"........................",
			"..............e...e..e..",
			"..............e...e..e..",
			"..............eee.eeee..",
			"............bbddeee..b..",
			".............bddde.bbb..",
			".............bbbfdbccb..",
			"................bdddb...",
			"................bddab...",
			"................bddffbbb",
			"...............bfdfffffb",
			"...............bfddbfbbb",
			"........bbbbbb.bffb.b...",
			"...bbbbbccccccbfffb.....",
			"...bddcffdfddddfffb.....",
			"..bfddddddddfddfffb.....",
			"...bbcdddfdddcddffb.....",
			".....cddffffffcddfbc....",
			"......cdfffffffcddbc....",
			".....bddbbbbbbbcddc.....",
			"....bddcc......bd.c.....",
			"...bdd.c.......bd.b.....",
			"..bdd.cc........bb......",
			".bdd.cc.................",
			".bd..c..................",
			".bd.cc..................",
			"bdd.c...................",
			"bd..b...................",
			".bb.....................",
		],
		"pal": {"a": "#17130f", "b": "#3a2414", "c": "#7a5a3a", "d": "#a0683a", "e": "#c39b68", "f": "#e8d0a8"}},
	"deer_h3": {"own_outline": true, "gap": 0, "rows": [
			"........................",
			"..............e...e..e..",
			"..............e...e..e..",
			"..............eee.eeee..",
			"............bbddeee..b..",
			".............bddde.bbb..",
			".............bbbfdbccb..",
			"................bdddb...",
			"................bddab...",
			"...............bdddffbbb",
			"........bbbbbb.bfdfffffb",
			"...bbbbbccccccbdfddbfbbb",
			"...bddcffdfdddddffb.b...",
			"..bfddddddddfddfffb.....",
			"...bbcdddfddddcddfb.....",
			"....bddffffffffcddbcc...",
			"....bdbfffffffffcdd.ccc.",
			"...bddcbbbbbbbbb.bdd..c.",
			".bdddcc...........bdddd.",
			".bd.cc...............bd.",
			"bdd.c.................bb",
			"bd..b...................",
			".bb.....................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
		],
		"pal": {"a": "#17130f", "b": "#3a2414", "c": "#7a5a3a", "d": "#a0683a", "e": "#c39b68", "f": "#e8d0a8"}},
	"deer_h4": {"own_outline": true, "gap": 0, "rows": [
			"........................",
			"........................",
			"........................",
			"........................",
			"..............e...e..e..",
			"..............e...e..e..",
			"..............eee.eeee..",
			"............bbddeee..b..",
			".............bddde.bbb..",
			".............bbbfdbccb..",
			"................bdddb...",
			"................bddab...",
			"..............bbdddffbbb",
			".......bbbbbb.bdfdfffffb",
			"..bbbbbccccccbddfddbfbbb",
			"..bddcffdfddddddffb.b...",
			".bfddddddddfdddfffb.....",
			"..bbcdddfddddddffb......",
			"....bcddfffffcdffb......",
			".....bcddffffcdbbb......",
			"......cddbbbbcdd.c......",
			".....bdd.cc...bd.cc.....",
			".....bdd.c....bd..c.....",
			"......bd.cc...bdd.c.....",
			".......bb.c....bd.cc....",
			"..........b....bd..cc...",
			"...............bdd..c...",
			"................bd..c...",
			".................bb.b...",
		],
		"pal": {"a": "#17130f", "b": "#3a2414", "c": "#7a5a3a", "d": "#a0683a", "e": "#c39b68", "f": "#e8d0a8"}},
	"deer_g1": {"own_outline": true, "gap": 0, "rows": [
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			".......bbbbb............",
			"..bbbbbcccccbb..........",
			"..bddcffdfddddbbb..e....",
			".bfddddddddfddddb.ee....",
			"..bbcdddfddddddfdbe.....",
			"....bcdffffcddddfde.....",
			".....cddfffcddfdfdeeee..",
			".....bddbbcdddfdfdeeee..",
			".....bd..cbd.bdddb...eee",
			".....bd.ccbd.bddddb..ee.",
			"....bdd.c.bdbdfdadbbb...",
			"....bd..c.bdbdffdb.b....",
			"....bdd.c.bd.bffb.......",
			".....bd.ccbd.bffb.......",
			".....bd..cbd.cbfbb......",
			"......bb.b.bbb.b........",
		],
		"pal": {"a": "#17130f", "b": "#3a2414", "c": "#7a5a3a", "d": "#a0683a", "e": "#c39b68", "f": "#e8d0a8"}},
	"deer_g2": {"own_outline": true, "gap": 0, "rows": [
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			".......bbbbb............",
			"..bbbbbcccccbb..........",
			"..bddcffdfddddbbb..e....",
			".bfddddddddfddddb.ee....",
			"..bbcdddfddddddfdbe.....",
			"....bcdffffcddddfde.....",
			".....cddfffcddfdfdeeee..",
			".....bddbbcdddfdfdeeee..",
			".....bd..cbd.bdddb...eee",
			".....bd.ccbd.bddddb..ee.",
			"....bdd.c.bdbdfdadbbb...",
			"....bd..c.bdbdffdb.b....",
			"....bdd.c.bd.bffb.......",
			".....bd.ccbd.bffb.......",
			".....bd..cbd.cbfbcf.....",
			"......bb.b.bbb.b........",
		],
		"pal": {"a": "#17130f", "b": "#3a2414", "c": "#7a5a3a", "d": "#a0683a", "e": "#c39b68", "f": "#e8d0a8"}},
	"deer_a": {"own_outline": true, "gap": 0, "rows": [
			"........................",
			"..............e...e..e..",
			"..............e...e..e..",
			"..............bee.eebe..",
			"..............bddeecb...",
			".............bddde.bcb..",
			"..............bbfdbcb...",
			"................bdddb...",
			"................bddab...",
			"...............bdddffbbb",
			"...............bfdfffffb",
			"..............bdfddbfbbb",
			"..............bdffb.b...",
			".............bdfffb.....",
			".......bbbbb.bdffb......",
			"..bbbbbcccccbddffb......",
			"..bddcffdfddddfffb......",
			".bfddddddddfddfffb......",
			"..bbcdddfdddcdffb.......",
			"....bcdfffffcdffb.......",
			".....cddffffcddbb.......",
			".....bddbbbbbcdcc.......",
			".....bd..c...bd.c.......",
			"....bdd.cc...bd.c.......",
			"....bd..c....bd.c.......",
			"....bdd.c....bd.cc......",
			".....bd.cc...bd..c......",
			".....bd..c...bd..c......",
			"......bb.b....bb.b......",
		],
		"pal": {"a": "#17130f", "b": "#3a2414", "c": "#7a5a3a", "d": "#a0683a", "e": "#c39b68", "f": "#e8d0a8"}},
	"deer_r1": {"own_outline": true, "gap": 0, "rows": [
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"..............e...e..e..",
			"..............e...e..e..",
			"..............eee.eeee..",
			"............bbddeee..b..",
			".............bddde.bbb..",
			".............bbbfdbccb..",
			"................bdddb...",
			"................bddab...",
			"...............bdddffbbb",
			"...............bfdfffffb",
			"..............bdfddbfbbb",
			".......bbbbbb.bdffb.b...",
			"..bbbbbccccccbdfffb.....",
			"..bddcffdfdddcdfffb.....",
			".bfdcddddddfcddffb......",
			"..bbdcddddffcdddfb......",
			"....bbfffbbfffcddd......",
			"......bbbbbbbbb..bb.....",
		],
		"pal": {"a": "#17130f", "b": "#3a2414", "c": "#7a5a3a", "d": "#a0683a", "e": "#c39b68", "f": "#e8d0a8"}},
	"deer_r2": {"own_outline": true, "gap": 0, "rows": [
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"........................",
			"..............e...e..e..",
			"..............e...e..e..",
			"..............eee.eeee..",
			"............bbddeee..b..",
			".............bddde.bbb..",
			".............bbbfdbccb..",
			"................bdddb...",
			"................bddab...",
			"...............bdddffbbb",
			"..............bdfdfffffb",
			".......bbbbbb.bdfddbfbbb",
			"..bbbbbccccccbddffb.b...",
			"..bddcffdfdddddfffb.....",
			".bfddddddddfdcdfffb.....",
			"..bbcdddfdddcddffb......",
			"....bcddddffcdddfb......",
			".....bfffbbfffcddd......",
			"......bbbbbbbbb..bb.....",
		],
		"pal": {"a": "#17130f", "b": "#3a2414", "c": "#7a5a3a", "d": "#a0683a", "e": "#c39b68", "f": "#e8d0a8"}},
	# the Cave Crawler, the user's own (29 Nov: 30 x 11; overlay `_charger_frame`)
	"crawler": {"own_outline": true, "gap": 0, "rows": [
			"..............................",
			"...............f..............",
			"............f..f..f..f........",
			"............f.afa.f..f........",
			"...........afacccacaafaaaaa...",
			".........aaccgccccccgcccccgaa.",
			"........abcbcccccgccccbcccccea",
			"...aaaaabccbceeeeeeeeeebceeeaa",
			"aaacccccaaabcaaaaaaaaaabcaaa..",
			"...aaaaa...ac....c....cac.....",
			"............ce...cb...cbce....",
		],
		"pal": {"a": "#1a1a20", "b": "#34343c", "c": "#4a4a52", "d": "#3b806c", "e": "#7a7a84", "f": "#a1a1ad", "g": "#7affd0"}},
	"crawler_i2": {"own_outline": true, "gap": 0, "rows": [
			"..............................",
			"...............f..............",
			"............f..f..f..f........",
			"............f.afa.f..f........",
			"...........afacccacaafaaaaa...",
			".........aaccgccccccgcccccgaa.",
			"aa.....aabcbcccccgccccbcccccea",
			"aaaaaaabbccbceeeeeeeeeebceeeaa",
			"...aaaacaaabcaaaaaaaaaabcaaa..",
			".......a...ac....c....cac.....",
			"............ce...cb...cbce....",
		],
		"pal": {"a": "#1a1a20", "b": "#34343c", "c": "#4a4a52", "d": "#3b806c", "e": "#7a7a84", "f": "#a1a1ad", "g": "#7affd0"}},
	"crawler_w1": {"own_outline": true, "gap": 0, "rows": [
			"..............................",
			"...............f..............",
			"............f..f..f..f........",
			"............f.afa.f..f........",
			"...........afacccacaafaaaaa...",
			".........aaccgccccccgcccccgaa.",
			"........abccbccccgccccbcccccea",
			"...aaaaabcccbceeeeeeeeebceeeaa",
			"aaacccccaaaabcccaaaaaaabcaaa..",
			"...aaaaa......ac.......cce....",
			"..............cce......cb.....",
		],
		"pal": {"a": "#1a1a20", "b": "#34343c", "c": "#4a4a52", "d": "#3b806c", "e": "#7a7a84", "f": "#a1a1ad", "g": "#7affd0"}},
	"crawler_w2": {"own_outline": true, "gap": 0, "rows": [
			"..............................",
			"...............f..............",
			"............f..f..f..f........",
			"............f.afa.f..f........",
			"...........afacccacaafaaaaa...",
			".........aaccgccccccgcccccgaa.",
			"aa.....aabcbcccccgccccbcccccea",
			"aaaaaaabbccbceeeeeeeeeebceeeaa",
			"...aaaacaaabccaacaaaaaabccca..",
			".......a....ac..cb...c...ac...",
			".............ce......cb...ce..",
		],
		"pal": {"a": "#1a1a20", "b": "#34343c", "c": "#4a4a52", "d": "#3b806c", "e": "#7a7a84", "f": "#a1a1ad", "g": "#7affd0"}},
	"crawler_w3": {"own_outline": true, "gap": 0, "rows": [
			"..............................",
			"...............f..............",
			"............f..f..f..f........",
			"............f.afa.f..f........",
			"...........afacccacaafaaaaa...",
			".........aaccgccccccgcccccgaa.",
			"aa.....aabcbcccccgccccbcccccea",
			"aaaaaaabbccbceeeeeeeeeebceeeaa",
			"...aaaacaabccaaaaaaaaaabcaaa..",
			".......a..ac.....bc....ac.....",
			"...........ce.....cb....ce....",
		],
		"pal": {"a": "#1a1a20", "b": "#34343c", "c": "#4a4a52", "d": "#3b806c", "e": "#7a7a84", "f": "#a1a1ad", "g": "#7affd0"}},
	"crawler_w4": {"own_outline": true, "gap": 0, "rows": [
			"..............................",
			"...............f..............",
			"............f..f..f..f........",
			"............f.afa.f..f........",
			"...........afacccacaafaaaaa...",
			".........aaccgccccccgcccccgaa.",
			"........abcbcccccgcccbccccccea",
			"...aaaaabccbceeeeeeeebccceeeaa",
			"aaacccccaaabccaaaaaaabcaaaaa..",
			"...aaaaa.....ce.c....ac..c....",
			"................cb....ce.cb...",
		],
		"pal": {"a": "#1a1a20", "b": "#34343c", "c": "#4a4a52", "d": "#3b806c", "e": "#7a7a84", "f": "#a1a1ad", "g": "#7affd0"}},
	"crawler_wu": {"own_outline": true, "gap": 0, "rows": [
			"...............f..............",
			"...............f..f...........",
			"............f.afa.f...........",
			"............facccafa.f........",
			"........aaaafcccgcca.f........",
			"......aa...acgccccccafaaaa....",
			"......a...abcccccccgcccccgaa..",
			".....aa..acbceeeeeeeebcccccea.",
			"......aaacbbccaaaaaeaabceeeaa.",
			"......aaaaa.ac..c..a.cbcaaa...",
			".............ce.cb...cbce.....",
		],
		"pal": {"a": "#1a1a20", "b": "#34343c", "c": "#4a4a52", "d": "#3b806c", "e": "#7a7a84", "f": "#a1a1ad", "g": "#7affd0"}},
	"crawler_c1": {"own_outline": true, "gap": 0, "rows": [
			"..............................",
			"..............................",
			"...............f..............",
			"...........f...f...f..f.......",
			"...........f..afa..f..f.......",
			"..........afaacccaacaafaaaa...",
			".........acccgcccgcccgccccgaa.",
			"....aaaaaccbcccccccccccbccccea",
			"aaaacccccccbccceeeeeeeebcceeaa",
			".aaaaaaaaaaaabcccaaaaaaaceca..",
			"...............ceb........cb..",
		],
		"pal": {"a": "#1a1a20", "b": "#34343c", "c": "#4a4a52", "d": "#3b806c", "e": "#7a7a84", "f": "#a1a1ad", "g": "#7affd0"}},
	"crawler_c2": {"own_outline": true, "gap": 0, "rows": [
			"..............................",
			"..............................",
			"...............f..............",
			"...........f...f...f..f.......",
			"...........f..afa..f..f.......",
			"..........afaacccaacaafaaaa...",
			".........acccgcccgcccgccccgaa.",
			"....aaaaacbccccccccccccbccccea",
			"aaaaccccccbcceeeeeeeeeecbcccaa",
			".aaaaaaaaaabcacaaaaaaaaacabc..",
			"............cecb........cb.ce.",
		],
		"pal": {"a": "#1a1a20", "b": "#34343c", "c": "#4a4a52", "d": "#3b806c", "e": "#7a7a84", "f": "#a1a1ad", "g": "#7affd0"}},
	"crawler_c3": {"own_outline": true, "gap": 0, "rows": [
			"..............................",
			"..............................",
			"...............f..............",
			"...........f...f...f..f.......",
			"...........f..afa..f..f.......",
			"..........afaacccaacaafaaaa...",
			".........acccgcccgcccgccccgaa.",
			"....aaaaacbccccccccccccbccccea",
			"aaaaccccccbccceeeeeeeeebcceeaa",
			".aaaaaaaaaaaaceaaaaaaacbcaaa..",
			"......................cbce....",
		],
		"pal": {"a": "#1a1a20", "b": "#34343c", "c": "#4a4a52", "d": "#3b806c", "e": "#7a7a84", "f": "#a1a1ad", "g": "#7affd0"}},
	"crawler_c4": {"own_outline": true, "gap": 0, "rows": [
			"..............................",
			"..............................",
			"...............f..............",
			"...........f...f...f..f.......",
			"...........f..afa..f..f.......",
			"..........afaacccaacaafaaaa...",
			".........acccgcccgcccgccccgaa.",
			"....aaaaaccbccccccccccbcccccea",
			"aaaacccccccbcccceeeeebccceeeaa",
			".aaaaaaaaaaaaabccacaabcaaaaa..",
			"................cecb..ce......",
		],
		"pal": {"a": "#1a1a20", "b": "#34343c", "c": "#4a4a52", "d": "#3b806c", "e": "#7a7a84", "f": "#a1a1ad", "g": "#7affd0"}},
	"crawler_r": {"own_outline": true, "gap": 0, "rows": [
			"..............................",
			"..............................",
			"..............f..f............",
			"...........f..f..f..f.aaaa....",
			"...........faacaacaafacccgaa..",
			"..........acccccgccccccccccea.",
			"..........abcccccccgccbcceeaa.",
			"....aaaaaacbceeeeeeeeecbcaa...",
			"aaaaccccccbbcccaaaaaaaaaccc...",
			".aaaaaaaaaa..ac..c......cacc..",
			"..............ce.cb.....cb.ce.",
		],
		"pal": {"a": "#1a1a20", "b": "#34343c", "c": "#4a4a52", "d": "#3b806c", "e": "#7a7a84", "f": "#a1a1ad", "g": "#7affd0"}},
	"crawler_s": {"own_outline": true, "gap": 0, "rows": [
			"..............................",
			"..............................",
			"..............f...............",
			"...........f..f..f............",
			"...........faacaaca.f.........",
			".........aaccccccccafaa.......",
			"......aaacccdcccdccccccaa.....",
			"......abcccccccccccdccccdda...",
			".....acbbbeeeeeeeeeebbbcccea..",
			"......acebbbbbbbbbbbbcceeeaa..",
			".......aaaaaaaaaaaaaaaaaaa....",
		],
		"pal": {"a": "#1a1a20", "b": "#34343c", "c": "#4a4a52", "d": "#3b806c", "e": "#7a7a84", "f": "#a1a1ad", "g": "#7affd0"}},
	# the Reed Frog, the user's own (29 Nov: 8 x 7; overlay `_hopper_frame`)
	"reedfrog": {"own_outline": true, "gap": 0, "rows": [
			".....bb.",
			"....beac",
			"..bbdddb",
			".bdeddfb",
			"bddcdfb.",
			"bdcbdcb.",
			"bddb.dfb",
		],
		"pal": {"a": "#101b13", "b": "#23331a", "c": "#36782a", "d": "#5aa83a", "e": "#dcc94f", "f": "#f0e5a2"}},
	"reedfrog_i2": {"own_outline": true, "gap": 0, "rows": [
			".....bb.",
			"....beac",
			"..bbdddb",
			".bdeddfb",
			"bddcdffb",
			"bdcbdcb.",
			"bddb.dfb",
		],
		"pal": {"a": "#101b13", "b": "#23331a", "c": "#36782a", "d": "#5aa83a", "e": "#dcc94f", "f": "#f0e5a2"}},
	"reedfrog_k1": {"own_outline": true, "gap": 0, "rows": [
			".....bb.",
			"....beac",
			"..bbdddb",
			".bdedffb",
			"bddcfffb",
			"bdcbdffb",
			"bddbbdfb",
		],
		"pal": {"a": "#101b13", "b": "#23331a", "c": "#36782a", "d": "#5aa83a", "e": "#dcc94f", "f": "#f0e5a2"}},
	"reedfrog_k2": {"own_outline": true, "gap": 0, "rows": [
			".....bb.",
			"....beac",
			"..bbdddb",
			".bdeddfb",
			"bddcdffb",
			"bdcbdfb.",
			"bddb.dfb",
		],
		"pal": {"a": "#101b13", "b": "#23331a", "c": "#36782a", "d": "#5aa83a", "e": "#dcc94f", "f": "#f0e5a2"}},
	"reedfrog_c": {"own_outline": true, "gap": 0, "rows": [
			"........",
			"........",
			".....bb.",
			"..bbbeac",
			".bdedddb",
			"bddcdfb.",
			"bddbbdfb",
		],
		"pal": {"a": "#101b13", "b": "#23331a", "c": "#36782a", "d": "#5aa83a", "e": "#dcc94f", "f": "#f0e5a2"}},
	"reedfrog_h1": {"own_outline": true, "gap": 0, "rows": [
			".....bb.",
			"...bbeac",
			"..bddddb",
			".bdedffb",
			"bdcbdfb.",
			"ddb.ddb.",
			"db...db.",
		],
		"pal": {"a": "#101b13", "b": "#23331a", "c": "#36782a", "d": "#5aa83a", "e": "#dcc94f", "f": "#f0e5a2"}},
	"reedfrog_h2": {"own_outline": true, "gap": 0, "rows": [
			"....bb..",
			"...beac.",
			"..bddddb",
			".bdedffb",
			".bdcbdfb",
			"..db.db.",
			".dfb.dfb",
		],
		"pal": {"a": "#101b13", "b": "#23331a", "c": "#36782a", "d": "#5aa83a", "e": "#dcc94f", "f": "#f0e5a2"}},
	"reedfrog_m": {"own_outline": true, "gap": 0, "rows": [
			".....bb.",
			"....beac",
			"..bbdddb",
			".bdedddb",
			"bddcfbb.",
			"bdcbdffb",
			"bddb.dfb",
		],
		"pal": {"a": "#101b13", "b": "#23331a", "c": "#36782a", "d": "#5aa83a", "e": "#dcc94f", "f": "#f0e5a2"}},
	"reedfrog_s": {"own_outline": true, "gap": 0, "rows": [
			"........",
			"........",
			"........",
			"...bbbb.",
			".beddbbb",
			"bddcddfb",
			"bddbbffb",
		],
		"pal": {"a": "#101b13", "b": "#23331a", "c": "#36782a", "d": "#5aa83a", "e": "#dcc94f", "f": "#f0e5a2"}},
	# the Ember Frog, the user's own (29 Nov: 8 x 7; overlay `_hopper_frame`)
	"redfrog": {"own_outline": true, "gap": 0, "rows": [
			".....bb.",
			"....beac",
			"..bbdddb",
			".bdeddfb",
			"bddcdfb.",
			"bdcbdcb.",
			"bddb.dfb",
		],
		"pal": {"a": "#111c2e", "b": "#372029", "c": "#982d26", "d": "#d8402a", "e": "#58bde4", "f": "#f2bb52"}},
	"redfrog_i2": {"own_outline": true, "gap": 0, "rows": [
			".....bb.",
			"....beac",
			"..bbdddb",
			".bdeddfb",
			"bddcdffb",
			"bdcbdcb.",
			"bddb.dfb",
		],
		"pal": {"a": "#111c2e", "b": "#372029", "c": "#982d26", "d": "#d8402a", "e": "#58bde4", "f": "#f2bb52"}},
	"redfrog_k1": {"own_outline": true, "gap": 0, "rows": [
			".....bb.",
			"....beac",
			"..bbdddb",
			".bdedffb",
			"bddcfffb",
			"bdcbdffb",
			"bddbbdfb",
		],
		"pal": {"a": "#111c2e", "b": "#372029", "c": "#982d26", "d": "#d8402a", "e": "#58bde4", "f": "#f2bb52"}},
	"redfrog_k2": {"own_outline": true, "gap": 0, "rows": [
			".....bb.",
			"....beac",
			"..bbdddb",
			".bdeddfb",
			"bddcdffb",
			"bdcbdfb.",
			"bddb.dfb",
		],
		"pal": {"a": "#111c2e", "b": "#372029", "c": "#982d26", "d": "#d8402a", "e": "#58bde4", "f": "#f2bb52"}},
	"redfrog_c": {"own_outline": true, "gap": 0, "rows": [
			"........",
			"........",
			".....bb.",
			"..bbbeac",
			".bdedddb",
			"bddcdfb.",
			"bddbbdfb",
		],
		"pal": {"a": "#111c2e", "b": "#372029", "c": "#982d26", "d": "#d8402a", "e": "#58bde4", "f": "#f2bb52"}},
	"redfrog_h1": {"own_outline": true, "gap": 0, "rows": [
			".....bb.",
			"...bbeac",
			"..bddddb",
			".bdedffb",
			"bdcbdfb.",
			"ddb.ddb.",
			"db...db.",
		],
		"pal": {"a": "#111c2e", "b": "#372029", "c": "#982d26", "d": "#d8402a", "e": "#58bde4", "f": "#f2bb52"}},
	"redfrog_h2": {"own_outline": true, "gap": 0, "rows": [
			"....bb..",
			"...beac.",
			"..bddddb",
			".bdedffb",
			".bdcbdfb",
			"..db.db.",
			".dfb.dfb",
		],
		"pal": {"a": "#111c2e", "b": "#372029", "c": "#982d26", "d": "#d8402a", "e": "#58bde4", "f": "#f2bb52"}},
	"redfrog_m": {"own_outline": true, "gap": 0, "rows": [
			".....bb.",
			"....beac",
			"..bbdddb",
			".bdedddb",
			"bddcfbb.",
			"bdcbdffb",
			"bddb.dfb",
		],
		"pal": {"a": "#111c2e", "b": "#372029", "c": "#982d26", "d": "#d8402a", "e": "#58bde4", "f": "#f2bb52"}},
	"redfrog_s": {"own_outline": true, "gap": 0, "rows": [
			"........",
			"........",
			"........",
			"...bbbb.",
			".beddbbb",
			"bddcddfb",
			"bddbbffb",
		],
		"pal": {"a": "#111c2e", "b": "#372029", "c": "#982d26", "d": "#d8402a", "e": "#58bde4", "f": "#f2bb52"}},
	# the Bog Toad, the user's own (29 Nov: 12 x 12; overlay `_hopper_frame`)
	"bogtoad": {"own_outline": true, "gap": 0, "rows": [
			"............",
			"............",
			"........aaa.",
			"......aacfa.",
			"....aaccceea",
			"...accdcccaa",
			"..acdcccceea",
			".accbccceea.",
			".accbcceeba.",
			".acbbccceba.",
			".abcee..ceea",
			".abee...aeea",
		],
		"pal": {"a": "#292d20", "b": "#414b29", "c": "#5a6a34", "d": "#8e8542", "e": "#a0a96f", "f": "#ec9b3e"}},
	"bogtoad_i2": {"own_outline": true, "gap": 0, "rows": [
			"............",
			"............",
			"........aaa.",
			"......aacfa.",
			"....aaccceea",
			"...accdcccaa",
			"..acdcccceea",
			".accbccceeea",
			".accbcceebea",
			".acbbccceba.",
			".abcee..ceea",
			".abee...aeea",
		],
		"pal": {"a": "#292d20", "b": "#414b29", "c": "#5a6a34", "d": "#8e8542", "e": "#a0a96f", "f": "#ec9b3e"}},
	"bogtoad_k1": {"own_outline": true, "gap": 0, "rows": [
			"............",
			"........aaa.",
			"......aacfa.",
			"....aaccceea",
			"...accdcccaa",
			"..acdccceeea",
			".accbcceeeea",
			".accbcceeeea",
			".accbcceeeea",
			".acbbccceba.",
			".abcee..ceea",
			".abee...aeea",
		],
		"pal": {"a": "#292d20", "b": "#414b29", "c": "#5a6a34", "d": "#8e8542", "e": "#a0a96f", "f": "#ec9b3e"}},
	"bogtoad_k2": {"own_outline": true, "gap": 0, "rows": [
			"............",
			"............",
			"........aaa.",
			"......aacfa.",
			"....aaccceea",
			"...accdcccaa",
			"..acdcccceea",
			".accbcccea..",
			".accbcceea..",
			".acbbccceba.",
			".abcee..ceea",
			".abee...aeea",
		],
		"pal": {"a": "#292d20", "b": "#414b29", "c": "#5a6a34", "d": "#8e8542", "e": "#a0a96f", "f": "#ec9b3e"}},
	"bogtoad_c": {"own_outline": true, "gap": 0, "rows": [
			"............",
			"............",
			"............",
			"............",
			"............",
			".......aaaa.",
			".....aaccfa.",
			"..aaacccceea",
			"aacdcccccaaa",
			"acccbccdeeea",
			".accbbcceeea",
			".abee...aeea",
		],
		"pal": {"a": "#292d20", "b": "#414b29", "c": "#5a6a34", "d": "#8e8542", "e": "#a0a96f", "f": "#ec9b3e"}},
	"bogtoad_h1": {"own_outline": true, "gap": 0, "rows": [
			"........aaa.",
			"......aacfa.",
			"....aaccceea",
			"...accdcccaa",
			"..acdcccceea",
			"..accbcceea.",
			"..acbbceea..",
			"..abccca.cea",
			"..acca...ae.",
			".acba.......",
			"acba........",
			"abee........",
		],
		"pal": {"a": "#292d20", "b": "#414b29", "c": "#5a6a34", "d": "#8e8542", "e": "#a0a96f", "f": "#ec9b3e"}},
	"bogtoad_h2": {"own_outline": true, "gap": 0, "rows": [
			"............",
			"............",
			"........aaa.",
			"......aacfa.",
			"...aaaccceea",
			"..acdccccaaa",
			".accbccceea.",
			".accbccceea.",
			"..abccca.cca",
			"...abcea.cea",
			"....aee..cea",
			".........aee",
		],
		"pal": {"a": "#292d20", "b": "#414b29", "c": "#5a6a34", "d": "#8e8542", "e": "#a0a96f", "f": "#ec9b3e"}},
	"bogtoad_m": {"own_outline": true, "gap": 0, "rows": [
			"............",
			"............",
			"........aaa.",
			"......aacfa.",
			"....aaccceea",
			"...accdcaaa.",
			"..acdcccaaa.",
			".accbccceeea",
			".accbcceeba.",
			".acbbccceba.",
			".abcee..ceea",
			".abee...aeea",
		],
		"pal": {"a": "#292d20", "b": "#414b29", "c": "#5a6a34", "d": "#8e8542", "e": "#a0a96f", "f": "#ec9b3e"}},
	"bogtoad_s": {"own_outline": true, "gap": 0, "rows": [
			"............",
			"............",
			"............",
			"............",
			"............",
			"............",
			"...aaaaaa...",
			"..accdcccaa.",
			".accbccccbba",
			".accbbcccaaa",
			".abccdeceeea",
			".abee...aeea",
		],
		"pal": {"a": "#292d20", "b": "#414b29", "c": "#5a6a34", "d": "#8e8542", "e": "#a0a96f", "f": "#ec9b3e"}},
	# the Stone Toad, the user's own (29 Nov: 12 x 12; overlay `_hopper_frame`)
	"stonetoad": {"own_outline": true, "gap": 0, "rows": [
			"............",
			"............",
			"........aaa.",
			"......aadea.",
			"....aadddffa",
			"...addcdddaa",
			"..adcddddffa",
			".addbdddffa.",
			".addbddffba.",
			".adbbdddfba.",
			".abdff..dffa",
			".abff...affa",
		],
		"pal": {"a": "#292d2e", "b": "#4b5351", "c": "#ad8249", "d": "#7b8580", "e": "#e9ae59", "f": "#b6bca8"}},
	"stonetoad_i2": {"own_outline": true, "gap": 0, "rows": [
			"............",
			"............",
			"........aaa.",
			"......aadea.",
			"....aadddffa",
			"...addcdddaa",
			"..adcddddffa",
			".addbdddfffa",
			".addbddffbfa",
			".adbbdddfba.",
			".abdff..dffa",
			".abff...affa",
		],
		"pal": {"a": "#292d2e", "b": "#4b5351", "c": "#ad8249", "d": "#7b8580", "e": "#e9ae59", "f": "#b6bca8"}},
	"stonetoad_k1": {"own_outline": true, "gap": 0, "rows": [
			"............",
			"........aaa.",
			"......aadea.",
			"....aadddffa",
			"...addcdddaa",
			"..adcdddfffa",
			".addbddffffa",
			".addbddffffa",
			".addbddffffa",
			".adbbdddfba.",
			".abdff..dffa",
			".abff...affa",
		],
		"pal": {"a": "#292d2e", "b": "#4b5351", "c": "#ad8249", "d": "#7b8580", "e": "#e9ae59", "f": "#b6bca8"}},
	"stonetoad_k2": {"own_outline": true, "gap": 0, "rows": [
			"............",
			"............",
			"........aaa.",
			"......aadea.",
			"....aadddffa",
			"...addcdddaa",
			"..adcddddffa",
			".addbdddfa..",
			".addbddffa..",
			".adbbdddfba.",
			".abdff..dffa",
			".abff...affa",
		],
		"pal": {"a": "#292d2e", "b": "#4b5351", "c": "#ad8249", "d": "#7b8580", "e": "#e9ae59", "f": "#b6bca8"}},
	"stonetoad_c": {"own_outline": true, "gap": 0, "rows": [
			"............",
			"............",
			"............",
			"............",
			"............",
			".......aaaa.",
			".....aaddea.",
			"..aaaddddffa",
			"aadcdddddaaa",
			"adddbddcfffa",
			".addbbddfffa",
			".abff...affa",
		],
		"pal": {"a": "#292d2e", "b": "#4b5351", "c": "#ad8249", "d": "#7b8580", "e": "#e9ae59", "f": "#b6bca8"}},
	"stonetoad_h1": {"own_outline": true, "gap": 0, "rows": [
			"........aaa.",
			"......aadea.",
			"....aadddffa",
			"...addcdddaa",
			"..adcddddffa",
			"..addbddffa.",
			"..adbbdffa..",
			"..abddda.dfa",
			"..adda...af.",
			".adba.......",
			"adba........",
			"abff........",
		],
		"pal": {"a": "#292d2e", "b": "#4b5351", "c": "#ad8249", "d": "#7b8580", "e": "#e9ae59", "f": "#b6bca8"}},
	"stonetoad_h2": {"own_outline": true, "gap": 0, "rows": [
			"............",
			"............",
			"........aaa.",
			"......aadea.",
			"...aaadddffa",
			"..adcddddaaa",
			".addbdddffa.",
			".addbdddffa.",
			"..abddda.dda",
			"...abdfa.dfa",
			"....aff..dfa",
			".........aff",
		],
		"pal": {"a": "#292d2e", "b": "#4b5351", "c": "#ad8249", "d": "#7b8580", "e": "#e9ae59", "f": "#b6bca8"}},
	"stonetoad_m": {"own_outline": true, "gap": 0, "rows": [
			"............",
			"............",
			"........aaa.",
			"......aadea.",
			"....aadddffa",
			"...addcdaaa.",
			"..adcdddaaa.",
			".addbdddfffa",
			".addbddffba.",
			".adbbdddfba.",
			".abdff..dffa",
			".abff...affa",
		],
		"pal": {"a": "#292d2e", "b": "#4b5351", "c": "#ad8249", "d": "#7b8580", "e": "#e9ae59", "f": "#b6bca8"}},
	"stonetoad_s": {"own_outline": true, "gap": 0, "rows": [
			"............",
			"............",
			"............",
			"............",
			"............",
			"............",
			"...aaaaaa...",
			"..addcdddaa.",
			".addbddddbba",
			".addbbdddaaa",
			".abddcfdfffa",
			".abff...affa",
		],
		"pal": {"a": "#292d2e", "b": "#4b5351", "c": "#ad8249", "d": "#7b8580", "e": "#e9ae59", "f": "#b6bca8"}},
	# the Moss Lurker, the user's own (29 Nov: 25 x 14; overlay `_charger_frame`)
	"mosslurker": {"own_outline": true, "gap": 0, "rows": [
			"............f............",
			"........f...f............",
			"........f..aff..f........",
			".......affafffaaff.......",
			".......fffeeeccfff.......",
			"......eeecceeceeecaaaa...",
			".....eeeecccccceeeeeccaaa",
			"....acecccddddddcccccggca",
			".aaaccebccddddddcbcccccca",
			"..acccbcccdddddddbbccaaaa",
			"...aaaaccaaaaaaaaabccaa..",
			".....accc.bb.....baacc...",
			".....acc...c.....c.acc...",
			"......cda..cd....cd.cda..",
		],
		"pal": {"a": "#182116", "b": "#2b361f", "c": "#3e4a2a", "d": "#87945a", "e": "#7ad84a", "f": "#9aa26a", "g": "#d8ed72"}},
	"mosslurker_i2": {"own_outline": true, "gap": 0, "rows": [
			"............f............",
			"........f...f............",
			"........f..aff..f........",
			".......affafffaaff.......",
			".......fffceeecfff.......",
			"......eeeccceeccccaaaa...",
			".....eeeeccccceeeceeccaaa",
			".aa..aecccdddddeeecccggca",
			".abaacebccddddddcbcccccca",
			"..acccbcccdddddddbbccaaaa",
			"...aaaaccaaaaaaaaabccaa..",
			".....accc.bb.....baacc...",
			".....acc...c.....c.acc...",
			"......cda..cd....cd.cda..",
		],
		"pal": {"a": "#182116", "b": "#2b361f", "c": "#3e4a2a", "d": "#87945a", "e": "#7ad84a", "f": "#9aa26a", "g": "#d8ed72"}},
	"mosslurker_w1": {"own_outline": true, "gap": 0, "rows": [
			"............f............",
			"........f...f............",
			"........f..aff..f........",
			".......affafffaaff.......",
			".......fffeeeccfff.......",
			"......eeecceeceeecaaaa...",
			".....eeeecccccceeeeeccaaa",
			"....acecccddddddcccccggca",
			".aaaccebccddddddcbcccccca",
			"..acccbcccdddddddbbccaaaa",
			"...aaaaccaaaaaaaaabccaa..",
			"......aaccb.......aacc...",
			".......aacc........ccda..",
			".........cda.......cd....",
		],
		"pal": {"a": "#182116", "b": "#2b361f", "c": "#3e4a2a", "d": "#87945a", "e": "#7ad84a", "f": "#9aa26a", "g": "#d8ed72"}},
	"mosslurker_w2": {"own_outline": true, "gap": 0, "rows": [
			".........................",
			"............f............",
			"........f...f............",
			"........f..aff..f........",
			".......affafffaaff.......",
			".......fffeeeccfff.......",
			"......eeecceeceeecaaaa...",
			".....eeeecccccceeeeeccaaa",
			"....acecccddddddcccccggca",
			".aaaccebccddddddcbcccccca",
			"..abccbcccdddddddbbccaaaa",
			"...aaaaccaaacaaaaabbbcc..",
			"......acc...cd...c..aacc.",
			".......cda.......cd...cda",
		],
		"pal": {"a": "#182116", "b": "#2b361f", "c": "#3e4a2a", "d": "#87945a", "e": "#7ad84a", "f": "#9aa26a", "g": "#d8ed72"}},
	"mosslurker_w3": {"own_outline": true, "gap": 0, "rows": [
			"............f............",
			"........f...f............",
			"........f..aff..f........",
			".......affafffaaff.......",
			".......fffeeeccfff.......",
			"......eeecceeceeecaaaa...",
			".....eeeecccccceeeeeccaaa",
			"....acecccddddddcccccggca",
			".aaaccebccddddddcbcccccca",
			"..acccbcccdddddddbbccaaaa",
			"...aaaaccaaaaaaaaabccaa..",
			".....accc.bbb.....aacc...",
			"....accc....bbc....acc...",
			".....cda......cd....cda..",
		],
		"pal": {"a": "#182116", "b": "#2b361f", "c": "#3e4a2a", "d": "#87945a", "e": "#7ad84a", "f": "#9aa26a", "g": "#d8ed72"}},
	"mosslurker_w4": {"own_outline": true, "gap": 0, "rows": [
			".........................",
			"............f............",
			"........f...f............",
			"........f..aff..f........",
			".......affafffaaff.......",
			".......fffeeeccfff.......",
			"......eeecceeceeecaaaa...",
			".....eeeecccccceeeeeccaaa",
			"....acecccddddddcccccggca",
			".aaaccebccddddddcbcccccca",
			"..abccbcccdddddddbbccaaaa",
			"...aaaaccaaaaaaaabcccaa..",
			".......cda.bc....accbc...",
			"............cd....cdacd..",
		],
		"pal": {"a": "#182116", "b": "#2b361f", "c": "#3e4a2a", "d": "#87945a", "e": "#7ad84a", "f": "#9aa26a", "g": "#d8ed72"}},
	"mosslurker_wu": {"own_outline": true, "gap": 0, "rows": [
			"...........f.............",
			".......f..aff............",
			".......f..fff..f.........",
			"......affacccaaffaaa.....",
			"......fffeeeccfffeccaaa..",
			".....eeeceeeceeecccggca..",
			".....eeecccdddcbcccccca..",
			".....ececccddddbbccaaaa..",
			"....aeebccddddddbccaa....",
			"...accbcccddddddbbcc.....",
			".aabccbccaaaaaaaaaacc....",
			"...aabccc.bb.....cdcda...",
			".....acc...c.............",
			"......cda..cd............",
		],
		"pal": {"a": "#182116", "b": "#2b361f", "c": "#3e4a2a", "d": "#87945a", "e": "#7ad84a", "f": "#9aa26a", "g": "#d8ed72"}},
	"mosslurker_c1": {"own_outline": true, "gap": 0, "rows": [
			".........................",
			"............f............",
			"............f............",
			"........f..aff..f........",
			".......aff.fffaaff.......",
			".......fffeeeccfffa......",
			"......eeecceecceeeca.....",
			"....aeeeeccccccceeecaa...",
			"....acecccdddddddceeccaaa",
			"...accebccddddddcbcccggca",
			"aaabccbcccddddddcbbccaaaa",
			"..aaaabbccaaaaaaaabbcca..",
			".......acc.bc......ccda..",
			"........cda.cd.....cd....",
		],
		"pal": {"a": "#182116", "b": "#2b361f", "c": "#3e4a2a", "d": "#87945a", "e": "#7ad84a", "f": "#9aa26a", "g": "#d8ed72"}},
	"mosslurker_c2": {"own_outline": true, "gap": 0, "rows": [
			".........................",
			"............f............",
			"............f............",
			"........f..aff..f........",
			".......aff.fffaaff.......",
			".......fffeeeccfffa......",
			"......eeecceecceeeca.....",
			"....aeeeeccccccceeecaa...",
			"....acecccdddddddceeccaaa",
			"...accebccddddddcbcccggca",
			"aaabccbcccddddddcbbccaaaa",
			"..aaabcccaacaaaaaabbbcc..",
			"....accc...cd....c..aacc.",
			".....cda.........cd...cda",
		],
		"pal": {"a": "#182116", "b": "#2b361f", "c": "#3e4a2a", "d": "#87945a", "e": "#7ad84a", "f": "#9aa26a", "g": "#d8ed72"}},
	"mosslurker_c3": {"own_outline": true, "gap": 0, "rows": [
			".........................",
			"............f............",
			"............f............",
			"........f..aff..f........",
			".......aff.fffaaff.......",
			".......fffeeeccfffa......",
			"......eeecceecceeeca.....",
			"....aeeeeccccccceeecaa...",
			"....acecccdddddddceeccaaa",
			"...accebccddddddcbcccggca",
			"aaabccbcccddddddcbbccaaaa",
			"..aaabcccaaaaaaaaabbcca..",
			"......cda...bbc....acc...",
			"..............cd....cda..",
		],
		"pal": {"a": "#182116", "b": "#2b361f", "c": "#3e4a2a", "d": "#87945a", "e": "#7ad84a", "f": "#9aa26a", "g": "#d8ed72"}},
	"mosslurker_c4": {"own_outline": true, "gap": 0, "rows": [
			".........................",
			"............f............",
			"............f............",
			"........f..aff..f........",
			".......aff.fffaaff.......",
			".......fffeeeccfffa......",
			"......eeecceecceeeca.....",
			"....aeeeeccccccceeecaa...",
			"....acecccdddddddceeccaaa",
			"...accebccddddddcbcccggca",
			"aaabccbcccddddddcbbccaaaa",
			"..aaaabbbccaaaaaabcccaa..",
			"........aaccbc...accbc...",
			"..........cdacd...cdacd..",
		],
		"pal": {"a": "#182116", "b": "#2b361f", "c": "#3e4a2a", "d": "#87945a", "e": "#7ad84a", "f": "#9aa26a", "g": "#d8ed72"}},
	"mosslurker_r": {"own_outline": true, "gap": 0, "rows": [
			".........................",
			"............f............",
			"........f..aff...........",
			".......aff.fff..f........",
			".......fffacccaaff.......",
			"......eeeceeecefffaaa....",
			".....eeeecceecceeeeccaaa.",
			".....aecccccccccccccggca.",
			"....accbccdddddccbccccca.",
			"...accbcccddddddcbbccaaa.",
			".aabccbccddddddddcbcca...",
			"...aaabccaaaaaaaaabbacc..",
			"......acc..c.....c..aacc.",
			".......cda.cd....cd...cda",
		],
		"pal": {"a": "#182116", "b": "#2b361f", "c": "#3e4a2a", "d": "#87945a", "e": "#7ad84a", "f": "#9aa26a", "g": "#d8ed72"}},
	"mosslurker_s": {"own_outline": true, "gap": 0, "rows": [
			".........................",
			".........................",
			".........................",
			"............f............",
			"........f...f............",
			".......aff.aff..f........",
			".......fffafffaaff.......",
			"......eeeecceccfff.......",
			"....aeeeeeeeeeeceeee.....",
			"....acceccceeeccceeeaaa..",
			"...acceeeccccccccccbbca..",
			"...abbeeeeccddcccccccca..",
			"..accbbbbbbccddccdddcca..",
			"...aaaaaaaaaaaaaaaaaaa...",
		],
		"pal": {"a": "#182116", "b": "#2b361f", "c": "#3e4a2a", "d": "#87945a", "e": "#7ad84a", "f": "#9aa26a", "g": "#d8ed72"}},
	"mosslurker_l": {"own_outline": true, "gap": 0, "rows": [
			"............f............",
			"........f...f............",
			"........f..aff..f........",
			".......affafffaaff.......",
			".......fffeeeccfff.......",
			"......aeeeceeceeecaaa....",
			"......eeeeccccceeeeccaaa.",
			"..aaaacbcccddddcccccggca.",
			"...abcbcccdddddccbbbccca.",
			"...aaabbbccdddddccbcccaa.",
			".......abbccdddddbccca...",
			".........acdaaaaaacda....",
			".........................",
			".........................",
		],
		"pal": {"a": "#182116", "b": "#2b361f", "c": "#3e4a2a", "d": "#87945a", "e": "#7ad84a", "f": "#9aa26a", "g": "#d8ed72"}},
	# the Glowcap Moth, the user's own (29 Nov: 21 x 16; overlay `_bird_frame`)
	"glowmoth": {"own_outline": true, "gap": 0, "rows": [
			".....a......a........",
			"...aadaaaaaabaa......",
			"...adfffddabbbc......",
			"...adffffdabbcc....cc",
			"...adfffdddabbcc.ccc.",
			".aacaddfdddaba.c.cc..",
			".acfadddffdaaaaaaa...",
			".aaffaddffddaccccha..",
			"...afcaaddddaccccca..",
			"....aaccadaaaggccca..",
			"......aacagggggaaa...",
			"........a.g.acccc....",
			"............ccdcd....",
			".....................",
			".....................",
			".....................",
		],
		"pal": {"a": "#0e2422", "b": "#183b38", "c": "#2a5a56", "d": "#377c73", "e": "#4f9587", "f": "#3fffe0", "g": "#a0fff0", "h": "#d2fff8"}},
	"glowmoth_f2": {"own_outline": true, "gap": 0, "rows": [
			".....................",
			".....................",
			"..............c......",
			"..aaaa.......cca...cc",
			".addddaa......ccaccc.",
			"addfffddaa...abcbcc..",
			"adfffffddda.aaaaaa...",
			"aadfffddffdacccccha..",
			"..adddddffddaccccca..",
			"...aaaddddddaggccca..",
			".....aaadaaaaggaaa...",
			"....acfcaccaacccc....",
			"...acfffccaaccdcd....",
			"....affcaa...........",
			"....aaaa.............",
			".....................",
		],
		"pal": {"a": "#0e2422", "b": "#183b38", "c": "#2a5a56", "d": "#377c73", "e": "#4f9587", "f": "#3fffe0", "g": "#a0fff0", "h": "#d2fff8"}},
	"glowmoth_f3": {"own_outline": true, "gap": 0, "rows": [
			".....................",
			".....................",
			"..............c......",
			".............cc....cc",
			"..............cc.ccc.",
			"...............c.cc..",
			"............aaaaaa...",
			"........aaaacccccha..",
			"......aaccaaaccccca..",
			"....aaacaaddaggccca..",
			"....afcaaddddagaaa...",
			"...affadffdddaccc....",
			"...afadffffdacdcd....",
			"...aaadffffdaba......",
			".....aadfddaaaa......",
			".......aaaa..........",
		],
		"pal": {"a": "#0e2422", "b": "#183b38", "c": "#2a5a56", "d": "#377c73", "e": "#4f9587", "f": "#3fffe0", "g": "#a0fff0", "h": "#d2fff8"}},
	"glowmoth_f4": {"own_outline": true, "gap": 0, "rows": [
			".....................",
			".....................",
			"..............c......",
			".............cca...cc",
			".......a.....acc.ccc.",
			"....aaafaaa.abbc.cc..",
			"....affffddaaaaaaa...",
			"...adffffddacccccha..",
			"....adfdddddaccccca..",
			"....aaaadddacggccca..",
			".....affaaaagggaaa...",
			".....aafaaa.acccc....",
			".......a....ccdcd....",
			".....................",
			".....................",
			".....................",
		],
		"pal": {"a": "#0e2422", "b": "#183b38", "c": "#2a5a56", "d": "#377c73", "e": "#4f9587", "f": "#3fffe0", "g": "#a0fff0", "h": "#d2fff8"}},
	"glowmoth_w1": {"own_outline": true, "gap": 0, "rows": [
			".....................",
			"...aaaaa......ca.....",
			"..addddda....ccbaaccc",
			"aadfffddda...accbcc..",
			"adfffffddda..abcbcc..",
			"addfffdddda.aaaaaa...",
			"aadddfdffddacccccha..",
			"..addddfffdacccccca..",
			"...aaaddfddaaggccca..",
			"...accaadaaagggaaa...",
			"..acffffaca.acccc....",
			"...afffccaa.ccdcd....",
			"...aaaaca............",
			".......a.............",
			".....................",
			".....................",
		],
		"pal": {"a": "#0e2422", "b": "#183b38", "c": "#2a5a56", "d": "#377c73", "e": "#4f9587", "f": "#3fffe0", "g": "#a0fff0", "h": "#d2fff8"}},
	"glowmoth_w2": {"own_outline": true, "gap": 0, "rows": [
			"....aaaa......a......",
			"...adddda...ccbaa..c.",
			"..adfffda...accbaccc.",
			"..adffffda..abcbcc...",
			"..adfffdda..abaaa....",
			"..adddfdddaaaaccha...",
			"...adddffdaaccccca...",
			"....addfffdaccccca...",
			"....aaadfdaggccaa....",
			"....affaadagcaacc....",
			"...acfffcaagacccd....",
			"....afccca..ccd......",
			".....aaaa............",
			".....................",
			".....................",
			".....................",
		],
		"pal": {"a": "#0e2422", "b": "#183b38", "c": "#2a5a56", "d": "#377c73", "e": "#4f9587", "f": "#3fffe0", "g": "#a0fff0", "h": "#d2fff8"}},
	"glowmoth_d1": {"own_outline": true, "gap": 0, "rows": [
			".....................",
			"...a...a.............",
			".aadaaaaaa...........",
			"..afffddaa...........",
			"..adffffdaa..........",
			"...afffddda..........",
			"....adddffaa.c..c....",
			"....aaadffdaaac.cc...",
			".aaafaaaaddaccaccc...",
			"..affffccaaaacca.c...",
			"..aaaacccccaaggcaa...",
			"......aaaaacdggccca..",
			"............ccggccha.",
			"...............accca.",
			"...............aacaa.",
			".................a...",
		],
		"pal": {"a": "#0e2422", "b": "#183b38", "c": "#2a5a56", "d": "#377c73", "e": "#4f9587", "f": "#3fffe0", "g": "#a0fff0", "h": "#d2fff8"}},
	"glowmoth_d2": {"own_outline": true, "gap": 0, "rows": [
			".....................",
			".....................",
			"..aaa..a.............",
			".adddaaaaa...........",
			"..adfffdda...........",
			"...adffffda..........",
			"....afffddda.c..c....",
			".....addffdaaac.cc...",
			".....aaadffdacaccc...",
			"..aaafaaaadaacca.c...",
			"...affffccaaaggcaa...",
			"...aaaacaaacdggccca..",
			".......a....ccggccha.",
			"...............accca.",
			"...............aacaa.",
			".................a...",
		],
		"pal": {"a": "#0e2422", "b": "#183b38", "c": "#2a5a56", "d": "#377c73", "e": "#4f9587", "f": "#3fffe0", "g": "#a0fff0", "h": "#d2fff8"}},
	"glowmoth_p1": {"own_outline": true, "gap": 0, "rows": [
			".....................",
			".....................",
			".....................",
			".....................",
			"......aaaa....c....cc",
			".....adddda..cc...cc.",
			"...aaddfdddaa.cc.cc..",
			"...addfffddda..ccc...",
			"..addffffdddda.aaa...",
			"..adddfddddddaaccha..",
			"..adddddddffddaccca..",
			"..adddddddffdaggcca..",
			".aaaadddddaaacggaa...",
			"..abbaaaaaggggaacc...",
			"...aaaaaaacca..c.cc..",
			"..........cd...cd.cd.",
		],
		"pal": {"a": "#0e2422", "b": "#183b38", "c": "#2a5a56", "d": "#377c73", "e": "#4f9587", "f": "#3fffe0", "g": "#a0fff0", "h": "#d2fff8"}},
	"glowmoth_p2": {"own_outline": true, "gap": 0, "rows": [
			".....................",
			".....................",
			".....................",
			".....................",
			"......aaaa...cc...cc.",
			".....adddda..cc..cc..",
			"...aaddfdddaa.cc.cc..",
			"...addfffddda..ccc...",
			"..addffffdddda.aaa...",
			"..adddfddddddaaccha..",
			"..adddddddffddaccca..",
			"..adddddddffdaggcca..",
			".aaaadddddaaacggaa...",
			"..abbaaaaaggggaacc...",
			"...aaaaaaacca..c.cc..",
			"..........cd...cd.cd.",
		],
		"pal": {"a": "#0e2422", "b": "#183b38", "c": "#2a5a56", "d": "#377c73", "e": "#4f9587", "f": "#3fffe0", "g": "#a0fff0", "h": "#d2fff8"}},
	"glowmoth_s1": {"own_outline": true, "gap": 0, "rows": [
			".....................",
			".....................",
			".....................",
			".....................",
			".....................",
			".....................",
			".....................",
			".....aaaaa...........",
			"..aaaddedda..........",
			"..adddeeeddaacc..cccc",
			".adddeeeeddddaaaaa..c",
			".addddedddeedaccbba..",
			".aadddddddeeedaecca..",
			".aaadddddddaaaeecca..",
			"....aaaaaaaeaaaaaac..",
			"..........cd...cd.cd.",
		],
		"pal": {"a": "#0e2422", "b": "#183b38", "c": "#2a5a56", "d": "#377c73", "e": "#4f9587", "f": "#3fffe0", "g": "#a0fff0", "h": "#d2fff8"}},
	"glowmoth_s2": {"own_outline": true, "gap": 0, "rows": [
			".....................",
			".....................",
			".....................",
			".....................",
			".....................",
			".....................",
			".....aaaaa...........",
			"....addedda..........",
			"..aaddeeedda.........",
			"..addeeeedddacc..cccc",
			".addddeddddddaaaaa..c",
			".addddddddeedaccbba..",
			".aadddddddeeedaecca..",
			".aaadddddddaaaeecca..",
			"....aaaaaaaeaaaaaac..",
			"..........cd...cd.cd.",
		],
		"pal": {"a": "#0e2422", "b": "#183b38", "c": "#2a5a56", "d": "#377c73", "e": "#4f9587", "f": "#3fffe0", "g": "#a0fff0", "h": "#d2fff8"}},
	# the Rootcrawler, the user's own (29 Nov: 22 x 8; overlay `_rootcrawler_frame`)
	"rootcrawler": {"own_outline": true, "gap": 0, "rows": [
			"..................cc..",
			".................cceee",
			"...aa.aa.aa.aa.aacee..",
			"..ageageageageageccga.",
			"aaffecfecfecfecfecccah",
			"..eefeefeefeefeefffah.",
			"..e.ce.ce.ce.ce.cc....",
			"..f..f..f..f..f..b....",
		],
		"pal": {"a": "#261b16", "b": "#3d2b1d", "c": "#5a3e24", "d": "#426d50", "e": "#855d36", "f": "#c8a070", "g": "#7affc0", "h": "#eed9b0"}},
	"rootcrawler_i2": {"own_outline": true, "gap": 0, "rows": [
			"....................ee",
			"..................cee.",
			"...aa.aa.aa.aa.aacee..",
			"..ageageageageageccga.",
			"aaffecfecfecfecfecccah",
			"..eefeefeefeefeefffah.",
			"..e.ce.ce.ce.ce.cc....",
			"..f..f..f..f..f..b....",
		],
		"pal": {"a": "#261b16", "b": "#3d2b1d", "c": "#5a3e24", "d": "#426d50", "e": "#855d36", "f": "#c8a070", "g": "#7affc0", "h": "#eed9b0"}},
	"rootcrawler_c1": {"own_outline": true, "gap": 0, "rows": [
			"..................cc..",
			".................cceee",
			"...aa.aa.aa.aa.aacee..",
			"..ageageageageageccga.",
			"aaffecfecfecfecfecccah",
			"..aeefeefefeeffeeffah.",
			"....f.ce.e.e..c.f.....",
			"....b.bf.f.f..b.b.....",
		],
		"pal": {"a": "#261b16", "b": "#3d2b1d", "c": "#5a3e24", "d": "#426d50", "e": "#855d36", "f": "#c8a070", "g": "#7affc0", "h": "#eed9b0"}},
	"rootcrawler_c2": {"own_outline": true, "gap": 0, "rows": [
			"..................cc..",
			".................cceee",
			"...aa.aa.aa.aa.aacee..",
			"..ageageageageageccga.",
			"aaffecfecfecfecfecccah",
			"..aeefefeeffeefeeffah.",
			"...ce.e.e..c.f.ce.....",
			"...bf.f.f..b.b.bf.....",
		],
		"pal": {"a": "#261b16", "b": "#3d2b1d", "c": "#5a3e24", "d": "#426d50", "e": "#855d36", "f": "#c8a070", "g": "#7affc0", "h": "#eed9b0"}},
	"rootcrawler_c3": {"own_outline": true, "gap": 0, "rows": [
			"..................cc..",
			".................cceee",
			"...aa.aa.aa.aa.aacee..",
			"..ageageageageageccga.",
			"aaffecfecfecfecfecccah",
			"..aefeeffeefeefefffah.",
			"...e.e..c.f.ce.e.b....",
			"...f.f..b.b.bf.f......",
		],
		"pal": {"a": "#261b16", "b": "#3d2b1d", "c": "#5a3e24", "d": "#426d50", "e": "#855d36", "f": "#c8a070", "g": "#7affc0", "h": "#eed9b0"}},
	"rootcrawler_c4": {"own_outline": true, "gap": 0, "rows": [
			"..................cc..",
			".................cceee",
			"...aa.aa.aa.aa.aacee..",
			"..ageageageageageccga.",
			"aaffecfecfecfecfecccah",
			"..eeffeefeefefeefffah.",
			"..e..c.f.ce.e.e..c....",
			"..f..b.b.bf.f.f..b....",
		],
		"pal": {"a": "#261b16", "b": "#3d2b1d", "c": "#5a3e24", "d": "#426d50", "e": "#855d36", "f": "#c8a070", "g": "#7affc0", "h": "#eed9b0"}},
	"rootcrawler_wu": {"own_outline": true, "gap": 0, "rows": [
			"...............ccaeeee",
			"................cccghh",
			"...............geccaah",
			".............geeefhh..",
			"...egeegeegeeeceefahh.",
			".aaeeceeceeceeffeb....",
			"..eefeeffeff.eb.f.....",
			"..f.bf..bf.b.f........",
		],
		"pal": {"a": "#261b16", "b": "#3d2b1d", "c": "#5a3e24", "d": "#426d50", "e": "#855d36", "f": "#c8a070", "g": "#7affc0", "h": "#eed9b0"}},
	"rootcrawler_d": {"own_outline": true, "gap": 0, "rows": [
			"......febfffffaa......",
			"......aeeecegefa......",
			"..feeffegaaaaaa.....e.",
			"....eegca.......cc.ee.",
			"....eeeecaaaaaaaacee..",
			"...feaaafegecegefacgah",
			".......bffefffeef.aah.",
			".........fe.b..fb.....",
		],
		"pal": {"a": "#261b16", "b": "#3d2b1d", "c": "#5a3e24", "d": "#426d50", "e": "#855d36", "f": "#c8a070", "g": "#7affc0", "h": "#eed9b0"}},
	"rootcrawler_b": {"own_outline": true, "gap": 0, "rows": [
			"......................",
			"..................e...",
			"................ccee..",
			"...aa.aa.aa.aa.aaccea.",
			"..ageageageageageaccga",
			"aaffecfecfecfecfefccch",
			"..eefeefeefeefeeffffhh",
			"..f..f..f..f..f..b....",
		],
		"pal": {"a": "#261b16", "b": "#3d2b1d", "c": "#5a3e24", "d": "#426d50", "e": "#855d36", "f": "#c8a070", "g": "#7affc0", "h": "#eed9b0"}},
	"rootcrawler_r": {"own_outline": true, "gap": 0, "rows": [
			"......................",
			"......................",
			"..........eeea..cc..ee",
			"...geegeeagfcgee.ccee.",
			".aaffcffcfeffffcgfcga.",
			"..eeffeefaeaeeafeefcah",
			"..e.b.ce..e.e..c.eeah.",
			"..f...bf..f.f..b..f...",
		],
		"pal": {"a": "#261b16", "b": "#3d2b1d", "c": "#5a3e24", "d": "#426d50", "e": "#855d36", "f": "#c8a070", "g": "#7affc0", "h": "#eed9b0"}},
	"rootcrawler_s": {"own_outline": true, "gap": 0, "rows": [
			"......................",
			"......................",
			"......................",
			".................cceee",
			"....aaaaaaaaaaaa.cee..",
			"..adecdecdecdecdeccbb.",
			"aaeeeeeeeeeeeeeeeaaaa.",
			"..f..f..f..f..f.......",
		],
		"pal": {"a": "#261b16", "b": "#3d2b1d", "c": "#5a3e24", "d": "#426d50", "e": "#855d36", "f": "#c8a070", "g": "#7affc0", "h": "#eed9b0"}},
	# the Frost Wolf, the user's own (29 Nov: 29 x 16; overlay `_charger_frame`)
	"frostwolf": {"own_outline": true, "gap": 0, "rows": [
			".............................",
			"....................b...b....",
			"....................bb..b....",
			"....................cgbbcb...",
			"...................bgffaeb...",
			"...........bbbbbbbbgffggagbba",
			"......bbbbbffffffggggfghhhhha",
			".....bggbdddffffdddggghhhaaab",
			"....bggbgggddddddghcghhbbbb..",
			"...bgfffbcgghhhhhhcgghbc.....",
			"..bfffgbbbcggbbbbhcghb.c.....",
			".bffgbb...cgg.c..bcgg..c.....",
			"bgggb....bgg.cc....bg..c.....",
			".bbb.....bg..cc....bg..cc....",
			".b.......bg...c....bg...c....",
			".........bgh..cd...bgh..cd...",
		],
		"pal": {"a": "#2d4354", "b": "#4a5a6a", "c": "#8b9eaf", "d": "#adbcc9", "e": "#5cf0ff", "f": "#8fe8ff", "g": "#c8d4de", "h": "#eef4f8"}},
	"frostwolf_i2": {"own_outline": true, "gap": 0, "rows": [
			".......................b.....",
			"....................b..b.....",
			"....................bb.bb....",
			"....................cgbgc....",
			"...................bgffaeb...",
			"...........bbbbbbbbgffggagbba",
			"......bbbbbffffffggggfghhhhha",
			"....bbggbdddffffdddggghhhaaab",
			"..bbgggbgggddddddghcghhbbbb..",
			"bbgggfffbcgghhhhhhcgghbc.....",
			"bfffffbbbbcggbbbbhcghb.c.....",
			".bgbbb....cgg.c..bcgg..c.....",
			"..b......bgg.cc....bg..c.....",
			".........bg..cc....bg..cc....",
			".........bg...c....bg...c....",
			".........bgh..cd...bgh..cd...",
		],
		"pal": {"a": "#2d4354", "b": "#4a5a6a", "c": "#8b9eaf", "d": "#adbcc9", "e": "#5cf0ff", "f": "#8fe8ff", "g": "#c8d4de", "h": "#eef4f8"}},
	"frostwolf_w1": {"own_outline": true, "gap": 0, "rows": [
			".............................",
			"....................b...b....",
			"....................bb..b....",
			"....................cgbbcb...",
			"...................bgffaeb...",
			"...........bbbbbbbbgffggagbba",
			"......bbbbbffffffggggfghhhhha",
			".....bggbdddffffdddggghhhaaab",
			"....bggbgggddddddghcghhbbbb..",
			"...bgfffbcgghhhhhhcgghb......",
			"..bfffgbbbcggbbbbhcghb.......",
			".bffgbb...cgg.c..bcggc.......",
			"bgggb..bgggg.cc....bggg......",
			".bbb...bg....cc.....cbg......",
			".b.....bg.....c.....cbg......",
			".......bgh....cd....cdgh.....",
		],
		"pal": {"a": "#2d4354", "b": "#4a5a6a", "c": "#8b9eaf", "d": "#adbcc9", "e": "#5cf0ff", "f": "#8fe8ff", "g": "#c8d4de", "h": "#eef4f8"}},
	"frostwolf_w2": {"own_outline": true, "gap": 0, "rows": [
			"....................b...b....",
			"....................bb..b....",
			"....................cgbbcb...",
			"...................bgffaeb...",
			"...........bbbbbbbbgffggagbba",
			"......bbbbbffffffggggfghhhhha",
			"....bbggbdddffffdddggghhhaaab",
			"..bbgggbgggddddddghcghhbbbb..",
			"bbgggfffbcgghhhhhhcgghb......",
			"bgffffbbbbcggbbbbhcghbc......",
			".bgbbb...bgggcc..bcgb.c......",
			"..b......bggcc....bgg.cc.....",
			"..........bgh......bg..cd....",
			"...........cc......bg........",
			"............c......bg........",
			"............cd.....bgh.......",
		],
		"pal": {"a": "#2d4354", "b": "#4a5a6a", "c": "#8b9eaf", "d": "#adbcc9", "e": "#5cf0ff", "f": "#8fe8ff", "g": "#c8d4de", "h": "#eef4f8"}},
	"frostwolf_w3": {"own_outline": true, "gap": 0, "rows": [
			".............................",
			"....................b...b....",
			"....................bb..b....",
			"....................cgbbcb...",
			"...................bgffaeb...",
			"...........bbbbbbbbgffggagbba",
			"......bbbbbffffffggggfghhhhha",
			"....bbggbdddffffdddggghhhaaab",
			"..bbgggbgggddddddghcghhbbbb..",
			"bbgggfffbcgghhhhhhcgghb......",
			"bgffffbbbbcggbbbbhcghb.......",
			".bgbbb....bbgcc..cggbcc......",
			"..b.......bggc...bg...ccc....",
			"..........bgg....bg.....c....",
			"..........cbg....bg.....c....",
			"..........cdgh...bgh....cd...",
		],
		"pal": {"a": "#2d4354", "b": "#4a5a6a", "c": "#8b9eaf", "d": "#adbcc9", "e": "#5cf0ff", "f": "#8fe8ff", "g": "#c8d4de", "h": "#eef4f8"}},
	"frostwolf_w4": {"own_outline": true, "gap": 0, "rows": [
			"....................b...b....",
			"....................bb..b....",
			"....................cgbbcb...",
			"...................bgffaeb...",
			"...........bbbbbbbbgffggagbba",
			"......bbbbbffffffggggfghhhhha",
			".....bggbdddffffdddggghhhaaab",
			"....bggbgggddddddghcghhbbbb..",
			"...bgfffbcgghhhhhhcgghb......",
			"..bgffgbbbcggbbbbhcggb.......",
			".bfffbb...cggcc..bbcgc.......",
			"bgggb....bggcc.....bggc......",
			".bbb....bgg..cd.....bgh......",
			".b......bgg...........c......",
			".........bg...........c......",
			".........bgh..........cd.....",
		],
		"pal": {"a": "#2d4354", "b": "#4a5a6a", "c": "#8b9eaf", "d": "#adbcc9", "e": "#5cf0ff", "f": "#8fe8ff", "g": "#c8d4de", "h": "#eef4f8"}},
	"frostwolf_wu": {"own_outline": true, "gap": 0, "rows": [
			".............................",
			".............................",
			".............................",
			".............................",
			"...................b...b.....",
			"...................bb.bgb....",
			"....................cbfcb....",
			"bbbb.......bbbbbbb..bfffgb...",
			"bgffbbbbbbbfffffffbbgfgaegbba",
			".bggfffbggggffffffggghhhahhha",
			".bbbggggbgghhhhhhhcggghhhaaab",
			"....bbbbbcggbbbbbbhcgghbbbb..",
			"..........cggcc...bcgbbcc....",
			"........bgggcc.....bgg..c....",
			".......bgg..c.......bg..cc...",
			".......bgh..cd......bgh..cd..",
		],
		"pal": {"a": "#2d4354", "b": "#4a5a6a", "c": "#8b9eaf", "d": "#adbcc9", "e": "#5cf0ff", "f": "#8fe8ff", "g": "#c8d4de", "h": "#eef4f8"}},
	"frostwolf_c1": {"own_outline": true, "gap": 0, "rows": [
			".............................",
			".............................",
			".............................",
			"...................b...b.....",
			"...................bb.bgb....",
			"....................cbfcb....",
			"................b...bfffgb...",
			"..........bbbbbbfbbbgfgaegbba",
			"......bbbbffffffffggghhhahhha",
			"...bbbgbggggfgggghhhhghhhaaab",
			".bbgffffbcggghhhhcgghghbbbb..",
			".bfffgbbbbcggbbbbcgbbbb......",
			"bbgbbb...bggcc..bggcc........",
			"..b......bggcc..bg.c.........",
			"..........bggcc.bghcd........",
			"...........bghcd.............",
		],
		"pal": {"a": "#2d4354", "b": "#4a5a6a", "c": "#8b9eaf", "d": "#adbcc9", "e": "#5cf0ff", "f": "#8fe8ff", "g": "#c8d4de", "h": "#eef4f8"}},
	"frostwolf_c2": {"own_outline": true, "gap": 0, "rows": [
			".............................",
			"...................b...b.....",
			"...................bb.bgb....",
			"...................bcbfcb....",
			"..bbbbb....bbbbbbbbgffffgb...",
			".bgggggbbbbffffffggggfgaegbba",
			"bgffffffbdddffffdddgghhhahhha",
			".bgggggbgggddddddghcghhhhaaab",
			".bgggggbbcghhhhhhhhcgghbbbb..",
			"..bbbbb.bcgbbbbbbhhhcgbcc....",
			"........bggcc....bbbcgggccc..",
			"......bgggcc..........bgg.cd.",
			".....bggcc.............bgh...",
			".....bg.c....................",
			"....bgg.cd...................",
			"....bgh......................",
		],
		"pal": {"a": "#2d4354", "b": "#4a5a6a", "c": "#8b9eaf", "d": "#adbcc9", "e": "#5cf0ff", "f": "#8fe8ff", "g": "#c8d4de", "h": "#eef4f8"}},
	"frostwolf_c3": {"own_outline": true, "gap": 0, "rows": [
			".............................",
			"...................b...b.....",
			"...b...............bb.bgb....",
			"bbbgbbb....bbbbbbbbgcbfcb....",
			"bgfffggbbbbffffffgggffffgb...",
			".bggffffbdddffffdddggfgaegbba",
			".bbggggbgggddddddghhhhhhahhha",
			"...bbgbbcgghhhhhhhhcgghhhaaab",
			".....b.bgggbbbbbbhhhcggbbbb..",
			".....bgggcb......bbbbbgggcc..",
			"...bgggc...............bgggd.",
			"..bgg.cd.................bgg.",
			"..bgh.....................bgh",
			".............................",
			".............................",
			".............................",
		],
		"pal": {"a": "#2d4354", "b": "#4a5a6a", "c": "#8b9eaf", "d": "#adbcc9", "e": "#5cf0ff", "f": "#8fe8ff", "g": "#c8d4de", "h": "#eef4f8"}},
	"frostwolf_c4": {"own_outline": true, "gap": 0, "rows": [
			".............................",
			".............................",
			"...................b...b.....",
			"...................bb.bgb....",
			"...........bbbbbbbbgcbfcb....",
			"........bbbffffffgggffffgb...",
			".......bbdddffffdddggfgaegbba",
			"....bbbbgggddddddghcgghhahhha",
			".bbbffffbcgghhhhhhhhcghhhaaab",
			"bgfffggbbbcgggbbbhhhcggbbbb..",
			".bggggb...bbggcc.bbbbbg.c....",
			".bgbbb.....bg.c......bggcc...",
			"..b........bgggcc.....bg.c...",
			".............bghcd....bg.c...",
			"......................bg.c...",
			"......................bghcd..",
		],
		"pal": {"a": "#2d4354", "b": "#4a5a6a", "c": "#8b9eaf", "d": "#adbcc9", "e": "#5cf0ff", "f": "#8fe8ff", "g": "#c8d4de", "h": "#eef4f8"}},
	"frostwolf_r": {"own_outline": true, "gap": 0, "rows": [
			".............................",
			"...................b...b.....",
			"...................bb..b.....",
			"...................cgbbcb....",
			".bbbb..............bffaeb....",
			"bgffgb.....bbbbbb..bfggagbba.",
			".bgfffb...bffffffbbgfghhhhha.",
			".bgggffbbbddffffdddgghhhaaab.",
			"..bbgggfbggddddddghhhhbbbb...",
			"....bggbgcgghhhhhhcggbc......",
			".....bbbbgcggbbbhhhcggc......",
			".........bbgg.c.bbbbcggc.....",
			".........bgg.cc......bgggcc..",
			".........bg..cc........bg.c..",
			".........bg...c........bggcc.",
			".........bgh..cd........bghcd",
		],
		"pal": {"a": "#2d4354", "b": "#4a5a6a", "c": "#8b9eaf", "d": "#adbcc9", "e": "#5cf0ff", "f": "#8fe8ff", "g": "#c8d4de", "h": "#eef4f8"}},
	"frostwolf_s": {"own_outline": true, "gap": 0, "rows": [
			".............................",
			".............................",
			".............................",
			".............................",
			".............................",
			".............................",
			".............................",
			"...........bbbbb.............",
			"..........bgffffbbbb.........",
			".....bbbcbffffffffggb.b......",
			"....bggcggggggfggggcgbcb.....",
			"...bffgcggggghggggggggbbccc..",
			"...bffgccgghhhhhhcghghhccca..",
			"...bgffgccccccccccccccccaab..",
			"....bgfffggggggggggccccb.....",
			".....bbbbcccccccccc..........",
		],
		"pal": {"a": "#2d4354", "b": "#4a5a6a", "c": "#8b9eaf", "d": "#adbcc9", "e": "#5cf0ff", "f": "#8fe8ff", "g": "#c8d4de", "h": "#eef4f8"}},
	# the Snow Owl, the user's own (29 Nov: 20 x 15; overlay `_bird_frame`)
	"snowowl": {"own_outline": true, "gap": 0, "rows": [
			"....cccc....c.......",
			"..ccggggc..cfcc.....",
			"..cddggggccfffc.....",
			".cgggddggccffcccc...",
			"..cffgggggcffcdhhcc.",
			"...cfffddgcfcghhahc.",
			"...ccgfgdggcchhaeaa.",
			".....cccffgccghhahaa",
			".......ccffgcchhhca.",
			".....cccgcccccccc...",
			"....cggccghhhhdd....",
			"....cccfcchhhgcdd...",
			".......c..ccccbdbb..",
			"...............d....",
			"....................",
		],
		"pal": {"a": "#354754", "b": "#ad812d", "c": "#6a7a8a", "d": "#e8b03a", "e": "#ffd23a", "f": "#b4c2ce", "g": "#e8eef4", "h": "#ffffff"}},
	"snowowl_f2": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			"....................",
			".......c............",
			".....ccfccc..cccc...",
			"..cccccffffc.cdhhcc.",
			"ccggggccccffcghhahc.",
			"cgddgddgggccchhaeaa.",
			"ccggggdggggccghhahaa",
			"..cffgggddggcchhhca.",
			"...cfffgggggccccc...",
			"...cccgfffgcchdd....",
			"....cccccgchhgcdd...",
			".......c.cccccbdbb..",
			"...............d....",
			"....................",
		],
		"pal": {"a": "#354754", "b": "#ad812d", "c": "#6a7a8a", "d": "#e8b03a", "e": "#ffd23a", "f": "#b4c2ce", "g": "#e8eef4", "h": "#ffffff"}},
	"snowowl_f3": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			"....................",
			"....................",
			".............cccc...",
			".............cdhhcc.",
			"............cghhahc.",
			"..........ccchhaeaa.",
			"........ccggcghhahaa",
			".......cggcccchhhca.",
			".....cccgcggccccc...",
			"....cggccddggcdd....",
			"....cccfcggfgccdd...",
			".......cfddfccbdbb..",
			".......cfgcgc.cd....",
			".......ccc.c........",
		],
		"pal": {"a": "#354754", "b": "#ad812d", "c": "#6a7a8a", "d": "#e8b03a", "e": "#ffd23a", "f": "#b4c2ce", "g": "#e8eef4", "h": "#ffffff"}},
	"snowowl_f4": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			"....................",
			"....................",
			"...........c.cccc...",
			".........ccfccdhhcc.",
			".....ccc..cfcghhahc.",
			"...ccgggccccchhaeaa.",
			"...cgddggggccghhahaa",
			"...ccgggddggcchhhca.",
			".....cfgggggccccc...",
			"....cgcgffgcchdd....",
			"....ccccgcchhgcdd...",
			".......cc.ccccbdbb..",
			"...............d....",
			"....................",
		],
		"pal": {"a": "#354754", "b": "#ad812d", "c": "#6a7a8a", "d": "#e8b03a", "e": "#ffd23a", "f": "#b4c2ce", "g": "#e8eef4", "h": "#ffffff"}},
	"snowowl_w1": {"own_outline": true, "gap": 0, "rows": [
			"...............c....",
			"..............cfcc..",
			"...cccc......ccccc..",
			".ccggggc....ccdhhcc.",
			".cddggggcc..cghhahc.",
			"cggggddgggccchhaeaa.",
			".ccfggggggcgcghhahaa",
			"...cffggddgchchhhca.",
			"....cffgffggccccc...",
			"....ccccgcccchdd....",
			"....cgggcchhhhcddd..",
			"....cccfcccgccc..dd.",
			".......c...c..b...b.",
			"..............bbd.b.",
			"................d...",
		],
		"pal": {"a": "#354754", "b": "#ad812d", "c": "#6a7a8a", "d": "#e8b03a", "e": "#ffd23a", "f": "#b4c2ce", "g": "#e8eef4", "h": "#ffffff"}},
	"snowowl_w2": {"own_outline": true, "gap": 0, "rows": [
			".....cccc...ccc.....",
			"...ccggggc..ccccc...",
			"...cddgggc.cfcdhhcc.",
			"..cgggddggcccghhahc.",
			"...cffgdggccchhaeaa.",
			"....cfgggggccghhahaa",
			"....ccffddgchchhhca.",
			"......ccgffgccccc...",
			"........cgfgchhhc...",
			"........ccccchhdd...",
			"......ccgfccchccd...",
			".......cccc.bc..dd..",
			".......c.....bbb.ddb",
			"...............bbd.b",
			".................d..",
		],
		"pal": {"a": "#354754", "b": "#ad812d", "c": "#6a7a8a", "d": "#e8b03a", "e": "#ffd23a", "f": "#b4c2ce", "g": "#e8eef4", "h": "#ffffff"}},
	"snowowl_d1": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			"...cccc.............",
			"cccgcccc............",
			"ccddggggcc..........",
			"..cggddggcc.........",
			"...cfgggggcccccc....",
			"...cccffddgcddhacc..",
			".....cccgggcghaeac..",
			"........cgcchhhahhc.",
			".........cchchhhhac.",
			"...........ccccchca.",
			"............bbddc.a.",
			".............bbdddd.",
			"...............bbddb",
			".................d.b",
		],
		"pal": {"a": "#354754", "b": "#ad812d", "c": "#6a7a8a", "d": "#e8b03a", "e": "#ffd23a", "f": "#b4c2ce", "g": "#e8eef4", "h": "#ffffff"}},
	"snowowl_d2": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			"....................",
			"..ccccc.............",
			".cgggcfc.c..........",
			"..cddgcccgc.........",
			"..ccfgddchgccccc....",
			"....cggdgcccddhacc..",
			".....cffgddcghaeac..",
			"......ccccgchhhahhc.",
			"..........chchhhhac.",
			"...........ccccchca.",
			"............bbddc.a.",
			".............bbdddd.",
			"...............bbddb",
			".................d.b",
		],
		"pal": {"a": "#354754", "b": "#ad812d", "c": "#6a7a8a", "d": "#e8b03a", "e": "#ffd23a", "f": "#b4c2ce", "g": "#e8eef4", "h": "#ffffff"}},
	"snowowl_p1": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			".............cccc...",
			".............cdhhcc.",
			"............cghhahc.",
			"............chhaeaa.",
			"........cccccghhahaa",
			".......ccgcccchhhca.",
			"......ccddggccccc...",
			"......cggggggchhc...",
			".....ccffddgchhhc...",
			".....ccgfgggchhc....",
			".....cccgffchhhc....",
			".....ccccccghdcc....",
			".......ccccccd......",
			".........bdd.dbb....",
		],
		"pal": {"a": "#354754", "b": "#ad812d", "c": "#6a7a8a", "d": "#e8b03a", "e": "#ffd23a", "f": "#b4c2ce", "g": "#e8eef4", "h": "#ffffff"}},
	"snowowl_p2": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			"...........ccccc....",
			"...........chddhc...",
			"..........caahhaac..",
			"..........caehheac..",
			"........ccchahaahc..",
			".......ccgcchhahc...",
			"......ccddggccccc...",
			"......cggggggchhc...",
			".....ccffddgchhhc...",
			".....ccgfgggchhc....",
			".....cccgffchhhc....",
			".....ccccccghdcc....",
			".......ccccccd......",
			".........bdd.dbb....",
		],
		"pal": {"a": "#354754", "b": "#ad812d", "c": "#6a7a8a", "d": "#e8b03a", "e": "#ffd23a", "f": "#b4c2ce", "g": "#e8eef4", "h": "#ffffff"}},
	"snowowl_s1": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			"....................",
			"....................",
			".............cccc...",
			".............cdhhcc.",
			"........cccccghhhhc.",
			".......cccccchhhaaa.",
			"......ccggggcghhhhaa",
			".....ccddggggchhhca.",
			".....cgggggggcccc...",
			"....ccffgddggchhc...",
			"....cccfggfgchhhc...",
			".....cccgcccdhgc....",
			".....cccccccdcc.....",
			".........dd.dbb.....",
		],
		"pal": {"a": "#354754", "b": "#ad812d", "c": "#6a7a8a", "d": "#e8b03a", "e": "#ffd23a", "f": "#b4c2ce", "g": "#e8eef4", "h": "#ffffff"}},
	"snowowl_s2": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			"....................",
			"....................",
			".............cccc...",
			"........cccc.cdhhcc.",
			".......ccccccghhhhc.",
			".......cggggchhhaaa.",
			"......cddgggcghhhhaa",
			".....ccggggggchhhca.",
			".....cgggggggcccc...",
			"....ccffgddggchhc...",
			"....cccfggfgchhhc...",
			".....cccgcccdhgc....",
			".....cccccccdcc.....",
			".........dd.dbb.....",
		],
		"pal": {"a": "#354754", "b": "#ad812d", "c": "#6a7a8a", "d": "#e8b03a", "e": "#ffd23a", "f": "#b4c2ce", "g": "#e8eef4", "h": "#ffffff"}},
	# the Crag Hawk, the user's own (29 Nov: 20 x 15; overlay `_bird_frame`)
	"craghawk": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			"....................",
			"...bbbb.............",
			"..bbbbcbb.....bbbb..",
			"bbdddebbbbb..beeadb.",
			"bddffddeeebb.bgahaf.",
			"bbccddffdddbbgggagff",
			"..bcccdddffdbbgggbba",
			"...bbcdcccddbbbbb...",
			"...bbbbddcdbbgff....",
			"..bccffbbbbgggbffe..",
			"...bdbbb.bbbbbef.e..",
			"....b..........f....",
			"....................",
			"....................",
		],
		"pal": {"a": "#1b1714", "b": "#2e2018", "c": "#503a29", "d": "#7a5a3a", "e": "#a78354", "f": "#e8c040", "g": "#c8a878", "h": "#ffea3a"}},
	"craghawk_f2": {"own_outline": true, "gap": 0, "rows": [
			"...bbbb......b......",
			"..bdddebb..bbcb.....",
			".bdffddeeb.bccb.....",
			"..bcdffdeb.bccbbbb..",
			"..bcccfddebbcbeeadb.",
			"...bdcddfdbbcbgahaf.",
			"....bbccfddbbgggagff",
			"......bbcddbgbgggbba",
			".....bbbbdddbbbbb...",
			"...bbfdbdbbbbgff....",
			"..bccffdbddgggbffe..",
			"...bdbbb.bbbbbef.e..",
			"....b..........f....",
			"....................",
			"....................",
		],
		"pal": {"a": "#1b1714", "b": "#2e2018", "c": "#503a29", "d": "#7a5a3a", "e": "#a78354", "f": "#e8c040", "g": "#c8a878", "h": "#ffea3a"}},
	"craghawk_f3": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			"....................",
			"....................",
			"..............bbbb..",
			".............beeadb.",
			"...........b.bgahaf.",
			"........bbbdbgggagff",
			".......bddbbbbgggbba",
			".....bbbdbdebbbbb...",
			"...bbfdbbffedbff....",
			"..bccffbddeedbbffe..",
			"...bdbbdffedbbef.e..",
			"....b.bcdccdbbcf....",
			".....bdcdbdb..b.....",
			"......bbb.b.........",
		],
		"pal": {"a": "#1b1714", "b": "#2e2018", "c": "#503a29", "d": "#7a5a3a", "e": "#a78354", "f": "#e8c040", "g": "#c8a878", "h": "#ffea3a"}},
	"craghawk_f4": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			"....................",
			"....................",
			"..............bbbb..",
			"........b....beeadb.",
			"....bbbbcbbb.bgahaf.",
			"...bddddbbbdbgggagff",
			"...bdffdddebgbgggbba",
			"...bbdddffddbbbbb...",
			"...bbbcdddddbgff....",
			"..bccfbdccbbggbffe..",
			"...bdbbbdbbbbbef.e..",
			"....b...b......f....",
			"....................",
			"....................",
		],
		"pal": {"a": "#1b1714", "b": "#2e2018", "c": "#503a29", "d": "#7a5a3a", "e": "#a78354", "f": "#e8c040", "g": "#c8a878", "h": "#ffea3a"}},
	"craghawk_w1": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			"....bbb.............",
			"...bbbcb............",
			"..bdddbbbb..........",
			"...bffdeebb...bbbb..",
			"...bdddddebbbbeeadb.",
			"...bbcdffddbgbgahaf.",
			"....bbbccddbbgggagff",
			"....bbbbcffdbbgggbba",
			".......bbbbbgbbbb...",
			"...........bbdbfff..",
			"............eb...fe.",
			".............eef..e.",
			"...............f....",
			"....................",
		],
		"pal": {"a": "#1b1714", "b": "#2e2018", "c": "#503a29", "d": "#7a5a3a", "e": "#a78354", "f": "#e8c040", "g": "#c8a878", "h": "#ffea3a"}},
	"craghawk_w2": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			"......bb............",
			"....bbdbbb..........",
			"....bbdddbb.........",
			"....bfbffebb........",
			".....bbdfdebb.......",
			"......bbcddbgbbbb...",
			".......bcffdbeeaab..",
			"........bbddbbgahb..",
			"..........bbgbggaff.",
			"...........bbdbdgba.",
			"............eb.bbb..",
			".............eeeffe.",
			"...............f..e.",
			"...............f....",
		],
		"pal": {"a": "#1b1714", "b": "#2e2018", "c": "#503a29", "d": "#7a5a3a", "e": "#a78354", "f": "#e8c040", "g": "#c8a878", "h": "#ffea3a"}},
	"craghawk_d1": {"own_outline": true, "gap": 0, "rows": [
			"....b...............",
			"....bbbb............",
			"....bcbbbbb.........",
			".....bbddbdb........",
			".....bbdffbdb.......",
			".......bcfebdb......",
			".......bcddbgbbbb...",
			"........bdffbeeaab..",
			".........bddbbgahb..",
			"..........bbbbggaff.",
			"............bdbdgba.",
			"............eb.bbb..",
			"............eee.fffe",
			"..............eef..e",
			"................f...",
		],
		"pal": {"a": "#1b1714", "b": "#2e2018", "c": "#503a29", "d": "#7a5a3a", "e": "#a78354", "f": "#e8c040", "g": "#c8a878", "h": "#ffea3a"}},
	"craghawk_d2": {"own_outline": true, "gap": 0, "rows": [
			"....b...............",
			"....bbb.............",
			"....bcfb..b.........",
			".....bbbbbdb........",
			".....bbbbbgdb.......",
			".......bffbgdb......",
			".......bdfdbgbbbb...",
			"........bcdbbeeaab..",
			"........bbffbbgahb..",
			"..........bdbbggaff.",
			"...........bbdbdgba.",
			"............eb.bbb..",
			"............eee.fffe",
			"..............eef..e",
			"................f...",
		],
		"pal": {"a": "#1b1714", "b": "#2e2018", "c": "#503a29", "d": "#7a5a3a", "e": "#a78354", "f": "#e8c040", "g": "#c8a878", "h": "#ffea3a"}},
	"craghawk_p1": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			"....................",
			"..............bbbb..",
			".............beeadb.",
			"............bbgahaf.",
			".........bbbbgggagff",
			"........bbebbbgggbba",
			".......bdddebbbbb...",
			".......bdffddbggb...",
			"......bbdddddbgb....",
			"......bbccffbgfb....",
			".....bddbcdcbgfb....",
			"....bdffbbcbbdf.....",
			".....bccbbb..bf.....",
			".....bbb..eff.fee...",
		],
		"pal": {"a": "#1b1714", "b": "#2e2018", "c": "#503a29", "d": "#7a5a3a", "e": "#a78354", "f": "#e8c040", "g": "#c8a878", "h": "#ffea3a"}},
	"craghawk_p2": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			"....................",
			"............bbbb....",
			"...........baaeaab..",
			"...........bhggghb..",
			".........bbbagfgab..",
			"........bbebbgfgdb..",
			".......bdddebbagb...",
			".......bdffddbgbb...",
			"......bbdddddbgb....",
			"......bbccffbgfb....",
			".....bddbcdcbgfb....",
			"....bdffbbcbbdf.....",
			".....bccbbb..bf.....",
			".....bbb..eff.fee...",
		],
		"pal": {"a": "#1b1714", "b": "#2e2018", "c": "#503a29", "d": "#7a5a3a", "e": "#a78354", "f": "#e8c040", "g": "#c8a878", "h": "#ffea3a"}},
	"craghawk_s1": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			"....................",
			"....................",
			"....................",
			"....................",
			"............bbb.....",
			"........bbbbeegb....",
			".......bdebdaagb....",
			"......bffdefgggb....",
			"......bdddafbdbb....",
			".....bbccffdbbgb....",
			".....bbbcdcbggb.....",
			".....bfbbbcbfbb.....",
			"....bbcbbbbbf.......",
			"......b..ff.fee.....",
		],
		"pal": {"a": "#1b1714", "b": "#2e2018", "c": "#503a29", "d": "#7a5a3a", "e": "#a78354", "f": "#e8c040", "g": "#c8a878", "h": "#ffea3a"}},
	"craghawk_s2": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			"....................",
			"....................",
			"....................",
			"....................",
			"........bbbbbbb.....",
			".......bdddbeegb....",
			".......bfebdaagb....",
			"......bdddefgggb....",
			"......bdddafbdbb....",
			".....bbccffdbbgb....",
			".....bbbcdcbggb.....",
			".....bfbbbcbfbb.....",
			"....bbcbbbbbf.......",
			"......b..ff.fee.....",
		],
		"pal": {"a": "#1b1714", "b": "#2e2018", "c": "#503a29", "d": "#7a5a3a", "e": "#a78354", "f": "#e8c040", "g": "#c8a878", "h": "#ffea3a"}},
	"craghawk_g1": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			"....................",
			"....................",
			"...bbbbb......bbbb..",
			".bbbbbbcbbb..beeadb.",
			"bbffdeebbbcb.bgahaf.",
			"bbccdffdeebdbgggagff",
			"..bbdccdffdbbbgggbba",
			"....bbbdcccbbbbbb...",
			"...bbfdbbbbgggff....",
			"..bccffdbddgggbffe..",
			"...bdbbb.bbbbbef.e..",
			"....b..........f....",
			"....................",
			"....................",
		],
		"pal": {"a": "#1b1714", "b": "#2e2018", "c": "#503a29", "d": "#7a5a3a", "e": "#a78354", "f": "#e8c040", "g": "#c8a878", "h": "#ffea3a"}},
	"craghawk_g2": {"own_outline": true, "gap": 0, "rows": [
			"....................",
			"....................",
			"....................",
			".......b......bbbb..",
			"...bbbbcbbb..beeadb.",
			".bbbbbbbbbcb.bgahaf.",
			"bbffdeeeeebdbgggagff",
			"bbccdffdffdbbbgggbba",
			"..bbdccdcccbbbbbb...",
			"...bbbbbbbbgggff....",
			"..bccffdbddgggbffe..",
			"...bdbbb.bbbbbef.e..",
			"....b..........f....",
			"....................",
			"....................",
		],
		"pal": {"a": "#1b1714", "b": "#2e2018", "c": "#503a29", "d": "#7a5a3a", "e": "#a78354", "f": "#e8c040", "g": "#c8a878", "h": "#ffea3a"}},
	# the Rock Ram, the user's own (29 Nov: 26 x 20; overlay `_charger_frame`)
	"ram": {"own_outline": true, "gap": 0, "rows": [
			"..........................",
			"................aaaa......",
			"...............abdddba....",
			"..............abdbbbdba...",
			"..............adbaabdba...",
			"........aaaaa.adbaabdba...",
			"......aaeeeeeaadbaddbaeaa.",
			"....aaeggggeeeeabbbbaeefa.",
			"...aegggggggggggaddaeeeea.",
			".aaeeegeeeeeeeggeaaegeehha",
			".aeeccgeeecceeegeeeagghhha",
			".aaecgggeecceeeheegeaaahaa",
			"...accegehccchhggeegeaaa..",
			"....aegeehhchhhhggege.....",
			".....egehhhhhhhhghege.....",
			".....egeaaaaaaaaaaeege....",
			"....egeecccc...ccccege....",
			"....ege..ccc...ccc.ege....",
			"....aaa..aaa...aaa.aaa....",
			"....aca..aca...aca.aca....",
		],
		"pal": {"a": "#2a2622", "b": "#5a5248", "c": "#655f55", "d": "#8e8270", "e": "#8a8478", "f": "#ffb03a", "g": "#b3ad9f", "h": "#d8d0c0"}},
	"ram_i2": {"own_outline": true, "gap": 0, "rows": [
			"..........................",
			"................aaaa......",
			"...............abdddba....",
			"..............abdbbbdba...",
			"........aaaaa.adbaabdba...",
			".......aeeeeeaadbaabdba...",
			"......aggggeeeadbaddbaeaa.",
			"....aagggggggggabbbbaeefa.",
			"...aeegeeeeeeeggaddaeeeea.",
			".aaeeeeeeeeeeeegeaaegeehha",
			".aeeccgeeecceeeeeeeagghhha",
			".aaecgggeecchhhheegeaaahaa",
			"...accegehccchhggeegeaaa..",
			"....aegeehhchhhhggege.....",
			".....egehhhhhhhhghege.....",
			".....egeaaaaaaaaaaeege....",
			"....egeecccc...ccccege....",
			"....ege..ccc...ccc.ege....",
			"....aaa..aaa...aaa.aaa....",
			"....aca..aca...aca.aca....",
		],
		"pal": {"a": "#2a2622", "b": "#5a5248", "c": "#655f55", "d": "#8e8270", "e": "#8a8478", "f": "#ffb03a", "g": "#b3ad9f", "h": "#d8d0c0"}},
	"ram_w1": {"own_outline": true, "gap": 0, "rows": [
			"..........................",
			"................aaaa......",
			"...............abdddba....",
			"..............abdbbbdba...",
			"..............adbaabdba...",
			"........aaaaa.adbaabdba...",
			"......aaeeeeeaadbaddbaeaa.",
			"....aaeggggeeeeabbbbaeefa.",
			"...aegggggggggggaddaeeeea.",
			".aaeeegeeeeeeeggeaaegeehha",
			".aeeccgeeecceeegeeeagghhha",
			".aaecgggeecceeeheegeaaahaa",
			"...accegehccchhggeegeaaa..",
			"....aegeehhchhhhggege.....",
			".....egehhhhhhhhgheege....",
			".....egeaaaaaaaaaaceege...",
			".....eegeccc.....cccege...",
			"......egeaaa......ccaaa...",
			"......aaaaca......aaaca...",
			"......aca.........aca.....",
		],
		"pal": {"a": "#2a2622", "b": "#5a5248", "c": "#655f55", "d": "#8e8270", "e": "#8a8478", "f": "#ffb03a", "g": "#b3ad9f", "h": "#d8d0c0"}},
	"ram_w2": {"own_outline": true, "gap": 0, "rows": [
			"..........................",
			"..........................",
			"................aaaa......",
			"...............abdddba....",
			"..............abdbbbdba...",
			"..............adbaabdba...",
			"........aaaaa.adbaabdba...",
			"......aaeeeeeaadbaddbaeaa.",
			"....aaeggggeeeeabbbbaeefa.",
			"...aegggggggggggaddaeeeea.",
			".aaeeegeeeeeeeggeaaegeehha",
			".aeeccgeeecceeegeeeagghhha",
			".aaecgggeecceeeheegeaaahaa",
			"...accegehccchhggeegeaaa..",
			"....aegeehhchhhhggege.....",
			".....egehhhhhhhhgheeege...",
			"....egeeaaaaaaaaaac.eege..",
			"....ege...ccc...ccc..eege.",
			"....aaa...aaa...aaa...aaa.",
			"....aca...aca...aca...aca.",
		],
		"pal": {"a": "#2a2622", "b": "#5a5248", "c": "#655f55", "d": "#8e8270", "e": "#8a8478", "f": "#ffb03a", "g": "#b3ad9f", "h": "#d8d0c0"}},
	"ram_w3": {"own_outline": true, "gap": 0, "rows": [
			"..........................",
			"................aaaa......",
			"...............abdddba....",
			"..............abdbbbdba...",
			"..............adbaabdba...",
			"........aaaaa.adbaabdba...",
			"......aaeeeeeaadbaddbaeaa.",
			"....aaeggggeeeeabbbbaeefa.",
			"...aegggggggggggaddaeeeea.",
			".aaeeegeeeeeeeggeaaegeehha",
			".aeeccgeeecceeegeeeagghhha",
			".aaecgggeecceeeheegeaaahaa",
			"...accegehccchhggeegeaaa..",
			"....aegeehhchhhhggege.....",
			".....egehhhhhhhhgheege....",
			"....egeeaaaaaaaaaacege....",
			"..egeee.cccc..cccc.eege...",
			"..ege....ccc..ccc...ege...",
			"..aaa....aaa..aaa...aaa...",
			"..aca....aca..aca...aca...",
		],
		"pal": {"a": "#2a2622", "b": "#5a5248", "c": "#655f55", "d": "#8e8270", "e": "#8a8478", "f": "#ffb03a", "g": "#b3ad9f", "h": "#d8d0c0"}},
	"ram_w4": {"own_outline": true, "gap": 0, "rows": [
			"..........................",
			"..........................",
			"................aaaa......",
			"...............abdddba....",
			"..............abdbbbdba...",
			"..............adbaabdba...",
			"........aaaaa.adbaabdba...",
			"......aaeeeeeaadbaddbaeaa.",
			"....aaeggggeeeeabbbbaeefa.",
			"...aegggggggggggaddaeeeea.",
			".aaeeegeeeeeeeggeaaegeehha",
			".aeeccgeeecceeegeeeagghhha",
			".aaecgggeecceeeheegeaaahaa",
			"...accegehccchhggeegeaaa..",
			"....aegeehhchhhhggege.....",
			"....egeehhhhhhhhghege.....",
			"....egeaaaaaaaaaaaege.....",
			"....aaa.ccc.....aaege.....",
			"....aca.aaa.....acaaa.....",
			"........aca.......aca.....",
		],
		"pal": {"a": "#2a2622", "b": "#5a5248", "c": "#655f55", "d": "#8e8270", "e": "#8a8478", "f": "#ffb03a", "g": "#b3ad9f", "h": "#d8d0c0"}},
	"ram_g1": {"own_outline": true, "gap": 0, "rows": [
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"........aaaaa.............",
			"......aaeeeeeaaaaa........",
			"....aaeggggeeeegaaaa......",
			"...aeggggggggggabdddba....",
			".aaeeegeeeeeeeabdbbbdba...",
			".aeeccgeeecceeadbaabdba...",
			".aaecgggeecceeadbaabdbaa..",
			"...accegehccchadbaddbaea..",
			"....aegeehhchhhabbbbaeeea.",
			".....egehhhhhhhhaddaeggfa.",
			".....egeaaaaaaaaeaaegggea.",
			"....egeecccc.cccegeaggga..",
			"....ege..ccc.cccege.ahaa..",
			"....aaa..aaa.aaaaaa.ahha..",
			"....aca..aca.acaaca.aaaa..",
		],
		"pal": {"a": "#2a2622", "b": "#5a5248", "c": "#655f55", "d": "#8e8270", "e": "#8a8478", "f": "#ffb03a", "g": "#b3ad9f", "h": "#d8d0c0"}},
	"ram_g2": {"own_outline": true, "gap": 0, "rows": [
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"........aaaaa.............",
			"......aaeeeeeaaaaa........",
			"....aaeggggeeeegaaaa......",
			"...aeggggggggggabdddba....",
			".aaeeegeeeeeeeabdbbbdba...",
			".aeeccgeeecceeadbaabdba...",
			".aaecgggeecceeadbaabdbaa..",
			"...accegehccchadbaddbaea..",
			"....aegeehhchhhabbbbaeeea.",
			".....egehhhhhhhhaddaeggfa.",
			".....egeaaaaaaaaeaaegggea.",
			"....egeecccc.cccegeaggga..",
			"....ege..ccc.cccege.ahha..",
			"....aaa..aaa.aaaaaa.aaaa..",
			"....aca..aca.acaaca.aaaa..",
		],
		"pal": {"a": "#2a2622", "b": "#5a5248", "c": "#655f55", "d": "#8e8270", "e": "#8a8478", "f": "#ffb03a", "g": "#b3ad9f", "h": "#d8d0c0"}},
	"ram_wu": {"own_outline": true, "gap": 0, "rows": [
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"................aaaa......",
			"...............abdddba....",
			".......aaaaaa.abdbbbdba...",
			"....aaaeeeeeeaadbaabdba...",
			"...aeeeggggeeeadbaabdba...",
			".aaeegggggggggadbaddbaeaa.",
			".aaeccegeeeceggabbbbaeefa.",
			"...aegggeeecchggaddaeeeea.",
			"....acegehhcchhghaaegeehha",
			"....aegeehhcchhhhheagghhha",
			".....egechhhhhhhhhheaaahaa",
			"....egeeaaaaaaaaaaeaaaaaaa",
			"....ege..ccc....cca....aca",
			"....aaa..aaa....aaa.......",
			"....aca..aca....aca.......",
		],
		"pal": {"a": "#2a2622", "b": "#5a5248", "c": "#655f55", "d": "#8e8270", "e": "#8a8478", "f": "#ffb03a", "g": "#b3ad9f", "h": "#d8d0c0"}},
	"ram_wu2": {"own_outline": true, "gap": 0, "rows": [
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"................aaaa......",
			"...............abdddba....",
			".......aaaaaa.abdbbbdba...",
			"....aaaeeeeeeaadbaabdba...",
			"...aeeeggggeeeadbaabdba...",
			".aaeegggggggggadbaddbaeaa.",
			".aaeccegeeeceggabbbbaeefa.",
			"...aegggeeecchggaddaeeeea.",
			"....acegehhcchhghaaegeehha",
			"....aegeehhcchhhhheagghhha",
			".....egechhhhhhhhhheaaahaa",
			"....egeeaaaaaaaaaaeaegea..",
			"....ege..ccc....cca.ege...",
			"....aaa..aaa....aaa.aaa...",
			"....aca..aca....aca.aca...",
		],
		"pal": {"a": "#2a2622", "b": "#5a5248", "c": "#655f55", "d": "#8e8270", "e": "#8a8478", "f": "#ffb03a", "g": "#b3ad9f", "h": "#d8d0c0"}},
	"ram_c1": {"own_outline": true, "gap": 0, "rows": [
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"................aaaa......",
			"...............abdddba....",
			".......aaaaaa.abdbbbdba...",
			"....aaaeeeeeeaadbaabdba...",
			"..a.aeeggggeeeadbaabdba...",
			"aaeaegggggggggadbaddbaeaa.",
			".aaeccegeeeceggabbbbaeefa.",
			"...aegggeeecchggaddaeeeea.",
			"....acegehhcchhghaaegeehha",
			"....aegeehhcchhhheeagghhha",
			".....egechhhhhhhhhegaaahaa",
			".....eeegeaaaaaaaegeeaaa..",
			".....ccege.....aaege......",
			".....aaaaa.....acaaa......",
			".....acaca.......aca......",
		],
		"pal": {"a": "#2a2622", "b": "#5a5248", "c": "#655f55", "d": "#8e8270", "e": "#8a8478", "f": "#ffb03a", "g": "#b3ad9f", "h": "#d8d0c0"}},
	"ram_c2": {"own_outline": true, "gap": 0, "rows": [
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"................aaaa......",
			"...............abdddba....",
			".......aaaaaa.abdbbbdba...",
			"....aaaeeeeeeaadbaabdba...",
			"..a.aeeggggeeeadbaabdba...",
			"aaeaegggggggggadbaddbaeaa.",
			".aaeccegeeeceggabbbbaeefa.",
			"...aegggeeecchggaddaeeeea.",
			"....acegehhcchhghaaegeehha",
			"....aegeehhcchhhheeagghhha",
			".....egechhhhhhhhheeaaahaa",
			"...egeeeaaaaaaaaaaeaegea..",
			"...ege..aaa......aaaaaa...",
			"...aaa..aca......acaaca...",
			"...aca....................",
		],
		"pal": {"a": "#2a2622", "b": "#5a5248", "c": "#655f55", "d": "#8e8270", "e": "#8a8478", "f": "#ffb03a", "g": "#b3ad9f", "h": "#d8d0c0"}},
	"ram_c3": {"own_outline": true, "gap": 0, "rows": [
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"................aaaa......",
			"...............abdddba....",
			".......aaaaaa.abdbbbdba...",
			"....aaaeeeeeeaadbaabdba...",
			"..a.aeeggggeeeadbaabdba...",
			"aaeaegggggggggadbaddbaeaa.",
			".aaeccegeeeceggabbbbaeefa.",
			"...aegggeeecchggaddaeeeea.",
			"....acegehhcchhghaaegeehha",
			"....aegeehhcchhhheeagghhha",
			"...egeeechhhhhhhhhegaaahaa",
			"..egee.aaaaaaaaaaaeeeega..",
			"..aaa....ccc......acceege.",
			"..aca....aaa......aaa.aaa.",
			".........aca......aca.aca.",
		],
		"pal": {"a": "#2a2622", "b": "#5a5248", "c": "#655f55", "d": "#8e8270", "e": "#8a8478", "f": "#ffb03a", "g": "#b3ad9f", "h": "#d8d0c0"}},
	"ram_c4": {"own_outline": true, "gap": 0, "rows": [
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"................aaaa......",
			"...............abdddba....",
			".......aaaaaa.abdbbbdba...",
			"....aaaeeeeeeaadbaabdba...",
			"..a.aeeggggeeeadbaabdba...",
			"aaeaegggggggggadbaddbaeaa.",
			".aaeccegeeeceggabbbbaeefa.",
			"...aegggeeecchggaddaeeeea.",
			"....acegehhcchhghaaegeehha",
			"....aegeehhcchhhheeagghhha",
			".....eegehhhhhhhhhegaaahaa",
			"......egeaaaaaaaaaeegeaa..",
			"......aaac.....cccaege....",
			"......acaa.....aaa.aaa....",
			".......aca.....aca.aca....",
		],
		"pal": {"a": "#2a2622", "b": "#5a5248", "c": "#655f55", "d": "#8e8270", "e": "#8a8478", "f": "#ffb03a", "g": "#b3ad9f", "h": "#d8d0c0"}},
	"ram_sl1": {"own_outline": true, "gap": 0, "rows": [
			"...............aaaa.......",
			"..............abdddba.....",
			".............abdbbbdba....",
			".............adbaabdba....",
			".............adbaabdba....",
			".............adbaddbaeaa..",
			"..........aaagabbbbaeefa..",
			".........aeegggaddaeeeea..",
			".......aaeghhgheaaegeehha.",
			"......aegggghhhheeagghhha.",
			".....aegggcchhhhhegaaahaa.",
			".....agggecchhhheeege.a...",
			"....aceeehccchheaaeeege...",
			"..aaecceghchhhaaaca.ege...",
			"..aeecegeehhea......aaa...",
			"..aaeegeehhaa.......aca...",
			"....egeeaeac..............",
			"....ege..acc..............",
			"....aaa..aaa..............",
			"....aca..aca..............",
		],
		"pal": {"a": "#2a2622", "b": "#5a5248", "c": "#655f55", "d": "#8e8270", "e": "#8a8478", "f": "#ffb03a", "g": "#b3ad9f", "h": "#d8d0c0"}},
	"ram_sl2": {"own_outline": true, "gap": 0, "rows": [
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"........aaaaaa............",
			"...aaaaaeeeeeeaa..........",
			".aaeeeeeggggeeeeaa........",
			".aaeegggggggggggaaaa......",
			"...aeeeeeeceeeeabdddbaa...",
			"....aceeeeccheabdbbbdbaa..",
			"....aegeehhchhadbaabdbaea.",
			"....egeehhhcchadbaabdbagga",
			"...egeecchhhhhadbaddbaggfa",
			"...ege.aaaaaaaaabbbbaeggga",
			"...aaa..aaa.....addaaaahaa",
			"...aca..aca......aaaca.aca",
		],
		"pal": {"a": "#2a2622", "b": "#5a5248", "c": "#655f55", "d": "#8e8270", "e": "#8a8478", "f": "#ffb03a", "g": "#b3ad9f", "h": "#d8d0c0"}},
	"ram_r": {"own_outline": true, "gap": 0, "rows": [
			"..........................",
			"..........................",
			"..........................",
			"................aaaa......",
			"...............abdddba....",
			"........aaaaa.abdbbbdba...",
			"......aaeeeeeaadbaabdba...",
			"....aaeggggeeeadbaabdba...",
			"...aegggggggggadbaddbaeaa.",
			".aaeeegeeeeeeegabbbbaeefa.",
			".aeeccgeeecceeegaddaeeeea.",
			".aaecgggeecceeeheaaegeehha",
			"...accegehccchhggeeagghhha",
			"....aegeehhchhhhggeeaaahaa",
			".....egehhhhhhhhgheegeaa..",
			".....egeaaaaaaaaaaaeege...",
			".....ege.cccc...ccc.eeege.",
			".....ege..ccc...ccc...ege.",
			".....aaa..aaa...aaa...aaa.",
			".....aca..aca...aca...aca.",
		],
		"pal": {"a": "#2a2622", "b": "#5a5248", "c": "#655f55", "d": "#8e8270", "e": "#8a8478", "f": "#ffb03a", "g": "#b3ad9f", "h": "#d8d0c0"}},
	"ram_s": {"own_outline": true, "gap": 0, "rows": [
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"................aaaa......",
			"...............abdddba....",
			"..............abdbbbdba...",
			"..........a...adbaabdba...",
			"......aaaaeaaaadbaabdba...",
			".....aeeegeeeeadbaddbaeaa.",
			"...aaeggggggeeeabbbbaeeea.",
			"...aeggggeeeggggaddaeeeaa.",
			".aaegggeeeeceggggaaegeehha",
			".aeeeegeeeecchggeegagghhha",
			".aaeegeeehcchhhgheegaaahaa",
			"...aeeegehhchhhhhhegeeaa..",
			"...aaaaaahhhhhhhhhaaaea...",
			"......acaaaaaaaaaaacaa....",
		],
		"pal": {"a": "#2a2622", "b": "#5a5248", "c": "#655f55", "d": "#8e8270", "e": "#8a8478", "f": "#ffb03a", "g": "#b3ad9f", "h": "#d8d0c0"}},
	"ram_s2": {"own_outline": true, "gap": 0, "rows": [
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"..........................",
			"................aaaa......",
			"...............abdddba....",
			"..........a...abdbbbdba...",
			"......aaaaeaaaadbaabdba...",
			".....aeeegeeeeadbaabdba...",
			"...aaeggggggeeadbaddbaeaa.",
			"...aeggggeeegggabbbbaeeea.",
			"..aegggeeeecegggaddaeeeaa.",
			".aeeeeeeeeecchgggaaegeehha",
			".aeecegeehcchhhgeegagghhha",
			".aaeegeechhchhhhheegaaahaa",
			"...aeeegehhhhhhhhhegeeaa..",
			"...aaaaaahhhhhhhhhaaaea...",
			"......acaaaaaaaaaaacaa....",
		],
		"pal": {"a": "#2a2622", "b": "#5a5248", "c": "#655f55", "d": "#8e8270", "e": "#8a8478", "f": "#ffb03a", "g": "#b3ad9f", "h": "#d8d0c0"}},
	# Vulkhar, the user's own (28 Nov: two sheets, normal and enraged; overlay `_golem_frame`)
	"golem_s1": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"...........aaaa.........................",
			"..........agllgaaa.....aa...............",
			".........aglgglaccaaaaaleaa.............",
			".......aaagggghgaggcalphplla............",
			"......aggaggghggalgcalllaapla...........",
			"......aggaggghgaaggaelaappaaaa..........",
			".....aegggaagghheagaealpllppgaa.........",
			".....aegggggaahhhahagallllllgaa.........",
			".....ahheehhehhhhachagllllhhhha.........",
			".....acchhheehhhhaccahgghhghhha.........",
			".....acccchehhhhagchaehhhgghhaa.........",
			".....aaecchehhhhalggheeehghhhaa.........",
			".....aaeechchhhhaggghagehehhhaa.........",
			".....aaaaahcheaaggghhhaahehaagla........",
			".....aaaaaaaaagggggchhllaaaglaapa.......",
			".....aallacccchhhgcchlllaagaappaaa......",
			"....aglgglacccggggchhllllaalpllppga.....",
			"....agggggacccglllghhhalhaallllllga.....",
			"...aegggghhacggggggghhalhagllllhhhha....",
			"...aheehhehacccglggheealhahgghhghhha....",
			"...achhheehhaccggllgeealaaehhhgghha.....",
			"....ccchehhhaaacggghecaalpeeehghhha.....",
			"....aechchhhaglaaghhaaaallagehehhha.....",
			".....aahchaagggcgaaa..aglllaahehaa......",
			"........aaaaaaaaaaaa..aaaaaaaaaaaa......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_s2": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"...........aaaa.........................",
			"..........agllgaaa.....aa...............",
			".........aglgglaccaaaaaleaa.............",
			".......aaaggggigaggcalpiplla............",
			"......aggagggiggalgcalllaapla...........",
			"......aggagggigaaggaelaappaaaa..........",
			".....aegggaaggiieagaealpllppgaa.........",
			".....aegggggaaiiiaiagallllllgaa.........",
			".....aiieeiiehhhhaciaglllliiiia.........",
			".....acciiieehhhhaccaiggiighhha.........",
			".....acccciehhhhagciaeiiigghhaa.........",
			".....aaecciehhhhalggieeeighhhaa.........",
			".....aaeecichhhhagggiageiehhhaa.........",
			".....aaaaaicheaagggiiiaaiehaagla........",
			".....aaaaaaaaagggggciillaaaglaapa.......",
			".....aallacccchhhgccilllaagaappaaa......",
			"....aglgglacccggggciillllaalpllppga.....",
			"....agggggacccglllgiiialiaallllllga.....",
			"...aeggggiiacgggggggiialiaglllliiiia....",
			"...aieeiiehacccglggieealiaiggiighhha....",
			"...aciiieehhaccggllgeealaaeiiigghha.....",
			"....ccciehhhaaacgggiecaalpeeeighhha.....",
			"....aecichhhaglaagiiaaaallageiehhha.....",
			".....aaichaagggcgaaa..aglllaaiehaa......",
			"........aaaaaaaaaaaa..aaaaaaaaaaaa......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_k1": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"...........aaaa........aa...............",
			"..........agllgaaa...aaleaa.............",
			".........aglgglaccaaalpiplla............",
			".......aaaggggigaggcalllippla...........",
			"......aggagggiggalgaelllaallla..........",
			"......aggagggigaaggaelaappaaaea.........",
			".....aegggaaggiieagagalpllppgaa.........",
			".....aegggggaaiiiailaallllllgaa.........",
			".....aiieeiiehhhhaciaglllliiiia.........",
			".....acciiieehhhhaccaiggiighhha.........",
			".....acccciehhhhagciaeiiigghhaa.........",
			".....aaecciehhhhalggieeeighhhaa.........",
			".....aaeecichhhhagggiageiehhhaa.........",
			".....aaaaaicheaagggiiiaaiehaagla........",
			".....aaaaaaaaagggggciillaaaglaapa.......",
			".....aallacccchhhgccilllaagaappaaa......",
			"....aglgglacccggggciillllaalpllppga.....",
			"....agggggacccglllgiiialiaallllllga.....",
			"...aeggggiiacgggggggiialiaglllliiiia....",
			"...aieeiiehacccglggieealiaiggiighhha....",
			"...aciiieehhaccggllgeealaaeiiigghha.....",
			"....ccciehhhaaacgggiecaalpeeeighhha.....",
			"....aecichhhaglaagiiaaaallageiehhha.....",
			".....aaichaagggcgaaa..aglllaaiehaa......",
			"........aaaaaaaaaaaa..aaaaaaaaaaaa......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_k2": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................aa...............",
			".....................aaleaa.............",
			"...........aaaa.....alpoplla............",
			"..........agllgaaa..allloppla...........",
			".........aglgglaccaaelllolllla..........",
			".......aaaggggigaggaelgeoaaeeea.........",
			"......aggagggiggalgaggggaauwaaa.........",
			"......aggagggigaaggoagaappaaaaa.........",
			".....aegggaaggiieaglaalpllppga..........",
			".....aegggggaaiiiaollallllllga..........",
			".....aiieeiiehhhhacoagllllooooa.........",
			".....acciiieehhhhaccaoggooghhha.........",
			".....acccciehhhhagcoaeooogghhaa.........",
			".....aaecciehhhhalggueeeoghhhala........",
			".....aaeecichhhhagggoageoehhhaaaa.......",
			"....aaaaaaicheaagggoouaaoehaaagla.......",
			".....aeggaaaaagggggcoulllaaaglaapa......",
			"....aeaagacccchhhgcculllllagaappaaa.....",
			"....aallaaacccggggcoullllcaalpllppga....",
			"...aglggllacccglllgouoolcaaallllllga....",
			"...aggggggeacgggggggoocellagllllooooa...",
			"..aeggggiiiacccglggoeeealaaoggooghhha...",
			"..aieeiiehhhaccggllgeeaaagaeooogghha....",
			"..aciiieehhagaacgggoeaagllpeeeoghhha....",
			"...ccciehhhaggiaagooaaaglloageoehhha....",
			"...aecichhhaaaaa..aa.aaoaaaaaaoehaa.....",
			"....aaichaallleaa.....aalpppgaaaa.......",
			".......aaagggglcga.....allllpcla........",
			"........aegggggcgaaa..aglllllclaaa......",
			"........aaaaaaaaaaaa..aaaaaaaaaaaa......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_k3": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................aa...............",
			".....................aaleaa.............",
			"....................alprplla............",
			"....................alllrppla...........",
			"...................aelllrlllla.aa.......",
			"...................aelgeraaeeaappaaa....",
			"......aa...aaaa....agggggruwalpllppga...",
			"....aallaaagllgaaa..agggreeeallllllga...",
			"...aglgglaglgglaccaaagggreaagllllrrrra..",
			"...agggaaaggggogaggccagggraarggrughhha..",
			"..aeggaggagggoggalgclcaaaaeaerrrgghha...",
			"..aoeeaggagggogaaggrppaappaaeeerghhha...",
			"..acoaegggaaggooeagllalpllppagerehhha...",
			"...ccaegggggaaoooarllallllllgaarehaar...",
			"..aaeaooeeooehhhhacragllllrrrralaapaa...",
			"..aaaaccoooeehhhhaccarggrughhhallrrra...",
			"..aegaccccoehhhhagcraerrrgghhagrughha...",
			"..aoeoaeccoehhhhalggueeerghhharrgghaa...",
			"..acooaeecochhhhagggragerehhhaerghha....",
			"...ccoeaaaocheaagggrrwaarehaaaareha.....",
			"....aochaaaaaagggggcrulllaa.....aa......",
			"......aa.acccchhhgccullllla.............",
			"..........acccggggcrwllllca.............",
			"..........acccglllgrurrlca..............",
			"...........acgggggggrrceea..............",
			"..........aacccglggreeeaaa..............",
			"..........aeaccggllgaaalllpa............",
			"..........aooaacgggragllllpa............",
			".........aeeeooaagrragglllra............",
			".........aeeeggea.aaarrrrala............",
			".........aaaaaaga...aggaagla............",
			".........aaegggaa...aaagllpra...........",
			".........aooggoa......agllrga...........",
			".........aaaaaaa......araaaaa...........",
			".........agllleaa.....aalpppgaa.........",
			".........agggglcga.....allllpcla........",
			"........aegggggcgaaa..aglllllclaaa......",
			"........aaaaaaaaaaaa..aaaaaaaaaaaa......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_k4": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................aa...............",
			".....................aaleaa.............",
			"....................alprplla............",
			"....................alllrppla...........",
			"...................aelllrlllla..........",
			"...........aaaa....aelgeraaeeea.........",
			"..........agllgaaa.agggggruwaaa.........",
			".........aglgglaccaaagggreeeuaa.........",
			".......aaaggggogaggcagggreeeea..........",
			"......aggagggoggalgclaggaaraaa..........",
			"......aggagggogaaggrppaappaaaa..........",
			".....aegggaaggooeagllalpllppga..........",
			".....aegggggaaoooarllallllllga..........",
			".....aooeeooehhhhacragllllrrrra.........",
			".....accoooeehhhhaccarggrughhha.........",
			".....accccoehhhhagcraerrrgghhaa.........",
			"....aeaeccoehhhhalggueeerghhhala........",
			"....aeaeecochhhhagggragerehhhaaaa.......",
			"...aaaaaaaocheaagggrrwaarehaaaaaaa......",
			"....aegggaaaaagggggcrulllaaaaappaaa.....",
			"...aegggeacccchhhgcculllllaalpllppga....",
			"...aeaageaacccggggcrwllllcaallllllga....",
			"...aallaaaacccglllgrurrlcaagllllrrrra...",
			"..aglgglleaacgggggggrrceeaarggrughhha...",
			"..aggggggeaacccglggreeeaaaaerrrgghha....",
			".aeggggooooaaccggllgaaalllpeeerghhha....",
			".aoeeooehhhaoaacgggragllllpagerehhha....",
			".acoooeehhaeeooaagrragglllraaarehaa.....",
			"..cccoehhhaeeggea.aaarrrrala...aa.......",
			"..aecochhhaaaaaga...aggaagla............",
			"...aaochaaaegggaa...aaagllpra...........",
			"......aa.aooggoa......agllrga...........",
			".........aaaaaaa......araaaaa...........",
			".........agllleaa.....aalpppgaa.........",
			".........agggglcga.....allllpcla........",
			"........aegggggcgaaa..aglllllclaaa......",
			"........aaaaaaaaaaaa..aaaaaaaaaaaa......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................aa...............",
			".....................aaleaa.............",
			"....................alpoplla............",
			"....................allloppla...........",
			"...........aaaa....aelllolllla..........",
			"..........agllgaaa.aelgeoaaeeea.........",
			".........aglgglaccaagggggouwaaa.........",
			".......aaaggggigaggcagggoeeeuaa.........",
			"......aggagggiggalgcagggaaeeea..........",
			"......aggagggigaaggopaaappaaaa..........",
			".....aegggaaggiieagllalpllppga..........",
			".....aegggggaaiiiaollallllllga..........",
			".....aiieeiiehhhhacoagllllooooa.........",
			".....acciiieehhhhaccaoggooghhha.........",
			".....acccciehhhhagcoaeooogghhaa.........",
			"....aeaecciehhhhalggueeeoghhhala........",
			"....aeaeecichhhhagggoageoehhhagga.......",
			"...aaaaaaaicheaagggoouaaoehaaaaaa.......",
			"....aegggaaaaagggggcoulllaagglllaa......",
			"...aegggeacccchhhgcculllllaglaalpa......",
			"...aeaageaacccggggcoullllcaaappaaa......",
			"...aallaaaacccglllgouoolcaalpllppga.....",
			"..aglgglleaacgggggggooceeaallllllga.....",
			"..aggggggeaacccglggoeeeaaagllllooooa....",
			".aeggggiiiiaaccggllgaaallaoggooghhha....",
			".aieeiiehhhaiaacgggoaglllaeooogghha.....",
			".aciiieehhaeeiiaagooaggllleeeoghhha.....",
			"..ccciehhhaeeggea.aaaooooaageoehhha.....",
			"..aecichhhaaaaaga...aggaaglaaoehaa......",
			"...aaichaaaegggaa...aaagllpoa.aa........",
			"......aa.aiiggia......aglloga...........",
			".........aaaaaaa......aoaaaaa...........",
			".........agllleaa.....aalpppgaa.........",
			".........agggglcga.....allllpcla........",
			"........aegggggcgaaa..aglllllclaaa......",
			"........aaaaaaaaaaaa..aaaaaaaaaaaa......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_i2": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................aa...............",
			".....................aaleaa.............",
			"....................alprplla............",
			"....................alllrppla...........",
			"...........aaaa....aelllrlllla..........",
			"..........agllgaaa.aelgeraaeeea.........",
			".........aglgglaccaagggggruwaaa.........",
			".......aaaggggogaggcagggreeeuaa.........",
			"......aggagggoggalgcagggaaeeea..........",
			"......aggagggogaaggrpaaappaaaa..........",
			".....aegggaaggooeagllalpllppga..........",
			".....aegggggaaoooarllallllllga..........",
			".....aooeeooehhhhacragllllrrrra.........",
			".....accoooeehhhhaccarggrughhha.........",
			".....accccoehhhhagcraerrrgghhaa.........",
			"....aeaeccoehhhhalggueeerghhhala........",
			"....aeaeecochhhhagggragerehhhagga.......",
			"...aaaaaaaocheaagggrrwaarehaaaaaa.......",
			"....aegggaaaaagggggcrulllaagglllaa......",
			"...aegggeacccchhhgcculllllaglaalpa......",
			"...aeaageaacccggggcrwllllcaaappaaa......",
			"...aallaaaacccglllgrurrlcaalpllppga.....",
			"..aglgglleaacgggggggrrceaaallllllga.....",
			"..aggggggeaacccglggreeaagagllllrrrra....",
			".aeggggooooaaccggllgaagllarggrughhha....",
			".aoeeooehhhaoaacgggraglllaerrrgghha.....",
			".acoooeehhaeeooaagrrarrrraeeerghhha.....",
			"..cccoehhhaaaaaga.aaaggaagagerehhha.....",
			"..aecochhhaegggaa...agagllpaarehaa......",
			"...aaochaaooggoa.....aagllrga.aa........",
			"......aa.aaaaaaa......araaaaa...........",
			".........agllleaa.....aalpppgaa.........",
			".........agggglcga.....allllpcla........",
			"........aegggggcgaaa..aglllllclaaa......",
			"........aaaaaaaaaaaa..aaaaaaaaaaaa......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_m1": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................aa...............",
			".....................aaleaa.............",
			"....................alpoplla............",
			"....................allloppla...........",
			"...........aaaa....aelllolllla..........",
			"..........agllgaaa.aelgeoaaeeea.........",
			".........aglgglaccaagggggouwaaa.........",
			".......aaaggggigaggcagggoeeeuaa.........",
			"......aggagggiggalgcagggaaeeea..........",
			"......aggagggigaaggopaaappaaaa..........",
			".....aegggaaggiieagllalpllppga..........",
			".....aegggggaaiiiaollallllllga..........",
			".....aiieeiiehhhhacoagllllooooa.........",
			".....acciiieehhhhaccaoggooghhha.........",
			".....acccciehhhhagcoaeooogghhaa.........",
			"....aeaecciehhhhalggueeeoghhhala........",
			"....aeaeecichhhhagggoageoehhhaaaa.......",
			"...aaaaaaaicheaagggoouaaoehaaaaaaa......",
			"....aegggaaaaagggggcoulllaaaaappaaa.....",
			"...aegggeacccchhhgcculllllaalpllppga....",
			"...aegggeaacccggggcoullllcaallllllga....",
			"...aeaageaacccglllgouoolcaagllllooooa...",
			"...aallaaaaacgggggggoocealaoggooghhha...",
			"..aglgglleaacccglggoeeaallaeooogghha....",
			"..aggggggeaeaccggllgeaglllleeeoghhha....",
			".aeggggiiiiaeaacgggoaggllllageoehhha....",
			".aieeiiehhhaiigaagooagggllolaaoehaa.....",
			".aciiieehhaeggiia.aa.agggollagaaa.......",
			"..ccciehhhaaaggea.....aoogaagla.........",
			"..aecichhhageaea.......agagllpoa........",
			"...aaichaaggggea........aaglloga........",
			"......aaaaaaiaa..........aoaaaaa........",
			"......agllleaa...........aalpppgaa......",
			"......agggglcga...........allllpcla.....",
			".....aegggggcgaaa........aglllllclaaa...",
			".....aaaaaaaaaaaa........aaaaaaaaaaaa...",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_m2": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................aa...............",
			".....................aaleaa.............",
			"....................alpoplla............",
			"....................allloppla...........",
			"...........aaaa....aelllolllla..........",
			"..........agllgaaa.aelgeoaaeeea.........",
			".........aglgglaccaagggggouwaaa.........",
			".......aaaggggigaggcagggoeeeuaa.........",
			"......aggagggiggalgcagggaaeeea..........",
			"......aggagggigaaggopaaappaaaa..........",
			".....aegggaaggiieagllalpllppga..........",
			".....aegggggaaiiiaollallllllga..........",
			".....aiieeiiehhhhacoagllllooooa.........",
			".....acciiieehhhhaccaoggooghhha.........",
			"....aacccciehhhhagcoaeooogghhaga........",
			"....aeaecciehhhhalggueeeoghhhaga........",
			"....aaaeecichhhhagggoageoehhhaaa........",
			"....aegaaaicheaagggoouaaoehaalllaa......",
			"...aegggeaaaaagggggcoulllaaglaalpa......",
			"...aegggeacccchhhgcculllllaaappaaa......",
			"...aeeggeaacccggggcoullllcalpllppga.....",
			"...aiiaaieacccglllgouoolcaallllllga.....",
			"....aallaaaacgggggggooceeagllllooooa....",
			"...aglgglleacccglggoaaaaaaoggooghhha....",
			"...aggggggeaaccggllgaggllaeooogghha.....",
			"..aeggggiiiiaaacgggoaglllleeeoghhha.....",
			"..aieeiiehhhaiaaagooooglloageoehhha.....",
			"..aciiieehha.aagggaaagooallaaoehaa......",
			"...ccciehhha.aeaaaaaagaagla...aa........",
			"...aecichhha..agllleaaglloa.............",
			"....aaichaa...agggglaaaaaaa.............",
			".......aa....aegggggcalpppgaa...........",
			".............aaaaaaaaallllpcla..........",
			"....................aglllllclaaa........",
			"....................aaaaaaaaaaaa........",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_m3": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................aa...............",
			".....................aaleaa.............",
			"....................alpoplla............",
			"....................allloppla...........",
			"...........aaaa....aelllolllla..........",
			"..........agllgaaa.aelgeoaaeeea.........",
			".........aglgglaccaagggggouwaaa.........",
			".......aaaggggigaggcagggoeeeuaa.........",
			"......aggagggiggalgcagggaaeeea..........",
			"......aggagggigaaggopaaappaaaa..........",
			".....aegggaaggiieagllalpllppga..........",
			".....aegggggaaiiiaollallllllga..........",
			".....aiieeiiehhhhacoagllllooooa.........",
			".....acciiieehhhhaccaoggooghhha.........",
			".....acccciehhhhagcoaeooogghhaa.........",
			"....aeaecciehhhhalggueeeoghhhala........",
			"....aeaeecichhhhagggoageoehhhagga.......",
			"...aeaaaaaicheaagggoouaaoehaaaaaa.......",
			"....aegaaaaaaagggggcoulllaaggllll.......",
			"....aaallacccchhhgcculllllagllllp.......",
			"....aglgglacccggggcoullllcagllllp.......",
			"....agggggacccglllgouoolcaagaallp.......",
			"...aeggggiiacgggggggaaaeeaaappaaa.......",
			"...aieeiiehacccglggagggaaalpllppga......",
			"...aciiieehhaccggllgggllgallllllga......",
			"....ccciehhhaaacggggogllagllllooooa.....",
			"....aecichhhaeeaagagogllaoggooghhha.....",
			".....aaichaa.aeeeiaagoolaeooogghha......",
			"........aa....aaiaggallooeeeoghhha......",
			"................aogllallaageoehhha......",
			"................aoglllagagaaoehaa.......",
			"...............aaaaalpaaaaaa.aa.........",
			"..............alpppgaaagllleaa..........",
			"..............allllpclagggglcga.........",
			".............aglllllclaaagggcgaaa.......",
			".............aaaaaaaaaaaaaaaaaaaa.......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_m4": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................aa...............",
			".....................aaleaa.............",
			"....................alpoplla............",
			"....................allloppla...........",
			"...........aaaa....aelllolllla..........",
			"..........agllgaaa.aelgeoaaeeea.........",
			".........aglgglaccaagggggouwaaa.........",
			".......aaaggggigaggcagggoeeeuaa.........",
			"......aggagggiggalgcagggaaeeea..........",
			"......aggagggigaaggopaaappaaaa..........",
			".....aegggaaggiieagllalpllppga..........",
			".....aegggggaaiiiaollallllllga..........",
			".....aiieeiiehhhhacoagllllooooa.........",
			".....acciiieehhhhaccaoggooghhha.........",
			"....aacccciehhhhagcoaeooogghhaga........",
			"....aeaecciehhhhalggueeeoghhhaga........",
			"....aaaeecichhhhagggoageoehhhaaa........",
			"....aegaaaicheaagggoouaaoehaalllaa......",
			"...aegaaeaaaaagggggcoulllaagllllpa......",
			"...aaallaacccchhhgcculllllaggaalpa......",
			"...aglggllacccggggcoullllcaaappaaa......",
			"...aggggggacccglllgouooaaaalpllppga.....",
			"..aeggggiiiacgggggggoocaloallllllga.....",
			"..aieeiiehhacccglggoeeagaagllllooooa....",
			"..aciiieehhaaccggllgeeaagaoggooghhha....",
			"...ccciehhhaeaacgggoeaaglaeooogghha.....",
			"...aecichhhaeeeaagooaaoolleeeoghhha.....",
			"....aaichaa.aiieggaaaaggooageoehhha.....",
			".......aa...aeeeaaegaaaaaaoaaoehaa......",
			".............aeaeggialpppgaa..aa........",
			".............aaaaaaaallllpcla...........",
			"...............agllaglllllclaaa.........",
			"...............agggaaaaaaaaaaaa.........",
			"..............aegggggcgaaa..............",
			"..............aaaaaaaaaaaa..............",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_l1": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................aa...............",
			".....................aaleaa.............",
			"...........aaaa.....alprplla............",
			"..........agllgaaa..alllrppla...........",
			".........aglgglaccaaelllrlllla..........",
			".......aaaggggogaggaelgeraaeeea.........",
			"......aggagggoggalgaggggaauwaaa.........",
			"......aggagggogaaggragaappaaaaa.........",
			".....aegggaaggooeaglaalpllppga..........",
			".....aegggggaaoooarllallllllga..........",
			".....aooeeooehhhhacragllllrrrra.........",
			".....accoooeehhhhaccarggrughhha.........",
			".....accccoehhhhagcraerrrgghhaa.........",
			".....aaeccoehhhhalggueeerghhhala........",
			".....aaeecochhhhagggragerehhhagga.......",
			".....aaaaaocheaagggrrwaarehaaaaaa.......",
			".....aaegaaaaagggggcrulllaagglllaa......",
			".....aeaaacccchhhgcculllllaglaalpa......",
			".....aallaacccggggcrwllllcaaappaaa......",
			"....aglgglacccglllgrurraaaalpllppga.....",
			"....aggggggacgggggggrrcalrallllllga.....",
			"...aeggggooacccglggreeaglagllllrrrra....",
			"...aoeeooehhaccggllgeeallarggrughhha....",
			"...acoooeehhaaacgggreaggaaerrrgghha.....",
			"....cccoehhhaaaaagrraaggaaeeerghhha.....",
			"....aecochhhaleaa.aa..aalpagerehhha.....",
			".....aaochaagglcga.....alllaarehaa......",
			"........aagggggcgaaa..aglllllcaaaa......",
			"........aaaaaaaaaaaa..aaaaaaaaaaaa......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_l2": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................aa...............",
			".....................aaleaa.............",
			"....................alprplla............",
			"....................alllrppla...........",
			"...........aaaa....aelllrlllla..........",
			"..........agllgaaa.aelgeraaeeea.........",
			".........aglgglaccaagggggruwaaa.........",
			".......aaaggggogaggcagggreeeuaaaa.......",
			"......aggagggoggalgcagggaaeeeaappaaa....",
			"....aaaggagggogaaggrpaaappaaalpllppga...",
			"...agaegggaaggooeagllalpllppallllllga...",
			"...agaegggggaaoooarllalllllagllllrrrra..",
			"..aegaooeeooehhhhacragllllrarggrughhha..",
			"..aoeaccoooeehhhhaccarggrugaerrrgghha...",
			"..acoaccccoehhhhagcraerrrggheeerghhha...",
			"...cccaeccoehhhhalggueeerghhagerehhha...",
			"...aecaeecochhhhagggragerehhhaarehaaa...",
			"...aaaoaaaocheaagggrrwaarehaagplaagga...",
			"....gggaaaaaaagggggcrulllaaagalllgga....",
			"....aaaaaacccchhhgccullllla.agaaaaa.....",
			".......aa.acccggggcrwllllca..aaga.......",
			".........aacccglllgrurraaaa....a........",
			"........aeeacgggggggrrcalrga............",
			"........aeaacccglggreeaglrgaa...........",
			".........aggaccggllgeeallaagla..........",
			"........aeggoaacgggreaggagllpra.........",
			"........aeeaaaaaagrraaggagllrga.........",
			".........aagllleaaaa..agaraaaaa.........",
			"..........agggglcga....aaalpppgaa.......",
			".........aegggggcgaaa....allllpcla......",
			".........aaaaaaaaaaaa...aglllllclaaa....",
			"........................aaaaaaaaaaaa....",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_l3": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"...........aaaa........aa...............",
			"..........agllgaaa...aaleaa.............",
			".........aglgglaccaaalprplla............",
			".......aaaggggogaggcalllrppla...........",
			"......aggagggoggalgaelllaallla..........",
			"......aggagggogaaggaelaappaaaea.........",
			".....aegggaaggooeagagalpllppgaa.........",
			".....aegggggaaoooarlaallllllgaa.........",
			".....aooeeooehhhhacragllllrrrra.........",
			".....accoooeehhhhaccarggrughhhap........",
			"....aaccccoehhhhagcraerrrgghharlpa......",
			"...aeeaeccoehhhhalggueeerghhhalllla.....",
			"...aeeaeecochhhhagggragerehhhallllga....",
			"...aaaaaaaocheaagggrrwaarehaagaaaaaaa...",
			"...aegggaaaaaagggggcrulllaaaggaggllll...",
			"..aegggeaacccchhhgccullllla.aaagllllp...",
			"..aeeaaea.acccggggcrwllllca...agaallp...",
			"..aaallaaaacccglllgrurraaaaaa.aappaaa...",
			"..aglgglleaacgggggggrrclpprlgalpllppga..",
			"..aggggggeaacccglggreeelllrlgallllllga..",
			".aeggggooooaaccggllgeealllaaagllllrrrra.",
			".aoeeooehhhaeaacgggrecaglgagarggrughhha.",
			".acoooeehhaaagoaagrraaaggaaaaerrrgghha..",
			"..cccoehhhaleaa...aa..aggalppeeerghhha..",
			"..aecochhhaglcga.......aaalllagerehhha..",
			"...aaochaagggcgaaa......agllllaarehaa...",
			"......aaaaaaaaaaaa......aaaaaaaaaaaa....",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_t1": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"..................aa....................",
			"................aappaaa.................",
			"...............alpllppga................",
			"...............allllllga................",
			"..............agllllrrrra...............",
			"..............arggrughhhaa..............",
			"..............aerrrgghharga.............",
			"...............eeerghhhaggga............",
			"..........aaaa.agerehhhalggga...........",
			".........agllgaaaarehaallllga...........",
			"........aglgglaccaaaarpplllaaa..........",
			"......aaaggggogaggagggagplagga..........",
			".....aggagggoggalgcaggaaalagga..........",
			".....aggagggogaaggragaappaaaga..........",
			"....aegggaaggooeagllalpllppgaa..........",
			"....aegggggaaoooarllallllllga...........",
			"....aooeeooehhhhacragllllrrrra..........",
			"....accoooeehhhhaccarggrughhha..........",
			"....accccoehhhhagcraerrrgghha...........",
			"....aaeccoehhhhalggueeerghhha...........",
			"....aaeecochhhhagggragerehhha...........",
			"...aaaaaaocheaagggrrwaarehaa............",
			"....aeggaaaaagggggcrulllaa..............",
			"...aegggacccchhhgccullllla..............",
			"...aegggeacccggggcrwllllca..............",
			"...aeaageacccglllgrurrlca...............",
			"...aallaaaacgggggggrrceaa...............",
			"..aglgglleacccglggreeaagla..............",
			"..aggggggeaaccggllgaaglllpa.............",
			".aeggggooooaaacgggragllllra.............",
			".aoeeooehhhaooaagrraggllrlla............",
			".acoooeehhaeegggaaaagrrrlaga............",
			"..cccoehhhaaaaaea...aggaagla............",
			"..aecochhhaegggaa...agagllpra...........",
			"...aaochaaooggoa.....aagllrga...........",
			"......aa.aaaaaaa......araaaaa...........",
			".........agllleaa.....aalpppgaa.........",
			".........agggglcga.....allllpcla........",
			"........aegggggcgaaa..aglllllclaaa......",
			"........aaaaaaaaaaaa..aaaaaaaaaaaa......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_t2": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................aa..............",
			"......................aaleaa............",
			".....................alprplla...........",
			".....................alllrppla..........",
			"............aaaa....aelllrlllla.........",
			"...........agllgaaa.aelgeraaeeea........",
			"..........aglgglaccaagggggruwaaa........",
			"........aaaggggogaggcagggreeeuaa.aa.....",
			".......aggagggoggalgcagggaaeeeaaappaaa..",
			".......aggagggogaaggrpaaappaaaalpllaaaa.",
			"......aegggaaggooeagllalpllppgallllargga",
			"......aegggggaaoooarllallllllagllllaguaa",
			"......aooeeooehhhhacragllllrrarggraggrwa",
			"......accoooeehhhhaccarggrughaerrragguaa",
			"......accccoehhhhagcraerrrgghheeeragrga.",
			"......aaeccoehhhhalggueeerghhhagereagga.",
			"......aaeecochhhhagggragerehhhaaarehaa..",
			".....aaaaaaocheaagggrrwaarehaa....aa....",
			"......aeggaaaaagggggcrulllaa............",
			".....aegggacccchhhgccullllla............",
			".....aaaggeacccggggcrwllllca............",
			"....aallaaaacccglllgrurrlca.............",
			"...aglgglleaacgggggggrrceea.............",
			"...aggggggeaacccglggreaaaaa.............",
			"..aeggggooooaaccggllgaggllla............",
			"..aoeeooehhhaeaacgggagglllpga...........",
			"..acoooeehhaeoogaagragrrllrga...........",
			"...cccoehhhaeggooa.aagggralga...........",
			"...aecochhhaaaagea..aggaaglaa...........",
			"....aaochaaegggaa....aagllpra...........",
			".......aaaooggoaa.....agllrga...........",
			".........aaaaaaa......araaaaa...........",
			".........agllleaa.....aalpppgaa.........",
			".........agggglcga.....allllpcla........",
			"........aegggggcgaaa..aglllllclaaa......",
			"........aaaaaaaaaaaa..aaaaaaaaaaaa......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_p1": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			".......................aa...............",
			".....................aappaaa............",
			"....................alpllppga...........",
			"....................allllllga...........",
			"...................agllllooooa..........",
			"...................aoggooghhha..........",
			"...................aeooogghhaa..........",
			"....................eeeoghhhaga.........",
			"...................aageoehhhaga.........",
			"..........aaaa....alpaaoehaaooga........",
			".........agllgaaa.alllagaaolggga........",
			"........aglgglaccaellloapolllggga.......",
			"......aaaggggigagaelgeoagplllggga.......",
			".....aggagggiggalagggggaapllllgga.......",
			".....aggagggigaaggaggaappaaallgaa.......",
			"....aegggaaggiieagagalpllppgaaaa........",
			"....aegggggaaiiiaolaallllllgaga.........",
			"....aiieeiiehhhhacoagllllooooaa.........",
			"....acciiieehhhhaccaoggooghhha..........",
			"....acccciehhhhagcoaeooogghha...........",
			"....aaecciehhhhalggueeeoghhha...........",
			"...aaaeecichhhhagggoageoehhha...........",
			"....aeaaaicheaagggoouaaoehaa............",
			"...aegggaaaaagggggcoulllaa..............",
			"...aeaagacccchhhgccullllla..............",
			"...aallaaacccggggcoullllca..............",
			"..aglggllacccglllgouoolca...............",
			"..aggggggeacgggggggooceaa...............",
			".aeggggiiiacccglggoeeaaglaa.............",
			".aieeiiehhhaccggllgaaglllpa.............",
			".aciiieehhaiaacgggoaggllloga............",
			"..ccciehhhaeiiaagooagggooaga............",
			"..aecichhhaaaaagaaaagooaagla............",
			"...aaichaaaegggaa...agagllpoa...........",
			"......aa.aiiggia....aaaglloga...........",
			".........aaaaaaa......aoaaaaa...........",
			".........agllleaa.....aalpppgaa.........",
			".........agggglcga.....allllpcla........",
			"........aegggggcgaaa..aglllllclaaa......",
			"........aaaaaaaaaaaa..aaaaaaaaaaaa......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_p2": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"......................aa................",
			"....................aaleaa..............",
			"..........aaaa.....alprplla.............",
			".........agllgaaaa.alllrppla............",
			"........aglgglagccaelllrlllla...........",
			"......aaaggggogaggaelgeraaeeea..........",
			".....aggagggoggallaggggaauwaaa..........",
			".....aggagggogaagggagaappaaaaa..........",
			"....aegggaaggooeaggaalpllppga...........",
			"....aegggggaaoooagrlallllllga...........",
			"....aooeeooehhhhaccagllllrrrra..........",
			"....accoooeehhhhaccarggrughhha..........",
			"....accccoehhhhagcraerrrgghhapa..aa.....",
			"....aaeccoehhhhalggueeerghhhaaaaappaaa..",
			"....aaeecochhhhagggragerehhhalalpllppga.",
			"...aeaaaaocheaagggrrwaarehaaglallllllga.",
			"...aallaaaaaagggggcrulllaaggaagllllrrrra",
			"..aglgglacccchhhgcculllllaggaarggrughhha",
			"..aggggggacccggggcrwllllcaaaaaerrrgghha.",
			".aeggggooacccglllgrurrlca...ageeerghhha.",
			".aoeeooehhacgggggggrrceala...aagerehhha.",
			".acoooeehhacccglggreeealppa....aarehaa..",
			"..cccoehhhaaccggllgeealllrga......aa....",
			"..aecochhhaaaacgggreagllrlaa............",
			"...aaochaaggeaaagrraagggralra...........",
			"......aaeogggga..aa.agrralrlga..........",
			".......aaaaaoa.......agagaaaaa..........",
			"......agllleaa........aaalpppgaa........",
			"......agggglcga.........allllpcla.......",
			".....aegggggcgaaa......aglllllclaaa.....",
			".....aaaaaaaaaaaa......aaaaaaaaaaaa.....",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_c1": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................aa...............",
			".....................aaleaa.............",
			"....................alprplla...aa.......",
			"......aa............alllrpplaaappaaa....",
			"....aallaaa........aelllrlllalpllppga...",
			"...aglgglleaaaa....aelgeraaeallllllga...",
			"...aggggggagllgaaa.agggggruagllllrrrra..",
			"..aeggggoaglgglaccaaagggreearggrughhha..",
			"..aoeeoaaaggggogaggcagggreeaerrrgghhaa..",
			"..acooaggagggoggalgclaggaaraeeerghhhaa..",
			"...cccaggagggogaaggrppaappaaagerehhhaa..",
			"...aeaegggaaggooeagllalpllppgaarehaaga..",
			"...aaaegggggaaoooarllallllllgarlaarrra..",
			"..aooaooeeooehhhhacragllllrrrraappaaga..",
			"..aeaaccoooeehhhhaccarggrughhhapllppaa..",
			"..aalaccccoehhhhagcraerrrgghhaglllrrra..",
			"..aeggaeccoehhhhalggueeerghhhargrughha..",
			"..aoeoaeecochhhhagggragerehhhaerrgghaa..",
			"..acooeaaaocheaagggrrwaarehaageerghha...",
			"...ccoehhaaaaagggggcrulllaa..aaareha....",
			"....aochaacccchhhgccullllla......aa.....",
			"......aa..acccggggcrwllllca.............",
			"..........acccglllgrurrlca..............",
			"...........acgggggggrrceea..............",
			"..........aacccglggreeeaaa..............",
			"..........aeaccggllgaaalllpa............",
			"..........aooaacgggragllllpa............",
			".........aeeeooaagrragglllra............",
			".........aeeeggea.aaarrrrala............",
			".........aaaaaaga...aggaagla............",
			".........aaegggaa...aaagllpra...........",
			".........aooggoa......agllrga...........",
			".........aaaaaaa......araaaaa...........",
			".........agllleaa.....aalpppgaa.........",
			".........agggglcga.....allllpcla........",
			"........aegggggcgaaa..aglllllclaaa......",
			"........aaaaaaaaaaaa..aaaaaaaaaaaa......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_c2": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			".....aa........................aa.......",
			"...aallaaa...................aappaaa....",
			"..aglggllea.................alpllppga...",
			"..aggggggea............aa...allllllga...",
			".aeggggooooa.........aaleaaagllllrrrra..",
			".aoeeooehhha........alprpllarggrughhha..",
			".acoooeehha.........alllrppaerrrgghhaa..",
			"..cccoehhha........aelllrllleeerghhhaa..",
			"..aecochhha........aelgeraaeagerehhhaa..",
			"..aaaochaaaaaaa....agggggruwaaarehaaga..",
			"..ooggaaeaagllgaaa..agggreeeaprraarrra..",
			".aeeaageoaglgglaccaaagggreaaarllaaggga..",
			".aeallaaaaggggogaggccagggraraplappaaga..",
			".aalggaggagggoggalgclcaaaaeaapapllppaa..",
			".aegggaggagggogaaggrppaappaaaaglllrrra..",
			".aoeoaegggaaggooeagllalpllppgargrughha..",
			".acooaegggggaaoooarllallllllgaerrgghaa..",
			"..ccoaooeeooehhhhacragllllrrrraerghha...",
			"...aoaccoooeehhhhaccarggrughhhaareha....",
			".....accccoehhhhagcraerrrgghhaggaaa.....",
			"......aeccoehhhhalggueeerghhhaaa........",
			"......aeecochhhhagggragerehhha..........",
			".......aaaocheaagggrrwaarehaa...........",
			".........aaaaagggggcrulllaa.............",
			".........acccchhhgccullllla.............",
			"..........acccggggcrwllllca.............",
			"..........acccglllgrurrlca..............",
			"...........acgggggggrrceea..............",
			"..........aacccglggreeeaaa..............",
			"..........aeaccggllgaaalllpa............",
			"..........aooaacgggragllllpa............",
			".........aeeeooaagrragglllra............",
			".........aeeeggea.aaarrrrala............",
			".........aaaaaaga...aggaagla............",
			".........aaegggaa...aaagllpra...........",
			".........aooggoa......agllrga...........",
			".........aaaaaaa......araaaaa...........",
			".........agllleaa.....aalpppgaa.........",
			".........agggglcga.....allllpcla........",
			"........aegggggcgaaa..aglllllclaaa......",
			"........aaaaaaaaaaaa..aaaaaaaaaaaa......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_d1": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................aa..............",
			"......................aaleaa............",
			"...........aaaa......alprplla...........",
			"..........agllgaaa...alllrppla..........",
			".........aglgglaccaaaelllrlllla.........",
			".......aaaggggogaggcaelgeraaeeea........",
			"......aggagggoggalgcagggaarcaaaa........",
			"......aggagggogaaggrpaaappaaacaa........",
			".....aegggaaggooeagllalpllppgaa.........",
			".....aegggggaaoooarllallllllgaa.........",
			".....aooeeooehhhhacragllllrrrra.........",
			".....accoooeehhhhaccarggrughhha.........",
			"....aaccccoehhhhagcraerrrgghhaga........",
			"....aeaeccoehhhhalggueeerghhhaaa........",
			"....aaaeecochhhhagggragerehhhagla.......",
			"....aegaaaocheaagggrrwaarehaalllpa......",
			"...aegggeaaaaagggggcrulllaagllllpa......",
			"...aegggeacccchhhgcculllllaggllllp......",
			"...aaageeaacccggggcrwllllcagglaarpa.....",
			"..aallaaa.acccglllgrurrlcaaraappaaa.....",
			".aglggllea.acgggggggrrceaaaalpllppga....",
			".aggggggeaaacccglggreeaaglaallllllga....",
			"aeggggooooaoaccggllgaaglllagllllrrrra...",
			"aoeeooehhhaeoaacgggragllllarggrughhha...",
			"acoooeehhaeeeooaagrrarrrraaerrrgghha....",
			".cccoehhhaaaaaaga.aaaggaagleeerghhha....",
			".aecochhhaaegggaa...agagllpagerehhha....",
			"..aaochaaaooggoa.....aagllrgaarehaa.....",
			".....aa..aaaaaaa......araaaaa..aa.......",
			".........agllleaa.....aalpppgaa.........",
			".........agggglcga.....allllpcla........",
			"........aegggggcgaaa..aglllllclaaa......",
			"........aaaaaaaaaaaa..aaaaaaaaaaaa......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_d2": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"...........aaaa.........................",
			"..........agllgaaa......aa..............",
			".........aglgglaccaaa.aaleaa............",
			".......aaaggggigaggccalpoplla...........",
			"......aggagggiggalgclallaappla..........",
			"......aggagggigaaggoaeaappaaala.........",
			".....aegggaaggiieaglaalpllppgaea........",
			".....aegggggaaiiiaolaallllllgaaa........",
			".....aiieeiiehhhhacoagllllooooaa........",
			".....acciiieehhhhaccaoggooghhha.........",
			".....acccciehhhhagcoaeooogghhaa.........",
			".....aaecciehhhhalggueeeoghhhapa........",
			".....aaeecichhhhagggoageoehhhalla.......",
			".....aaaaaicheaagggoouaaoehaallgga......",
			".....aaegaaaaagggggcoulllaagggaaaa......",
			".....aeaaacccchhhgcculllllaaaaaalpa.....",
			".....aallaacccggggcoullllcaaaappaaa.....",
			"....aglgglacccglllgouooaaaaalpllppga....",
			"....aggggggacgggggggoocalogallllllga....",
			"...aeggggiiacccglggoeeagloagllllooooa...",
			"...aieeiiehhaccggllgeealaaaoggooghhha...",
			"...aciiieehhaaacgggoeagaaaaeooogghha....",
			"....ccciehhhaleaagooaagalppeeeoghhha....",
			"....aecichhhaglcgaaa..aalllageoehhha....",
			".....aaichaagggcgaaa..agllllaaoehaa.....",
			"........aaaaaaaaaaaa..aaaaaaaaaaaa......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_d3": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"...........aaaa.........................",
			"..........agllgaaaa.....................",
			".........aglgglagccaaa..................",
			".......aaaggggigagggccaa................",
			"......aggagggiggallgclccaa..............",
			"......aggagggigaagggipaappaaa...........",
			".....aegggaaggiieagglalpllppga..........",
			".....aegggggaaiiiagilallllllga..........",
			".....aiieeiiehhhhaccaglllliiiiaa........",
			".....acciiieehhhhaccaiggiighhhala.......",
			".....acccciehhhhagciaeiiigghhaapla......",
			"......aecciehhhhalggieeeighhhaialla.....",
			".....aaeecichhhhagggiageiehhhapleeea....",
			".....aeaaaicheaagggiiiaaiehaallpaaaa....",
			"....aaaeeaaaaagggggciilllaaiglllaaaa....",
			"...aallaaacccchhhgccillllagggglaappaaa..",
			"..aglgglleacccggggciillllcagggalpllppga.",
			"..aggggggeacccglllgiiiiaaaaaggallllllga.",
			".aeggggiiiiacgggggggiicaligaaaglllliiiia",
			".aieeiiehhhacccglggieeagliga.aiggiighhha",
			".aciiieehhaaaccggllgeeaaaaaa.aeiiigghha.",
			"..ccciehhhallaacgggieaalpppgaaeeeighhha.",
			"..aecichhhagglcaagiiaaallllpclageiehhha.",
			"...aaichaaggggcgaaaa.aglllllclaaaiehaa..",
			"......aaaaaaaaaaaaa..aaaaaaaaaaaa.aa....",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_d4": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"..................aa....................",
			".................appaa..................",
			"................apllppa.................",
			"...............agllliiia....aa..........",
			".............aaaigiighha...gllla........",
			"...........aagpaeiiggha...agggiia.......",
			"......aa..allplleeighha.aaaieihha.......",
			"....aallaaallllllaiehaaappaciehh........",
			"...aglgglagllllllllaaalpllpaichhaa......",
			"...agggggagllllliioiiallllllgaaallaa....",
			"..aeggggiaiiggiighhoaglllliiiialgglla...",
			"..aieeiieaeeiiigghhhoiggiighhaegggiiia..",
			"..aciiieeaeeeeighhhhaeiiigghhaieiiehha..",
			"...ccciehhageeighhhhaeeeighhhaciieeha...",
			"...aeciaaaaggeiehhhhaaaaaehhhacciehha...",
			"....aaaeeeeaaaiehaaagggggaaaa..aicha....",
			"....aaaaaaaaaaaaaaaaaaaaaaaaa....aa.....",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golem_d5": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"...........aa......aa...................",
			"..........appaa...appaa.................",
			".....aa..apllppa.apllppa...aa...........",
			"....glllaglllhhhaglllhhha.gllla.........",
			"...aggghahghhghhahghhghhaaggghha.ala....",
			"...ahehhaehhgghaaehhigha.ahehhhaalgla...",
			"...acheaaaahghha.eehaaaaaachehh.hhhhh...",
			"....aaaeeeeaaaa..aaagggggaaaahh.cchha...",
			"....aaaaaaaaaa...aaaaaaaaaaaaa...aha....",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_s1": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"...........bbbb.........................",
			"..........bjmmjbbb.....bb...............",
			".........bjmjjmbddbbbbbmfbb.............",
			".......bbbjjjjkjbjjdbmqkqmmb............",
			"......bjjbjjjkjjbmjdbmmmbbqmb...........",
			"......bjjbjjjkjbbjjbfmbbqqbbbb..........",
			".....bfjjjbbjjkkfbjbfbmqmmqqjbb.........",
			".....bfjjjjjbbkkkbkbjbmmmmmmjbb.........",
			".....bkkffkkfkkkkbdkbjmmmmkkkkb.........",
			".....bddkkkffkkkkbddbkjjkkjkkkb.........",
			".....bddddkfkkkkbjdkbfkkkjjkkbb.........",
			".....bbfddkfkkkkbmjjkfffkjkkkbb.........",
			".....bbffdkdkkkkbjjjkbjfkfkkkbb.........",
			".....bbbbbkdkfbbjjjkkkbbkfkbbjmb........",
			".....bbbbbbbbbjjjjjdkkmmbbbjmbbqb.......",
			".....bbmmbddddkkkjddkmmmbbjbbqqbbb......",
			"....bjmjjmbdddjjjjdkkmmmmbbmqmmqqjb.....",
			"....bjjjjjbdddjmmmjkkkbmkbbmmmmmmjb.....",
			"...bfjjjjkkbdjjjjjjjkkbmkbjmmmmkkkkb....",
			"...bkffkkfkbdddjmjjkffbmkbkjjkkjkkkb....",
			"...bdkkkffkkbddjjmmjffbmbbfkkkjjkkb.....",
			"....dddkfkkkbbbdjjjkfdbbmqfffkjkkkb.....",
			"....bfdkdkkkbjmbbjkkbbbbmmbjfkfkkkb.....",
			".....bbkdkbbjjjdjbbb..bjmmmbbkfkbb......",
			"........bbbbbbbbbbbb..bbbbbbbbbbbb......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_s2": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"...........bbbb.........................",
			"..........bjmmjbbb.....bb...............",
			".........bjmjjmbddbbbbbmfbb.............",
			".......bbbjjjjnjbjjdbmqnqmmb............",
			"......bjjbjjjnjjbmjdbmmmbbqmb...........",
			"......bjjbjjjnjbbjjbfmbbqqbbbb..........",
			".....bfjjjbbjjnnfbjbfbmqmmqqjbb.........",
			".....bfjjjjjbbnnnbnbjbmmmmmmjbb.........",
			".....bnnffnnfkkkkbdnbjmmmmnnnnb.........",
			".....bddnnnffkkkkbddbnjjnnjkkkb.........",
			".....bddddnfkkkkbjdnbfnnnjjkkbb.........",
			".....bbfddnfkkkkbmjjnfffnjkkkbb.........",
			".....bbffdndkkkkbjjjnbjfnfkkkbb.........",
			".....bbbbbndkfbbjjjnnnbbnfkbbjmb........",
			".....bbbbbbbbbjjjjjdnnmmbbbjmbbqb.......",
			".....bbmmbddddkkkjddnmmmbbjbbqqbbb......",
			"....bjmjjmbdddjjjjdnnmmmmbbmqmmqqjb.....",
			"....bjjjjjbdddjmmmjnnnbmnbbmmmmmmjb.....",
			"...bfjjjjnnbdjjjjjjjnnbmnbjmmmmnnnnb....",
			"...bnffnnfkbdddjmjjnffbmnbnjjnnjkkkb....",
			"...bdnnnffkkbddjjmmjffbmbbfnnnjjkkb.....",
			"....dddnfkkkbbbdjjjnfdbbmqfffnjkkkb.....",
			"....bfdndkkkbjmbbjnnbbbbmmbjfnfkkkb.....",
			".....bbndkbbjjjdjbbb..bjmmmbbnfkbb......",
			"........bbbbbbbbbbbb..bbbbbbbbbbbb......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_k1": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"...........bbbb........bb...............",
			"..........bjmmjbbb...bbmfbb.............",
			".........bjmjjmbddbbbmqnqmmb............",
			".......bbbjjjjnjbjjdbmmmnqqmb...........",
			"......bjjbjjjnjjbmjbfmmmbbmmmb..........",
			"......bjjbjjjnjbbjjbfmbbqqbbbfb.........",
			".....bfjjjbbjjnnfbjbjbmqmmqqjbb.........",
			".....bfjjjjjbbnnnbnmbbmmmmmmjbb.........",
			".....bnnffnnfkkkkbdnbjmmmmnnnnb.........",
			".....bddnnnffkkkkbddbnjjnnjkkkb.........",
			".....bddddnfkkkkbjdnbfnnnjjkkbb.........",
			".....bbfddnfkkkkbmjjnfffnjkkkbb.........",
			".....bbffdndkkkkbjjjnbjfnfkkkbb.........",
			".....bbbbbndkfbbjjjnnnbbnfkbbjmb........",
			".....bbbbbbbbbjjjjjdnnmmbbbjmbbqb.......",
			".....bbmmbddddkkkjddnmmmbbjbbqqbbb......",
			"....bjmjjmbdddjjjjdnnmmmmbbmqmmqqjb.....",
			"....bjjjjjbdddjmmmjnnnbmnbbmmmmmmjb.....",
			"...bfjjjjnnbdjjjjjjjnnbmnbjmmmmnnnnb....",
			"...bnffnnfkbdddjmjjnffbmnbnjjnnjkkkb....",
			"...bdnnnffkkbddjjmmjffbmbbfnnnjjkkb.....",
			"....dddnfkkkbbbdjjjnfdbbmqfffnjkkkb.....",
			"....bfdndkkkbjmbbjnnbbbbmmbjfnfkkkb.....",
			".....bbndkbbjjjdjbbb..bjmmmbbnfkbb......",
			"........bbbbbbbbbbbb..bbbbbbbbbbbb......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_k2": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................bb...............",
			".....................bbmfbb.............",
			"...........bbbb.....bmqsqmmb............",
			"..........bjmmjbbb..bmmmsqqmb...........",
			".........bjmjjmbddbbfmmmsmmmmb..........",
			".......bbbjjjjnjbjjbfmjfsbbfffb.........",
			"......bjjbjjjnjjbmjbjjjjbbvxbbb.........",
			"......bjjbjjjnjbbjjsbjbbqqbbbbb.........",
			".....bfjjjbbjjnnfbjmbbmqmmqqjb..........",
			".....bfjjjjjbbnnnbsmmbmmmmmmjb..........",
			".....bnnffnnfkkkkbdsbjmmmmssssb.........",
			".....bddnnnffkkkkbddbsjjssjkkkb.........",
			".....bddddnfkkkkbjdsbfsssjjkkbb.........",
			".....bbfddnfkkkkbmjjvfffsjkkkbmb........",
			".....bbffdndkkkkbjjjsbjfsfkkkbbbb.......",
			"....bbbbbbndkfbbjjjssvbbsfkbbbjmb.......",
			".....bfjjbbbbbjjjjjdsvmmmbbbjmbbqb......",
			"....bfbbjbddddkkkjddvmmmmmbjbbqqbbb.....",
			"....bbmmbbbdddjjjjdsvmmmmdbbmqmmqqjb....",
			"...bjmjjmmbdddjmmmjsvssmdbbbmmmmmmjb....",
			"...bjjjjjjfbdjjjjjjjssdfmmbjmmmmssssb...",
			"..bfjjjjnnnbdddjmjjsfffbmbbsjjssjkkkb...",
			"..bnffnnfkkkbddjjmmjffbbbjbfsssjjkkb....",
			"..bdnnnffkkbjbbdjjjsfbbjmmqfffsjkkkb....",
			"...dddnfkkkbjjnbbjssbbbjmmsbjfsfkkkb....",
			"...bfdndkkkbbbbb..bb.bbsbbbbbbsfkbb.....",
			"....bbndkbbmmmfbb.....bbmqqqjbbbb.......",
			".......bbbjjjjmdjb.....bmmmmqdmb........",
			"........bfjjjjjdjbbb..bjmmmmmdmbbb......",
			"........bbbbbbbbbbbb..bbbbbbbbbbbb......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_k3": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................bb...............",
			".....................bbmfbb.............",
			"....................bmqtqmmb............",
			"....................bmmmtqqmb...........",
			"...................bfmmmtmmmmb.bb.......",
			"...................bfmjftbbffbbqqbbb....",
			"......bb...bbbb....bjjjjjtvxbmqmmqqjb...",
			"....bbmmbbbjmmjbbb..bjjjtfffbmmmmmmjb...",
			"...bjmjjmbjmjjmbddbbbjjjtfbbjmmmmttttb..",
			"...bjjjbbbjjjjsjbjjddbjjjtbbtjjtvjkkkb..",
			"..bfjjbjjbjjjsjjbmjdmdbbbbfbftttjjkkb...",
			"..bsffbjjbjjjsjbbjjtqqbbqqbbffftjkkkb...",
			"..bdsbfjjjbbjjssfbjmmbmqmmqqbjftfkkkb...",
			"...ddbfjjjjjbbsssbtmmbmmmmmmjbbtfkbbt...",
			"..bbfbssffssfkkkkbdtbjmmmmttttbmbbqbb...",
			"..bbbbddsssffkkkkbddbtjjtvjkkkbmmtttb...",
			"..bfjbddddsfkkkkbjdtbftttjjkkbjtvjkkb...",
			"..bsfsbfddsfkkkkbmjjvffftjkkkbttjjkbb...",
			"..bdssbffdsdkkkkbjjjtbjftfkkkbftjkkb....",
			"...ddsfbbbsdkfbbjjjttxbbtfkbbbbtfkb.....",
			"....bsdkbbbbbbjjjjjdtvmmmbb.....bb......",
			"......bb.bddddkkkjddvmmmmmb.............",
			"..........bdddjjjjdtxmmmmdb.............",
			"..........bdddjmmmjtvttmdb..............",
			"...........bdjjjjjjjttdffb..............",
			"..........bbdddjmjjtfffbbb..............",
			"..........bfbddjjmmjbbbmmmqb............",
			"..........bssbbdjjjtbjmmmmqb............",
			".........bfffssbbjttbjjmmmtb............",
			".........bfffjjfb.bbbttttbmb............",
			".........bbbbbbjb...bjjbbjmb............",
			".........bbfjjjbb...bbbjmmqtb...........",
			".........bssjjsb......bjmmtjb...........",
			".........bbbbbbb......btbbbbb...........",
			".........bjmmmfbb.....bbmqqqjbb.........",
			".........bjjjjmdjb.....bmmmmqdmb........",
			"........bfjjjjjdjbbb..bjmmmmmdmbbb......",
			"........bbbbbbbbbbbb..bbbbbbbbbbbb......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_k4": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................bb...............",
			".....................bbmfbb.............",
			"....................bmqtqmmb............",
			"....................bmmmtqqmb...........",
			"...................bfmmmtmmmmb..........",
			"...........bbbb....bfmjftbbfffb.........",
			"..........bjmmjbbb.bjjjjjtvxbbb.........",
			".........bjmjjmbddbbbjjjtfffvbb.........",
			".......bbbjjjjsjbjjdbjjjtffffb..........",
			"......bjjbjjjsjjbmjdmbjjbbtbbb..........",
			"......bjjbjjjsjbbjjtqqbbqqbbbb..........",
			".....bfjjjbbjjssfbjmmbmqmmqqjb..........",
			".....bfjjjjjbbsssbtmmbmmmmmmjb..........",
			".....bssffssfkkkkbdtbjmmmmttttb.........",
			".....bddsssffkkkkbddbtjjtvjkkkb.........",
			".....bddddsfkkkkbjdtbftttjjkkbb.........",
			"....bfbfddsfkkkkbmjjvffftjkkkbmb........",
			"....bfbffdsdkkkkbjjjtbjftfkkkbbbb.......",
			"...bbbbbbbsdkfbbjjjttxbbtfkbbbbbbb......",
			"....bfjjjbbbbbjjjjjdtvmmmbbbbbqqbbb.....",
			"...bfjjjfbddddkkkjddvmmmmmbbmqmmqqjb....",
			"...bfbbjfbbdddjjjjdtxmmmmdbbmmmmmmjb....",
			"...bbmmbbbbdddjmmmjtvttmdbbjmmmmttttb...",
			"..bjmjjmmfbbdjjjjjjjttdffbbtjjtvjkkkb...",
			"..bjjjjjjfbbdddjmjjtfffbbbbftttjjkkb....",
			".bfjjjjssssbbddjjmmjbbbmmmqffftjkkkb....",
			".bsffssfkkkbsbbdjjjtbjmmmmqbjftfkkkb....",
			".bdsssffkkbffssbbjttbjjmmmtbbbtfkbb.....",
			"..dddsfkkkbffjjfb.bbbttttbmb...bb.......",
			"..bfdsdkkkbbbbbjb...bjjbbjmb............",
			"...bbsdkbbbfjjjbb...bbbjmmqtb...........",
			"......bb.bssjjsb......bjmmtjb...........",
			".........bbbbbbb......btbbbbb...........",
			".........bjmmmfbb.....bbmqqqjbb.........",
			".........bjjjjmdjb.....bmmmmqdmb........",
			"........bfjjjjjdjbbb..bjmmmmmdmbbb......",
			"........bbbbbbbbbbbb..bbbbbbbbbbbb......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................bb...............",
			".....................bbmfbb.............",
			"....................bmqsqmmb............",
			"....................bmmmsqqmb...........",
			"...........bbbb....bfmmmsmmmmb..........",
			"..........bjmmjbbb.bfmjfsbbfffb.........",
			".........bjmjjmbddbbjjjjjsvxbbb.........",
			".......bbbjjjjnjbjjdbjjjsfffvbb.........",
			"......bjjbjjjnjjbmjdbjjjbbfffb..........",
			"......bjjbjjjnjbbjjsqbbbqqbbbb..........",
			".....bfjjjbbjjnnfbjmmbmqmmqqjb..........",
			".....bfjjjjjbbnnnbsmmbmmmmmmjb..........",
			".....bnnffnnfkkkkbdsbjmmmmssssb.........",
			".....bddnnnffkkkkbddbsjjssjkkkb.........",
			".....bddddnfkkkkbjdsbfsssjjkkbb.........",
			"....bfbfddnfkkkkbmjjvfffsjkkkbmb........",
			"....bfbffdndkkkkbjjjsbjfsfkkkbjjb.......",
			"...bbbbbbbndkfbbjjjssvbbsfkbbbbbb.......",
			"....bfjjjbbbbbjjjjjdsvmmmbbjjmmmbb......",
			"...bfjjjfbddddkkkjddvmmmmmbjmbbmqb......",
			"...bfbbjfbbdddjjjjdsvmmmmdbbbqqbbb......",
			"...bbmmbbbbdddjmmmjsvssmdbbmqmmqqjb.....",
			"..bjmjjmmfbbdjjjjjjjssdffbbmmmmmmjb.....",
			"..bjjjjjjfbbdddjmjjsfffbbbjmmmmssssb....",
			".bfjjjjnnnnbbddjjmmjbbbmmbsjjssjkkkb....",
			".bnffnnfkkkbnbbdjjjsbjmmmbfsssjjkkb.....",
			".bdnnnffkkbffnnbbjssbjjmmmfffsjkkkb.....",
			"..dddnfkkkbffjjfb.bbbssssbbjfsfkkkb.....",
			"..bfdndkkkbbbbbjb...bjjbbjmbbsfkbb......",
			"...bbndkbbbfjjjbb...bbbjmmqsb.bb........",
			"......bb.bnnjjnb......bjmmsjb...........",
			".........bbbbbbb......bsbbbbb...........",
			".........bjmmmfbb.....bbmqqqjbb.........",
			".........bjjjjmdjb.....bmmmmqdmb........",
			"........bfjjjjjdjbbb..bjmmmmmdmbbb......",
			"........bbbbbbbbbbbb..bbbbbbbbbbbb......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_i2": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................bb...............",
			".....................bbmfbb.............",
			"....................bmqtqmmb............",
			"....................bmmmtqqmb...........",
			"...........bbbb....bfmmmtmmmmb..........",
			"..........bjmmjbbb.bfmjftbbfffb.........",
			".........bjmjjmbddbbjjjjjtvxbbb.........",
			".......bbbjjjjsjbjjdbjjjtfffvbb.........",
			"......bjjbjjjsjjbmjdbjjjbbfffb..........",
			"......bjjbjjjsjbbjjtqbbbqqbbbb..........",
			".....bfjjjbbjjssfbjmmbmqmmqqjb..........",
			".....bfjjjjjbbsssbtmmbmmmmmmjb..........",
			".....bssffssfkkkkbdtbjmmmmttttb.........",
			".....bddsssffkkkkbddbtjjtvjkkkb.........",
			".....bddddsfkkkkbjdtbftttjjkkbb.........",
			"....bfbfddsfkkkkbmjjvffftjkkkbmb........",
			"....bfbffdsdkkkkbjjjtbjftfkkkbjjb.......",
			"...bbbbbbbsdkfbbjjjttxbbtfkbbbbbb.......",
			"....bfjjjbbbbbjjjjjdtvmmmbbjjmmmbb......",
			"...bfjjjfbddddkkkjddvmmmmmbjmbbmqb......",
			"...bfbbjfbbdddjjjjdtxmmmmdbbbqqbbb......",
			"...bbmmbbbbdddjmmmjtvttmdbbmqmmqqjb.....",
			"..bjmjjmmfbbdjjjjjjjttdfbbbmmmmmmjb.....",
			"..bjjjjjjfbbdddjmjjtffbbjbjmmmmttttb....",
			".bfjjjjssssbbddjjmmjbbjmmbtjjtvjkkkb....",
			".bsffssfkkkbsbbdjjjtbjmmmbftttjjkkb.....",
			".bdsssffkkbffssbbjttbttttbffftjkkkb.....",
			"..dddsfkkkbbbbbjb.bbbjjbbjbjftfkkkb.....",
			"..bfdsdkkkbfjjjbb...bjbjmmqbbtfkbb......",
			"...bbsdkbbssjjsb.....bbjmmtjb.bb........",
			"......bb.bbbbbbb......btbbbbb...........",
			".........bjmmmfbb.....bbmqqqjbb.........",
			".........bjjjjmdjb.....bmmmmqdmb........",
			"........bfjjjjjdjbbb..bjmmmmmdmbbb......",
			"........bbbbbbbbbbbb..bbbbbbbbbbbb......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_m1": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................bb...............",
			".....................bbmfbb.............",
			"....................bmqsqmmb............",
			"....................bmmmsqqmb...........",
			"...........bbbb....bfmmmsmmmmb..........",
			"..........bjmmjbbb.bfmjfsbbfffb.........",
			".........bjmjjmbddbbjjjjjsvxbbb.........",
			".......bbbjjjjnjbjjdbjjjsfffvbb.........",
			"......bjjbjjjnjjbmjdbjjjbbfffb..........",
			"......bjjbjjjnjbbjjsqbbbqqbbbb..........",
			".....bfjjjbbjjnnfbjmmbmqmmqqjb..........",
			".....bfjjjjjbbnnnbsmmbmmmmmmjb..........",
			".....bnnffnnfkkkkbdsbjmmmmssssb.........",
			".....bddnnnffkkkkbddbsjjssjkkkb.........",
			".....bddddnfkkkkbjdsbfsssjjkkbb.........",
			"....bfbfddnfkkkkbmjjvfffsjkkkbmb........",
			"....bfbffdndkkkkbjjjsbjfsfkkkbbbb.......",
			"...bbbbbbbndkfbbjjjssvbbsfkbbbbbbb......",
			"....bfjjjbbbbbjjjjjdsvmmmbbbbbqqbbb.....",
			"...bfjjjfbddddkkkjddvmmmmmbbmqmmqqjb....",
			"...bfjjjfbbdddjjjjdsvmmmmdbbmmmmmmjb....",
			"...bfbbjfbbdddjmmmjsvssmdbbjmmmmssssb...",
			"...bbmmbbbbbdjjjjjjjssdfbmbsjjssjkkkb...",
			"..bjmjjmmfbbdddjmjjsffbbmmbfsssjjkkb....",
			"..bjjjjjjfbfbddjjmmjfbjmmmmfffsjkkkb....",
			".bfjjjjnnnnbfbbdjjjsbjjmmmmbjfsfkkkb....",
			".bnffnnfkkkbnnjbbjssbjjjmmsmbbsfkbb.....",
			".bdnnnffkkbfjjnnb.bb.bjjjsmmbjbbb.......",
			"..dddnfkkkbbbjjfb.....bssjbbjmb.........",
			"..bfdndkkkbjfbfb.......bjbjmmqsb........",
			"...bbndkbbjjjjfb........bbjmmsjb........",
			"......bbbbbbnbb..........bsbbbbb........",
			"......bjmmmfbb...........bbmqqqjbb......",
			"......bjjjjmdjb...........bmmmmqdmb.....",
			".....bfjjjjjdjbbb........bjmmmmmdmbbb...",
			".....bbbbbbbbbbbb........bbbbbbbbbbbb...",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_m2": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................bb...............",
			".....................bbmfbb.............",
			"....................bmqsqmmb............",
			"....................bmmmsqqmb...........",
			"...........bbbb....bfmmmsmmmmb..........",
			"..........bjmmjbbb.bfmjfsbbfffb.........",
			".........bjmjjmbddbbjjjjjsvxbbb.........",
			".......bbbjjjjnjbjjdbjjjsfffvbb.........",
			"......bjjbjjjnjjbmjdbjjjbbfffb..........",
			"......bjjbjjjnjbbjjsqbbbqqbbbb..........",
			".....bfjjjbbjjnnfbjmmbmqmmqqjb..........",
			".....bfjjjjjbbnnnbsmmbmmmmmmjb..........",
			".....bnnffnnfkkkkbdsbjmmmmssssb.........",
			".....bddnnnffkkkkbddbsjjssjkkkb.........",
			"....bbddddnfkkkkbjdsbfsssjjkkbjb........",
			"....bfbfddnfkkkkbmjjvfffsjkkkbjb........",
			"....bbbffdndkkkkbjjjsbjfsfkkkbbb........",
			"....bfjbbbndkfbbjjjssvbbsfkbbmmmbb......",
			"...bfjjjfbbbbbjjjjjdsvmmmbbjmbbmqb......",
			"...bfjjjfbddddkkkjddvmmmmmbbbqqbbb......",
			"...bffjjfbbdddjjjjdsvmmmmdbmqmmqqjb.....",
			"...bnnbbnfbdddjmmmjsvssmdbbmmmmmmjb.....",
			"....bbmmbbbbdjjjjjjjssdffbjmmmmssssb....",
			"...bjmjjmmfbdddjmjjsbbbbbbsjjssjkkkb....",
			"...bjjjjjjfbbddjjmmjbjjmmbfsssjjkkb.....",
			"..bfjjjjnnnnbbbdjjjsbjmmmmfffsjkkkb.....",
			"..bnffnnfkkkbnbbbjssssjmmsbjfsfkkkb.....",
			"..bdnnnffkkb.bbjjjbbbjssbmmbbsfkbb......",
			"...dddnfkkkb.bfbbbbbbjbbjmb...bb........",
			"...bfdndkkkb..bjmmmfbbjmmsb.............",
			"....bbndkbb...bjjjjmbbbbbbb.............",
			".......bb....bfjjjjjdbmqqqjbb...........",
			".............bbbbbbbbbmmmmqdmb..........",
			"....................bjmmmmmdmbbb........",
			"....................bbbbbbbbbbbb........",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_m3": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................bb...............",
			".....................bbmfbb.............",
			"....................bmqsqmmb............",
			"....................bmmmsqqmb...........",
			"...........bbbb....bfmmmsmmmmb..........",
			"..........bjmmjbbb.bfmjfsbbfffb.........",
			".........bjmjjmbddbbjjjjjsvxbbb.........",
			".......bbbjjjjnjbjjdbjjjsfffvbb.........",
			"......bjjbjjjnjjbmjdbjjjbbfffb..........",
			"......bjjbjjjnjbbjjsqbbbqqbbbb..........",
			".....bfjjjbbjjnnfbjmmbmqmmqqjb..........",
			".....bfjjjjjbbnnnbsmmbmmmmmmjb..........",
			".....bnnffnnfkkkkbdsbjmmmmssssb.........",
			".....bddnnnffkkkkbddbsjjssjkkkb.........",
			".....bddddnfkkkkbjdsbfsssjjkkbb.........",
			"....bfbfddnfkkkkbmjjvfffsjkkkbmb........",
			"....bfbffdndkkkkbjjjsbjfsfkkkbjjb.......",
			"...bfbbbbbndkfbbjjjssvbbsfkbbbbbb.......",
			"....bfjbbbbbbbjjjjjdsvmmmbbjjmmmm.......",
			"....bbbmmbddddkkkjddvmmmmmbjmmmmq.......",
			"....bjmjjmbdddjjjjdsvmmmmdbjmmmmq.......",
			"....bjjjjjbdddjmmmjsvssmdbbjbbmmq.......",
			"...bfjjjjnnbdjjjjjjjbbbffbbbqqbbb.......",
			"...bnffnnfkbdddjmjjbjjjbbbmqmmqqjb......",
			"...bdnnnffkkbddjjmmjjjmmjbmmmmmmjb......",
			"....dddnfkkkbbbdjjjjsjmmbjmmmmssssb.....",
			"....bfdndkkkbffbbjbjsjmmbsjjssjkkkb.....",
			".....bbndkbb.bfffnbbjssmbfsssjjkkb......",
			"........bb....bbnbjjbmmssfffsjkkkb......",
			"................bsjmmbmmbbjfsfkkkb......",
			"................bsjmmmbjbjbbsfkbb.......",
			"...............bbbbbmqbbbbbb.bb.........",
			"..............bmqqqjbbbjmmmfbb..........",
			"..............bmmmmqdmbjjjjmdjb.........",
			".............bjmmmmmdmbbbjjjdjbbb.......",
			".............bbbbbbbbbbbbbbbbbbbb.......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_m4": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................bb...............",
			".....................bbmfbb.............",
			"....................bmqsqmmb............",
			"....................bmmmsqqmb...........",
			"...........bbbb....bfmmmsmmmmb..........",
			"..........bjmmjbbb.bfmjfsbbfffb.........",
			".........bjmjjmbddbbjjjjjsvxbbb.........",
			".......bbbjjjjnjbjjdbjjjsfffvbb.........",
			"......bjjbjjjnjjbmjdbjjjbbfffb..........",
			"......bjjbjjjnjbbjjsqbbbqqbbbb..........",
			".....bfjjjbbjjnnfbjmmbmqmmqqjb..........",
			".....bfjjjjjbbnnnbsmmbmmmmmmjb..........",
			".....bnnffnnfkkkkbdsbjmmmmssssb.........",
			".....bddnnnffkkkkbddbsjjssjkkkb.........",
			"....bbddddnfkkkkbjdsbfsssjjkkbjb........",
			"....bfbfddnfkkkkbmjjvfffsjkkkbjb........",
			"....bbbffdndkkkkbjjjsbjfsfkkkbbb........",
			"....bfjbbbndkfbbjjjssvbbsfkbbmmmbb......",
			"...bfjbbfbbbbbjjjjjdsvmmmbbjmmmmqb......",
			"...bbbmmbbddddkkkjddvmmmmmbjjbbmqb......",
			"...bjmjjmmbdddjjjjdsvmmmmdbbbqqbbb......",
			"...bjjjjjjbdddjmmmjsvssbbbbmqmmqqjb.....",
			"..bfjjjjnnnbdjjjjjjjssdbmsbmmmmmmjb.....",
			"..bnffnnfkkbdddjmjjsffbjbbjmmmmssssb....",
			"..bdnnnffkkbbddjjmmjffbbjbsjjssjkkkb....",
			"...dddnfkkkbfbbdjjjsfbbjmbfsssjjkkb.....",
			"...bfdndkkkbfffbbjssbbssmmfffsjkkkb.....",
			"....bbndkbb.bnnfjjbbbbjjssbjfsfkkkb.....",
			".......bb...bfffbbfjbbbbbbsbbsfkbb......",
			".............bfbfjjnbmqqqjbb..bb........",
			".............bbbbbbbbmmmmqdmb...........",
			"...............bjmmbjmmmmmdmbbb.........",
			"...............bjjjbbbbbbbbbbbb.........",
			"..............bfjjjjjdjbbb..............",
			"..............bbbbbbbbbbbb..............",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_l1": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................bb...............",
			".....................bbmfbb.............",
			"...........bbbb.....bmqtqmmb............",
			"..........bjmmjbbb..bmmmtqqmb...........",
			".........bjmjjmbddbbfmmmtmmmmb..........",
			".......bbbjjjjsjbjjbfmjftbbfffb.........",
			"......bjjbjjjsjjbmjbjjjjbbvxbbb.........",
			"......bjjbjjjsjbbjjtbjbbqqbbbbb.........",
			".....bfjjjbbjjssfbjmbbmqmmqqjb..........",
			".....bfjjjjjbbsssbtmmbmmmmmmjb..........",
			".....bssffssfkkkkbdtbjmmmmttttb.........",
			".....bddsssffkkkkbddbtjjtvjkkkb.........",
			".....bddddsfkkkkbjdtbftttjjkkbb.........",
			".....bbfddsfkkkkbmjjvffftjkkkbmb........",
			".....bbffdsdkkkkbjjjtbjftfkkkbjjb.......",
			".....bbbbbsdkfbbjjjttxbbtfkbbbbbb.......",
			".....bbfjbbbbbjjjjjdtvmmmbbjjmmmbb......",
			".....bfbbbddddkkkjddvmmmmmbjmbbmqb......",
			".....bbmmbbdddjjjjdtxmmmmdbbbqqbbb......",
			"....bjmjjmbdddjmmmjtvttbbbbmqmmqqjb.....",
			"....bjjjjjjbdjjjjjjjttdbmtbmmmmmmjb.....",
			"...bfjjjjssbdddjmjjtffbjmbjmmmmttttb....",
			"...bsffssfkkbddjjmmjffbmmbtjjtvjkkkb....",
			"...bdsssffkkbbbdjjjtfbjjbbftttjjkkb.....",
			"....dddsfkkkbbbbbjttbbjjbbffftjkkkb.....",
			"....bfdsdkkkbmfbb.bb..bbmqbjftfkkkb.....",
			".....bbsdkbbjjmdjb.....bmmmbbtfkbb......",
			"........bbjjjjjdjbbb..bjmmmmmdbbbb......",
			"........bbbbbbbbbbbb..bbbbbbbbbbbb......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_l2": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................bb...............",
			".....................bbmfbb.............",
			"....................bmqtqmmb............",
			"....................bmmmtqqmb...........",
			"...........bbbb....bfmmmtmmmmb..........",
			"..........bjmmjbbb.bfmjftbbfffb.........",
			".........bjmjjmbddbbjjjjjtvxbbb.........",
			".......bbbjjjjsjbjjdbjjjtfffvbbbb.......",
			"......bjjbjjjsjjbmjdbjjjbbfffbbqqbbb....",
			"....bbbjjbjjjsjbbjjtqbbbqqbbbmqmmqqjb...",
			"...bjbfjjjbbjjssfbjmmbmqmmqqbmmmmmmjb...",
			"...bjbfjjjjjbbsssbtmmbmmmmmbjmmmmttttb..",
			"..bfjbssffssfkkkkbdtbjmmmmtbtjjtvjkkkb..",
			"..bsfbddsssffkkkkbddbtjjtvjbftttjjkkb...",
			"..bdsbddddsfkkkkbjdtbftttjjkffftjkkkb...",
			"...dddbfddsfkkkkbmjjvffftjkkbjftfkkkb...",
			"...bfdbffdsdkkkkbjjjtbjftfkkkbbtfkbbb...",
			"...bbbsbbbsdkfbbjjjttxbbtfkbbjqmbbjjb...",
			"....jjjbbbbbbbjjjjjdtvmmmbbbjbmmmjjb....",
			"....bbbbbbddddkkkjddvmmmmmb.bjbbbbb.....",
			".......bb.bdddjjjjdtxmmmmdb..bbjb.......",
			".........bbdddjmmmjtvttbbbb....b........",
			"........bffbdjjjjjjjttdbmtjb............",
			"........bfbbdddjmjjtffbjmtjbb...........",
			".........bjjbddjjmmjffbmmbbjmb..........",
			"........bfjjsbbdjjjtfbjjbjmmqtb.........",
			"........bffbbbbbbjttbbjjbjmmtjb.........",
			".........bbjmmmfbbbb..bjbtbbbbb.........",
			"..........bjjjjmdjb....bbbmqqqjbb.......",
			".........bfjjjjjdjbbb....bmmmmqdmb......",
			".........bbbbbbbbbbbb...bjmmmmmdmbbb....",
			"........................bbbbbbbbbbbb....",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_l3": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"...........bbbb........bb...............",
			"..........bjmmjbbb...bbmfbb.............",
			".........bjmjjmbddbbbmqtqmmb............",
			".......bbbjjjjsjbjjdbmmmtqqmb...........",
			"......bjjbjjjsjjbmjbfmmmbbmmmb..........",
			"......bjjbjjjsjbbjjbfmbbqqbbbfb.........",
			".....bfjjjbbjjssfbjbjbmqmmqqjbb.........",
			".....bfjjjjjbbsssbtmbbmmmmmmjbb.........",
			".....bssffssfkkkkbdtbjmmmmttttb.........",
			".....bddsssffkkkkbddbtjjtvjkkkbq........",
			"....bbddddsfkkkkbjdtbftttjjkkbtmqb......",
			"...bffbfddsfkkkkbmjjvffftjkkkbmmmmb.....",
			"...bffbffdsdkkkkbjjjtbjftfkkkbmmmmjb....",
			"...bbbbbbbsdkfbbjjjttxbbtfkbbjbbbbbbb...",
			"...bfjjjbbbbbbjjjjjdtvmmmbbbjjbjjmmmm...",
			"..bfjjjfbbddddkkkjddvmmmmmb.bbbjmmmmq...",
			"..bffbbfb.bdddjjjjdtxmmmmdb...bjbbmmq...",
			"..bbbmmbbbbdddjmmmjtvttbbbbbb.bbqqbbb...",
			"..bjmjjmmfbbdjjjjjjjttdmqqtmjbmqmmqqjb..",
			"..bjjjjjjfbbdddjmjjtfffmmmtmjbmmmmmmjb..",
			".bfjjjjssssbbddjjmmjffbmmmbbbjmmmmttttb.",
			".bsffssfkkkbfbbdjjjtfdbjmjbjbtjjtvjkkkb.",
			".bdsssffkkbbbjsbbjttbbbjjbbbbftttjjkkb..",
			"..dddsfkkkbmfbb...bb..bjjbmqqffftjkkkb..",
			"..bfdsdkkkbjmdjb.......bbbmmmbjftfkkkb..",
			"...bbsdkbbjjjdjbbb......bjmmmmbbtfkbb...",
			"......bbbbbbbbbbbb......bbbbbbbbbbbb....",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_t1": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"..................bb....................",
			"................bbqqbbb.................",
			"...............bmqmmqqjb................",
			"...............bmmmmmmjb................",
			"..............bjmmmmttttb...............",
			"..............btjjtvjkkkbb..............",
			"..............bftttjjkkbtjb.............",
			"...............ffftjkkkbjjjb............",
			"..........bbbb.bjftfkkkbmjjjb...........",
			".........bjmmjbbbbtfkbbmmmmjb...........",
			"........bjmjjmbddbbbbtqqmmmbbb..........",
			"......bbbjjjjsjbjjbjjjbjqmbjjb..........",
			".....bjjbjjjsjjbmjdbjjbbbmbjjb..........",
			".....bjjbjjjsjbbjjtbjbbqqbbbjb..........",
			"....bfjjjbbjjssfbjmmbmqmmqqjbb..........",
			"....bfjjjjjbbsssbtmmbmmmmmmjb...........",
			"....bssffssfkkkkbdtbjmmmmttttb..........",
			"....bddsssffkkkkbddbtjjtvjkkkb..........",
			"....bddddsfkkkkbjdtbftttjjkkb...........",
			"....bbfddsfkkkkbmjjvffftjkkkb...........",
			"....bbffdsdkkkkbjjjtbjftfkkkb...........",
			"...bbbbbbsdkfbbjjjttxbbtfkbb............",
			"....bfjjbbbbbjjjjjdtvmmmbb..............",
			"...bfjjjbddddkkkjddvmmmmmb..............",
			"...bfjjjfbdddjjjjdtxmmmmdb..............",
			"...bfbbjfbdddjmmmjtvttmdb...............",
			"...bbmmbbbbdjjjjjjjttdfbb...............",
			"..bjmjjmmfbdddjmjjtffbbjmb..............",
			"..bjjjjjjfbbddjjmmjbbjmmmqb.............",
			".bfjjjjssssbbbdjjjtbjmmmmtb.............",
			".bsffssfkkkbssbbjttbjjmmtmmb............",
			".bdsssffkkbffjjjbbbbjtttmbjb............",
			"..dddsfkkkbbbbbfb...bjjbbjmb............",
			"..bfdsdkkkbfjjjbb...bjbjmmqtb...........",
			"...bbsdkbbssjjsb.....bbjmmtjb...........",
			"......bb.bbbbbbb......btbbbbb...........",
			".........bjmmmfbb.....bbmqqqjbb.........",
			".........bjjjjmdjb.....bmmmmqdmb........",
			"........bfjjjjjdjbbb..bjmmmmmdmbbb......",
			"........bbbbbbbbbbbb..bbbbbbbbbbbb......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_t2": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................bb..............",
			"......................bbmfbb............",
			".....................bmqtqmmb...........",
			".....................bmmmtqqmb..........",
			"............bbbb....bfmmmtmmmmb.........",
			"...........bjmmjbbb.bfmjftbbfffb........",
			"..........bjmjjmbddbbjjjjjtvxbbb........",
			"........bbbjjjjsjbjjdbjjjtfffvbb.bb.....",
			".......bjjbjjjsjjbmjdbjjjbbfffbbbqqbbb..",
			".......bjjbjjjsjbbjjtqbbbqqbbbbmqmmbbbb.",
			"......bfjjjbbjjssfbjmmbmqmmqqjbmmmmbtjjb",
			"......bfjjjjjbbsssbtmmbmmmmmmbjmmmmbjvbb",
			"......bssffssfkkkkbdtbjmmmmttbtjjtbjjtxb",
			"......bddsssffkkkkbddbtjjtvjkbftttbjjvbb",
			"......bddddsfkkkkbjdtbftttjjkkffftbjtjb.",
			"......bbfddsfkkkkbmjjvffftjkkkbjftfbjjb.",
			"......bbffdsdkkkkbjjjtbjftfkkkbbbtfkbb..",
			".....bbbbbbsdkfbbjjjttxbbtfkbb....bb....",
			"......bfjjbbbbbjjjjjdtvmmmbb............",
			".....bfjjjbddddkkkjddvmmmmmb............",
			".....bbbjjfbdddjjjjdtxmmmmdb............",
			"....bbmmbbbbdddjmmmjtvttmdb.............",
			"...bjmjjmmfbbdjjjjjjjttdffb.............",
			"...bjjjjjjfbbdddjmjjtfbbbbb.............",
			"..bfjjjjssssbbddjjmmjbjjmmmb............",
			"..bsffssfkkkbfbbdjjjbjjmmmqjb...........",
			"..bdsssffkkbfssjbbjtbjttmmtjb...........",
			"...dddsfkkkbfjjssb.bbjjjtbmjb...........",
			"...bfdsdkkkbbbbjfb..bjjbbjmbb...........",
			"....bbsdkbbfjjjbb....bbjmmqtb...........",
			".......bbbssjjsbb.....bjmmtjb...........",
			".........bbbbbbb......btbbbbb...........",
			".........bjmmmfbb.....bbmqqqjbb.........",
			".........bjjjjmdjb.....bmmmmqdmb........",
			"........bfjjjjjdjbbb..bjmmmmmdmbbb......",
			"........bbbbbbbbbbbb..bbbbbbbbbbbb......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_p1": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			".......................bb...............",
			".....................bbqqbbb............",
			"....................bmqmmqqjb...........",
			"....................bmmmmmmjb...........",
			"...................bjmmmmssssb..........",
			"...................bsjjssjkkkb..........",
			"...................bfsssjjkkbb..........",
			"....................fffsjkkkbjb.........",
			"...................bbjfsfkkkbjb.........",
			"..........bbbb....bmqbbsfkbbssjb........",
			".........bjmmjbbb.bmmmbjbbsmjjjb........",
			"........bjmjjmbddbfmmmsbqsmmmjjjb.......",
			"......bbbjjjjnjbjbfmjfsbjqmmmjjjb.......",
			".....bjjbjjjnjjbmbjjjjjbbqmmmmjjb.......",
			".....bjjbjjjnjbbjjbjjbbqqbbbmmjbb.......",
			"....bfjjjbbjjnnfbjbjbmqmmqqjbbbb........",
			"....bfjjjjjbbnnnbsmbbmmmmmmjbjb.........",
			"....bnnffnnfkkkkbdsbjmmmmssssbb.........",
			"....bddnnnffkkkkbddbsjjssjkkkb..........",
			"....bddddnfkkkkbjdsbfsssjjkkb...........",
			"....bbfddnfkkkkbmjjvfffsjkkkb...........",
			"...bbbffdndkkkkbjjjsbjfsfkkkb...........",
			"....bfbbbndkfbbjjjssvbbsfkbb............",
			"...bfjjjbbbbbjjjjjdsvmmmbb..............",
			"...bfbbjbddddkkkjddvmmmmmb..............",
			"...bbmmbbbdddjjjjdsvmmmmdb..............",
			"..bjmjjmmbdddjmmmjsvssmdb...............",
			"..bjjjjjjfbdjjjjjjjssdfbb...............",
			".bfjjjjnnnbdddjmjjsffbbjmbb.............",
			".bnffnnfkkkbddjjmmjbbjmmmqb.............",
			".bdnnnffkkbnbbdjjjsbjjmmmsjb............",
			"..dddnfkkkbfnnbbjssbjjjssbjb............",
			"..bfdndkkkbbbbbjbbbbjssbbjmb............",
			"...bbndkbbbfjjjbb...bjbjmmqsb...........",
			"......bb.bnnjjnb....bbbjmmsjb...........",
			".........bbbbbbb......bsbbbbb...........",
			".........bjmmmfbb.....bbmqqqjbb.........",
			".........bjjjjmdjb.....bmmmmqdmb........",
			"........bfjjjjjdjbbb..bjmmmmmdmbbb......",
			"........bbbbbbbbbbbb..bbbbbbbbbbbb......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_p2": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"......................bb................",
			"....................bbmfbb..............",
			"..........bbbb.....bmqtqmmb.............",
			".........bjmmjbbbb.bmmmtqqmb............",
			"........bjmjjmbjddbfmmmtmmmmb...........",
			"......bbbjjjjsjbjjbfmjftbbfffb..........",
			".....bjjbjjjsjjbmmbjjjjbbvxbbb..........",
			".....bjjbjjjsjbbjjjbjbbqqbbbbb..........",
			"....bfjjjbbjjssfbjjbbmqmmqqjb...........",
			"....bfjjjjjbbsssbjtmbmmmmmmjb...........",
			"....bssffssfkkkkbddbjmmmmttttb..........",
			"....bddsssffkkkkbddbtjjtvjkkkb..........",
			"....bddddsfkkkkbjdtbftttjjkkbqb..bb.....",
			"....bbfddsfkkkkbmjjvffftjkkkbbbbbqqbbb..",
			"....bbffdsdkkkkbjjjtbjftfkkkbmbmqmmqqjb.",
			"...bfbbbbsdkfbbjjjttxbbtfkbbjmbmmmmmmjb.",
			"...bbmmbbbbbbjjjjjdtvmmmbbjjbbjmmmmttttb",
			"..bjmjjmbddddkkkjddvmmmmmbjjbbtjjtvjkkkb",
			"..bjjjjjjbdddjjjjdtxmmmmdbbbbbftttjjkkb.",
			".bfjjjjssbdddjmmmjtvttmdb...bjffftjkkkb.",
			".bsffssfkkbdjjjjjjjttdfbmb...bbjftfkkkb.",
			".bdsssffkkbdddjmjjtfffbmqqb....bbtfkbb..",
			"..dddsfkkkbbddjjmmjffbmmmtjb......bb....",
			"..bfdsdkkkbbbbdjjjtfbjmmtmbb............",
			"...bbsdkbbjjfbbbjttbbjjjtbmtb...........",
			"......bbfsjjjjb..bb.bjttbmtmjb..........",
			".......bbbbbsb.......bjbjbbbbb..........",
			"......bjmmmfbb........bbbmqqqjbb........",
			"......bjjjjmdjb.........bmmmmqdmb.......",
			".....bfjjjjjdjbbb......bjmmmmmdmbbb.....",
			".....bbbbbbbbbbbb......bbbbbbbbbbbb.....",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_c1": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			".......................bb...............",
			".....................bbmfbb.............",
			"....................bmqtqmmb...bb.......",
			"......bb............bmmmtqqmbbbqqbbb....",
			"....bbmmbbb........bfmmmtmmmbmqmmqqjb...",
			"...bjmjjmmfbbbb....bfmjftbbfbmmmmmmjb...",
			"...bjjjjjjbjmmjbbb.bjjjjjtvbjmmmmttttb..",
			"..bfjjjjsbjmjjmbddbbbjjjtffbtjjtvjkkkb..",
			"..bsffsbbbjjjjsjbjjdbjjjtffbftttjjkkbb..",
			"..bdssbjjbjjjsjjbmjdmbjjbbtbffftjkkkbb..",
			"...dddbjjbjjjsjbbjjtqqbbqqbbbjftfkkkbb..",
			"...bfbfjjjbbjjssfbjmmbmqmmqqjbbtfkbbjb..",
			"...bbbfjjjjjbbsssbtmmbmmmmmmjbtmbbtttb..",
			"..bssbssffssfkkkkbdtbjmmmmttttbbqqbbjb..",
			"..bfbbddsssffkkkkbddbtjjtvjkkkbqmmqqbb..",
			"..bbmbddddsfkkkkbjdtbftttjjkkbjmmmtttb..",
			"..bfjjbfddsfkkkkbmjjvffftjkkkbtjtvjkkb..",
			"..bsfsbffdsdkkkkbjjjtbjftfkkkbfttjjkbb..",
			"..bdssfbbbsdkfbbjjjttxbbtfkbbjfftjkkb...",
			"...ddsfkkbbbbbjjjjjdtvmmmbb..bbbtfkb....",
			"....bsdkbbddddkkkjddvmmmmmb......bb.....",
			"......bb..bdddjjjjdtxmmmmdb.............",
			"..........bdddjmmmjtvttmdb..............",
			"...........bdjjjjjjjttdffb..............",
			"..........bbdddjmjjtfffbbb..............",
			"..........bfbddjjmmjbbbmmmqb............",
			"..........bssbbdjjjtbjmmmmqb............",
			".........bfffssbbjttbjjmmmtb............",
			".........bfffjjfb.bbbttttbmb............",
			".........bbbbbbjb...bjjbbjmb............",
			".........bbfjjjbb...bbbjmmqtb...........",
			".........bssjjsb......bjmmtjb...........",
			".........bbbbbbb......btbbbbb...........",
			".........bjmmmfbb.....bbmqqqjbb.........",
			".........bjjjjmdjb.....bmmmmqdmb........",
			"........bfjjjjjdjbbb..bjmmmmmdmbbb......",
			"........bbbbbbbbbbbb..bbbbbbbbbbbb......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_c2": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			".....bb........................bb.......",
			"...bbmmbbb...................bbqqbbb....",
			"..bjmjjmmfb.................bmqmmqqjb...",
			"..bjjjjjjfb............bb...bmmmmmmjb...",
			".bfjjjjssssb.........bbmfbbbjmmmmttttb..",
			".bsffssfkkkb........bmqtqmmbtjjtvjkkkb..",
			".bdsssffkkb.........bmmmtqqbftttjjkkbb..",
			"..dddsfkkkb........bfmmmtmmmffftjkkkbb..",
			"..bfdsdkkkb........bfmjftbbfbjftfkkkbb..",
			"..bbbsdkbbbbbbb....bjjjjjtvxbbbtfkbbjb..",
			"..ssjjbbfbbjmmjbbb..bjjjtfffbqttbbtttb..",
			".bffbbjfsbjmjjmbddbbbjjjtfbbbtmmbbjjjb..",
			".bfbmmbbbbjjjjsjbjjddbjjjtbtbqmbqqbbjb..",
			".bbmjjbjjbjjjsjjbmjdmdbbbbfbbqbqmmqqbb..",
			".bfjjjbjjbjjjsjbbjjtqqbbqqbbbbjmmmtttb..",
			".bsfsbfjjjbbjjssfbjmmbmqmmqqjbtjtvjkkb..",
			".bdssbfjjjjjbbsssbtmmbmmmmmmjbfttjjkbb..",
			"..ddsbssffssfkkkkbdtbjmmmmttttbftjkkb...",
			"...bsbddsssffkkkkbddbtjjtvjkkkbbtfkb....",
			".....bddddsfkkkkbjdtbftttjjkkbjjbbb.....",
			"......bfddsfkkkkbmjjvffftjkkkbbb........",
			"......bffdsdkkkkbjjjtbjftfkkkb..........",
			".......bbbsdkfbbjjjttxbbtfkbb...........",
			".........bbbbbjjjjjdtvmmmbb.............",
			".........bddddkkkjddvmmmmmb.............",
			"..........bdddjjjjdtxmmmmdb.............",
			"..........bdddjmmmjtvttmdb..............",
			"...........bdjjjjjjjttdffb..............",
			"..........bbdddjmjjtfffbbb..............",
			"..........bfbddjjmmjbbbmmmqb............",
			"..........bssbbdjjjtbjmmmmqb............",
			".........bfffssbbjttbjjmmmtb............",
			".........bfffjjfb.bbbttttbmb............",
			".........bbbbbbjb...bjjbbjmb............",
			".........bbfjjjbb...bbbjmmqtb...........",
			".........bssjjsb......bjmmtjb...........",
			".........bbbbbbb......btbbbbb...........",
			".........bjmmmfbb.....bbmqqqjbb.........",
			".........bjjjjmdjb.....bmmmmqdmb........",
			"........bfjjjjjdjbbb..bjmmmmmdmbbb......",
			"........bbbbbbbbbbbb..bbbbbbbbbbbb......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_d1": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................bb..............",
			"......................bbmfbb............",
			"...........bbbb......bmqtqmmb...........",
			"..........bjmmjbbb...bmmmtqqmb..........",
			".........bjmjjmbddbbbfmmmtmmmmb.........",
			".......bbbjjjjsjbjjdbfmjftbbfffb........",
			"......bjjbjjjsjjbmjdbjjjbbtdbbbb........",
			"......bjjbjjjsjbbjjtqbbbqqbbbdbb........",
			".....bfjjjbbjjssfbjmmbmqmmqqjbb.........",
			".....bfjjjjjbbsssbtmmbmmmmmmjbb.........",
			".....bssffssfkkkkbdtbjmmmmttttb.........",
			".....bddsssffkkkkbddbtjjtvjkkkb.........",
			"....bbddddsfkkkkbjdtbftttjjkkbjb........",
			"....bfbfddsfkkkkbmjjvffftjkkkbbb........",
			"....bbbffdsdkkkkbjjjtbjftfkkkbjmb.......",
			"....bfjbbbsdkfbbjjjttxbbtfkbbmmmqb......",
			"...bfjjjfbbbbbjjjjjdtvmmmbbjmmmmqb......",
			"...bfjjjfbddddkkkjddvmmmmmbjjmmmmq......",
			"...bbbjffbbdddjjjjdtxmmmmdbjjmbbtqb.....",
			"..bbmmbbb.bdddjmmmjtvttmdbbtbbqqbbb.....",
			".bjmjjmmfb.bdjjjjjjjttdfbbbbmqmmqqjb....",
			".bjjjjjjfbbbdddjmjjtffbbjmbbmmmmmmjb....",
			"bfjjjjssssbsbddjjmmjbbjmmmbjmmmmttttb...",
			"bsffssfkkkbfsbbdjjjtbjmmmmbtjjtvjkkkb...",
			"bdsssffkkbfffssbbjttbttttbbftttjjkkb....",
			".dddsfkkkbbbbbbjb.bbbjjbbjmffftjkkkb....",
			".bfdsdkkkbbfjjjbb...bjbjmmqbjftfkkkb....",
			"..bbsdkbbbssjjsb.....bbjmmtjbbtfkbb.....",
			".....bb..bbbbbbb......btbbbbb..bb.......",
			".........bjmmmfbb.....bbmqqqjbb.........",
			".........bjjjjmdjb.....bmmmmqdmb........",
			"........bfjjjjjdjbbb..bjmmmmmdmbbb......",
			"........bbbbbbbbbbbb..bbbbbbbbbbbb......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_d2": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"...........bbbb.........................",
			"..........bjmmjbbb......bb..............",
			".........bjmjjmbddbbb.bbmfbb............",
			".......bbbjjjjnjbjjddbmqsqmmb...........",
			"......bjjbjjjnjjbmjdmbmmbbqqmb..........",
			"......bjjbjjjnjbbjjsbfbbqqbbbmb.........",
			".....bfjjjbbjjnnfbjmbbmqmmqqjbfb........",
			".....bfjjjjjbbnnnbsmbbmmmmmmjbbb........",
			".....bnnffnnfkkkkbdsbjmmmmssssbb........",
			".....bddnnnffkkkkbddbsjjssjkkkb.........",
			".....bddddnfkkkkbjdsbfsssjjkkbb.........",
			".....bbfddnfkkkkbmjjvfffsjkkkbqb........",
			".....bbffdndkkkkbjjjsbjfsfkkkbmmb.......",
			".....bbbbbndkfbbjjjssvbbsfkbbmmjjb......",
			".....bbfjbbbbbjjjjjdsvmmmbbjjjbbbb......",
			".....bfbbbddddkkkjddvmmmmmbbbbbbmqb.....",
			".....bbmmbbdddjjjjdsvmmmmdbbbbqqbbb.....",
			"....bjmjjmbdddjmmmjsvssbbbbbmqmmqqjb....",
			"....bjjjjjjbdjjjjjjjssdbmsjbmmmmmmjb....",
			"...bfjjjjnnbdddjmjjsffbjmsbjmmmmssssb...",
			"...bnffnnfkkbddjjmmjffbmbbbsjjssjkkkb...",
			"...bdnnnffkkbbbdjjjsfbjbbbbfsssjjkkb....",
			"....dddnfkkkbmfbbjssbbjbmqqfffsjkkkb....",
			"....bfdndkkkbjmdjbbb..bbmmmbjfsfkkkb....",
			".....bbndkbbjjjdjbbb..bjmmmmbbsfkbb.....",
			"........bbbbbbbbbbbb..bbbbbbbbbbbb......",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_d3": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"...........bbbb.........................",
			"..........bjmmjbbbb.....................",
			".........bjmjjmbjddbbb..................",
			".......bbbjjjjnjbjjjddbb................",
			"......bjjbjjjnjjbmmjdmddbb..............",
			"......bjjbjjjnjbbjjjnqbbqqbbb...........",
			".....bfjjjbbjjnnfbjjmbmqmmqqjb..........",
			".....bfjjjjjbbnnnbjnmbmmmmmmjb..........",
			".....bnnffnnfkkkkbddbjmmmmnnnnbb........",
			".....bddnnnffkkkkbddbnjjnnjkkkbmb.......",
			".....bddddnfkkkkbjdnbfnnnjjkkbbqmb......",
			"......bfddnfkkkkbmjjnfffnjkkkbnbmmb.....",
			".....bbffdndkkkkbjjjnbjfnfkkkbqmfffb....",
			".....bfbbbndkfbbjjjnnnbbnfkbbmmqbbbb....",
			"....bbbffbbbbbjjjjjdnnmmmbbnjmmmbbbb....",
			"...bbmmbbbddddkkkjddnmmmmbjjjjmbbqqbbb..",
			"..bjmjjmmfbdddjjjjdnnmmmmdbjjjbmqmmqqjb.",
			"..bjjjjjjfbdddjmmmjnnnnbbbbbjjbmmmmmmjb.",
			".bfjjjjnnnnbdjjjjjjjnndbmnjbbbjmmmmnnnnb",
			".bnffnnfkkkbdddjmjjnffbjmnjb.bnjjnnjkkkb",
			".bdnnnffkkbbbddjjmmjffbbbbbb.bfnnnjjkkb.",
			"..dddnfkkkbmmbbdjjjnfbbmqqqjbbfffnjkkkb.",
			"..bfdndkkkbjjmdbbjnnbbbmmmmqdmbjfnfkkkb.",
			"...bbndkbbjjjjdjbbbb.bjmmmmmdmbbbnfkbb..",
			"......bbbbbbbbbbbbb..bbbbbbbbbbbb.bb....",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_d4": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"..................bb....................",
			".................bqqbb..................",
			"................bqmmqqb.................",
			"...............bjmmmnnnb....bb..........",
			".............bbbnjnnjkkb...jmmmb........",
			"...........bbjqbfnnjjkb...bjjjnnb.......",
			"......bb..bmmqmmffnjkkb.bbbnfnkkb.......",
			"....bbmmbbbmmmmmmbnfkbbbqqbdnfkk........",
			"...bjmjjmbjmmmmmmmmbbbmqmmqbndkkbb......",
			"...bjjjjjbjmmmmmnnsnnbmmmmmmjbbbmmbb....",
			"..bfjjjjnbnnjjnnjkksbjmmmmnnnnbmjjmmb...",
			"..bnffnnfbffnnnjjkkksnjjnnjkkbfjjjnnnb..",
			"..bdnnnffbffffnjkkkkbfnnnjjkkbnfnnfkkb..",
			"...dddnfkkbjffnjkkkkbfffnjkkkbdnnffkb...",
			"...bfdnbbbbjjfnfkkkkbbbbbfkkkbddnfkkb...",
			"....bbbffffbbbnfkbbbjjjjjbbbb..bndkb....",
			"....bbbbbbbbbbbbbbbbbbbbbbbbb....bb.....",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
	"golemr_d5": {"own_outline": true, "gap": 0, "rows": [
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"........................................",
			"...........bb......bb...................",
			"..........bqqbb...bqqbb.................",
			".....bb..bqmmqqb.bqmmqqb...bb...........",
			"....jmmmbjmmmkkkbjmmmkkkb.jmmmb.........",
			"...bjjjkbkjkkjkkbkjkkjkkbbjjjkkb.bmb....",
			"...bkfkkbfkkjjkbbfkknjkb.bkfkkkbbmjmb...",
			"...bdkfbbbbkjkkb.ffkbbbbbbdkfkk.kkkkk...",
			"....bbbffffbbbb..bbbjjjjjbbbbkk.ddkkb...",
			"....bbbbbbbbbb...bbbbbbbbbbbbb...bkb....",
		],
		"pal": {"a": "#1c1022", "b": "#241323", "c": "#302035", "d": "#482634", "e": "#493445", "f": "#693c43", "g": "#654a56", "h": "#8c3d3d", "i": "#c33627", "j": "#88504c", "k": "#c64c2e", "l": "#86656a", "m": "#ab6c57", "n": "#ef6921", "o": "#f56a1c", "p": "#a7807c", "q": "#d39168", "r": "#ffab27", "s": "#ffa92b", "t": "#ffda57", "u": "#ffe46f", "v": "#fff1a1", "w": "#fff3be", "x": "#fffbe1"}},
}

## the mage's cloak, lifted out of his frames so mage_rig.gd can let it flow: [dx, dy, colour] from MAGE_ANCHORS "cape"
# (the cloak's corner from the reference; its last row, one purple pixel under his back foot, taken off: user,
# 28 Nov, "one row too many of purple pixels below his back arm/behind his back foot")
const MAGE_CAPE := [[-4, 2, "0e0b10"], [-4, 3, "0f0b11"], [-3, 1, "0e0a11"], [-3, 2, "732e61"], [-3, 3, "100d12"], [-2, 0, "682a5c"], [-2, 1, "712c61"], [-2, 2, "662a5b"], [-2, 3, "682b5c"], [-1, 0, "562453"], [-1, 1, "371c3b"], [-1, 2, "672a5c"], [-1, 3, "692b5c"]]
const MAGE_ANCHORS := {
	"mage": {"hat": [3, 4], "hand": [15, 13], "eyes": [[10, 7], [12, 7]], "cape": [4, 17]},
	"mage_idle2": {"hat": [3, 3], "hand": [15, 12], "eyes": [[10, 6], [12, 6]], "cape": [4, 17]},
	"mage_blink": {"hat": [3, 4], "hand": [15, 13], "eyes": [], "cape": [4, 17]},
	"mage_walk1": {"hat": [3, 4], "hand": [15, 13], "eyes": [[10, 7], [12, 7]], "cape": [4, 17]},
	"mage_walk2": {"hat": [3, 3], "hand": [15, 12], "eyes": [[10, 6], [12, 6]], "cape": [4, 16]},
	"mage_walk3": {"hat": [3, 4], "hand": [15, 13], "eyes": [[10, 7], [12, 7]], "cape": [4, 17]},
	"mage_walk4": {"hat": [3, 4], "hand": [15, 13], "eyes": [[10, 7], [12, 7]], "cape": [4, 17]},
	"mage_walk5": {"hat": [3, 3], "hand": [15, 12], "eyes": [[10, 6], [12, 6]], "cape": [4, 16]},
	"mage_walk6": {"hat": [3, 4], "hand": [15, 13], "eyes": [[10, 7], [12, 7]], "cape": [4, 17]},
	"mage_jump": {"hat": [3, 4], "hand": [15, 13], "eyes": [[10, 7], [12, 7]], "cape": [4, 17]},
	"mage_fall": {"hat": [3, 4], "hand": [15, 13], "eyes": [[10, 7], [12, 7]], "cape": [4, 17]},
	"mage_float": {"hat": [3, 4], "hand": [15, 13], "eyes": [[10, 7], [12, 7]], "cape": [4, 17]},
	"mage_cast": {"hat": [3, 4], "hand": [15, 11], "eyes": [[10, 7], [12, 7]], "cape": [4, 17]},
	"mage_hurt": {"hat": [2, 4], "hand": [15, 13], "eyes": [], "cape": [4, 17]},
	"mage_land": {"hat": [3, 5], "hand": [15, 14], "eyes": [[10, 8], [12, 8]], "cape": [4, 18]},
	"mage_swim1": {"hat": [3, 4], "hand": [15, 13], "eyes": [[10, 7], [12, 7]], "cape": [4, 17]},
	"mage_swim2": {"hat": [3, 4], "hand": [15, 13], "eyes": [[10, 7], [12, 7]], "cape": [4, 17]},
	"mage_look": {"hat": [3, 4], "hand": [15, 13], "eyes": [[9, 7], [11, 7]], "cape": [4, 17]},
	"mage_die1": {"hat": [3, 5], "hand": [15, 14], "eyes": [], "cape": [4, 18]},
	"mage_die2": {"hat": [4, 8], "hand": [15, 17], "eyes": []},
	"mage_die3": {"hat": [5, 11], "hand": [15, 20], "eyes": []},
	"mage_die4": {"hat": [6, 13], "hand": [15, 22], "eyes": []},
	"mage_dig1": {"hat": [4, 4], "hand": [15, 13], "eyes": [[11, 7], [13, 7]], "cape": [4, 17]},
	"mage_dig2": {"hat": [4, 3], "hand": [15, 12], "eyes": [[11, 6], [13, 6]], "cape": [4, 16]},
}

## Foes. "ai" picks and tunes the shared behaviours in scripts/foe_ai.gd:
##   sight: how far it notices you (with a clear line of sight; close by, or when you cast nearby, it
##     notices anyway), and it hunts where it last saw you for a few seconds, rallying foes near it
##   doors: it opens doors to get at you
##   leap: a crouch, then a jump aimed to land on you    melee: a wind-up, then a lunge with its blade
##   ranged: a wind-up, then a shot that leads you (and allows for the drop)    keep: the distance it holds
##   swoop: a hover, then a dive straight at you, then it climbs away    blink: it vanishes when you close in
## Every attack is telegraphed: the foe glows (overlay.gd) through its wind-up.
const ENEMY := {
	"slime": {"w": 12.0, "h": 9.0, "hp": 22.0, "dmg": 6.0, "fly": false, "spr": "slime", "drops": [[WISP, 1, 0.35], [WATER, 4, 1.0]],
		"ai": {"sight": 150.0, "leap": {"range": 90.0, "windup": 22, "speed": 3.2, "v": 5.6, "cd": 80}}},
	"bat": {"w": 11.0, "h": 6.0, "hp": 16.0, "dmg": 7.0, "fly": true, "spr": "bat1", "drops": [[COAL, 2, 0.8], [SHROOM, 2, 0.5]],
		"ai": {"sight": 160.0, "swoop": {"range": 100.0, "windup": 16, "speed": 3.8, "time": 30, "cd": 100}}},
	"imp": {"w": 9.0, "h": 12.0, "hp": 34.0, "dmg": 11.0, "fly": true, "spr": "imp", "drops": [[EMBER, 3, 1.0], [OBSIDIAN, 2, 0.4]],
		"ai": {"sight": 210.0, "ranged": {"proj": "efire", "range": 200.0, "windup": 26, "cd": 130, "n": 1, "lead": 0.8},
			"burst": {"n": 3, "spread": 0.16, "below": 0.5}, "blink": {"near": 34.0, "cd": 220}}},
	"skeleton": {"w": 7.0, "h": 17.0, "hp": 40.0, "dmg": 6.0, "fly": false, "spr": "skeleton", "step": 2, "drops": [[TORCH, 2, 0.5], [CRYSTAL, 2, 0.4], [WISP, 1, 0.25]],
		"ai": {"sight": 180.0, "doors": true, "melee": {"reach": 22.0, "windup": 16, "lunge": 3.4, "dmg": 14.0, "cd": 50}}},
	"archer": {"w": 7.0, "h": 17.0, "hp": 30.0, "dmg": 5.0, "fly": false, "spr": "archer", "step": 2, "drops": [[TORCH, 1, 0.4], [CRYSTAL, 1, 0.35], [WISP, 1, 0.3], [WOOD, 3, 0.5]],
		"ai": {"sight": 230.0, "doors": true, "keep": [55.0, 140.0], "ranged": {"proj": "arrow", "range": 220.0, "windup": 38, "cd": 85, "n": 1, "lead": 1.0}}},
	"mimic": {"w": 16.0, "h": 9.0, "hp": 90.0, "dmg": 14.0, "fly": false, "spr": "mimic", "step": 2, "drops": [[WISP, 4, 1.0], [EMBER, 4, 0.8], [CRYSTAL, 4, 0.8]],
		"ai": {"sight": 160.0, "leap": {"range": 110.0, "windup": 14, "speed": 3.8, "v": 5.0, "cd": 45}}},
	"golem": {"w": 28.0, "h": 40.0, "hp": 900.0, "dmg": 18.0, "fly": false, "spr": "golem", "boss": true, "drops": []},
}

# ------------------------------------------------------------- guardians ---
## Each biome's guardian, waiting in its lair (buildings.gd `_lair`) over the relic it guards. Bodies
## are grown from parts by scripts/boss_art.gd (`body`: a plan and its features), behaviour is put
## together from moves by scripts/boss_ai.gd (`moves`: what it does, in turn; `rage`: added below half
## health), `go`: how it gets around (walk, hop, fly, slither, burrow).
## Body plans: beast (four legs; antlers, tusks, mane, spikes, tail), bird, toad, fungus, serpent.
const BOSSES := {
	"forest": {"name": "Bramblehorn", "title": "the Thicket King", "lair": "Bramblehorn's Glade", "col": Color(0.55, 0.85, 0.35),
		"body": {"plan": "beast", "len": 40, "tall": 18, "leg": 17, "head": 10, "neck": 9, "base": "#6a4e33", "belly": "#9c8160",
			"accent": "#5e9a34", "dark": "#2e2216", "eye": "#ffd23a", "skin": "moss", "antlers": 4, "tail": "short"},
		"w": 30.0, "h": 34.0, "hp": 620.0, "dmg": 14.0, "go": "walk", "speed": 0.95,
		"moves": {"charge": {}, "erupt": {"mat": WOOD, "col": Color(0.45, 0.32, 0.18)}, "slam": {}}, "rage": {"roar": {}},
		"relic": "ironbark", "loot": {WOOD: 40, LEAF: 20, MOSSBLOCK: 20}, "wall": MOSSBLOCK, "floor": MASONRY, "trim": WOOD},
	"jungle": {"name": "Ssirra", "title": "the Canopy Serpent", "lair": "Ssirra's Coil", "col": Color(0.45, 1.0, 0.45),
		"body": {"plan": "serpent", "segs": 11, "rad": 6.5, "base": "#2f8a3c", "belly": "#d4c75a", "accent": "#d84a2a", "dark": "#173f1d", "eye": "#ffe14a"},
		"w": 14.0, "h": 12.0, "hp": 520.0, "dmg": 13.0, "go": "slither", "speed": 2.4, "fly": true,
		"moves": {"spit": {"proj": "venom", "n": 3, "spread": 0.22}, "dive": {}}, "rage": {"spit2": {"proj": "venom", "n": 5, "spread": 0.18}},
		"relic": "coil", "loot": {WOOD: 30, CRYSTAL: 6, MOSSBLOCK: 10}, "wall": MOSSBLOCK, "floor": MASONRY, "trim": TIMBER},
	"marsh": {"name": "The Bog Mother", "title": "Queen of the Mire", "lair": "The Bog Mother's Pool", "col": Color(0.6, 0.8, 0.4),
		"body": {"plan": "toad", "len": 38, "tall": 24, "base": "#5a6e34", "belly": "#b8b070", "accent": "#8a5a2a", "dark": "#26301a", "eye": "#ffb21a", "skin": "warts"},
		"w": 32.0, "h": 24.0, "hp": 600.0, "dmg": 13.0, "go": "hop", "speed": 1.0,
		"moves": {"slam": {"far": true}, "spit": {"proj": "mudball", "n": 4, "spread": 0.2}, "summon": {"type": "slime", "n": 2, "max": 4}},
		"rage": {"summon2": {"type": "slime", "n": 3, "max": 5}},
		"relic": "pearl", "loot": {MUD: 40, WATER: 30, SHROOM: 8}, "wall": MASONRY, "floor": MOSSBLOCK, "trim": WOOD},
	"tundra": {"name": "Rimefang", "title": "the Winter Wolf", "lair": "Rimefang's Den", "col": Color(0.7, 0.9, 1.0),
		"body": {"plan": "beast", "len": 38, "tall": 16, "leg": 16, "head": 10, "neck": 5, "base": "#d8e2ea", "belly": "#f4f8fc",
			"accent": "#8fe8ff", "dark": "#5a6a7a", "eye": "#5cf0ff", "skin": "fur", "spikes": 6, "tail": "long", "ears": true},
		"w": 30.0, "h": 28.0, "hp": 580.0, "dmg": 15.0, "go": "walk", "speed": 1.2,
		"moves": {"charge": {}, "rain": {"proj": "ice", "n": 7}, "spit": {"proj": "ice", "n": 3, "spread": 0.12}}, "rage": {"roar": {}},
		"relic": "rimefang", "loot": {ICE: 30, FROST: 12, SNOW: 30}, "wall": STONE, "floor": MASONRY, "trim": ICE, "glow": FROST},
	"mountain": {"name": "Skarn", "title": "the Crag Roc", "lair": "Skarn's Eyrie", "col": Color(0.85, 0.75, 0.6),
		"body": {"plan": "bird", "len": 30, "span": 40, "base": "#6a5442", "belly": "#b49a78", "accent": "#e8b23a", "dark": "#2e241c", "eye": "#ff5a2a", "skin": "fur"},
		"w": 26.0, "h": 20.0, "hp": 560.0, "dmg": 14.0, "go": "fly", "speed": 2.6, "fly": true,
		"moves": {"dive": {}, "rain": {"proj": "rock", "n": 5}, "gust": {}}, "rage": {"dive2": {}},
		"relic": "roc", "loot": {STONE: 40, COPPER: 15, DEEPSTONE: 10}, "wall": STONE, "floor": MASONRY, "trim": TIMBER},
	"savanna": {"name": "Sunmane", "title": "Lord of the Grasslands", "lair": "Sunmane's Rock", "col": Color(1.0, 0.8, 0.35),
		"body": {"plan": "beast", "len": 38, "tall": 17, "leg": 16, "head": 10, "neck": 5, "base": "#c8923e", "belly": "#e8c88a",
			"accent": "#8a4a1a", "dark": "#4a2c12", "eye": "#ffe85a", "skin": "fur", "mane": true, "tail": "tuft"},
		"w": 30.0, "h": 28.0, "hp": 600.0, "dmg": 15.0, "go": "walk", "speed": 1.15,
		"moves": {"slam": {"far": true}, "charge": {}, "roar": {}}, "rage": {"charge2": {}},
		"relic": "lionheart", "loot": {DRYGRASS: 30, SANDSTONE: 20, COPPER: 10}, "wall": SANDSTONE, "floor": SANDSTONE, "trim": TIMBER},
	"desert": {"name": "The Dune Wyrm", "title": "Devourer of Caravans", "lair": "The Wyrm's Hollow", "col": Color(1.0, 0.75, 0.4),
		"body": {"plan": "serpent", "segs": 13, "rad": 8.5, "base": "#b8864a", "belly": "#e8cf96", "accent": "#7a3a1a", "dark": "#4e3218", "eye": "#ff3a1a", "teeth": true},
		"w": 18.0, "h": 16.0, "hp": 640.0, "dmg": 16.0, "go": "burrow", "speed": 2.0, "fly": true,
		"moves": {"breach": {"proj": "sandball", "n": 5, "spread": 0.3}}, "rage": {},
		"relic": "sunidol", "loot": {SAND: 40, SANDSTONE: 20, CRYSTAL: 8}, "wall": SANDSTONE, "floor": SANDSTONE, "trim": TILE},
	"grove": {"name": "The Mycelord", "title": "Heart of the Rot", "lair": "The Mycelord's Hollow", "col": Color(0.85, 0.55, 1.0),
		"body": {"plan": "fungus", "len": 30, "tall": 36, "base": "#7a4aa0", "belly": "#e8d4c0", "accent": "#3fe0c8", "dark": "#2e1c3e", "eye": "#3fffe0", "skin": "spots"},
		"w": 26.0, "h": 34.0, "hp": 600.0, "dmg": 12.0, "go": "walk", "speed": 0.6,
		"moves": {"cloud": {}, "erupt": {"mat": MYCELIUM, "col": Color(0.6, 0.4, 0.8)}, "spit": {"proj": "spore", "n": 3, "spread": 0.5}},
		"rage": {"cloud2": {}},
		"relic": "lantern", "loot": {SHROOM: 20, MYCELIUM: 30, CRYSTAL: 6}, "wall": MASONRY, "floor": MYCELIUM, "trim": MYCELIUM, "glow": SHROOM},
	# the other planets' biomes (Cindrel and Sere's ashlands, Thalassa's drowned shelves)
	"ashland": {"name": "Kragmor", "title": "the Cinder Beast", "lair": "Kragmor's Caldera", "col": Color(1.0, 0.5, 0.2),
		"body": {"plan": "beast", "len": 40, "tall": 17, "leg": 15, "head": 11, "neck": 6, "base": "#3a2420", "belly": "#7a3a22",
			"accent": "#ff7a2a", "dark": "#160a08", "eye": "#ffd23a", "skin": "scales", "spikes": 8, "horns": true, "tail": "long"},
		"w": 30.0, "h": 30.0, "hp": 640.0, "dmg": 16.0, "go": "walk", "speed": 1.05,
		"moves": {"charge": {}, "erupt": {"mat": MAGMAROCK, "col": Color(1.0, 0.45, 0.1)}, "spit": {"proj": "efire", "n": 3, "spread": 0.2}},
		"rage": {"rain": {"proj": "efire", "n": 6}},
		"relic": "cinderheart", "loot": {EMBER: 12, OBSIDIAN: 20, MAGMAROCK: 30}, "wall": OBSIDIAN, "floor": MAGMAROCK, "trim": EMBER, "glow": EMBER},
	# ("wet": its lair is an arena on the seabed, full of water; "swim": it keeps to the water)
	"ocean": {"name": "Thalassor", "title": "the Tide Wyrm", "lair": "The Drowned Sanctum", "col": Color(0.35, 0.85, 1.0),
		"body": {"plan": "serpent", "segs": 13, "rad": 7.5, "base": "#1f5a7a", "belly": "#9ae0e8", "accent": "#3affd8", "dark": "#0c2a3a", "eye": "#e8ff7a", "teeth": true},
		"w": 16.0, "h": 14.0, "hp": 620.0, "dmg": 14.0, "go": "slither", "speed": 2.2, "fly": true, "swim": true, "wet": true,
		"moves": {"dive": {}, "spit": {"proj": "surge", "n": 4, "spread": 0.2}, "summon": {"type": "c_reefeel", "n": 2, "max": 3}},
		"rage": {"gust": {}, "spit2": {"proj": "surge", "n": 6, "spread": 0.16}},
		"relic": "tidefin", "loot": {SAND: 30, CRYSTAL: 10, WATER: 40}, "wall": MASONRY, "floor": SANDSTONE, "trim": CRYSTAL, "glow": CRYSTAL},
	# each kind of world's own biome's guardian (26 Nov)
	"basalt": {"name": "Basalthor", "title": "the Pillar Titan", "lair": "Basalthor's Steps", "col": Color(0.95, 0.5, 0.25),
		"body": {"plan": "beast", "len": 40, "tall": 20, "leg": 14, "head": 10, "neck": 4, "base": "#2e2e36", "belly": "#5a5a64",
			"accent": "#ff7a2a", "dark": "#101014", "eye": "#ffb03a", "skin": "scales", "spikes": 7, "horns": true, "tail": "short"},
		"w": 32.0, "h": 32.0, "hp": 660.0, "dmg": 16.0, "go": "walk", "speed": 0.9,
		"moves": {"slam": {"far": true}, "erupt": {"mat": DEEPSTONE, "col": Color(0.4, 0.4, 0.45)}, "spit": {"proj": "rock", "n": 3, "spread": 0.2}},
		"rage": {"rain": {"proj": "efire", "n": 6}},
		"relic": "basaltheart", "loot": {DEEPSTONE: 40, OBSIDIAN: 16, EMBER: 8}, "wall": DEEPSTONE, "floor": OBSIDIAN, "trim": EMBER, "glow": EMBER},
	"kelp": {"name": "Marelle", "title": "the Kelp Wyrm", "lair": "Marelle's Forest", "col": Color(0.4, 0.85, 0.5),
		"body": {"plan": "serpent", "segs": 13, "rad": 7.0, "base": "#2a5a2a", "belly": "#a8c86a", "accent": "#3affd8", "dark": "#0e2a10", "eye": "#ffe14a", "teeth": true},
		"w": 16.0, "h": 14.0, "hp": 600.0, "dmg": 14.0, "go": "slither", "speed": 2.2, "fly": true, "swim": true, "wet": true,
		"moves": {"dive": {}, "spit": {"proj": "surge", "n": 4, "spread": 0.2}, "summon": {"type": "c_kelpserpent", "n": 2, "max": 3}},
		"rage": {"gust": {}, "spit2": {"proj": "venom", "n": 5, "spread": 0.16}},
		"relic": "kelpcrown", "loot": {SAND: 30, LEAF: 30, CRYSTAL: 8}, "wall": MASONRY, "floor": SANDSTONE, "trim": MOSSBLOCK, "glow": CRYSTAL},
	"saltflats": {"name": "Brinemaw", "title": "the Salt Toad", "lair": "Brinemaw's Pan", "col": Color(1.0, 0.85, 0.85),
		"body": {"plan": "toad", "len": 38, "tall": 24, "base": "#e4dad0", "belly": "#fff6ec", "accent": "#e8909a", "dark": "#6a5a54", "eye": "#ff5a6a", "skin": "spots"},
		"w": 32.0, "h": 24.0, "hp": 620.0, "dmg": 14.0, "go": "hop", "speed": 1.0,
		"moves": {"slam": {"far": true}, "spit": {"proj": "sandball", "n": 5, "spread": 0.22}, "summon": {"type": "c_salthopper", "n": 3, "max": 5}},
		"rage": {"rain": {"proj": "sandball", "n": 8}},
		"relic": "saltglass", "loot": {SANDSTONE: 30, SAND: 30, CRYSTAL: 8}, "wall": SANDSTONE, "floor": SANDSTONE, "trim": GLASS},
	"mangrove": {"name": "The Rootmother", "title": "Keeper of the Mangroves", "lair": "The Rootmother's Tangle", "col": Color(0.55, 0.8, 0.4),
		"body": {"plan": "fungus", "len": 30, "tall": 36, "base": "#5a4a34", "belly": "#a89a78", "accent": "#5e9a34", "dark": "#22180e", "eye": "#ffd23a", "skin": "moss"},
		"w": 26.0, "h": 34.0, "hp": 620.0, "dmg": 13.0, "go": "walk", "speed": 0.6,
		"moves": {"erupt": {"mat": WOOD, "col": Color(0.45, 0.32, 0.18)}, "spit": {"proj": "mudball", "n": 4, "spread": 0.25}, "summon": {"type": "c_mirecroc", "n": 1, "max": 2}},
		"rage": {"cloud": {}},
		"relic": "mangroveseed", "loot": {WOOD: 40, MUD: 30, LEAF: 20}, "wall": WOOD, "floor": MOSSBLOCK, "trim": WOOD},
	"crystalfields": {"name": "Prismara", "title": "the Crystal Hind", "lair": "Prismara's Spires", "col": Color(0.75, 0.6, 1.0),
		"body": {"plan": "beast", "len": 38, "tall": 17, "leg": 17, "head": 10, "neck": 9, "base": "#c8d8e8", "belly": "#f4faff",
			"accent": "#e070ff", "dark": "#4a5a7a", "eye": "#f2a6ff", "skin": "fur", "spikes": 6, "antlers": 3, "tail": "short", "ears": true},
		"w": 30.0, "h": 34.0, "hp": 600.0, "dmg": 15.0, "go": "walk", "speed": 1.2,
		"moves": {"charge": {}, "rain": {"proj": "ice", "n": 7}, "spit": {"proj": "ice", "n": 3, "spread": 0.14}}, "rage": {"roar": {}},
		"relic": "prismheart", "loot": {ICE: 30, FROST: 14, CRYSTAL: 10}, "wall": ICE, "floor": MASONRY, "trim": FROST, "glow": FROST},
	"elder": {"name": "Old Mossjaw", "title": "the Elder Bear", "lair": "Mossjaw's Den", "col": Color(0.6, 0.75, 0.35),
		"body": {"plan": "beast", "len": 42, "tall": 22, "leg": 14, "head": 12, "neck": 4, "base": "#4a3a28", "belly": "#7a6a4a",
			"accent": "#5e9a34", "dark": "#1e160c", "eye": "#ffb03a", "skin": "moss", "tail": "short", "ears": true},
		"w": 34.0, "h": 34.0, "hp": 680.0, "dmg": 16.0, "go": "walk", "speed": 1.0,
		"moves": {"slam": {"far": true}, "charge": {}, "roar": {}}, "rage": {"erupt": {"mat": WOOD, "col": Color(0.45, 0.32, 0.18)}},
		"relic": "mossjaw", "loot": {WOOD: 40, MOSSBLOCK: 20, AMBER: 6}, "wall": MOSSBLOCK, "floor": MASONRY, "trim": WOOD},
	"meadow": {"name": "Queen Bombyla", "title": "of the Thousand Blooms", "lair": "The Queen's Hive", "col": Color(1.0, 0.82, 0.3),
		"body": {"plan": "bird", "len": 26, "span": 38, "base": "#e8b83a", "belly": "#2a2222", "accent": "#fff2a0", "dark": "#3a2a10", "eye": "#1a1a1a", "skin": "fur"},
		"w": 24.0, "h": 20.0, "hp": 560.0, "dmg": 13.0, "go": "fly", "speed": 2.4, "fly": true,
		"moves": {"dive": {}, "gust": {}, "summon": {"type": "c_bumblewing", "n": 3, "max": 5}}, "rage": {"dive2": {}, "spit": {"proj": "spore", "n": 3, "spread": 0.4}},
		"relic": "honeycomb", "loot": {LEAF: 30, AMBER: 8, DRYGRASS: 20}, "wall": MASONRY, "floor": MASONRY, "trim": WOOD},
}

## The relics the guardians keep (items[id]; main.gd applies them where they matter).
const RELICS := {
	"ironbark": {"name": "Ironbark Shell", "desc": "You take a quarter less damage."},
	"coil": {"name": "Serpent's Coil", "desc": "You move a fifth faster."},
	"pearl": {"name": "Mire Pearl", "desc": "You breathe under water, and a marsh world's choking fog can't harm you."},
	"cinderheart": {"name": "Cinderheart", "desc": "Fire can't burn you, lava hurts far less, and a volcanic world's air can't scorch you."},
	"tidefin": {"name": "Tidefin", "desc": "You swim as fast as you walk, and the deep sea can't crush you."},
	"rimefang": {"name": "Rimefang's Tooth", "desc": "Your Spark Bolts chill what they hit, and a frozen world's cold can't touch you."},
	"roc": {"name": "Roc Feather", "desc": "Lets you levitate, at half the mana."},
	"lionheart": {"name": "Lionheart", "desc": "+40 max health."},
	"sunidol": {"name": "Sun Idol", "desc": "Your spells hit a quarter harder, and a desert world's sun can't scorch you."},
	"lantern": {"name": "Glowcap Lantern", "desc": "A soft light goes with you."},
	# the new biomes' guardians' (26 Nov): in "mods", as the heart bosses'
	"basaltheart": {"name": "Basalt Heart", "desc": "Lava hurts you far less, and your staff digs a quarter faster.", "mods": {"lava_dmg": 0.4, "dig_rate": 1.25}},
	"kelpcrown": {"name": "Kelp Crown", "desc": "You swim two fifths faster and hold your breath twice as long.", "mods": {"swim": 1.4, "breath": 2.0}},
	"saltglass": {"name": "Saltglass Prism", "desc": "Spark Bolts strike a fifth harder, and spells cost a tenth less.", "mods": {"spell_spark": 1.2, "mana_cost": 0.9}},
	"mangroveseed": {"name": "Mangrove Seed", "desc": "Draughts heal two fifths more, and you take a tenth less damage.", "mods": {"draught_heal": 1.4, "dmg_taken": 0.9}},
	"prismheart": {"name": "Prism Heart", "desc": "Frostbite bites a third harder, and a soft light goes with you.", "mods": {"spell_frost": 1.33, "light": 1.0}},
	"mossjaw": {"name": "Mossjaw's Claw", "desc": "+30 max health, and you take a tenth less damage.", "mods": {"max_hp": 30.0, "dmg_taken": 0.9}},
	"honeycomb": {"name": "Royal Honeycomb", "desc": "Mana comes back faster, and you run a tenth faster.", "mods": {"mana_regen": 0.4, "speed": 1.1}},
	# the heart bosses' (HEARTS): what they do is in "mods", the gear's stats (main `gear` reads them too)
	"moltenheart": {"name": "Molten Heart", "desc": "Fireball strikes half again as hard, and fire and lava can't hurt you.",
		"mods": {"spell_fireball": 1.5, "fire_dmg": 0.0, "lava_dmg": 0.0}},
	"deeppearl": {"name": "Pearl of the Deep Maw", "desc": "You swim half again as fast, hold your breath three times as long, and draughts heal half again as much.",
		"mods": {"swim": 1.5, "breath": 3.0, "draught_heal": 1.5}},
	"sunankh": {"name": "Sunscale Ankh", "desc": "Your staff digs two fifths faster and reaches a quarter further.",
		"mods": {"dig_rate": 1.4, "reach": 1.25}},
	"mireeye": {"name": "Eye of the Mire Wyrm", "desc": "You take a sixth less damage and are barely knocked about.",
		"mods": {"dmg_taken": 0.85, "knock": 0.4}},
	"frostplume": {"name": "Glacier Plume", "desc": "Levitation costs half the mana, you jump a third higher, and Frostbite bites half again as hard.",
		"mods": {"levitate": 0.5, "jump": 1.33, "spell_frost": 1.5}},
	"elderheart": {"name": "Heart of the Elder Beast", "desc": "+50 max health, and you run a sixth faster.",
		"mods": {"max_hp": 50.0, "speed": 1.16}},
	"gryphoncrown": {"name": "Gryphon's Crown", "desc": "Spells cost a fifth less mana, and Spark Bolts strike a third harder.",
		"mods": {"mana_cost": 0.8, "spell_spark": 1.33}},
	"abyssallure": {"name": "Abyssal Lure", "desc": "A cold light goes with you, +40 max mana, and mana comes back faster.",
		"mods": {"light": 1.0, "max_mana": 40.0, "mana_regen": 0.5}},
	"stormheart": {"name": "Heart of the Tempest", "desc": "You run a quarter faster and jump half again as high.",
		"mods": {"speed": 1.25, "jump": 1.5}},
	"flareheart": {"name": "Solarion's Flame", "desc": "Fireball strikes a third harder, fire can't hurt you, and you run a tenth faster.",
		"mods": {"spell_fireball": 1.33, "fire_dmg": 0.0, "speed": 1.1}},
	"nullheart": {"name": "The Null Eye", "desc": "Your staff reaches a quarter further, and spells cost a sixth less mana.",
		"mods": {"reach": 1.25, "mana_cost": 0.84}},
	# the mysteries' prizes (mystery.gd): a dying star's and a black hole's (what they bear is in HAZARDS)
	"sunheart": {"name": "The Sun's Heart", "desc": "Lava and fire can't hurt you, the heat and the flares of a star can't sear you, Fireball strikes harder, and a light goes with you.",
		"mods": {"lava_dmg": 0.0, "fire_dmg": 0.0, "spell_fireball": 1.3, "light": 1.0}},
	"voidheart": {"name": "The Void Heart", "desc": "+60 max mana, spells cost a sixth less, and the rifts of the Hollow can't unmake you.",
		"mods": {"max_mana": 60.0, "mana_cost": 0.85}},
}

## The bosses at the hearts of the other kinds of world (user, 26 Nov: "i would like different bosses at the heart
## of different kinds of worlds"; chose: every kind its own, Vulkhar stays on temperate worlds, a storm boss at the
## gas giant's Eye, each with a relic of its own). Grown from the guardians' body plans and moved by their moves
## (boss_ai.gd), in the heart's chamber (main `heart_type`; the gas giant's flies over the Eye of the Storm). Each is
## stronger than a guardian. "biome": whose fighters it calls; "chamber": how the chamber is lined (gen.comp, for
## worlds made from now on: `HEART_CHAMBER`); "wet": the chamber is flooded and it swims.
const HEARTS := {
	"volcanic": {"name": "Pyrrhax", "title": "the Molten Wyrm", "col": Color(1.0, 0.45, 0.15), "biome": "ashland",
		"body": {"plan": "serpent", "segs": 15, "rad": 8.5, "base": "#5a1a10", "belly": "#ff9a3a", "accent": "#ffd23a", "dark": "#200806", "eye": "#fff27a", "teeth": true},
		"w": 18.0, "h": 16.0, "hp": 900.0, "dmg": 18.0, "go": "slither", "speed": 2.3, "fly": true,
		"moves": {"spit": {"proj": "efire", "n": 3, "spread": 0.2}, "dive": {}, "erupt": {"mat": MAGMAROCK, "col": Color(1.0, 0.45, 0.1)}},
		"rage": {"rain": {"proj": "efire", "n": 8}},
		"relic": "moltenheart", "loot": {EMBER: 30, OBSIDIAN: 30, MAGMAROCK: 40}},
	"ocean": {"name": "Kharybdos", "title": "the Deep Maw", "col": Color(0.3, 0.75, 0.95), "biome": "ocean",
		"body": {"plan": "toad", "len": 42, "tall": 26, "base": "#1c4a66", "belly": "#8ad0d8", "accent": "#3affd8", "dark": "#0a2030", "eye": "#e8ff7a", "skin": "spots"},
		"w": 34.0, "h": 26.0, "hp": 920.0, "dmg": 17.0, "go": "hop", "speed": 1.0,
		"moves": {"slam": {"far": true}, "spit": {"proj": "surge", "n": 5, "spread": 0.22}, "gust": {}},
		"rage": {"spit2": {"proj": "surge", "n": 7, "spread": 0.16}, "slam2": {"far": true}},
		"relic": "deeppearl", "loot": {CRYSTAL: 16, SAND: 30, WATER: 40}},
	"desert": {"name": "Ankhet", "title": "the Sun Sphinx", "col": Color(1.0, 0.82, 0.4), "biome": "desert",
		"body": {"plan": "beast", "len": 42, "tall": 18, "leg": 16, "head": 11, "neck": 6, "base": "#c89a4a", "belly": "#f0d898",
			"accent": "#2a6ab0", "dark": "#4a3212", "eye": "#5af0ff", "skin": "scales", "mane": true, "tail": "long", "ears": true},
		"w": 32.0, "h": 30.0, "hp": 900.0, "dmg": 18.0, "go": "walk", "speed": 1.15,
		"moves": {"charge": {}, "rain": {"proj": "sandball", "n": 8}, "spit": {"proj": "sandball", "n": 4, "spread": 0.25}},
		"rage": {"roar": {}, "charge2": {}},
		"relic": "sunankh", "loot": {SANDSTONE: 40, CRYSTAL: 12, SAND: 40}},
	"marsh": {"name": "Gulgoth", "title": "the Mire Wyrm", "col": Color(0.55, 0.75, 0.35), "biome": "marsh",
		"body": {"plan": "serpent", "segs": 14, "rad": 8.0, "base": "#4a5a28", "belly": "#a8a868", "accent": "#c86a2a", "dark": "#1e2410", "eye": "#ffd23a", "teeth": true},
		"w": 18.0, "h": 16.0, "hp": 900.0, "dmg": 17.0, "go": "slither", "speed": 2.0, "fly": true,
		"moves": {"spit": {"proj": "mudball", "n": 5, "spread": 0.25}, "dive": {}, "summon": {"type": "slime", "n": 2, "max": 4}},
		"rage": {"cloud": {}, "summon2": {"type": "slime", "n": 3, "max": 5}},
		"relic": "mireeye", "loot": {MUD: 40, SHROOM: 16, MOSSBLOCK: 20}},
	"frozen": {"name": "Hiemora", "title": "the Glacier Queen", "col": Color(0.65, 0.9, 1.0), "biome": "tundra",
		"body": {"plan": "bird", "len": 32, "span": 46, "base": "#c8e0f0", "belly": "#f4faff", "accent": "#5ac8ff", "dark": "#4a6a8a", "eye": "#3affff", "skin": "fur"},
		"w": 28.0, "h": 22.0, "hp": 860.0, "dmg": 17.0, "go": "fly", "speed": 2.6, "fly": true,
		"moves": {"rain": {"proj": "ice", "n": 9}, "dive": {}, "gust": {}},
		"rage": {"spit": {"proj": "ice", "n": 5, "spread": 0.14}, "dive2": {}},
		"relic": "frostplume", "loot": {ICE: 40, FROST: 20, CRYSTAL: 10}},
	"wild": {"name": "Gorrath", "title": "the Elder Beast", "col": Color(0.75, 0.6, 0.35), "biome": "forest",
		"body": {"plan": "beast", "len": 46, "tall": 21, "leg": 17, "head": 12, "neck": 7, "base": "#4e3a26", "belly": "#8a7050",
			"accent": "#c8a03a", "dark": "#20160c", "eye": "#ff5a2a", "skin": "fur", "antlers": 5, "tusks": true, "tail": "tuft"},
		"w": 34.0, "h": 36.0, "hp": 960.0, "dmg": 19.0, "go": "walk", "speed": 1.05,
		"moves": {"charge": {}, "slam": {"far": true}, "roar": {}},
		"rage": {"charge2": {}, "erupt": {"mat": WOOD, "col": Color(0.45, 0.32, 0.18)}},
		"relic": "elderheart", "loot": {WOOD: 40, AMBER: 10, LEAF: 20}},
	"realm": {"name": "Aurelis", "title": "the Gryphon King", "col": Color(1.0, 0.88, 0.5), "biome": "mountain",
		"body": {"plan": "bird", "len": 32, "span": 44, "base": "#d8b050", "belly": "#f8ecc8", "accent": "#b8c8e8", "dark": "#5a3e14", "eye": "#4ab0ff", "skin": "fur"},
		"w": 28.0, "h": 22.0, "hp": 880.0, "dmg": 18.0, "go": "fly", "speed": 2.7, "fly": true,
		"moves": {"dive": {}, "rain": {"proj": "rock", "n": 6}, "gust": {}},
		"rage": {"dive2": {}, "roar": {}},
		"relic": "gryphoncrown", "loot": {SILVER: 12, MASONRY: 30, CRYSTAL: 10}},
	"abyss": {"name": "Nhal'Zuur", "title": "the Abyssal Eye", "col": Color(0.4, 0.55, 1.0), "biome": "abyss", "wet": true,
		"body": {"plan": "serpent", "segs": 16, "rad": 8.5, "base": "#141a3a", "belly": "#5a6ab8", "accent": "#5affe8", "dark": "#06081a", "eye": "#c8ff5a", "teeth": true},
		"w": 18.0, "h": 16.0, "hp": 1000.0, "dmg": 19.0, "go": "slither", "speed": 2.2, "fly": true, "swim": true,
		"moves": {"dive": {}, "spit": {"proj": "surge", "n": 5, "spread": 0.2}, "summon": {"type": "c_lanterneel", "n": 2, "max": 3}},
		"rage": {"gust": {}, "spit2": {"proj": "venom", "n": 6, "spread": 0.16}},
		"relic": "abyssallure", "loot": {CRYSTAL: 20, ABYSSPEARL: 8, DEEPSTONE: 30}},
	"giant": {"name": "Tempestra", "title": "the Storm Roc", "col": Color(0.75, 0.8, 1.0), "biome": "giant",
		"body": {"plan": "bird", "len": 36, "span": 52, "base": "#5a5e8a", "belly": "#c8ccf0", "accent": "#fff27a", "dark": "#1c1e3a", "eye": "#fff27a", "skin": "fur"},
		"w": 30.0, "h": 24.0, "hp": 940.0, "dmg": 18.0, "go": "fly", "speed": 3.0, "fly": true,
		"moves": {"dive": {}, "gust": {}, "rain": {"proj": "ice", "n": 8}},
		"rage": {"dive2": {}, "spit": {"proj": "spore", "n": 3, "spread": 0.5}},
		"relic": "stormheart", "loot": {VOIDESS: 6, STARIRON: 8, CRYSTAL: 12}},
	# (26 Nov) a dying star's, over the Solar Sanctum, and a black hole's, over the Singularity Gate
	"star": {"name": "Solarion", "title": "the Sun Phoenix", "col": Color(1.0, 0.7, 0.25), "biome": "slag",
		"body": {"plan": "bird", "len": 34, "span": 50, "base": "#e8621a", "belly": "#ffd86a", "accent": "#fff6c8", "dark": "#5a1a06", "eye": "#ffffff", "skin": "fur"},
		"w": 30.0, "h": 24.0, "hp": 980.0, "dmg": 19.0, "go": "fly", "speed": 2.9, "fly": true,
		"moves": {"dive": {}, "rain": {"proj": "efire", "n": 9}, "summon": {"type": "c_flarewisp", "n": 2, "max": 4}},
		"rage": {"dive2": {}, "spit": {"proj": "efire", "n": 5, "spread": 0.2}},
		"relic": "flareheart", "loot": {FIREOPAL: 10, OBSIDIAN: 30, EMBER: 24}},
	"void": {"name": "Nul'Ghora", "title": "the Devourer", "col": Color(0.7, 0.45, 1.0), "biome": "rift",
		"body": {"plan": "serpent", "segs": 17, "rad": 8.5, "base": "#1a1030", "belly": "#5a3a9a", "accent": "#c88aff", "dark": "#06030e", "eye": "#ffffff", "teeth": true},
		"w": 18.0, "h": 16.0, "hp": 1040.0, "dmg": 20.0, "go": "slither", "speed": 2.4, "fly": true,
		"moves": {"dive": {}, "spit": {"proj": "venom", "n": 5, "spread": 0.2}, "summon": {"type": "c_nullstalker", "n": 2, "max": 3}},
		"rage": {"gust": {}, "spit2": {"proj": "spore", "n": 4, "spread": 0.4}},
		"relic": "nullheart", "loot": {VOIDESS: 14, CRYSTAL: 16, STARIRON: 6}},
}
## how each kind's heart chamber is lined, for gen.comp (P.p[121].z): 0 obsidian and embers (as it always was;
## temperate and volcanic), 1 deep stone and crystal, 2 sandstone and crystal, 3 moss and glowcaps, 4 ice and frost,
## 5 moss and amber, 6 masonry and runestone, 7 deep stone and crystal, flooded
const HEART_CHAMBER := {"ocean": 1, "desert": 2, "marsh": 3, "frozen": 4, "wild": 5, "realm": 6, "abyss": 7}

# ------------------------------------------------------------- creatures ---
## The wild creatures of each biome and each depth underground: small cousins of the guardians, grown
## from the same body plans (scripts/boss_art.gd) and moved by the same brain (scripts/boss_ai.gd),
## but without a lair: they wander until they see or hear you (foe_ai.gd `think`), hunt while they
## remember you, then wander again. `where`: biome names, or "cave1" (the upper caves), "cave2" (the
## middle depths), "cave3" (the deep, near the magma). `pack`: how many come together. `pace`: how
## widely it circles you (1 = a guardian's). `cd`: frames between its moves.
const CREATURES := {
	"boar": {"name": "Thornback Boar", "where": ["forest"], "temper": "territorial", "idle": {"wander": 3, "graze": 4, "sniff": 2, "rest": 1, "drink": 1}, "w": 13.0, "h": 9.0, "hp": 40.0, "dmg": 8.0, "go": "walk", "speed": 1.1,
		"body": {"plan": "beast", "len": 12, "tall": 6, "leg": 4, "head": 4.5, "neck": 1, "base": "#5e4430", "belly": "#8e7258", "accent": "#3a2a1c",
			"dark": "#22180f", "eye": "#ffb03a", "skin": "fur", "tusks": true, "tail": "short", "ears": true},
		"moves": {"charge": {"v": 3.4}}, "drops": [[WOOD, 3, 0.5], [LEAF, 3, 0.4]]},
	"greenwing": {"name": "Greenwing", "where": ["forest", "jungle"], "temper": "neutral", "active": "day", "habitat": "trees", "w": 5.0, "h": 4.0, "hp": 18.0, "dmg": 6.0, "go": "fly", "speed": 1.7,
		"body": {"plan": "bird", "len": 5, "span": 6, "base": "#3e7a3a", "belly": "#b8d88a", "accent": "#e8c83a", "dark": "#1a301a", "eye": "#ff4a2a", "skin": "fur"},
		"moves": {"dive": {"v": 3.8}}, "drops": [[LEAF, 3, 0.6]]},
	# (28 Nov, the user's own art, 24 x 16: a ground crawler now, not a serpent swimming through the air; it lunges in a
	# low leap and spits; the old serpent's 16 one-pixel segments are gone. overlay `_viper_frame`, boss_ai "lunge")
	"viper": {"name": "Vine Viper", "where": ["jungle"], "temper": "predator", "eats": ["reedfrog", "redfrog"], "idle": {"wander": 3, "coil": 2, "rest": 1},
		"w": 10.0, "h": 4.0, "hp": 26.0, "dmg": 7.0, "go": "walk", "speed": 1.2,
		"body": {"plan": "snake", "len": 22, "tall": 4, "base": "#3c8a50", "belly": "#c2cda3", "accent": "#7bbb72", "dark": "#1e302c", "eye": "#ee995b"},
		"moves": {"lunge": {"v": 3.6}, "spit": {"proj": "venom", "n": 1, "spread": 0.1}}, "drops": [[WOOD, 2, 0.5], [CRYSTAL, 1, 0.15]]},
	"redfrog": {"name": "Ember Frog", "where": ["jungle"], "temper": "neutral", "habitat": "water", "w": 5.0, "h": 3.0, "hp": 22.0, "dmg": 6.0, "go": "hop", "speed": 0.9,
		"body": {"plan": "toad", "len": 5, "tall": 3, "base": "#d8402a", "belly": "#f0d070", "accent": "#2a3ad8", "dark": "#401a10", "eye": "#1a1a1a", "skin": "spots"},
		"moves": {"tongue": {}, "spit": {"proj": "venom", "n": 2, "spread": 0.2}}, "drops": [[SHROOM, 1, 0.3], [CRYSTAL, 1, 0.1]]},
	"bogtoad": {"name": "Bog Toad", "where": ["marsh"], "temper": "territorial", "habitat": "water", "eats": ["reedfrog"], "w": 7.0, "h": 5.0, "hp": 34.0, "dmg": 7.0, "go": "hop", "speed": 0.9,
		"body": {"plan": "toad", "len": 7, "tall": 5, "base": "#5a6a34", "belly": "#b0a868", "accent": "#7a5a2a", "dark": "#26301a", "eye": "#ffb21a", "skin": "warts"},
		"moves": {"tongue": {}, "slam": {}, "spit": {"proj": "mudball", "n": 2, "spread": 0.2}}, "drops": [[MUD, 4, 0.8], [SHROOM, 1, 0.3]]},
	"leech": {"name": "Mire Leech", "where": ["marsh"], "temper": "predator", "habitat": "water", "eats": ["reedfrog"], "w": 6.0, "h": 5.0, "hp": 18.0, "dmg": 6.0, "go": "slither", "speed": 1.4,
		"body": {"plan": "serpent", "segs": 7, "rad": 2.3, "base": "#3a3028", "belly": "#8a5a4a", "accent": "#c83a3a", "dark": "#1a1410", "eye": "#ff6a3a"},
		"moves": {"dive": {"v": 3.4}}, "drops": [[MUD, 3, 0.6], [WATER, 3, 0.6]]},
	"frostwolf": {"name": "Frost Wolf", "where": ["tundra"], "temper": "predator", "eats": ["snowhare"], "pack": 3, "w": 12.0, "h": 9.0, "hp": 30.0, "dmg": 8.0, "go": "walk", "speed": 1.5,
		"body": {"plan": "beast", "len": 11, "tall": 5, "leg": 5, "head": 4, "neck": 2, "base": "#c8d4de", "belly": "#eef4f8", "accent": "#8fe8ff",
			"dark": "#4a5a6a", "eye": "#5cf0ff", "skin": "fur", "tail": "long", "ears": true},
		"moves": {"charge": {"v": 3.8}}, "drops": [[SNOW, 4, 0.6], [FROST, 1, 0.3]]},
	"snowowl": {"name": "Snow Owl", "where": ["tundra"], "temper": "predator", "active": "night", "habitat": "trees", "eats": ["snowhare"], "w": 6.0, "h": 5.0, "hp": 20.0, "dmg": 6.0, "go": "fly", "speed": 1.6,
		"body": {"plan": "bird", "len": 6, "span": 7, "base": "#e8eef4", "belly": "#ffffff", "accent": "#e8b03a", "dark": "#6a7a8a", "eye": "#ffd23a", "skin": "fur"},
		"moves": {"dive": {"v": 3.8}}, "drops": [[SNOW, 3, 0.6], [FROST, 1, 0.2]]},
	"craghawk": {"name": "Crag Hawk", "where": ["mountain"], "temper": "predator", "active": "day", "eats": ["hare"], "idle": {"circle": 2, "soar": 3, "perch": 1}, "w": 6.0, "h": 5.0, "hp": 22.0, "dmg": 7.0, "go": "fly", "speed": 1.9,
		"body": {"plan": "bird", "len": 6, "span": 7, "base": "#7a5a3a", "belly": "#c8a878", "accent": "#e8c040", "dark": "#2e2018", "eye": "#ffea3a", "skin": "fur"},
		"moves": {"dive": {"v": 4.2}}, "drops": [[STONE, 3, 0.5], [COPPER, 1, 0.25]]},
	"ram": {"name": "Rock Ram", "where": ["mountain"], "temper": "territorial", "active": "day", "idle": {"graze": 4, "wander": 2, "rest": 1, "sniff": 1}, "w": 13.0, "h": 10.0, "hp": 46.0, "dmg": 10.0, "go": "walk", "speed": 1.0,
		"body": {"plan": "beast", "len": 12, "tall": 6, "leg": 5, "head": 4.5, "neck": 2, "base": "#8a8478", "belly": "#d8d0c0", "accent": "#5a5248",
			"dark": "#2a2622", "eye": "#ffb03a", "skin": "fur", "horns": true, "tail": "short"},
		"moves": {"charge": {"v": 3.6}, "slam": {}}, "drops": [[STONE, 4, 0.6], [COPPER, 1, 0.3]]},
	"hyena": {"name": "Dust Hyena", "where": ["savanna"], "temper": "predator", "active": "night", "eats": ["hare", "skink"], "scavenge": true, "pack": 3, "w": 12.0, "h": 8.0, "hp": 28.0, "dmg": 7.0, "go": "walk", "speed": 1.5,
		"body": {"plan": "beast", "len": 11, "tall": 5, "leg": 5, "head": 4, "neck": 2, "base": "#b89058", "belly": "#e0c898", "accent": "#5a3a1a",
			"dark": "#3a2410", "eye": "#ffd25a", "skin": "spots", "tail": "tuft", "ears": true},
		"moves": {"charge": {"v": 3.8}}, "drops": [[DRYGRASS, 4, 0.6], [COPPER, 1, 0.2]]},
	"vulture": {"name": "Vulture", "where": ["savanna", "desert", "saltflats"], "temper": "neutral", "active": "day", "scavenge": true, "idle": {"soar": 4, "circle": 1, "perch": 1}, "w": 9.0, "h": 7.0, "hp": 22.0, "dmg": 6.0, "go": "fly", "speed": 1.6,
		"body": {"plan": "bird", "len": 9, "span": 11, "base": "#3a2e28", "belly": "#d8b8a0", "accent": "#e8a0a0", "dark": "#1a1410", "eye": "#ffd23a", "skin": "fur"},
		"moves": {"dive": {"v": 3.6}}, "drops": [[DRYGRASS, 2, 0.5]]},
	"sandviper": {"name": "Sand Viper", "where": ["desert"], "temper": "predator", "habitat": "soft", "eats": ["skink"], "w": 6.0, "h": 5.0, "hp": 30.0, "dmg": 9.0, "go": "burrow", "speed": 1.4,
		"body": {"plan": "serpent", "segs": 11, "rad": 2.4, "base": "#c8985a", "belly": "#f0dca8", "accent": "#8a4a1a", "dark": "#5a3a1a", "eye": "#ff3a1a", "teeth": true},
		"moves": {"breach": {"proj": "sandball", "n": 2, "spread": 0.3}}, "drops": [[SAND, 4, 0.8], [CRYSTAL, 1, 0.15]]},
	"jackal": {"name": "Desert Jackal", "where": ["desert"], "temper": "predator", "active": "night", "eats": ["skink", "hare"], "scavenge": true, "pack": 2, "w": 8.0, "h": 6.0, "hp": 24.0, "dmg": 7.0, "go": "walk", "speed": 1.5,
		"body": {"plan": "beast", "len": 8, "tall": 4, "leg": 3, "head": 3, "neck": 1, "base": "#d0a868", "belly": "#f0dcb0", "accent": "#7a5a2a",
			"dark": "#4a3418", "eye": "#ffd23a", "skin": "fur", "tail": "long", "ears": true},
		"moves": {"charge": {"v": 3.8}}, "drops": [[SAND, 3, 0.5], [SANDSTONE, 2, 0.3]]},
	"sporepuff": {"name": "Spore Puff", "where": ["grove"], "temper": "neutral", "w": 5.0, "h": 5.0, "hp": 30.0, "dmg": 5.0, "go": "walk", "speed": 0.45,
		"body": {"plan": "fungus", "len": 5, "tall": 5, "base": "#a05ac8", "belly": "#f0e0d0", "accent": "#e8a0ff", "dark": "#3a1c4a", "eye": "#3fffe0", "skin": "spots"},
		"moves": {"cloud": {"r": 12.0, "t": 200}}, "drops": [[SHROOM, 2, 0.7], [MYCELIUM, 3, 0.5]]},
	"mycelite": {"name": "Mycelite", "where": ["grove"], "temper": "territorial", "w": 5.0, "h": 6.0, "hp": 20.0, "dmg": 5.0, "go": "hop", "speed": 0.8,
		"body": {"plan": "fungus", "len": 5, "tall": 6, "base": "#4a8ac8", "belly": "#e8e0d8", "accent": "#3fe0c8", "dark": "#1a2a4a", "eye": "#ffea5a", "skin": "spots"},
		"moves": {"spit": {"proj": "spore", "n": 1, "spread": 0.1}}, "drops": [[SHROOM, 2, 0.6]]},
	"crawler": {"name": "Cave Crawler", "where": ["cave1"], "temper": "predator", "w": 12.0, "h": 5.0, "hp": 30.0, "dmg": 8.0, "go": "walk", "speed": 1.2,
		"body": {"plan": "beast", "len": 12, "tall": 4, "leg": 3, "head": 4, "neck": 0, "base": "#4a4a52", "belly": "#7a7a84", "accent": "#7affd0",
			"dark": "#1a1a20", "eye": "#7affd0", "skin": "scales", "spikes": 4, "tail": "long"},
		"moves": {"charge": {"v": 3.4}}, "drops": [[STONE, 3, 0.5], [COAL, 2, 0.4], [COPPER, 1, 0.3]]},
	"glowworm": {"name": "Glow Worm", "where": ["cave2"], "temper": "neutral", "habitat": "ceiling", "idle": {"roost": 4, "wander": 1}, "w": 5.0, "h": 5.0, "hp": 30.0, "dmg": 7.0, "go": "slither", "speed": 1.5,
		"body": {"plan": "serpent", "segs": 9, "rad": 1.9, "base": "#2a4a5a", "belly": "#9affe8", "accent": "#3fffe0", "dark": "#0e1a22", "eye": "#c8ffff"},
		"moves": {"spit": {"proj": "spore", "n": 1, "spread": 0.1}}, "drops": [[SHROOM, 2, 0.6], [CRYSTAL, 1, 0.25]]},
	"stonetoad": {"name": "Stone Toad", "where": ["cave2"], "temper": "territorial", "w": 8.0, "h": 6.0, "hp": 50.0, "dmg": 9.0, "go": "hop", "speed": 0.8,
		"body": {"plan": "toad", "len": 8, "tall": 6, "base": "#6a6a64", "belly": "#a8a49a", "accent": "#d8a03a", "dark": "#2a2a26", "eye": "#ffb03a", "skin": "warts"},
		"moves": {"tongue": {}, "slam": {}, "spit": {"proj": "rock", "n": 1, "spread": 0.1}}, "drops": [[STONE, 4, 0.6], [DEEPSTONE, 2, 0.4], [COPPER, 1, 0.3]]},
	# (27 Nov; user: "i also feel a lack of enemies digging underground, we need developed cave systems with underground
	# foliage and creatures living there as well") each cave layer's own ("ug0" Glowroot Caverns, "ug1" Prism
	# Hollows, "ug2" Frostvein Grottos, "ug3" Smoldering Vaults: the `ug` of the biome above), as well as the depths'
	# (29 Nov, the user's own art, 22 x 8: a cave centipede that crawls along the roof upside down and drops on you,
	# not a serpent swimming through the air. main `_cling_move`, `_cling_life`; boss_ai "drop"; overlay `_rootcrawler_frame`)
	"rootcrawler": {"name": "Rootcrawler", "where": ["ug0"], "temper": "predator", "habitat": "ceiling", "idle": {"wander": 3, "sniff": 1, "rest": 1}, "w": 14.0, "h": 4.0, "hp": 28.0, "dmg": 8.0, "go": "walk", "speed": 1.2, "cling": true,
		"body": {"plan": "centipede", "len": 22, "tall": 4, "base": "#5a3e24", "belly": "#c8a070", "accent": "#7affc0", "dark": "#261b16", "eye": "#7affc0", "teeth": true},
		"moves": {"drop": {}, "lunge": {"v": 3.0}}, "drops": [[WOOD, 2, 0.5], [SHROOM, 1, 0.4]]},
	"glowmoth": {"name": "Glowcap Moth", "where": ["ug0"], "temper": "neutral", "w": 6.0, "h": 4.0, "hp": 16.0, "dmg": 5.0, "go": "fly", "speed": 1.2,
		"body": {"plan": "bird", "len": 5, "span": 9, "base": "#2a5a56", "belly": "#a0fff0", "accent": "#3fffe0", "dark": "#0e2422", "eye": "#c8ffff", "skin": "spots"},
		"moves": {"dive": {"v": 2.8}}, "drops": [[SHROOM, 2, 0.7]]},
	"mosslurker": {"name": "Moss Lurker", "where": ["ug0"], "temper": "territorial", "idle": {"rest": 3, "sniff": 2, "wander": 1}, "w": 12.0, "h": 8.0, "hp": 44.0, "dmg": 9.0, "go": "walk", "speed": 0.9,
		"body": {"plan": "beast", "len": 11, "tall": 6, "leg": 3, "head": 4.5, "neck": 0, "base": "#3e4a2a", "belly": "#7a8a58", "accent": "#7ad84a",
			"dark": "#1a2210", "eye": "#c8ff5a", "skin": "moss", "spikes": 3, "tail": "short"},
		"moves": {"charge": {"v": 3.2}, "slam": {}}, "drops": [[DIRT, 4, 0.6], [LEAF, 3, 0.5], [COPPER, 1, 0.25]]},
	"prismbeetle": {"name": "Prism Beetle", "where": ["ug1"], "temper": "territorial", "w": 10.0, "h": 6.0, "hp": 40.0, "dmg": 8.0, "go": "walk", "speed": 1.0,
		"body": {"plan": "beast", "len": 9, "tall": 4, "leg": 2, "head": 3.5, "neck": 0, "base": "#5a3a6a", "belly": "#b88ad0", "accent": "#f2a6ff",
			"dark": "#22142a", "eye": "#ffd6ff", "skin": "scales", "spikes": 5, "tail": "short"},
		"moves": {"charge": {"v": 3.4}}, "drops": [[CRYSTAL, 1, 0.35], [SANDSTONE, 3, 0.6]]},
	"shardbat": {"name": "Shard Bat", "where": ["ug1"], "temper": "predator", "habitat": "ceiling", "w": 7.0, "h": 5.0, "hp": 18.0, "dmg": 7.0, "go": "fly", "speed": 1.8,
		"body": {"plan": "bird", "len": 5, "span": 10, "base": "#3a2a4a", "belly": "#8a6aa8", "accent": "#e070ff", "dark": "#140c1c", "eye": "#ff9aff", "skin": "fur"},
		"moves": {"dive": {"v": 4.0}}, "drops": [[CRYSTAL, 1, 0.25], [SAND, 2, 0.5]]},
	"icecrawler": {"name": "Rime Crawler", "where": ["ug2"], "temper": "predator", "w": 13.0, "h": 5.0, "hp": 34.0, "dmg": 9.0, "go": "walk", "speed": 1.3,
		"body": {"plan": "beast", "len": 13, "tall": 4, "leg": 3, "head": 4, "neck": 0, "base": "#a8c8d8", "belly": "#e8f6ff", "accent": "#5ac8ff",
			"dark": "#3a4a5a", "eye": "#5cf0ff", "skin": "scales", "spikes": 4, "tail": "long"},
		"moves": {"charge": {"v": 3.6}}, "drops": [[ICE, 3, 0.6], [FROST, 1, 0.35]]},
	"rimebat": {"name": "Rime Bat", "where": ["ug2"], "temper": "predator", "habitat": "ceiling", "w": 7.0, "h": 5.0, "hp": 18.0, "dmg": 7.0, "go": "fly", "speed": 1.8,
		"body": {"plan": "bird", "len": 5, "span": 10, "base": "#7a8a9a", "belly": "#e0f0ff", "accent": "#8fe8ff", "dark": "#2a3440", "eye": "#c4f4ff", "skin": "fur"},
		"moves": {"dive": {"v": 4.0}}, "drops": [[SNOW, 2, 0.5], [FROST, 1, 0.25]]},
	"cinderslug": {"name": "Cinder Slug", "where": ["ug3"], "temper": "neutral", "fireproof": true, "w": 8.0, "h": 6.0, "hp": 46.0, "dmg": 9.0, "go": "slither", "speed": 0.8,
		"body": {"plan": "serpent", "segs": 7, "rad": 2.8, "base": "#3a1a14", "belly": "#ff8a2a", "accent": "#ffd23a", "dark": "#140806", "eye": "#ffea5a"},
		"moves": {"spit": {"proj": "efire", "n": 2, "spread": 0.25}}, "drops": [[EMBER, 2, 0.6], [ASH, 3, 0.6]]},
	"ashbeetle": {"name": "Ash Beetle", "where": ["ug3"], "temper": "territorial", "fireproof": true, "w": 11.0, "h": 6.0, "hp": 48.0, "dmg": 10.0, "go": "walk", "speed": 1.0,
		"body": {"plan": "beast", "len": 10, "tall": 4, "leg": 2, "head": 4, "neck": 0, "base": "#3a3430", "belly": "#7a6a5a", "accent": "#ff6a2a",
			"dark": "#141210", "eye": "#ffb03a", "skin": "scales", "spikes": 5, "tail": "short"},
		"moves": {"charge": {"v": 3.4}, "slam": {}}, "drops": [[ASH, 4, 0.7], [OBSIDIAN, 1, 0.3]]},
	"magmahound": {"name": "Magma Hound", "where": ["cave3"], "temper": "predator", "fireproof": true, "w": 13.0, "h": 10.0, "hp": 60.0, "dmg": 12.0, "go": "walk", "speed": 1.4,
		"body": {"plan": "beast", "len": 12, "tall": 6, "leg": 5, "head": 4.5, "neck": 2, "base": "#4a1a14", "belly": "#8a3a1a", "accent": "#ff8a2a",
			"dark": "#1a0a08", "eye": "#ffd23a", "skin": "scales", "spikes": 5, "tail": "long", "ears": true},
		"moves": {"charge": {"v": 4.0}, "spit": {"proj": "efire", "n": 2, "spread": 0.2}}, "drops": [[EMBER, 3, 1.0], [OBSIDIAN, 2, 0.4]]},
	# prey (ecology.gd): they live alongside the hunters, and run from them and from you
	"hare": {"name": "Meadow Hare", "where": ["forest", "savanna", "mountain", "meadow", "elder"], "temper": "prey", "active": "day", "pack": 2,
		"idle": {"graze": 4, "sniff": 2, "wander": 2, "rest": 1}, "w": 6.0, "h": 4.0, "hp": 10.0, "dmg": 0.0, "go": "walk", "speed": 1.4,
		"body": {"plan": "beast", "len": 5, "tall": 3, "leg": 2, "head": 2.5, "neck": 0, "base": "#9a7a58", "belly": "#e8dcc8", "accent": "#6a5038",
			"dark": "#2a2018", "eye": "#1a1a1a", "skin": "fur", "tail": "short", "ears": true, "long_ears": true},
		"moves": {}, "drops": [[DRYGRASS, 2, 0.5]]},
	"snowhare": {"name": "Snow Hare", "where": ["tundra", "crystalfields"], "temper": "prey", "pack": 2,
		"idle": {"graze": 3, "sniff": 2, "wander": 2, "rest": 2}, "w": 6.0, "h": 4.0, "hp": 10.0, "dmg": 0.0, "go": "walk", "speed": 1.4,
		"body": {"plan": "beast", "len": 5, "tall": 3, "leg": 2, "head": 2.5, "neck": 0, "base": "#e8eef2", "belly": "#ffffff", "accent": "#a8b4c0",
			"dark": "#4a5460", "eye": "#1a1a1a", "skin": "fur", "tail": "short", "ears": true, "long_ears": true},
		"moves": {}, "drops": [[SNOW, 2, 0.5]]},
	"deer": {"name": "Glade Deer", "where": ["forest", "jungle", "elder"], "temper": "prey", "active": "day", "pack": 3,
		"idle": {"graze": 5, "wander": 2, "sniff": 2, "rest": 1, "drink": 1}, "w": 13.0, "h": 14.0, "hp": 30.0, "dmg": 0.0, "go": "walk", "speed": 1.5,
		"body": {"plan": "beast", "len": 12, "tall": 5, "leg": 7, "head": 3.5, "neck": 4, "antlers": 2, "base": "#a0683a", "belly": "#e8d0a8", "accent": "#7a5a3a",
			"dark": "#3a2414", "eye": "#1a1a1a", "skin": "spots", "tail": "short", "ears": true},
		"moves": {}, "drops": [[WOOD, 2, 0.4], [LEAF, 3, 0.5]]},
	"skink": {"name": "Dune Skink", "where": ["desert", "savanna"], "temper": "prey", "active": "day",
		"idle": {"bask": 4, "sniff": 2, "wander": 3}, "w": 5.0, "h": 2.0, "hp": 8.0, "dmg": 0.0, "go": "walk", "speed": 1.6,
		"body": {"plan": "beast", "len": 4, "tall": 2, "leg": 1, "head": 2, "neck": 0, "base": "#c89a5a", "belly": "#f0dca8", "accent": "#3a8aa8",
			"dark": "#4a3418", "eye": "#1a1a1a", "skin": "scales", "tail": "long", "spikes": 0},
		"moves": {}, "drops": [[SAND, 2, 0.5]]},
	"reedfrog": {"name": "Reed Frog", "where": ["marsh", "jungle", "mangrove"], "temper": "prey", "habitat": "water",
		"w": 4.0, "h": 3.0, "hp": 8.0, "dmg": 0.0, "go": "hop", "speed": 0.9,
		"body": {"plan": "toad", "len": 4, "tall": 3, "base": "#5aa83a", "belly": "#e8f0a0", "accent": "#e8d03a", "dark": "#1a3a14", "eye": "#1a1a1a", "skin": "spots"},
		"moves": {}, "drops": [[SHROOM, 1, 0.2]]},
	# the ashlands (Cindrel, Sere)
	"cinderwing": {"name": "Cinderwing", "where": ["ashland"], "temper": "predator", "fireproof": true, "w": 6.0, "h": 5.0, "hp": 22.0, "dmg": 7.0, "go": "fly", "speed": 1.8,
		"body": {"plan": "bird", "len": 6, "span": 7, "base": "#3a2e2a", "belly": "#8a4a2a", "accent": "#ff8a2a", "dark": "#140c0a", "eye": "#ffd23a", "skin": "fur"},
		"moves": {"dive": {"v": 4.0}}, "drops": [[ASH, 3, 0.6], [EMBER, 1, 0.2]]},
	"scorchhound": {"name": "Scorch Hound", "where": ["ashland"], "temper": "predator", "fireproof": true, "pack": 2, "w": 12.0, "h": 9.0, "hp": 32.0, "dmg": 9.0, "go": "walk", "speed": 1.5,
		"body": {"plan": "beast", "len": 11, "tall": 5, "leg": 5, "head": 4, "neck": 2, "base": "#4a2a22", "belly": "#8a4a2a", "accent": "#ff7a2a",
			"dark": "#1a0c08", "eye": "#ffd23a", "skin": "scales", "spikes": 4, "tail": "long", "ears": true},
		"moves": {"charge": {"v": 3.8}}, "drops": [[ASH, 3, 0.5], [OBSIDIAN, 1, 0.3]]},
	"lavatoad": {"name": "Lava Toad", "where": ["ashland"], "temper": "territorial", "fireproof": true, "w": 7.0, "h": 5.0, "hp": 36.0, "dmg": 8.0, "go": "hop", "speed": 0.9,
		"body": {"plan": "toad", "len": 7, "tall": 5, "base": "#5a2a1a", "belly": "#c8602a", "accent": "#ffb03a", "dark": "#1e0c08", "eye": "#ffe14a", "skin": "warts"},
		"moves": {"tongue": {}, "slam": {}, "spit": {"proj": "efire", "n": 2, "spread": 0.2}}, "drops": [[MAGMAROCK, 3, 0.6], [EMBER, 1, 0.3]]},
	# the drowned shelves (Thalassa): "swim" ones keep to the water
	"reefeel": {"name": "Reef Eel", "where": ["ocean"], "temper": "predator", "swim": true, "w": 4.0, "h": 3.0, "hp": 26.0, "dmg": 8.0, "go": "slither", "speed": 1.9,
		"body": {"plan": "serpent", "segs": 14, "rad": 1.1, "base": "#2a6a6a", "belly": "#c8e870", "accent": "#ffd23a", "dark": "#0e2a2a", "eye": "#ff6a3a"},
		"moves": {"dive": {"v": 3.6}}, "drops": [[SAND, 2, 0.5], [CRYSTAL, 1, 0.15]]},
	"driftjelly": {"name": "Drift Jelly", "where": ["ocean"], "temper": "neutral", "swim": true, "w": 5.0, "h": 5.0, "hp": 18.0, "dmg": 6.0, "go": "fly", "speed": 0.5,
		"col": Color(1.0, 0.5, 0.85),
		"body": {"plan": "fungus", "len": 5, "tall": 5, "base": "#8ac8ff", "belly": "#e8f4ff", "accent": "#ff7ad8", "dark": "#2a4a8a", "eye": "#ffffff", "skin": "spots"},
		"moves": {"cloud": {"r": 10.0, "t": 160}}, "drops": [[WATER, 3, 0.6], [CRYSTAL, 1, 0.2]]},
	# the abyss of a deep ocean world: things that make their own light ("glow": main gives each a light)
	"lanterneel": {"name": "Lantern Eel", "where": ["abyss"], "temper": "predator", "swim": true, "w": 5.0, "h": 4.0, "hp": 40.0, "dmg": 10.0, "go": "slither", "speed": 2.0,
		"glow": Color(0.35, 0.95, 1.0),
		"body": {"plan": "serpent", "segs": 18, "rad": 1.3, "base": "#14202e", "belly": "#2a4a5a", "accent": "#5cf0ff", "dark": "#05080e", "eye": "#c8ffff"},
		"moves": {"dive": {"v": 3.8}}, "drops": [[ABYSSPEARL, 1, 0.3], [CRYSTAL, 1, 0.2]]},
	"skyray": {"name": "Sky Ray", "where": ["giant"], "temper": "neutral", "w": 14.0, "h": 6.0, "hp": 50.0, "dmg": 9.0, "go": "fly", "speed": 1.0,
		"idle": {"soar": 4, "circle": 3}, "glow": Color(0.6, 0.9, 1.0),
		"body": {"plan": "bird", "len": 12, "span": 14, "base": "#5a6aa8", "belly": "#c8d8ff", "accent": "#8ae8ff", "dark": "#1a2040", "eye": "#eaffff", "skin": "spots"},
		"moves": {"dive": {"v": 3.0}}, "drops": [[VOIDESS, 1, 0.35], [CRYSTAL, 2, 0.4]]},
	"stormkite": {"name": "Storm Kite", "where": ["giant"], "temper": "predator", "w": 7.0, "h": 5.0, "hp": 26.0, "dmg": 8.0, "go": "fly", "speed": 2.2,
		"idle": {"circle": 3, "soar": 2},
		"body": {"plan": "bird", "len": 6, "span": 8, "base": "#c87a2a", "belly": "#ffd890", "accent": "#fff06a", "dark": "#3a2010", "eye": "#ffffff", "skin": "fur"},
		"moves": {"dive": {"v": 4.6}}, "drops": [[COPPER, 2, 0.4], [WISP, 1, 0.3]]},
	"abyssjelly": {"name": "Abyss Jelly", "where": ["abyss"], "temper": "neutral", "swim": true, "w": 7.0, "h": 7.0, "hp": 26.0, "dmg": 8.0, "go": "fly", "speed": 0.4,
		"glow": Color(1.0, 0.45, 0.9), "col": Color(1.0, 0.45, 0.9),
		"body": {"plan": "fungus", "len": 7, "tall": 7, "base": "#3a2a6a", "belly": "#c8a8ff", "accent": "#ff6ae8", "dark": "#140a2a", "eye": "#ffffff", "skin": "spots"},
		"moves": {"cloud": {"r": 12.0, "t": 160}}, "drops": [[WATER, 3, 0.6], [CRYSTAL, 1, 0.3]]},
	"gulper": {"name": "Gulper", "where": ["abyss"], "temper": "predator", "swim": true, "w": 10.0, "h": 7.0, "hp": 60.0, "dmg": 14.0, "go": "fly", "speed": 1.1,
		"glow": Color(0.6, 1.0, 0.55),
		"body": {"plan": "toad", "len": 10, "tall": 7, "base": "#101820", "belly": "#2a3a40", "accent": "#9aff7a", "dark": "#030608", "eye": "#e8ffd8", "skin": "warts"},
		"moves": {"tongue": {}, "dive": {"v": 3.2}}, "drops": [[ABYSSPEARL, 2, 0.4]]},
	"stormgull": {"name": "Storm Gull", "where": ["ocean", "kelp"], "temper": "neutral", "active": "day", "scavenge": true, "w": 6.0, "h": 4.0, "hp": 18.0, "dmg": 6.0, "go": "fly", "speed": 1.9,
		"body": {"plan": "bird", "len": 5, "span": 7, "base": "#e8eef0", "belly": "#ffffff", "accent": "#ffb03a", "dark": "#5a6670", "eye": "#1a1a1a", "skin": "fur"},
		"moves": {"dive": {"v": 3.8}}, "drops": [[SAND, 2, 0.4]]},
	# each kind of world's own biome's creatures (26 Nov)
	"basaltmonitor": {"name": "Basalt Monitor", "where": ["basalt", "slag"], "temper": "predator", "w": 13.0, "h": 6.0, "hp": 38.0, "dmg": 9.0, "go": "walk", "speed": 1.3,
		"body": {"plan": "beast", "len": 13, "tall": 4, "leg": 3, "head": 4, "neck": 1, "base": "#2e2e36", "belly": "#56565e", "accent": "#ff7a2a",
			"dark": "#101014", "eye": "#ffb03a", "skin": "scales", "spikes": 4, "tail": "long"},
		"moves": {"charge": {"v": 3.4}, "spit": {"proj": "efire", "n": 1, "spread": 0.0}}, "drops": [[DEEPSTONE, 4, 0.7], [EMBER, 1, 0.25]]},
	# a dying star's (26 Nov): flare wisps drifting over the slag, slag crawlers on it; a black hole's Hollow: rift
	# rays gliding over the rifts, null stalkers hunting there
	"flarewisp": {"name": "Flare Wisp", "where": ["slag", "corona"], "temper": "neutral", "w": 6.0, "h": 6.0, "hp": 22.0, "dmg": 8.0, "go": "fly", "speed": 1.4,
		"idle": {"soar": 3, "circle": 3}, "glow": Color(1.0, 0.7, 0.3),
		"body": {"plan": "bird", "len": 5, "span": 9, "base": "#ff8a2a", "belly": "#ffe68a", "accent": "#fffbe0", "dark": "#7a2a06", "eye": "#ffffff", "skin": "fur"},
		"moves": {"dive": {"v": 3.2}, "spit": {"proj": "efire", "n": 1, "spread": 0.0}}, "drops": [[EMBER, 2, 0.5], [FIREOPAL, 1, 0.2]]},
	"slagcrawler": {"name": "Slag Crawler", "where": ["slag"], "temper": "territorial", "w": 14.0, "h": 7.0, "hp": 48.0, "dmg": 11.0, "go": "walk", "speed": 1.0,
		"body": {"plan": "beast", "len": 14, "tall": 5, "leg": 3, "head": 5, "neck": 1, "base": "#3a2a26", "belly": "#7a4a2a", "accent": "#ffb03a",
			"dark": "#140c0a", "eye": "#ffe14a", "skin": "scales", "spikes": 6, "tail": "short"},
		"moves": {"charge": {"v": 3.0}, "slam": {}}, "drops": [[MAGMAROCK, 4, 0.7], [OBSIDIAN, 2, 0.4], [FIREOPAL, 1, 0.15]]},
	"riftray": {"name": "Rift Ray", "where": ["rift"], "temper": "neutral", "w": 14.0, "h": 6.0, "hp": 50.0, "dmg": 9.0, "go": "fly", "speed": 0.9,
		"idle": {"soar": 4, "circle": 3}, "glow": Color(0.75, 0.5, 1.0),
		"body": {"plan": "bird", "len": 12, "span": 14, "base": "#2a1a4a", "belly": "#8a6ac8", "accent": "#e0b0ff", "dark": "#0a0614", "eye": "#ffffff", "skin": "spots"},
		"moves": {"dive": {"v": 3.0}}, "drops": [[VOIDESS, 2, 0.45], [CRYSTAL, 2, 0.4]]},
	"nullstalker": {"name": "Null Stalker", "where": ["rift"], "temper": "predator", "w": 8.0, "h": 5.0, "hp": 30.0, "dmg": 10.0, "go": "fly", "speed": 2.3,
		"idle": {"circle": 3, "soar": 2},
		"body": {"plan": "bird", "len": 7, "span": 9, "base": "#14081e", "belly": "#4a2a6a", "accent": "#c88aff", "dark": "#000000", "eye": "#ff5aff", "skin": "fur"},
		"moves": {"dive": {"v": 4.8}}, "drops": [[VOIDESS, 1, 0.4], [XENITE, 1, 0.2]]},
	"steammoth": {"name": "Steam Moth", "where": ["basalt"], "temper": "neutral", "active": "night", "w": 6.0, "h": 4.0, "hp": 16.0, "dmg": 6.0, "go": "fly", "speed": 1.2,
		"body": {"plan": "bird", "len": 5, "span": 9, "base": "#8a7a6a", "belly": "#e8d8c8", "accent": "#ff9a3a", "dark": "#3a2e26", "eye": "#ffd23a", "skin": "fur"},
		"moves": {"dive": {"v": 3.0}}, "drops": [[ASH, 3, 0.6], [EMBER, 1, 0.15]]},
	"tideotter": {"name": "Tide Otter", "where": ["kelp"], "temper": "prey", "active": "day", "pack": 2, "idle": {"graze": 5, "wander": 2, "sniff": 2, "rest": 1, "drink": 1},
		"w": 10.0, "h": 6.0, "hp": 22.0, "dmg": 0.0, "go": "walk", "speed": 1.5,
		"body": {"plan": "beast", "len": 10, "tall": 4, "leg": 3, "head": 3.5, "neck": 2, "base": "#6a4a32", "belly": "#c8a882", "accent": "#4a3222",
			"dark": "#24180e", "eye": "#1a1a1a", "skin": "fur", "tail": "long", "ears": true},
		"moves": {}, "drops": [[SAND, 2, 0.5], [LEAF, 2, 0.4]]},
	"kelpserpent": {"name": "Kelp Serpent", "where": ["kelp"], "temper": "predator", "swim": true, "w": 4.0, "h": 3.0, "hp": 30.0, "dmg": 9.0, "go": "slither", "speed": 1.8,
		"body": {"plan": "serpent", "segs": 16, "rad": 1.2, "base": "#2a5a2a", "belly": "#a8c86a", "accent": "#3affd8", "dark": "#0e2a10", "eye": "#ffe14a"},
		"moves": {"dive": {"v": 3.6}}, "drops": [[LEAF, 3, 0.6], [CRYSTAL, 1, 0.12]]},
	"salthopper": {"name": "Salt Hopper", "where": ["saltflats"], "temper": "prey", "active": "day", "pack": 3, "w": 6.0, "h": 4.0, "hp": 16.0, "dmg": 0.0, "go": "hop", "speed": 0.9,
		"body": {"plan": "toad", "len": 6, "tall": 4, "base": "#ece4dc", "belly": "#fff8f0", "accent": "#e8909a", "dark": "#6a5a54", "eye": "#3a1a1a", "skin": "spots"},
		"moves": {}, "drops": [[SANDSTONE, 2, 0.5], [SAND, 2, 0.5]]},
	"miragefox": {"name": "Mirage Fox", "where": ["saltflats"], "temper": "predator", "active": "night", "eats": ["salthopper", "skink"], "w": 11.0, "h": 8.0, "hp": 28.0, "dmg": 8.0, "go": "walk", "speed": 1.6,
		"body": {"plan": "beast", "len": 10, "tall": 4, "leg": 5, "head": 3.5, "neck": 2, "base": "#e8dcc8", "belly": "#fff6ea", "accent": "#e8a85a",
			"dark": "#5a4a3a", "eye": "#5af0ff", "skin": "fur", "tail": "tuft", "ears": true},
		"moves": {"charge": {"v": 3.8}}, "drops": [[SAND, 3, 0.6], [CRYSTAL, 1, 0.15]]},
	"mirecroc": {"name": "Mangrove Croc", "where": ["mangrove"], "temper": "territorial", "habitat": "water", "w": 16.0, "h": 6.0, "hp": 44.0, "dmg": 10.0, "go": "walk", "speed": 1.0,
		"body": {"plan": "beast", "len": 16, "tall": 4, "leg": 2, "head": 5, "neck": 1, "base": "#3a4a2a", "belly": "#8a8a5a", "accent": "#5a6a3a",
			"dark": "#18200e", "eye": "#ffd23a", "skin": "scales", "spikes": 5, "tail": "long"},
		"moves": {"charge": {"v": 3.0}}, "drops": [[MUD, 4, 0.7], [WOOD, 2, 0.4]]},
	"heron": {"name": "Mangrove Heron", "where": ["mangrove"], "temper": "predator", "active": "day", "habitat": "trees", "eats": ["reedfrog"], "w": 7.0, "h": 6.0, "hp": 20.0, "dmg": 6.0, "go": "fly", "speed": 1.6,
		"body": {"plan": "bird", "len": 7, "span": 10, "base": "#c8d0d8", "belly": "#ffffff", "accent": "#e8b03a", "dark": "#4a5a6a", "eye": "#ffd23a", "skin": "fur"},
		"moves": {"dive": {"v": 3.6}}, "drops": [[LEAF, 2, 0.5], [MUD, 2, 0.4]]},
	"crystalstag": {"name": "Crystal Stag", "where": ["crystalfields"], "temper": "prey", "active": "day", "pack": 2, "idle": {"graze": 5, "wander": 2, "sniff": 2, "rest": 1, "drink": 1},
		"w": 13.0, "h": 14.0, "hp": 32.0, "dmg": 0.0, "go": "walk", "speed": 1.5,
		"body": {"plan": "beast", "len": 12, "tall": 5, "leg": 7, "head": 3.5, "neck": 4, "antlers": 2, "base": "#b8c8d8", "belly": "#f0f8ff", "accent": "#8fe8ff",
			"dark": "#3a4a5a", "eye": "#1a2a3a", "skin": "fur", "tail": "short", "ears": true},
		"moves": {}, "drops": [[FROST, 1, 0.4], [SNOW, 3, 0.6]]},
	"shardlynx": {"name": "Shard Lynx", "where": ["crystalfields"], "temper": "predator", "eats": ["crystalstag", "snowhare"], "w": 12.0, "h": 9.0, "hp": 32.0, "dmg": 9.0, "go": "walk", "speed": 1.6,
		"body": {"plan": "beast", "len": 11, "tall": 5, "leg": 5, "head": 4, "neck": 2, "base": "#d8e8f4", "belly": "#f4faff", "accent": "#5ac8ff",
			"dark": "#4a5a6a", "eye": "#5cf0ff", "skin": "fur", "spikes": 3, "tail": "short", "ears": true},
		"moves": {"charge": {"v": 3.8}}, "drops": [[FROST, 2, 0.4], [ICE, 3, 0.5]]},
	"mossbackelk": {"name": "Mossback Elk", "where": ["elder"], "temper": "prey", "active": "day", "pack": 3, "idle": {"graze": 5, "wander": 2, "sniff": 2, "rest": 1, "drink": 1},
		"w": 15.0, "h": 17.0, "hp": 40.0, "dmg": 0.0, "go": "walk", "speed": 1.4,
		"body": {"plan": "beast", "len": 14, "tall": 6, "leg": 8, "head": 4, "neck": 5, "antlers": 3, "base": "#5a4a34", "belly": "#a08a68", "accent": "#5e9a34",
			"dark": "#24180e", "eye": "#1a1a1a", "skin": "moss", "tail": "short", "ears": true},
		"moves": {}, "drops": [[WOOD, 3, 0.5], [MOSSBLOCK, 2, 0.3]]},
	"fernstalker": {"name": "Fern Stalker", "where": ["elder"], "temper": "predator", "eats": ["mossbackelk", "hare", "deer"], "w": 14.0, "h": 10.0, "hp": 40.0, "dmg": 10.0, "go": "walk", "speed": 1.6,
		"body": {"plan": "beast", "len": 14, "tall": 5, "leg": 6, "head": 4.5, "neck": 2, "base": "#4a6a3a", "belly": "#a8c88a", "accent": "#2a3a1a",
			"dark": "#16200e", "eye": "#ffd23a", "skin": "spots", "tail": "long", "ears": true},
		"moves": {"charge": {"v": 4.0}}, "drops": [[LEAF, 3, 0.6], [AMBER, 1, 0.12]]},
	"meadowsheep": {"name": "Meadow Sheep", "where": ["meadow"], "temper": "prey", "active": "day", "pack": 4, "idle": {"graze": 5, "wander": 2, "sniff": 2, "rest": 1, "drink": 1},
		"w": 11.0, "h": 9.0, "hp": 26.0, "dmg": 0.0, "go": "walk", "speed": 1.1,
		"body": {"plan": "beast", "len": 10, "tall": 6, "leg": 3, "head": 3, "neck": 1, "base": "#ecece4", "belly": "#f8f8f0", "accent": "#3a3430",
			"dark": "#2a2622", "eye": "#1a1a1a", "skin": "fur", "tail": "short", "ears": true},
		"moves": {}, "drops": [[LEAF, 2, 0.4], [DRYGRASS, 3, 0.5]]},
	"bumblewing": {"name": "Bumblewing", "where": ["meadow"], "temper": "neutral", "active": "day", "w": 5.0, "h": 4.0, "hp": 14.0, "dmg": 5.0, "go": "fly", "speed": 1.3,
		"body": {"plan": "bird", "len": 4, "span": 6, "base": "#e8b83a", "belly": "#2a2222", "accent": "#fff2a0", "dark": "#3a2a10", "eye": "#1a1a1a", "skin": "fur"},
		"moves": {"dive": {"v": 3.0}}, "drops": [[LEAF, 1, 0.5], [AMBER, 1, 0.08]]},
	"hedgefox": {"name": "Hedge Fox", "where": ["meadow"], "temper": "predator", "active": "night", "eats": ["hare"], "w": 11.0, "h": 8.0, "hp": 26.0, "dmg": 8.0, "go": "walk", "speed": 1.6,
		"body": {"plan": "beast", "len": 10, "tall": 4, "leg": 5, "head": 3.5, "neck": 2, "base": "#c8642a", "belly": "#f4e8d8", "accent": "#2a1a12",
			"dark": "#3a1a0a", "eye": "#ffd23a", "skin": "fur", "tail": "tuft", "ears": true},
		"moves": {"charge": {"v": 3.8}}, "drops": [[LEAF, 2, 0.5], [DIRT, 2, 0.4]]},
}

## the creatures that live in a place ("forest", "cave2"...)
func creatures_of(where: String) -> Array:
	var out := []
	for id in CREATURES:
		if (CREATURES[id]["where"] as Array).has(where):
			out.append(id)
	return out

var _creature_enemy := {}

## a creature as a foe ("c_<id>"): like a guardian's, but not a boss (no lair, no rage), its own sight
func creature_enemy(type: String) -> Dictionary:
	if _creature_enemy.has(type):
		return _creature_enemy[type]
	var c: Dictionary = CREATURES[type.trim_prefix("c_")]
	var go: String = c["go"]
	var d := {"w": c["w"], "h": c["h"], "hp": c["hp"], "dmg": c["dmg"], "fly": go == "fly" or go == "slither" or go == "burrow", "spr": type,
		"boss": false, "drops": c.get("drops", []), "def": c, "creature": true, "ai": {"sight": 170.0}}
	_creature_enemy[type] = d
	return d

var _boss_enemy := {}

## A guardian as a foe ("boss_<biome>"): the fields every foe has, the boss's own definition in "def".
func boss_enemy(type: String) -> Dictionary:
	if _boss_enemy.has(type):
		return _boss_enemy[type]
	var b: Dictionary = BOSSES[type.trim_prefix("boss_")]
	var d := {"w": b["w"], "h": b["h"], "hp": b["hp"], "dmg": b["dmg"], "fly": bool(b.get("fly", false)), "spr": type,
		"boss": true, "drops": [], "def": b, "biome": type.trim_prefix("boss_"), "ai": {"sight": 400.0}}
	_boss_enemy[type] = d
	return d

## The dungeon wardens of the planet the GPU holds ("warden_<key>" -> its definition from
## wardens.gd), registered by main.gd as the world is made (they come from the dungeons' seeds).
var WARDENS := {}
var _warden_enemy := {}

func register_warden(type: String, wd: Dictionary) -> void:
	WARDENS[type] = wd
	_warden_enemy.erase(type)

## a warden as a foe: a boss like a guardian ("def" is its definition, "key" what marks it beaten)
func warden_enemy(type: String) -> Dictionary:
	if _warden_enemy.has(type):
		return _warden_enemy[type]
	var b: Dictionary = WARDENS[type]
	var d := {"w": b["w"], "h": b["h"], "hp": b["hp"], "dmg": b["dmg"], "fly": bool(b.get("fly", false)), "spr": type,
		"boss": true, "warden": true, "drops": [], "def": b, "biome": "", "key": type, "ai": {"sight": 300.0}}
	_warden_enemy[type] = d
	return d

## a heart boss as a foe ("heart_<kind>"): a boss like a guardian, kept to its chamber ("hall": it wakes only
## with you inside), "key" what marks it beaten
var _heart_enemy := {}
func heart_enemy(type: String) -> Dictionary:
	if _heart_enemy.has(type):
		return _heart_enemy[type]
	var b: Dictionary = HEARTS[type.trim_prefix("heart_")]
	var d := {"w": b["w"], "h": b["h"], "hp": b["hp"], "dmg": b["dmg"], "fly": bool(b.get("fly", false)), "spr": type,
		"boss": true, "heart": true, "hall": true, "drops": [], "def": b, "biome": String(b.get("biome", "")), "key": type, "ai": {"sight": 400.0}}
	_heart_enemy[type] = d
	return d

## who waits at the heart of a world of this kind: "golem" (Vulkhar, on temperate worlds and any kind without
## its own) or "heart_<kind>"
static func heart_type(kind: String) -> String:
	return "heart_" + kind if HEARTS.has(kind) else "golem"

## any foe's definition (the fixed ones, a creature, a guardian, a heart boss or a warden)
func enemy_def(type: String) -> Dictionary:
	if ENEMY.has(type):
		return ENEMY[type]
	if type.begins_with("c_"):
		return creature_enemy(type)
	if type.begins_with("heart_"):
		return heart_enemy(type)
	return warden_enemy(type) if type.begins_with("warden_") else boss_enemy(type)

const PixelKit := preload("res://scripts/pixel_kit.gd")
var kit_sprites := false      # (the art section shows the mage with and without it)
## the palette letters left as drawn by the kit's shading (eyes, gems, stars, trims that are already lights)
const KIT_KEEP := "emYJlQ"

## a sprite through the shading kit: hue-shifted form shading lit from up and in front, and outlines in a deep shade of
## what they wrap; the same size and place as sprite_texture's (one pixel of outline all round)
func kit_sprite_image(key: String) -> Image:
	var d: Dictionary = SPRITES[key]
	var rows: Array = d["rows"]
	var w: int = rows[0].length()
	var h: int = rows.size()
	var px := {}
	var keep := {}
	for y in h:
		var row: String = rows[y]
		for x in w:
			var ch := row[x]
			if ch != ".":
				px[Vector2i(x, y)] = Color.html(d["pal"][ch])
				if KIT_KEEP.contains(ch):
					keep[Vector2i(x, y)] = true
	var shaded := PixelKit.form_shade(px, Vector2i(1, -1), 0.4, 0.35, keep)
	var ring := PixelKit.outline(shaded)
	for q in ring:
		shaded[q] = ring[q]
	return PixelKit.to_image(shaded, w + 2, h + 2, Vector2i(1, 1))

func sprite_texture(key: String) -> ImageTexture:
	# (28 Nov, the shading kit, tried on the mage first: pixel_kit.gd; user: "what would it take to move the artwork
	# more towards this kind of level of detail?")
	if kit_sprites and key.begins_with("mage"):
		return ImageTexture.create_from_image(kit_sprite_image(key))
	# draws the sprite with a 1-pixel dark outline, 16-bit style
	var d: Dictionary = SPRITES[key]
	var rows: Array = d["rows"]
	var w: int = rows[0].length()
	var h: int = rows.size()
	var img := Image.create(w + 2, h + 2, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	for y in h:
		var row: String = rows[y]
		for x in w:
			var ch := row[x]
			if ch != ".":
				img.set_pixel(x + 1, y + 1, Color.html(d["pal"][ch]))
	# (a sprite drawn with its own outline keeps it as drawn: the user's bat, 28 Nov, whose thin wing fingers
	# are outline)
	if d.get("own_outline", false):
		return ImageTexture.create_from_image(img)
	var outline := Color(0.07, 0.04, 0.1, 1.0)
	var src: Image = img.duplicate()
	for y in h + 2:
		for x in w + 2:
			if src.get_pixel(x, y).a > 0.5:
				continue
			for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				var q: Vector2i = Vector2i(x, y) + o
				if q.x >= 0 and q.y >= 0 and q.x < w + 2 and q.y < h + 2 and src.get_pixel(q.x, q.y).a > 0.5:
					img.set_pixel(x, y, outline)
					break
	return ImageTexture.create_from_image(img)
