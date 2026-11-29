# Reference port of audio.gd's parts in Python (literal transliteration; float32 arrays like PackedFloat32Array).
import math, json, sys
from array import array
RATE = 22050; TAU = math.tau
S = [4242]
def rnd():
    s = (S[0] + 0x6D2B79F5) & 0xffffffff; S[0] = s
    def imul(a, b): return (a * b) & 0xffffffff
    t = imul(s ^ (s >> 15), 1 | s)
    t = ((t + imul(t ^ (t >> 7), 61 | t)) & 0xffffffff) ^ t
    return ((t ^ (t >> 14)) & 0xffffffff) / 4294967296
def rr(a, b): return a + (b - a) * rnd()
def buf(sec): return array('f', [0.0]) * int(sec * RATE)
def reso(x, f, q, s):
    w = TAU * f / RATE; r = 1.0 - w / (2.0 * q)
    y = x * (1.0 - r) + 2.0 * r * math.cos(w) * s[0] - r * r * s[1]
    s[1] = s[0]; s[0] = y; return y
def noise(sec, cutoff, decay, gain):
    a = buf(sec); lp = 0.0; k = min(1.0, max(0.001, cutoff))
    for i in range(len(a)):
        t = i / RATE; lp += (rnd() * 2 - 1 - lp) * k
        a[i] = lp * math.exp(-t * decay) * gain * min(1.0, t * 250.0)
    return a
def band(sec, lo, hi, decay, gain, attack=250.0):
    a = buf(sec); l1 = l2 = 0.0
    for i in range(len(a)):
        t = i / RATE; x = rnd() * 2 - 1; l1 += (x - l1) * hi; l2 += (x - l2) * lo
        a[i] = (l1 - l2) * math.exp(-t * decay) * gain * min(1.0, t * attack)
    return a
def sweep(sec, f0, f1, shape, decay, gain, duty=0.5):
    a = buf(sec); ph = 0.0
    for i in range(len(a)):
        t = i / RATE; f = f0 + (f1 - f0) * (t / sec); ph += f / RATE
        x = math.sin(ph * TAU)
        if shape == "square": x = 1.0 if math.fmod(ph, 1.0) < duty else -1.0
        elif shape == "saw": x = math.fmod(ph, 1.0) * 2 - 1
        elif shape == "triangle":
            u = math.fmod(ph, 1.0); x = 4.0 * u - 1.0 if u < 0.5 else 3.0 - 4.0 * u
        a[i] = x * math.exp(-t * decay) * gain * min(1.0, t * 400.0)
    return a
def drop(sec, f0, f1, speed, decay, gain):
    a = buf(sec); ph = 0.0
    for i in range(len(a)):
        t = i / RATE; f = f1 + (f0 - f1) * math.exp(-t * speed); ph += f / RATE
        a[i] = math.sin(ph * TAU) * math.exp(-t * decay) * gain * min(1.0, t * 800.0)
    return a
def fm(sec, fc, ratio, index, decay, gain, idx_decay=6.0):
    a = buf(sec)
    for i in range(len(a)):
        t = i / RATE; md = math.sin(t * fc * ratio * TAU) * index * math.exp(-t * idx_decay)
        a[i] = math.sin(t * fc * TAU + md) * math.exp(-t * decay) * gain * min(1.0, t * 900.0)
    return a
def voice(sec, f0, f1, form1, form2, decay, gain, vib=0.0):
    a = buf(sec); ph = 0.0; s1 = [0.0, 0.0]; s2 = [0.0, 0.0]
    for i in range(len(a)):
        t = i / RATE; f = (f0 + (f1 - f0) * (t / sec)) * (1.0 + vib * math.sin(t * 34.0)); ph += f / RATE
        saw = math.fmod(ph, 1.0) * 2 - 1
        y = reso(saw, form1, 5.0, s1) + 0.6 * reso(saw, form2, 7.0, s2)
        a[i] = y * math.exp(-t * decay) * gain * min(1.0, t * 120.0) * min(1.0, (sec - t) * 30.0)
    return a
def grains(sec, count, glen, bright, gain, decay):
    a = buf(sec)
    for g in range(int(count)):
        t0 = rnd() * sec * 0.7; s0 = int(t0 * RATE); n = int(glen * RATE * rr(0.5, 1.5))
        gg = gain * rr(0.4, 1.0) * math.exp(-t0 * decay); lp = 0.0
        for j in range(n):
            if s0 + j >= len(a): break
            x = rnd() * 2 - 1; lp += (x - lp) * bright
            a[s0 + j] += lp * gg * (1.0 - j / n)
    return a
