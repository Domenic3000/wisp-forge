extends RefCounted
## Drawn foliage (29 Nov; user: "can we do some foliage for the first areas too maybe we can do them in batches with
## animations", then "Both" to real cells that sway plus a few animated sprite plants, starting with the starting areas
## and working deeper). Each plant here is pixel art: gen.comp grows it as background cells of FOLIAGE (Defs), each
## cell keeping its colour (an index into the shared palette) and its height above its plant's foot, so render.comp
## draws it in the art's own colours and sways it in the wind. docs/generation.md "Drawn foliage" has the rest.
##
## A plant: "set" (which ground it grows in, `SETS`), "weight" (how often among its set), "rows" (top to bottom, the
## bottom row stands on the ground; "." is empty) and "pal" (each letter's colour). Every colour of every plant goes
## into one palette of at most 63 (index 0 is empty), shared by all the batches.

## flora type (Defs.BIOMES "flora") -> the set its undergrowth is drawn from, and how thickly it grows (the share of
## 6-cell slots along the ground that hold a plant)
const SETS := {
	1: {"set": "forest", "dens": 0.55},
	7: {"set": "jungle", "dens": 0.75},
	9: {"set": "grove", "dens": 0.6},
}

## Batch 1 (29 Nov): the user's "forest_foliage_batch_1" (art/references/foliage; art/work/foliage/build_batch1.py
## writes these). A still plant: "still" holds it still (no sway), "wood" makes it FOLIWOOD (a stump, a log: wood when
## dug or burnt). An animated plant: "frames" (four, the same size), "anim" how it plays (render.comp `folAnimPx`:
## "day" opens with the daylight, "brush" lets its seeds go as the mage comes by and holds the spent head, "loop"
## pulses), "ticks" a frame for "loop", "root" its root's column; it grows as FOLIANIM cells over every pixel any
## frame uses, each cell keeping where in the picture it is, and draws the frame of the moment.
const PLANTS := [
	{"id": "grass_01", "set": "forest", "weight": 4, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653"}, "rows": [
		"..c..",
		"b.d.c",
		".bcb.",
	]},
	{"id": "grass_02", "set": "forest", "weight": 4, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653"}, "rows": [
		".....d.",
		"..c..c.",
		"b.d.dc.",
		".bdccb.",
		"..bcb..",
	]},
	{"id": "grass_03", "set": "forest", "weight": 3, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653"}, "rows": [
		"....d....",
		".c..c..d.",
		".d..cd.c.",
		"..c.cc.c.",
		"b.cdccdc.",
		".bbcccb..",
		"...bcb...",
	]},
	{"id": "grass_04", "set": "forest", "weight": 3, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653"}, "rows": [
		"......dd",
		"...dccc.",
		".d.cc.cd",
		".cdccdc.",
		"bbcccb..",
		"..bcb...",
	]},
	{"id": "fern_01", "set": "forest", "weight": 2, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653"}, "rows": [
		"..dd..dd.",
		".dcb.dc.d",
		"dc.cdc.cb",
		"b..dcd..b",
		"..bcdcb..",
		"...bcb...",
		"....b....",
	]},
	{"id": "fern_02", "set": "forest", "weight": 2, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653"}, "rows": [
		"......dd.",
		"....dcd..",
		"..ddc....",
		".dc.c.d..",
		".c.dcdd..",
		"bbcbcbccb",
		"....b....",
	]},
	{"id": "bush_small", "set": "forest", "weight": 2, "pal": {"a": "#1e2b22", "b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "e": "#b5cd78"}, "rows": [
		"...ccc...",
		".bcdddcb.",
		"bcdeeddcb",
		"bccddcccb",
		".bbcccb..",
		"...bab...",
	]},
	{"id": "bush_medium", "set": "forest", "weight": 1.5, "pal": {"a": "#1e2b22", "b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "e": "#b5cd78"}, "rows": [
		"....bcc......",
		"..bcdddc.....",
		".bcdeeddcb...",
		"bcddddcccccb.",
		"bccddccddddcb",
		"bbccccdeeddcb",
		".bbccccddccb.",
		"...bbcccb....",
		".....bab.....",
	]},
	{"id": "bush_large", "set": "forest", "weight": 0.8, "pal": {"a": "#1e2b22", "b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "e": "#b5cd78"}, "rows": [
		"......bcc........",
		"....bcdddc.......",
		"..bcddeeddc.bcc..",
		".bcdeeddddcbcddc.",
		"bcddddcccccdeedcb",
		"bccddcccdddddddcb",
		"bbcccccdeedddcccb",
		".bbcccddddcccccb.",
		"..bbcccccccccb...",
		"....bbbcccbbb....",
		".......bab.......",
	]},
	{"id": "wildflower_white", "set": "forest", "weight": 1, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "i": "#d2ad79", "j": "#f3e8ca"}, "rows": [
		".j.",
		"jij",
		".c.",
		"dcb",
		".b.",
	]},
	{"id": "wildflower_blue", "set": "forest", "weight": 1, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "j": "#f3e8ca", "m": "#699ed0"}, "rows": [
		"..m..",
		".mjm.",
		"..m..",
		"d.c.d",
		".ccb.",
		"..b..",
	]},
	{"id": "wildflower_coral", "set": "forest", "weight": 1, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "j": "#f3e8ca", "k": "#b94d55", "l": "#ee8b80"}, "rows": [
		".lkl.",
		"kljlk",
		".klk.",
		"..c..",
		".dcb.",
		"..cd.",
		"..b..",
	]},
	{"id": "wildflower_purple", "set": "forest", "weight": 1, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "j": "#f3e8ca", "n": "#73558e", "o": "#b296cd"}, "rows": [
		".oo.",
		"nojn",
		".nn.",
		"..c.",
		"dccd",
		"..b.",
	]},
	{"id": "mushroom_01", "set": "forest", "weight": 0.8, "still": true, "pal": {"i": "#d2ad79", "j": "#f3e8ca", "k": "#b94d55", "l": "#ee8b80"}, "rows": [
		".ll.",
		"kljl",
		"..j.",
		".ij.",
	]},
	{"id": "mushroom_02", "set": "forest", "weight": 0.8, "still": true, "pal": {"h": "#a67b50", "i": "#d2ad79", "j": "#f3e8ca"}, "rows": [
		".ii.",
		"hihi",
		".jj.",
		"..i.",
	]},
	{"id": "stump", "set": "forest", "weight": 0.4, "still": true, "wood": true, "pal": {"f": "#493b2d", "g": "#75543b", "h": "#a67b50", "i": "#d2ad79"}, "rows": [
		"..hhhh...",
		".hiiiih..",
		"hiihhiihf",
		".fghhgf..",
		".fgfhgf..",
		".fgfhgf..",
		"fg.fgf.gf",
	]},
	{"id": "fallen_log", "set": "forest", "weight": 0.3, "still": true, "wood": true, "pal": {"b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "f": "#493b2d", "g": "#75543b", "h": "#a67b50", "i": "#d2ad79"}, "rows": [
		"...bcdd........",
		"..bccdhhhhhhh..",
		".fghbccggghiih.",
		"fghhggghgghihih",
		"fggfggggfghiiih",
		".ffgggfggg.hhh.",
		"...ffggggff....",
	]},
	{"id": "daybloom", "set": "forest", "weight": 0.7, "anim": "day", "ticks": 15, "root": 4, "pal": {"a": "#1e2b22", "b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "j": "#f3e8ca", "k": "#b94d55", "l": "#ee8b80"}, "frames": [
		[
			"....a....",
			"...ala...",
			"...kll...",
			"...klk...",
			"...bcb...",
			"....c....",
			".acbcdca.",
			"..acbca..",
			"...aba...",
		],
		[
			"....a....",
			"...ala...",
			"..allla..",
			"..aklka..",
			"...bcb...",
			"....c....",
			".acbcdca.",
			"..acbca..",
			"...aba...",
		],
		[
			"...ala...",
			"..allla..",
			".alljlla.",
			"..kljlk..",
			"...bcb...",
			"....c....",
			".acbcdca.",
			"..acbca..",
			"...aba...",
		],
		[
			".........",
			".al...la.",
			".lljjjll.",
			"..lljll..",
			"...klk...",
			"....c....",
			".acbcdca.",
			"..acbca..",
			"...aba...",
		],
	]},
	{"id": "dandelion", "set": "forest", "weight": 0.7, "anim": "brush", "ticks": 30, "root": 6, "pal": {"a": "#1e2b22", "b": "#31543a", "c": "#4f7a44", "d": "#7fa653", "f": "#493b2d", "h": "#a67b50", "i": "#d2ad79", "j": "#f3e8ca"}, "frames": [
		[
			".....iii.....",
			"....ijjji....",
			"...ijjjjji...",
			"...jjijijj...",
			"...ijjijji...",
			"....ijiji....",
			".....ihi.....",
			"......c......",
			"......c......",
			"..b...c...b..",
			".abcbcbcdcba.",
			"...acdbdca...",
			".....aba.....",
		],
		[
			".....ii......",
			"....ijjj..jj.",
			"...ijjji..i..",
			"...jjji......",
			"...ijjii.....",
			"....ijih..jj.",
			".....ihi...i.",
			"......c......",
			"......c......",
			"..b...c...b..",
			".abcbcbcdcba.",
			"...acdbdca...",
			".....aba.....",
		],
		[
			".......jj....",
			".......i...jj",
			"....ij.....i.",
			"...ijji......",
			"...ijihi.....",
			"....ihi...jj.",
			"......h....i.",
			"......c......",
			"......c......",
			"..b...c...b..",
			".abcbcbcdcba.",
			"...acdbdca...",
			".....aba.....",
		],
		[
			".............",
			".............",
			".............",
			".............",
			".....ihi.....",
			".....hfi.....",
			"......h......",
			"......c......",
			"......c......",
			"..b...c...b..",
			".abcbcbcdcba.",
			"...acdbdca...",
			".....aba.....",
		],
	]},
	{"id": "glow_bellflower", "set": "forest", "weight": 0.6, "anim": "loop", "ticks": 24, "root": 4, "pal": {"a": "#1e2b22", "b": "#31543a", "c": "#4f7a44", "j": "#f3e8ca", "m": "#699ed0", "n": "#73558e", "o": "#b296cd"}, "frames": [
		[
			".........",
			"...bcc...",
			"..bc.bc..",
			"..c...n..",
			"..c..nmn.",
			"..c..mom.",
			"..c.nmmmn",
			"..c.nomon",
			".bccb.j..",
			"..acbca..",
			"...aba...",
		],
		[
			".........",
			"...bcc...",
			"..bc.bc..",
			"..c...n..",
			"..c..non.",
			"..c..mjm.",
			"..c.nommn",
			"..c.nooon",
			".bccb.j..",
			"..acbca..",
			"...aba...",
		],
		[
			".........",
			"...bcc...",
			"..bc.bc..",
			"..c...n..",
			"..c..non.",
			"..c..mjm.",
			"..c.njmjn",
			"..c.nooon",
			".bccb.j..",
			"..acbca..",
			"...aba...",
		],
		[
			".........",
			"...bcc...",
			"..bc.bc..",
			"..c...n..",
			"..c..nmn.",
			"..c..mom.",
			"..c.nmmjn",
			"..c.nooon",
			".bccb.j..",
			"..acbca..",
			"...aba...",
		],
	]},
	# Batch 2 (29 Nov): the user's "thornvine_mirecap_foliage" (art/references/foliage/thornvine_mirecap;
	# art/work/foliage/build_batch2.py writes these): Thornvine Jungle's and Mirecap Grove's undergrowth. New here:
	# the "near" (closes as the mage comes close, opens again after), "rain" (opens while it rains) and "night"
	# (opens at night) triggers, and "glow": the colours of the plant that shine in the dark
	{"id": "jungle_grass_short", "set": "jungle", "weight": 4, "pal": {"q": "#28654b", "r": "#40986a", "s": "#71c78b"}, "rows": [
		"r..r.",
		"sr.sr",
		".rsqr",
		"..qq.",
	]},
	{"id": "jungle_grass_tall", "set": "jungle", "weight": 4, "pal": {"q": "#28654b", "r": "#40986a", "s": "#71c78b"}, "rows": [
		"....r...",
		"..r.rs..",
		".rs.qr..",
		".qr.qr.r",
		"..qrrssq",
		"...qqrq.",
		"....qq..",
	]},
	{"id": "jungle_grass_droop", "set": "jungle", "weight": 3, "pal": {"q": "#28654b", "r": "#40986a", "s": "#71c78b"}, "rows": [
		".......rs..",
		"......rsqr.",
		"..rsr.qr.q.",
		".rsqq.qr...",
		"rs..qr.qrr.",
		"q...qqrs.sr",
		".....qqr..q",
		".....qq....",
	]},
	{"id": "elephant_ear", "set": "jungle", "weight": 2, "pal": {"q": "#28654b", "r": "#40986a", "s": "#71c78b"}, "rows": [
		".......rr.rr.",
		"......rssrqsr",
		"......rssssqr",
		".qq.qq.rssqqr",
		"qrrqrqr.rqqr.",
		"qrsrrqr..q...",
		".qrrqqr..q...",
		"..rqqr..q....",
		"...qq...q....",
		"....q...q....",
		".....qsq.....",
		"......qq.....",
	]},
	{"id": "jungle_fern", "set": "jungle", "weight": 2, "pal": {"q": "#28654b", "r": "#40986a", "s": "#71c78b"}, "rows": [
		".......rr..",
		".....rr.qs.",
		"...r..ss..q",
		"...r.q..r..",
		"....ss..r..",
		"....q.r....",
		".rrq..r....",
		"...ss......",
		"...q.r.qqs.",
		"rrq..rqs..r",
		"..ss.s..r.r",
		"r.q.rr..r..",
		".rrsqr.....",
		"..qq.......",
	]},
	{"id": "thorn_bramble", "set": "jungle", "weight": 1.5, "pal": {"f": "#493b2d", "g": "#75543b", "h": "#a67b50", "i": "#d2ad79", "q": "#28654b", "r": "#40986a", "s": "#71c78b"}, "rows": [
		"..i.........",
		"...g.fi..g.i",
		".i.hfgff..g.",
		"..g.fhgfi.g.",
		"..srf.gf.hg.",
		".gq.f.rsg..g",
		"g....qq.....",
	]},
	{"id": "creeping_vine", "set": "jungle", "weight": 2, "pal": {"q": "#28654b", "r": "#40986a", "s": "#71c78b"}, "rows": [
		".rs...sr...rs.",
		".qq...qq...qq.",
		"..qr.qq.qrsq..",
		"qqq.qq.qq..qqq",
	]},
	{"id": "fireblossom", "set": "jungle", "weight": 1, "pal": {"j": "#f3e8ca", "q": "#28654b", "r": "#40986a", "t": "#8f352f", "u": "#df4f2c", "v": "#ff9b40"}, "rows": [
		".u.u.",
		"uvjvu",
		".uvu.",
		"..t..",
		"..q..",
		".rq..",
		"..qr.",
		"..q..",
	]},
	{"id": "violet_orchid", "set": "jungle", "weight": 1, "pal": {"j": "#f3e8ca", "n": "#73558e", "o": "#b296cd", "q": "#28654b", "r": "#40986a", "w": "#d8c0ed"}, "rows": [
		".o.o.",
		"owjwo",
		".ono.",
		"..o..",
		"..q..",
		"..q..",
		".rq..",
		"..qr.",
		"..q..",
	]},
	{"id": "pitcher_plant", "set": "jungle", "weight": 1, "still": true, "pal": {"a": "#1e2b22", "k": "#b94d55", "q": "#28654b", "r": "#40986a", "s": "#71c78b"}, "rows": [
		"...ksk",
		"...kar",
		"ksk.qq",
		"kar.q.",
		"qrr.q.",
		".rq.q.",
		".qq.q.",
		"..qqq.",
	]},
	{"id": "buttress_root", "set": "jungle", "weight": 0.5, "still": true, "wood": true, "pal": {"f": "#493b2d", "g": "#75543b", "h": "#a67b50", "i": "#d2ad79"}, "rows": [
		"......hgf...",
		"....ghihf...",
		"...gghghf...",
		"..ghh.ghff..",
		".fhgf..ghff.",
		"fhfffff.ghgf",
	]},
	{"id": "vine_stump", "set": "jungle", "weight": 0.5, "still": true, "wood": true, "pal": {"f": "#493b2d", "g": "#75543b", "h": "#a67b50", "i": "#d2ad79", "q": "#28654b", "r": "#40986a", "s": "#71c78b"}, "rows": [
		"...hhhh...",
		"..hiirsr..",
		"..hggqqq..",
		"..fgffgq..",
		"..fhgqsf..",
		"..srqfgf..",
		"..qqqfgf..",
		".qqqgfgqff",
	]},
	{"id": "purple_moss_small", "set": "grove", "weight": 4, "pal": {"y": "#523657", "z": "#85507d", "A": "#b77fa2"}, "rows": [
		".A.A.",
		"AzAzA",
		"yzyzy",
	]},
	{"id": "purple_moss_tall", "set": "grove", "weight": 4, "pal": {"n": "#73558e", "y": "#523657", "z": "#85507d", "A": "#b77fa2"}, "rows": [
		"..A.A..",
		".AzAzA.",
		"AznzAzA",
		"yzyzyzy",
	]},
	{"id": "moss_mound", "set": "grove", "weight": 3, "pal": {"y": "#523657", "z": "#85507d", "A": "#b77fa2", "B": "#d9c4df"}, "rows": [
		"..AAA....",
		".AzzBAz..",
		"AzzzzzzA.",
		"yzzyzyzzA",
		"y.yy.yy.y",
	]},
	{"id": "veil_fern", "set": "grove", "weight": 2, "pal": {"n": "#73558e", "o": "#b296cd", "x": "#35273f", "B": "#d9c4df"}, "rows": [
		".....BB..",
		"..BBoo.B.",
		".Bo.oBo.B",
		"B.o.BoB.B",
		"..oBon.o.",
		".B.ono...",
		"...on....",
		"...xn....",
	]},
	{"id": "spore_stalks", "set": "grove", "weight": 2, "pal": {"n": "#73558e", "o": "#b296cd", "y": "#523657", "z": "#85507d", "B": "#d9c4df"}, "rows": [
		"..B..",
		".BzB.",
		"..n..",
		"B.n..",
		"z.n.B",
		"o.n.z",
		".onn.",
		"..n..",
		".yny.",
		"..y..",
	]},
	{"id": "teal_tendrils", "set": "grove", "weight": 1, "glow": ["#3b9b91", "#83e6cb"], "pal": {"C": "#205350", "D": "#3b9b91", "E": "#83e6cb"}, "rows": [
		"....EE.",
		".EE...D",
		"E...ED.",
		".ED.D..",
		"..DCD..",
		"...C...",
	]},
	{"id": "red_mushrooms", "set": "grove", "weight": 2, "still": true, "pal": {"i": "#d2ad79", "j": "#f3e8ca", "k": "#b94d55", "l": "#ee8b80"}, "rows": [
		".l....",
		"lkk.l.",
		".j.lkk",
		"lkk.j.",
		".jiji.",
	]},
	{"id": "cream_mushrooms", "set": "grove", "weight": 1.5, "still": true, "pal": {"i": "#d2ad79", "j": "#f3e8ca", "o": "#b296cd", "B": "#d9c4df"}, "rows": [
		"..jjj...",
		".jBBBj..",
		".ioooi..",
		"...j....",
		"...j.jj.",
		"...jjBBB",
		"...jiooi",
		"...j..j.",
		"..ijiij.",
	]},
	{"id": "inkcap", "set": "grove", "weight": 1, "still": true, "pal": {"i": "#d2ad79", "j": "#f3e8ca", "x": "#35273f", "y": "#523657", "z": "#85507d"}, "rows": [
		".y..",
		".yz.",
		"xyzx",
		"xyzx",
		"x.xx",
		".j..",
		".i..",
	]},
	{"id": "puffballs", "set": "grove", "weight": 1.5, "still": true, "pal": {"i": "#d2ad79", "j": "#f3e8ca", "B": "#d9c4df"}, "rows": [
		".jj...",
		"jBi.jj",
		"iBijBi",
		".i.ii.",
	]},
	{"id": "rotten_stub", "set": "grove", "weight": 0.5, "still": true, "wood": true, "pal": {"f": "#493b2d", "g": "#75543b", "h": "#a67b50", "i": "#d2ad79", "j": "#f3e8ca", "o": "#b296cd"}, "rows": [
		"..hhi....",
		".hjihh...",
		".fghgf...",
		".fghgjjj.",
		"jjfgjiooi",
		"iofggf...",
		".fffgf...",
	]},
	{"id": "moss_log", "set": "grove", "weight": 0.5, "still": true, "wood": true, "pal": {"f": "#493b2d", "g": "#75543b", "h": "#a67b50", "i": "#d2ad79", "j": "#f3e8ca", "y": "#523657", "z": "#85507d", "A": "#b77fa2"}, "rows": [
		"....AAA.........",
		"..AzAzzzAA......",
		".zzzyyzyzzyhhh..",
		"gyyygggzffgijjig",
		"gggggffgggghjgfg",
		".fffffffffffff..",
	]},
	{"id": "snapjaw", "set": "jungle", "weight": 0.6, "anim": "near", "ticks": 24, "root": 7, "pal": {"j": "#f3e8ca", "k": "#b94d55", "q": "#28654b", "r": "#40986a", "s": "#71c78b"}, "frames": [
		[
			".........rq.....",
			".....r..qssssq..",
			".....qqsskkkkjq.",
			"....qsskkkjqqj..",
			"...qskjk..j.....",
			"...sqkj.........",
			"...qkkk......j..",
			"...qqkkj...jkj..",
			"...qqqqjkkkjqqq.",
			"....qrrqqqqqrr..",
			".....qqrrrrrq...",
			"...rsrq.........",
			".....qr...rsr...",
			".....qqr.r......",
			".....rqqr.......",
			"......qqq.......",
		],
		[
			"................",
			".........rq.....",
			".....r..qssssq..",
			".....qqsskkkkjq.",
			"....qsskkkjqqj..",
			"...qskjk..j.....",
			"...qkkj......j..",
			"...qqkkj...jkj..",
			"...qqqqjkkkjqqq.",
			"....qrrqqqqqrr..",
			".....qqrrrrrq...",
			"...rsrq.........",
			".....qr...rsr...",
			".....qqr.r......",
			".....rqqr.......",
			"......qqq.......",
		],
		[
			"................",
			"................",
			"..........q.....",
			".....qqqsssqqq..",
			"....qsssqqqssq..",
			"...qsqkkkkkkkkq.",
			"...qqkj...j..j..",
			"...qqkkj...jkk..",
			"...qqqqkkkkkqqq.",
			"....qrrqqqqqrr..",
			".....qqrrrrrq...",
			"...rsrq.........",
			".....qr...rsr...",
			".....qqr.r......",
			".....rqqr.......",
			"......qqq.......",
		],
		[
			"................",
			"................",
			"................",
			".......qrqqq....",
			"....qsssssssq...",
			"....rrrrrrrrrrq.",
			"...qkkkrrrkrkkq.",
			"....qqkkkkkkrrq.",
			"...qqqrqkqrrqq..",
			"....qqqrrrqqq...",
			".....qqq........",
			"...rsrq.........",
			".....qr...rsr...",
			".....qqr.r......",
			".....rqqr.......",
			"......qqq.......",
		],
	]},
	{"id": "shyleaf", "set": "jungle", "weight": 0.7, "anim": "near", "ticks": 24, "root": 7, "pal": {"q": "#28654b", "r": "#40986a", "s": "#71c78b"}, "frames": [
		[
			"................",
			"................",
			"...s..s...s.....",
			".q.r..rrqrr.....",
			"..s..s..r....s..",
			"srr.rsrrqrrsr...",
			"...s..s.s...rqq.",
			".srrqrsrqrs.s.s.",
			"....r...r..rrr..",
			".....s..s.s..s..",
			"...srrq.qqrrr...",
			"......qq.q......",
			"......qqqq......",
			".......qq.......",
		],
		[
			"................",
			"................",
			"................",
			"................",
			"...s...qs.......",
			"...rs.srq.s.....",
			"..s.rss.rsrqss..",
			"..rs.rrr.rs.r.s.",
			"....r..srrr.srr.",
			"..srr.r.s..r....",
			".....sr.q.s.rs..",
			"......rqrq.r....",
			"......qqqq.s....",
			".......qq.......",
		],
		[
			"................",
			"................",
			"................",
			"................",
			"................",
			"................",
			"................",
			"........s.......",
			"...r.ssq.sqss...",
			"..sss.qrsrsr.rs.",
			"...rrr..q..qs...",
			".....srqrqs..s..",
			"...srrqqqq.rr...",
			".......qq.......",
		],
		[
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
			"....rs.....rs...",
			"...sq.r..rsrsrs.",
			"..q..sqqqqs..q..",
			".......qq.......",
		],
	]},
	{"id": "rainlily", "set": "jungle", "weight": 0.7, "anim": "rain", "ticks": 24, "root": 5, "pal": {"i": "#d2ad79", "j": "#f3e8ca", "m": "#699ed0", "o": "#b296cd", "q": "#28654b", "r": "#40986a", "s": "#71c78b", "w": "#d8c0ed"}, "frames": [
		[
			"...........",
			".....o.....",
			"....wjw....",
			"....mwm....",
			"....mwm....",
			".....m.....",
			".....q.....",
			".....q.....",
			"..s..q..s..",
			"..r..q..r..",
			"...r.q.r...",
			"....rqr....",
			".....q.....",
		],
		[
			"...........",
			"....o.o....",
			"....wjw....",
			"...wjmjw...",
			"...mmwmm...",
			"....mmm....",
			".....q.....",
			".....q.....",
			"..s..q..s..",
			"..r..q..r..",
			"...r.q.r...",
			"....rqr....",
			".....q.....",
		],
		[
			"...........",
			"...........",
			"..w..w..w..",
			"..jw.w.wj..",
			"...jwwwj...",
			"...mmjmm...",
			"....mmm....",
			".....q.....",
			"..s..q..s..",
			"..r..q..r..",
			"...r.q.r...",
			"....rqr....",
			".....q.....",
		],
		[
			"...........",
			".....j.....",
			".jj.jjj.jj.",
			".wjjjjjjjw.",
			"..wwjijjw..",
			"..jjmjmjj..",
			".mmmjjjmmm.",
			".....m.....",
			"..s..q..s..",
			"..r..q..r..",
			"...r.q.r...",
			"....rqr....",
			".....q.....",
		],
	]},
	{"id": "spore_puff", "set": "grove", "weight": 0.6, "anim": "brush", "ticks": 30, "root": 8, "pal": {"j": "#f3e8ca", "o": "#b296cd", "y": "#523657", "B": "#d9c4df"}, "frames": [
		[
			"................",
			"................",
			"................",
			"................",
			"................",
			"................",
			"................",
			"......BBBBB.....",
			"....BjjjoBBB....",
			"...BjjjBBBBoB...",
			"...BjjojjoBBo...",
			"...BBjjBBBBoo...",
			"....BBBBBBoo....",
			".....BBBooo.....",
			".......BBB......",
			".......yBy......",
		],
		[
			"................",
			"................",
			"................",
			"................",
			"......BBBB......",
			"....BjjjoBBB....",
			"...BjjjBBBBBB...",
			"..BjjjBoBBBBoB..",
			"..BjjBjjjBBBBo..",
			"..BBjjjBBoBBBo..",
			"..BjjjBBBBBBoo..",
			"...BBBoBBBBoo...",
			"....BBBBBBoo....",
			".....BBBooo.....",
			".......BBB......",
			".......yBy......",
		],
		[
			"................",
			".......jj.......",
			".......j........",
			"...BB......BB...",
			"...B........B...",
			"......jj........",
			".oo...........o.",
			".........BB...o.",
			"................",
			"...B........B...",
			"...oByyyyyyBo...",
			"...BjjyyyyBBB...",
			"....BjjBBBBB....",
			".....oooooo.....",
			".......BBB......",
			".......yBy......",
		],
		[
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
			"................",
			"...BooyyyyooB...",
			"...BjyyyyyyBB...",
			"....ojjBBBoo....",
			".......yBy......",
		],
	]},
	{"id": "lantern_cap", "set": "grove", "weight": 0.7, "anim": "loop", "ticks": 24, "root": 6, "glow": ["#3b9b91", "#83e6cb", "#f3e8ca"], "pal": {"j": "#f3e8ca", "o": "#b296cd", "x": "#35273f", "y": "#523657", "z": "#85507d", "A": "#b77fa2", "B": "#d9c4df", "C": "#205350", "D": "#3b9b91", "E": "#83e6cb"}, "frames": [
		[
			".....yyy....",
			"...zAAAzz...",
			"..zAAAzAxz..",
			".zAAzzzzzxx.",
			"yzAzAzAzAzxx",
			".CCCCCCCCCC.",
			"..CCCCCCCC..",
			"....CCCC....",
			".....oo.....",
			".....BB.....",
			".....oB.....",
			"....oooo....",
			"....yyByy...",
		],
		[
			".....yyy....",
			"...zAAAzz...",
			"..zAAAzAxz..",
			".zAAzzzzzxx.",
			"yzAzAzAzAzxx",
			".CDDCEECDDC.",
			"..CDDCEDDC..",
			"....CDDD....",
			".....oo.....",
			".....BB.....",
			".....oB.....",
			"....oooo....",
			"....yyByy...",
		],
		[
			".....yyy....",
			"...zAAAzz...",
			"..zAAAzAxz..",
			".zAAzzzzzxx.",
			"yzAzAzAzAzxx",
			".CEjCEjCjEC.",
			"..CEECjEEC..",
			"....CEEE....",
			".....oo.....",
			".....BB.....",
			".....oB.....",
			"....oooo....",
			"....yyByy...",
		],
		[
			".....yyy....",
			"...zAAAzz...",
			"..zAAAzAxz..",
			".zAAzzzzzxx.",
			"yzAzAzAzAzxx",
			".CCDCDDCDCC.",
			"..CCDCDDCC..",
			"....CDDC....",
			".....oo.....",
			".....BB.....",
			".....oB.....",
			"....oooo....",
			"....yyByy...",
		],
	]},
	{"id": "moonbloom", "set": "grove", "weight": 0.7, "anim": "night", "ticks": 24, "root": 6, "glow": ["#d9c4df", "#f3e8ca", "#b5cd78"], "pal": {"e": "#b5cd78", "i": "#d2ad79", "j": "#f3e8ca", "n": "#73558e", "o": "#b296cd", "B": "#d9c4df", "C": "#205350", "D": "#3b9b91", "E": "#83e6cb"}, "frames": [
		[
			".............",
			"......B......",
			".....jjB.....",
			".....jjo.....",
			".....ooo.....",
			".....ooo.....",
			"......D......",
			"......D......",
			"......D......",
			"......D..D...",
			"...ED.D.DC...",
			"....EDD.C....",
			".....DDC.....",
			".....CDC.....",
		],
		[
			".............",
			"....BB.BB....",
			"....jjojj....",
			"....BjBjB....",
			".....ooo.....",
			".....ooo.....",
			"......D......",
			"......D......",
			"......D......",
			"......D..D...",
			"...ED.D.DC...",
			"....EDD.C....",
			".....DDC.....",
			".....CDC.....",
		],
		[
			".............",
			"...BB...BB...",
			"..BjjB.BjjB..",
			"..BjjeeejjB..",
			"...BojjjoB...",
			"....oBBBo....",
			".....oBo.....",
			"......D......",
			"......D......",
			"......D..D...",
			"...ED.D.DC...",
			"....EDD.C....",
			".....DDC.....",
			".....CDC.....",
		],
		[
			"......B......",
			".....BjB.....",
			".....jjB.....",
			".BjB.ooo.BjB.",
			".BjjBjioBjjB.",
			"..BBBoooBBB..",
			"...BjBnBjB...",
			"...BjBDBjB...",
			"....o.D.o....",
			"......D..D...",
			"...ED.D.DC...",
			"....EDD.C....",
			".....DDC.....",
			".....CDC.....",
		],
	]},
]

