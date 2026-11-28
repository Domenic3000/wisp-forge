// A preview of Brambelthorn's attacks (user, 28 Nov: "can you generate me a gif of some attacks with the picture
// brambelthorn so i can see it in motion"): the side-view pixels given bones, then four moves, each a wind-up,
// the strike and a recovery, eased in and out:
//   rose smash   the rose raised high, then brought down on the ground in front: a shockwave and flying earth
//   rose cannon  the rose levelled at you, its core swelling with light, then a bolt of pink fire
//   root burst   a stamp of the near foot, and thorny roots spear up out of the ground ahead
//   roar         head thrown back, the heart flaring, rings of force rolling out
const P = require("/home/claude/mankidev/codixel/core/pixel.js");
const spr = P.load("/home/claude/codixel-work/9_d_96.png");
const rig = new P.Rig(spr)
  .bone("hips", null, 40, 60, 40, 54, 2)
  .bone("torso", "hips", 40, 54, 40, 19, 3)
  .bone("head", "torso", 40, 19, 38, 3, 5)
  .bone("leaf", "hips", 41, 60, 42, 76, 4)
  .bone("thighL", "hips", 34, 60, 26, 74, 0)
  .bone("shinL", "thighL", 26, 74, 18, 93, 0)
  .bone("thighR", "hips", 47, 60, 57, 72, 1)
  .bone("shinR", "thighR", 57, 72, 64, 93, 1)
  .bone("armL", "torso", 30, 25, 21, 40, 1)
  .bone("handL", "armL", 21, 40, 8, 50, 1)
  .bone("armR", "torso", 52, 25, 63, 36, 6)
  .bone("rose", "armR", 63, 36, 76, 52, 6)
  .bind({ joint: 2, paint: {
    head: [[22, 0], [62, 0], [58, 19], [28, 19]],
    handL: [[0, 30], [21, 32], [24, 64], [0, 64]],
    rose: [[63, 30], [88, 30], [88, 68], [63, 68]],
    shinL: [[0, 74], [40, 74], [40, 96], [0, 96]],
    shinR: [[40, 72], [88, 72], [88, 96], [40, 96]],
    leaf: [[36, 58], [48, 58], [46, 78], [38, 78]],
  } });

const W = 210, H = 156, GY = 148, OX = 14, OY = GY - 95;    // the scene, its ground row, where he stands
const BG = [30, 26, 38], GROUND = [[58, 40, 34], [78, 54, 42], [96, 70, 52]], PINK = [[200, 40, 120], [250, 110, 180], [255, 220, 240]];
const ease = (u) => P.ease.sine(Math.max(0, Math.min(1, u)));
const lerp = (a, b, u) => a + (b - a) * u;
// a pose between two, every bone's angle (or {a, dx, dy}) mixed
function mix(a, b, u) {
  const o = {};
  for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) {
    const va = typeof a[k] === "object" ? a[k] : { a: a[k] ?? 0 }, vb = typeof b[k] === "object" ? b[k] : { a: b[k] ?? 0 };
    o[k] = { a: lerp(va.a ?? 0, vb.a ?? 0, u), dx: Math.round(lerp(va.dx ?? 0, vb.dx ?? 0, u)), dy: Math.round(lerp(va.dy ?? 0, vb.dy ?? 0, u)) };
  }
  return o;
}
function scene(shake = 0) {
  const b = new P.Buf(W, H); b.clear(BG);
  for (let y = GY; y < H; y++) for (let x = 0; x < W; x++) b.pset(x, y, GROUND[y === GY ? 2 : (x * 7 + y * 3) % 5 === 0 ? 0 : 1]);
  return b;
}
const blend = (b, x, y, c, a) => {
  x = Math.round(x); y = Math.round(y);
  if (x < 0 || y < 0 || x >= b.w || y >= b.h || a <= 0) return;
  const o = P.unpack(b.px[y * b.w + x]);
  b.pset(x, y, [o[0] + (c[0] - o[0]) * a, o[1] + (c[1] - o[1]) * a, o[2] + (c[2] - o[2]) * a]);
};
function glow(b, cx, cy, r, c, a) {
  for (let y = Math.floor(cy - r); y <= cy + r; y++) for (let x = Math.floor(cx - r); x <= cx + r; x++) {
    const d = Math.hypot(x + 0.5 - cx, y + 0.5 - cy) / r;
    if (d < 1) blend(b, x, y, c, a * Math.pow(1 - d, 1.4));
  }
}
function frame(pose, fx, shake = 0, lift = 0) {
  const b = scene();
  const sx = shake ? Math.round((Math.random() * 2 - 1) * shake) : 0, sy = shake ? Math.round((Math.random() * 2 - 1) * shake * 0.6) : 0;
  rig.draw(b, OX + sx, OY + sy - lift, pose);
  if (fx) fx(b, sx, sy);
  return b;
}
// where the rose's middle is in a pose (sprite pixels -> scene)
function roseAt(pose) {
  const T = rig.pose(pose), k = rig.index("rose"), [x, y] = P.Rig.apply(T[k], 76, 51);
  return [OX + x, OY + y];
}
const frames = [], delays = [];
const add = (b, d = 70) => { frames.push(b); delays.push(d); };
const REST = { hips: { dy: 0 } };
const idle = (n) => { for (let i = 0; i < n; i++) add(frame({ hips: { dy: i % 2 } }), 110); };

