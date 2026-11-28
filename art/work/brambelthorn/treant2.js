// Brambelthorn drawn by code, second pass (user, 28 Nov: "can we try the code version, but refining it to make it
// look better. you may make any creative choices you need to"). A skeleton of joints posed by angles, and every
// part drawn fresh for each pose, so he moves without any picture being turned:
//   limbs      braided from three strands of wood that twist round each other (grooves between them), thorns
//              jutting from their outer edge, pink sap glowing in a crack here and there
//   body       a deep chest of strands caging a glowing heart, a narrow waist, mossy shoulder plates
//   head       a long wooden mask thrust forward, a crest of spikes, eyes glowing from under a heavy brow,
//              antlers branching up and back with a few red leaves caught in them
//   rose fist  rings of pointed, curling petals round a hot core
//   claw hand  four raking fingers ending in long crimson claws
//   feet       roots splaying into the ground
// Lit from up and to the left, hue-shifted ramps, dither only where tones meet, a rim of light, a two-colour
// outline. About 74 tall with the antlers, facing right.
const P = require("/home/claude/mankidev/codixel/core/pixel.js");
const PICHAND = JSON.parse(require("fs").readFileSync(__dirname + "/pichand.json", "utf8"));
// the hand is a picture, so it is turned with the arm like RotSprite: blown up 8x with scale2x (which keeps its
// edges and lines crisp instead of blurring them), turned, and sampled back down one pixel at a time
const HAND8 = (() => {
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (const [x, y] of PICHAND) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
  let w = x1 - x0 + 3, h = y1 - y0 + 3, g = Array.from({ length: h }, () => Array(w).fill(null));
  for (const [x, y, r, gg, b] of PICHAND) g[y - y0 + 1][x - x0 + 1] = (r << 16) | (gg << 8) | b;
  const at = (g, x, y) => (y < 0 || y >= g.length || x < 0 || x >= g[0].length) ? null : g[y][x];
  for (let k = 0; k < 3; k++) {
    const n = Array.from({ length: g.length * 2 }, () => Array(g[0].length * 2).fill(null));
    for (let y = 0; y < g.length; y++) for (let x = 0; x < g[0].length; x++) {
      const P0 = g[y][x], A = at(g, x, y - 1), B = at(g, x + 1, y), Cc = at(g, x - 1, y), Dd = at(g, x, y + 1);
      let e0 = P0, e1 = P0, e2 = P0, e3 = P0;
      if (A !== Dd && Cc !== B) { if (Cc === A) e0 = A; if (A === B) e1 = B; if (Dd === Cc) e2 = Cc; if (B === Dd) e3 = Dd; }
      n[y * 2][x * 2] = e0; n[y * 2][x * 2 + 1] = e1; n[y * 2 + 1][x * 2] = e2; n[y * 2 + 1][x * 2 + 1] = e3;
    }
    g = n;
  }
  return { g, ox: (x0 - 1) * 8, oy: (y0 - 1) * 8 };    // (8x picture, and where its corner is from the wrist)
})();
const C = (a) => a.map(P.col);
const BARK = C([[34, 18, 24], [60, 36, 34], [94, 58, 46], [132, 86, 62], [172, 120, 84], [208, 158, 112]]);
const BARK_FAR = C([[24, 12, 20], [44, 26, 28], [68, 42, 38], [96, 62, 50], [126, 86, 64], [150, 108, 80]]);
const MOSS = C([[38, 42, 22], [70, 76, 28], [106, 106, 34], [144, 138, 48], [178, 168, 70]]);
const CRIM = C([[46, 8, 30], [84, 14, 46], [128, 22, 64], [172, 34, 82], [214, 64, 108], [240, 122, 148]]);
const GLOW = C([[150, 18, 82], [214, 46, 132], [252, 104, 180], [255, 182, 226], [255, 238, 248]]);
const PALE = P.col([248, 214, 196]);
const OUTLINE = P.col([24, 12, 18]);
const V = (x, y) => ({ x, y });
const add = (a, b) => V(a.x + b.x, a.y + b.y), sub = (a, b) => V(a.x - b.x, a.y - b.y), mul = (a, k) => V(a.x * k, a.y * k);
const rot = (v, a) => V(v.x * Math.cos(a) - v.y * Math.sin(a), v.x * Math.sin(a) + v.y * Math.cos(a));
const dir = (a, l) => V(Math.cos(a) * l, Math.sin(a) * l);
const len = (v) => Math.hypot(v.x, v.y), norm = (v) => mul(v, 1 / (len(v) || 1));
const perp = (v) => V(-v.y, v.x);

