// (shared with moves2.js) The code-drawn Brambelthorn's attacks (user, 28 Nov: "his bullet that he shoots from his cannon is a bit small,
// and the thorns look a little basic"). Every frame he's drawn fresh from his skeleton (treant2.js), so arms and
// legs swing without any picture being turned. Effects are drawn by code too:
//   rose smash   a crouch, a leap with the rose raised, down rose-first: a ring of force, earth and petals thrown up
//   rose cannon  the rose levelled and spinning, light gathering into it, then a big bolt: a burning rose-bud of
//                light with petals peeling off it in a trail
//   root burst   a stamp, and braided thorny roots tear up out of the ground one after another, sap glowing in
//                their cracks, then sink back
//   roar         head back, arms flung wide, the heart blazing, rings of force and a fall of red leaves
const T = require("./treant2.js");
// moves2: his walk, the petal storm and the thorn spit (agreed 28 Nov, "yes we can add that")
const { P, GLOW, CRIM, BARK } = T;
const W = 250, H = 160, GY = 152, BX = 24, BY = GY - 76, PAD = 24;
const BG = [28, 24, 36], GROUND = [[52, 36, 32], [72, 50, 40], [96, 70, 52], [120, 92, 66]];
const ease = (u) => P.ease.sine(Math.max(0, Math.min(1, u)));
const lerp = (a, b, u) => a + (b - a) * u;
const mix = (a, b, u) => { const o = {}; for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) o[k] = lerp(a[k] || 0, b[k] || 0, u); return o; };
let seed = 7;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
let SCROLL = 0;
function scene() {
  const b = new P.Buf(W, H); b.clear(BG);
  for (let y = GY; y < H; y++) for (let x = 0; x < W; x++) b.pset(x, y, GROUND[y === GY ? 3 : y === GY + 1 ? 2 : ((x + SCROLL) * 7 + y * 3) % 6 === 0 ? 0 : 1]);
  return b;
}
const blend = (b, x, y, c, a) => {
  x = Math.round(x); y = Math.round(y);
  if (x < 0 || y < 0 || x >= b.w || y >= b.h || a <= 0) return;
  const o = P.unpack(b.px[y * b.w + x]), cc = typeof c === "number" ? P.unpack(c) : c;
  b.pset(x, y, [o[0] + (cc[0] - o[0]) * Math.min(1, a), o[1] + (cc[1] - o[1]) * Math.min(1, a), o[2] + (cc[2] - o[2]) * Math.min(1, a)]);
};
const glow = (b, cx, cy, r, c, a) => {
  for (let y = Math.floor(cy - r); y <= cy + r; y++) for (let x = Math.floor(cx - r); x <= cx + r; x++) {
    const d = Math.hypot(x + 0.5 - cx, y + 0.5 - cy) / r;
    if (d < 1) blend(b, x, y, c, a * Math.pow(1 - d, 1.5));
  }
};
const stamp = (b, img, ox, oy) => { for (let y = 0; y < img.h; y++) for (let x = 0; x < img.w; x++) { const c = img.px[y * img.w + x]; if (c >>> 24) b.pset(ox + x, oy + y, c); } };
const frames = [], delays = [];
const add = (b, d = 70) => { frames.push(b); delays.push(d); };
// a frame: him in a pose (lifted by `lift`), effects drawn behind and in front, a shake
function frame(pose, opt = {}) {
  const b = scene(), sh = opt.shake || 0;
  const sx = sh ? Math.round((rnd() * 2 - 1) * sh) : 0, sy = sh ? Math.round((rnd() * 2 - 1) * sh * 0.6) : 0;
  if (opt.back) opt.back(b);
  // facing left: drawn the other way round (rose arm near) and mirrored; turned to the right the rose arm is far
  let img = T.draw({ ...pose, roseFar: !opt.flip && (pose.side || 0) > 0.5 }, { w: 84, h: 80, ground: 76, pad: PAD });
  if (opt.flip) { const o = new P.Buf(img.w, img.h); for (let y = 0; y < img.h; y++) for (let x = 0; x < img.w; x++) o.px[y * img.w + (img.w - 1 - x)] = img.px[y * img.w + x]; o.rose = img.rose; o.heart = img.heart; o.mouth = img.mouth; img = o; }
  stamp(b, img, BX - PAD + sx, BY - PAD + sy - (opt.lift || 0));
  if (opt.front) opt.front(b, img, BX - PAD + sx, BY - PAD + sy - (opt.lift || 0));
  return b;
}
const idle = (n) => { for (let i = 0; i < n; i++) add(frame({ dy: i % 2, heat: 0.1 * (i % 2) }), 110); };
// a petal: a little pointed crimson shape, turned by `a`
function petal(b, x, y, a, k = 3) {
  const c = Math.cos(a), s = Math.sin(a);
  for (const [u, v, kk] of [[0, 0, k], [1, 0, k + 1], [-1, 0, k - 1], [2, 0, k + 2], [0, 1, k - 2]]) {
    const px = Math.round(x + u * c - v * s), py = Math.round(y + u * s + v * c);
    if (px >= 0 && py >= 0 && px < W && py < H) b.pset(px, py, CRIM[Math.max(0, Math.min(5, kk))]);
  }
}


