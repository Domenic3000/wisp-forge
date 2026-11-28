# Wisp Forge: The mage: art, power, health, spells, digging

Notes for development sessions on this part of the game. The rules that apply everywhere are in
`CLAUDE.md` at the top of the repo; read it first.

## The mage
- The look (28 Nov): a dark wizard. The user sent reference pictures (a hooded robed mage, a hooded figure with
  glowing eyes, a sheet of small wizards, a dark robe falling in folds) and steered it pixel by pixel: "i dont think
  its size thats the problem its using every pixel strategically" (so he stays 16 x 24), "he looks fat", "the bottom
  of his robe is just a straight line" (a tattered hem), "make his eyes black and do the glow with vfx", "remove the
  gold trim and make it look more like there is depth" (folds), "remove the beard and make under his hat more like
  this" (only dark under the brim, two eyes), "make the tip of his hat bend backwards", the staff "twisted" and "a
  little fat still" (one pixel wide), "he is holding it with his back hand so the part underneath his hand should go
  behind him". A slim figure (8 across the chest), a thin violet hat bent back at the tip, under its brim only dark
  and two pale eyes, an indigo robe with two folds fanning out from a plain belt and a ragged hem, the far arm at his
  back, no gold anywhere.
- Frames (16 x 24) come from `/home/claude/tools/art/mage9.py` (the robe's folds and dither are made by `_skirt`;
  each pose is its rows below the belt and its boots in `SKIRTS`); `tools/art/emit_mage.py` writes them and
  `Defs.MAGE_ANCHORS` (the hat's bend, the fist on the staff, the eyes; no eyes while blinking or hurt) into defs.gd.
  Previews: `m9_glow.py` (with the eye glow), `m9_staff.py` (the staff at three leans).
- `scripts/mage_rig.gd` simulates the hat's tip (a short Verlet chain from the bend: rest shape, gravity, the
  body's inertia, air drag) and the staff (an angular spring that points where he casts). The staff is one pixel
  wide in its own frame (`STAFF_U0`..`STAFF_U1`, `TWIST`: the light runs up it in a four-step cycle, a knot of bark
  on alternating sides every four pixels; `CUP` and `JEWEL` at the top) and turned the way a sprite is turned
  (each pixel looks back into the staff's frame, `_staff_pixels`), so it has no gaps at a lean. Below the fist it
  is in `back_pixels` (drawn before the body, so it passes behind him), the rest in `front_pixels`.
- His eyes and the jewel glow (overlay `_draw_mage`, `_pixel_glow`: whole pixels, not dimmed by the dark, a slow
  pulse, a flare while casting); `rig.eyes()` and `rig.crystal()` say where. The title screen draws the eye glow too.
- What's in your hand (Conjure held) is carried in his near arm, drawn by the rig too (`carry`, `_carry_pixels`;
  docs/building.md "The hand").
- Test: the "art" section (`_test_art`: the frames' size, two eyes standing and none blinking, the staff behind
  him; pictures art_mage_day.png and art_mage_night.png). (An automatic shading pass, `pixel_kit.gd` with
  `Defs.kit_sprites`, was tried first the same day and barely changed him; it's off.)

## Power, health, spells and digging
- A modest start (user, 21 Nov: "make the starting power of the player lower"): a new journey knows only the
  Wisp Mote (`Defs.SPELLS` "mote": single, 8 mana, slow, short, 6 damage, never touches terrain) and Conjure;
  Spark Bolt is forged (recipe "spark": stone, coal, a little copper). Levitation is forged too (recipe
  "levitate", `items["levitate"]`; needs Wisp, so the Copper Focus first) or comes with the Roc Feather;
  `_update_player`'s `floating` checks it. A save from before ("start" < 1 in progress.json) keeps levitation.
  The test mode starts with spark and levitation (tests.gd sets them), and `_test_start` ("start") checks the gate.
  Digging: the excavation brush's rate is scaled by the staff's tier (`tier_rate` 0.55, 0.8, 1.0, 1.2), so a plain
  staff digs about half as fast. Ores are a little rarer (gen.comp `strata` thresholds +0.015, each planet
  kind's own ore +0.012 in `gpu.build_surface`).
- Spells with "single" in `Defs.SPELLS` cast once a click (user, 21 Nov: the start was too strong): `Mage.cast_latch`
  is set by `_cast` and cleared when the button is let go. Spark Bolt is single, 12 mana, 30 ticks, reaches 220
  cells (it was 4 mana every 9 ticks while held). Test: in `_test_vfx`.
- Each spell has its own cooldown (user, 23 Nov: "healing cooldown locks other spells"): `Mage.spell_cd` (id ->
  ticks), main `spell_ready(m, id)` / `spell_used(m, id, cd)` / `tick_spell_cds(m)` (space.gd's tick too); `cast_cd`
  is now only the short gap after any cast (`SPELL_GAP` 10). The spell bar darkens each slot by its own.
- Digging speed grows (user, 23 Nov: "Mining is a little slow and i dont see anyway to upgrade it"): main
  `dig_speed(m)` = `DIG_TIER` by staff tier (0.55, 0.55, 0.9, 1.3, 1.8) x `DIG_PACE` (0.7 on a planet; asteroids,
  which cost no mana, `dig_speed(m, false)`) x `DELVE` (1.3) per Delver's Rune
  (`items["delve"]`, recipes delve1-3: copper ingots, then wisp ingots and obsidian, then star iron and core;
  each learned on first finding its ingot / star iron) x gear "dig_rate". Used by the excavation brush and
  asteroid mining (space `_mine_at`), not the Remove tool. Test: in `_test_start`.
- Health doesn't regenerate. Healing Draughts (`items["potion"]`, H to drink, `_drink`; forged or found in chests,
  two at the start) and the Mending spell (its scroll is a rare find) heal over a moment (`Mage.heal_left`).
  `heal_tick` runs the healing and the draught's wait (`potion_cd`) every tick: on foot in `_update_player`, seated
  in the skiff in `_ride` (27 Nov; user: "i used a healing draught while inside the whisp skiff seat and i dont
  think it healed me and then it stayed on 10 seconds for cooldown until i got out"), in space in space.gd's tick.
  Tested in the pocket section (a draught seated aboard heals, its wait runs).
- Falling rock hurts only after falling `ROCK_HURT_FALL` cells and only through your upper half (grid.comp), so
  digging a pit under yourself doesn't.
- The wind (`_update_player`) no longer pushes you while you stand still on the ground; it still slows you
  walking into it and carries you in the air.
