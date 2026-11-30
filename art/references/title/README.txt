Wisp Forge | Title screen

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
