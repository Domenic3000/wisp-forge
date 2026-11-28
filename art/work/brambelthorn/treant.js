// Brambelthorn drawn by code at the guardians' own scale (user, 28 Nov: "what would it look like if you make this
// same look of boss your best with code at the original scale?"): no picture turned into pixels, only Codixel's
// tools: bodies of rounded parts melted together and lit from one light (P.solid), hue-shifted ramps (P.hueRamp),
// bands with dither only where they meet, then a rim of light and a two-colour outline. About 64 tall with his
// antlers (the old Bramblehorn's frame was about 60), facing right, three-quarters like the side views.
const P = require("/home/claude/mankidev/codixel/core/pixel.js");
const W = 72, H = 70, G = 66;                         // canvas, and the ground row
const buf = new P.Buf(W, H);
const ramp = (hue, sat, light, n = 6, shift = 40) => P.hueRamp(n, { hue, sat, light, shift });
// (hand-set ramps: P.hueRamp's light end swung the bark to olive; these lean violet in shadow and warm in light,
// as Codixel says, but stay brown)
const C = (a) => a.map(P.col);
const BARK = C([[36, 20, 24], [64, 38, 34], [98, 60, 46], [136, 88, 62], [176, 122, 84], [210, 158, 112]]);
const BARK_FAR = C([[26, 14, 20], [48, 28, 28], [72, 44, 38], [100, 64, 50], [130, 88, 64], [156, 112, 80]]);
const MOSS = C([[40, 44, 20], [74, 78, 28], [110, 108, 34], [148, 140, 48], [180, 170, 72]]);
const CRIM = C([[48, 8, 30], [86, 14, 46], [130, 22, 64], [174, 34, 82], [214, 64, 108], [240, 120, 146]]);
const GLOW = [P.col([170, 20, 90]), P.col([226, 50, 140]), P.col([255, 110, 190]), P.col([255, 190, 230]), P.col([255, 240, 250])];
const SOFT = { k: 1.0, ambient: 0.22 };
const put = (x, y, c) => { if (x >= 0 && y >= 0 && x < W && y < H) buf.pset(x, y, c); };
const has = (x, y) => x >= 0 && y >= 0 && x < W && y < H && (buf.px[y * W + x] >>> 24);