// the joints of a pose: angles (radians) added to the rest pose; dx, dy move the whole body
function skeleton(p = {}) {
  const g = (k) => p[k] || 0;
  const hips = V(36 + g("dx"), 44 + g("dy"));
  const ta = g("torso");
  // side: 0 = facing out of the screen as he stands to fight, 1 = turned sideways to walk (user, 28 Nov: "can he
  // turn sideways somehow?"); in between he is turning. Turned, shoulders and hips close up one behind the other,
  // the legs hang straight under him and the far ones (his right) go behind ("his right leg shoud go behind")
  const u = Math.max(0, Math.min(1, g("side"))), lp = (a, b) => a + (b - a) * u, LV = (a, b) => V(lp(a.x, b.x), lp(a.y, b.y));
  const T = (v) => add(hips, rot(v, ta));
  const chest = T(V(1, -14)), neck = T(LV(V(5, -24), V(4, -24)));
  let shB = T(LV(V(-6, -20), V(-2, -21))), shF = T(LV(V(9, -19), V(1, -19)));
  if (p.roseFar) [shB, shF] = [shF, shB];   // (the rose arm from the far shoulder, the claw arm from the near one)
  const head = add(neck, rot(V(3, -3), g("head")));
  // arms: shoulder -> elbow -> hand, each a length at an angle
  // (turned with the claw arm near, it hangs a little forward of him, clear of his body)
  const aB1 = lp(1.9, p.roseFar ? 1.3 : 1.75) + ta + g("armB"), aB2 = aB1 + 0.2 + g("handB");
  const elB = add(shB, dir(aB1, 11)), haB = add(elB, dir(aB2, 9));
  const aF1 = lp(1.0, 1.3) + (p.roseFar ? 0.3 : 0) + ta + g("armF"), aF2 = aF1 - 0.15 + g("roseF");
  const elF = add(shF, dir(aF1, 11)), haF = add(elF, dir(aF2, 9));
  // legs: hip -> knee -> ankle
  let hB = T(LV(V(-4, 2), V(-1, 2))), hF = T(LV(V(5, 2), V(2, 2)));
  if (p.roseFar) [hB, hF] = [hF, hB];       // (and the near hip is his left one)
  const lB1 = lp(1.95, 1.62) + g("legB"), lB2 = lB1 + lp(-0.25, 0) + g("shinB");
  const lF1 = lp(1.2, 1.5) + g("legF"), lF2 = lF1 + lp(0.25, 0) + g("shinF");
  const knB = add(hB, dir(lB1, 13)), anB = add(knB, dir(lB2, 12));
  const knF = add(hF, dir(lF1, 13)), anF = add(knF, dir(lF2, 12));
  return { hips, chest, neck, head, shB, elB, haB, aB2, shF, elF, haF, aF2, hB, knB, anB, hF, knF, anF, ta, ha: g("head"), u };
}