def chime(notes, gap, ring, gain):
    a = buf(gap * len(notes) + ring)
    for n, f in enumerate(notes):
        s0 = int(n * gap * RATE)
        for i in range(s0, len(a)):
            t = (i - s0) / RATE; env = math.exp(-t * (5.0 / ring)) * min(1.0, t * 600.0)
            a[i] += (math.sin(t * f * TAU) + 0.35 * math.sin(t * f * 2 * TAU) + 0.12 * math.sin(t * f * 3.01 * TAU)) * env * gain
    return a
def creak(sec, f0, gain):
    a = buf(sec); ph = 0.0; rs = [0.0, 0.0]
    for i in range(len(a)):
        t = i / RATE; ph += (f0 * (1.0 + 0.3 * t / sec) + rr(-f0 * 0.25, f0 * 0.25)) / RATE
        saw = math.fmod(ph, 1.0) * 2 - 1; env = math.sin(math.pi * min(1.0, max(0.0, t / sec)))
        a[i] = (reso(saw, f0 * 6.0, 4.0, rs) * 0.8 + saw * 0.2) * env * gain
    return a
def bubbles(sec, count, gain):
    a = buf(sec)
    for b in range(int(count)):
        s0 = int(rnd() * sec * 0.8 * RATE); f0 = rr(350.0, 900.0); ph = 0.0
        for j in range(int(0.04 * RATE)):
            if s0 + j >= len(a): break
            tt = j / RATE; ph += f0 * (1.0 + tt * 25.0) / RATE
            a[s0 + j] += math.sin(ph * TAU) * math.exp(-tt * 70.0) * gain * rr(0.6, 1.0)
    return a
def lowpass(a, k):
    out = array('f', a); lp = 0.0
    for i in range(len(out)): lp += (out[i] - lp) * k; out[i] = lp
    return out
def echo(a, delay, fb, times):
    d = int(delay * RATE); out = array('f', a) + array('f', [0.0]) * (d * int(times))
    for e in range(1, int(times) + 1):
        g = fb ** e
        for i in range(len(a)): out[i + d * e] += a[i] * g
    return out
def late(a, sec):
    d = int(sec * RATE); return array('f', [0.0]) * d + array('f', a)
def mix(a, b):
    out = array('f', a if len(a) >= len(b) else b); other = b if len(a) >= len(b) else a
    for i in range(len(other)): out[i] += other[i]
    return out
def mixn(parts):
    out = parts[0]
    for p in parts[1:]: out = mix(out, p)
    return out
def env(a, attack, hold, release):
    n = max(0, min(len(a), int((attack + hold + release) * RATE))); out = array('f', [0.0]) * n
    for i in range(n):
        t = i / RATE; e = 1.0
        if t < attack:
            x = t / attack; e = x * x * (3.0 - 2.0 * x)
        elif t >= attack + hold:
            if release <= 0: e = 0.0
            else:
                y = 1.0 - (t - attack - hold) / release; e = y * y if y > 0 else 0.0
        out[i] = a[i] * e
    return out
def wobble(a, kind, rate, depth):
    out = array('f', [0.0]) * len(a); d = (2.0 ** (depth / 12.0) - 1.0) / (math.pi * max(rate, 0.01)) * RATE
    for i in range(len(a)):
        t = i / RATE; w = 0.5 - 0.5 * math.cos(math.tau * rate * t)
        if kind == "pitch":
            p = i - d * w; i0 = math.floor(p); fr = p - i0
            s0 = a[i0] if 0 <= i0 < len(a) else 0.0; s1 = a[i0 + 1] if 0 <= i0 + 1 < len(a) else 0.0
            out[i] = s0 * (1.0 - fr) + s1 * fr
        else: out[i] = a[i] * (1.0 - min(depth, 1.0) * w)
    return out
