#!/usr/bin/env python3
"""Gör parallaxlagren sömlöst upprepningsbara i X-led (för motion_mirroring = 1920).

Metod (överlappande övertoning): ett band av bredd B från bildens högra kant tonas
över i bildens vänstra början. Den nya rutan blir W - B bred och slutar exakt där
den börjar, och skalas sedan tillbaka till 1920 px bredd. Alfa hanteras
premultiplicerat så att genomskinliga kanter (moln, berg) inte får mörka ränder.

Originalen i assets/sprites lämnas orörda; resultatet hamnar i assets/sprites/seamless/.
Kör:  python3 scripts/make_seamless.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "sprites"
DST = SRC / "seamless"
WIDTH = 1920

# Bandbredd per lager: bredare övertoning för mjuka motiv (himmel, moln).
LAYERS = {
    "bg_sky": 420,
    "bg_clouds": 520,
    "bg_mountains": 360,
    "ground_meadow": 320,
    "fg_grass": 260,
}


def smooth(t: np.ndarray) -> np.ndarray:
    return t * t * (3 - 2 * t)


def make_seamless(img: Image.Image, band: int) -> Image.Image:
    a = np.asarray(img.convert("RGBA"), np.float32) / 255.0
    h, w, _ = a.shape
    alpha = a[..., 3:4]
    pre = np.concatenate([a[..., :3] * alpha, alpha], axis=2)  # premultiplicerad

    out = pre[:, : w - band].copy()
    t = smooth(np.linspace(0.0, 1.0, band, dtype=np.float32))[None, :, None]
    out[:, :band] = pre[:, w - band:] * (1 - t) + pre[:, :band] * t

    al = out[..., 3:4]
    rgb = np.where(al > 1e-4, out[..., :3] / np.maximum(al, 1e-4), 0)
    res = np.concatenate([rgb, al], axis=2)
    tile = Image.fromarray((np.clip(res, 0, 1) * 255 + 0.5).astype(np.uint8))
    return tile.resize((WIDTH, h), Image.LANCZOS)


def main() -> None:
    DST.mkdir(exist_ok=True)
    for name, band in LAYERS.items():
        src = SRC / f"{name}.png"
        tile = make_seamless(Image.open(src), band)
        tile.save(DST / f"{name}.png", optimize=True)
        # Kontroll: skillnad mellan sista och första kolumnen.
        arr = np.asarray(tile, np.float32)
        seam = np.abs(arr[:, -1] - arr[:, 0]).mean()
        print(f"{name:14s} -> seamless/{name}.png {tile.size}  kantskillnad {seam:.1f}")


if __name__ == "__main__":
    main()
