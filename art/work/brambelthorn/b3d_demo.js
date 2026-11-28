// the 3D test's preview: him turning all the way round, then walking right and left, beside the drawn version
const B = require("./b3d.js"), T = require("./treant2.js"), P = require("/home/claude/mankidev/codixel/core/pixel.js");
const frames = [], delays = [];
const W = 220, H = 104, BG = [28, 24, 36];
const place = (b, img, ox, oy) => { for (let y = 0; y < img.h; y++) for (let x = 0; x < img.w; x++) { const c = img.px[y * img.w + x]; if (c >>> 24) b.pset(ox + x, oy + y, c); } };
const flip = (b) => { const o = new P.Buf(b.w, b.h); for (let y = 0; y < b.h; y++) for (let x = 0; x < b.w; x++) o.px[y * b.w + (b.w - 1 - x)] = b.px[y * b.w + x]; return o; };
function scene(img3, img2) {
  const b = new P.Buf(W, H); b.clear(BG);
  for (let x = 0; x < W; x++) { b.pset(x, 97, [120, 92, 66]); for (let y = 98; y < H; y++) b.pset(x, y, [72, 50, 40]); }
  place(b, img3, 4, 1);
  if (img2) place(b, img2, 112, 97 - img2.h + 2);
  return b;
}
const walk = (p) => ({ legR: -0.5 * Math.sin(p), kneeR: 0.9 * Math.max(0, Math.cos(p)), legL: 0.5 * Math.sin(p), kneeL: 0.9 * Math.max(0, -Math.cos(p)),
  armR: 0.3 * Math.sin(p), armL: -0.35 * Math.sin(p), dy: 1 - 1.6 * Math.abs(Math.cos(p)), torso: 0.08 });
const walk2 = (p) => ({ side: 1, legF: -0.5 * Math.sin(p), shinF: 0.9 * Math.max(0, Math.cos(p)), legB: 0.5 * Math.sin(p), shinB: 0.9 * Math.max(0, -Math.cos(p)), armB: -0.35 * Math.sin(p), armF: 0.3 * Math.sin(p), roseF: 0.45, dy: 1 - 1.6 * Math.abs(Math.cos(p)), torso: 0.08 });
// turning all the way round
for (let i = 0; i < 24; i++) { frames.push(scene(B.render({ yaw: (i / 24) * Math.PI * 2 }), null)); delays.push(90); }
// walking right, then left; the drawn version beside it
for (let i = 0; i < 16; i++) { const p = (i / 8) * Math.PI * 2; frames.push(scene(B.render({ yaw: Math.PI / 2, ...walk(p) }), T.draw({ ...walk2(p), roseFar: true }, { pad: 6 }))); delays.push(90); }
for (let i = 0; i < 16; i++) { const p = (i / 8) * Math.PI * 2; frames.push(scene(B.render({ yaw: -Math.PI / 2, ...walk(p) }), flip(T.draw(walk2(p), { pad: 6 })))); delays.push(90); }
require("fs").writeFileSync("/mnt/user-data/outputs/brambelthorn_3d_test.gif", P.gif(frames, { delay: delays, scale: 3 }));
// a still sheet: the 3D turnaround at 8 angles
const fr = [0, 1, 2, 3, 4, 5, 6, 7].map((k) => ({ buf: B.render({ yaw: (k / 8) * Math.PI * 2 }), label: (k * 45) + "deg" }));
P.save(P.sheet(fr, { cols: 8, scale: 3 }), "/mnt/user-data/outputs/brambelthorn_3d_turnaround.png");
console.log(frames.length);
