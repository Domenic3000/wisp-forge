extends RefCounted
## The dungeon wardens: each dungeon's boss, waiting in the hall before its sealed reliquary. (30 Nov: the user's
## Fallen Keepers, the keepers of the seal fallen to the Hush; kneeling until you come in, then rising.)
## A warden is chosen from the dungeon's own seed: one of the user's three builds (the Knight, the Sentinel, the
## Seer; keeper_art.gd) with moves from scripts/boss_ai.gd, in a crypt's colours (bone, shade, rot or ember) with an
## accent from the biome above, and named from parts.
## `make` returns a guardian-style definition (see Defs.BOSSES), with "warden": true. Beaten, it
## breaks the ward on the reliquary's door (main.gd `_warden_falls`).

const FIRST := ["Grave", "Gloom", "Crypt", "Bone", "Rot", "Hollow", "Dread", "Murk", "Pale", "Dusk", "Ash", "Mourn"]
## (30 Nov, the user's Fallen Keepers: the keepers of the seal, fallen; three builds)
const SECOND := {
	"knight": ["blade", "guard", "oath", "helm", "shield"],
	"sentinel": ["spear", "watch", "pike", "ward"],
	"seer": ["eye", "voice", "verse", "veil"],
}
const CRYPTS := ["bone", "shade", "rot", "ember"]
## the biome above: its accent colour and what the Seer casts
const BIOME := {
	"forest": ["#6ac84a", "venom"], "jungle": ["#3ad86a", "venom"], "marsh": ["#9a7a3a", "mudball"],
	"tundra": ["#8fe8ff", "ice"], "mountain": ["#c8b89a", "rock"], "savanna": ["#e8b03a", "sandball"],
	"desert": ["#f0c060", "sandball"], "grove": ["#c07aff", "spore"], "ashland": ["#ff7a2a", "efire"],
	"ocean": ["#3ac8e8", "surge"],
}

static func make(seed: int, biome: String, dungeon: String) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var builds := ["knight", "knight", "sentinel", "sentinel", "seer"]
	var build: String = builds[rng.randi_range(0, builds.size() - 1)]
	var crypt: String = CRYPTS[rng.randi_range(0, CRYPTS.size() - 1)]
	if biome == "ashland" and rng.randf() < 0.6:
		crypt = "ember"
	var bio: Array = BIOME.get(biome, ["#b0a0ff", "venom"])
	var accent: String = bio[0]
	var proj: String = bio[1]
	var name: String = FIRST[rng.randi_range(0, FIRST.size() - 1)] + SECOND[build][rng.randi_range(0, SECOND[build].size() - 1)]
	# ("plan" names the build; "keeper": drawn from the user's frames, keeper_art.gd, in its crypt and accent)
	var body := {"plan": build, "keeper": build, "crypt": crypt, "accent": accent}
	var minions := {"type": "skeleton", "n": 2, "max": 3}
	var d := {"name": name, "title": "Warden of the " + dungeon, "col": Color(accent).lightened(0.15), "warden": true,
		"hp": 380.0 + float(rng.randi_range(0, 4)) * 10.0, "dmg": 11.0,
		"loot": {Defs.CRYSTAL: 6, Defs.COPPER: 14, Defs.COAL: 10}}
	match build:
		"knight":
			# sword and shield: a shield-first rush, an overhead strike, the dead raised; enraged, a howl
			d.merge({"w": 14.0, "h": 30.0, "go": "walk", "speed": 1.05,
				"moves": {"charge": {"v": 3.8}, "slam": {}, "summon": minions}, "rage": {"roar": {}}})
		"sentinel":
			# a halberd: a lunging thrust, a leap and a landing slam, a thrown spectral spear
			d.merge({"w": 14.0, "h": 30.0, "go": "walk", "speed": 1.0, "mouth": [10.0, 24.0],
				"moves": {"lunge": {"v": 4.2}, "slam": {"far": true}, "spit": {"proj": "arrow", "n": 1, "spread": 0.0}, "summon": minions},
				"rage": {"spit2": {"proj": "arrow", "n": 3, "spread": 0.12}}})
		"seer":
			# a broken staff: a volley of the biome's shots, shards called down, a veil of spirit fog
			d.merge({"w": 14.0, "h": 30.0, "go": "walk", "speed": 0.7, "mouth": [12.0, 36.0],
				"moves": {"spit": {"proj": proj, "n": 3, "spread": 0.2}, "rain": {"proj": proj, "n": 4},
					"cloud": {"r": 16.0, "t": 240, "col": Color(accent)}, "summon": minions},
				"rage": {"cloud2": {"r": 20.0, "t": 260, "col": Color(accent)}}})
	d["body"] = body
	return d
