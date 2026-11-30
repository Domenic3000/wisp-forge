# Wisp Forge · Modular biome flora

Open **viewer.html** after extracting the kit. Select a biome and species to compare three seeds at the same native scale. Toggle the mage for scale or Show joins to inspect attachments. Each specimen has a transparent PNG download.

Choose **Breeze** or **Gust** to preview wind at that seed. Switch the soil cutaway on to see the underground roots; switch it off to see the usual surface view. The viewer also exports the selected animation strip and its placement and playback JSON.

## Underground roots and wind

All 18 species have connected subterranean structures. The insertion point (0,0) stays at the root collar on the ground line, even when the PNG extends deep below it. Positive local y is underground. Finished sprites and strips contain the complete roots on transparency. Draw them behind your opaque terrain so roots appear as individual dirt pixels are dug away. In the module catalog, root module groups have an organ value of `root`.

**animations/** contains horizontal PNG strips for all three example seeds of each species. Each example has a six-frame breeze and an eight-frame gust. **animations/index.json** supplies paths, exact frame rectangles, durations in milliseconds and the shared root pixel in each cell. Pin this pixel to the terrain every frame, including when switching from a still image to a padded animation cell. Keep nearest-neighbor sampling enabled.

Crown parts have nine signed wind poses. Stem and branch tips, hanging willow shoots, kapok vines, leaf faces, and needle sprays respond at different rates. The prevailing wind in the supplied strips blows to the right. Keep each tree planted using the soil pixel recorded for that strip.

### Loose leaves, petals and needles

**particles/atlas.png** contains 18 rows of four turning poses in 9 × 9 transparent cells. Each species also has its own strip. **particles/index.json** maps species to files, frame durations, pivot, and suggested drift and fall speeds in native pixels per second. Use its seeded emission points as offsets from the tree’s soil anchor. For a new layout, choose a visible outer crown tip. Saguaro petals originate on flower sockets when a specimen is in bloom.

Spawn a particle at the emitter, then advance it independently in world space. Apply the signed wind velocity to its horizontal drift. Advance through the four turn frames on its own clock. The tree strips contain only attached foliage. The offline viewer has a Wind particles toggle, and previews/foliage_and_particles.gif shows the two layers together.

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

## Species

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
