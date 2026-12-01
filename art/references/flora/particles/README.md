# Botanical particle profiles

One sprite pixel equals one game pixel. The soil pixel is the origin and positive y points down. The PNGs have four native turn frames with a fixed (4,4) pivot.

Load a species profile from `particles/index.json`. Its release rates, impact burst count, wind coupling, drag, gravity, limiting vertical speed, launch speed, flutter amplitude and lifetime are artistic defaults in game units. Use the per-frame durations to turn each sprite. A negative limiting vertical speed describes rising material.

### Playing a release

```js
// Load particles/emitters.js and particles/motion.js. Keep timeMs monotonic per plant.
const profile = particleIndex.species[speciesId];
const sources = profile.emission[String(seed)] ??
  FloraEmitters.select(profile.source_rule, layout, neutralImageData);
const weather = {wind: 'gust', direction: 1, heat: isGlowing};
// Add this event only on an actual impact, retaining it for the particle lifetime.
// events.push({kind: 'impact', time_ms: timeMs, at: hitRelativeToSoil});
for (const pt of FloraParticleMotion.sample(profile, sources, timeMs, weather, seed, events)) {
  drawCell(profile.file, pt.frame, soilX + Math.round(pt.x) - 4, soilY + Math.round(pt.y) - 4);
}
```

The two direct-load scripts are also in the offline viewer. The Python implementation lives in `source/motion.py`. For random layouts, build source pixels from the composed, native neutral image. Keep emissive points registered to the same plant when saving a world. The sampler handles release timing and soil contact on a level surface. During gameplay, use world collision if the ground is uneven, and clip sprites against terrain as appropriate.

### Materials

| Species | Particle | Release | Vertical speed limit (px/s) | Wind coupling |
| --- | --- | --- | ---: | ---: |
| Marsh willow | Willow blade | breeze, gust, impact | 23 | 0.71 |
| Bald cypress | Cypress needle spray | breeze, gust, impact | 34 | 0.47 |
| Red mangrove | Mangrove leaf | breeze, gust, impact | 26 | 0.64 |
| Jungle kapok | Kapok seed silk | breeze, gust, impact | 3 | 0.98 |
| Old Oak | Lobed oak leaf | breeze, gust, impact | 26 | 0.64 |
| Silver Birch | Birch leaf | breeze, gust, impact | 15 | 0.89 |
| Sugar Maple | Maple leaf | breeze, gust, impact | 26 | 0.64 |
| Plains Cottonwood | Cottonwood seed tuft | breeze, gust, impact | 3 | 0.98 |
| Grassland Hawthorn | Hawthorn petal | breeze, gust, impact | 12 | 0.94 |
| Snow-laden spruce | Loose snow clump | breeze, gust, impact | 25 | 0.59 |
| Windswept mountain pine | Paired pine needles | breeze, gust, impact | 34 | 0.47 |
| Golden larch | Larch needles | breeze, gust, impact | 34 | 0.47 |
| Tundra mountain birch | Mountain birch leaf | breeze, gust, impact | 15 | 0.89 |
| Saguaro | Saguaro flower petal | breeze, gust, impact | 18 | 0.83 |
| Prickly pear | Prickly pear flower petal | breeze, gust, impact | 18 | 0.83 |
| Joshua tree | Yucca blade | gust, impact | 23 | 0.71 |
| Ocotillo | Ocotillo floret | breeze, gust, impact | 12 | 0.94 |
| Umbrella acacia | Acacia leaflet | breeze, gust, impact | 15 | 0.89 |
| Mirecap tower | Mirecap spore | breeze, gust, impact | 2.7 | 0.99 |
| Shelf-fungus column | Bracket spore | breeze, gust, impact | 3.7 | 0.97 |
| Glowing stalk | Luminous spore | breeze, gust, impact | 2.2 | 0.99 |
| Giant kelp | Kelp oxygen bubble | breeze, gust, impact | -16 | 0.65 |
| Amethyst spires | Amethyst chip | impact | 120 | 0.018 |
| Frost-glass tree | Frost-glass splinter | impact | 105 | 0.044 |
| Strangler fig | Fig leaf | breeze, gust, impact | 26 | 0.64 |
| Vine-draped canopy tree | Liana leaf | breeze, gust, impact | 19 | 0.8 |
| Coconut palm | Palm leaflet | gust, impact | 23 | 0.71 |
| Elder giant | Elder canopy leaf | breeze, gust, impact | 26 | 0.64 |
| Mossy understorey tree | Loose beard-moss tuft | gust, impact | 29 | 0.52 |
| Blossom tree | Blossom petal | breeze, gust, impact | 12 | 0.94 |
| Black mangrove | Black mangrove leaf | breeze, gust, impact | 26 | 0.64 |
| Charred snag | Charcoal ash fleck | gust, impact | 7 | 0.96 |
| Ember-veined dead tree | Rising cinder | heat | -13 | 0.78 |
| Goldgrass baobab | Baobab leaflet | breeze, gust, impact | 19 | 0.8 |
| Salt-crusted dead tree | Salt crystal grain | gust, impact | 75 | 0.065 |
| Saltbush | Silvery saltbush leaf | breeze, gust, impact | 15 | 0.89 |
| Basalt scrub tree | Copper-dusted scrub leaf | breeze, gust, impact | 15 | 0.89 |
