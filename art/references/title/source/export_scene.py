"""Export Wisp Forge's native title layers, keyed mage, and playable preview."""
import argparse
import json
import zipfile
from pathlib import Path

from PIL import Image

import cliff
import cloudsea
import panorama
import sky
import titlemage
import trees
import verdance
import viewer
import wordmark


VIEW = (32, 0, 352, 180)
FEET = (109, 126)
LAYER_NAMES = ["sky", "stars_moon", "planet", "planet_clouds", "cloud_far", "cloud_near", "cliff"]
SIDE = 168
PAN_SIZE = (720, 180)


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def combined(images):
    canvas = images[0].copy()
    for layer in images[1:]:
        canvas.alpha_composite(layer)
    return canvas


def join_widths(left, center, right):
    result = Image.new("RGBA", PAN_SIZE)
    result.paste(left, (0, 0))
    result.paste(center, (SIDE, 0))
    result.paste(right, (SIDE + center.width, 0))
    return result


def extra_star_markers(stars, scene_offset):
    """Only the side wings contain stars without a moon on the same layer."""
    pixels = stars.load()
    points = {(x, y) for y in range(stars.height) for x in range(stars.width) if pixels[x, y][3]}
    markers = []
    def color(x, y):
        return "#%02x%02x%02x" % pixels[x, y][:3]
    cross = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1))
    for x, y in sorted(points):
        if all((x + dx, y + dy) in points for dx, dy in cross):
            markers.append({"x": x + scene_offset, "y": y, "shape": "cross_3x3",
                            "color": color(x, y), "arm_color": color(x - 1, y)})
            points.difference_update((x + dx, y + dy) for dx, dy in cross)
    for x, y in sorted(points):
        markers.append({"x": x + scene_offset, "y": y, "shape": "point", "color": color(x, y)})
    return markers