// a vine band wrapping a limb: a slanted stripe across it, two or three pixels wide, moss lit on its upper edge
function band(ax, ay, bx, by, t, r, slant = 0.6) {
  const dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy), ux = dx / L, uy = dy / L;
  const cx = ax + dx * t, cy = ay + dy * t;
  for (let y = Math.floor(cy - r - 3); y <= cy + r + 3; y++) for (let x = Math.floor(cx - r - 3); x <= cx + r + 3; x++) {
    if (!has(x, y)) continue;
    const px = x + 0.5 - cx, py = y + 0.5 - cy, along = px * ux + py * uy, across = -px * uy + py * ux;
    if (Math.abs(across) > r + 0.6) continue;
    const off = along - across * slant;
    if (Math.abs(off) > 1.3) continue;
    const k = off < -0.5 ? 4 : off > 0.6 ? 1 : 2 + (across < 0 ? 1 : 0);
    put(x, y, MOSS[k]);
  }
}
// bark grain: a darker line running along a limb, a pixel in from its shaded side
function grain(ax, ay, bx, by, off, col) {
  const n = Math.ceil(Math.hypot(bx - ax, by - ay));
  const L = Math.hypot(bx - ax, by - ay), nx = -(by - ay) / L, ny = (bx - ax) / L;
  for (let i = 1; i < n - 1; i++) {
    const t = i / n, x = Math.round(ax + (bx - ax) * t + nx * off), y = Math.round(ay + (by - ay) * t + ny * off);
    if (has(x, y) && (i % 5) !== 0) put(x, y, col);
  }
}
// a root foot: roots splaying from the ankle to the ground, thick to thin
function roots(fx, fy, spread, cols, far) {
  const prims = [P.cap(fx, fy - 6, fx, fy, 3.4, 3.8)];
  for (const [ex, lift] of spread) prims.push(P.cap(fx, fy - 1, fx + ex, G - lift, 2.4, 0.7));
  P.solid(buf, prims, cols, SOFT);
}
// a pointed leaf: dark at its root, lighter to its point, a midrib a step lighter
function leaf(ax, ay, bx, by, w0) {
  const L = Math.hypot(bx - ax, by - ay), ux = (bx - ax) / L, uy = (by - ay) / L;
  for (let y = Math.floor(Math.min(ay, by) - w0 - 1); y <= Math.max(ay, by) + w0 + 1; y++)
    for (let x = Math.floor(Math.min(ax, bx) - w0 - 1); x <= Math.max(ax, bx) + w0 + 1; x++) {
      const px = x + 0.5 - ax, py = y + 0.5 - ay, t = (px * ux + py * uy) / L, d = -px * uy + py * ux;
      if (t < 0 || t > 1) continue;
      const hw = w0 * Math.sin(Math.PI * Math.min(1, 0.25 + t)) * (1 - t * 0.85);
      if (Math.abs(d) > hw) continue;
      let k = P.band(0.35 + 0.55 * t, 5, x, y, 0.25);
      if (d > 0.5) k = Math.max(0, k - 1);
      if (Math.abs(d) < 0.5) k = Math.min(5, k + 1);
      put(x, y, CRIM[k]);
    }
}
// a claw: curving on from a fingertip, crimson from root to a pale point
function claw(pts) {
  const n = pts.length - 1;
  for (let i = 0; i < n; i++) {
    const [x0, y0] = pts[i], [x1, y1] = pts[i + 1];
    const steps = Math.ceil(Math.hypot(x1 - x0, y1 - y0) * 2);
    for (let s = 0; s <= steps; s++) {
      const t = (i + s / steps) / n, x = x0 + (x1 - x0) * s / steps, y = y0 + (y1 - y0) * s / steps;
      put(Math.round(x), Math.round(y), t > 0.85 ? P.col([248, 206, 196]) : CRIM[Math.min(5, 1 + Math.floor(t * 4))]);
      if (t < 0.3) put(Math.round(x) + 1, Math.round(y), CRIM[1]);
    }
  }
}
// antlers: a beam that climbs and bends, tines off it, two pixels thick at the root
function antler(pts, tines) {
  for (let i = 0; i < pts.length - 1; i++) {
    const [x0, y0] = pts[i], [x1, y1] = pts[i + 1], steps = Math.ceil(Math.hypot(x1 - x0, y1 - y0) * 2);
    for (let s = 0; s <= steps; s++) {
      const x = Math.round(x0 + (x1 - x0) * s / steps), y = Math.round(y0 + (y1 - y0) * s / steps);
      put(x, y, BARK[i === 0 ? 3 : 4]);
      if (i === 0) put(x + 1, y, BARK[1]);
    }
  }
  for (const [[x0, y0], [x1, y1]] of tines) {
    const steps = Math.ceil(Math.hypot(x1 - x0, y1 - y0) * 2);
    for (let s = 0; s <= steps; s++) put(Math.round(x0 + (x1 - x0) * s / steps), Math.round(y0 + (y1 - y0) * s / steps), s === steps ? BARK[5] : BARK[3]);
  }
}

// ---- back: the far leg and the clawed arm (behind the body, in its shadow)
roots(20, 60, [[-9, 0], [-5, -1], [3, -1], [7, 0]], BARK_FAR, true);
P.solid(buf, [P.cap(27, 37, 22, 49, 4.2, 3.4), P.cap(22, 49, 20, 58, 3.4, 3.4)], BARK_FAR, SOFT);
band(27, 37, 20, 58, 0.55, 3.6);
P.solid(buf, [P.cap(23, 18, 15, 27, 3.6, 2.8), P.cap(15, 27, 11, 34, 2.8, 2.4), P.ell(10, 36, 3.2, 2.6, 0.4)], BARK_FAR, SOFT);
band(23, 18, 11, 34, 0.42, 3.0);
// fingers raking down and back, each with its claw
const fingers = [[[9, 35], [6, 32], [5, 30]], [[8, 37], [5, 37], [3, 39]], [[9, 38], [7, 41], [6, 43]], [[11, 38], [12, 41], [13, 43]]];
for (const f of fingers) P.solid(buf, [P.cap(f[0][0], f[0][1], f[1][0], f[1][1], 1.3, 1.1), P.cap(f[1][0], f[1][1], f[2][0], f[2][1], 1.1, 0.8)], BARK_FAR, SOFT);
claw([[5, 29], [4, 27], [2, 27], [1, 28]]);
claw([[2, 40], [1, 42], [1, 44], [2, 45]]);
claw([[6, 44], [6, 46], [7, 47], [8, 47]]);
claw([[14, 44], [15, 45], [16, 45], [17, 44]]);

