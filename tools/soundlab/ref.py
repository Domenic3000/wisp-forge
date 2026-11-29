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
def sweep(sec, f0, f1, shape, decay, gain):
    a = buf(sec); ph = 0.0
    for i in range(len(a)):
        t = i / RATE; f = f0 + (f1 - f0) * (t / sec); ph += f / RATE
        x = math.sin(ph * TAU)
        if shape == "square": x = 1.0 if math.fmod(ph, 1.0) < 0.5 else -1.0
        elif shape == "saw": x = math.fmod(ph, 1.0) * 2 - 1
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
def finish(a):
    n = len(a); fade = int(0.004 * RATE); out = []
    for i in range(n):
        x = a[i]; ax = abs(x)
        if ax > 0.7: x = math.copysign(0.7 + 0.27 * math.tanh((ax - 0.7) / 0.27), x)
        if i >= n - fade: x *= (n - 1 - i) / fade
        out.append(int(x * 32000.0) / 32768)
    return out
F = dict(noise=noise, band=band, sweep=sweep, drop=drop, fm=fm, voice=voice, grains=grains, chime=chime, creak=creak,
         bubbles=bubbles, lowpass=lowpass, echo=echo, late=late, mix=mix, mixn=mixn)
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
