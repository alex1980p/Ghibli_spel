"""Bygger byns föremål:  Blender -b --factory-startup -P blender/byn/bygg.py -- <utmapp> hus affar …
Skriver <namn>_color.png, <namn>_id.png och <namn>.json (gåbara ytor i pixlar). Se akvarell.py."""
import sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import lib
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
    # markis: randig duk med fickor i framkanten
    n = 15; w = 5.5 / n; y0, z0, y1, z1 = -.06, 2.66, -1.35, 2.2
    for i in range(n):
        v, f = [], []; x = -2.75 + i * w
        for r in range(7):
            t = r / 6
            for c in range(3): v.append((x + w * c / 2, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - .05 * math.sin(t * math.pi) + .01 * (c == 1)))
        for c in range(3): v.append((x + w * c / 2, y1 - .01, z1 - (.24 if c == 1 else .17)))
        for r in range(7):
            for c in range(2): a = r * 3 + c; f.append((a, a + 1, a + 4, a + 3))
        mesh(v, f, "cloth" if i % 2 else "cream", True)
    for x in (-2.72, 2.72): box(x - .02, x + .02, -1.33, -.05, 2.12, 2.15, "metal")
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


def bymur(h):
    """Bymurens ände sedd från gränden: lerputs på stensockel med ett litet tegeltak."""
    w = .33; box(-w, w, -.2, 3, .5, h - .25, "ochre", 0, .03); z = 0
    for r in range(2): a = random.uniform(-.1, .1); box(-w - .08, a - .01, -.28, 3, z, z + .25, "stone", .01, .04); box(a + .01, w + .08, -.28, 3, z, z + .25, "stone", .01, .04); z += .26
    for x in (-w - .02, w - .1): box(x, x + .12, -.26, -.1, .5, h - .2, "woodV")
    for z in (1.5, 2.6, 3.7):
        if z < h - .5: box(-w - .06, w + .06, -.28, -.14, z, z + .12, "woodH")
    for k in range(3): box(-w - .05 - .06 * k, w + .05 + .06 * k, -.3, 3, h - .3 + k * .07, h - .24 + k * .07, "woodL", 0, .01)
    for s_ in (-1, 1):                                    # takfall åt varsitt håll, gaveln mot oss
        for i in range(4):
            t = i / 4; x = s_ * (.12 + .5 * t); mesh([(x + dx * s_, y, h + .16 - .2 * t + dz) for y in (-.42, 3) for dx, dz in ((-.02, .05), (.15, -.015), (-.02, .0), (.15, -.06))], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], "tile")
        cyl((s_ * .66, -.4, h - .02), .06, .1, "y", "tile")
    cyl((0, 1.2, h + .2), .12, 3.3, "y", "tile"); cyl((0, -.47, h + .2), .15, .06, "y", "tile")
    for _ in range(7): clump((random.uniform(-w, w), -.3, random.uniform(.1, 1.2)), random.uniform(.07, .14), 34, "leafD", .08)
    for x in (-.35, 0, .35): tuft(x, -.4, 14, .24)
    return 1.9, h + .6, [("top", -.6, .6, -.4, h + .2)]


def port(): return bymur(3.95)
def port_hog(): return bymur(5.1)


SEEDS = {"port": 3, "port_hog": 4, "hus": 4, "hus_b": 9, "hus_tva": 11, "affar": 5, "kura": 6, "mur": 3, "hack": 8, "tunnor": 2, "kaki": 12}
for name in args[1:]:
    reset(SEEDS[name]); w, h, surf = globals()[name]()
    light(); W, H = round(w * PX), round((h + .25) * PX); P = camera_persp(W, H, PX, h / 2 - .1)
    render(f"{OUT}/{name}")
    json.dump({"size": [W, H], "ground": P(0, -1, 0)[1], "surfaces": {n: [P(a, y, z)[0], P(b, y, z)[0], P(a, y, z)[1]] for n, a, b, y, z in surf}}, open(f"{OUT}/{name}.json", "w"))
    print("KLAR", name)
