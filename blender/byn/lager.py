"""Byns bakgrundslager i Blender (sömlösa i sidled):
Blender -b --factory-startup -P blender/byn/lager.py -- <utmapp> bytak tradgard grand"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
args = sys.argv[sys.argv.index("--") + 1:]; OUT = args[0]; W, H = 1920, 1080


def cam(px, pitch, row0):
    """Punkten (·, 0, 0) hamnar på bildrad row0."""
    camera_ortho(W, H, px, (W / px / 2, 0, (row0 - H / 2) / px / math.cos(pitch)), pitch)


def far_roof(x0, x1, y0, z0, run, rise, m, curve=0.0):
    N = 6; n = round((x1 - x0) / .5); e0, e1 = x0, x1
    xm = (x0 + x1) / 2; ins = min(.3, 1.5 / (x1 - x0)) if rise > .8 else 0      # valmat tak: smalare upptill
    def pt(x, t, h): u = abs(2 * (x - x0) / (x1 - x0) - 1); return (xm + (x - xm) * (1 - ins * t), y0 + run * t, z0 + rise * (t - curve * t * (1 - t)) + h + curve * .5 * u ** 4 * (1 - t))
    v = [pt(x0 + (x1 - x0) * i / 12, t / N, 0) for t in range(N + 1) for i in range(13)]
    mesh(v, [(t * 13 + i, t * 13 + i + 1, t * 13 + i + 14, t * 13 + i + 13) for t in range(N) for i in range(12)], m)
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n; v = [pt(x + s * .07, t / N, .07 + .02 * abs(s)) for t in range(N + 1) for s in (-1, 1)] + [pt(x - .07, 0, -.06), pt(x + .07, 0, -.06)]
        mesh(v, [(2 * t, 2 * t + 1, 2 * t + 3, 2 * t + 2) for t in range(N)] + [(2 * N + 2, 2 * N + 3, 1, 0)], m)
    a = pt(x0, 1, 0); x0, x1 = a[0], pt(x1, 1, 0)[0]; box(x0, x1, a[1] - .2, a[1] + .2, a[2], a[2] + .32, m)
    for x in (x0, x1): box(x - .14, x + .14, a[1] - .25, a[1] + .25, a[2] - .1, a[2] + .55, m)
    box(e0 + .1, e1 - .1, y0 + .1, y0 + .2, z0 - .2, z0 - .03, "woodV")


def far_house(x, y, w, two, m, wall):
    h = 4.6 if two else 2.7; box(x + .5, x + w - .5, y, y + 4, 0, h + .3, wall, 0, 0); box(x + .5, x + w - .5, y - .03, y, 0, 1.0 if not two else 3.3, "woodD", 0, 0)
    for f in ([0] if not two else [0, 2.4]):
        k = x + .9
        while k < x + w - 1.4:
            q = random.choice([.8, 1.1, 1.4])
            if random.random() < .7: box(k, k + q, y - .08, y - .02, 1.15 + f, 2.1 + f, random.choice(["lit", "paper", "dark", "woodL"]), 0, .02); box(k + q / 2 - .03, k + q / 2 + .03, y - .11, y - .06, 1.15 + f, 2.1 + f, "woodH", 0, 0)
            k += q + .5
    if two: far_roof(x + .1, x + w - .1, y - .9, 2.55, .95, .4, m)
    far_roof(x, x + w, y - .9, h, 3.0, 1.35, m)


def blob_tree(x, y, h, w, m):
    cyl((x, y, h * .3), .14, h * .6, "z", "woodD", 8)
    for _ in range(int(16 * w)): clump((x + random.gauss(0, w * .4), y + random.uniform(-.4, .4), h * random.uniform(.5, .95)), random.uniform(.5, .8), 70, m, .3)


def bytak():
    P = W / 30; x = -.5; k = 0
    while x < P - 6.5:                               # bortre raden
        w = random.uniform(7, 10); w = P - .5 - x if P - .5 - x - w < 7 else w
        far_house(x, 13, w - .2, k % 3 != 1, random.choice(["tileF", "tileF", "tileG"]), random.choice(["plaster", "ochre", "white"])); x += w + random.choice((0, 0, 1.2)); k += 1
    far_house(25, 9.5, 12, True, "tileF", "woodD"); far_roof(23.6, 38.4, 7.6, 5.6, 4.2, 3.4, "tileF", .6)      # templet
    x = .8; k = 0
    while x < P - 7:
        w = random.uniform(6.6, 8.4); w = P - 1.2 - x if P - 1.2 - x - w < 7 else w
        far_house(x, random.uniform(-.5, 2), w, k % 3 == 1, random.choice(["tileF", "tileF", "tileG"]), random.choice(["plaster", "ochre", "white"])); x += w
        if x < P - 8: blob_tree(x + .9, 1, random.uniform(3.6, 6.2), random.uniform(1.1, 1.6), random.choice(["leafD", "cedar", "leaf"])); x += random.uniform(1.2, 2.4)
        k += 1
    for dx in (-.7, .7): box(14.9 + dx - .07, 14.9 + dx + .07, 10, 10.15, 0, 8.6, "metal")     # vattentorn
    lathe(14.9, 10, [(.1, 8.5), (1.15, 8.6), (1.15, 10), (.2, 10.6)], "tinF")
    # elstolpar och ledningar
    xs = [4.5 + P * i / 4 for i in range(4)]
    for i, x in enumerate(xs):
        cyl((x, -2, 4.2), .11, 8.4, "z", "woodD", 10)
        for z, w in ((7.9, 1), (7.3, .8)): box(x - w, x + w, -2.12, -2, z, z + .13, "woodD")
        for z, off in ((8.05, -.9), (8.05, .9), (7.45, .7)):
            v = []; q = P / 4
            for j in range(25): t = j / 24; zz = z - 3.2 * t * (1 - t); v += [(x + off + q * t, -2, zz - .022), (x + off + q * t, -2, zz + .022)]
            mesh(v, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(24)], "ink").pass_index = 1
    box(0, P, -3, 20, -1, 0, "earth", 0, 0); repeat(P); cam(30, math.radians(7), 736)


def tradgard():
    P = W / 128; box(0, P, -4, 3, -.4, 0, "leafD", 0, 0)
    def wall(x0, x1, y):
        z = 0
        for r in range(3):
            x = x0
            while x < x1 - .05:
                w = min(random.uniform(.3, .65), x1 - x); w = x1 - x if x1 - x - w < .2 else w; box(x, x + w - .015, y, y + .25, z, z + .27, "stone", .012, .04); x += w
            z += .28
        box(x0 + .02, x1 - .02, y + .05, y + .2, 0, .82, "dark", 0, 0); roof(x0 - .08, x1 + .08, y - .2, .86, y + .12, 1.02, rows=2, rafters=False, ridge=False, cw=.24)
        x = x0 - .06
        while x < x1: cyl((x + .2, y + .13, 1.07), .08, .41, "x", "tile"); x += .4
    def fence(x0, x1, y):
        x = x0
        while x < x1: box(x, x + .1, y, y + .03, 0, random.uniform(.93, 1.0), "woodL", .004); x += .13
        for z in (.25, .75): box(x0, x1, y - .04, y, z, z + .06, "woodH")
    def hedge(x0, x1, y, h):
        for _ in range(int((x1 - x0) * 34)): clump((random.uniform(x0, x1), y + random.uniform(-.1, .15), random.uniform(.12, h - .12)), random.uniform(.14, .2), 60, random.choice(["leaf", "leafD", "leafD"]), .09)
    wall(.3, 3.5, 1.0); hedge(3.7, 5.7, 1.0, 1.05); fence(5.9, 8.2, 1.1); hedge(12.7, 14.8, 1.2, .95); fence(8.2, 9.3, 1.1); wall(9.5, 12.5, 1.3)
    for x in [3.9 + .42 * i for i in range(5)] + [6.2 + .42 * i for i in range(7)]:      # tomatkäppar och grönsaker
        cyl((x, .1, .6), .014, 1.2, "z", "woodL", 8)
        for z in (.2, .4, .6, .8, .98): clump((x + random.uniform(-.06, .06), .06, z), .11, 34, "leaf", .1)
        for _ in range(3): lathe(0, 0, [(.01, -.03), (.035, 0), (.01, .03)], "fruit", 10).location = (x + random.uniform(-.1, .1), -.08, random.uniform(.3, .9))
    for x in [.5 + .34 * i for i in range(9)] + [9.7 + .34 * i for i in range(9)]: clump((x, -.1, .1), .15, 60, "leaf", .15, .6)
    for x in (9.0, 12.62, 13.1, 14.7):                       # solrosor
        h = random.uniform(1.25, 1.5); cyl((x, .4, h / 2), .016, h, "z", "leafD", 8)
        for z in (.4, .7, .95): clump((x, .36, z * h), .1, 14, "leaf", .2)
        o = lathe(0, 0, [(.05, -.02), (.14, 0), (.14, .02), (.05, .03)], "yellow", 14, "y"); o.location = (x, .3, h); lathe(0, 0, [(.06, 0), (.05, .02)], "woodD", 14, "y").location = (x, .25, h)
    for _ in range(120): tuft(random.uniform(0, P), random.uniform(-1.8, -.3), 5, .2)
    repeat(P); cam(128, math.radians(12), 792)


def grand():
    P = W / 157; S = .35
    def row(y0, y1, lo, hi, m, g):
        x = 0
        while x < P - .05:
            w = random.uniform(lo, hi); w = P - x if P - x - w < lo else w
            box(x + g / 2, x + w - g / 2, y0, y1 - g, -.1, random.uniform(-.004, .004), m, .0015, .012); x += w
    row(-1.75, .98, 2.6, 4.4, "lane", .014)                  # gjuten gata i långa fält
    row(-2.12, -1.75, .38, .7, "stone", .022)              # rad av gatsten = mörkare rand
    row(-4.4, -2.12, 2.6, 4.4, "lane", .014)
    for _ in range(16):                                     # sprickor
        x, y = random.uniform(0, P), random.uniform(-3, .8); v = []
        for k in range(9): v += [(x, y, .008), (x + .012, y + .018 * (1 - k / 9), .008)]; x += random.uniform(.05, .16); y += random.uniform(-.1, .1)
        mesh(v, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(8)], "dark").pass_index = 1
    box(0, P, -4.4, 1, -.2, -.022, "earth", 0, 0)
    box(0, P, .98, 1.05, -.2, .02, "stone", 0, .01); box(0, P, 1.05, 1.36, -.3, -.2, "dark", 0, 0)       # rännsten
    x = 0; k = 0
    while x < P - .05:                                      # betonglock och galler
        w = min(.61, P - x)
        if k % 5 == 3:
            for i in range(9): box(x + .02 + i * w / 9, x + .045 + i * w / 9, 1.05, 1.36, -.03, .01, "metal", 0, 0)
        elif k % 5 != 4: box(x, x + w - .02, 1.05, 1.36, -.06, random.uniform(0, .015), "stone", .004, .015)
        x += w; k += 1
    x = 0
    while x < P - .05: w = random.uniform(.7, 1.1); w = P - x if P - x - w < .5 else w; box(x, x + w - .015, 1.36, 1.58, -.2, .1, "stone", .004, .025); x += w
    box(0, P, 1.58, 3.6, -.2, .06, "earth", 0, 0)
    for _ in range(260): r = random.uniform(.015, .05); o = lathe(0, 0, [(r, 0), (r * .8, r * .5), (r * .2, r * .7)], "stone", 8); o.location = (random.uniform(0, P), random.uniform(1.6, 2.6), .06)
    for _ in range(230):
        y = 1.62 + 1.9 * random.random() ** .6; tuft(random.uniform(0, P), y, random.randint(4, 9), .12 + .16 * (y - 1.6) / 2, z=.05)
    for _ in range(60): clump((random.uniform(0, P), random.uniform(2.9, 3.5), .13), random.uniform(.1, .2), 50, random.choice(["leaf", "leafD"]), .1, .7)
    for _ in range(40): lathe(0, 0, [(.005, 0), (.026, .01), (.012, .025)], random.choice(["yellow", "white"]), 8).location = (random.uniform(0, P), random.uniform(1.9, 3.2), random.uniform(.2, .32))
    for _ in range(26): tuft(random.uniform(0, P), random.choice([1.0, 1.36, .4, -.3]) + random.uniform(-.02, .02), 5, .08, spread=.05)
    repeat(P); cam(157, math.asin(S), 905)


for name in args[1:]:
    reset({"bytak": 7, "tradgard": 3, "grand": 5}[name]); globals()[name](); light(); render(f"{OUT}/{name}", 32); print("KLAR", name)
