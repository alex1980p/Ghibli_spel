"""Bygger byns föremål:  Blender -b --factory-startup -P blender/byn/bygg.py -- <utmapp> hus affar …
Skriver <namn>_color.png, <namn>_id.png och <namn>.json (gåbara ytor i pixlar). Se akvarell.py."""
import sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import sommar
from sommar import *
PX = 180            # texturpixlar per meter; i spelet skalas de 0,875 (158 px/m)
args = sys.argv[sys.argv.index("--") + 1:]; OUT = args[0]


def stom(X, F, bays, TOP, wall, posts=True):
    """Grundstenar, veranda, väggfält, stolpar och bjälkar."""
    n = max(3, round(X * 2 / 1.07))
    for i in range(n + 1):
        x = -X + .1 + i * (2 * X - .2) / n
        box(x - .17, x + .17, -1.0, -.68, 0, .17, "stone", .03, .04); box(x - .055, x + .055, -.9, -.79, .15, F - .06, "woodV")
    box(-X, X, -.55, 3.8, 0, F - .05, "dark")
    for i in range(5): box(-X - .05, X + .05, -.98 + i * .2, -.785 + i * .2, F - .05, F + random.uniform(0, .008), "woodL", .001)
    box(-X - .05, X + .05, -1.0, -.95, F - .17, F - .04, "woodH")
    box(-X + .1, X - .1, .05, .12, F, 3.0, wall, 0, 0)
    for x in bays: box(x - .075, x + .075, -.09, .06, F - .02, 3.02, "woodV")
    box(-X, X, -.11, 0, TOP, TOP + .13, "woodH"); box(-X - .1, X + .1, -.1, .02, 2.86, 3.02, "woodH"); box(-X, X, -.1, 0, F - .02, F + .07, "woodH")


def shelf(x0, x1, z0, z1, y=-.05):
    z = z0
    while z < z1:
        box(x0, x1, y, y + .03, z, z + .03, "woodH", 0, .004); x = x0 + .05
        while x < x1 - .1:
            w = random.uniform(.06, .13); box(x, x + w, y - .005, y + .028, z + .03, z + .03 + random.uniform(.1, .22), random.choice(["clay", "cloth", "cream", "rust", "indigo"]), 0, .01); x += w + random.uniform(.01, .05)
        z += .42


def hus():
    F, X, TOP = .5, 3.3, 2.42; stom(X, F, [-3.25, -1.62, 0, 1.62, 3.25], TOP, "plaster")
    planks(-3.2, -1.65, F, TOP); planks(1.65, 3.2, F, TOP)
    shoji(-1.58, -.76, 0, F, TOP); shoji(-.8, .02, -.05, F, TOP, "lit"); shoji(.8, 1.6, 0, F, TOP)
    box(.02, .82, -.02, -.005, F, TOP, "dark", 0, 0); shelf(.1, .76, .95, 1.7)
    lattice(-2.95, -1.95, 1.35, 2.12); lattice(2.0, 2.9, 1.35, 2.12); noren(.03, .83, TOP - .02, "cloth")
    for x in (-3.2, -1.07, 1.07, 3.2): box(x - .06, x + .06, -1.36, -1.25, .1, 2.82, "woodV"); box(x - .16, x + .16, -1.47, -1.14, 0, .12, "stone", .02, .04)
    top = roof(-3.95, 3.95, -1.45, 2.98, 1.75, 4.28)
    box(0, .9, -1.75, -1.2, 0, .2, "stone", .01, .06)
    pot(-2.75, -1.5, .17, .3, 7, 2.6); pot(-2.25, -1.55, .13, .22, 4, 2); pot(2.35, -1.55, .19, .32, 8, 2.6, flowers=5); pot(2.85, -1.5, .13, .22, 4, 3.4)
    for x in (-3.6, -1.75, -1.3, -.35, 1.25, 1.75, 3.5): tuft(x, -1.62, random.randint(8, 18), random.uniform(.12, .26))
    gobo(-3.6, 4.0)
    return 8.6, 5.3, [("eave", -3.95, 3.95, -1.5, 3.08), ("ridge", -3.9, 3.9, 1.75, top)]


def hus_b():
    """Smalare hus med ockrafärgad lerputs, brunt tegel och tända fönster."""
    F, X, TOP = .5, 2.5, 2.42; stom(X, F, [-2.45, -.82, .82, 2.45], TOP, "ochre")
    planks(-2.4, -.88, F, 1.25, m="woodD"); lattice(-2.05, -1.2, 1.5, 2.15, "lit"); box(-2.4, -.88, -.03, .03, 1.22, 1.29, "woodH")
    shoji(-.76, .04, 0, F, TOP, "lit"); shoji(0, .76, -.05, F, TOP)
    planks(.88, 2.4, F, 1.25, m="woodD"); box(.88, 2.4, -.03, .03, 1.22, 1.29, "woodH"); lattice(1.2, 2.05, 1.5, 2.15, "lit")
    noren(-.74, .74, TOP - .02, "rust", 5, .5)
    for x in (-2.4, 2.4): box(x - .06, x + .06, -1.36, -1.25, .1, 2.82, "woodV"); box(x - .16, x + .16, -1.47, -1.14, 0, .12, "stone", .02, .04)
    top = roof(-3.1, 3.1, -1.45, 2.98, 1.55, 4.2, "tileB")
    box(-.5, .5, -1.75, -1.2, 0, .2, "stone", .01, .06)
    for i in range(4): pot(1.3 + i * .34, -1.5, .12, .2, 3, 1.8 + i % 2, flowers=3)
    box(1.15, 2.6, -1.62, -1.36, 0, .02, "woodH")
    for k in range(6): cyl((-1.9 + k * .13, -1.1, .62 + .02 * (k % 2)), .06, .5, "y", "woodL")   # ved på verandan
    for k in range(5): cyl((-1.83 + k * .13, -1.1, .74), .06, .5, "y", "woodL")
    for x in (-2.75, -1.6, -.8, .85, 2.7): tuft(x, -1.62, random.randint(8, 18), random.uniform(.12, .26))
    gobo(-4.2, 4.6, 700)
    return 6.9, 5.2, [("eave", -3.1, 3.1, -1.5, 3.08), ("ridge", -3.05, 3.05, 1.55, top)]