def make_exports(out):
    out.mkdir(exist_ok=True, parents=True)
    for directory in ["layers", "panorama", "optional", "source"]:
        (out / directory).mkdir(exist_ok=True)
    sky_image, stars, markers = sky.render()
    planet, planet_clouds = verdance.render()
    far, near = cloudsea.render()
    base = [sky_image, stars, planet, planet_clouds, far, near, cliff.render()]
    grove = [trees.render(i) for i in range(4)]
    files = {}
    for i, (name, layer) in enumerate(zip(LAYER_NAMES, base), 1):
        files[name] = f"layers/{i:02d}_{name}.png"
        layer.save(out / files[name])
    tree_files = []
    for i, frame in enumerate(grove):
        name = f"layers/08_trees_{i + 1}.png"
        frame.save(out / name)
        tree_files.append(name)
    left, right = panorama.render_layers(base, grove)
    panoramic_layers = {}
    wide_base = []
    for name, middle in zip(LAYER_NAMES, base):
        wide = join_widths(left[name], middle, right[name])
        wide_base.append(wide)
        path = "panorama/" + Path(files[name]).name
        wide.save(out / path)
        panoramic_layers[name] = path
    wide_grove = []
    panoramic_trees = []
    for i, middle in enumerate(grove):
        wide = join_widths(left["trees"][i], middle, right["trees"][i])
        wide_grove.append(wide)
        path = "panorama/" + Path(tree_files[i]).name
        wide.save(out / path)
        panoramic_trees.append(path)
    logo = wordmark.render()
    logo_name = "optional/wisp_forge.png"
    logo.save(out / logo_name)
    mage = titlemage.export(out / "mage")
    scene = {
        "canvas_size": [384, 180], "viewport_rect": [32, 0, 320, 180],
        "coordinates": "Top left origin. Add 32 to any design x to get a full-canvas x.",
        "panorama": {
            "size": list(PAN_SIZE), "original_canvas_origin": [SIDE, 0],
            "layers": panoramic_layers, "trees": panoramic_trees,
            "stars": "panorama/stars.json",
            "layout": "source/title-layout.js", "center_window": [200, 0, 320, 180],
            "example_5120x1440": {"source_rect": [40, 0, 640, 180], "pixel_scale": 8},
            "fit": "Automatic, centered and aspect-preserving. Native view expands from 320 to 720 pixels wide. Fit with a matte outside 16:9 through 4:1.",
            "ui_coordinates": "Continue using original 384 x 180 scene coordinates with sceneToScreen and screenToScene. Add 168 to X only when drawing into a panorama texture."
        },
        "layers": files, "trees": tree_files, "trees_frame_ms": 320,
        "draw_order": LAYER_NAMES + ["trees", "mage", "game_overlays"],
        "mage": {"metadata": "mage/mage.json", "feet": list(FEET)},
        "logo": logo_name, "logo_origin": [102, 18], "logo_size": [180, 28],
        "ledge_inclusive": {"x_first": 92, "x_last": 127, "surface_y": 126},
        "moon_center": [302, 40], "stars": "stars.json",
        "menu_rect": [162, 90, 140, 85],
        "sampling": "Nearest neighbour. Use integer scene offsets.",
        "motion": {
            "sky_and_stars": "Static. Star centers are in stars.json.",
            "planet_clouds": "Drift horizontally a few pixels, clipped to the planet alpha inset by 2 pixels.",
            "cloud_far_and_near": "Move independently with the near bank sliding faster.",
            "foreground": "Move cliff, trees and mage together. Keep the mage feet attached to the ledge.",
        },
    }
    write_json(out / "scene.json", scene)
    write_json(out / "stars.json", {"space": "full canvas", "stars": markers})
    all_markers = [*extra_star_markers(left["stars_moon"], -SIDE), *markers,
                   *extra_star_markers(right["stars_moon"], 384)]
    write_json(out / "panorama/stars.json", {"space": "original 384 x 180 canvas coordinates",
                                              "panorama_x_offset": SIDE, "stars": all_markers})
    viewer.build_viewer(out, scene, mage)

    world = combined(base)
    def pose(frame, tree_phase):
        result = combined([world, grove[tree_phase]])
        titlemage.compose_on_scene(result, frame, FEET)
        result.alpha_composite(logo, tuple(scene["logo_origin"]))
        return result
    still = pose(6, 0)
    still.resize((768, 360), Image.Resampling.NEAREST).save(out / "wide_preview.png")
    still.crop(VIEW).resize((640, 360), Image.Resampling.NEAREST).save(out / "title_preview.png")
    panoramic_still = combined(wide_base + [wide_grove[0]])
    titlemage.compose_on_scene(panoramic_still, 6, (FEET[0] + SIDE, FEET[1]))
    panoramic_still.alpha_composite(logo, (scene["logo_origin"][0] + SIDE, scene["logo_origin"][1]))
    ultra = panoramic_still.crop((40, 0, 680, 180)).convert("RGB")
    ultra.resize((5120, 1440), Image.Resampling.NEAREST).save(out / "Wisp_Forge_5120x1440.png")
    # Waking, sustained loop, gust, loop, glance, loop, then the final journey cast.
    # The last animation frame is unbounded in game and briefly held in this GIF.
    timeline = [*range(6), *range(6, 10), *range(6, 10), 10, 11, *range(6, 10),
                12, 13, *range(6, 10), 14, 15, 16]
    frames = [f for row in mage["animations"].values() for f in row["frames"]]
    ms = [frames[index]["duration_ms"] or 1350 for index in timeline]
    palette = still.crop(VIEW).convert("RGB").quantize(colors=240)
    film = []
    elapsed = 0
    for index, hold in zip(timeline, ms):
        frame = pose(index, elapsed // 320 % 4).crop(VIEW).convert("RGB")
        film.append(frame.quantize(palette=palette, dither=Image.Dither.NONE)
                    .resize((640, 360), Image.Resampling.NEAREST))
        elapsed += hold
    film[0].save(out / "title_animation.gif", save_all=True, append_images=film[1:],
                 duration=ms, loop=0, disposal=1, optimize=True)

    readme = """Wisp Forge | Title screen

Open viewer.html for an offline, animated title screen. Resize the window or enter
fullscreen. Open the controls to step through a pose or inspect a fixed art crop.
Wisp_Forge_5120x1440.png is a full-resolution still of the 32:9 composition.
title_animation.gif demonstrates the five mage actions in the original 16:9 view.

DISPLAY AND GAME INTEGRATION
Use the 720 x 180 panorama PNGs listed in scene.json for adaptive screens. Each layer
shares an origin, including the four tree frames. The original 384 x 180 artwork sits at
panorama x=168. The mage, logo, menu rectangle and twinkle list use original coordinates.
Add 168 to x when drawing these into the panorama. Draw order is shared by both sets.

Fit to the drawable framebuffer, including its actual device pixel ratio. Take the
smaller of screen width / 320 and screen height / 180 as the uniform scale. Reveal
between 320 and 720 native columns, centered at panorama x=360. Center the resulting
rectangle in the framebuffer. Clear the surrounding area to dark indigo. In portrait
this keeps the complete 16:9 composition visible with space above and below. Beyond
4:1 the extra space is at the sides. The optional integer scale selects whole-number
magnification whenever at least 1x fits; fractional nearest scaling can fill more space.

At 5120 x 1440 the crop is (40,0,640,180) on the panorama. Each source pixel occupies
8 x 8 screen pixels. At 1920 x 1080 the crop is (200,0,320,180) and the scale is 6x.

The shared helper in source/title-layout.js implements the same layout as the viewer.
In a browser it exposes WispTitleLayout. It also supports CommonJS require().

  const layout = WispTitleLayout.fit(framebufferWidth, framebufferHeight);
  const s = layout.panoramaSource, d = layout.destination;
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(composedPanorama, s.x, s.y, s.width, s.height,
                d.x, d.y, d.width, d.height);

To draw the game menu directly in screen space, use sceneToScreen(layout,x,y) for its
original coordinates. For a pointer, convert to framebuffer pixels first using the
canvas bounding rectangle and backing-store size. Pass those pixels to
screenToScene(layout,x,y); it returns null in a matte. Recompute on display resize.

SCENE
The layers/ folder contains the registered original 384 x 180 PNGs. Their central
320 x 180 viewport starts at (32, 0).
Scene coordinates in scene.json and stars.json include the two 32-pixel margins.
Draw layers in scene.json order. Choose one of the four trees PNGs per frame.
The mage's foot origin is (109, 126) on the wide canvas, or (77, 126) in the central view.
For camera motion, apply the same translation to rock, trees, body and staff. Exported
backgrounds have enough horizontal room for up to 32 px of extra view on either side.
The separate optional wordmark sits at (102, 18) and measures 180 x 28. The game draws
menu labels, wisp, motes, shooting stars, bolt and screen fade. stars.json lists the 120
single-pixel stars and the centers of the seven brighter crosses for twinkling.

MAGE
Each atlas is 288 x 160 with 6 columns and 5 rows of 48 x 32 cells, without gutters.
Rows start at column zero. Transparent spare cells are padding. The body-only sheet is
mage/body.png. For an equipped mage, draw mage/back.png, rotated mage/staff.png, then
mage/front.png, sampling the same atlas cell for back and front. The front overlay draws
the fingers over the shaft. mage/gem_mask.png marks the tintable amethyst.
The foot origin is the cell-edge coordinate (24,32). Integer grip_pixel values identify
the containing pixel. Align grip_center with the staff's pivot_center for rendering.
Staff angles are clockwise from upright. The staff extends beyond the body cell in raised
poses, so equip it on the scene canvas after slicing the body. gem_center_body supplies
the transformed emitter position in body-local coordinates for the spell effect.

PLAYBACK
Waking      6 frames    2100 ms    Play on title open. Wisp enters on frame 2.
Channelling 4 frames     880 ms    Loop at 220 ms per frame.
Gust        2 frames     350 ms    Trigger occasionally, then resume channelling.
Glance      2 frames     700 ms    Trigger about every 10 seconds, then resume channelling.
Starting    3 frames   150,120,hold    On save selection. Fire the bolt on frame 16,
                                     then hold frame 17 until the game finishes its fade.

mage/mage.json records each cell rectangle, pose, grip point, angle, emitter position and
duration. The final hold has a null duration. Preserve integer pixel registration and use
nearest-neighbour filtering for the scene and sprite art.

SOURCE
The source folder contains the native pixel-art renderers. To regenerate the pack with
Python and Pillow, run: python source/export_scene.py path/to/new/output
"""
    (out / "README.txt").write_text(readme, encoding="utf-8")
    here = Path(__file__).resolve().parent
    for name in ["export_scene", "cliff", "cloudsea", "panorama", "sky", "titlemage",
                 "mage_costume", "trees", "verdance", "viewer", "wordmark"]:
        source = here / (name + ".py")
        (out / "source" / source.name).write_bytes(source.read_bytes())
    (out / "source/title-layout.js").write_bytes((here / "title-layout.js").read_bytes())
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = make_exports(args.output)
    zip_path = result.with_suffix(".zip")
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for item in sorted(result.rglob("*")):
            if item.is_file():
                archive.write(item, item.relative_to(result))
    print(zip_path.resolve())
