// Brambelthorn in 3D (test, 28 Nov; user: "would it be better if we created simple 3d models and then downsampled
// them for the pixels?"). The same creature as treant2.js, but every part is a simple 3D shape (tapered tubes,
// blobs) placed by a 3D skeleton, rendered small with a depth buffer: whatever is nearest wins, so his far side is
// behind him at any turn and nothing has to be swapped by hand. Then the same pixel finish: his own colour ramps in
// dithered bands, strands twisting round the limbs, rim light and a coloured outline.
//
// Body space: x to HIS RIGHT (the rose side, the user's naming), y down, z forward (toward you as he faces you).
// yaw turns him: 0 facing you, +PI/2 facing right (walking right: his right side goes behind), -PI/2 facing left.
const P = require("/home/claude/mankidev/codixel/core/pixel.js");
const T = require("./treant2.js");
const C = (a) => a.map(P.col);
const BARK = C([[34, 18, 24], [60, 36, 34], [94, 58, 46], [132, 86, 62], [172, 120, 84], [208, 158, 112]]);
const MOSS = C([[38, 42, 22], [70, 76, 28], [106, 106, 34], [144, 138, 48], [178, 168, 70], [204, 196, 104]]);
const CRIM = C([[46, 8, 30], [84, 14, 46], [128, 22, 64], [172, 34, 82], [214, 64, 108], [240, 122, 148]]);
const GLOW = C([[150, 18, 82], [214, 46, 132], [252, 104, 180], [255, 182, 226], [255, 238, 248], [255, 250, 252]]);
const PALE = P.col([248, 214, 196]), OUTLINE = P.col([24, 12, 18]);

// ---------------------------------------------------------------- vectors
const v = (x, y, z) => ({ x, y, z });
const add = (a, b) => v(a.x + b.x, a.y + b.y, a.z + b.z), sub = (a, b) => v(a.x - b.x, a.y - b.y, a.z - b.z);
const mul = (a, k) => v(a.x * k, a.y * k, a.z * k), dot = (a, b) => a.x * b.x + a.y * b.y + a.z * b.z;
const len = (a) => Math.sqrt(dot(a, a)), norm = (a) => mul(a, 1 / (len(a) || 1));
const cross = (a, b) => v(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x);
// a limb's direction: hanging straight down, swung out sideways by `roll` (to his right +) and forward by `pitch`
const limb = (roll, pitch) => norm(v(Math.sin(roll), Math.cos(roll) * Math.cos(pitch), Math.cos(roll) * Math.sin(pitch)));
const ray = (p, d, l) => add(p, mul(d, l));

// ---------------------------------------------------------------- shapes (signed distances)
// a tapered tube from a (radius ra) to b (radius rb) (Inigo Quilez's round cone)
function sdCone(p, a, b, ra, rb) {
  const ba = sub(b, a), l2 = dot(ba, ba), rr = ra - rb, a2 = l2 - rr * rr, il2 = 1 / l2;
  const pa = sub(p, a), y = dot(pa, ba), z = y - l2;
  const xv = sub(mul(pa, l2), mul(ba, y)), x2 = dot(xv, xv), y2 = y * y * l2, z2 = z * z * l2;
  const k = Math.sign(rr) * rr * rr * x2;
  if (Math.sign(z) * a2 * z2 > k) return Math.sqrt(x2 + z2) * il2 - rb;
  if (Math.sign(y) * a2 * y2 < k) return Math.sqrt(x2 + y2) * il2 - ra;
  return (Math.sqrt(x2 * a2 * il2) + y * rr) * il2 - ra;
}
// an ellipsoid round c with radii r (axis-aligned in body space; good enough for blobs)
function sdEll(p, c, r) {
  const q = sub(p, c), k0 = len(v(q.x / r.x, q.y / r.y, q.z / r.z)), k1 = len(v(q.x / (r.x * r.x), q.y / (r.y * r.y), q.z / (r.z * r.z)));
  return k0 * (k0 - 1) / (k1 || 1e-6);
}

