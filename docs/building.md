# Wisp Forge: Building: build mode, furniture, doors, stairs, torches, removal

Notes for development sessions on this part of the game. The rules that apply everywhere are in
`CLAUDE.md` at the top of the repo; read it first.

## Build mode, furniture, doors, stairs, torches, removal
- Build mode (B, `scripts/build.gd`): a catalogue of pieces (back walls painted with brush mode 10, doors,
  scaffold platforms, and props.gd furniture with a seeded design: R rerolls, T mirrors). main.gd's
  `_update_build` previews (overlay draws `build_prev`) and places: furniture and platforms become small
  blueprints in `stamps`, written by `gpu.stamp` just before the next GPU frame. Placed pieces are not anchored,
  so they obey the physics. Digging a door (open or shut) takes it whole into the satchel as a Door item.
  Structures (House, Room, Roof) are put together by buildings.gd's own parts (`Build.structure`, seeded, with
  `builds.rng` saved and restored); [ ] width, - = storeys, T style, R variation; cost from `structure_cost`.
- Furniture is a layer in front of the back wall: each DECOR cell remembers the wall behind it (an index into
  `Defs.BEHIND`, in background bits 22-23 and 28-30; bglayer.comp `behindIdx`/`withBehind`/`decorGone`). stamp.comp
  fills it in as furniture is written (the wall already there, or the nearest wall beside it in the blueprint
  row); burning (react.comp, brush ignition), breaking up (deconstruct) and taking a piece whole give the wall
  back instead of a hole.
- Furniture kinds: a prop's kind (props.gd `KINDS`, 15 at most: table, chair, bed...) travels in blueprint bits 28-31
  and lives in background bits 24-27 of its DECOR cells (`bp.bgv(..., kid)`, `Build.prop_stamp(cells, kid)`), so
  a picked-up piece keeps its name and a bed is known for a bed (`Props.BED`).
