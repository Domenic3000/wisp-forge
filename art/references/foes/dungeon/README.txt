Wisp Forge | Dungeon creatures

Open viewer.html for animation playback and frame stepping. Each creature has a four-column sheet with one row per action, strip and individual PNG exports, GIF previews, and animation metadata. Empty trailing cells are transparent. Each frame is drawn facing right.

Import at native scale with nearest-neighbor sampling. Rectangles are [x,y,width,height], in pixels from the sheet's top left. Frame paths in sprites.json are relative to their creature folder. The indexed sheets use transparent ID 0. The remaining indices follow the opaque palette in declaration order.

Skeletons retain the recorded body scales: swordsman 23 x 24 on its 40 x 36 cell, archer 17 x 24 on its 40 x 32 cell. Use the existing actor colliders. The per-row origins are visual registration points for the new poses, in pixel-edge coordinates, and are separate from collision geometry.

Cave Bat: use hanging for an awake ceiling rest between attacks and asleep for sleeping. Align the hanging anchor to the ceiling. The two rows use the same grip pixels. Flight is center-registered. Game AI controls detachment, flight and return to the roof.
Slime: crouch anticipates a normal jump, while wind_up is the deeper two-pose attack tell. Select the hop frame by vertical velocity and the landing pose on ground contact.
Archer: draw 3 reaches full tension, shot releases the string and the game supplies the projectile. Timing entries are adjustable preview defaults. Movement, damage, physics and state transitions are owned by the game.

Editable source: source/dungeon_art.py (Python 3 and Pillow).