// ---------------------------------------------------------------- the creature: a list of parts
// each part: { sd(p), mat, tex(p) } built in body space; the renderer turns them by yaw
function build(pose = {}) {
  const g = (k) => pose[k] || 0, parts = [];
  const tube = (a, b, ra, rb, mat = "bark", o = {}) => parts.push({ kind: "cone", a, b, ra, rb, mat, ...o });
  const blob = (c, r, mat = "bark", o = {}) => parts.push({ kind: "ell", c, r, mat, ...o });
  // a braided limb: n strands spiralling round the line a->b, each a chain of short tubes; a thinner core under
  // them so no gap shows through; moss bands round it; thorns sticking out
  let seed = 11;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const braid = (a, b, ra, rb, o = {}) => {
    const ax = sub(b, a), L = len(ax), d = norm(ax), u = norm(Math.abs(d.y) < 0.9 ? cross(d, v(0, 1, 0)) : cross(d, v(1, 0, 0))), w = cross(d, u);
    const n = o.n ?? 3, turns = o.turns ?? L / 14, segs = Math.max(4, Math.ceil(L / 2.2)), ph = o.phase ?? 0;
    tube(a, b, ra * 0.72, rb * 0.72, o.mat ?? "bark", { core: true });
    for (let k = 0; k < n; k++) {
      let prev = null;
      for (let i = 0; i <= segs; i++) {
        const t = i / segs, r = ra + (rb - ra) * t, ang = ph + (k / n) * Math.PI * 2 + t * turns * Math.PI * 2;
        const q = add(add(a, mul(ax, t)), add(mul(u, Math.cos(ang) * r * 0.5), mul(w, Math.sin(ang) * r * 0.5)));
        if (prev) tube(prev.q, q, prev.r * 0.52, r * 0.52, o.mat ?? "bark", { strand: true });
        prev = { q, r };
      }
    }
    for (const bt of o.bands || []) {
      const c = add(a, mul(ax, bt)), r = (ra + (rb - ra) * bt) * 0.98;
      for (let i = 0; i < 8; i++) {      // a band of moss: a ring of short tubes, tilted
        const a0 = (i / 8) * Math.PI * 2, a1 = ((i + 1) / 8) * Math.PI * 2;
        const P0 = add(add(c, add(mul(u, Math.cos(a0) * r), mul(w, Math.sin(a0) * r))), mul(d, Math.cos(a0) * 1.2));
        const P1 = add(add(c, add(mul(u, Math.cos(a1) * r), mul(w, Math.sin(a1) * r))), mul(d, Math.cos(a1) * 1.2));
        tube(P0, P1, 0.95, 0.95, "moss");
      }
    }
    for (let i = 0; i < (o.thorns ?? 0); i++) {
      const t = 0.2 + rnd() * 0.6, ang = rnd() * Math.PI * 2, r = ra + (rb - ra) * t;
      const out = add(mul(u, Math.cos(ang)), mul(w, Math.sin(ang))), base = add(add(a, mul(ax, t)), mul(out, r * 0.8));
      const tip = add(base, add(mul(out, 2.6), mul(d, -1.0)));
      tube(base, tip, 0.85, 0.2, "crim"); 
    }
  };
  const dy = g("dy"), lean = g("torso");
  // the trunk: hips, waist, chest; lean tips him forward (z) round the hips
  const hips = v(0, -36 + dy, 0);
  const up = norm(v(0, -1, Math.sin(lean)));
  const chest = ray(hips, up, 15), neck = ray(hips, up, 25);
  blob(hips, v(6.4, 4.8, 6));
  braid(hips, chest, 5.4, 7.5, { n: 4, turns: 0.5 });
  blob(add(chest, v(0, 0, 0)), v(8.8, 7.8, 7.0), "bark");
  tube(add(chest, v(-7, -5, 3)), add(hips, v(5, -2, 4.5)), 1.4, 1.2, "moss");             // a vine across the chest
  // the heart, set into the front of the chest, and its cage
  blob(add(chest, v(1, 0.5, 6.4)), v(4.0, 5.0, 1.8), "glow");
  tube(add(chest, v(-3.5, -4.5, 7.6)), add(chest, v(3.5, 5, 7.6)), 0.55, 0.5, "dark");
  tube(add(chest, v(4, -4.5, 7.6)), add(chest, v(-2.5, 5, 7.6)), 0.55, 0.5, "dark");
  // shoulders with moss caps
  const shR = add(chest, v(8.5, -4, 0)), shL = add(chest, v(-7.5, -4.5, -0.5));
  blob(shR, v(4.6, 3.4, 4.2), "bark", { mossTop: true }); blob(shL, v(4.6, 3.4, 4.2), "bark", { mossTop: true });
  tube(add(shR, v(1, -2, 0)), add(shR, v(3, -6.5, -0.5)), 1.1, 0.2, "crim");               // a thorn off the shoulder
  // the neck and head: a braided neck, a skull, a long chin thrust forward and down, a heavy brow, two eyes
  const head = add(neck, v(0.5, -5, 2.0));
  braid(neck, add(head, v(0, 2, -1.5)), 4.2, 3.2, { turns: 0.4 });
  const hz = (x, y, z) => add(head, v(x, y, z));
  blob(hz(0, -0.5, 0), v(4.8, 4.6, 4.4));
  tube(hz(0, 1, 1.8), hz(0, 7, 5.0), 3.3, 0.7);                                           // the jaw to the chin
  tube(hz(-3.6, -2.6, 3.4), hz(0, -1.6, 4.4), 1.3, 1.2); tube(hz(3.6, -2.6, 3.4), hz(0, -1.6, 4.4), 1.3, 1.2);   // a brow scowling down to the middle                               // the brow
  for (const sx of [-1, 1]) {
    blob(hz(sx * 2.0, -0.6, 3.9), v(1.5, 1.0, 0.9), "dark");                                // the sockets
    blob(hz(sx * 2.0, -0.6, 4.3), v(0.8, 0.6, 0.6), "eye");                              // the eyes
  }
  // antlers: from each side of the skull out sideways and up, two tines rising off each
  for (const side of [-1, 1]) {
    let p = hz(side * 2.6, -3.4, -0.8), dir = norm(v(side, -0.25, -0.45));
    for (let i = 0; i < 8; i++) {
      const bend = i < 3 ? 0.08 : 0.32, nd = norm(add(dir, v(-side * bend * 0.6, -bend, 0)));
      const q = ray(p, nd, 1.9), r0 = 1.6 * (1 - i / 8) + 0.5, r1 = 1.6 * (1 - (i + 1) / 8) + 0.5;
      tube(p, q, r0, r1, i === 7 ? "crimtip" : "bark");
      if (i === 2 || i === 4) { const t = ray(p, norm(v(side * 0.3, -1, 0.1)), i === 2 ? 4 : 3.2); tube(p, t, 0.9, 0.45); tube(t, ray(t, norm(v(side * 0.2, -1, 0)), 0.8), 0.45, 0.3, "crimtip"); }
      p = q; dir = nd;
    }
  }
  // legs: hip, knee, ankle; roots splaying out from each ankle down to the ground (y = 0)
  const leg = (sx, rollT, pitchT, bendK, mat) => {
    const h = add(hips, v(sx * 4, 2, 0));
    const kn = ray(h, limb(sx * rollT, pitchT), 13);
    const an = ray(kn, limb(sx * rollT * 0.3, pitchT - bendK), 12);
    blob(kn, v(3.8, 3.4, 3.8));
    braid(h, kn, 4.6, 3.8, { turns: 0.5, phase: sx });
    braid(kn, an, 3.8, 3.6, { turns: 0.45, bands: [0.4], thorns: 2, phase: sx * 2 });
    const foot = an.y < -12;           // a lifted foot keeps its roots tucked up under it
    for (let k = 0; k < 5; k++) {
      const a = (k / 5) * Math.PI * 2 + 0.4, out = v(Math.cos(a), 0, Math.sin(a));
      const tip = foot ? add(an, add(mul(out, 5), v(0, 5, 0))) : v(an.x + out.x * 10, -0.5, an.z + out.z * 8);
      const mid = add(mul(add(an, tip), 0.5), v(0, -2.5, 0));
      tube(add(an, v(0, 1, 0)), mid, 3.0, 1.8); tube(mid, tip, 1.8, 0.6);
    }
  };
  leg(1, 0.3 + g("legRroll"), g("legR"), g("kneeR"));
  leg(-1, 0.3 + g("legLroll"), g("legL"), g("kneeL"));
  // leaves hanging from the waist
  for (const [x, z, l] of [[-3, 4.5, 11], [3, 4.5, 12], [0, 5.5, 15]])
    tube(add(hips, v(x, 2, z)), add(hips, v(x * 1.6, 2 + l, z + 1.5)), 2.6, 0.3, "crim", { flat: true });
  // the rose arm (his right): shoulder, elbow, the rose fist at the end (a billboard, see render)
  const elR = ray(shR, limb(0.55 + g("armRroll"), g("armR")), 11);
  const haR = ray(elR, limb(0.35 + g("armRroll") + g("foreRroll"), g("armR") + g("foreR")), 9);
  blob(elR, v(3.8, 3.5, 3.8));
  braid(shR, elR, 4.0, 3.5, { turns: 0.45, thorns: 1 });
  braid(elR, haR, 3.6, 3.4, { turns: 0.4, bands: [0.6], thorns: 2 });
  const rose = ray(haR, norm(sub(haR, elR)), 5);
  // the claw arm (his left), a clawed hand: palm, four long spread fingers bending in, a thumb, crimson claws
  const elL = ray(shL, limb(-0.3 + g("armLroll"), g("armL")), 11);
  const wr = ray(elL, limb(-0.2 + g("armLroll") + g("foreLroll"), g("armL") + g("foreL")), 9);
  braid(shL, elL, 3.6, 3.0, { turns: 0.45, bands: [0.55], thorns: 1 });
  braid(elL, wr, 3.0, 2.5, { turns: 0.4, thorns: 1 });
  const fd = norm(sub(wr, elL)), side = norm(cross(fd, v(0, 0, 1))), fwd = norm(cross(side, fd));
  const palm = ray(wr, fd, 2.2);
  blob(palm, v(2.6, 2.6, 2.0));
  for (let f = 0; f < 4; f++) {
    const s = (f - 1.5) * 0.55, base = ray(palm, side, (f - 1.5) * 1.5);
    let d0 = norm(add(add(fd, mul(side, s)), mul(fwd, 0.15)));
    const k1 = ray(base, d0, 3.6);
    const d1 = norm(add(d0, mul(fwd, 0.8))), k2 = ray(k1, d1, 3.0);
    tube(base, k1, 1.0, 0.8); tube(k1, k2, 0.8, 0.6);
    tube(k2, ray(k2, norm(add(d1, mul(fwd, 1.0))), 2.6), 0.6, 0.2, "crimtip");
  }
  const tb = ray(palm, fwd, 1.5), tt = ray(tb, norm(add(fd, mul(fwd, 1.2))), 3.2);
  tube(palm, tb, 1.2, 1.0); tube(tb, tt, 1.0, 0.7); tube(tt, ray(tt, norm(add(fd, mul(fwd, 0.2))), 2.2), 0.6, 0.2, "crimtip");
  return { parts, rose, heart: add(chest, v(1, 0.5, 6)), mouth: hz(0, 4.5, 4) };
}

