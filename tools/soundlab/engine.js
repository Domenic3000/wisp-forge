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
  P.sweep = (sec, f0, f1, shape, decay, gain) => {
    const a = buf(sec); let ph = 0;
    for (let i = 0; i < a.length; i++) {
      const t = i / RATE;
      const f = f0 + (f1 - f0) * (t / sec);
      ph += f / RATE;
      let x = Math.sin(ph * TAU);
      if (shape === "square") x = fmod1(ph) < 0.5 ? 1 : -1;
      else if (shape === "saw") x = fmod1(ph) * 2 - 1;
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
