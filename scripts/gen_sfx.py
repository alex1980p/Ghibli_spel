#!/usr/bin/env python3
"""Syntetiserar spelets ljudeffekter till audio/sfx/*.wav (mono, 44,1 kHz).
Kör:  python3 scripts/gen_sfx.py
"""
from pathlib import Path
import wave
import numpy as np

SR = 44100
OUT = Path(__file__).resolve().parent.parent / "audio" / "sfx"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(7)


def t(sec):
    return np.arange(int(SR * sec)) / SR


def save(name, x, peak=0.8):
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    data = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(OUT / f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    print("skrev", name)


def bell(f, sec, decay, partials):
    tt = t(sec)
    x = np.zeros_like(tt)
    for ratio, amp, dk in partials:
        detune = 1 + rng.uniform(-0.002, 0.002)
        x += amp * np.sin(2 * np.pi * f * ratio * detune * tt) * np.exp(-tt * decay * dk)
    attack = np.minimum(tt / 0.003, 1)
    return x * attack


def lowpass(x, k):
    """Enkel enpolig lågpass (k 0..1, lägre = mörkare)."""
    y = np.zeros_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += k * (v - acc)
        y[i] = acc
    return y


def pad(x, sec):
    return np.concatenate([x, np.zeros(int(SR * sec))])


# Vindklocka (fūrin): glasklocka med oharmoniska deltoner, två snabba slag.
GLASS = [(1, 1.0, 1.0), (2.76, 0.45, 1.6), (5.40, 0.22, 2.4), (8.93, 0.1, 3.5)]
a = bell(1568, 2.2, 2.2, GLASS)
b = bell(2093, 2.0, 2.6, GLASS) * 0.6
chime = a.copy()
off = int(SR * 0.11)
m = min(len(chime) - off, len(b))
chime[off:off + m] += b[:m]
save("chime", chime, 0.75)

# Hittad vindklocka: tre klara slag uppåt (pentatoniskt).
found = np.zeros(int(SR * 2.6))
for k, f in enumerate([1568, 1760, 2349]):
    s = bell(f, 2.2, 2.0, GLASS) * (0.8 + 0.1 * k)
    o = int(SR * 0.13 * k)
    m = min(len(found) - o, len(s))
    found[o:o + m] += s[:m]
save("chime_found", found, 0.85)

# Lövfrö: mjukt, kort pling (tonhöjden höjs i kedjor via pitch_scale).
tt = t(0.35)
seed = (np.sin(2 * np.pi * 1318 * tt) + 0.3 * np.sin(2 * np.pi * 2636 * tt)) * np.exp(-tt * 14)
seed *= np.minimum(tt / 0.004, 1)
save("seed", seed, 0.5)

# Hållplatsens klocka: två toner, "ding-dong".
dd = np.zeros(int(SR * 1.6))
for k, f in enumerate([1046, 784]):
    s = bell(f, 1.2, 3.0, [(1, 1, 1), (2.0, 0.3, 1.8), (3.0, 0.12, 2.5)])
    o = int(SR * 0.28 * k)
    m = min(len(dd) - o, len(s))
    dd[o:o + m] += s[:m]
save("checkpoint", dd, 0.7)

# Glidvind: brus i loop (lågpassat), mjukt pulserande. Ändarna tonas ihop
# så att loopen inte klickar.
n = int(SR * 2.0)
noise = lowpass(rng.standard_normal(n), 0.06)
tt = t(2.0)
noise *= 0.75 + 0.25 * np.sin(2 * np.pi * 1.0 * tt)
fade = int(SR * 0.25)
noise[:fade] = noise[:fade] * np.linspace(0, 1, fade) + noise[-fade:] * np.linspace(1, 0, fade)
noise = noise[: n - fade]
save("glide", noise, 0.5)

# Stormby (introt): brus som sveller upp och ebbar ut.
tt = t(4.0)
gust = lowpass(rng.standard_normal(len(tt)), 0.05) + 0.5 * lowpass(rng.standard_normal(len(tt)), 0.2)
env = np.sin(np.pi * np.clip(tt / 4.0, 0, 1)) ** 1.5
save("gust", gust * env, 0.7)

# Menyklick: kort, mjukt träslag.
tt = t(0.12)
click = np.sin(2 * np.pi * 620 * tt) * np.exp(-tt * 60) + 0.4 * rng.standard_normal(len(tt)) * np.exp(-tt * 300)
save("click", click, 0.45)

# Hopp ut i kappan: kort tygfladder (brus med snabb attack).
tt = t(0.35)
flap = lowpass(rng.standard_normal(len(tt)), 0.25) * np.exp(-tt * 9) * (1 + 0.5 * np.sin(2 * np.pi * 22 * tt))
save("cloak", flap, 0.5)

# Markisen: dovt "boing" där tonen glider upp, med lite dukfladder.
tt = t(0.55)
f = 150 + 190 * (1 - np.exp(-tt * 9)) + 14 * np.sin(2 * np.pi * 13 * tt) * np.exp(-tt * 5)
boing = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 6.5) + 0.35 * lowpass(rng.standard_normal(len(tt)), 0.2) * np.exp(-tt * 22)
save("boing", boing * np.minimum(tt / 0.004, 1), 0.6)

# Katten: kort jam, tonen upp och ner med några övertoner.
tt = t(0.5)
f = 520 + 260 * np.sin(np.pi * np.clip(tt / 0.42, 0, 1)) ** 0.8
ph = 2 * np.pi * np.cumsum(f) / SR
meow = sum(a * np.sin(k * ph) for k, a in ((1, 1), (2, 0.6), (3, 0.35), (4, 0.15)))
save("meow", meow * np.sin(np.pi * np.clip(tt / 0.46, 0, 1)) ** 0.7, 0.4)
