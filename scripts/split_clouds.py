#!/usr/bin/env python3
"""Delar molnbanken i separata moln som kan driva var för sig.

Utgår från den sömlösa versionen (seamless/bg_clouds.png), så att banken kan
"rullas" och ändarna sättas ihop: då går alla snitt i dalarna mellan molntornen.
Varje bit får en organisk, rundad uttoning (ellips + brus) i stället för raka
kanter. Resultat: assets/sprites/clouds/cloud_01.png ... beskurna till innehållet.
Kör:  python3 scripts/split_clouds.py   (efter scripts/make_seamless.py)
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "sprites" / "seamless" / "bg_clouds.png"
DST = ROOT / "assets" / "sprites" / "clouds"

# (vänster, höger) i px i den sömlösa bilden; höger > 1920 betyder att biten
# fortsätter över skarven in i bildens början.
PIECES = [(330, 900), (880, 1330), (1330, 2240)]


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def main() -> None:
    DST.mkdir(exist_ok=True)
    for old in DST.glob("cloud_*.png"):
        old.unlink()
    img = np.asarray(Image.open(SRC).convert("RGBA"), np.float32)
    h, w, _ = img.shape
    rng = np.random.default_rng(3)
    for i, (x0, x1) in enumerate(PIECES, 1):
        cols = np.arange(x0, x1) % w
        piece = img[:, cols].copy()
        pw = x1 - x0
        alpha = piece[..., 3]
        ys, xs = np.where(alpha > 20)
        top, bottom = ys.min(), ys.max()
        # Ellips förankrad i bitens nederkant; brus gör kanten molnlik.
        yy, xx = np.mgrid[0:h, 0:pw].astype(np.float32)
        nx = (xx - pw / 2) / (pw / 2)
        ny = (yy - bottom) / (bottom - top + 1)
        r = np.sqrt(nx ** 2 + ny ** 2)
        noise = ndimage.gaussian_filter(rng.standard_normal((h, pw)), 18)
        noise /= np.abs(noise).max() + 1e-6
        mask = smoothstep(1.02, 0.78, r + 0.08 * noise)
        piece[..., 3] = alpha * mask
        ys, xs = np.where(piece[..., 3] > 2)
        crop = piece[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        out = Image.fromarray(np.clip(crop + 0.5, 0, 255).astype(np.uint8))
        out.save(DST / f"cloud_{i:02d}.png", optimize=True)
        print(f"cloud_{i:02d}.png {out.size}")


if __name__ == "__main__":
    main()
