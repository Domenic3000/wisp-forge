Music for Wisp Forge (made with Suno). Drop .mp3 or .ogg files in this folder (in a built game, the "music"
folder beside Wisp Forge.exe). A track's name decides when it plays; nothing else needs setting up.

WHEN A TRACK PLAYS (name it by the moment; add _2, _3 ... for more than one, and they take turns)
  title*            the title screen
  surface_day*      on a planet's surface by day
  surface_night*    on a planet's surface by night
  village*          in a living village by day                      (none yet: plays surface_day)
  underground*      in the caves                                    (from 40 cells down)
  deep*             in the deep, near the heart                     (from 220 cells down)
  boss*             a guardian, warden or Vulkhar awake near you
  space*            out in space                                    (none yet: plays surface_night)
  pocket*           in your ship's pocket dimension                 (none yet: plays surface_night)
  outpost*          docked in a trading outpost's halls             (none yet: plays space)
  derelict*         in a derelict station's or wreck's halls        (none yet: plays deep)

ONE KIND OF PLANET: the kind first, then the moment
  volcanic_surface_day.mp3, frozen_surface_night.mp3, ocean_underground_2.mp3 ...
  kinds: temperate, volcanic, ocean, desert, marsh, frozen, wild, realm, abyss (the deep ocean world), giant (the gas giant)

ONE BIOME (on any planet): "biome_", the biome, then the moment
  biome_desert_surface_day.mp3, biome_forest_underground.mp3, biome_tundra_surface_night.mp3 ...
  biomes: forest, jungle, marsh, tundra, mountain, savanna, desert, grove (mushroom grove), ashland, ocean

The most particular track there is plays: the biome's own, then the planet kind's, then the common one,
then the moment's fallback (shown above). Walking into a biome with no track of its own keeps what's playing.

HAVE NOW (29 Nov, all made with Suno in one style): title, surface_day, surface_night, underground, deep, boss,
space, pocket, village, outpost, derelict; volcanic, ocean, desert, marsh, frozen, wild, realm, abyss and giant
_surface_day; biome_ desert, jungle, tundra, mountain, grove and marsh _surface_day; biome_forest_underground,
biome_desert_underground.
More than one take (they take turns): surface_night, underground, deep, derelict (_2), volcanic_surface_day
(_2, _3), frozen_surface_day (_2), biome_tundra_surface_day (_2). The user listened to them all (29 Nov: "use them
they sounded fine to me i listened to all of them").
Still none: the kinds' and biomes' night and underground tracks (they play the common ones), temperate (plays the
common ones), biome savanna, ashland, ocean.

HOW THEY WERE MADE (Suno, instrumental, about 150 s; two takes each, the one with no voice kept)
  Style: "SNES 16-bit chiptune instrumental, square and triangle wave synths, <the place and mood>, <lead>,
  <bass>, noise-channel <drums/texture>, <tempo and feel>, retro RPG overworld loop" (or "dungeon loop").
  Exclude: vocals, voice, humming, choir, choir pad, vocal chops, chant, singing, ah, ooh, orchestral, cinematic,
  acoustic, modern ambient, synthwave, EDM.
  Slow, dark or "ominous" wording pulls in choir pads and vocals; "mid-tempo" and a plucked lead keep them out.
  Don't write "only pulse, triangle and noise channels": it comes out thin, not like the rest.

Night versions (kind_surface_night.mp3, biome_<biome>_surface_night.mp3) work the same way: the day prompt,
slower and quieter. Under water every track is muffled by itself; no track is needed for it.