// ------------------------------------------------------------------ drawing
function drawer(buf) {
  const W = buf.w, H = buf.h;
  const has = (x, y) => x >= 0 && y >= 0 && x < W && y < H && buf.px[y * W + x] >>> 24;
  const put = (x, y, c) => { x = Math.round(x); y = Math.round(y); if (x >= 0 && y >= 0 && x < W && y < H) buf.pset(x, y, c); };
  const solid = (prims, cols, k = 0.55) => P.solid(buf, prims, cols, { k, ambient: 0.2 });
  // a limb braided from three twisting strands
  function braid(a, b, r0, r1, cols, phase = 0, strands = 3) {
    const prims = [], n = Math.max(3, Math.ceil(len(sub(b, a)) / 2.5)), nrm = norm(perp(sub(b, a)));
    for (let s = 0; s < strands; s++) {
      let prev = null;
      for (let i = 0; i <= n; i++) {
        const t = i / n, r = r0 + (r1 - r0) * t;
        const off = mul(nrm, r * 0.48 * Math.sin(phase + t * 5.0 + s * 2.094));
        const q = add(add(a, mul(sub(b, a), t)), off);
        if (prev) prims.push(P.cap(prev.x, prev.y, q.x, q.y, r * 0.62, r * 0.62));
        prev = q;
      }
    }
    prims.push(P.cap(a.x, a.y, b.x, b.y, r0 * 0.7, r1 * 0.7));   // (a core, so the strands never part)
    solid(prims, cols, 0.42);
    // the grooves between the strands: where a strand passes in front, its trailing edge is a dark line, so the
    // strands read as twisting round each other
    const m = Math.ceil(len(sub(b, a)) * 2);
    for (let st = 0; st < strands; st++) for (let i = 1; i < m; i++) {
      const t = i / m, r = r0 + (r1 - r0) * t, ph = phase + t * 5.0 + st * 2.094;
      if (Math.cos(ph) < 0.15) continue;                         // (behind: hidden)
      const q = add(add(a, mul(sub(b, a), t)), mul(nrm, r * 0.48 * Math.sin(ph) - r * 0.55));
      if (has(Math.round(q.x), Math.round(q.y)) && has(Math.round(q.x + nrm.x * 2), Math.round(q.y + nrm.y * 2))) {
        put(q.x, q.y, cols[Math.cos(ph) > 0.7 ? 0 : 1]);
        // and the ridge of the strand beside it, catching the light
        const q2 = add(q, nrm);
        if (Math.cos(ph) > 0.55 && has(Math.round(q2.x), Math.round(q2.y))) put(q2.x, q2.y, cols[4]);
      }
    }
  }
  // pink sap glowing in a crack along a limb
  function sap(a, b, t0, t1, side, r) {
    const nrm = norm(perp(sub(b, a)));
    for (let t = t0; t <= t1; t += 0.06) {
      const q = add(add(a, mul(sub(b, a), t)), mul(nrm, side * r * 0.25 * Math.sin(t * 9)));
      if (has(Math.round(q.x), Math.round(q.y))) put(q.x, q.y, GLOW[t > (t0 + t1) / 2 - 0.08 && t < (t0 + t1) / 2 + 0.08 ? 2 : 1]);
    }
  }
  // a thorn: from a point on a limb's edge outward, two pixels at the root, crimson to a pale point
  function thorn(at, out, l = 4) {
    // hooked: it curves a little toward its tip, two pixels thick for its first half, dark crimson at the root
    // and lighter along it to a pale point
    let o = norm(out), q = at;
    const side = perp(o);
    for (let i = 0; i <= l; i++) {
      put(q.x, q.y, i === l ? PALE : CRIM[Math.min(5, 1 + Math.floor(i * 4 / l))]);
      if (i < l / 2) put(q.x + side.x, q.y + side.y, CRIM[i === 0 ? 0 : 1]);
      q = add(q, o);
      o = norm(add(o, mul(side, 0.12)));
    }
  }
  // thorns along a limb's outer edge
  function thorns(a, b, r0, r1, side, ts, l = 4) {
    const nrm = mul(norm(perp(sub(b, a))), side), along = norm(sub(b, a));
    for (const t of ts) {
      const r = r0 + (r1 - r0) * t, base = add(add(a, mul(sub(b, a), t)), mul(nrm, r - 0.5));
      thorn(base, add(nrm, mul(along, 0.55)), l);
    }
  }
  // a vine band wrapping a limb: a slanted moss stripe, lit along its upper edge, crumbly
  function band(a, b, t, r, slant = 0.6) {
    const d = sub(b, a), L = len(d), u = norm(d), c = add(a, mul(d, t));
    for (let y = Math.floor(c.y - r - 4); y <= c.y + r + 4; y++) for (let x = Math.floor(c.x - r - 4); x <= c.x + r + 4; x++) {
      if (!has(x, y)) continue;
      const px = x + 0.5 - c.x, py = y + 0.5 - c.y, al = px * u.x + py * u.y, ac = -px * u.y + py * u.x;
      if (Math.abs(ac) > r + 0.8) continue;
      const off = al - ac * slant;
      if (Math.abs(off) > 1.4 + (((x * 7 + y * 13) % 5) === 0 ? 0.6 : 0)) continue;
      put(x, y, MOSS[off < -0.6 ? 4 : off > 0.7 ? 1 : 2 + (ac < 0 ? 1 : 0)]);
    }
  }
  // a pointed leaf: dark at the root, lighter to its point, a midrib, the far half a step darker
  function leaf(a, b, w0, cols = CRIM) {
    const d = sub(b, a), L = len(d), u = norm(d);
    for (let y = Math.floor(Math.min(a.y, b.y) - w0 - 1); y <= Math.max(a.y, b.y) + w0 + 1; y++)
      for (let x = Math.floor(Math.min(a.x, b.x) - w0 - 1); x <= Math.max(a.x, b.x) + w0 + 1; x++) {
        const px = x + 0.5 - a.x, py = y + 0.5 - a.y, t = (px * u.x + py * u.y) / L, s = -px * u.y + py * u.x;
        if (t < 0 || t > 1) continue;
        const hw = w0 * Math.sin(Math.PI * Math.min(1, 0.22 + t)) * Math.pow(1 - t, 0.7);
        if (Math.abs(s) > hw) continue;
        let k = P.band(0.3 + 0.55 * t, 5, x, y, 0.25);
        if (s > 0.5) k = Math.max(0, k - 1);
        if (Math.abs(s) < 0.45) k = Math.min(5, k + 1);
        put(x, y, cols[k]);
      }
  }
  // a soft glow added over what's there (light of its own)
  function glow(c, r, col, a) {
    const cc = P.unpack(col);
    for (let y = Math.floor(c.y - r); y <= c.y + r; y++) for (let x = Math.floor(c.x - r); x <= c.x + r; x++) {
      if (x < 0 || y < 0 || x >= W || y >= H) continue;
      const d = Math.hypot(x + 0.5 - c.x, y + 0.5 - c.y) / r;
      if (d >= 1) continue;
      const k = a * Math.pow(1 - d, 1.5), i = y * W + x, o = buf.px[i];
      if (!(o >>> 24)) continue;
      const oc = P.unpack(o);
      buf.pset(x, y, [oc[0] + (cc[0] - oc[0]) * k, oc[1] + (cc[1] - oc[1]) * k, oc[2] + (cc[2] - oc[2]) * k]);
    }
  }
  return { has, put, solid, braid, sap, thorn, thorns, band, leaf, glow };
}

