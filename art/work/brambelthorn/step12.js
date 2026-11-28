const P = require("/home/claude/mankidev/codixel/core/pixel.js");
const ref = P.load(process.argv[3] || "ref.png");
const tag = process.argv[4] || "";
// 1. the background: a plain light grey from the edges inward; the title and its flourish (top left) and the
// fallen leaves on the floor are not part of him: keep only the biggest connected body
let cut = P.removeBg(ref, { tol: 34, flood: false, erode: 1 });
// (the glow in his heart and the rose is pale but strongly coloured: never background)
for (let i = 0; i < cut.w * cut.h; i++) { if (cut.px[i] >>> 24) continue; const c = P.unpack(ref.px[i]); if (Math.max(c[0], c[1], c[2]) - Math.min(c[0], c[1], c[2]) > 45) cut.px[i] = ref.px[i]; }
// the floor's soft shadow under his roots: greyish, low saturation, in the bottom strip
for (let y = Math.floor(cut.h * 0.88); y < cut.h; y++) for (let x = 0; x < cut.w; x++) { const i = y * cut.w + x, c = P.unpack(cut.px[i]); if (!(cut.px[i] >>> 24)) continue; const mx = Math.max(c[0], c[1], c[2]), mn = Math.min(c[0], c[1], c[2]); if ((mx - mn < 30 && mx > 120) || (mx > 0 && (mx - mn) / mx < 0.28)) cut.px[i] = 0; }
// drop the title block (the first picture only)
if (!tag) for (let y = 0; y < 110; y++) for (let x = 0; x < 330; x++) cut.px[y * cut.w + x] = 0;
// keep the largest connected piece (and pieces touching it within 3 px: the hanging flowers, thorns)
{
  const W = cut.w, H = cut.h, lab = new Int32Array(W * H), sizes = [0];
  let n = 0;
  for (let i = 0; i < W * H; i++) {
    if (!(cut.px[i] >>> 24) || lab[i]) continue;
    n++; let sz = 0; const st = [i]; lab[i] = n;
    while (st.length) { const j = st.pop(); sz++; const x = j % W, y = (j / W) | 0;
      for (let dy = -3; dy <= 3; dy++) for (let dx = -3; dx <= 3; dx++) { const xx = x + dx, yy = y + dy; if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue; const k = yy * W + xx; if ((cut.px[k] >>> 24) && !lab[k]) { lab[k] = n; st.push(k); } } }
    sizes.push(sz);
  }
  let best = 1; for (let k = 1; k <= n; k++) if (sizes[k] > sizes[best]) best = k;
  for (let i = 0; i < W * H; i++) if (lab[i] !== best) cut.px[i] = 0;
}
cut = P.trim(cut, 2);
P.save(cut, "1_cut" + tag + ".png");
// 2. into pixels: quantize at full size, then shrink keeping the most common colour per cell (so the eyes and
// the heart's glow stay sharp), clean strays and the silhouette
const want = parseInt(process.argv[2] || "64");
const sm = P.load("1_cut" + tag + "_smooth.png");
const q = P.quantize(sm, 18, { dither: false });
let small = P.resize(q.buf, Math.round(want * cut.w / cut.h), want, { mode: true, alpha: 0.3 });
small = P.cleanup(small, { tol: 20 });
small = P.smoothEdge(small);
P.save(small, `2_pixels${tag}_${want}.png`);
const sh = P.sheet([{ buf: ref, label: "REFERENCE", scale: 1 }, { buf: cut, label: "1 CUT OUT" }, { buf: small, label: "2 PIXELS " + want, scale: 8 }], { fit: 520 });
P.save(sh, "steps.png");
console.log(cut.w, cut.h, small.w, small.h, P.colorCount(small).length);