// ---------------- the rose smash: (the game's slam is a leap) he crouches, springs up with the rose raised, and
// comes down on it: the rose strikes the ground in front of him as he lands
idle(3);
const crouch = { torso: 0.12, armR: 0.2, hips: { dy: 4 }, thighR: 0.1, thighL: -0.08 };
const up = { torso: -0.14, head: -0.08, armR: -1.55, rose: -0.55, armL: 0.35, handL: 0.2, hips: { dy: -1 }, thighR: -0.25, shinR: 0.3, thighL: 0.15, shinL: -0.2 };
const down = { torso: 0.3, head: 0.12, armR: 0.15, rose: 0.1, armL: -0.15, hips: { dy: 4, dx: 2 }, thighR: 0.1, shinR: -0.1 };
for (let i = 1; i <= 4; i++) add(frame(mix(REST, crouch, ease(i / 4))), 70);
const hop = [0, 12, 22, 28, 31, 32, 31, 28];
for (let i = 0; i < hop.length; i++) add(frame(mix(crouch, up, ease((i + 1) / 4)), null, 0, hop[i]), i < 4 ? 50 : 80);
for (const [i, h] of [[0, 24], [1, 14], [2, 4]]) add(frame(mix(up, down, (i + 1) / 3), null, 0, h), 40);
// the impact: rings rolling out along the ground from where the rose came down, clods thrown up, a shake
const [ix] = roseAt(down);
const clods = Array.from({ length: 16 }, (_, k) => ({ x: ix + (k - 8) * 1.5, vx: (k - 8) * 0.6, vy: -2.4 - (k % 4) * 0.5 }));
for (let t = 0; t < 12; t++) {
  add(frame(down, (b) => {
    for (const dir of [-1, 1]) for (let r = 0; r < 3; r++) {
      const x = ix + dir * (t * 6 + r), a = Math.max(0, 1 - t / 12);
      for (let dy = 0; dy < 4 - r; dy++) blend(b, x, GY - 1 - dy, PINK[1], a * (1 - dy * 0.25));
    }
    for (const c of clods) b.pset(Math.round(c.x + c.vx * t), Math.min(GY - 1, Math.round(GY - 1 + c.vy * t + 0.3 * t * t)), GROUND[(t + Math.round(c.x)) % 2 ? 2 : 1]);
    if (t < 3) glow(b, ix, GY - 3, 16 - t * 4, PINK[2], 0.65);
  }, t < 5 ? 3 : 0), 60);
}
for (let i = 1; i <= 6; i++) add(frame(mix(down, REST, ease(i / 6))), 80);
idle(3);

// ---------------- the rose cannon
const aim = { torso: 0.04, armR: -0.75, rose: -0.35, armL: 0.2, hips: { dx: -1 } };
const kick = { torso: -0.08, armR: -0.95, rose: -0.5, armL: 0.25, hips: { dx: -3 } };
for (let i = 1; i <= 5; i++) add(frame(mix(REST, aim, ease(i / 5))), 80);
// the charge: the core swells with light, motes drawn in
for (let t = 0; t < 10; t++) add(frame(aim, (b) => {
  const [rx, ry] = roseAt(aim);
  glow(b, rx, ry, 5 + t * 1.2, PINK[1], 0.35 + t * 0.05);
  glow(b, rx, ry, 2 + t * 0.4, PINK[2], 0.7);
  for (let m = 0; m < 6; m++) {
    const ang = m * 1.05 + t * 0.4, d = 22 - t * 2;
    if (d > 3) b.pset(Math.round(rx + Math.cos(ang) * d), Math.round(ry + Math.sin(ang) * d), PINK[(m + t) % 2 ? 1 : 2]);
  }
}), 70);
// the shot: the bolt flies off with a trail, the arm kicked back
const [bx0, by0] = roseAt(aim);
for (let t = 0; t < 12; t++) {
  const pose = mix(kick, aim, Math.min(1, t / 8));
  add(frame(pose, (b) => {
    const x = bx0 + 6 + t * 12;
    for (let k = 0; k < 18; k++) glow(b, x - k * 1.6, by0 + Math.sin(k * 0.9 + t) * 0.6, 3.2 - k * 0.15, PINK[k < 3 ? 2 : 1], 0.55 - k * 0.025);
    glow(b, x, by0, 4.5, PINK[2], 0.9);
    if (t < 2) glow(b, bx0, by0, 12, PINK[2], 0.7);
  }, t < 2 ? 2 : 0), 60);
}
for (let i = 1; i <= 5; i++) add(frame(mix(aim, REST, ease(i / 5))), 80);
idle(3);