## the shared palette: [Color] by index (0 empty), and each plant's pixels as palette indices
static func palette() -> Array:
	var pal := [Color(0, 0, 0)]
	var seen := {}
	for p in PLANTS:
		for ch in p["pal"]:
			var hx: String = String(p["pal"][ch]).to_lower()
			if not seen.has(hx):
				seen[hx] = pal.size()
				pal.append(Color.html(hx))
	return pal

static func _index_of(hx: String, pal: Array) -> int:
	var c := Color.html(hx)
	for k in range(1, pal.size()):
		if (pal[k] as Color).is_equal_approx(c):
			return k
	return 0

## how each animated plant plays (FOL_FLAG bits 3-5; render.comp / inc/foliage.comp `folAnimPx`)
const ANIM_KINDS := {"day": 0, "brush": 1, "loop": 2, "near": 3, "rain": 4, "night": 5}

## GLSL for every shader (Defs.glsl_prefix): FOL_PAL (64 colours), FOL_N plants with FOL_DIM (w | h << 8 | the first
## pixel's place in FOL_PX << 16), FOL_FLAG (1 still, 2 wood, 4 animated, its play << 3 (ANIM_KINDS), its root's
## column << 8, ticks a frame << 16), FOL_ANIM (the animated plants, by their number in a FOLIANIM cell), FOL_PX (four
## palette indices a word, row by row from the top; an animated plant's four frames then their union, with any loose
## piece bridged to the rest by unseen cells (`_rooted`), so every pixel has a cell and none hangs loose), the glow (batch 2): FOL_GLOW_S (the colours that shine on still plants, a bit per palette index: .x 0-31,
## .y 32-63) and FOL_GLOW_A (each animated plant's), and the sets:
## FOL_SET_N, FOL_SET_FT (the flora type), FOL_SET_DENS, FOL_SET_A / FOL_SET_B (its plants: from, to in FOL_ITEM),
## FOL_ITEM (plant | its cumulative weight in 1/255ths << 8)
static func glsl() -> String:
	var pal := palette()
	var s := ""
	var pc := []
	for k in 64:
		var c: Color = pal[k] if k < pal.size() else Color(0, 0, 0)
		pc.append("vec3(%.4f, %.4f, %.4f)" % [c.r, c.g, c.b])
	s += "const vec3 FOL_PAL[64] = vec3[64](%s);\n" % ", ".join(pc)
	var dims := []
	var flags := []
	var anims := []
	var px := []
	var glow_s := [0, 0]
	var glow_a := []
	for pi in PLANTS.size():
		var p: Dictionary = PLANTS[pi]
		var frames: Array = p["frames"] if p.has("frames") else [p["rows"]]
		var h: int = (frames[0] as Array).size()
		var w := String(frames[0][0]).length()
		dims.append(str(w | (h << 8) | (px.size() << 16)) + "u")
		var fl := (1 if p.get("still", false) else 0) | (2 if p.get("wood", false) else 0)
		if p.has("frames"):
			fl |= 4 | (int(ANIM_KINDS[String(p["anim"])]) << 3) | (int(p.get("root", w / 2)) << 8) | (int(p.get("ticks", 24)) << 16)
			anims.append(str(pi))
			glow_a.append(_glow_mask(p, pal))
		elif p.has("glow"):
			var gm := _glow_mask(p, pal)
			glow_s[0] |= gm[0]
			glow_s[1] |= gm[1]
		flags.append(str(fl) + "u")
		# every frame, row by row from the top; an animated plant's fifth is where any frame has a pixel (its cells)
		var union := []
		union.resize(w * h)
		union.fill(0)
		for fr in frames:
			for y in h:
				var r: String = fr[y]
				for x in w:
					var ch := r.substr(x, 1)
					var v := 0 if ch == "." or not p["pal"].has(ch) else _index_of(String(p["pal"][ch]), pal)
					px.append(v)
					if v != 0:
						union[y * w + x] = v
		if p.has("frames"):
			px.append_array(_rooted(union, w, h, int(p.get("root", w / 2))))
	var words := []
	for i in range(0, px.size(), 4):
		var v := 0
		for j in 4:
			if i + j < px.size():
				v |= int(px[i + j]) << (8 * j)
		words.append(str(v) + "u")
	if words.is_empty():
		words.append("0u")
	s += "#define FOL_N %d\n" % PLANTS.size()
	s += "const uint FOL_DIM[%d] = uint[%d](%s);\n" % [maxi(dims.size(), 1), maxi(dims.size(), 1), ", ".join(dims) if not dims.is_empty() else "0u"]
	s += "const uint FOL_FLAG[%d] = uint[%d](%s);\n" % [maxi(flags.size(), 1), maxi(flags.size(), 1), ", ".join(flags) if not flags.is_empty() else "0u"]
	s += "#define FOL_ANIM_N %d\n" % anims.size()
	s += "const int FOL_ANIM[%d] = int[%d](%s);\n" % [maxi(anims.size(), 1), maxi(anims.size(), 1), ", ".join(anims) if not anims.is_empty() else "0"]
	s += "const uint FOL_PX[%d] = uint[%d](%s);\n" % [words.size(), words.size(), ", ".join(words)]
	s += "const uvec2 FOL_GLOW_S = uvec2(%du, %du);\n" % [glow_s[0], glow_s[1]]
	var ga := []
	for gm in glow_a:
		ga.append("uvec2(%du, %du)" % [gm[0], gm[1]])
	if ga.is_empty():
		ga.append("uvec2(0u, 0u)")
	s += "const uvec2 FOL_GLOW_A[%d] = uvec2[%d](%s);\n" % [ga.size(), ga.size(), ", ".join(ga)]
	var fts := []
	var dens := []
	var a := []
	var b := []
	var items := []
	for ft in SETS:
		var st: Dictionary = SETS[ft]
		var mine := []
		var total := 0.0
		for i in PLANTS.size():
			if String(PLANTS[i]["set"]) == String(st["set"]):
				mine.append(i)
				total += float(PLANTS[i].get("weight", 1))
		if mine.is_empty():
			continue
		fts.append(str(ft))
		dens.append("%.3f" % float(st["dens"]))
		a.append(str(items.size()))
		var acc := 0.0
		for i in mine:
			acc += float(PLANTS[i].get("weight", 1))
			items.append(str(int(i) | (int(round(acc / total * 255.0)) << 8)) + "u")
		b.append(str(items.size()))
	s += "#define FOL_SET_N %d\n" % fts.size()
	var n := maxi(fts.size(), 1)
	s += "const int FOL_SET_FT[%d] = int[%d](%s);\n" % [n, n, ", ".join(fts) if not fts.is_empty() else "-1"]
	s += "const float FOL_SET_DENS[%d] = float[%d](%s);\n" % [n, n, ", ".join(dens) if not dens.is_empty() else "0.0"]
	s += "const int FOL_SET_A[%d] = int[%d](%s);\n" % [n, n, ", ".join(a) if not a.is_empty() else "0"]
	s += "const int FOL_SET_B[%d] = int[%d](%s);\n" % [n, n, ", ".join(b) if not b.is_empty() else "0"]
	var ni := maxi(items.size(), 1)
	s += "const uint FOL_ITEM[%d] = uint[%d](%s);\n" % [ni, ni, ", ".join(items) if not items.is_empty() else "0u"]
	return s