// ---------------- the walk: a heavy lumbering stride, the body rolling over each planted leg, arms swinging against
// the legs; a foot lifts as its leg swings forward
const walkPose = (p, x) => ({
  // turned sideways (side 1): both legs swing round the line straight down, passing each other, the swinging one
  // with its knee bent and its foot lifted; the far leg (his right) behind the near one
  side: 1, dx: x, dy: 1 - 1.6 * Math.abs(Math.cos(p)), torso: 0.08 + 0.04 * Math.sin(p * 2),
  legF: -0.5 * Math.sin(p), shinF: 0.9 * Math.max(0, Math.cos(p)),
  legB: 0.5 * Math.sin(p), shinB: 0.9 * Math.max(0, -Math.cos(p)),
  armB: -0.35 * Math.sin(p), handB: -0.15 * Math.sin(p), armF: 0.3 * Math.sin(p), roseF: 0.45,   // (the rose hangs pointing down as he walks)   // (each arm against its own leg) head: 0.05 * Math.sin(p * 2),
});
idle(2);
for (let i = 1; i <= 5; i++) add(frame({ side: i / 5, dy: 0 }), 70);     // turning to walk
for (let i = 0; i < 32; i++) { SCROLL = Math.round(i * 2.6); add(frame(walkPose(i / 8 * Math.PI * 2, 0), {}), 90); }
// turning round through facing you, and walking back the other way
for (let i = 1; i <= 5; i++) add(frame({ side: 1 - i / 5 }), 70);
for (let i = 1; i <= 5; i++) add(frame({ side: i / 5 }, { flip: true }), 70);
for (let i = 0; i < 24; i++) { SCROLL = Math.round(83 - i * 2.6); add(frame(walkPose(i / 8 * Math.PI * 2, 0), { flip: true }), 90); }
SCROLL = 0;
for (let i = 1; i <= 5; i++) add(frame({ side: 1 - i / 5 }, { flip: true }), 70);     // turning back to face you
idle(3);
// a strip of one stride for checking the legs
P.save(P.sheet(Array.from({ length: 8 }, (_, i) => ({ buf: T.draw(walkPose(i / 8 * Math.PI * 2, 0), { pad: 6 }), label: '' + i })), { cols: 8, scale: 3 }), '/home/claude/codixel-work/walk2_strip.png');

// ---------------- the petal storm: the rose raised and spun, then flung out into a whirlwind of petals that
// sweeps across the ground away from him, glowing at its heart
{
  const raise = { armF: -1.2, roseF: -0.4, torso: -0.08, head: -0.1, heat: 0.4 };
  const fling = { armF: -0.2, roseF: 0.2, torso: 0.18, head: 0.1, heat: 0.9, dx: 3 };
  for (let i = 1; i <= 6; i++) add(frame(mix({}, raise, ease(i / 6)), {}), 70);
  for (let i = 0; i < 10; i++) add(frame({ ...raise, spin: i * 0.7, heat: 0.4 + i * 0.06 }, {
    front: (b, img, ox, oy) => {
      const rx = ox + img.rose.x, ry = oy + img.rose.y;
      glow(b, rx, ry, 12 + i, GLOW[2], 0.35);
      for (let k = 0; k < 8; k++) { const a = i * 0.9 + k * 0.785, r = 14 - i; petal(b, rx + Math.cos(a) * r, ry + Math.sin(a) * r * 0.8, a + 1.6, 3); }
    },
  }), 60);
  for (let i = 1; i <= 3; i++) add(frame(mix(raise, fling, ease(i / 3)), { shake: 1 }), 50);
  const ps = Array.from({ length: 130 }, () => ({ h: rnd(), a: rnd() * 6.28, k: 2 + Math.floor(rnd() * 3), w: 0.8 + rnd() * 0.5 }));
  for (let t = 0; t < 24; t++) add(frame({ ...fling, heat: 0.9 - t * 0.02 }, {
    front: (b, img, ox, oy) => {
      const cx = ox + img.rose.x + 14 + t * 6.0, top = GY - 74, fade = t > 18 ? (24 - t) / 6 : 1;
      // the column's glow, then its petals whirling round it, wider at the top
      for (let y = top; y < GY; y += 2) glow(b, cx + Math.sin(y * 0.15 + t) * 2, y, 6 + (GY - y) * 0.2, GLOW[1], 0.1 * fade);
      for (const q of ps) {
        if (rnd() > fade) continue;
        const y = GY - 2 - q.h * 72, r = (4 + q.h * 24) * q.w, a = q.a + t * 0.9 * (1.4 - q.h * 0.6);
        const x = cx + Math.cos(a) * r + Math.sin(y * 0.15 + t) * 2;
        petal(b, x, y + Math.sin(a) * 1.5, a + 1.6, Math.sin(a) > 0 ? q.k + 1 : q.k - 1);
        if (q.w > 1.1) petal(b, x + Math.cos(a + 1.6), y + 1 + Math.sin(a) * 1.5, a + 1.6, q.k);    // (the bigger ones)
      }
      // earth kicked up at its foot
      for (let k = 0; k < 6; k++) b.pset(Math.round(cx - 6 + k * 2 + Math.sin(t + k) * 2), GY - 1 - ((t + k) % 3), GROUND[2 + (k % 2)]);
    },
  }), 60);
  for (let i = 1; i <= 5; i++) add(frame(mix(fling, {}, ease(i / 5)), {}), 80);
  idle(3);
}