def hus_tva():
    """Två våningar: nedre tak, balkong med räcke, övre tak."""
    F, X = .35, 2.7; box(-X, X, .06, 4, 0, 5.3, "dark", 0, 0); box(-X, X, -.03, .02, 0, F, "stone", 0, .02)
    for x in (-2.65, -1.0, .75, 2.65): box(x - .08, x + .08, -.12, .05, 0, 2.95, "woodV")
    planks(-2.58, -1.08, F, 2.35); lattice(-2.3, -1.4, 1.25, 2.0, "lit")
    shoji(-.92, -.1, -.02, F, 2.3, "lit"); shoji(-.14, .67, -.07, F, 2.3); noren(-.9, .66, 2.27, "indigo", 5, .55, -.16)
    planks(.83, 2.58, F, 2.35, m="woodD"); lattice(1.2, 2.2, 1.3, 2.0)
    box(-X, X, -.12, 0, 2.32, 2.46, "woodH"); box(-X, X, -.04, 0, 2.46, 2.8, "plaster", 0, 0)
    roof(-3.05, 3.05, -1.3, 2.72, 0, 3.2, rows=5, ridge=False)
    # övervåning
    box(-X + .05, X - .05, 0, .05, 3.0, 5.3, "plaster", 0, 0)
    for x in (-2.6, -.95, .95, 2.6): box(x - .07, x + .07, -.12, .05, 3.1, 5.3, "woodV")
    for a, b, m in ((-2.5, -1.75, "paper"), (-1.8, -1.05, "lit"), (-.85, .02, "lit"), (-.02, .85, "paper")): shoji(a, b, -.05, 3.38, 4.85, m, 3, 4, .3)
    planks(1.03, 2.52, 3.3, 4.85, -.04); lattice(1.35, 2.2, 3.9, 4.6, "paper", -.04)
    box(-X, X, -.13, 0, 4.85, 4.98, "woodH")
    for i in range(4): box(-2.75, 2.75, -.86 + i * .2, -.67 + i * .2, 3.36, 3.41, "woodL", .001)
    box(-2.78, 2.78, -.92, -.86, 3.26, 3.42, "woodH")
    for i in range(7): x = -2.72 + i * 5.44 / 6; box(x - .045, x + .045, -.93, -.84, 3.2, 4.2, "woodH")
    for z, h in ((4.17, .07), (3.86, .045), (3.6, .045)): box(-2.85, 2.85, -.94, -.83, z, z + h, "woodL")
    n = 34
    for i in range(n): x = -2.7 + i * 5.4 / (n - 1); box(x - .014, x + .014, -.9, -.87, 3.42, 3.88, "woodH", 0, 0)
    box(-2.2, -1.3, -1.02, -.78, 3.75, 4.26, "cream", .01, .05); box(-1.2, -.5, -1.02, -.78, 3.85, 4.26, "cloth", .01, .05)   # sängkläder på vädring
    top = roof(-3.4, 3.4, -1.35, 5.22, 1.7, 6.42)
    box(-.6, .5, -.75, -.1, 0, .18, "stone", .01, .06); pot(1.1, -.7, .2, .34, 8, 3.2); pot(1.65, -.75, .15, .26, 5, 2, flowers=5); pot(-1.2, -.7, .15, .26, 5, 2.6)
    for x in (-2.8, -2.2, .7, 2.2, 2.8): tuft(x, -.95, random.randint(8, 18), random.uniform(.12, .26))
    gobo(-3.6, 5.2, 900, 1.5, 1.6)
    return 7.4, 7.5, [("low", -3.05, 3.05, -1.35, 2.83), ("rail", -2.85, 2.85, -.9, 4.24), ("eave", -3.4, 3.4, -1.4, 5.33), ("ridge", -3.35, 3.35, 1.7, top)]


def awning(m1, m2, n, X=2.75, scallop=True):
    """Randig markis med flikar i framkanten; samma läge på alla affärer (studsytan)."""
    w = 2 * X / n; y0, z0, y1, z1 = -.06, 2.66, -1.35, 2.2
    for i in range(n):
        v, f = [], []; x = -X + i * w
        for r in range(7):
            t = r / 6
            for c in range(3): v.append((x + w * c / 2, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - .05 * math.sin(t * math.pi) + .01 * (c == 1)))
        for c in range(3): v.append((x + w * c / 2, y1 - .01, z1 - (.24 if c == 1 and scallop else .17)))
        for r in range(7):
            for c in range(2): a = r * 3 + c; f.append((a, a + 1, a + 4, a + 3))
        mesh(v, f, m1 if i % 2 else m2, True)
    for x in (-X + .03, X - .03): box(x - .02, x + .02, -1.33, -.05, 2.12, 2.15, "metal")


def lantern(x, y, z, m="lit", s=1.0):
    lathe(x, y, [(.05 * s, 0), (.13 * s, .05 * s), (.17 * s, .17 * s), (.13 * s, .3 * s), (.05 * s, .35 * s)], m, 20).location.z = z
    for q in (0, .335): lathe(x, y, [(.07 * s, 0), (.07 * s, .03 * s)], "ink", 16).location.z = z + q * s
    for q in (.09, .17, .25): lathe(x, y, [(.168 * s if q == .17 else .15 * s, 0), (.172 * s if q == .17 else .155 * s, .006)], "rust", 20).location.z = z + q * s
    cyl((x, y, z + .45 * s), .008, .2, "z", "ink", 6)


