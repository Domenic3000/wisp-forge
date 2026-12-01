# Wisp Forge · Modular biome flora

Open **viewer.html** after extracting the kit. Select a biome and species to compare three seeds at the same native scale. Toggle the mage for scale or Show joins to inspect attachments. Each specimen has a transparent PNG download.

Choose **Breeze** or **Gust** to preview wind at that seed. Switch the soil cutaway on to see the underground roots; switch it off to see the usual surface view. The viewer also exports the selected animation strip and its placement and playback JSON.

## Surface-biome expansion

The large-plant catalog now includes 19 additional species. Compare them at a common game-pixel scale in `previews/expansion_overview.png`. The Mirecap tower has a broad gilled cap, the fungus column grows overlapping shelves, and the glowing stalk carries translucent-looking veils painted with opaque teal pixels. Crystal spires catch light along their facets. The giant kelp bends with the underwater current; its holdfast stays registered on the seabed. The same six- and eight-frame action names work across species. The particle manifest defines release conditions, vertical acceleration and wind response for each material.

| Habitat | New large species |
| --- | --- |
| Mirecap Grove | Mirecap tower, shelf-fungus column, glowing stalk |
| Thornvine Jungle | Strangler fig, vine-draped canopy tree |
| Desert oases, beaches, Kelp Isles | Coconut palm |
| Cinderwaste, Cloud Sea | Charred snag, ember-veined dead tree |
| Elder Canopy | Elder giant, mossy understorey tree |
| Flower Meadows | Blossom tree |
| Sunken Mangroves | Black mangrove |
| Goldgrass Savanna | Savanna baobab |
| Saltglass Flats | Salt-crusted dead tree, saltbush |
| Crystal Fields | Crystal spires, frost-glass tree |
| Basalt Columns, Slag Crust | Basalt scrub tree |
| Kelp Isles, underwater | Giant kelp |

## Biome undergrowth

Open `undergrowth/viewer.html` to browse 144 assets across 12 biomes. Each has ten still plants or habitat details and two animated subjects. Greyspire Peaks and Rimefrost Steppe have independent batches, as do Crystal Fields, Saltglass Flats and Basalt Columns.

Use `undergrowth/index.json` to find each biome’s asset manifest and animation sequences. Paths in each biome manifest are relative to that manifest. Each biome has native frame PNGs, a two-pixel-gutter atlas, an exact grayscale palette-ID atlas, and its own color table with transparent slot 0. Place a still or animated frame using its occupied bottom-row anchor. Ground-anchor edges follow the original forest batch convention. For floating decor such as a lily pad, align that anchor with the water surface.

Animation timing is an adjustable default in milliseconds. For reversible flowers, advance to the open pose on the game trigger and play backward to close, holding the endpoints. For edelweiss, daylight triggers opening and night triggers closing. The viewer provides open/close and step controls. For a ping-pong loop, play the forward frames then the interior reverse frames; omit repeated endpoints.

## Underground roots and wind

All 37 large species extend below their soil or seabed anchor. The buried portion can be roots, mycelium, a kelp holdfast or a crystal base. The insertion point (0,0) stays at the root collar on the ground line, even when the PNG extends deep below it. Positive local y is underground. Finished sprites and strips contain the complete roots on transparency. Draw them behind your opaque terrain so roots appear as individual dirt pixels are dug away. In the module catalog, root module groups have an organ value of `root`.