## a plant's "glow" colours as a bit per palette index ([0-31, 32-63])
static func _glow_mask(p: Dictionary, pal: Array) -> Array:
	var m := [0, 0]
	for hx in p.get("glow", []):
		var k := _index_of(String(hx), pal)
		if k > 0:
			m[k >> 5] |= 1 << (k & 31)
	return m

## an animated plant's union with every loose piece bridged to the rest: a piece no frame joins to the plant (the Spore
## Puff's highest spores, flying in its burst frame) gets a line of cells to the nearest pixel that is joined. Those
## bridge cells have nothing in any frame, so they're never drawn: they only hold the piece up, so it has cells to be
## drawn in and nothing hangs loose.
static func _rooted(union: Array, w: int, h: int, root: int) -> Array:
	var out := union.duplicate()
	var keep := []
	keep.resize(w * h)
	keep.fill(false)
	var r0 := (h - 1) * w + clampi(root, 0, w - 1)
	if int(out[r0]) == 0:
		for x in w:
			if int(out[(h - 1) * w + x]) != 0:
				r0 = (h - 1) * w + x
				break
	_fol_flood(out, keep, w, h, r0)
	for guard in w * h:
		# the loose pixel nearest to a joined one (by steps, diagonals counting one)
		var best := -1
		var bk := -1
		var bd := w + h
		for i in w * h:
			if int(out[i]) == 0 or keep[i]:
				continue
			for k in w * h:
				if not keep[k]:
					continue
				var d := maxi(absi(i % w - k % w), absi(i / w - k / w))
				if d < bd:
					bd = d
					best = i
					bk = k
		if best < 0:
			break
		# a line of cells from it toward the joined pixel, then everything it joins counts as joined
		var bx := best % w
		var by := best / w
		var kx := bk % w
		var ky := bk / w
		for t in range(1, bd):
			var j := roundi(lerpf(by, ky, float(t) / bd)) * w + roundi(lerpf(bx, kx, float(t) / bd))
			if int(out[j]) == 0:
				out[j] = union[best]
		_fol_flood(out, keep, w, h, best)
	return out

static func _fol_flood(px: Array, keep: Array, w: int, h: int, start: int) -> void:
	keep[start] = true
	var st := [start]
	while not st.is_empty():
		var i: int = st.pop_back()
		var x := i % w
		var y := i / w
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				var nx := x + dx
				var ny := y + dy
				if nx < 0 or ny < 0 or nx >= w or ny >= h:
					continue
				var j := ny * w + nx
				if not keep[j] and int(px[j]) != 0:
					keep[j] = true
					st.append(j)