def tehus():
    """Tehus: ockravägg med runt fönster, markis i rost och grädde, papperslyktor."""
    X = 2.9; box(-X, X, .06, 4, 0, 3.3, "dark", 0, 0); box(-X, X, -.05, .3, 0, .16, "stone", 0, .03); box(-X, X, 0, .06, .16, 3.3, "ochre", 0, 0)
    planks(-X, X, .16, .8, -.03, .22, "woodD"); box(-X, X, -.07, 0, .78, .86, "woodH")
    for x in (-2.83, -.55, 2.83): box(x - .08, x + .08, -.12, .05, .1, 3.3, "woodV")
    shoji(-2.7, -1.7, -.06, .16, 2.42, "lit", 3, 5, .6); shoji(-1.75, -.65, -.1, .16, 2.42, "lit", 3, 5, .6)
    noren(-2.6, -.7, 2.44, "cream", 5, .55, -.22)
    cx, cz, R = 1.15, 1.6, .62                             # runt fönster med spröjs
    cyl((cx, -.03, cz), R, .05, "y", "lit", 40)
    n = 40; v = [(cx + r * math.cos(6.28318 * k / n), y, cz + r * math.sin(6.28318 * k / n)) for y in (-.13, -.02) for r in (R, R + .1) for k in range(n)]
    mesh(v, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [(n + k, n + (k + 1) % n, 3 * n + (k + 1) % n, 3 * n + k) for k in range(n)] + [(k, 2 * n + k, 2 * n + (k + 1) % n, (k + 1) % n) for k in range(n)], "woodL")
    for k in range(-2, 3):
        o = k * .22; h = math.sqrt(R * R - o * o); box(cx + o - .014, cx + o + .014, -.1, -.05, cz - h, cz + h, "woodH", 0, 0)
    for o in (-.2, .2): h = math.sqrt(R * R - o * o); box(cx - h, cx + h, -.1, -.05, cz + o - .014, cz + o + .014, "woodH", 0, 0)
    awning("rust", "cream", 11)
    planks(-2.8, 2.8, 2.72, 3.25, -.05, .3, "woodL"); roof(-3.4, 3.4, -.75, 3.36, 1.7, 4.3, "tileB")
    for x in (-2.6, 2.55): lantern(x, -1.2, 1.62, "lit", 1.15)
    for x in (.1, 1.9): box(x, x + .1, -.85, -.35, 0, .4, "woodV")
    box(-.05, 2.15, -.9, -.3, .4, .46, "rust", 0, .02); lathe(.6, -.6, [(.05, .46), (.08, .5), (.07, .56), (.03, .58)], "clay", 16); lathe(.9, -.62, [(.03, .46), (.045, .53)], "cream", 14); lathe(1.1, -.6, [(.03, .46), (.045, .53)], "cream", 14)
    pot(2.55, -.6, .2, .36, 7, 3.4, "ink", "leafD"); pot(-2.85, -.5, .15, .28, 5, 2.4, "ink", "leaf", 5)
    for x in (-3, -.4, 2.2, 3.1): tuft(x, -.7, random.randint(8, 14), .2)
    gobo(-3.8, 4.4, 600); return 7.4, 4.9, [("awning", -2.7, 2.7, -.9, 2.36)]


def badhus():
    """Byns badhus: glaserat kakel, svängd entrégavel, grönt tegel och hög skorsten."""
    X = 2.6; box(-X, X, .05, 4, 0, 3.0, "dark", 0, 0); box(-X, X, 0, .05, 1.0, 3.0, "white", 0, 0); box(-X - .05, X + .05, -.12, .3, 0, .18, "stone", 0, .03)
    for r in range(5):                                      # kakel
        for k in range(20):
            x = -X + (k + (.5 if r % 2 else 0)) * .26; a, b = max(x, -X), min(x + .25, X)
            if b - a > .04 and (b < -.95 or a > .95): box(a, b, -.03, .02, .18 + r * .165, .335 + r * .165, "cloth" if r == 3 else "glaze", 0, .01)
    box(-X, X, -.07, .02, 1.0, 1.08, "woodH")
    for x in (-2.52, -1.05, 1.05, 2.52): box(x - .08, x + .08, -.1, .05, .1, 3.0, "woodV")
    for a, b in ((-2.3, -1.3), (1.3, 2.3)): lattice(a, b, 1.5, 2.4, "lit")
    shoji(-.95, .02, -.05, .18, 2.3, "lit", 3, 5, .5); shoji(-.02, .95, -.09, .18, 2.3, "paper", 3, 5, .5)
    noren(-.95, -.03, 2.32, "indigo", 3, .8, -.2); noren(.03, .95, 2.32, "rust", 3, .8, -.2)
    n = 24; pts = []                                       # karahafu: svängd gavel över dörren
    for k in range(n + 1):
        t = 2 * k / n - 1; pts.append((t * 1.5, 2.62 + .5 * (.5 + .5 * math.cos(math.pi * min(abs(t) * 1.12, 1))) + .1 * max(0, abs(t) - .8) * 5))
    for (d0, d1, y0, y1, m) in ((0, .12, -1.15, .1, "tileT"), (-.13, 0, -1.08, .1, "woodL")):
        v = [(x, y, z + d) for y in (y0, y1) for d in (d0, d1) for x, z in pts]; q = n + 1
        mesh(v, [(k, k + 1, q + k + 1, q + k) for k in range(n)] + [(q + k, q + k + 1, 3 * q + k + 1, 3 * q + k) for k in range(n)] + [(k, 2 * q + k, 2 * q + k + 1, k + 1) for k in range(n)], m)
    v = [(x * .9, -.5, z - .13) for x, z in pts] + [(x * .9, -.5, 2.55) for x, z in pts]; mesh(v, [(k, k + 1, n + 2 + k, n + 1 + k) for k in range(n)], "white")
    for x in (-1.25, 1.25): box(x - .07, x + .07, -1.0, -.86, .1, 2.6, "woodV"); box(x - .14, x + .14, -1.07, -.79, 0, .14, "stone", 0, .04)
    box(-1.35, 1.35, -1.0, -.88, 2.48, 2.6, "woodH")
    top = roof(-3.1, 3.1, -1.0, 2.98, 1.55, 4.12, "tileT")
    lathe(1.75, 3.2, [(.34, 2), (.27, 7.6), (.33, 7.62), (.33, 7.8), (.25, 7.82)], "brick", 24)       # skorsten
    for z in (4.9, 5.8, 6.7): lathe(1.75, 3.2, [(.335 - .0125 * (z - 2), z), (.335 - .0125 * (z - 2), z + .06)], "metal", 24)
    box(-1.1, 1.1, -1.6, -.9, 0, .12, "stone", 0, .04)
    for k in range(3): lathe(-2.2 + k * .3, -.45, [(.1, 0), (.13, .2), (.12, .2)], "woodL", 18)      # träspannar
    lathe(-2.05, -.47, [(.1, .2), (.13, .4), (.12, .4)], "woodL", 18); pot(2.1, -.5, .18, .3, 7, 3); pot(2.6, -.45, .13, .22, 4, 2, flowers=4)
    for x in (-2.8, -1.5, 1.5, 2.9): tuft(x, -.7, random.randint(8, 16), .2)
    gobo(-3.8, 4.4, 650); return 6.9, 8.3, [("eave", -3.1, 3.1, -1.05, 3.08), ("ridge", -3.05, 3.05, 1.55, top)]