// ---------------------------------------------------------------- rendering
// turn by yaw; light from up-left-front of the screen; the nearest surface wins; shaded into each material's ramp
const LIGHT = norm(v(-0.55, -0.7, 0.45));
function render(pose = {}, opt = {}) {
  const W = opt.w ?? 100, H = opt.h ?? 100, X0 = opt.x0 ?? 50, Y0 = opt.y0 ?? 96, yaw = pose.yaw || 0;
  const cy = Math.cos(yaw), sy = Math.sin(yaw);
  // body -> screen: sx = x cos + z sin, depth (toward you) = -x sin + z cos
  const toS = (p) => v(p.x * cy + p.z * sy + X0 + (pose.dx || 0), p.y + Y0, -p.x * sy + p.z * cy);
  const { parts, rose, heart, mouth } = build(pose);
  const sp = parts.map((q) => q.kind === "cone"
    ? { ...q, A: toS(q.a), B: toS(q.b), R: Math.max(q.ra, q.rb) }
    : { ...q, Cc: toS(q.c), R: Math.max(q.r.x, q.r.y, q.r.z) });
  // an ellipsoid's radii turn with him too (x and z swap toward each other)
  for (const q of sp) if (q.kind === "ell") q.Rs = v(Math.sqrt((q.r.x * cy) ** 2 + (q.r.z * sy) ** 2), q.r.y, Math.sqrt((q.r.x * sy) ** 2 + (q.r.z * cy) ** 2));
  const sd = (q, p) => q.kind === "cone" ? sdCone(p, q.A, q.B, q.ra, q.rb) : sdEll(p, q.Cc, q.Rs);
  const zb = new Float32Array(W * H).fill(-1e9), col = new Int32Array(W * H).fill(-1);
  const out = new P.Buf(W, H);
  for (const q of sp) {
    const lo = q.kind === "cone" ? v(Math.min(q.A.x, q.B.x) - q.R, Math.min(q.A.y, q.B.y) - q.R, 0) : v(q.Cc.x - q.R, q.Cc.y - q.R, 0);
    const hi = q.kind === "cone" ? v(Math.max(q.A.x, q.B.x) + q.R, Math.max(q.A.y, q.B.y) + q.R, 0) : v(q.Cc.x + q.R, q.Cc.y + q.R, 0);
    const zf = (q.kind === "cone" ? Math.max(q.A.z, q.B.z) : q.Cc.z) + q.R + 1, zk = (q.kind === "cone" ? Math.min(q.A.z, q.B.z) : q.Cc.z) - q.R - 1;
    for (let y = Math.max(0, Math.floor(lo.y)); y <= Math.min(H - 1, Math.ceil(hi.y)); y++)
      for (let x = Math.max(0, Math.floor(lo.x)); x <= Math.min(W - 1, Math.ceil(hi.x)); x++) {
        // march from the front toward the back along this pixel
        let z = zf, hit = false;
        for (let i = 0; i < 48 && z > zk; i++) {
          const d = sd(q, v(x + 0.5, y + 0.5, z));
          if (d < 0.04) { hit = true; break; }
          z -= Math.max(d, 0.05);
        }
        if (!hit || z <= zb[y * W + x]) continue;
        const p = v(x + 0.5, y + 0.5, z), e = 0.05;
        const n = norm(v(sd(q, v(p.x + e, p.y, p.z)) - sd(q, v(p.x - e, p.y, p.z)), sd(q, v(p.x, p.y + e, p.z)) - sd(q, v(p.x, p.y - e, p.z)), sd(q, v(p.x, p.y, p.z + e)) - sd(q, v(p.x, p.y, p.z - e))));
        zb[y * W + x] = z;
        out.px[y * W + x] = shade(q, p, n, x, y, cy, sy);
      }
  }
  // the rose fist, a billboard set at its depth: drawn where it is nearer than what's already there
  const rs = toS(rose), rb = new P.Buf(W, H), D = T.drawer(rb);
  T.rose(D, { x: rs.x, y: rs.y }, opt.roseR ?? 9, pose.spin || 0, pose.heat || 0, rs.z < -2 ? 1 : 0);
  for (let i = 0; i < W * H; i++) if (rb.px[i] >>> 24 && rs.z + 1.5 > zb[i]) out.px[i] = rb.px[i];
  // the finish: rim of light, coloured outline
  let f = P.rimLight(out, BARK); f = P.rimLight(f, MOSS); f = P.rimLight(f, CRIM);
  f = P.selout(f, BARK[2], OUTLINE);
  const hs = toS(heart), ms = toS(mouth);
  f.rose = { x: rs.x + 1, y: rs.y + 1 }; f.heart = { x: hs.x + 1, y: hs.y + 1 }; f.mouth = { x: ms.x + 1, y: ms.y + 1 };
  return f;
}