// ---- the body: a deep chest, a narrow waist, the pelvis, mossy shoulders
P.solid(buf, [
  P.ell(31, 23, 8.5, 8.5, 0.15), P.cap(31, 28, 30, 36, 5.2, 4.2), P.ell(30, 37, 5.6, 3.6),
  P.ell(25, 17, 4.6, 3.6, -0.4), P.ell(38, 17, 4.8, 3.6, 0.4),
], BARK, SOFT);
grain(27, 15, 28, 36, 0, BARK[1]);
grain(35, 16, 33, 36, 0, BARK[1]);
// vines crossing his chest and waist
band(24, 14, 37, 34, 0.55, 6.5, -1.1);
band(37, 14, 25, 34, 0.75, 6.0, 1.1);
// moss on the shoulders
for (const [cx, cy] of [[25, 14], [38, 14]]) for (let y = cy - 2; y <= cy + 1; y++) for (let x = cx - 4; x <= cx + 4; x++)
  if (has(x, y) && !has(x, y - 2) && ((x * 7 + y * 3) % 5) !== 0) put(x, y, MOSS[(y === cy - 2 || !has(x, y - 1)) ? 4 : 2]);
// the heart: a hot core showing through the wood, cracks of light from it
for (let y = 15; y <= 29; y++) for (let x = 26; x <= 38; x++) {
  const dx = (x + 0.5 - 32.5) / 3.4, dy = (y + 0.5 - 22) / 4.4, q = dx * dx + dy * dy;
  if (q > 1 || !has(x, y)) continue;
  if ((x + y) % 4 === 0 && q > 0.55) continue;            // the wood's strands across its edge
  put(x, y, GLOW[Math.min(4, P.band(0.85 * (1 - q), 5, x, y, 0.3))]);
}
for (const [x, y] of [[30, 19], [29, 18], [35, 25], [36, 26], [31, 27], [30, 28]]) put(x, y, GLOW[2]);

// ---- the leaves hanging from his waist, pointed, between his legs
leaf(29, 38, 25, 49, 2.6);
leaf(33, 38, 36, 50, 2.6);
leaf(31, 39, 31, 54, 3.2);

// ---- the near leg
roots(43, 60, [[-8, 0], [-3, -1], [5, -1], [10, 0]], BARK, false);
P.solid(buf, [P.cap(34, 37, 40, 49, 4.6, 3.8), P.cap(40, 49, 43, 58, 3.8, 3.8)], BARK, SOFT);
grain(34, 38, 43, 58, 1.5, BARK[1]);
band(34, 37, 43, 58, 0.3, 4.4);
band(34, 37, 43, 58, 0.72, 4.0);
// thorns on the shins
for (const [x, y, dx] of [[46, 52, 1], [17, 47, -1]]) { put(x, y, CRIM[2]); put(x + dx, y - 1, CRIM[4]); }