def bondgard():
    """Gammal bondgård med tjockt vasstak."""
    F, X, TOP = .5, 3.3, 2.42; stom(X, F, [-3.25, -1.1, 1.1, 3.25], TOP, "ochre")
    planks(-3.2, -1.18, F, TOP, m="woodD", w=.26); lattice(-2.7, -1.6, 1.3, 2.05, "lit")
    for i, (a, b) in enumerate(((-1.03, -.3), (-.35, .38), (.33, 1.03))): shoji(a, b, -.05 * (i % 2), F, TOP, ("paper", "lit", "lit")[i], 3, 6)
    planks(1.18, 3.2, F, 1.3, m="woodD", w=.26); box(1.18, 3.2, -.03, .03, 1.28, 1.35, "woodH")
    for k in range(7):                                      # torkande majs och kaki under takfoten
        x = 1.35 + k * .27; cyl((x, -.35, 2.42), .006, .75, "z", "ink", 6)
        for q in range(6): lathe(0, 0, [(.015, -.05), (.05, -.02), (.05, .02), (.015, .05)], "yellow" if k % 2 else "fruit", 12).location = (x, -.35, 2.06 + q * .115)
    EY, EZ, RY, RZ = -1.35, 2.75, 1.7, 4.18; L = math.hypot(RY - EY, RZ - EZ); d = Vector((0, (RY - EY) / L, (RZ - EZ) / L)); nn = Vector((0, -d.z, d.y))
    hw = lambda t: 3.95 - 1.15 * t                       # valmat: smalnar uppåt
    P = lambda x, s, h: Vector((x, EY, EZ)) + d * s + nn * h
    mesh([P(sx * hw(s / L), s, h) for h in (-.02, .26) for s in (0, L) for sx in (-1, 1)], BOXF, "strawD")
    for r in range(12):
        s0 = L * r / 12; w = hw(r / 12); x = -w; rad = {"straw": [], "strawD": []}
        while x < w:
            q = random.uniform(.02, .05); s = s0 + random.uniform(-.07, .07); ln = L / 12 + .16; h = .3 + random.uniform(-.02, .02); sk = random.uniform(-.02, .02)
            rad[random.choice(("straw", "straw", "straw", "strawD"))].extend([P(x + dx * q + (sk if ss else 0), s + ss * ln, h - (.05 if ss else 0) + dh) for dh in (-.07, 0) for ss in (0, 1) for dx in (0, 1)]); x += q * .96
        for m, v in rad.items(): mesh(v, [tuple(k + i for i in f) for k in range(0, len(v), 8) for f in BOXF], m).pass_index = 1
    x = -3.95
    while x < 3.95: q = random.uniform(.05, .1); mesh([P(x + dx * q, ss * .1 - .04, h) for h in (random.uniform(-.12, -.04), .3) for ss in (0, 1) for dx in (0, 1)], BOXF, random.choice(("straw", "strawD"))); x += q
    cyl((0, RY, RZ + .2), .3, 5.7, "x", "strawD", 20)
    for k in range(9):                                      # ryttare av trä över nocken
        x = -2.6 + k * .65; cyl((x, RY - .02, RZ + .54), .045, .6, "y", "woodD", 10)
        for sy in (-1,): mesh([(x + a, RY + sy * b, RZ + c) for a in (-.04, .04) for b, c in ((.02, .56), (.02, .48), (.5, .12), (.5, .04))], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 2, 6, 4), (1, 5, 7, 3)], "woodD")
    for z in (.5, ): cyl((0, RY - .05, RZ + z + .02), .05, 5.9, "x", "woodL", 12)
    for _ in range(12): q = random.uniform(-3, 3); s = random.uniform(.2, 2.6); clump(P(q, s, .3), random.uniform(.06, .12), 26, "leafD", .06, .5)
    box(-.45, .45, -1.75, -1.2, 0, .2, "stone", .01, .06)
    for r in range(4):                                      # vedstapel
        for k in range(8 - r % 2): cyl((-2.75 + k * .15 + .075 * (r % 2), -1.35, .08 + r * .13), random.uniform(.065, .078), .42, "y", "woodL", 14)
    pot(1.6, -1.45, .19, .3, 7, 2.6, flowers=5); lathe(2.3, -1.4, [(.17, 0), (.25, .2), (.24, .42), (.17, .5), (.19, .54)], "clay"); lathe(2.85, -1.38, [(.14, 0), (.2, .16), (.18, .32), (.14, .38)], "ink")
    for x in (-3.5, -1.2, -.7, .7, 1.9, 3.4): tuft(x, -1.65, random.randint(8, 18), random.uniform(.14, .28))
    gobo(-3.8, 4.2); return 8.6, 5.2, [("eave", -3.85, 3.85, -1.4, 3.05), ("ridge", -2.8, 2.8, 1.7, RZ + .57)]


def staket():
    """Bambustaket med klängväxt; samma höjd som stenmuren."""
    X = 2.1; k = -X
    while k < X: cyl((k, random.uniform(-.01, .01), .68), .04, random.uniform(1.28, 1.34), "z", "bamboo", 12); k += .084
    for z in (.3, .72, 1.1):
        for y in (-.06, .06): cyl((0, y, z), .03, 2 * X + .1, "x", "bamboo", 12)
        for q in range(9): x = -1.9 + q * .475; box(x - .03, x + .03, -.1, -.03, z - .045, z + .045, "ink", .05, .01)
    for x in (-X, -.7, .7, X): box(x - .07, x + .07, -.08, .1, 0, 1.38, "woodV")
    box(-X - .12, X + .12, -.13, .15, 1.36, 1.44, "woodH", 0, .02)
    for _ in range(46):
        x = X - abs(random.gauss(0, 1.15)); z = random.uniform(.1, 1.3); clump((max(x, -X), -.1, z), random.uniform(.09, .17), 44, random.choice(("leaf", "leafD")), .09)
        if random.random() < .5: o = lathe(0, 0, [(.045, 0), (.05, .015), (.015, .03)], "yellow", 10, "y"); o.location = (max(x, -X), -.28, z)
    for x in (-1.9, -1.2, -.4, .5, 1.3, 1.95): tuft(x, -.2, random.randint(8, 18), .24)
    return 4.9, 2.0, [("top", -X - .1, X + .1, -.1, 1.44)]


