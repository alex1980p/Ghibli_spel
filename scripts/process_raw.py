#!/usr/bin/env python3
"""Bearbetar de nya målade bilderna i assets/raw/ till spelfärdiga PNG:er.

- Lagerbilder (himmel, berg, trädlinje, risfält, väg) skalas till 1920x1080,
  friläggs (utom himlen) och görs sömlösa i X-led -> assets/sprites/v2/
- Moln och rekvisita friläggs, beskärs till motivet och skalas upp till samma
  pixeltäthet som lagren (1920/1344) -> assets/sprites/v2/clouds/ och props/
- Buskbilden delas upp i separata buskar (bush_1..3).

Originalen i assets/raw lämnas orörda.
Kör:  python3 scripts/process_raw.py
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

from convert_backgrounds import chroma_key, resize_rgba
from make_seamless import make_seamless

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "assets" / "raw"
OUT = ROOT / "assets" / "sprites" / "v2"
TARGET = (1920, 1080)

# namn -> (frilägg?, bandbredd för sömlös övertoning)
LAYERS = {
    "bg_sky": (False, 420),
    "bg_mountains": (True, 300),
    "mid_treeline": (True, 220),
    "mid_ricefields": (True, 260),
    "ground_road": (True, 240),
}
# Lätt oskärpa (px, gaussisk sigma) som djupskärpa: ju längre bort, desto mjukare.
BLUR = {"bg_mountains": 0.7, "mid_treeline": 0.6, "mid_ricefields": 0.4}
CLOUDS = ["cloud_a", "cloud_b", "cloud_c"]
PROPS = ["prop_shelter", "prop_vending", "prop_tree"]
PAD = 4


def load(name: str) -> np.ndarray:
    return np.asarray(Image.open(RAW / f"{name}.jpg").convert("RGB"), np.float32)


def crop_to_alpha(img: Image.Image) -> Image.Image:
    a = np.asarray(img)[..., 3]
    ys, xs = np.nonzero(a > 8)
    x0, x1 = max(xs.min() - PAD, 0), min(xs.max() + PAD + 1, img.width)
    y0, y1 = max(ys.min() - PAD, 0), min(ys.max() + PAD + 1, img.height)
    return img.crop((x0, y0, x1, y1))


def blur_rgba(img: Image.Image, sigma: float) -> Image.Image:
    """Gaussisk oskärpa med premultiplicerad alfa (inga mörka kanter), sömlös i x."""
    a = np.asarray(img, np.float32) / 255.0
    al = a[..., 3:4]
    pre = np.concatenate([a[..., :3] * al, al], axis=2)
    pre = ndimage.gaussian_filter(pre, sigma=(sigma, sigma, 0), mode=("nearest", "wrap", "nearest"))
    al = pre[..., 3:4]
    rgb = np.where(al > 1e-4, pre[..., :3] / np.maximum(al, 1e-4), 0)
    return Image.fromarray((np.clip(np.concatenate([rgb, al], 2), 0, 1) * 255 + 0.5).astype(np.uint8))


def upscaled(rgba: np.ndarray) -> Image.Image:
    h, w = rgba.shape[:2]
    s = TARGET[0] / w
    return resize_rgba(rgba, (round(w * s), round(h * s)))


def main() -> None:
    (OUT / "clouds").mkdir(parents=True, exist_ok=True)
    (OUT / "props").mkdir(parents=True, exist_ok=True)

    for name, (keyed, band) in LAYERS.items():
        rgb = load(name)
        rgba = chroma_key(rgb) if keyed else np.dstack([rgb, np.full(rgb.shape[:2], 255.0, np.float32)])
        full = resize_rgba(rgba, TARGET)
        before = np.asarray(full, np.float32)
        tile = make_seamless(full, band)
        if name in BLUR:
            tile = blur_rgba(tile, BLUR[name])
        tile.save(OUT / f"{name}.png", optimize=True)
        arr = np.asarray(tile, np.float32)
        a = arr[..., 3]
        rows = np.nonzero((a > 128).mean(axis=1) > 0.5)[0]
        span = f"opak rad {rows.min()}-{rows.max()}" if len(rows) else "-"
        print(f"{name:16s} kant före {np.abs(before[:, -1] - before[:, 0]).mean():5.1f}"
              f" efter {np.abs(arr[:, -1] - arr[:, 0]).mean():4.1f}  {span}")

    for name in CLOUDS:
        img = crop_to_alpha(upscaled(chroma_key(load(name))))
        img.save(OUT / "clouds" / f"{name}.png", optimize=True)
        print(f"{name:16s} {img.size}")

    for name in PROPS:
        img = crop_to_alpha(upscaled(chroma_key(load(name))))
        img.save(OUT / "props" / f"{name}.png", optimize=True)
        print(f"{name:16s} {img.size}")

    # Buskarna: dela upp i sammanhängande klumpar (ihopslagna med lite dilatering).
    bushes = upscaled(chroma_key(load("prop_bushes")))
    a = np.asarray(bushes)[..., 3] > 8
    labels, n = ndimage.label(ndimage.binary_dilation(a, iterations=12))
    sizes = ndimage.sum(a, labels, range(1, n + 1))
    keep = sorted([i + 1 for i in np.argsort(sizes)[::-1][:3]],
                  key=lambda l: ndimage.center_of_mass(a, labels, l)[1])
    for k, lab in enumerate(keep, 1):
        arr = np.asarray(bushes).copy()
        arr[..., 3] = np.where(labels == lab, arr[..., 3], 0)
        img = crop_to_alpha(Image.fromarray(arr))
        img.save(OUT / "props" / f"bush_{k}.png", optimize=True)
        print(f"bush_{k:<11d} {img.size}")


if __name__ == "__main__":
    main()
