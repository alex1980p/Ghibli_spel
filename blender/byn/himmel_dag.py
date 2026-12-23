#!/usr/bin/env python3
"""Sommarhimmel för kapitel 1, målad med numpy (sömlös i sidled)."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from akvarell import noise
out = sys.argv[1]; H = 1080
hexc = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
save = lambda p, n: Image.fromarray((np.clip(p, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{out}/{n}.png")


def aniso(rng, W, sy, sx): n = nd.gaussian_filter(rng.standard_normal((H, W)), (sy, sx), mode=("nearest", "wrap")); return (n / n.std()).astype(np.float32)


def himmel():
    W = 1920; rng = np.random.default_rng(11); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = np.clip(yy / 640 + .02 * aniso(rng, W, 34, 170), 0, 1); st = [(0, "2a6db6"), (.28, "4a90cb"), (.55, "86bcd9"), (.78, "c4dfdc"), (1, "f0ecd2")]
    sky = np.dstack([np.interp(t, [a for a, _ in st], [hexc(c)[i] for _, c in st]) for i in range(3)]).astype(np.float32)
    s = aniso(rng, W, 5, 120); mask = np.clip(aniso(rng, W, 60, 220) - .3, 0, 1); rows = np.clip(yy + 9 * np.sin(xx / W * 4 * np.pi), 0, H - 1).astype(int); c = xx.astype(int)
    v = (np.clip(s[rows, c] - .55, 0, 1) * mask[rows, c] * np.clip(yy / 160, 0, 1) * np.clip((700 - yy) / 260, 0, 1) * .8)[..., None]
    sky = sky * (1 - v) + hexc("fff6e2") * v
    save(sky * (1 + .012 * noise(rng, H, W, 40, True) + .010 * noise(rng, H, W, 5, True) + .014 * noise(rng, H, W, .9, True))[..., None], "himmel")


for n in sys.argv[2:]: globals()[n]()