def karra():
    """Handkärra lastad med rissäckar."""
    def wheel(x):
        n = 28; R = .42; v = [(x + r * math.cos(6.28318 * k / n), y, R + r * math.sin(6.28318 * k / n)) for y in (-.36, -.3) for r in (R - .06, R) for k in range(n)]
        mesh(v, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [(n + k, n + (k + 1) % n, 3 * n + (k + 1) % n, 3 * n + k) for k in range(n)] + [(k, 2 * n + k, 2 * n + (k + 1) % n, (k + 1) % n) for k in range(n)], "woodD")
        for k in range(5): a = 6.28318 * k / 5 + .3; o = box(-.02, .02, -.02, .02, 0, R - .05, "woodH", 0, 0); o.location = (x + math.cos(a) * (R - .05) / 2, -.33, R + math.sin(a) * (R - .05) / 2); o.rotation_euler = (0, math.pi / 2 - a, 0)
        cyl((x, -.36, R), .07, .12, "y", "metal", 14)
    def sack(x, z, w=.42, h=.3):
        o = lathe(0, 0, [(.03, -w / 2), (h * .36, -w / 2 + .03), (h * .5, -w / 4), (h * .52, 0), (h * .5, w / 4), (h * .36, w / 2 - .03), (.03, w / 2)], "straw", 18, "x"); o.location = (x, -.05, z); o.rotation_euler = (0, random.uniform(-.05, .05), 0)
        for q in (-.12, .12): cyl((x + q, -.05, z), h * .53, .025, "x", "strawD", 18)
    box(-1.3, .62, -.28, .3, .56, .64, "woodH"); wheel(-.05)
    for y in (-.28, .26): box(-1.95, -1.3, y, y + .05, .57, .63, "woodL")
    box(-1.98, -1.92, -.3, .32, .56, .64, "woodL"); box(-1.2, -1.12, -.2, -.12, 0, .56, "woodV")
    for q in range(3): sack(-.42 + q * .44, .79); sack(-.42 + q * .44, 1.08)
    box(-.72, .7, -.3, .25, 1.22, 1.26, "woodL", 0, .01)
    lathe(1.05, -.05, [(.26, 0), (.31, .3), (.31, .6), (.27, .85), (.29, .92)], "clay"); lathe(1.05, -.05, [(.02, .92), (.3, .92), (.3, .95), (.02, .97)], "woodL"); lathe(1.55, -.2, [(.13, 0), (.18, .16), (.13, .34)], "ink")
    for x in (-1.6, -.7, .6, 1.4): tuft(x, -.4, 12, .2)
    return 4.3, 1.9, [("low", -1.3, -.72, -.05, .65), ("high", -.72, .72, -.05, 1.27), ("jar", .75, 1.35, -.05, .97)]


def vedtrave():
    """Vedtrave med litet plåttak och huggkubbe."""
    for r in range(8):
        for k in range(11 - r % 2): cyl((-.62 + k * .135 + .068 * (r % 2), -.02, .1 + r * .125), random.uniform(.056, .068), .5, "y", random.choice(("woodL", "woodL", "woodH")), 12)
    for x in (-.74, .88): box(x - .04, x + .04, -.28, .3, 0, 1.2, "woodV")
    box(-.9, 1.04, -.38, .4, 1.18, 1.22, "woodH"); k = -.92
    while k < 1.04: cyl((k + .04, 0, 1.235), .042, .86, "y", "tin", 10); k += .082
    lathe(-1.2, -.1, [(.27, 0), (.24, .1), (.24, .62), (.02, .63)], "woodD", 20); lathe(-1.2, -.1, [(.02, .62), (.225, .62), (.02, .632)], "woodL", 20)
    o = box(-.02, .02, -.02, .02, 0, .6, "woodL", 0, .005); o.location = (-1.1, -.12, .88); o.rotation_euler = (0, -.5, 0); box(-1.3, -1.12, -.15, -.09, .6, .7, "metal", 0, .01)
    for x in (-1.5, -.8, .4, 1.1): tuft(x, -.4, 14, .22)
    return 3.6, 1.9, [("low", -1.42, -.94, -.1, .64), ("high", -.9, 1.04, -.1, 1.27)]


def tall():
    """Formklippt tall med flata barrkuddar."""
    pts = [(0, 0), (.18, .5), (.05, 1.0), (-.3, 1.5), (-.25, 2.0), (.1, 2.5), (.15, 3.0)]
    def limb(ps, r0, r1):
        v, f = [], []; n = 10
        for i, (x, z) in enumerate(ps):
            r = r0 + (r1 - r0) * i / (len(ps) - 1); v += [(x + math.cos(6.283 * k / n) * r, math.sin(6.283 * k / n) * r, z) for k in range(n)]
        for i in range(len(ps) - 1): f += [(i * n + k, i * n + (k + 1) % n, i * n + n + (k + 1) % n, i * n + n + k) for k in range(n)]
        mesh(v, f, "brick", True)
    limb(pts, .22, .08)
    for a, b in (((-.28, 1.45), (-1.5, 1.75)), ((0, 1.1), (1.35, 1.6)), ((-.25, 2.0), (-1.2, 2.55)), ((.05, 2.4), (1.4, 2.45)), ((.12, 2.8), (-.9, 3.05)), ((.12, 2.8), (1.1, 3.1))): limb([(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - .1 * math.sin(t * 3.14)) for t in (0, .25, .5, .75, 1)], .08, .035)
    for x, z, w in ((-1.6, 1.85, .8), (1.5, 1.72, .75), (-1.25, 2.55, .8), (1.45, 2.5, .8), (.1, 2.35, .7), (-1.05, 3.1, .85), (1.0, 3.12, .85), (0, 3.18, .9)):
        for _ in range(int(w * 26)): q = random.uniform(-1, 1); clump((x + q * w, random.uniform(-.35, .3), z + .09 * (1 - q * q) + random.uniform(-.05, .05)), random.uniform(.15, .22), 110, random.choice(("pine", "pine", "leafD")), .085, .6)
    for x in (-.3, .3): tuft(x, -.3, 14, .24)
    return 5.6, 4.2, [("top", -1.75, 1.75, -.3, 3.3)]


def blombuske():
    """Runda buskar med vita och gula blommor."""
    for cx, r in ((-.95, .62), (.05, .72), (1.0, .6)):
        for _ in range(46):
            a, q = random.uniform(0, math.pi), random.random() ** .5; x, z = cx + math.cos(a) * r * q, .5 + math.sin(a) * (r - .06) * q
            clump((x, random.uniform(-.2, .1), z), random.uniform(.13, .2), 80, random.choice(("leaf", "leafD")), .08)
        for _ in range(16): clump((cx + random.uniform(-r, r) * .9, -.05, random.uniform(.1, .5)), .17, 70, "leafD", .08)
        for _ in range(26): a, q = random.uniform(0, 6.28), random.random() ** .5; o = lathe(0, 0, [(.05, 0), (.055, .015), (.015, .035)], random.choice(("white", "white", "yellow")), 10, "y"); o.location = (cx + math.cos(a) * r * q, -.42, .55 + math.sin(a) * .5 * q)
    for x in (-1.4, -.5, .5, 1.4): tuft(x, -.45, 14, .22)
    return 3.7, 1.7, [("top", -1.4, 1.4, -.1, 1.16)]