// ---- the head: a long wooden mask, a jutting brow, glowing eyes; antlers sweeping up and back
// (the head stands clear of the shoulders on a thinner neck, thrust forward, so it reads as a head)
P.solid(buf, [P.cap(34, 15, 37, 11, 2.4, 2.0)], BARK_FAR, SOFT);
P.solid(buf, [P.ell(38.5, 7.5, 3.8, 4.4, 0.35), P.cap(39.5, 8.5, 44, 12.5, 2.6, 0.8)], BARK, SOFT);
// under the jaw, the neck in the head's shadow
for (const [x, y] of [[36, 12], [37, 12], [38, 12], [36, 13], [37, 13]]) if (has(x, y)) put(x, y, BARK_FAR[0]);
// the brow: a ridge of lit bark over two dark sockets, the eyes glowing in them; a dark line for the mouth
for (const [x, y] of [[38, 5], [39, 5], [40, 5], [41, 6]]) put(x, y, BARK[5]);
for (const [x, y] of [[38, 7], [39, 7], [41, 8], [42, 8], [38, 8]]) put(x, y, BARK[0]);
put(39, 7, GLOW[3]); put(42, 8, GLOW[2]);
for (const [x, y] of [[40, 11], [41, 11], [42, 12]]) put(x, y, BARK[0]);
antler([[37, 4], [35, 2], [33, 1], [31, 0]], [[[35, 2], [35, 0]], [[33, 1], [30, 2]]]);
antler([[40, 3], [42, 1], [45, 1], [47, 0]], [[[43, 1], [43, 0]], [[45, 1], [47, 3]]]);
for (const [x, y] of [[39, 3], [37, 3]]) put(x, y, CRIM[3]);           // the crown of thorns between them

// ---- the rose arm, in front: upper arm, forearm wrapped in vines, the bloom for a fist
P.solid(buf, [P.cap(38, 18, 46, 25, 4.2, 3.6), P.cap(46, 25, 52, 31, 3.8, 3.6)], BARK, SOFT);
grain(38, 19, 52, 31, -1.5, BARK[1]);
band(38, 18, 52, 31, 0.55, 4.0, 0.3);
band(38, 18, 52, 31, 0.82, 4.0, 0.3);
// the rose: rings of pointed petals round a hot core
{
  const cx = 57.5, cy = 36.5, R = 8.5;
  for (let y = Math.floor(cy - R - 2); y <= cy + R + 2; y++) for (let x = Math.floor(cx - R - 2); x <= cx + R + 2; x++) {
    const dx = x + 0.5 - cx, dy = y + 0.5 - cy, r = Math.hypot(dx, dy), th = Math.atan2(dy, dx), light = -0.22 * (dx + dy) / R;
    let k = -1;
    if (r < 1.2) { put(x, y, GLOW[4]); continue; }
    if (r < 2.3) { put(x, y, GLOW[3]); continue; }
    if (r < 4.2) {
      const sp = Math.sin(th * 2 + r * 2.0);
      k = P.band(0.62 + 0.12 * sp + light, 6, x, y, 0.3); if (sp < -0.7) k = Math.max(0, k - 2);
    } else {
      const ring = r < 6.2 ? [6, 0.5, 0.55, 3.2, 7.2] : [7, 0.0, 0.48, 5.0, R + 1.6];
      const [n, rot, wd, r0, r1] = ring, kk = Math.round((th - rot) / (2 * Math.PI / n)), d = th - rot - kk * 2 * Math.PI / n;
      const t = (r - r0) / (r1 - r0), half = wd * (1 - Math.pow(Math.max(0, t), 1.6));
      if (Math.abs(d) > half || t > 1) continue;
      k = P.band((ring[0] === 7 ? 0.22 : 0.4) + 0.48 * t + light - 0.08 * d / half, 6, x, y, 0.3);
      if (Math.abs(d) > half * 0.78) k = Math.max(0, k - 1);
    }
    put(x, y, CRIM[Math.max(0, Math.min(5, k))]);
  }
  for (const [x, y] of [[56, 35], [57, 36], [58, 37]]) put(x, y, GLOW[4]);       // a crack of light through the core
  for (const [x, y, c] of [[61, 27, 2], [62, 26, 4], [65, 33, 2], [66, 32, 4]]) put(x, y, CRIM[c]);   // thorns
}

// ---- the finish: a rim of light on the edges toward it, then the two-colour outline from his own bark
const all = [...BARK, ...BARK_FAR, ...MOSS];
let out = P.rimLight(buf, BARK);
out = P.rimLight(out, BARK_FAR);
out = P.rimLight(out, MOSS);
out = P.selout(out, BARK[2], P.col([26, 14, 18]));
P.save(out, "/home/claude/codixel-work/code_treant.png");
module.exports = out;
console.log(out.w, out.h);