def filter_(a, kind, f0, f1, res):
    out = array('f', [0.0]) * len(a); q = 0.5 * 40.0 ** min(1.0, max(0.0, res)); k = 1.0 / q; comp = 1.0 / math.sqrt(max(1.0, q))
    ic1 = ic2 = 0.0; n = max(1, len(a) - 1); lo = max(f0, 1.0); hi = max(f1, 1.0)
    for i in range(len(a)):
        fc = min(RATE * 0.45, max(20.0, lo * (hi / lo) ** (i / n)))
        g = math.tan(math.pi * fc / RATE); a1 = 1.0 / (1.0 + g * (g + k)); a2 = g * a1; a3 = g * a2
        v0 = a[i]; v3 = v0 - ic2; v1 = a1 * ic1 + a2 * v3; v2 = ic2 + a2 * ic1 + a3 * v3
        ic1 = 2.0 * v1 - ic1; ic2 = 2.0 * v2 - ic2
        out[i] = (v0 - k * v1 - v2) * comp if kind == "high" else k * v1 if kind == "band" else v2 * comp
    return out
VOWELS = {"a": [730.0, 1090.0, 2440.0], "e": [530.0, 1840.0, 2480.0], "i": [270.0, 2290.0, 3010.0], "o": [570.0, 840.0, 2410.0], "u": [300.0, 870.0, 2240.0]}
def vowel(sec, f0, f1, v0, v1, size, decay, gain, vib=0.0, breath=0.0):
    a = buf(sec); fa = VOWELS.get(v0, VOWELS["a"]); fb = VOWELS.get(v1, VOWELS["a"]); sz = 1.0 / max(size, 0.1)
    ph = 0.0; s1 = [0.0, 0.0]; s2 = [0.0, 0.0]; s3 = [0.0, 0.0]
    for i in range(len(a)):
        t = i / RATE; f = (f0 + (f1 - f0) * (t / sec)) * (1.0 + vib * math.sin(t * 34.0)); ph += f / RATE
        x = t / sec; m = x * x * (3.0 - 2.0 * x)
        src = math.fmod(ph, 1.0) * 2 - 1
        if breath > 0: src = src * (1.0 - breath) + (rnd() * 2 - 1) * breath
        y = 0.0
        for k, ss in enumerate((s1, s2, s3)):
            ff = min((fa[k] + (fb[k] - fa[k]) * m) * sz, RATE * 0.45)
            y += (1.0, 0.5, 0.25)[k] * reso(src, ff, (6.0, 8.0, 10.0)[k], ss) * 2.0 * math.sin(math.tau * ff / RATE)
        a[i] = y * 2.2 * math.exp(-t * decay) * gain * min(1.0, t * 120.0) * min(1.0, (sec - t) * 30.0)
    return a
def chipnoise(sec, f0, f1, mode, decay, gain):
    a = buf(sec); reg = 1; acc = 0.0; tap = 6 if mode == "metal" else 1; lo = max(f0, 1.0); hi = max(f1, 1.0)
    for i in range(len(a)):
        t = i / RATE; acc += lo * (hi / lo) ** (t / sec) / RATE
        while acc >= 1.0:
            acc -= 1.0; fb = (reg & 1) ^ ((reg >> tap) & 1); reg = (reg >> 1) | (fb << 14)
        a[i] = (1.0 if (reg & 1) == 0 else -1.0) * math.exp(-t * decay) * gain * min(1.0, t * 800.0)
    return a
def finish(a):
    n = len(a); fade = int(0.004 * RATE); out = []
    for i in range(n):
        x = a[i]; ax = abs(x)
        if ax > 0.7: x = math.copysign(0.7 + 0.27 * math.tanh((ax - 0.7) / 0.27), x)
        if i >= n - fade: x *= (n - 1 - i) / fade
        out.append(int(x * 32000.0) / 32768)
    return out
F = dict(noise=noise, band=band, sweep=sweep, drop=drop, fm=fm, voice=voice, grains=grains, chime=chime, creak=creak,
         bubbles=bubbles, env=env, wobble=wobble, filter=filter_, vowel=vowel, chipnoise=chipnoise, lowpass=lowpass, echo=echo, late=late, mix=mix, mixn=mixn)
def ev(n):
    if "n" in n: return n["n"]
    if "s" in n: return n["s"]
    if "list" in n: return [ev(x) for x in n["list"]]
    return F[n["fn"]](*[ev(x) for x in n["args"]])
recs = json.load(open(sys.argv[1]))
out = {}
for r in recs:
    S[0] = 4242
    out[r["name"]] = finish(ev(r["tree"]))
json.dump(out, open(sys.argv[2], "w"))