def stenlykta():
    """Tänd stenlykta bland blå hortensior."""
    P4 = lambda z0, z1, r0, r1, m: mesh([(sx * r, sy * r, z) for z, r in ((z0, r0), (z1, r1)) for sy in (-1, 1) for sx in (-1, 1)], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], m)
    P4(0, .16, .36, .3, "stone"); lathe(0, 0, [(.15, .16), (.12, .3), (.12, .85), (.16, .95)], "stone", 20); P4(.95, 1.08, .17, .29, "stone")
    P4(1.08, 1.45, .2, .2, "stone"); box(-.12, .12, -.215, -.2, 1.14, 1.4, "lit", 0, 0); box(-.012, .012, -.23, -.21, 1.14, 1.4, "woodH", 0, 0); box(-.12, .12, -.23, -.21, 1.26, 1.28, "woodH", 0, 0)
    P4(1.45, 1.52, .42, .4, "stone"); P4(1.52, 1.72, .38, .12, "stone"); lathe(0, 0, [(.06, 1.72), (.1, 1.8), (.07, 1.9), (.01, 1.96)], "stone", 16)
    for cx, r in ((-1.0, .5), (.95, .55)):
        for _ in range(44): a, q = random.uniform(0, math.pi), random.random() ** .5; clump((cx + math.cos(a) * r * q, random.uniform(-.2, .1), .38 + math.sin(a) * (r - .06) * q), random.uniform(.13, .2), 80, random.choice(("leaf", "leafD")), .09)
        for _ in range(12): clump((cx + random.uniform(-r, r) * .9, -.05, random.uniform(.1, .4)), .17, 70, "leafD", .09)
        for _ in range(13):
            a, q = random.uniform(0, 6.28), random.random() ** .5; bx, bz = cx + math.cos(a) * r * q, .5 + math.sin(a) * .38 * q; m = random.choice(("hyd", "hyd", "hydV"))
            clump((bx, -.38, bz), .1, 60, m, .05, .9)
    for x in (-1.4, -.4, .4, 1.4): tuft(x, -.45, 14, .22)
    return 3.5, 2.4, [("top", -.4, .4, 0, 1.6)]


def blomhylla():
    """Trappställning med krukor framför en trädgård."""
    for i, (z, y) in enumerate(((.35, -.3), (.75, -.02), (1.14, .22))):
        box(-1.5, 1.5, y - .14, y + .16, z, z + .05, "woodL", 0, .008)
        for x in (-1.42, 0, 1.42): box(x - .035, x + .035, y - .1, y - .03, 0, z, "woodV")
        if i < 2:
            x = -1.32
            while x < 1.35:
                r = random.uniform(.08, .12); m = random.choice(("clay", "clay", "ink", "glaze", "cloth"))
                lathe(x, y, [(r * .7, 0), (r, .15), (r * 1.08, .15), (r * 1.08, .18)], m, 18).location.z = z + .05
                for _ in range(2): clump((x + random.uniform(-.03, .03), y, z + .3), r * .95, 44, random.choice(("leaf", "leafD")), .065)
                for _ in range(random.choice((0, 3, 5))): lathe(x + random.uniform(-.1, .1), y - .13, [(.008, 0), (.028, .01), (.015, .025)], random.choice(("yellow", "white", "fruit")), 8).location.z = z + random.uniform(.24, .4)
                x += r * 2 + random.uniform(.05, .13)
    for x in (-1.5, 0, 1.5): tuft(x, -.5, 12, .2)
    return 3.6, 1.9, [("top", -1.5, 1.5, .1, 1.19)]