// the rose: rings of pointed petals round a hot core, the outer ring curling back with lit rims
function rose(D, c, R, spin = 0, heat = 0, far = 0) {   // (far: a shade darker, behind him)
  for (let y = Math.floor(c.y - R - 2); y <= c.y + R + 2; y++) for (let x = Math.floor(c.x - R - 2); x <= c.x + R + 2; x++) {
    const dx = x + 0.5 - c.x, dy = y + 0.5 - c.y, r = Math.hypot(dx, dy), th = Math.atan2(dy, dx) - spin, light = -0.24 * (dx + dy) / R;
    if (r < 1.3 + heat) { D.put(x, y, GLOW[4]); continue; }
    if (r < 2.5 + heat) { D.put(x, y, GLOW[3]); continue; }
    let k;
    if (r < R * 0.45) {
      const sp = Math.sin(th * 2 + r * 1.8);
      k = P.band(0.6 + 0.14 * sp + light, 6, x, y, 0.3);
      if (sp < -0.72) k = Math.max(0, k - 2);
    } else {
      const rings = [[6, 0.52, 0.6, R * 0.3, R * 0.78], [7, 0.0, 0.5, R * 0.55, R + 1.4]];
      let hit = null;
      for (const ring of rings) {
        const [n, ro, wd, r0, r1] = ring, kk = Math.round((th - ro) / (2 * Math.PI / n)), d = th - ro - kk * 2 * Math.PI / n;
        const t = (r - r0) / (r1 - r0), half = wd * (1 - Math.pow(Math.max(0, t), 3.2));
        if (t >= 0 && t <= 1 && Math.abs(d) <= half) hit = [ring, t, d, half];
      }
      if (!hit) continue;
      const [ring, t, d, half] = hit, outer = ring[0] === 7;
      k = P.band((outer ? 0.24 : 0.44) + 0.46 * t + light - 0.1 * d / half, 6, x, y, 0.3);
      if (Math.abs(d) > half * 0.76) k = Math.max(0, k - 1);         // the crease against the next petal
      if (outer && t > 0.78 && d < 0) k = Math.min(5, k + 1);        // the curled-back lip, catching the light
    }
    D.put(x, y, CRIM[Math.max(0, Math.min(5, k - far))]);
  }
  for (const [ox, oy] of [[-1, -1], [0, 0], [1, 1]]) D.put(c.x + ox, c.y + oy, GLOW[4]);  // a crack of light
  D.glow(c, 3.5 + heat * 2, GLOW[3], 0.5 + heat * 0.3);
}

// the back of the rose fist, seen when he walks left (user, 28 Nov: "when branbelthorn is walking left you see the
// back of the flower instead of the front"): the backs of its outer petals, ridged and darker, curling round; five
// pointed green sepals spreading from the middle where it grows from his wrist; a little light leaking between the
// petals at the rim, no glowing core
function roseBack(D, c, R, spin = 0, heat = 0, toward = 0) {
  for (let y = Math.floor(c.y - R - 2); y <= c.y + R + 2; y++) for (let x = Math.floor(c.x - R - 2); x <= c.x + R + 2; x++) {
    const dx = x + 0.5 - c.x, dy = y + 0.5 - c.y, r = Math.hypot(dx, dy), th = Math.atan2(dy, dx) - spin, light = -0.24 * (dx + dy) / R;
    const n = 7, kk = Math.round((th - 0.2) / (2 * Math.PI / n)), d = th - 0.2 - kk * 2 * Math.PI / n;
    const t = r / (R + 1.2), half = 0.5 * (1 - Math.pow(Math.max(0, t), 3.4)) + 0.04;
    if (t > 1 || (t > 0.55 && Math.abs(d) > half)) {
      // between the petals at the rim: light leaking through
      if (t > 0.7 && t < 1.05 && Math.abs(d) < half + 0.12 && heat >= 0) D.put(x, y, GLOW[t > 0.9 ? 1 : 0]);
      continue;
    }
    let k = P.band(0.3 + 0.35 * t + light, 6, x, y, 0.3) - 1;
    if (Math.abs(d) < 0.07 && t > 0.3) k -= 1;                    // each petal's ridge down its back
    if (t > 0.9) k += 1;                                           // its lip curling over, catching the light
    D.put(x, y, CRIM[Math.max(0, Math.min(5, k))]);
  }
  // the sepals: five green points spreading from the middle, over the petals
  for (let i = 0; i < 5; i++) {
    const a = spin + i * (Math.PI * 2 / 5) + 0.5, L = R * 0.72;
    for (let q = 0; q <= L; q += 0.5) {
      const w = 1.6 * (1 - q / L) + 0.2, cx = c.x + Math.cos(a) * q, cy = c.y + Math.sin(a) * q;
      for (let o = -w; o <= w; o += 0.5) {
        const px = cx - Math.sin(a) * o, py = cy + Math.cos(a) * o, lit = -0.3 * (Math.cos(a) + Math.sin(a)) + (o > 0 ? -0.15 : 0.1);
        D.put(px, py, MOSS[Math.max(0, Math.min(4, 2 + Math.round(lit * 3) - (q > L - 1 ? 1 : 0)))]);
      }
    }
  }
  // the calyx: the knot it grows from
  D.solid([P.ell(c.x, c.y, 2.2, 2.2, 0)], MOSS, 0.5);
  D.put(c.x - 1, c.y - 1, MOSS[4]);
}

