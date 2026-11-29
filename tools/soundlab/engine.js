// Wisp Forge Sound Lab engine: the sound parts of game/scripts/audio.gd, ported line for line.
// Every part makes a Float32Array at RATE samples a second; rnd() stands in for Godot's randf().
const SL = (() => {
  const RATE = 22050, TAU = Math.PI * 2;
  const SOFT_KNEE = 0.7, SOFT_CEIL = 0.97, TAIL_FADE = 0.004;
  let seed = 4242;
  // a small seeded generator (mulberry32), so a sound sounds the same every time you play it
  function rnd() {
    seed |= 0; seed = (seed + 0x6D2B79F5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }
  const rrange = (a, b) => a + (b - a) * rnd();
  const fmod1 = (x) => x - Math.floor(x);           // fmod(ph, 1.0) for ph >= 0
  const buf = (sec) => new Float32Array(Math.max(0, Math.trunc(sec * RATE)));
  const clamp = (x, a, b) => Math.min(b, Math.max(a, x));

  function reso(x, f, q, s) {
    const w = TAU * f / RATE;
    const rr = 1.0 - w / (2.0 * q);
    const y = x * (1.0 - rr) + 2.0 * rr * Math.cos(w) * s[0] - rr * rr * s[1];
    s[1] = s[0]; s[0] = y;
    return y;
  }
  const P = {};
  P.noise = (sec, cutoff, decay, gain) => {
    const a = buf(sec); let lp = 0; const k = clamp(cutoff, 0.001, 1.0);
    for (let i = 0; i < a.length; i++) {
      const t = i / RATE;
      lp += (rnd() * 2 - 1 - lp) * k;
      a[i] = lp * Math.exp(-t * decay) * gain * Math.min(1, t * 250);
    }
    return a;
  };
  P.band = (sec, lo_k, hi_k, decay, gain, attack = 250.0) => {
    const a = buf(sec); let l1 = 0, l2 = 0;
    for (let i = 0; i < a.length; i++) {
      const t = i / RATE; const x = rnd() * 2 - 1;
      l1 += (x - l1) * hi_k; l2 += (x - l2) * lo_k;
      a[i] = (l1 - l2) * Math.exp(-t * decay) * gain * Math.min(1, t * attack);
    }
    return a;
  };
  P.sweep = (sec, f0, f1, shape, decay, gain, duty = 0.5) => {
    const a = buf(sec); let ph = 0;
    for (let i = 0; i < a.length; i++) {
      const t = i / RATE;
      const f = f0 + (f1 - f0) * (t / sec);
      ph += f / RATE;
      let x = Math.sin(ph * TAU);
      if (shape === "square") x = fmod1(ph) < duty ? 1 : -1;
      else if (shape === "saw") x = fmod1(ph) * 2 - 1;
      else if (shape === "triangle") { const u = fmod1(ph); x = u < 0.5 ? 4 * u - 1 : 3 - 4 * u; }
      a[i] = x * Math.exp(-t * decay) * gain * Math.min(1, t * 400);
    }
    return a;
  };
  P.drop = (sec, f0, f1, speed, decay, gain) => {
    const a = buf(sec); let ph = 0;
    for (let i = 0; i < a.length; i++) {
      const t = i / RATE;
      const f = f1 + (f0 - f1) * Math.exp(-t * speed);
      ph += f / RATE;
      a[i] = Math.sin(ph * TAU) * Math.exp(-t * decay) * gain * Math.min(1, t * 800);
    }
    return a;
  };
  P.fm = (sec, fc, ratio, index, decay, gain, idx_decay = 6.0) => {
    const a = buf(sec);
    for (let i = 0; i < a.length; i++) {
      const t = i / RATE;
      const md = Math.sin(t * fc * ratio * TAU) * index * Math.exp(-t * idx_decay);
      a[i] = Math.sin(t * fc * TAU + md) * Math.exp(-t * decay) * gain * Math.min(1, t * 900);
    }
    return a;
  };
  P.voice = (sec, f0, f1, form1, form2, decay, gain, vib = 0.0) => {
    const a = buf(sec); let ph = 0; const s1 = [0, 0], s2 = [0, 0];
    for (let i = 0; i < a.length; i++) {
      const t = i / RATE;
      const f = (f0 + (f1 - f0) * (t / sec)) * (1 + vib * Math.sin(t * 34));
      ph += f / RATE;
      const saw = fmod1(ph) * 2 - 1;
      const y = reso(saw, form1, 5, s1) + 0.6 * reso(saw, form2, 7, s2);
      a[i] = y * Math.exp(-t * decay) * gain * Math.min(1, t * 120) * Math.min(1, (sec - t) * 30);
    }
    return a;
  };
  P.grains = (sec, count, glen, bright, gain, decay) => {
    const a = buf(sec);
    for (let g = 0; g < count; g++) {
      const t0 = rnd() * sec * 0.7;
      const s0 = Math.trunc(t0 * RATE);
      const n = Math.trunc(glen * RATE * rrange(0.5, 1.5));
      const gg = gain * rrange(0.4, 1.0) * Math.exp(-t0 * decay);
      let lp = 0;
      for (let j = 0; j < n; j++) {
        if (s0 + j >= a.length) break;
        const x = rnd() * 2 - 1;
        lp += (x - lp) * bright;
        a[s0 + j] += lp * gg * (1 - j / n);
      }
    }
    return a;
  };
  P.chime = (notes, gap, ring, gain) => {
    const a = buf(gap * notes.length + ring);
    for (let n = 0; n < notes.length; n++) {
      const f = notes[n]; const s0 = Math.trunc(n * gap * RATE);
      for (let i = s0; i < a.length; i++) {
        const t = (i - s0) / RATE;
        const env = Math.exp(-t * (5 / ring)) * Math.min(1, t * 600);
        a[i] += (Math.sin(t * f * TAU) + 0.35 * Math.sin(t * f * 2 * TAU) + 0.12 * Math.sin(t * f * 3.01 * TAU)) * env * gain;
      }
    }
    return a;
  };
  P.creak = (sec, f0, gain) => {
    const a = buf(sec); let ph = 0; const rs = [0, 0];
    for (let i = 0; i < a.length; i++) {
      const t = i / RATE;
      ph += (f0 * (1 + 0.3 * t / sec) + rrange(-f0 * 0.25, f0 * 0.25)) / RATE;
      const saw = fmod1(ph) * 2 - 1;
      const env = Math.sin(Math.PI * clamp(t / sec, 0, 1));
      a[i] = (reso(saw, f0 * 6, 4, rs) * 0.8 + saw * 0.2) * env * gain;
    }
    return a;
  };
  P.bubbles = (sec, count, gain) => {
    const a = buf(sec);
    for (let b = 0; b < count; b++) {
      const s0 = Math.trunc(rnd() * sec * 0.8 * RATE);
      const f0 = rrange(350, 900); let ph = 0;
      for (let j = 0; j < Math.trunc(0.04 * RATE); j++) {
        if (s0 + j >= a.length) break;
        const tt = j / RATE;
        ph += f0 * (1 + tt * 25) / RATE;
        a[s0 + j] += Math.sin(ph * TAU) * Math.exp(-tt * 70) * gain * rrange(0.6, 1.0);
      }
    }
    return a;
  };
  P.lowpass = (a, k) => {
    const out = Float32Array.from(a); let lp = 0;
    for (let i = 0; i < out.length; i++) { lp += (out[i] - lp) * k; out[i] = lp; }
    return out;
  };
  P.echo = (a, delay, fb, times) => {
    const d = Math.trunc(delay * RATE);
    const out = new Float32Array(a.length + d * times); out.set(a);
    for (let e = 1; e <= times; e++) {
      const g = Math.pow(fb, e);
      for (let i = 0; i < a.length; i++) out[i + d * e] += a[i] * g;
    }
    return out;
  };
  P.late = (a, sec) => {
    const d = Math.trunc(sec * RATE);
    const out = new Float32Array(a.length + d); out.set(a, d);
    return out;
  };
  P.mix = (a, b) => {
    const big = a.length >= b.length ? a : b, other = a.length >= b.length ? b : a;
    const out = Float32Array.from(big);
    for (let i = 0; i < other.length; i++) out[i] += other[i];
    return out;
  };
  P.mixn = (parts) => { let out = parts[0]; for (let k = 1; k < parts.length; k++) out = P.mix(out, parts[k]); return out; };

  // ---- the second set of parts (29 Nov) ----
  P.env = (a, attack, hold, release) => {
    const n = Math.max(0, Math.min(a.length, Math.trunc((attack + hold + release) * RATE)));
    const out = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      const t = i / RATE; let e = 1;
      if (t < attack) { const x = t / attack; e = x * x * (3 - 2 * x); }
      else if (t >= attack + hold) { if (release <= 0) e = 0; else { const y = 1 - (t - attack - hold) / release; e = y > 0 ? y * y : 0; } }
      out[i] = a[i] * e;
    }
    return out;
  };
  P.wobble = (a, kind, rate, depth) => {
    const out = new Float32Array(a.length);
    const d = (Math.pow(2, depth / 12) - 1) / (Math.PI * Math.max(rate, 0.01)) * RATE;
    for (let i = 0; i < a.length; i++) {
      const t = i / RATE, w = 0.5 - 0.5 * Math.cos(TAU * rate * t);
      if (kind === "pitch") {
        const p = i - d * w, i0 = Math.floor(p), fr = p - i0;
        const s0 = i0 >= 0 && i0 < a.length ? a[i0] : 0, s1 = i0 + 1 >= 0 && i0 + 1 < a.length ? a[i0 + 1] : 0;
        out[i] = s0 * (1 - fr) + s1 * fr;
      } else out[i] = a[i] * (1 - Math.min(depth, 1) * w);
    }
    return out;
  };
  P.filter = (a, kind, f0, f1, res) => {
    const out = new Float32Array(a.length);
    const q = 0.5 * Math.pow(40, clamp(res, 0, 1)), k = 1 / q, comp = 1 / Math.sqrt(Math.max(1, q));
    let ic1 = 0, ic2 = 0; const n = Math.max(1, a.length - 1), lo = Math.max(f0, 1), hi = Math.max(f1, 1);
    for (let i = 0; i < a.length; i++) {
      const fc = clamp(lo * Math.pow(hi / lo, i / n), 20, RATE * 0.45);
      const g = Math.tan(Math.PI * fc / RATE), a1 = 1 / (1 + g * (g + k)), a2 = g * a1, a3 = g * a2;
      const v0 = a[i], v3 = v0 - ic2, v1 = a1 * ic1 + a2 * v3, v2 = ic2 + a2 * ic1 + a3 * v3;
      ic1 = 2 * v1 - ic1; ic2 = 2 * v2 - ic2;
      out[i] = kind === "high" ? (v0 - k * v1 - v2) * comp : kind === "band" ? k * v1 : v2 * comp;
    }
    return out;
  };
  const VAMP = [1, 0.5, 0.25], VQ = [6, 8, 10];
  const VOWELS = {a:[730,1090,2440], e:[530,1840,2480], i:[270,2290,3010], o:[570,840,2410], u:[300,870,2240]};
  P.vowel = (sec, f0, f1, v0, v1, size, decay, gain, vib = 0.0, breath = 0.0) => {
    const a = buf(sec), fa = VOWELS[v0] || VOWELS.a, fb = VOWELS[v1] || VOWELS.a, sz = 1 / Math.max(size, 0.1);
    let ph = 0; const s1 = [0, 0], s2 = [0, 0], s3 = [0, 0];
    for (let i = 0; i < a.length; i++) {
      const t = i / RATE;
      const f = (f0 + (f1 - f0) * (t / sec)) * (1 + vib * Math.sin(t * 34));
      ph += f / RATE;
      const x = t / sec, m = x * x * (3 - 2 * x);
      let src = fmod1(ph) * 2 - 1;
      if (breath > 0) src = src * (1 - breath) + (rnd() * 2 - 1) * breath;
      let y = 0; const ss = [s1, s2, s3];
      for (let k = 0; k < 3; k++) {
        const ff = Math.min((fa[k] + (fb[k] - fa[k]) * m) * sz, RATE * 0.45);
        y += VAMP[k] * reso(src, ff, VQ[k], ss[k]) * 2 * Math.sin(TAU * ff / RATE);
      }
      a[i] = y * 2.2 * Math.exp(-t * decay) * gain * Math.min(1, t * 120) * Math.min(1, (sec - t) * 30);
    }
    return a;
  };
  P.chipnoise = (sec, f0, f1, mode, decay, gain) => {
    const a = buf(sec); let reg = 1, acc = 0; const tap = mode === "metal" ? 6 : 1, lo = Math.max(f0, 1), hi = Math.max(f1, 1);
    for (let i = 0; i < a.length; i++) {
      const t = i / RATE;
      acc += lo * Math.pow(hi / lo, t / sec) / RATE;
      while (acc >= 1) { acc -= 1; const fb = (reg & 1) ^ ((reg >> tap) & 1); reg = (reg >> 1) | (fb << 14); }
      a[i] = ((reg & 1) === 0 ? 1 : -1) * Math.exp(-t * decay) * gain * Math.min(1, t * 800);
    }
    return a;
  };

  // what _wav does before the game plays it: soft peaks and a faded tail, as 16-bit samples
  function finish(a, tail = true) {
    const n = a.length, out = new Float32Array(n);
    const fade = tail ? Math.trunc(TAIL_FADE * RATE) : 0;
    for (let i = 0; i < n; i++) {
      let x = a[i]; const ax = Math.abs(x);
      if (ax > SOFT_KNEE) x = Math.sign(x) * (SOFT_KNEE + (SOFT_CEIL - SOFT_KNEE) * Math.tanh((ax - SOFT_KNEE) / (SOFT_CEIL - SOFT_KNEE)));
      if (i >= n - fade) x *= (n - 1 - i) / fade;
      out[i] = Math.trunc(x * 32000) / 32768;
    }
    return out;
  }
  // evaluate a recipe tree: {fn, args} / {n} / {s} / {list}
  function ev(node) {
    if ("n" in node) return node.n;
    if ("s" in node) return node.s;
    if ("list" in node) return node.list.map(ev);
    const f = P[node.fn];
    if (!f) throw new Error("unknown part " + node.fn);
    return f(...node.args.map(ev));
  }
  function render(tree, s = 4242) { seed = s; return finish(ev(tree)); }
  return { RATE, P, render, ev, finish, setSeed: (s) => { seed = s; }, rnd };
})();
if (typeof module !== "undefined") module.exports = SL;