def affar():
    X = 2.9; box(-X, X, .9, 4, 0, 3.2, "dark", 0, 0); box(-X, X, 0, 4, 0, .12, "stone", 0, .03); box(-X, X, 0, 4, 2.55, 3.2, "dark", 0, 0)
    box(-X + .05, X - .05, .84, .88, .1, 2.55, "lit", 0, 0)
    shelf(-2.6, -.1, .5, 2.2, .75); shelf(.1, 2.6, .5, 2.2, .75)
    for x in (-2.85, -1.0, 1.0, 2.85): box(x - .08, x + .08, -.08, .08, 0, 2.6, "woodV")
    for a, b in ((-2.77, -1.9), (-1.95, -1.08), (1.08, 1.95), (1.9, 2.77)):   # glasdörrar: bara karmar
        for x in (a, b - .06): box(x, x + .06, -.03, .03, .12, 2.45, "woodH")
        for z in (.12, 1.2, 2.39): box(a, b, -.03, .03, z, z + .07, "woodH")
        box(a + .06, b - .06, -.01, .02, .19, .62, "woodL")
    box(-X, X, -.1, .02, 2.45, 2.6, "woodH")
    # skyltbräda utan text, plåttak
    planks(-2.8, 2.8, 2.6, 3.2, 0, .24, "woodD"); box(-1.9, 1.9, -.12, -.04, 2.72, 3.12, "woodL", 0, .02)
    box(-3.15, 3.15, -.4, 4, 3.24, 3.3, "woodH")
    k = -3.2
    while k < 3.2: cyl((k + .04, 1.7, 3.34), .045, 4.3, "y", "tin", 10); k += .085
    box(-3.2, 3.2, -.5, -.44, 3.24, 3.36, "tin")
    awning("cloth", "cream", 15)
    # bänk, lådor med grönsaker
    for x in (-.85, .75): box(x, x + .08, -.75, -.4, .0, .42, "woodV")
    for i in range(3): box(-1.0, .98, -.78 + i * .14, -.66 + i * .14, .42, .47, "woodL")
    for x, y, m in ((-2.6, -.8, "fruit"), (-1.95, -.8, "leafD"), (1.3, -.8, "leaf"), (1.95, -.8, "clay")):
        for z in (0, .1, .2): box(x, x + .6, y, y + .05, z + .01, z + .09, "woodL")
        for q in (x, x + .55): box(q, q + .05, y, y + .4, .0, .3, "woodH")
        if m.startswith("leaf"):
            for i in range(4): clump((x + .1 + i * .14, y + .15, .34), .1, 40, m, .08)
        else:
            for i in range(14): lathe(0, 0, [(.02, -.055), (.06, -.03), (.07, 0), (.05, .04), (.01, .05)], m, 12).location = (x + .08 + (i % 7) * .075, y + .12 + .12 * (i // 7), .33 + .03 * (i % 2))
    pot(2.75, -.65, .15, .26, 5, 2.6)
    for x in (-3, -1.2, 1.1, 3): tuft(x, -.9, random.randint(6, 14), random.uniform(.12, .22))
    gobo(-3.8, 4.2, 600)
    return 7.0, 3.9, [("awning", -2.7, 2.7, -.9, 2.36), ("roof", -3.2, 3.2, -.45, 3.38)]


def kura():
    X = 2.1; box(-X, X, 0, 4, .25, 3.6, "white", 0, .02); box(-X - .1, X + .1, -.1, 4, 0, .28, "stone", 0, .03)
    # namako: mörka plattor på snedden med vita fogar
    s = .3; box(-X, X, -.02, 0, .28, 1.42, "white", 0, 0)
    for i in range(-1, 9):
        for j in range(0, 5):
            for o in (0, 1):
                cx, cz = -X + (i + .5 * o) * s * 1.72, .42 + (j + .5 * o) * s * 1.72 * .62; r = .215
                p = [(cx - r, cz), (cx, cz - r * .62), (cx + r, cz), (cx, cz + r * .62)]
                if cx - r < -X or cx + r > X or cz - r * .62 < .3 or cz + r * .62 > 1.4: continue
                mesh([(a, -.035, b) for a, b in p] + [(a, -.02, b) for a, b in p], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], "ink")
    box(-X - .02, X + .02, -.08, .01, 1.42, 1.52, "white", 0, .02)
    # fönster med tjocka luckor
    box(-.4, .4, -.05, .02, 2.05, 2.8, "ink", 0, 0)
    for k in range(5): box(-.3 + k * .14, -.26 + k * .14, -.09, -.04, 2.05, 2.8, "metal", 0, 0)
    for a, b in ((-.92, -.44), (.44, .92)): box(a, b, -.16, -.02, 1.98, 2.87, "white", 0, .03); box(a + .07, b - .07, -.19, -.15, 2.07, 2.78, "plaster", 0, .02)
    box(-.5, .5, -.12, .02, 1.92, 2.02, "white", 0, .02); box(-.5, .5, -.3, .02, 2.86, 2.96, "tile", 0, .03)
    for k, z in enumerate((3.22, 3.34, 3.46)): box(-X - .04 - .05 * k, X + .04 + .05 * k, -.06 - .07 * k, .05, z, z + .12, "white", 0, .02)
    top = roof(-2.6, 2.6, -.75, 3.58, 1.9, 4.72, rafters=False)
    for x in (-2.2, -1.2, .4, 1.5, 2.2): tuft(x, -.18, random.randint(8, 20), random.uniform(.14, .3))
    lathe(1.55, -.45, [(.2, 0), (.27, .2), (.27, .42), (.21, .55), (.23, .58)], "clay")
    gobo(-3.4, 4.4, 700)
    return 5.9, 5.5, [("eave", -2.6, 2.6, -.8, 3.68), ("ridge", -2.55, 2.55, 1.9, top)]


def mur():
    X = 2.1; z = 0; box(-X + .03, X - .03, .06, .28, 0, 1.15, "dark", 0, 0)
    for r in range(4):
        x = -X + (0 if r % 2 else -.0); h = random.uniform(.26, .33)
        while x < X - .05:
            w = min(random.uniform(.32, .72), X - x); w = X - x if X - x - w < .2 else w
            box(x, x + w - .015, random.uniform(-.03, .0), .3, z, z + h - .012, "stone", .012, .05); x += w
        z += h
    roof(-X - .12, X + .12, -.22, z + .02, .12, z + .2, rows=2, rafters=False, ridge=False, cw=.24)
    x = -X - .1
    while x < X + .05: cyl((x + .2, .13, z + .25), .085, .41, "x", "tile"); x += .4
    for x in (-1.9, -1.2, -.4, .5, 1.3, 1.95): tuft(x, -.12, random.randint(8, 20), random.uniform(.12, .32))
    for _ in range(9): clump((random.uniform(-X, X), -.05, random.uniform(.05, .9)), random.uniform(.06, .13), 30, "leafD", .07)
    return 4.9, 2.0, [("top", -X - .1, X + .1, -.1, z + .25)]


def hack():
    X, Z = 1.55, 1.2
    for _ in range(150):
        clump((random.uniform(-X, X), random.uniform(-.1, .2), random.uniform(.22, Z - .16)), random.uniform(.17, .24), 90, random.choice(["leaf", "leafD", "leafD"]), .085)
    k = -X
    while k < X: clump((k, -.05, Z - .13), .17, 90, "leaf", .085, .7); k += .13
    for x in (-1.1, 0, 1.1): cyl((x, .1, .15), .05, .4, "z", "woodD")
    for x in (-1.5, -.9, .2, .9, 1.5): tuft(x, -.3, 14, .22)
    return 3.6, 1.7, [("top", -X, X, -.1, Z)]


def tunnor():
    def barrel(x, y, r, h):
        n = 16
        for k in range(n):
            a = 6.283 * k / n; b = 6.283 * (k + .94) / n; v = []
            for t in range(6):
                R = r * (1 + .1 * math.sin(math.pi * t / 5)); v += [(x + R * math.cos(q), y + R * math.sin(q), h * t / 5) for q in (a, b)]
            mesh(v, [(2 * t, 2 * t + 1, 2 * t + 3, 2 * t + 2) for t in range(5)], "woodV")
        for z in (.14, .5, .86): R = r * (1.02 + .1 * math.sin(math.pi * z)); lathe(x, y, [(R, h * z - .025), (R + .008, h * z), (R, h * z + .025)], "metal", 32)
        lathe(x, y, [(.02, h - .03), (r * .99, h - .03), (r * .99, h), (.02, h)], "woodL")
    def crate(x, y, z, w, h):
        box(x + .03, x + w - .03, y + .03, y + .5, z + .02, z + h - .02, "dark", 0, 0); n = 4
        for i in range(n): box(x, x + w, y, y + .03, z + h * i / n + .008, z + h * (i + 1) / n - .008, "woodL", .003)
        for q in (x - .005, x + w - .065): box(q, q + .07, y - .025, y + .01, z, z + h, "woodH")
        for i in range(4): box(x, x + w, y + i * .135, y + .125 + i * .135, z + h - .02, z + h + .012, "woodL", .002)
    crate(-1.25, -.1, 0, .8, .62); crate(-.42, 0, 0, .85, .62); crate(-.4, .02, .64, .8, .6); barrel(.95, .15, .36, .92)
    lathe(-1.05, -.45, [(.12, 0), (.15, .26), (.1, .3)], "metal"); pot(1.5, -.2, .15, .26, 4, 2.2)
    for x in (-1.3, -.5, .5, 1.3): tuft(x, -.35, 12, .2)
    return 3.6, 2.0, [("low", -1.25, -.42, -.05, .64), ("high", -.42, .42, .05, 1.26), ("barrel", .6, 1.3, 0, .93)]


def kaki():
    def limb(p, q, r0, r1, bend=.12, n=9):
        p, q = Vector(p), Vector(q); v, f = [], []; s = (q - p).cross(Vector((0, 1, 0))).normalized() * bend * random.choice((-1, 1))
        for i in range(n + 1):
            t = i / n; c = p.lerp(q, t) + s * math.sin(t * math.pi); r = r0 + (r1 - r0) * t
            for k in range(10): a = 6.283 * k / 10; v.append(c + Vector((math.cos(a) * r, math.sin(a) * r, 0)))
        for i in range(n):
            for k in range(10): u = (k + 1) % 10; f.append((i * 10 + k, i * 10 + u, i * 10 + 10 + u, i * 10 + 10 + k))
        mesh(v, f, "woodD", True)
    limb((0, 0, 0), (.12, 0, 1.75), .24, .16); limb((-.35, -.1, 0), (.0, 0, .5), .1, .12, .03); limb((.35, -.1, 0), (.02, 0, .45), .09, .12, .03)
    ends = [((.12, 0, 1.6), (-1.5, .1, 2.9)), ((.12, 0, 1.7), (1.55, .1, 2.8)), ((.1, 0, 1.7), (-.3, 0, 3.5)), ((.12, 0, 1.75), (.8, 0, 3.4)), ((-.6, 0, 2.2), (-1.9, 0, 2.35)), ((.7, 0, 2.2), (2.0, 0, 2.3))]
    for a, b in ends: limb(a, b, .11, .04)
    for lvl, n, w in ((2.35, 13, 2.25), (2.8, 15, 2.2), (3.2, 13, 1.85), (3.55, 10, 1.35)):
        for i in range(n):
            x = -w + 2 * w * (i + random.uniform(.1, .9)) / n
            for y in (.5, -.25): clump((x + random.uniform(-.1, .1), y + random.uniform(-.2, .2), lvl + random.uniform(-.16, .16) - .06 * x * x * .4), random.uniform(.3, .46), 150, "leafD" if y > 0 else random.choice(["leaf", "leaf", "leafD"]), .15, .72, fruit=random.choice((0, 0, 1, 2)) if y < 0 else 0)
    return 6.0, 4.6, [("top", -1.75, 1.75, -.3, 3.3)]


def bymur(h, wall="ochre", cap="tile"):
    """Bymurens ände sedd från gränden: lerputs på stensockel med ett litet tegeltak."""
    w = .33; box(-w, w, -.2, 3, .5, h - .25, wall, 0, .03); z = 0
    for r in range(2): a = random.uniform(-.1, .1); box(-w - .08, a - .01, -.28, 3, z, z + .25, "stone", .01, .04); box(a + .01, w + .08, -.28, 3, z, z + .25, "stone", .01, .04); z += .26
    for x in (-w - .02, w - .1): box(x, x + .12, -.26, -.1, .5, h - .2, "woodV")
    for z in (1.5, 2.6, 3.7):
        if z < h - .5: box(-w - .06, w + .06, -.28, -.14, z, z + .12, "woodH")
    for k in range(3): box(-w - .05 - .06 * k, w + .05 + .06 * k, -.3, 3, h - .3 + k * .07, h - .24 + k * .07, "woodL", 0, .01)
    for s_ in (-1, 1):                                    # takfall åt varsitt håll, gaveln mot oss
        for i in range(4):
            t = i / 4; x = s_ * (.12 + .5 * t); mesh([(x + dx * s_, y, h + .16 - .2 * t + dz) for y in (-.42, 3) for dx, dz in ((-.02, .05), (.15, -.015), (-.02, .0), (.15, -.06))], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], cap)
        cyl((s_ * .66, -.4, h - .02), .06, .1, "y", cap)
    cyl((0, 1.2, h + .2), .12, 3.3, "y", cap); cyl((0, -.47, h + .2), .15, .06, "y", cap)
    for _ in range(7): clump((random.uniform(-w, w), -.3, random.uniform(.1, 1.2)), random.uniform(.07, .14), 34, "leafD", .08)
    for x in (-.35, 0, .35): tuft(x, -.4, 14, .24)
    return 1.9, h + .6, [("top", -.6, .6, -.4, h + .2)]


