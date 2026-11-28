// The code-drawn Brambelthorn's attacks (user, 28 Nov: "his bullet that he shoots from his cannon is a bit small,
// and the thorns look a little basic"). Every frame he's drawn fresh from his skeleton (treant2.js), so arms and
// legs swing without any picture being turned. Effects are drawn by code too:
//   rose smash   a crouch, a leap with the rose raised, down rose-first: a ring of force, earth and petals thrown up
//   rose cannon  the rose levelled and spinning, light gathering into it, then a big bolt: a burning rose-bud of
//                light with petals peeling off it in a trail
//   root burst   a stamp, and braided thorny roots tear up out of the ground one after another, sap glowing in
//                their cracks, then sink back
//   roar         head back, arms flung wide, the heart blazing, rings of force and a fall of red leaves
const T = require("./treant2.js");
const { P, GLOW, CRIM, BARK } = T;
const W = 250, H = 160, GY = 152, BX = 24, BY = GY - 76, PAD = 24;
const BG = [28, 24, 36], GROUND = [[52, 36, 32], [72, 50, 40], [96, 70, 52], [120, 92, 66]];
const ease = (u) => P.ease.sine(Math.max(0, Math.min(1, u)));
const lerp = (a, b, u) => a + (b - a) * u;
const mix = (a, b, u) => { const o = {}; for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) o[k] = lerp(a[k] || 0, b[k] || 0, u); return o; };
let seed = 7;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
function scene() {
  const b = new P.Buf(W, H); b.clear(BG);
  for (let y = GY; y < H; y++) for (let x = 0; x < W; x++) b.pset(x, y, GROUND[y === GY ? 3 : y === GY + 1 ? 2 : (x * 7 + y * 3) % 6 === 0 ? 0 : 1]);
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
  const img = T.draw(pose, { w: 84, h: 80, ground: 76, pad: PAD });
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

// ---------------- the rose smash
idle(3);
const crouch = { torso: 0.12, dy: 4, legF: -0.15, shinF: 0.3, legB: 0.15, shinB: -0.3, armF: 0.25 };
const up = { torso: -0.16, head: -0.12, armF: -1.65, roseF: -0.5, armB: 0.4, handB: 0.3, legB: 0.25, shinB: -0.5, legF: -0.3, shinF: 0.5, heat: 0.4 };
const down = { torso: 0.34, head: 0.15, armF: 0.42, roseF: 0.1, armB: -0.25, dy: 4, dx: 3, legF: -0.1, shinF: 0.2, heat: 0.6 };
for (let i = 1; i <= 4; i++) add(frame(mix({}, crouch, ease(i / 4))), 70);
const hop = [10, 20, 27, 31, 33, 33, 31, 27];
hop.forEach((h, i) => add(frame(mix(crouch, up, ease((i + 1) / 4)), { lift: h }), i < 4 ? 45 : 80));
[[22, 0.33], [12, 0.66], [3, 1]].forEach(([h, u]) => add(frame(mix(up, down, u), { lift: h }), 40));
{
  const probe = T.draw(down, { w: 84, h: 80, ground: 76, pad: PAD });
  const ix = BX - PAD + probe.rose.x, iy = GY - 1;
  const debris = Array.from({ length: 26 }, (_, k) => ({ x: ix + (rnd() - 0.5) * 10, vx: (rnd() - 0.5) * 5, vy: -2 - rnd() * 3.5, petal: k % 3 === 0, a: rnd() * 6 }));
  for (let t = 0; t < 14; t++) add(frame(down, {
    shake: t < 6 ? 4 - t * 0.6 : 0,
    back: (b) => { if (t < 4) glow(b, ix, iy - 6, 26 - t * 5, GLOW[2], 0.5); },
    front: (b) => {
      // the ring of force rolling out along the ground both ways, tall at first, falling as it goes
      for (const dir of [-1, 1]) for (let r = 0; r < 4; r++) {
        const x = ix + dir * (t * 7 + r * 1.5), hh = Math.max(0, 7 - t * 0.5 - r), a = Math.max(0, 1 - t / 14) * (1 - r * 0.2);
        for (let dy = 0; dy < hh; dy++) blend(b, x, iy - dy, dy < 2 ? GLOW[3] : GLOW[1], a * (1 - dy / (hh + 1)));
      }
      // earth and petals thrown up
      for (const d of debris) {
        const x = d.x + d.vx * t, y = Math.min(iy, iy - 2 + d.vy * t + 0.28 * t * t);
        if (d.petal) petal(b, x, y, d.a + t * 0.5, 3);
        else b.pset(Math.round(x), Math.round(y), GROUND[2 + ((t + Math.round(d.x)) % 2)]);
      }
      if (t < 3) glow(b, ix, iy - 3, 12 - t * 3, GLOW[4], 0.8);
    },
  }), 60);
}
for (let i = 1; i <= 6; i++) add(frame(mix(down, {}, ease(i / 6))), 80);
idle(3);

// ---------------- the rose cannon
const aim = { torso: 0.04, armF: -0.95, roseF: -0.25, armB: 0.25, dx: -1, heat: 0.3 };
const kick = { torso: -0.1, armF: -1.2, roseF: -0.45, armB: 0.35, dx: -4, heat: 0.2 };
for (let i = 1; i <= 5; i++) add(frame(mix({}, aim, ease(i / 5))), 80);
for (let t = 0; t < 12; t++) {
  const pose = { ...aim, heat: 0.3 + t * 0.06, spin: t * 0.35 };
  add(frame(pose, {
    front: (b, img, ox, oy) => {
      const rx = ox + img.rose.x, ry = oy + img.rose.y;
      glow(b, rx, ry, 8 + t * 1.3, GLOW[1], 0.3 + t * 0.03);
      glow(b, rx, ry, 3 + t * 0.4, GLOW[4], 0.75);
      // light drawn in: motes spiralling into the bloom
      for (let m = 0; m < 9; m++) {
        const ang = m * 0.7 + t * 0.5, d = 30 - t * 2.2 - (m % 3) * 3;
        if (d > 4) { blend(b, rx + Math.cos(ang) * d, ry + Math.sin(ang) * d * 0.8, GLOW[(m + t) % 2 ? 2 : 3], 0.9); blend(b, rx + Math.cos(ang - 0.15) * (d + 2), ry + Math.sin(ang - 0.15) * (d + 2) * 0.8, GLOW[1], 0.5); }
      }
    },
  }), 65);
}
{
  const probe = T.draw(aim, { w: 84, h: 80, ground: 76, pad: PAD });
  const x0 = BX - PAD + probe.rose.x, y0 = BY - PAD + probe.rose.y;
  const peel = [];
  for (let t = 0; t < 16; t++) {
    const pose = mix(kick, aim, Math.min(1, t / 9));
    const bx = x0 + 10 + t * 13, by = y0 + Math.sin(t * 0.6) * 1.2;
    for (let k = 0; k < 2; k++) peel.push({ x: bx - 4, y: by + (rnd() - 0.5) * 8, vx: -0.8 - rnd(), vy: (rnd() - 0.5) * 0.8, a: rnd() * 6, born: t });
    add(frame(pose, {
      shake: t < 2 ? 3 : 0,
      front: (b) => {
        // the trail: a tapering stream of light behind the bolt
        for (let k = 0; k < 34; k++) glow(b, bx - k * 2.2, by + Math.sin(k * 0.5 + t) * 1.6, 8 - k * 0.2, GLOW[k < 6 ? 3 : 1], 0.55 - k * 0.014);
        // petals peeling off it and drifting back
        for (const p of peel) {
          const age = t - p.born, x = p.x + p.vx * age * 3, y = p.y + p.vy * age * 3 + age * 0.25;
          if (age < 8) petal(b, x, y, p.a + age * 0.7, age < 4 ? 4 : 2);
        }
        // the bolt: a burning rose-bud of light, its outer glow, its core
        glow(b, bx, by, 20, GLOW[1], 0.55);
        glow(b, bx, by, 12, GLOW[2], 0.85);
        for (let k = 0; k < 8; k++) { const a = k * 0.785 + t * 0.6; petal(b, bx + Math.cos(a) * 7, by + Math.sin(a) * 7, a + 1.57, 4); }
        for (let k = 0; k < 5; k++) { const a = k * 1.257 - t * 0.8; petal(b, bx + Math.cos(a) * 4, by + Math.sin(a) * 4, a + 1.57, 5); }
        glow(b, bx, by, 6.5, GLOW[4], 1);
        if (t < 2) glow(b, x0, y0, 18, GLOW[3], 0.8);
      },
    }), 55);
  }
}
for (let i = 1; i <= 5; i++) add(frame(mix(aim, {}, ease(i / 5))), 80);
idle(3);

// ---------------- the root burst
const lift = { legF: -0.75, shinF: 0.95, torso: -0.08, armB: 0.4, handB: 0.3, armF: -0.35, dy: -2 };
const stomp = { legF: 0.05, shinF: 0, torso: 0.12, dy: 3, armB: -0.15, armF: 0.2, heat: 0.4 };
for (let i = 1; i <= 6; i++) add(frame(mix({}, lift, ease(i / 6))), 75);
add(frame(lift), 170);
for (let i = 1; i <= 2; i++) add(frame(mix(lift, stomp, i / 2)), 45);
{
  const SPOTS = [104, 128, 152, 176, 200, 224];
  const roots = SPOTS.map((x, k) => ({ x, lean: (k % 2 ? 1 : -1) * (5 + (k % 3) * 2), h: 58 - (k % 3) * 9, ph: k * 1.3 }));
  for (let t = 0; t < 26; t++) add(frame(t < 7 ? stomp : mix(stomp, {}, ease((t - 7) / 19)), {
    shake: t < 4 ? 3 : t < 14 && t % 2 === 0 ? 1 : 0,
    front: (b) => {
      const D = drawerFor(b);
      roots.forEach((r, k) => {
        const age = t - k * 2;
        if (age < 0) return;
        const grow = age < 4 ? ease(age / 4) : age < 14 ? 1 : Math.max(0, 1 - (age - 14) / 6);
        if (grow <= 0) return;
        const hgt = r.h * grow, base = { x: r.x, y: GY + 2 }, tip = { x: r.x + r.lean * grow, y: GY - hgt };
        // the root: a braid of wood bending as it rises, thick at the ground, tapering to a hooked point, with a
        // knot where it bends, a side shoot, big hooked thorns, a moss band and sap glowing in its crack
        const mid = { x: r.x + r.lean * 0.2 * grow - r.lean * 0.6, y: GY - hgt * 0.5 };
        D.braid(base, mid, 8.0, 4.6, BARK, r.ph);
        D.braid(mid, tip, 4.6, 0.9, BARK, r.ph + 2);
        if (grow > 0.6) {
          const sd = k % 2 ? -1 : 1, sb = { x: mid.x + sd * 2, y: mid.y + 4 }, st = { x: mid.x + sd * 11, y: mid.y - 5 };
          D.braid(sb, st, 2.6, 0.8, BARK, r.ph + 1);
          D.thorns(sb, st, 2.6, 0.8, -sd, [0.6], 3);
        }
        D.band(base, mid, 0.55, 7.0, 0.5);
        D.thorns(base, mid, 8.0, 4.6, 1, [0.3, 0.85], 6);
        D.thorns(base, mid, 8.0, 4.6, -1, [0.6], 6);
        D.thorns(mid, tip, 4.6, 0.9, k % 2 ? 1 : -1, [0.45], 5);
        D.sap(base, mid, 0.1, 0.9, 1, 8);
        D.sap(mid, tip, 0.05, 0.5, -1, 4.6);
        // earth burst out round its foot as it breaks through
        if (age < 4) for (let d = 0; d < 10; d++) { const a = -Math.PI * (0.1 + 0.8 * d / 9); b.pset(Math.round(r.x + Math.cos(a) * (3 + age * 3)), Math.round(GY - 1 + Math.sin(a) * (2 + age * 2)), GROUND[2 + (d % 2)]); }
      });
      // and cracked ground under them
      for (const r of roots) for (let dx = -6; dx <= 6; dx++) if ((dx * 5 + r.x) % 3 === 0) b.pset(r.x + dx, GY, GROUND[0]);
    },
  }), 60);
}
idle(3);

// ---------------- the roar
const rear = { head: -0.5, torso: -0.2, armB: 0.85, handB: 0.4, armF: -0.9, roseF: -0.3, dy: -1, heat: 1 };
for (let i = 1; i <= 6; i++) add(frame(mix({}, rear, ease(i / 6))), 75);
{
  const leaves = Array.from({ length: 20 }, () => ({ x: rnd() * W, y: -rnd() * 60, a: rnd() * 6, s: 0.6 + rnd() * 0.8 }));
  for (let t = 0; t < 18; t++) add(frame({ ...rear, heat: 1 + 0.2 * Math.sin(t) }, {
    shake: t < 10 ? 2 : 0,
    front: (b, img, ox, oy) => {
      const hx = ox + img.heart.x, hy = oy + img.heart.y;
      glow(b, hx, hy, 16 + (t % 3) * 2, GLOW[1], 0.45);
      glow(b, hx, hy, 6, GLOW[4], 0.9);
      for (const r0 of [t * 8, t * 8 - 26, t * 8 - 52]) if (r0 > 6) for (let a = 0; a < 140; a++) {
        const ang = (a / 140) * Math.PI * 2, x = hx + Math.cos(ang) * r0, y = hy + Math.sin(ang) * r0 * 0.75;
        if (y < GY) { blend(b, x, y, GLOW[2], Math.max(0, 0.8 - r0 / 170)); blend(b, x + Math.cos(ang), y + Math.sin(ang), GLOW[1], Math.max(0, 0.4 - r0 / 200)); }
      }
      for (const l of leaves) petal(b, l.x + Math.sin(t * 0.4 + l.a) * 4, l.y + t * 3 * l.s, l.a + t * 0.3, 3);
    },
  }), 60);
}
for (let i = 1; i <= 6; i++) add(frame(mix(rear, {}, ease(i / 6))), 80);
idle(4);

// the code's own drawing tools, on the scene (for the roots)
function drawerFor(b) {
  if (!drawerFor.cache || drawerFor.cache.b !== b) drawerFor.cache = { b, D: T.drawer(b) };
  return drawerFor.cache.D;
}
require("fs").writeFileSync("/mnt/user-data/outputs/brambelthorn_code_attacks.gif", P.gif(frames, { delay: delays, scale: 3 }));
const pick = [14, 66, 98, 126].filter((i) => i < frames.length);
P.save(P.sheet(pick.map((i) => ({ buf: frames[i], label: "" + i })), { cols: 2, scale: 3 }), "/home/claude/codixel-work/attacks2_sheet.png");
console.log(frames.length, "frames");