// ------------------------------------------------------------------ the whole figure
function draw(pose = {}, opt = {}) {
  // (pad: room round him for a raised arm or a flung claw; the skeleton moves in by it)
  const pad = opt.pad ?? 0, Wd = (opt.w ?? 84) + pad * 2, Hd = (opt.h ?? 80) + pad, G = (opt.ground ?? 76) + pad;
  const buf = new P.Buf(Wd, Hd);
  const D = drawer(buf);
  const s = skeleton({ ...pose, dx: (pose.dx || 0) + pad, dy: (pose.dy || 0) + pad });
  const heat = pose.heat || 0;
  let mouthP = V(0, 0);
  // roots: from the ankle, splaying out to the ground, each a short braid
  const roots = (an, cols, spread, ph) => {
    D.solid([P.cap(an.x, an.y - 3, an.x, an.y + 1, 3.6, 4.0)], cols, 0.5);
    for (const [ex, lift, w] of spread) {
      const tip = V(an.x + ex, Math.min(G, an.y + 9) - lift), mid = V(an.x + ex * 0.45, an.y + 3);
      D.solid([P.cap(an.x, an.y, mid.x, mid.y, 2.4 * w, 1.8 * w), P.cap(mid.x, mid.y, tip.x, tip.y, 1.8 * w, 0.6)], cols, 0.5);
    }
  };
  // the claw arm (from the far shoulder, or the near one when the rose arm is the far one)
  const clawArm = (cols) => {
    D.braid(s.shB, s.elB, 3.6, 2.9, cols, 0.9);
    D.braid(s.elB, s.haB, 2.9, 2.4, cols, 2.1);
    D.band(s.shB, s.elB, 0.55, 3.2);
    // the clawed hand of the first picture, turned with the arm
    D.solid([P.cap(s.haB.x, s.haB.y, add(s.haB, dir(s.aB2, 2)).x, add(s.haB, dir(s.aB2, 2)).y, 2.6, 2.6)], cols, 0.55);
    // turned by how far the arm has turned from where it hangs at rest (at rest the hand is the picture exactly)
    const o = add(s.haB, dir(s.aB2, 0.5)), turn = s.aB2 - REST_AB2, cs = Math.cos(-turn), sn = Math.sin(-turn);
    const ox = Math.round(o.x), oy = Math.round(o.y);
    for (let y = -22; y <= 22; y++) for (let x = -22; x <= 22; x++) {
      let lx = (x + 0.5) * cs - (y + 0.5) * sn, ly = (x + 0.5) * sn + (y + 0.5) * cs;    // (back into the picture)
      // turning sideways the hand turns over about the arm with him, so its thumb ends up pointing the way he walks
      // (user, 28 Nov: "when he walks right the thumb should point right", then "the sprite flips are a little off
      // when he turns"): its width across the arm narrows to an edge at half turned and opens out again mirrored,
      // never a sudden flip
      if (s.u > 0) {
        const dx = Math.cos(REST_AB2), dy = Math.sin(REST_AB2), along = lx * dx + ly * dy, across = -lx * dy + ly * dx;
        const k0 = Math.cos(Math.PI * s.u), k = Math.sign(k0 || 1) * Math.max(0.22, Math.abs(k0));
        const ac = across / k;
        lx = along * dx - ac * dy; ly = along * dy + ac * dx;
      }
      const gx = Math.floor(lx * 8 - HAND8.ox), gy = Math.floor(ly * 8 - HAND8.oy);
      const v = HAND8.g[gy] && HAND8.g[gy][gx];
      if (v != null) D.put(ox + x, oy + y, P.col([v >> 16, (v >> 8) & 255, v & 255]));
    }
  };
  // the rose arm
  let rc = V(0, 0);
  const roseArm = (cols) => {
    D.solid([P.ell(s.elF.x, s.elF.y, 4.0, 3.6, 0.6)], cols, 0.6);
    D.braid(s.shF, s.elF, 4.2, 3.6, cols, 1.2);
    D.braid(s.elF, s.haF, 3.8, 3.6, cols, 2.6);
    D.sap(s.elF, s.haF, 0.2, 0.6, -1, 3.8);
    D.band(s.shF, s.haF, 0.56, 4.1, 0.3);
    D.band(s.shF, s.haF, 0.84, 4.0, 0.3);
    D.thorns(s.elF, s.haF, 3.8, 3.6, -1, [0.35], 5);
    rc = add(s.haF, dir(s.aF2, 5.5));
    // turned sideways with the rose arm near (walking left, once mirrored) its back is toward you
    if (s.u > 0.5 && !roseFar) roseBack(D, rc, opt.roseR ?? 9, pose.spin || 0, heat);
    else rose(D, rc, opt.roseR ?? 9, pose.spin || 0, heat, cols === BARK_FAR ? 1 : 0);
  };
  // his left leg (the back one as he faces you) and his right leg (in front)
  const legLeft = (cols) => {
    roots(s.anB, cols, [[-9, 0, 1], [-5, -1, 0.9], [2, 0, 0.9], [6, 1, 0.8]]);
    D.braid(s.hB, s.knB, 4.2, 3.4, cols, 0.4);
    D.braid(s.knB, s.anB, 3.4, 3.3, cols, 1.6);
    D.band(s.hB, s.anB, 0.62, 3.6);
    D.thorns(s.knB, s.anB, 3.4, 3.3, -1, [0.4], 4);
  };
  const legRight = (cols) => {
    D.solid([P.ell(s.knF.x, s.knF.y, 4.4, 3.8, 0.4)], cols, 0.6);
    roots(s.anF, cols, [[-8, 0, 1], [-3, -1, 0.9], [4, -1, 1], [9, 0, 0.9]]);
    D.braid(s.hF, s.knF, 4.6, 3.8, cols, 2.4);
    D.braid(s.knF, s.anF, 3.8, 3.7, cols, 0.7);
    D.sap(s.hF, s.knF, 0.25, 0.75, 1, 4.2);
    D.band(s.hF, s.anF, 0.3, 4.4);
    D.band(s.hF, s.anF, 0.72, 4.0);
    D.thorns(s.knF, s.anF, 3.8, 3.7, 1, [0.45], 5);
  };
  const roseFar = !!pose.roseFar;
  if (roseFar) roseArm(BARK_FAR);
  // --- far side. His right side is the rose arm, the leg in front and the antler sweeping right as he faces you
  // (user, 28 Nov: "everything on the right side of the character goes to the back when walking right and front
  // when walking left"); walking right (roseFar) his right side goes behind, darker, and his left comes in front
  if (roseFar) legRight(BARK_FAR); else legLeft(BARK_FAR);
  if (!roseFar) clawArm(BARK_FAR);
  // --- the body: chest of strands round the heart, waist, pelvis
  const waist = add(s.hips, rot(V(0, -6), s.ta));
  D.braid(waist, s.chest, 4.4, 7.4, BARK, 0.2, 4);
  D.solid([P.ell(s.chest.x + s.u, s.chest.y - 1, 8.2 - 1.8 * s.u, 7.6, s.ta + 0.15), P.ell(s.hips.x, s.hips.y, 5.6 - 1.2 * s.u, 3.8, s.ta)], BARK, 0.6);
  D.braid(s.hips, waist, 5.0, 4.4, BARK, 1.1);
  // a vine across the belly; mossy shoulder plates, a thorn on the near one
  D.band(s.chest, s.hips, 0.8, 6.0, -0.5);
  for (const sh of [s.shB, s.shF]) {
    D.solid([P.ell(sh.x, sh.y, 4.8, 3.4, s.ta + (sh === s.shF ? 0.35 : -0.35))], BARK, 0.6);
    for (let y = Math.floor(sh.y - 4); y <= sh.y; y++) for (let x = Math.floor(sh.x - 5); x <= sh.x + 5; x++)
      if (D.has(x, y) && !D.has(x, y - 2) && ((x * 7 + y * 3) % 6) !== 0) D.put(x, y, MOSS[!D.has(x, y - 1) ? 4 : 2]);
  }
  D.thorn(add(s.shF, V(2, -3)), V(0.6, -1), 4);
  // the heart: a hot core seen through a cage of thin strands, its glow spilling over the wood
  const hc = add(s.chest, rot(V(1.5 + 4.4 * s.u, -1.5 * s.u), s.ta)), hrx = 4.4 - 1.8 * s.u;   // (turned, the heart shows at his front)
  for (let y = Math.floor(hc.y - 7); y <= hc.y + 7; y++) for (let x = Math.floor(hc.x - 6); x <= hc.x + 6; x++) {
    const dx = (x + 0.5 - hc.x) / hrx, dy = (y + 0.5 - hc.y) / 5.6, q = dx * dx + dy * dy;
    if (q > 1 || !D.has(x, y)) continue;
    D.put(x, y, GLOW[Math.min(4, 1 + P.band(0.95 * (1 - q) + heat * 0.15, 4, x, y, 0.3))]);
  }
  D.glow(hc, 10 + heat * 5, GLOW[2], 0.3 + heat * 0.35);
  for (const [a0, b0] of [[V(-5, -6), V(4, 7)], [V(5, -6), V(-3, 7)]]) {
    const pa = add(hc, rot(a0, s.ta)), pb = add(hc, rot(b0, s.ta)), n = Math.ceil(len(sub(pb, pa)) * 2);
    for (let i = 0; i <= n; i++) { const q = add(pa, mul(sub(pb, pa), i / n)); if (D.has(Math.round(q.x), Math.round(q.y))) D.put(q.x, q.y, BARK[1]); }
  }
  D.sap(add(s.chest, V(-6, -4)), add(s.hips, V(-3, -2)), 0.55, 0.95, 1, 5);
  for (const [x0, n] of [[-3, 4], [-1, 6], [1, 3]]) for (let i = 1; i <= n; i++) {
    const q = add(s.shB, V(x0 + (i > 3 ? 1 : 0), i));
    if (i < n || D.has(Math.round(q.x), Math.round(q.y))) D.put(q.x, q.y, MOSS[i === n ? 1 : 2]);
  }
  // --- the leaves hanging from the waist, pointed, layered
  const lw = add(s.hips, V(0, 2));
  D.leaf(add(lw, V(-3, 0)), add(lw, V(-6, 12)), 2.6);
  D.leaf(add(lw, V(3, 0)), add(lw, V(6, 13)), 2.6);
  D.leaf(lw, add(lw, V(0, 16)), 3.2);
  // --- the near leg
  if (roseFar) legLeft(BARK); else legRight(BARK);
  // --- the head: a long mask thrust forward, a crest, glowing eyes under the brow; antlers with red leaves
  const hd = s.head, ha = s.ha + s.ta * 0.5;
  const H = (x, y) => add(hd, rot(V(x * 1.2, y * 1.2), ha));
  // (user: "his head looks a little detached from his body"): a thick neck braided up out of his chest, its
  // strands running on into the back of the head, a moss collar where it leaves the shoulders
  const nb = add(s.chest, rot(V(2, -5), s.ta));
  D.braid(nb, add(hd, rot(V(-1, 2), ha)), 4.4, 3.4, BARK_FAR, 0.8);
  D.band(nb, hd, 0.25, 4.8, -0.3);
  // horns (user: "make his horns look more evil"): no branching antlers but two great horns of black-heart wood,
  // thick at the skull, sweeping back and then hooking up and forward to a sharp crimson point, barbed with thorns
  // along their outer curve; the far one darker
  const horn = (root, a0, bend, n, cols, far) => {
    const pts = [root];
    let q = root, a = a0;
    for (let i = 0; i < n; i++) { q = add(q, dir(a, 2.2)); a += bend * (i < 2 ? 0.4 : 1.2); pts.push(q); }
    const prims = [];
    for (let i = 0; i < pts.length - 1; i++) {
      const r0 = 2.7 * (1 - i / n) + 0.45, r1 = 2.7 * (1 - (i + 1) / n) + 0.45;
      prims.push(P.cap(pts[i].x, pts[i].y, pts[i + 1].x, pts[i + 1].y, r0, r1));
    }
    D.solid(prims, cols, 0.5);
    // ridges round it like a ram's, and the point blooding to crimson
    const tip = pts[pts.length - 1], pre = pts[pts.length - 2];
    D.put(pre.x, pre.y, CRIM[2]); D.put(tip.x, tip.y, CRIM[4]);
    D.put(tip.x + Math.cos(a) , tip.y + Math.sin(a), PALE);
    // barbs along the outer curve, pointing back
    return pts;
  };
  // antlers (user, 28 Nov: "make the horns look more like antlers one curving left and up and the other right and
  // up"): a beam from each side of the skull reaching out sideways and curving up, with tines rising off it, the
  // tips blooding to crimson
  const antler = (root, a0, bend, n, cols) => {
    let q = root, a = a0;
    const pts = [q];
    for (let i = 0; i < n; i++) { q = add(q, dir(a, 1.9)); a += bend * (i < 3 ? 0.2 : 1.35); pts.push(q); }
    const prims = [];
    for (let i = 0; i < pts.length - 1; i++) {
      const r0 = 1.6 * (1 - i / n) + 0.55, r1 = 1.6 * (1 - (i + 1) / n) + 0.55;
      prims.push(P.cap(pts[i].x, pts[i].y, pts[i + 1].x, pts[i + 1].y, r0, r1));
    }
    // tines rising off the beam's outer half, leaning the way the beam goes
    const side = Math.sign(Math.cos(a0));
    const tips = [pts[pts.length - 1]];
    for (const [k, l] of [[2, 4.0], [4, 3.2]]) {
      const b = pts[k], t = add(add(b, dir(-Math.PI / 2 + side * 0.5, l * 0.6)), dir(-Math.PI / 2 + side * 0.1, l * 0.4));
      prims.push(P.cap(b.x, b.y, add(b, dir(-Math.PI / 2 + side * 0.5, l * 0.6)).x, add(b, dir(-Math.PI / 2 + side * 0.5, l * 0.6)).y, 0.95, 0.7));
      prims.push(P.cap(b.x, b.y, t.x, t.y, 0.9, 0.5));
      tips.push(t);
    }
    D.solid(prims, cols, 0.5);
    for (const t of tips) D.put(t.x, t.y, CRIM[3]);
  };
  // his left antler (out to the left and up) and his right (out to the right and up); the far one first, darker
  const antlerL = (cols) => antler(H(-2.5 + 1.5 * s.u, -3.2 - 0.6 * s.u), Math.PI + 0.2 + 0.25 * s.u, 0.3, 8, cols);
  const antlerR = (cols) => antler(H(1.5 - 0.5 * s.u, -4.2), -0.2 - 0.25 * s.u, -0.3, 8, cols);
  if (roseFar) { antlerR(BARK_FAR); antlerL(BARK); } else { antlerL(BARK_FAR); antlerR(BARK); }
  // the head (user, 28 Nov: "he has a weird nose. can you make his head more like the reference"): the wooden
  // mask of the pictures, placed pixel by pixel (at this size a face needs every pixel chosen): a wide brow, two
  // slanted eyes glowing in dark sockets, a ridge down the middle, the jaw narrowing to a sharp chin; a crown of
  // bark blades fanning back from the skull. Turned with the head by looking each pixel up in the template.
  const MASK = [
    "....mll.....",
    "...mlLLl....",
    "..bmlLHHLl..",
    ".bmlkkLLkkl.",
    ".bmkegLLkge.",
    ".bmlkLLLLkl.",
    "..bmlLHLll..",
    "..bmmlLlmb..",
    "...bmdLdm...",
    "....bmlmb...",
    ".....bmb....",
    ".....bm.....",
    "......b.....",
  ];
  // turned sideways, his face in profile, looking the way he walks: the brow jutting over one slanted eye, the
  // cheek, a crack of a mouth, the long chin thrust forward and down
  const SIDE_MASK = [
    "..mll....",
    ".mlLLl...",
    "bmlLHHl..",
    "bmlLkkkL.",
    "bmlkegkl.",
    "bmlLLLLLm",
    "bmmlLHLlm",
    ".bmmlLLld",
    "..bmlLLm.",
    "...bmlLm.",
    "....bmlb.",
    ".....bmb.",
    "......b..",
  ];
  const side = s.u > 0.5, MK = side ? SIDE_MASK : MASK;
  const MC = { d: BARK[0], b: BARK[1], m: BARK[2], l: BARK[3], L: BARK[4], H: BARK[5], k: P.col([20, 8, 16]), e: GLOW[4], g: GLOW[2] };
  // the crown of blades behind it
  for (const [x, y, ang, l] of [[-3, -2, -2.65, 4], [-3, 1, -3.0, 3]]) {
    const r0 = H(x, y), r1 = add(r0, rot(dir(ang, l), ha));
    D.solid([P.cap(r0.x, r0.y, r1.x, r1.y, 1.6, 0.4)], BARK_FAR, 0.5);
    D.put(r1.x, r1.y, CRIM[3]);
  }
  const mo = add(hd, rot(side ? V(-3.5, -5.5) : V(-6, -5.5), ha));
  mouthP = add(mo, rot(side ? V(8, 7.5) : V(6.5, 8.5), ha));
  for (let y = Math.floor(hd.y - 9); y <= hd.y + 10; y++) for (let x = Math.floor(hd.x - 9); x <= hd.x + 9; x++) {
    const l = rot(V(x + 0.5 - mo.x, y + 0.5 - mo.y), -ha), mx = Math.floor(l.x), my = Math.floor(l.y);
    if (my < 0 || my >= MK.length || mx < 0 || mx >= MK[my].length) continue;
    const ch = MK[my][mx];
    if (ch !== ".") D.put(x, y, MC[ch]);
  }
  if (side) D.glow(add(mo, rot(V(4.5, 4.5), ha)), 3.4, GLOW[2], 0.5);
  else {
    const eye1 = add(mo, rot(V(3.5, 4.5), ha)), eye2 = add(mo, rot(V(9.5, 4.5), ha));
    D.glow(eye1, 3, GLOW[2], 0.45); D.glow(eye2, 3, GLOW[2], 0.45);
  }
  // --- the arm in front: the rose arm, or the claw arm when he walks to the right (user, 28 Nov: "his flower hand
  // is going to be ion the back when he walks right and in the front when he walks left"): turned to the right
  // the rose arm hangs from the far shoulder behind his body, darker, and the claw arm comes in front
  if (roseFar) clawArm(BARK); else roseArm(BARK);
  // the finish: a rim of light toward it, then the outline from his own bark
  let out = P.rimLight(buf, BARK);
  out = P.rimLight(out, BARK_FAR);
  out = P.rimLight(out, MOSS);
  out = P.rimLight(out, CRIM);
  out = P.selout(out, BARK[2], OUTLINE);
  out.rose = add(rc, V(1, 1));          // (where the rose's core is, in the outlined picture)
  out.heart = add(hc, V(1, 1));
  out.mouth = add(mouthP, V(1, 1));
  return out;
}
const REST_AB2 = skeleton({}).aB2;
module.exports = { draw, skeleton, drawer, rose, GLOW, CRIM, BARK, MOSS, P };
if (require.main === module) {
  const b = draw({}, { pad: 6 });
  P.save(b, "/home/claude/codixel-work/code_treant2.png");
  console.log(b.w, b.h);
}
