Cloaked mage
     
Open viewer.html to play the poses, aim with the pointer, and mark the spell origin on the gem. cloak_motion.gif shows walking, casting, and the four-stage collapse. staff_casts.png shows the four equipped casting poses. pose_sheet.png shows all 42 body frames.
     
MOVEMENT
Select walk_backwards while moving away from the cursor. Keep facing the cursor and play its six poses 1 through 6 in order. Step phases with distance traveled if available. The walk_backwards.gif preview scrolls ground marks right three native pixels per pose, matching a leftward stride of 18 pixels over six frames. This is a preview speed; world motion and collisions are engine-controlled.
 
Play jump once: push-off contacts the ground, then rise is airborne. Loop fall during descent and float during sustained levitation. Their cloth phases are independent of world height. Use land on impact. Play stop once on leaving a forward walk, then enter the four-frame idle loop. movement.gif previews idle and stop, the lift and fall, and the hover cycle.
 
BODY
The transparent body sheet contains six columns by seventeen rows of 32 x 32 cells. Each action starts at column zero. Individual PNGs and action strips are in body/. Use nearest-neighbor sampling and place the bottom-center origin (16,32) in world space. mage.json records rectangles, timings, pose names and attachment points. The animated cloak is drawn into each body frame. Disable the separate cape VFX when using this sheet. The cape_vfx_anchor_pixel field preserves the original rear collar reference for existing importers. Closed eyes appear in blink and the final two death frames.
     
STAFF
The far hand holds the staff and drives the casting poses. Each body frame supplies grip_pixel and its pixel-center equivalent grip_center. The upright 7 x 32 staff rotates around pixel (3,21), center (3.5,21.5). Match it to the frame's grip_center. Use the authored preview_staff_degrees or aim at the target. Angles increase clockwise from upright in screen coordinates. Allow the equipment to extend outside the body cell. Draw the matching rectangle from body/back_sheet.png, then the rotated staff, then the same rectangle from body/front_sheet.png. The front layer draws the torso, free near arm and visible gripping fingers over the shaft. For an unequipped mage, draw the full frame from body/sheet.png.

CAST RELEASE
Cast frame 1 raises the staff. Cast frame 2 releases. Cast up and cast down also have frame-entry release cues for use as directional alternatives. Trigger one cue for the chosen action. Spawn the spell at staff.gem_emitter_center, local (3.5,4.5), transformed by the current staff pose:
    emitterWorld = handWorld + rotate(gemEmitterCenter - staffGripCenter, staffWorldAngle)
Use the same transforms as the rendered staff, including facing and scale. The supplied artwork faces right. Preview angles and timings are adjustable.
     
staff/grip_marker.png marks the grip with a single pixel. staff/gem_mask.png gives the amethyst facets in grayscale. Where intensity > 0, multiply the spell RGB by intensity / 255, retaining alpha. The original staff provides the default amethyst colour. Body eyes occupy one bright pixel each when open.
     
source/mage_32.py contains editable native pixel maps and pose geometry for Python and Pillow. source/mage_backstep.py provides the six retreating poses and two stop poses.