def port(): return bymur(3.95)
def port_hog(): return bymur(5.1, "white", "tileT")


DAG = set(sommar.FRON)                      # kapitel 1: sommardag i stället för kvällsljus
SEEDS = {**sommar.FRON, "stenlykta": 30, "tehus": 21, "badhus": 22, "bondgard": 23, "staket": 24, "karra": 25, "vedtrave": 26, "tall": 27, "blombuske": 28, "blomhylla": 29, "port": 3, "port_hog": 4, "hus": 4, "hus_b": 9, "hus_tva": 11, "affar": 5, "kura": 6, "mur": 3, "hack": 8, "tunnor": 2, "kaki": 12}
for name in args[1:]:
    reset(SEEDS[name]); w, h, surf = globals()[name]()
    light(**(DAGSLJUS if name in DAG else {})); W, H = round(w * PX), round((h + .25) * PX); P = camera_persp(W, H, PX, h / 2 - .1)
    render(f"{OUT}/{name}")
    json.dump({"size": [W, H], "ground": P(0, -1, 0)[1], "surfaces": {n: [P(a, y, z)[0], P(b, y, z)[0], P(a, y, z)[1]] for n, a, b, y, z in surf}}, open(f"{OUT}/{name}.json", "w"))
    print("KLAR", name)