// the colour of one surface pixel: lit by the light, a little darker the further back it sits, with strands
// twisting round a limb (grooves between them), moss bands, moss on the shoulders' tops
function shade(q, p, n, x, y, cy, sy) {
  let lit = 0.16 + 0.74 * dot(n, LIGHT), mat = q.mat;
  if (q.core) lit -= 0.45;                                   // (between the strands: in shadow)
  lit += 0.02 * p.z;                                       // (depth: the far side a touch darker)
  if (mat === "eye") return GLOW[4];
  if (mat === "glow") return GLOW[Math.max(1, P.band(0.5 + 0.5 * lit, 5, x, y, 0.3))];
  if (mat === "dark") return BARK[lit > 0.7 ? 1 : 0];
  if (mat === "crimtip") return lit > 0.75 ? PALE : CRIM[Math.max(2, P.band(lit, 6, x, y, 0.3))];
  if (q.kind === "cone" && (q.strands || q.bands)) {
    const ax = sub(q.B, q.A), L = len(ax), t = Math.max(0, Math.min(1, dot(sub(p, q.A), ax) / (L * L)));
    const u = norm(cross(ax, v(0, 0, 1))), w = norm(cross(u, ax)), r = sub(p, add(q.A, mul(ax, t)));
    const ang = Math.atan2(dot(r, w), dot(r, u));
    for (const [bt, bm] of q.bands || []) if (Math.abs(t - bt + 0.08 * Math.sin(ang)) < 1.1 / L) mat = bm;
    if (mat === "bark" && q.strands && Math.sin(ang * q.strands + t * L * 0.32 * (q.twist || 1)) < -0.6) lit -= 0.32;
  }
  if (q.mossTop && n.y < -0.45) mat = "moss";
  const ramp = mat === "moss" ? MOSS : mat === "crim" ? CRIM : BARK;
  return ramp[P.band(lit, ramp.length, x, y, 0.3)];
}

module.exports = { render, build };
if (require.main === module) {
  const fr = [];
  for (const yaw of [0, 0.5, 1.0, Math.PI / 2, -Math.PI / 2, Math.PI]) fr.push({ buf: render({ yaw }), label: "yaw " + yaw.toFixed(2) });
  P.save(P.sheet(fr, { cols: 6, scale: 3 }), "/tmp/b3d.png");
}
