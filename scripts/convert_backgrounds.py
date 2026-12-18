#!/usr/bin/env python3
"""Konverterar miljöbilderna i assets/sprites från JPEG till PNG.

- Tar bort magenta-bakgrunden (#FF00FF) med mjuk, anti-aliaserad chroma key
  och kantrening så att ingen rosa gloria blir kvar.
- Skalar upp alla bilder till exakt 1920x1080 (premultiplicerad alfa vid skalning
  så att genomskinliga kanter inte blöder in färg).
- Sparar som RGBA-PNG.

Kör:  python3 scripts/convert_backgrounds.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
SPRITES = ROOT / "assets" / "sprites"
TARGET = (1920, 1080)

KEYED = ["bg_clouds", "bg_mountains", "ground_meadow", "mid_busstop"]
OPAQUE = ["bg_sky"]

# Tröskelvärden för "magenta-het" m = min(R, B) - G  (0..255).
# Ren #FF00FF ger m≈255; JPEG-brus kring bakgrunden ligger kvar högt.
# Under LOW räknas pixeln som helt opak, över HIGH som helt genomskinlig.
LOW, HIGH = 40.0, 150.0
# Hur långt in från kanten (px i källbilden) vi letar efter magenta-blödning,
# och hur stor förskjutning mot magenta som tolereras innan pixeln renas.
EDGE_BAND = 18
SPILL_TOL = 15.0
SPILL_RANGE = 35.0


def find_source(stem: str) -> Path:
    for ext in (".jpeg", ".jpg", ".JPEG", ".JPG"):
        p = SPRITES / f"{stem}{ext}"
        if p.exists():
            return p
    raise FileNotFoundError(f"Hittar ingen JPEG för {stem} i {SPRITES}")


def smoothstep(e0: float, e1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def chroma_key(rgb: np.ndarray) -> np.ndarray:
    """rgb: float32 HxWx3 (0..255). Returnerar RGBA float32 (rak, ej premultiplicerad)."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    m = np.minimum(r, b) - g
    alpha = 1.0 - smoothstep(LOW, HIGH, m)

    # Mjuka upp alfakanten lite (tar bort JPEG-blockighet) men behåll opak insida.
    a_img = Image.fromarray((alpha * 255).astype(np.uint8))
    a_blur = np.asarray(a_img.filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255.0
    # Krymp kanten en aning så att magenta-mixade kantpixlar försvinner.
    alpha = np.clip((a_blur - 0.12) / 0.88, 0.0, 1.0)

    # Kantrening ("edge extension"):
    # JPEG:s färgunderprovtagning blöder magenta flera pixlar in i motivet, och
    # halvgenomskinliga kantpixlar är en blandning av motiv + magenta. Istället för
    # att försöka räkna bort magentan (ger grön överkompensation) ersätts färgen i
    # sådana pixlar med färgen från närmaste rena pixel inuti motivet. Mjukheten i
    # kanten bärs då helt av alfakanalen.
    opaque = alpha >= 0.999
    dist_to_edge = ndimage.distance_transform_edt(opaque)
    in_band = opaque & (dist_to_edge <= EDGE_BAND)

    # 1) Referensfärg: närmaste pixel djupt inne i motivet (utom räckhåll för blödningen).
    deep = opaque & (dist_to_edge > EDGE_BAND)
    _, (ry, rx) = ndimage.distance_transform_edt(~deep, return_indices=True)
    ref = ndimage.gaussian_filter(rgb[ry, rx], sigma=(2.5, 2.5, 0))
    # 2) Hur mycket har pixeln förskjutits mot magenta (R upp, G ner, B upp) jämfört
    #    med referensen? Fångar både rosa jord och lila molnkanter.
    d = rgb - ref
    shift = d[..., 0] - 2.0 * d[..., 1] + d[..., 2]
    w = np.where(opaque, 0.0, 1.0)
    w = np.where(in_band, np.clip((shift - SPILL_TOL) / SPILL_RANGE, 0.0, 1.0), w)
    # 3) Ersätt med närmaste rena pixel (behåller lokal detalj bättre än referensen).
    clean = w <= 0.05
    _, (iy, ix) = ndimage.distance_transform_edt(~clean, return_indices=True)
    fill = rgb[iy, ix]
    fill = ndimage.gaussian_filter(fill, sigma=(3.0, 3.0, 0))  # jämna ut "strimmor"
    fg = rgb * (1.0 - w[..., None]) + fill * w[..., None]

    alpha[alpha < 0.02] = 0.0
    return np.dstack([np.clip(fg, 0, 255), alpha * 255.0]).astype(np.float32)


def resize_rgba(rgba: np.ndarray, size) -> Image.Image:
    """Skala med premultiplicerad alfa för att undvika färgblödning i kanterna."""
    a = rgba[..., 3:4] / 255.0
    premul = np.dstack([rgba[..., :3] * a, rgba[..., 3:4]])
    chans = [
        np.asarray(Image.fromarray(premul[..., i].astype(np.float32)).resize(size, Image.LANCZOS))
        for i in range(4)
    ]
    out = np.dstack(chans)
    a = np.clip(out[..., 3:4], 0, 255)
    rgb = np.where(a > 0.5, out[..., :3] / np.maximum(a / 255.0, 1e-4), 0)
    res = np.dstack([np.clip(rgb, 0, 255), a]).astype(np.uint8)
    return Image.fromarray(res)


def main() -> None:
    for stem in KEYED + OPAQUE:
        src = find_source(stem)
        rgb = np.asarray(Image.open(src).convert("RGB"), np.float32)
        if stem in KEYED:
            rgba = chroma_key(rgb)
        else:
            rgba = np.dstack([rgb, np.full(rgb.shape[:2], 255.0, np.float32)])
        out = resize_rgba(rgba, TARGET)
        dst = SPRITES / f"{stem}.png"
        out.save(dst, optimize=True)
        a = np.asarray(out)[..., 3]
        print(f"{src.name:22s} -> {dst.name:20s} {out.size}  transparent={(a == 0).mean():.1%}")


if __name__ == "__main__":
    main()
