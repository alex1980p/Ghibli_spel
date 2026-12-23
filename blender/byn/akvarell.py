#!/usr/bin/env python3
"""Målar om renderingarna från bygg.py/lager.py till akvarell med tuschlinjer.
Används som modul (paint) och av bygg_byn.sh för föremålen."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd


def noise(rng, h, w, s, wrap):
    n = nd.gaussian_filter(rng.standard_normal((h, w)), s, mode=("nearest", "wrap" if wrap else "nearest")); return (n / n.std()).astype(np.float32)


def kuwahara(rgb, r, mx):
    """Platta penselfläckar med skarpa kanter."""
    L = rgb.mean(2); num = den = 0
    M = ("nearest", mx)
    for oy in (-1, 1):
        for ox in (-1, 1):
            org = (oy * (r // 2), ox * (r // 2)); f = lambda a: nd.uniform_filter(a, r + 1, mode=M, origin=org)
            m = f(L); w = 1 / (1e-5 + np.maximum(f(L * L) - m * m, 0)) ** 2
            num = num + np.dstack([f(rgb[..., i]) for i in range(3)]) * w[..., None]; den = den + w
    return num / den[..., None]


def paint(color, ids, wrap=False, brush=6, line=1.0, seed=2, grain=1.0):
    rng = np.random.default_rng(seed); mx = "wrap" if wrap else "nearest"; M2 = ("nearest", mx)
    im = np.asarray(Image.open(color).convert("RGBA"), np.float32) / 255; rgb, a = im[..., :3], im[..., 3]; h, w = a.shape
    idx = nd.distance_transform_edt(a < .95, return_indices=True)[1]
    if (a >= .95).any(): rgb = rgb[idx[0], idx[1]]
    p = .62 * kuwahara(rgb, brush, mx) + .38 * rgb
    L = p @ np.array([.3, .59, .11], np.float32); sh = np.clip(1 - L / .42, 0, 1)[..., None]
    p = p * (1 - .22 * sh) + np.array([.20, .24, .30], np.float32) * .22 * sh          # skuggor drar åt blågrönt
    p *= (1 + .045 * noise(rng, h, w, 26, wrap) + .03 * noise(rng, h, w, 7, wrap))[..., None]
    p *= (1 + .022 * grain * noise(rng, h, w, .9, wrap))[..., None]                       # papperskorn
    p = p + (p - nd.gaussian_filter(p, (2.2, 2.2, 0), mode=(*M2, "nearest"))) * .35
    if line:
        i = np.asarray(Image.open(ids).convert("RGBA"), np.float32) / 255

        def diff(c):
            e = 0
            for ax in (0, 1):
                d = np.abs(c - np.roll(c, 1, ax)); d[(slice(None),) * ax + (0,)] = 0; e = np.maximum(e, d if d.ndim == 2 else d.max(2))
            return e
        E = np.maximum((diff(i[..., 0]) > .004) * 1., np.maximum((diff(i[..., 1:3]) > .16) * .7, (diff(i[..., 3]) > .5) * 1.4)).astype(np.float32)
        E = nd.gaussian_filter(E, 1.05, mode=M2) * 1.9; H, W = E.shape; yy, xx = np.mgrid[0:H, 0:W]
        E = nd.map_coordinates(E, [yy + 1.5 * noise(rng, H, W, 16, wrap), (xx + 1.5 * noise(rng, H, W, 16, wrap)) % W if wrap else xx + 1.5 * noise(rng, H, W, 16, wrap)], order=1)
        E = np.asarray(Image.fromarray(E.astype(np.float32)).resize((w, h), Image.BOX))
        E = np.clip(E * np.clip(.62 + .3 * noise(rng, h, w, 14, wrap), .15, 1.1) * line, 0, .85)[..., None]
        p = p * (1 - E) + np.array([.15, .105, .085], np.float32) * E
    return Image.fromarray((np.clip(np.dstack([p, a]), 0, 1) * 255 + .5).astype(np.uint8))


if __name__ == "__main__" and sys.argv[1] == "--lager":
    for n in sys.argv[4:]:
        b, l = {"bytak": (3, .6), "tradgard": (4, .7), "grand": (5, .75), "skogsrand": (3, .55), "berg": (5, .3), "risfalt": (3, .4), "risnara": (3, .5), "landsvag": (4, .6)}[n]
        im = paint(f"{sys.argv[2]}/{n}_color.png", f"{sys.argv[2]}/{n}_id.png", True, b, l)
        if n not in ("bytak", "skogsrand"): im.save(f"{sys.argv[3]}/{n}.png"); continue
        for k in range(im.width // 1920): im.crop((k * 1920, 0, k * 1920 + 1920, im.height)).save(f"{sys.argv[3]}/{n}{k + 1}.png")   # telefoner klarar inte 7680 px breda texturer
elif __name__ == "__main__":
    tmp, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    for n in sys.argv[3:]:
        im = paint(tmp / f"{n}_color.png", tmp / f"{n}_id.png"); meta = json.loads((tmp / f"{n}.json").read_text())
        x0, y0, x1, y1 = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox(); im = im.crop((x0, y0, x1, y1)); im.save(out / f"{n}.png")
        meta = {"size": im.size, "ground": round(meta["ground"] - y0), "surfaces": {k: [round(a - x0), round(b - x0), round(y - y0)] for k, (a, b, y) in meta["surfaces"].items()}}
        (out / f"{n}.json").write_text(json.dumps(meta)); print(n, meta)
