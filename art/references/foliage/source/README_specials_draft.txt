SPECIAL FOLIAGE — PACKAGER NOTES

Native plants: Daybloom 9×9, Dandelion 13×13, Glow Bellflower 9×11. Each has four
frames. The open Daybloom splays seven pixels across around an exposed cream
center. Bellflower has a narrow neck, flared lower rim and pale clapper. draw_specials.py exports ANIMATIONS records, the common 15-color palette,
render_frame(asset_id,index) returning an L-mode ID image, and optional
render_indexed/render/decode helpers. Index 0 is transparent; all colored pixels
are fully opaque. No ground tiles, gradients, external haze or blurred glow.

ROOTS AND GEOMETRY
Root pixels are Daybloom [4,8], Dandelion [6,12], Bellflower [4,10]. The coordinate
is opaque and unchanged in all four frames, on the bottom row. Pixel-edge anchors
are [4.5,9], [6.5,13], [4.5,11]. Daybloom and bellflower are single connected
silhouettes. Bellflower’s silhouette and planted stem are identical across its
four pulse frames; only interior palette IDs change.

Dandelion retains its attached stem and rosette throughout. Only release frames
1 and 2 (zero-based) contain detached seeds: two and three clusters respectively.
SEED_COMPONENTS lists every exact cluster. Each seed has two cream tuft pixels
and one attached tan stalk pixel. Full-puff and spent frames have no detached parts.

PLAYBACK
Daybloom: closed bud, part open, nearly open, fully open. Dawn moves forward; dusk
uses the reverse order. Hold both endpoints. Runtime playback is not a continuous
loop. Inspection durations are 300/250/250/300 ms.

Dandelion: full puff, release begins, seeds spread, spent head. Trigger once and
hold the spent head. Regrowth belongs to the game. Inspection exposures are
500/160/240/500 ms; the final pose remains held after the one-shot ends.

Bellflower: low, medium rising, bright, medium falling. Inspection pace is 400 ms
per pose (a 1.6-second cycle). The game enables this pulse at night. The art uses daylight colors from
the shared palette, without a baked night overlay or blurred glow.

All timings are chosen adjustable inspection defaults. No actual day/night clock,
trigger system, regrowth, particle physics or other gameplay integration is included.
A Daybloom GIF may open/hold/close/hold for review; Dandelion GIFs should omit the
loop extension and remain on spent; Bellflower can loop.

Approved packaging paths: animations/{asset}/{asset}_01.png through _04.png,
strips/{asset}.png and previews/{asset}.gif. The batch packager supplies the final
atlas, assets.json, animation_spec.json and consolidated README.