**animations/** contains horizontal PNG strips for all three example seeds of each species. Each example has a six-frame breeze and an eight-frame gust. **animations/index.json** supplies paths, exact frame rectangles, durations in milliseconds and the shared root pixel in each cell. Pin this pixel to the terrain every frame, including when switching from a still image to a padded animation cell. Keep nearest-neighbor sampling enabled.

Crown parts have nine signed wind poses. Stem and branch tips, hanging willow shoots, kapok vines, leaf faces, and needle sprays respond at different rates. The prevailing wind in the supplied strips blows to the right. Keep each tree planted using the soil pixel recorded for that strip.

### Particles

The 37 rows of `particles/atlas.png` keep their existing order and four 9 × 9 cells per species. `particles/index.json` now includes the source organ, release conditions, physics and a list of visible emitter pixels for each supplied seed. `particles/README.md` lists all species and supplies the runtime entry points. Use the version 2 sampler for wind, heat and impact. The same clock should run independently of the tree’s animation loop.

The specimen viewer can preview wind, still air and an impact. When a specimen has a material that can be knocked loose, use its **Impact** button or click the plant near the desired organ. A fruiting cactus without an open blossom has no petal emitter. Review a selection at `previews/materials_in_motion.gif` or compare the native strips at `previews/particle_studies.png`.

### Bake a new seed

```sh
python generator.py golden_larch --seed 905 --animation breeze --out larch_breeze.png
python generator.py windswept_pine --seed 905 --animation gust --out pine_gust.png
```

For browser builds, load layout.js and botany.js, preload the native part PNGs and wind strips keyed by their paths, then call:

```js
const layout = FloraLayout.compose(spec, seed);
const clip = FloraBotany.assemble(layout, spec, images, "gust");
// clip.frames, clip.pivot and clip.durations use native pixel units and milliseconds.
```

Pass null for the still pose. For custom renderers, each flexible part has a wind entry in flora.json with the strip filename, cell size and offset from its still top-left. Cell 4 is neutral. Cells 0–3 and 5–8 turn the foliage in opposite directions. Reverse the pressure sign before flipping a part so every sprig follows the same world wind. The reference compositors soften dark joins after the pieces overlap; baking through either compositor gives the final shaded tree. The baked wind strips remain ready to draw directly.


**For immediate use:** examples/ contains three assembled PNGs per species, each accompanied by its piece layout. examples/index.json gives the occupied root pixel in every cropped example. previews/species_overview.png shows the full collection. previews/drylands.png and previews/wetlands.png compare variations within species.

## Original species

| Habitat | Plants |
| --- | --- |
| Wetlands and jungle | Marsh willow, bald cypress, red mangrove, jungle kapok |
| Forest, plains and grassland | Old oak, silver birch, sugar maple, plains cottonwood, grassland hawthorn |
| Mountains and tundra | Snow-laden spruce, windswept mountain pine, golden larch, tundra mountain birch |
| Desert and savanna | Saguaro, prickly pear, Joshua tree, ocotillo, umbrella acacia |

biomes.json lists every species tagged for each biome. Some species fit several biomes. The biome list supplies eligible species; the game can weight those species by local moisture, elevation, or the density its level design needs.

## Assembly

Each species in flora.json has a base group and its own groups for organs such as limbs, crowns, whorls, arms, pads or flowers. Each module declares its native PNG, dimensions, occupied attachment pixel, and child sockets. Sockets can specify horizontal reflection, optional placement probability, and whether the attached branch draws behind its parent. Mirroring propagates to the entire subtree.

For each plant in your world, save the species ID, an unsigned 32-bit instance seed, and the integer world position of its root. Reuse that seed on reload. The assembly starts at (0,0), the occupied root pixel; positive y points down. If your surface coordinate is the top of the first solid terrain row, place the root at surface_y − 1. On broken ground or steep slopes, check the terrain under the base footprint when selecting a spawn point.

Use the shared JavaScript runtime (browser global or CommonJS):

```js
const spec = flora.species.saguaro;
const plant = FloraLayout.compose(spec, 731);
// drawNative is your engine's sprite draw: top-left x/y, horizontal flip in place.
for (const part of plant.parts) {
  drawNative(part.file, rootX + part.x, rootY + part.y, part.flip);
}
```

The layout already orders modules back to front. Coordinates describe the bounding rectangle **after** reflection. Each part also has its joint in plant coordinates, an instance ID, and its parent's ID so you can follow a limb and its descendants for wind or breakage. These are attachment relationships; terrain collision, sway and falling behavior are controlled by your game.

For an engine that loads atlases, use atlas_regions.json to look up each part's atlas and [x,y,width,height] rectangle. Draw that rectangle instead of its standalone PNG. The atlases have one-pixel transparent gutters. Use nearest sampling, integer coordinates and no mipmaps at native scale.

To generate an individual plant using Python and Pillow:

```sh
python generator.py snow_spruce --seed 731 --out fir_line.png
```

This writes the transparent PNG and a matching layout JSON. The pivot in a flattened image is [-bounds[0],-bounds[1]], where bounds is [left,top,width,height]. This keeps different shapes planted at the same point. Layout calculation itself uses only the Python standard library.

## Editable art

source/ contains the native pixel drawing sources. To rebuild the manifests, module PNGs, atlases, examples, and viewer, use Python with a current Pillow installation and run `python source/build.py` from the extracted kit. The runtime files generator.py and layout.js at the top level implement the same seeded selection algorithm.