// ---------------- the thorn spit: the head drawn back, the heart flaring, then thrown forward to spit a fan of
// thorns from the mask's mouth that arc down toward you, with a spray of glowing sap
{
  const back = { head: -0.45, torso: -0.14, armB: 0.2, armF: -0.2, heat: 0.6, dx: -1 };
  const spit = { head: 0.4, torso: 0.16, armB: -0.15, armF: 0.15, heat: 0.2, dx: 3 };
  for (let i = 1; i <= 6; i++) add(frame(mix({}, back, ease(i / 6)), {
    front: (b, img, ox, oy) => glow(b, ox + img.mouth.x, oy + img.mouth.y, 3 + i * 0.6, GLOW[3], 0.5),
  }), 75);
  for (let i = 1; i <= 2; i++) add(frame(mix(back, spit, i / 2), { shake: 1 }), 50);
  const probe = T.draw(spit, { w: 84, h: 80, ground: 76, pad: PAD });
  const mx = BX - PAD + probe.mouth.x, my = BY - PAD + probe.mouth.y;
  const darts = [-0.42, -0.24, -0.06, 0.12, 0.3].map((a, k) => ({ vx: Math.cos(a) * (4.6 + k * 0.15), vy: Math.sin(a) * 4.6, x: mx + 2, y: my, k }));
  const sap = Array.from({ length: 10 }, () => ({ x: mx + 2, y: my, vx: 1 + rnd() * 2.5, vy: -1 + rnd() * 2 }));
  for (let t = 0; t < 22; t++) add(frame(t < 6 ? spit : mix(spit, {}, ease((t - 6) / 16)), {
    front: (b) => {
      if (t < 3) glow(b, mx + 3, my, 7 - t * 2, GLOW[3], 0.8);
      for (const s of sap) { if (t < 8) { blend(b, s.x + s.vx * t, s.y + s.vy * t + 0.2 * t * t, GLOW[3], 1 - t / 8); } }
      for (const d of darts) {
        const x = d.x + d.vx * t, y = d.y + d.vy * t + 0.09 * t * t, vy = d.vy + 0.18 * t, a = Math.atan2(vy, d.vx);
        if (y >= GY - 1) { // stuck in the ground, quivering
          const gx = d.x + d.vx * ((-d.vy + Math.sqrt(d.vy * d.vy + 0.36 * (GY - 1 - d.y))) / 0.18);
          for (let k = 0; k < 6; k++) { b.pset(Math.round(gx - k * 0.8), GY - 1 - k, CRIM[k < 2 ? 1 : k < 4 ? 3 : 1]); if (k > 0 && k < 5) b.pset(Math.round(gx - k * 0.8) + 1, GY - 1 - k, CRIM[0]); }
          continue;
        }
        for (let k = 0; k < 11; k++) {        // a dart: a pale point, a crimson body two pixels thick, a dark butt; a trail
          const px = x - Math.cos(a) * k, py = y - Math.sin(a) * k;
          if (k < 8) {
            b.pset(Math.round(px), Math.round(py), k === 0 ? T.P.col([248, 220, 214]) : CRIM[k < 3 ? 5 : k < 6 ? 3 : 1]);
            if (k > 1 && k < 7) b.pset(Math.round(px - Math.sin(a)), Math.round(py + Math.cos(a)), CRIM[k < 4 ? 2 : 0]);
          } else blend(b, px, py, GLOW[2], 0.5 - (k - 8) * 0.15);
        }
      }
    },
  }), 55);
  idle(3);
}
require("fs").writeFileSync("/mnt/user-data/outputs/brambelthorn_code_moves2.gif", P.gif(frames, { delay: delays, scale: 3 }));
const pick = [12, 30, 52, 70].filter((i) => i < frames.length);
P.save(P.sheet(pick.map((i) => ({ buf: frames[i], label: "" + i })), { cols: 2, scale: 3 }), "/home/claude/codixel-work/moves2_sheet.png");
console.log(frames.length, "frames");