// ---------------- the root burst
const lift = { thighR: { a: -0.35, dy: -6 }, shinR: 0.35, torso: -0.06, armL: 0.35, handL: 0.2, armR: -0.2 };
const stamp = { thighR: { a: 0.05, dy: 1 }, shinR: 0, torso: 0.1, hips: { dy: 2 }, armL: -0.1, armR: 0.15 };
for (let i = 1; i <= 6; i++) add(frame(mix(REST, lift, ease(i / 6))), 80);
add(frame(lift), 160);
for (let i = 1; i <= 2; i++) add(frame(mix(lift, stamp, i / 2)), 45);
// thorny roots spearing up out of the ground in a line ahead of him, one after another, then sinking back
const SPOTS = [104, 122, 140, 158, 176];
const ROOT = [[52, 30, 28], [96, 62, 46], [150, 104, 76], [200, 60, 100]];
for (let t = 0; t < 22; t++) {
  add(frame(t < 6 ? stamp : mix(stamp, REST, ease((t - 6) / 16)), (b) => {
    SPOTS.forEach((x0, k) => {
      const age = t - k * 2, hgt = age < 0 ? 0 : age < 4 ? age * 9 : age < 12 ? 36 - (k % 2) * 8 : Math.max(0, 36 - (age - 12) * 5);
      if (hgt <= 0) return;
      for (let y = 0; y < hgt; y++) {
        const w = Math.max(0, Math.round(4.6 * Math.pow(1 - y / hgt, 0.8))), lean = Math.round((y / hgt) * (k % 2 ? 3 : -2));
        for (let dx = -w; dx <= w; dx++) b.pset(x0 + dx + lean, GY - 1 - y, ROOT[dx < 0 ? 2 : dx > 0 ? 0 : 1]);
        if (y % 5 === 3 && w > 0) b.pset(x0 + lean + (y % 2 ? w + 1 : -w - 1), GY - 1 - y, ROOT[3]);   // thorns
      }
      b.pset(x0 + Math.round(k % 2 ? 3 : -2), GY - 1 - hgt, ROOT[3]);
      if (age >= 0 && age < 3) for (let d = 0; d < 6; d++) b.pset(x0 + (d - 3) * 2, GY - 2 - (d % 3), GROUND[2]);
    });
  }, t < 4 ? 2 : 0), 60);
}
idle(3);

// ---------------- the roar
const rear = { head: -0.35, torso: -0.16, armL: 0.5, handL: 0.3, armR: -0.5, rose: -0.3, hips: { dy: -1 } };
for (let i = 1; i <= 6; i++) add(frame(mix(REST, rear, ease(i / 6))), 80);
const heart = () => { const T = rig.pose(rear), k = rig.index("torso"), [x, y] = P.Rig.apply(T[k], 41, 30); return [OX + x, OY + y]; };
for (let t = 0; t < 14; t++) add(frame(rear, (b) => {
  const [hx, hy] = heart();
  glow(b, hx, hy, 10 + (t % 3), PINK[1], 0.55);
  glow(b, hx, hy, 4, PINK[2], 0.85);
  for (const r0 of [t * 7, t * 7 - 22]) if (r0 > 4) for (let a = 0; a < 90; a++) {
    const ang = (a / 90) * Math.PI * 2, x = hx + Math.cos(ang) * r0, y = hy + Math.sin(ang) * r0 * 0.8;
    if (y < GY) blend(b, x, y, PINK[1], Math.max(0, 0.7 - r0 / 140));
  }
}, 2), 60);
for (let i = 1; i <= 6; i++) add(frame(mix(rear, REST, ease(i / 6))), 80);
idle(4);

require("fs").writeFileSync("/mnt/user-data/outputs/brambelthorn_attacks.gif", P.gif(frames, { delay: delays, scale: 3 }));
// a few frames on a sheet to look at here (a GIF shows only its first frame when read)
const pick = [12, 16, 20, 24, 56, 92, 110, 122].filter((i) => i < frames.length);
P.save(P.sheet(pick.map((i) => ({ buf: frames[i], label: "" + i })), { cols: 4, scale: 2 }), "/home/claude/codixel-work/attacks_sheet.png");
console.log(frames.length, "frames");
