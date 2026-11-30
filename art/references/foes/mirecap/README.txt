MIRECAP CREATURES — SPORE PUFF AND MYCELITE

22 unique native PNG poses. All face right and use binary transparent backgrounds.
Spore Puff:13 frames,12x12 each. Mycelite:9 frames,10x12 each.
The existing rooted Spore Puff foliage is a separate asset and is unchanged.

ROW-BASED GAME SHEETS
spore_puff_sheet_48x72.png:4columns,6rows,12x12cells,zero margins/spacing.
Rows: idle2,walk4,windup2,burst2,recover1,sleep2. Eleven unused cells are transparent.
mycelite_sheet_20x72.png:2columns,6rows,10x12cells,zero margins/spacing.
Rows: idle2,croak2,crouch1,hop2,mouth_open1,sleep1. This preserves the frog row layout.
Unused Mycelite cells: zero-based rows2,4,5 at column1.
Spit is the display name/alias for mouth_open. Asleep is the display name/alias for sleep.

FILES
native/:all22 exact individual PNGs.
strips/:one horizontal native strip for each of12 states.
animation_spec.json:row rectangles, origins, state order, aliases, mouth attachment and motion mapping.
assets.json / atlas.png:alternative packed atlas with two transparent gutter pixels.
indexed/:L-mode integer palette-ID data images. Decode through palette.json;0 is transparent.
viewer.html:offline animation viewer with nearest-neighbor zoom, stepping and replay.
mirecap_creatures_preview.png / contact.png / previews/:enlarged inspection images and GIFs.
source/:editable exact pixel maps, contract, design-reference prompts and standalone renderer.

REGISTRATION AND PLAYBACK
Stable logical origins are pixel-edge coordinates: Spore Puff[6,12];Mycelite[5,12].
Ground pixel row is11. Foot positions may change within each fixed native cell.
Mycelite hop_01=rising;hop_02=falling. The game selects them from real motion.
Crouch,spit,recover and sleep holds/transitions remain controlled by gameplay.
Loop previews are for idle,walking,croak and two-frame sleep breathing.
Wind-up and burst previews run their listed phases and hold the last; the game selects the next state.
preview_ms are chosen adjustable review timings, not supplied combat/AI timings.
Mycelite spit has an authored mouth attachment. Its projectile/cloud is emitted separately by the game.
Spore Puff burst poses include a small intentional native spore cloud; gameplay effects remain external.
Only those burst poses allow disconnected components. Creature body,eyes,spots andfeet stay attached.

REBUILD NATIVE ART
With Python3 and Pillow: python3 source/render_native.py --out rebuilt_native

Validation checks exact source dimensions/palette/alpha/connectivity, ground contact, atlas crops and ZIP contents.
Preview backgrounds and labels never enter native PNGs.