- Carried furniture (`Mage.furn`, saved in progress.json): Shift + right-click on furniture takes the whole piece
  (`_pick_up_furniture`: `gpu.read_rect` reads the block, `_furniture_piece` flood-fills cells of the same kind plus
  its torches, a stamp clears them and puts back the back wall it hid). The Wisp Forge forges the indoor pieces
  (`Build.furniture_recipes`, in main's `recipes`); build mode's Satchel tab (`Build.CAT_SATCHEL`) sets them down free.
- Home: F at a bed (`_try_home`; a bed right beside you comes before a door) with a roof over it and back wall
  behind the room above it (`_home_check`) sets `planet_state["home"]`; `_respawn` brings you back there while
  most of the bed is still there (`_home_pos`).
- Collision grid background bits: 0x40 furniture, 0x80 built back wall, 0xC0 a tree (building over one would
  fell it, so build mode refuses; bushes are just covered).
- Doors are 28 tall (buildings `DOOR`, build.gd `DOOR_H`; 30 till 23 Nov, user: "doors are actually a little big and
  take up a lot of space"; 24 till 30 Nov, when the mage's redesign at about 25 tall would have stood higher than
  them, user: "do you tnink the villagers, and door ways are a little short now?" ... "dont worry about keeping any
  of the saves intact": GEN_VERSION 42. Door records carry their own "h"). An open door's panel is drawn at a slant, `DOOR_PANEL_W` 6 wide (10 before), keyed by
  height (`door_open_<h>`), and BEFORE the villagers (overlay `_draw_all`), so they walk past in front of it.
- Doors (`WOODDOOR`): `_door` in buildings.gd fills a doorway with door cells whose colour variant is their
  part (row << 2 | column) and records it in `door_list`; main.gd keeps `doors` (saved in
  `planet_state["doors"]`). Walking into one opens it (`_door_bump` from `move_body`), F toggles the nearest
  (`_interact`), and a door won't close on someone standing in it. Opening and closing is brush mode 9
  (brush.comp clears or refills the doorway rectangle); the open door is drawn by overlay.gd, swung outward.
- Doors swing either way (away from whoever opens them, `swing`). A door keeps its damage: opening it reads which
  parts are left (`_read_door_cells` -> `d["cells"]`, the part per doorway cell or -1, saved with the doors);
  shutting it stamps back only those parts; fire and blasts take parts off the open panel where they reach
  (`_hurt_open_door`), and overlay.gd draws the panel with those holes, charred at the edges. Less than a third
  left and the door falls apart.
- Staircases (build.gd "stairs" pieces in "Doors & Stairs": Wooden, Stone, Brick; roadmap step 8): steps
  `STAIR_STEP` (4) up and along, so the mage (step_h 5) walks up; a flight `STAIR_BAND` thick under the treads;
  a post of back wall down to the floor every `STAIR_POST` columns and under the last step (support reaches only
  12 cells sideways through planks: a flight held at its foot alone gave way); balusters and a two-thick handrail
  (a one-cell diagonal touches only at corners and fell). `Build.stair_cells` / `stair_stamp` / `stair_cost` (a
  quarter of the flight, a tenth of posts and rail); main `_update_build` "stairs": its foot on the highest ground
  under its first step, it climbs away from you (`build_flip`, T), `build_rise` ([ ] a step, - = a storey,
  8..160); the treads need open space, under them it merges into a hillside (never into anything built,
  `_built_at`); a post through a tree refuses it ("a tree is in the way"). Test: `_test_stairs` ("stairs": on a
  NATURAL slab in open air (a built one woke with the stairs on it and fell), stands, and you walk up it;
  `stairs.png`).
- Taking away precisely (user, 22 Nov: "a precise way to be able to remove materials, flatten the ground, remove
  background decorations without remove the entire background"; physics applies): build mode's Remove tab
  (`Build.CAT_REMOVE` 8, kinds "remove" with "layer" front / back / furn / all, and "flatten" with a fill "mat").
  Remove drags the block shapes (a click is a thick x thick square, one cell at 1): main `_update_remove` previews
  from the collision grid (`_removable_guess`; a cave's natural back wall doesn't show there), and on release
  `remove_cells(m, cells, layer)` reads the block back (`_cells_box`, `gpu.read_rect`), stamps out exactly that
  layer where the staff's tier can (HARD), furniture giving back the wall it hid (`Defs.BEHIND`), and puts what it
  gives in the satchel (`_collect_as`, as the dig's collectAs; five flame cells are a torch). `_wake_round` then
  adds brushes of mode 11 (brush.comp: only the anchor-clearing of digging, within rad + 12) over what was taken,
  so what held on only by it comes down. Flatten (`flatten_plan(a, b)`: the row you press is the new top; solid
  and powder up to `FLAT_CUT` over it cut, open cells down to ground within `FLAT_FILL` under it filled, deepest
  first; `flatten_apply` reads back, cuts what the staff can, fills from the satchel, wakes). Test: `_test_remove`
  ("remove": on a 20-thick natural slab in the air, as a thin slab woken would give way; picture
  `torches_night.png`).
- Torches are one piece (user, 22 Nov: placing torches laid a whole brush of them; "a torch model that placed as one
  piece and gave a nice range of lighting"): `Build.SCONCE` (3 x 7) / `STANDING` (3 x 12) prop rows, flame 't'
  cells (real TORCH) over an iron cup and a wooden handle. main `torch_plan(cell)`: pointed at a built back wall, a
  sconce; else with a floor within 12 under the cursor, standing on it; else a sconce, if a wall, solid beside it
  or a cave (6+ under the surface) holds it. `place_torch(m, p)` (build mode's Furniture tab "Torch", or Conjure
  with torches chosen: one a click, `cast_latch`), `add_torch` -> `planet_state["torches"]` ([x, y, frame] of the
  flame). `_torch_lights` (in `_write_frame_params` BEFORE the light count is set) puts the nearest in view into
  what's left of the 32 point lights, `TORCH_R` 60 across, warm, flickering; `_check_torches` (every 60 ticks)
  forgets one whose flame cell isn't furniture any more in the collision grid. Digging leaves torch cells
  (brush.comp keepBg), deconstruct puts a flame out without giving anything, and Shift + right-click on a torch
  piece (kind 0, 3+ flame cells, at most `TORCH_CELLS_MAX` cells) gives back one torch (`_pick_up_furniture`).
- The build preview is kept (user, 23 Nov: "when i was trying to place furniture depending on where i was placing it
  the fps drops dramatically"): a prop's design (`_design_key`) and its fit (`_fit_key`, `_fit_val`, 12 frames for
  the same piece at the same cell; worked out afresh on a click and after placing), each column's floor in
  `_floor_span` for 8 frames (`_floor_memo`), and a piece that doesn't fit is slid along the floor only once the
  cursor has rested 2 frames (`_rested`) and with `_prop_fit(..., quick)` stopping at its first bad cell: sliding a
  bed through the air, every offset read 40 rows a column.
- Furniture and workshops never overlap (user, 23 Nov: "part of the bed can go behind the kiln"): `_prop_fit`
  refuses cells inside a workshop (`_stations_near`, `_station_over`: "a workshop is standing there") and
  `_station_fit` refuses furniture under it. A village's rooms are mostly furnished, so a workshop goes in few
  spots there; `_test_indoors` judges them by the reasons given.
- Placing a piece where you point (user, 22 Nov: furniture and workshops "said there was no space" on a house's
  floor but went on ledges): `_update_build` tries the cursor spot, then slides along the floor
  (`_slide_offsets`: 2, -2, 4, -4 ... columns) until `_prop_fit` / `_station_fit` say it fits, and when nothing
  does it says why ("It doesn't fit: a door is in the way", "furniture is already there", "no floor under it",
  "it needs level floor"...; `_what_blocks`). Generated rooms are mostly furnished already: take a piece
  (Shift + right-click) to make room. Test: `_test_indoors` ("indoors": village houses and a house built on a slab).
- Straight building (build.gd `SHAPES`, main's `_update_shape`): back walls (Back Walls tab) and solid blocks
  (Blocks tab, `CAT_BLOCKS`) are laid by pressing, dragging and letting go: a line snapped across, up or at 45
  degrees, a filled rectangle, or a frame; G cycles the shape (back walls can also be brushed), [ ] the
  thickness. `Build.shape_cells` / `shape_stamp`; one material per cell; blocks skip cells where someone stands.
- Holding Shift + right mouse keeps harvesting: after a piece is taken whole there is a short pause
  (`Mage.decon_pause`), not a need to let go.
- Background harvest (`_pick_up_furniture`) checks the collision grid for furniture before reading the world back;
  a read that finds none isn't repeated at the same spot (`_pick_miss`).

## Fixes from play (25 Nov): stacks and torches
- Carried furniture of one name is ONE entry in build mode's Satchel tab (`Build.carried_pieces(..., pick)`:
  "items" the Mage.furn indices, "carried" the count, "item" the design shown); R shows the next design
  (main `carried_pick`), `select_carried(idx)` picks a stack showing that item (the tests use it).
- A torch is taken whole by any part: `_pick_up_furniture` starts from the nearest DECOR or flame cell
  (reach at least 3), a flame goes to the piece it burns on (`_flame_holder`); a kind-0 piece whose cup and
  handle are a torch's (`Build.is_torch_stump`, by palette colour) gives a Torch even with its flame partly
  or wholly gone, and a stump carried from before turns back into a torch on load.
- Test: `_test_harvest` ("harvest"; in the full run after `_test_remove`).

## The hand: one way to place what you carry (user, 25 Nov: "currently the conjure spell and the build menu sort of do the same things. when i select something from the inventory i want a unified system somehow? i do like being able to conjur water and sand"; agreed: Conjure places whatever is in your hand, build mode keeps what isn't carried)
- main "the hand": whatever you click in the satchel goes in your hand (`select_material(m)` for a material,
  `hold_carried(what, idx, sk)` for furniture, workshops, torches and doors) and `_to_conjure` picks Conjure.
  `hand_item` ({"what": "furn", "name"} / {"what": "station", "sk"}; {} = the material `mat`), `hand_back` (V),
  `hand_shape` (G: 0 the brush, then Build.SHAPES), `hand_thick` ([ ]). `hand_piece(body)` is the piece the
  building code places, or {} when Conjure's own brush does it: sand, water and other loose stuff, and a solid
  painted with the brush in front. A solid as back wall (only `hand_walls`: planks, logs, stone, brick,
  sandstone, glass) is a "wall" piece (brush mode 10, or a shape); in a shape a "block"; a torch the Satchel
  tab's torch piece; a door the Wooden Door piece; a carried stack its `Build.carried_pieces` entry (R the next
  design, `carried_pick`); a workshop its station piece.
- `_hand_update(m)` (from the tick, before casting) runs `_update_build(m)` with `_hand_over` as the piece
  (`build_piece()` returns it), so the ghost, fitting, sliding along the floor, paying and setting down are
  build mode's. `hand_live` (set each tick) makes left clicks build clicks (never over the UI: a click on the
  satchel only picks). The pieces carry their own "shape" and "thick" (`_update_shape`, `_update_build`'s wall
  branch). Only within the staff's reach (`_reach_len`): shapes are clamped to it, and a click on a piece
  beyond it sets nothing down and the wisp says so. In the pocket, pocket.gd's tick calls `hand_body(m, isle)`
  (`_cabin_edit` with the piece: a solid is always a block there; loose stuff, workshops, torches and doors
  can't go in, the wisp says why); `cabin_cast` takes the cast button there.
- Keys (`_hand_key`, while Conjure is held with something in hand, not in build mode): G, [ ], V for solids;
  R a stack's next design (R doesn't mend then); T mirrors a piece. ui.gd's hand bar (`hand_bar` over the spell
  bar, `_update_hand_bar` from main `hand_hint()`) says what's held and how it goes down, with a shape's cost.
- Build mode's `CAT_ORDER` is [Remove, Doors & Stairs, Structures]: Back Walls, Blocks and the Satchel tab are
  gone (their pieces and code stay: the cabin and tests use them); toggling build mode on leaves a removed tab.
- It looks like magic (user, 25 Nov, "inside the world"): the hand's ghost is drawn in the staff's mana-blue
  light with a faint line of light from the staff tip (overlay `_draw_build_preview`); matter streams out of the
  satchel along the staff to where it goes (`vfx.stream(m, to, col, n)`, from `_conjure`, the wall brush,
  `_update_shape` and `_update_build` as a piece goes down); what's held is carried out in front of you
  (26 Nov, user: "the main character holding blocks is just it sitting on his head"): mage_rig.gd `carry` draws
  the near arm out over the beard, a gold cuff, the palm up in front of the staff and the thing resting just over
  it, bobbing, in a faint glow of the staff's light: a block of a solid, a heap of a powder, a round drop of a
  liquid, a lit torch held by its stick, a little door, a banded crate for furniture or a workshop, a rolled-up
  plan (overlay `_carry_of` says which, with its colours; the old floating `_draw_hand` is empty). Reminders come from the wisp (`wisp_note(text)`: out of
  something, out of reach, too little for a shape, the last of a stack; the same words wait 5 s; overlay draws
  them in the wisp's bubble, over you in the pocket). Dug matter pops up where it was dug (`_pick_acc` from
  `_apply_counts`, flushed every 24 ticks by `_pick_flush` into `popups` [world point, "+3 Sand", colour,
  ticks]; overlay `_draw_popups`, rising and fading over `POPUP_TICKS`).
- Test: `_test_hand` ("hand"; in the full run after `_test_harvest`; pictures `hand_line.png`, `hand_ghost.png`).

## The in-world interface, second pass (user, 25 Nov: "can you think of any other ways to make it feel more inside the world", then "yes all of that sounds pretty great", "alright lets do it")
- The item belt (user, 25 Nov: "is there an easy way to select the recent materials that i conjured other than
  clicking them? and maybe we add a quickbar for satchel items for when we add controller support and to make it
  faster to select the things i use the most"; chose an item belt beside the spells): main `BELT_N` (8) slots over
  the spell bar. `belt_pins()` (saved as `items["belt"]`, "" for a free slot) keep their slot; `belt()` gives
  [id, pinned] per slot, the free ones filled from `hand_recent` (ids "m<material>", "f:<furniture name>",
  "s:<workshop kind>", newest first, `QUICK_N` 12; `_note_hand()` each tick while Conjure is held; a thing already listed keeps its place, so stepping never shuffles the slots) with what you
  still have (`belt_has`). `belt_pin(id)` pins to the first free slot (or over the last) or unpins; right-click
  in the satchel (ui `_on_mat_input`, `_place_id` for the "To set down" ones) or on the belt. Q / E call
  `belt_step(dir)` (from what's in your hand, along the slots you still have; `quick_take(id)` puts it in your
  hand), falling back to `_cycle_material` with nothing on the belt; out in space Q / E still turn the view.
  ui `belt_pan` / `_update_belt` (hidden in build mode, aboard, or when empty; pinned slots have a gold dot, what
  you've run out of is dimmed; `mouse_over_ui` counts it). For a controller later: the D-pad for the belt.
- The satchel's pouch (closed) is sized to what it holds each frame (ui `update_hud`, as the minimap): a
  container never shrinks by itself, so it kept the open satchel's size (user, 25 Nov: "when i close the
  satchel its very big").
- The summoned forge, the grimoire, workshops that show their work, the gem: see crafting.md and ui.md.
- Test: `_test_inworld` ("inworld"; in the full run after `_test_hand`; pictures `forge.png`, `tray.png`).

## Plans: build mode folded into the hand (user, 25 Nov: build mode "still exists for removing flattening, structures and so on. how can we make this feel like it part of the same system"; agreed to plans in the satchel, right-click taking away the way the hand is set, B gone on the planet; then "how would we aquire the plans? also can we have it be animated like the mage is casting a spell that is erecting the structures with magic?")
- PLANS (`Build.plans()`: [id, name, the build piece, what it is, how it's learned]): room, roof, house, wooden /
  stone / brick stairs, platform, level (Level the Ground = the "Flatten with Dirt" piece, R the fill). They're
  recipes (`Build.plan_recipes()`: id "plan_<id>", cat "Plans", "plan", cost {}, "learn") in `main.recipes`, so the
  book, `learn()` and its flying page, shops (`shop_recipes`: "shop" keepers sell Roof and House), chest scrolls
  (`_chest_recipe`) and "taught as thanks" all work for them; `Defs.learn_of` reads a recipe's own "learn". Known
  from the start: room, wooden stairs, platform, level; stone stairs from the first Stone Blocks (masonry), brick
  stairs from the first bricks. Never forged: the forge shows a known plan as `_plan_card` (Hold it), an unknown
  one as a book page; icons `Icons.plan(id)` (blueprints).
- THE HAND: `hold_plan(id)` (`knows_plan`) puts {"what": "plan", "id"} in the hand (from the satchel's Plans,
  the belt, "p:<id>"); `hand_piece` gives `Build.plan_piece` (a copy, `_plan_cache`, with "_id"), so
  `_update_build` places it as build mode did; `_hand_key` runs `_build_key` on it ([ ], - =, T, R) and R cycles
  `hand_fill`. `_build_need` says what a plan takes; the hand bar shows a structure's cost. (Level the Ground was a
  plan at first; it moved into the Unmake spell.)
- RAISED BY A SPELL: a plan's stamp (stairs, platform) or structure goes to `_raise(stamp, m, doors, at)`, not
  straight in: `_raise_tick` (from `_tick`) stamps a band of rows every `RAISE_EVERY` (3) ticks from the bottom
  row up (at most 28 bands), every band with the anchor (`ax`/`aw`) pinned when it was cast so they line up;
  the mage holds the casting pose (`cast_frame`), a rune ring opens at its foot, each course flares with sparks
  and light as matter streams to it from the staff, and its doors hang when the last course is in
  (`stats_raised`). Paid for when cast. Build mode (tests, the pocket) still stamps at once. What's rising isn't
  saved: every save (`save_world`, `save_world_async`, `_autosave_begin`) first calls `_raise_finish_all()`, which
  stamps the rest of each at once and hangs its doors.
- TAKING AWAY is the Unmake spell (below); the right-drag cut with a shaped block is gone (user: "it is confusing
  how you have to select a block in order to get the removal tools").
- B calls `ui.open_plans()` (the satchel open, a word on where building went), in the pocket too; with build mode
  already on it toggles it off; aboard a parked ship it's the ship builder. Build mode and its code stay (the
  tests use it).
- Test: in `_test_inworld`: a Room plan raised (rising, the casting pose, cells growing over the ticks, its
  doors), a right-drag cut, B opening the plans; picture `plan_room.png`.

## Unmake, a spell beside Conjure (user, 25 Nov: "it is confusing how you have to select a block in order to get the removal tools, maybe we should make deconstruction its own spell along side conjuring"; chose a spell with modes)
- Defs.SPELLS "unmake" (after Conjure in `SPELL_ORDER`; known from the start, and added after Conjure to a journey
  from before on load). Never cast (`_cast` returns): main `_unmake_update(m)` runs from the tick while it's the
  chosen spell (planet, not aboard): build mode's Remove (`_update_remove`, press, drag, let go; a click alone
  takes a square as thick as [ ] sets) with `unmake_shape` (G: line, rectangle, frame, level the ground) and
  `unmake_layer` (V: `UNMAKE_LAYERS` blocks, back walls, furniture, everything), `unmake_thick` ([ ]); shape 4 is
  Level the Ground (`_update_flatten`, R its fill `hand_fill`). `_unmake_key`, `unmake_hint` (the hand bar shows
  while it's chosen: `hand_bar_on`), `stats_unmade`. Right-click still digs.
- In the pocket (`pocket_unmake`): the cabin builder's Remove brush with Unmake's choice of what; levelling is for a
  planet's land.

## Doors between two rooms, and getting unwedged (fixes from play, 25 Nov)
- F picks a door with `_door_for_f(m)`: a shut one in front of you (the way you face) within 28 first, else the
  nearest (user: two Room plans side by side, "i cant open the second door from the left side only the right side":
  the first room's open door was always nearest, so F shut it again). Foes walking into doors only look at shut
  ones (`_door_near(..., closed)`).
- A mage wedged in the ground (`move_body`; user: levitating into a gap "clipped into the ground and then i got
  brought all the way to the surface through the ground"): after the small nudges, `_free_near` looks 10 cells
  round, then he goes back to `Body.free_pos` (where he last stood clear, within 80); rising a cell a tick is the
  last resort.

## The pocket, the same as outside (user, 25 Nov: "The pocket dimension should use the same system for building as outside", "when you enter the ship i want the player model to go away", "its a seperate door attached to the ship"; chose: in from inside the ship)
- In: aboard the parked ship (`shipyard.parked()`), G (`go_below`) goes below into the pocket ("ship"); out by the
  arch (or G at the arch) you come back up aboard (`pocket.leave`: `skiff.board`). The hull's door is gone:
  `door_in_reach` is always false, the ship builder has no Pocket Door, nothing is drawn on the hull; overlay shows
  "[G] Go below to the pocket" aboard and parked. Seated riders aren't drawn (you're inside); up on the deck (X) you are.
- Building: Conjure builds from your hand as outside (`hand_body`), plans too (`_pocket_plan`: a room, house, roof,
  stairs or platform planned in the isle's cells on the highest ground under its footprint, a plinth down to the
  ground, every cell on open isle; paid, then raised by `_raise` with the isle as its body, `_body_stamp` writing
  each band: solids, back walls, furniture, torches, doorways left open); Unmake takes away (`pocket_unmake`); B opens
  the plans. The pocket's tick runs `_raise_tick`. `hand_live` is cleared after the input is read (cleared before,
  the cast button never reached the pocket's builder).
- (26 Nov, user: "the pocket dimension inside the ship the building does not work like the main world. i can only
  free hand draw pixels and take them away, and i cant place any workshops or anything") Now in the pocket, as
  outside: G's shapes for blocks and back walls (main `_pocket_shape`: press, drag, let go, `Build.shape_cells` in
  the isle's cells; the brush is still shape 0); WORKSHOPS from the satchel (`_pocket_station`, `_pocket_station_fit`:
  on the isle's floor under most of it, slid along to fit, its picture as the ghost) kept in workshops.gd
  `pocket_list` (Station `pocket` true: its frame is the screen's up, `_ang`), saved in pocket.dat ("stations",
  `pack`/`unpack`), read again with the isle (`_ensure`), let go with another slot (`reset`). `here_list()` is the
  list where you are: F (pocket.gd `interact`), Shift + right-click and Unmake (furniture or everything) take one up,
  the Wisp Forge's "Send to", the anvil; they work while you're in (pocket.gd's tick calls `workshops.tick`:
  `_pocket_physics` drops one whose floor is taken, back to the satchel off the isle; smoke and glow, no sparks; the
  hours of where you came in from for a night mix). TORCHES stand on the floor (Build.STANDING; the flame cells are
  furniture cells of value 200, pocket_isle.gd FLAME / main TORCH_FLAME_DECO: drawn as flame, they glow, and taken
  away they give the torch back). Doors still don't hang in here (the wisp says so). Overlay `_draw_in_pocket` draws
  the pocket's workshops; `_sprite`'s turn and the tray are upright there. Test: `_test_pocket_build` (inside
  `_test_pocket`, section "pocket"; picture pocket_workshop.png).
- (27 Nov, user: "building in the pocket dimension still works weird. i could only draw by pixels shapes didnt work.
  also i removed some of the starting island and placed some dirt there and when i expanded the island the dirt
  stayed there") The hand brush (no shape chosen) lays a small disc, not one cell (main `_cabin_edit` "block"/"wall":
  `offs`, 21 cells); Unmake takes its shapes in the pocket too (main `_pocket_unshape`: press, drag, let go, front,
  back and furniture, furniture refunded as planks; `vfx.shape_burst`); what's taken away pops up named (`_pick_acc`,
  and overlay `_draw_in_pocket` now draws the popups). Ground you placed heals when the isle grows: pocket_isle
  `_grow_ground` lays the isle's own ground (`ground_at`) over cells you made of plain ground (`GROUND`: dirt, grass,
  stone, gravel, deepstone, sand, mud); what you built of anything else stays. Test: in `_test_pocket_build` (the
  disc, an Unmake rectangle, the popups, the heal on expand).
- The isle's art: trees, bushes, the arch's pillars and the obelisk's plinth stand on the ground really there
  (`_ground_row`; the edge curves away under its smooth top); an isle saved before is mended on load
  (`_ground_features`: only empty cells straight under them, down to ground).


## Lanterns and Wisplight (26 Nov; the roadmap's "more kinds of light (lanterns, a light spell)", built while the user was away)
- A torch pointed just under a ceiling (solid within 4 rows above the cell) hangs from it as a LANTERN: main
  `torch_plan` picks `Build.LANTERN` (an iron cage with gold rims, glass panes "u" and one row of flame cells; close
  under the ceiling because a flame only hangs 3 cells from what holds it, support.comp SPAN), flame at
  `LANTERN_FLAME`; `add_torch(flame, lantern)` keeps a 4th field 1, and `_torch_lights` gives it `LANTERN_R` (92, a
  torch's 60), whiter and steadier. Taken up it's a torch again (`_pick_up_furniture`: a small piece with 3+ flame
  cells). First tried with a chain and two rows of flame: the lower flames crumbled away (support).
- WISPLIGHT (spell "wisplight": 10 mana, single; recipe in Spells: 4 wisp ore, 2 crystal, 2 glass, learned on
  finding wisp ore): main `_wisplight` hangs a light where you point (within `WISPLIGHT_REACH`), kept in
  `planet_state["wisplights"]` ([x, y]), at most `WISPLIGHT_MAX` (10, the oldest goes out); cast on one again and it
  goes out. `_wisp_lights` (before `_torch_lights`, leaving the torches some of the 32 point lights) gives each
  `WISPLIGHT_R` (110), cool; overlay `_draw_wisplights` draws a little breathing orb with motes. None in space.
- Test: `_test_lights` (tests/building.gd, section "lights"; in the full run after `_test_remove`): a floor and a
  ceiling up in open air, a lantern hung (its flame cells, its wider light), a torch stood, Wisplight hung, put out,
  ten kept of twelve; the lantern taken up a torch; and the workshop mixes (below). Picture `lights_night.png`.

## Letting go of what you carry (27 Nov, user: "no way to destroy unwanted inventory items", "or just drop them")
- Shift + right-click a slot in the open satchel (materials, and torches, doors, furniture and workshops under "To set
  down"): ui `_ask_discard` sets `_discard`, and `_discard_bar` at the satchel's top offers 1 / 10 / 100 / half / all
  or keep. main `discard(what, m, fname, sk, n)` takes them away (they unravel into wisp-light, "fizzle"), clears the
  hand if it was holding the last one, counts `stats_discarded`. Closing the satchel drops the question. Test: in
  `_test_inworld` ("discard").

## What F will use (27 Nov, user: "something that highlights whatever you are going to select when you press f and
maybe a way to cycle through nearby objects")
- main `f_list` (`_f_gather`, refreshed every 4 ticks by `_f_refresh`): what's in reach in the order F tries things,
  so its first is what F does by itself: the skiff, a chest, a mystery's stone/pillar/lens (mystery `near_pos`,
  `near_name`), the folk (nearest first), workshops, doors; in the pocket the arch, the Isle Heart and its workshops.
  Not in space. overlay `_draw_f_target` brackets `f_target()` in pulsing gold and names it ("F  Open the chest"),
  with "Z: next 2/3" when there's more than one. Z (`f_cycle`) sets `f_pick` (its key, `_f_key`); F then uses that one
  (`_f_use`: towns `talk(m, pick)`, workshops `interact(m, pick)`, `_try_open_chest(pick)`, `_set_door`) until you walk
  out of its reach. A bed (home) is listed too (28 Nov; user: "the bed isnt highlighting for pressing f on it. the
  door near the bed is highlighted and when i press f the bed activates"): `_bed_look` asks for the cells round you
  (`gpu.request_rect`) every few ticks and `_bed_in` finds the nearest bed in them; it comes before the doors when
  within 12 cells, as F tries it, or with no door in reach within 26. Tested in the home check ("F's bracket on it"). Test: in
  `_test_inworld` ("F highlight", picture `f_highlight.png`).

## Taking back what you built (27 Nov)
- Anything built (a block laid, a back wall) of hardness `BUILT_SOFT` (2) or less comes away whatever the staff:
  brush.comp `powF`/`powB`, main `remove_cells` (user: "i crafted brick ... i cannot use the right click gather or
  unmake to remove it").
