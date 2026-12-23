#!/usr/bin/env python3
"""Kvällshimmel och avlägsna kullar för byn, målade direkt med numpy (sömlösa i sidled)."""
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from akvarell import noise
W, H = 1920, 1080; out = sys.argv[1]; rng = np.random.default_rng(7); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
hexc = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
save = lambda p, n: Image.fromarray((np.clip(p, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{out}/{n}.png")


def aniso(sy, sx): n = nd.gaussian_filter(rng.standard_normal((H, W)), (sy, sx), mode=("nearest", "wrap")); return (n / n.std()).astype(np.float32)


# --- himmel: blått -> turkos -> persika, med tunna solbelysta slöjor
t = np.clip(yy / 600 + .018 * aniso(30, 160), 0, 1); st = [(0, "3f79b4"), (.3, "6fa6c8"), (.55, "b4cfc6"), (.74, "f2dcae"), (1, "fbc384")]
sky = np.dstack([np.interp(t, [a for a, _ in st], [hexc(c)[i] for _, c in st]) for i in range(3)]).astype(np.float32)
s = nd.shift(aniso(5, 120), 0); mask = np.clip(aniso(60, 220) - .2, 0, 1); d = np.zeros((H, W), np.float32)
skew = ((xx + 0) .astype(int)); rows = np.clip(yy + 26 * np.sin(xx / W * 2 * np.pi * 2), 0, H - 1).astype(int); s = s[rows, skew]; mask = mask[rows, skew]
v = np.clip(s - .55, 0, 1) * mask * np.clip(yy / 160, 0, 1) * np.clip((700 - yy) / 260, 0, 1); v = (v * .8)[..., None]
sky = sky * (1 - v) + hexc("ffe6bf") * v
sky *= (1 + .012 * noise(rng, H, W, 40, True) + .010 * noise(rng, H, W, 5, True) + .014 * noise(rng, H, W, .9, True))[..., None]; save(sky, "himmel")

# --- kullar: fem åsar, ljusare och blåare ju längre bort
img = np.zeros((H, W, 4), np.float32); x = np.arange(W) / W * 2 * np.pi


def ridge(base, amp, freqs):
    return base + amp * sum(a * np.sin(f * x + rng.uniform(0, 6.28)) for f, a in freqs)


L = [(472, 24, "a9bfc6", "d9cdb4"), (506, 24, "93b0ad", "d6cb9f"), (545, 20, "82a48c", "cfc684"), (590, 18, "6f9572", "c3bf6c"), (632, 14, "5f8a5d", "b5b860")]
for k, (b, am, dark, lit) in enumerate(L):
    r = ridge(b, am, [(2 + k, 1), (5 + k, .45), (9 + 2 * k, .18), (31, .03 * (k + 1))]); slope = nd.gaussian_filter1d(np.gradient(r), 16, mode="wrap")
    sun = np.clip(.45 - slope * 1.6, 0, 1)[None, :] + .16 * noise(rng, H, W, 24, True) + .1 * aniso(4, 26); sun = np.clip((sun - .3) * 1.5, 0, 1); sun = nd.gaussian_filter(np.round(sun * 3) / 3, 1.2)[..., None]
    col = hexc(dark) * (1 - sun) + hexc(lit) * sun; dep = (yy - r[None, :])
    if k >= 2:                                        # terrasser: mörka vallar längs höjdkurvor
        q = dep + 5 * noise(rng, H, W, 50, True); band = (np.mod(q, 15 + 3 * k) < 2.2) & (noise(rng, H, W, 40, True) > -.1) & (dep > 8); col = np.where(nd.gaussian_filter(band.astype(np.float32), .8)[..., None] > .4, col * .86, col)
    col = col * (1 - .14 * np.exp(-np.clip(dep, 0, None) / 5))[..., None] + hexc("f6d6a4") * (np.clip(dep / 130, 0, 1) * .3)[..., None]      # dis i dalen
    a = np.clip(dep + .5, 0, 1)[..., None]; img[..., :3] = img[..., :3] * (1 - a) + col * a; img[..., 3:] = np.maximum(img[..., 3:], a)
    if k >= 1:                                         # skogsdungar och gårdar
        big = Image.new("RGBA", (W * 2, H * 2)); dr = ImageDraw.Draw(big)
        for _ in range(5 + 2 * k):
            cx = rng.uniform(0, W); n = rng.integers(5, 14)
            for _ in range(n):
                px = cx + rng.normal(0, 16 + 5 * k); py = r[int(px) % W] + rng.uniform(2, 16 + 4 * k); s = rng.uniform(4, 7) * (.7 + .28 * k)
                for ox in (-W, 0, W):
                    c = tuple(int(v * 255) for v in hexc(dark) * rng.uniform(.68, .8)); X, Y = (px + ox) * 2, py * 2
                    dr.polygon([(X - s, Y), (X, Y - s * 3.4), (X + s, Y)], fill=(*c, 255)); dr.polygon([(X - s, Y), (X, Y - s * 3.4), (X - s * .1, Y)], fill=(*[int(v * 255) for v in hexc(lit) * .8], 255))
        for _ in range(2 + k):
            px = rng.uniform(0, W); py = r[int(px) % W] + rng.uniform(12, 24); s = 3 + 1.6 * k
            for ox in (-W, 0, W):
                X, Y = (px + ox) * 2, py * 2; dr.rectangle([X - 2 * s, Y - s * 1.3, X + 2 * s, Y], fill=(236, 220, 190, 255)); dr.polygon([(X - 2.6 * s, Y - s * 1.2), (X - 1.8 * s, Y - s * 2.9), (X + 1.8 * s, Y - s * 2.9), (X + 2.6 * s, Y - s * 1.2)], fill=(92, 106, 124, 255))
        o = np.asarray(big.resize((W, H), Image.LANCZOS), np.float32) / 255; a = o[..., 3:] * .9; img[..., :3] = img[..., :3] * (1 - a) + o[..., :3] * a; img[..., 3:] = np.maximum(img[..., 3:], a)
img[..., :3] *= (1 + .03 * noise(rng, H, W, 9, True) + .02 * noise(rng, H, W, .9, True))[..., None]; img[..., 3] *= np.clip((770 - yy[:, :]) / 30, 0, 1); save(img, "kullar")
