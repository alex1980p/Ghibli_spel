"""Kapitel 1:s hus, träd och föremål (sommardag). Byggs via bygg.py, samma mått och regler som byn."""
import math, random
from mathutils import Vector
from lib import *


def gren(ps, r0, r1, m="woodD", n=10):
    """Stam eller gren genom punkterna ps (x, y, z), smalnande från r0 till r1."""
    v, f = [], []; ps = [Vector(p) for p in ps]
    for i, p in enumerate(ps):
        d = (ps[min(i + 1, len(ps) - 1)] - ps[max(i - 1, 0)]).normalized(); a = d.cross(Vector((0, 1, 0))).normalized(); b = d.cross(a); r = r0 + (r1 - r0) * i / (len(ps) - 1)
        v += [p + (a * math.cos(6.283 * k / n) + b * math.sin(6.283 * k / n)) * r * (1 + .08 * math.sin(k * 3 + i)) for k in range(n)]
    for i in range(len(ps) - 1): f += [(i * n + k, i * n + (k + 1) % n, i * n + n + (k + 1) % n, i * n + n + k) for k in range(n)]
    return mesh(v, f, m, True)


def krona(klot, ljus="leafY", mitt="leaf", skugga="leafD", size=.13, tat=1.0):
    """Lövkrona av klot (x, z, rx, rz): ljus upptill till vänster, mörk nedtill till höger."""
    for x, z, rx, rz in klot:
        for _ in range(int(34 * rx * rz * tat) + 5):
            a, q = random.uniform(0, 6.283), random.random() ** .5; dx, dz = math.cos(a) * q, math.sin(a) * q; s = dz - .8 * dx + random.uniform(-.25, .25)
            clump((x + dx * rx, random.uniform(-.55, .5) - .35 * (1 - q), z + dz * rz), random.uniform(.17, .29), 100, ljus if s > .55 else mitt if s > -.3 else skugga, size)


def rotter(r):
    for a in (-2.7, -2.0, -1.2, -.5, .1, 3.2): gren([(math.cos(a) * r * .5, math.sin(a) * r * .4, .32), (math.cos(a) * r * 1.4, math.sin(a) * r, .1), (math.cos(a) * r * 2.5, math.sin(a) * r * 1.6, -.03)], r * .42, .03, "woodV", 8)


def trad():
    """Det stora trädet vid hållplatsen."""
    gren([(0, 0, 0), (-.05, 0, .7), (.03, 0, 1.4), (0, 0, 2.1), (.05, 0, 2.8), (0, 0, 3.6)], .42, .1, "woodV", 14); rotter(.36)
    for p, r in (([(0, 0, 1.3), (-.8, -.1, 2.1), (-1.7, -.2, 2.6), (-2.3, -.2, 2.9)], .17), ([(0, 0, 1.5), (.9, -.1, 2.1), (1.8, -.2, 2.5), (2.5, -.1, 2.7)], .16), ([(0, 0, 1.9), (-.4, 0, 2.9), (-.9, 0, 3.8), (-1.2, 0, 4.5)], .2), ([(0, 0, 1.9), (.4, 0, 2.9), (.7, 0, 3.7), (1.1, 0, 4.5)], .19), ([(.4, 0, 2.7), (1.2, -.1, 3.3), (2.0, -.1, 3.7)], .11), ([(-.4, 0, 2.8), (-1.2, -.1, 3.3), (-1.9, -.1, 3.7)], .11)): gren(p, r, .04, "woodV")
    krona([(-2.4, 2.4, .7, .35), (2.5, 2.35, .7, .35), (-1.2, 2.75, .75, .35), (1.2, 2.7, .75, .35), (0, 3.0, .8, .4), (-2.2, 2.9, .95, .55), (-1.7, 3.8, 1.0, .65), (-.8, 4.6, 1.0, .6), (.3, 5.0, .95, .5), (1.2, 4.4, 1.0, .65), (2.1, 3.6, .95, .6), (2.4, 2.75, .8, .45), (-.6, 3.5, .8, .45), (.9, 3.4, .8, .5), (0, 4.1, .9, .5), (-1.0, 4.1, .9, .5), (1.0, 4.1, .9, .5)], tat=1.3)
    for x in (-.8, -.3, .5, .9): tuft(x, -.7, 16, .26)
    return 7.6, 5.75, [("top", -2.3, 2.3, -.3, 3.02)]


def lonn():
    """Hög lönn med dubbel stam och gröngula blad i våningar."""
    gren([(-.1, 0, 0), (-.25, 0, .8), (-.5, 0, 1.7), (-.6, 0, 2.7), (-.9, 0, 4.2), (-1.0, 0, 5.2)], .24, .05, "stone", 12); gren([(.1, 0, 0), (.3, 0, .8), (.55, 0, 1.6), (.8, 0, 2.6), (1.0, 0, 3.8), (1.3, 0, 4.7)], .21, .05, "stone", 12); rotter(.26)
    for p in ([(-.5, 0, 1.7), (-1.3, -.1, 2.2), (-2.3, -.1, 2.5)], [(.55, 0, 1.7), (1.4, -.1, 2.1), (2.4, -.1, 2.4)], [(-.65, 0, 2.9), (-1.4, -.1, 3.4), (-2.1, -.1, 3.6)], [(.85, 0, 2.8), (1.6, -.1, 3.2), (2.3, -.1, 3.4)], [(-.5, 0, 2.4), (.1, -.1, 2.9), (.4, -.1, 3.2)]): gren(p, .09, .03, "stone")
    krona([(-2.1, 2.62, 1.05, .32), (2.1, 2.5, 1.05, .32), (-1.8, 3.6, .95, .36), (0, 3.1, 1.0, .34), (1.9, 3.5, .95, .34), (-1.3, 4.5, .95, .4), (.5, 4.1, .9, .36), (1.4, 4.7, .85, .38), (-.7, 5.35, .75, .34)], "leafY", "leafY", "leaf", .12, 1.9)
    for x in (-.6, .1, .6): tuft(x, -.6, 14, .24)
    return 7.4, 6.0, [("top", -2.3, 2.3, -.3, 3.02)]


def rodlonn():
    """Rödbladig lönn med vid, rund krona (här gömmer sig en vindklocka)."""
    gren([(0, 0, 0), (.1, 0, .6), (-.05, 0, 1.2), (.1, 0, 1.8), (.15, 0, 2.5), (.1, 0, 3.2)], .34, .08, "woodD", 14); rotter(.3)
    for p, r in (([(0, 0, 1.1), (-.9, -.1, 1.8), (-1.8, -.1, 2.3), (-2.5, -.1, 2.5)], .15), ([(.05, 0, 1.4), (.9, -.1, 2.0), (1.9, -.1, 2.4), (2.6, -.1, 2.5)], .15), ([(.1, 0, 1.7), (-.3, 0, 2.8), (-.9, 0, 3.9)], .16), ([(.1, 0, 1.7), (.7, 0, 2.7), (1.1, 0, 3.9)], .15)): gren(p, r, .04)
    krona([(-2.3, 2.6, .85, .45), (-1.7, 3.5, .95, .6), (-.7, 4.3, .95, .55), (.6, 4.45, .95, .5), (1.6, 3.7, .95, .6), (2.4, 2.7, .85, .45), (-.4, 3.2, .8, .5), (.8, 3.1, .8, .5), (0, 2.65, .8, .3), (-1.2, 2.75, .8, .35), (1.4, 2.8, .8, .35), (0, 3.8, .9, .5)], "leafO", "leafR", "leafR", .12, 1.4)
    for x in (-.7, .2, .7): tuft(x, -.6, 14, .24)
    return 7.4, 5.3, [("top", -2.3, 2.3, -.3, 3.02)]


def buske(kind):
    """Vägrensbuskar: en egen växtblandning per ställe."""
    if kind == "a":                                          # ormbunkar och högt gräs
        for x in (-.9, -.3, .4, 1.0):
            for k in range(11):
                a = random.gauss(0, .75); L = random.uniform(.6, .95); p = [(x + math.sin(a) * L * t, -.1 - .3 * t, .05 + L * (t * 1.25 - .55 * t * t) * math.cos(a * .7)) for t in (0, .25, .5, .75, 1)]; gren(p, .012, .004, "leafD", 5)
                for t in range(2, 10): q = t / 10; bx, bz = x + math.sin(a) * L * q, .05 + L * (q * 1.25 - .55 * q * q) * math.cos(a * .7); clump((bx, -.1 - .3 * q, bz), .09 * (1.15 - q), 9, "leaf", .13, .6)
        for _ in range(12): clump((random.uniform(-1.1, 1.1), .1, random.uniform(.1, .5)), .2, 70, "leafD", .11)
        top = .82
    elif kind == "b":                                        # rund buske med ljusa blad och vita blommor
        krona([(-.5, .5, .55, .36), (.45, .55, .6, .4), (0, .8, .5, .24)], size=.1, tat=1.8)
        for _ in range(24): lathe(0, 0, [(.001, 0), (.035, .01), (.012, .03)], "white", 8, "y").location = (random.uniform(-.9, .9), -.75, random.uniform(.2, .95))
        top = .92
    elif kind == "c":                                        # solrosor
        for x in (-1.0, -.62, -.25, .2, .55, 1.0):
            h = random.uniform(.78, 1.2); cyl((x, 0, h / 2), .018, h, "z", "leafD", 8)
            for k in range(5): clump((x + (-1) ** k * .1, -.05, h * (.2 + .15 * k)), .1, 14, "leaf", .2)
            for k in range(14): a = k * .4488; mesh([(x + math.cos(a + q) * r, -.12 - .02 * (k % 2), h + math.sin(a + q) * r) for q, r in ((-.24, .15), (0, .235), (.24, .15), (0, .05))], [(0, 1, 2, 3)], "yellow")
            cyl((x, -.15, h), .095, .03, "y", "woodD", 18)
        for _ in range(14): clump((random.uniform(-1.2, 1.2), .05, random.uniform(.08, .32)), .19, 70, "leafD", .12)
        top = .9
    else:                                                    # blå hortensior
        krona([(-.7, .42, .5, .32), (.1, .52, .6, .38), (.85, .4, .5, .3)], "leaf", "leaf", "leafD", .11, 1.7)
        for _ in range(17): clump((random.uniform(-1.1, 1.2), -.72, random.uniform(.25, .82)), .115, 70, random.choice(("hyd", "hyd", "hydV")), .055, .9)
        top = .84
    for x in (-1.2, -.6, 0, .6, 1.2): tuft(x, -.6, 15, .3)
    return 3.4, 1.7, [("top", -.85, .85, -.1, top)]


def buske_a(): return buske("a")
def buske_b(): return buske("b")
def buske_c(): return buske("c")
def buske_d(): return buske("d")


def wellpapp(x0, x1, y0, z0, y1, z1, m="tin", p=.12, th=.02):
    """Korrugerad plåt från framkant (y0, z0) till bakkant (y1, z1)."""
    n = int((x1 - x0) / p * 4); X = [x0 + (x1 - x0) * k / n for k in range(n + 1)]; w = lambda k: .022 * math.sin(k * math.pi / 2)
    v = [(x, y, z + w(k) + t) for t in (0, th) for y, z in ((y0, z0), (y1, z1)) for k, x in enumerate(X)]; q = n + 1
    mesh(v, [(k, k + 1, q + k + 1, q + k) for k in range(n)] + [(2 * q + k, 2 * q + k + 1, 3 * q + k + 1, 3 * q + k) for k in range(n)] + [(k, k + 1, 2 * q + k + 1, 2 * q + k) for k in range(n)], m)


def busskur():
    """Busskuren: öppen träkur med plåttak, bänk och en blekt affisch."""
    box(-2.55, 2.55, -1.25, 1.25, 0, .16, "stone", 0, .04); planks(-2.0, 2.0, .16, 2.75, 1.0, .19, "woodV"); box(-2.0, 2.0, 1.05, 1.1, 0, 2.8, "dark", 0, 0)
    for z in (.2, 1.18, 2.5): box(-2.0, 2.0, .93, 1.01, z, z + .11, "woodH")
    box(-.06, .06, .92, 1.0, .16, 2.7, "woodV")
    for s in (-1, 1):
        for k in range(8): y = -.85 + k * .23; box(s * 1.98 - .02, s * 1.98 + .02, y, y + .22, .16, 1.15, "woodV", 0, .005)
        box(s * 1.98 - .05, s * 1.98 + .05, -.95, 1.0, 1.13, 1.21, "woodH")
        box(s * 2.0 - .075, s * 2.0 + .075, -1.05, -.9, .28, 2.95, "woodV"); box(s * 2.0 - .14, s * 2.0 + .14, -1.12, -.83, .14, .3, "stone", 0, .03); box(s * 1.98 - .06, s * 1.98 + .06, .9, 1.02, .16, 2.75, "woodV")
        mesh([(s * 1.96, -1.0, 2.15), (s * 1.96, -1.0, 2.3), (s * 1.4, -1.0, 2.86), (s * 1.25, -1.0, 2.86)], [(0, 1, 2, 3)], "woodH")
    box(-2.35, 2.35, -1.06, -.92, 2.84, 3.0, "woodH")
    for k in range(9): x = -2.4 + k * .6; mesh([(x + dx, y, z + dz) for y, z in ((-1.55, 3.12), (1.3, 2.72)) for dz in (-.1, 0) for dx in (-.045, .045)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (0, 2, 6, 4), (1, 5, 7, 3)], "woodL")
    box(-2.55, 2.55, -1.56, -1.5, 3.06, 3.16, "woodH"); wellpapp(-2.62, 2.62, -1.65, 3.17, 1.4, 2.74)
    for z, y in ((.62, .3), (.62, .47), (.62, .64)): box(-1.25, 1.25, y, y + .15, z, z + .05, "woodL")          # bänk
    for z in (.82, 1.0): box(-1.1, 1.1, .82, .86, z, z + .14, "woodL")
    for x in (-1.1, 0, 1.1): box(x - .05, x + .05, .33, .42, .16, .62, "woodV"); box(x - .05, x + .05, .78, .86, .16, 1.2, "woodV")
    box(.42, 1.02, .95, .97, 1.5, 2.02, "cream"); box(.74, .96, .935, .95, 1.6, 1.94, "paper"); box(.48, .7, .935, .95, 1.58, 1.94, "cloth")        # affisch
    for z in (1.66, 1.74, 1.82): box(.76, .94, .925, .936, z, z + .012, "ink", 0, 0)
    box(-1.5, -1.0, .94, .97, 1.45, 2.0, "enamel"); box(-1.46, -1.04, .93, .945, 1.86, 1.96, "cloth", 0, 0)
    for k in range(5): box(-1.44, -1.06, .93, .945, 1.5 + k * .065, 1.512 + k * .065, "ink", 0, 0)
    for x in (-2.7, -2.3, -1.2, .6, 1.6, 2.4, 2.75): tuft(x, -1.35, random.randint(12, 22), random.uniform(.16, .3))
    clump((-2.6, -1.1, .1), .16, 60, "leaf", .1); clump((2.65, -1.1, .12), .18, 60, "leafD", .1)
    return 6.0, 3.6, [("top", -2.55, 2.55, -1.6, 3.2)]


def automat():
    """Varuautomat med upplyst fönster, burkar, flaskor och lite rost."""
    X = .54; box(-X, X, -.4, .35, .08, 1.86, "enamel", 0, .03); box(-X + .02, X - .02, -.36, .3, 0, .08, "ink")
    for x in (-X + .08, X - .08): cyl((x, -.36, .03), .035, .06, "z", "metal", 12)
    box(-X + .06, X - .06, -.415, -.395, .86, 1.78, "ink", 0, .02); box(-X + .09, X - .09, -.42, -.41, .89, 1.75, "cool", 0, 0)
    farg = ["clay", "rust", "shu", "yellow", "leafD", "indigo", "leafO", "cloth", "leafY", "hyd"]
    for r, z in enumerate((1.5, 1.2, .93)):
        box(-X + .08, X - .08, -.5, -.41, z - .035, z, "metal", 0, .006); box(-X + .09, X - .09, -.505, -.5, z - .034, z - .012, "white", 0, 0)
        for k in range(10):
            x = -.41 + k * .091; m = random.choice(farg); h = .15 if r != 1 else .2
            lathe(x, -.455, [(.026, 0), (.031, .01), (.031, h - .02), (.024, h)] if r != 1 else [(.028, 0), (.031, .02), (.031, .11), (.013, .16), (.013, .19)], m, 14).location.z = z + .001
            box(x - .018, x + .018, -.488, -.484, z + .04, z + .1, "white" if m not in ("cloth", "hyd") else "yellow", 0, 0)
            if r == 1: lathe(x, -.455, [(.015, .19), (.015, .205)], "white", 10).location.z = z
            box(x - .014, x + .014, -.51, -.504, z - .03, z - .016, "shu" if random.random() < .15 else "indigo", 0, 0)
    box(-X + .07, .06, -.42, -.395, .5, .8, "white", 0, .015); box(-X + .11, .02, -.425, -.42, .54, .76, "glass", 0, 0)            # reklamruta
    box(.14, .24, -.425, -.4, .6, .7, "ink"); box(.27, .37, -.425, -.4, .6, .7, "metal"); box(.4, .47, -.43, -.4, .5, .62, "metal"); cyl((.42, -.42, .74), .035, .03, "y", "ink", 16); box(.16, .33, -.425, -.4, .74, .78, "ink", 0, 0)
    box(-X + .1, .3, -.43, -.4, .22, .4, "metal", 0, .015); box(-X + .13, .27, -.436, -.43, .25, .37, "ink", 0, 0); box(.37, .46, -.425, -.4, .24, .34, "rust", 0, .02)
    for _ in range(15): x, z, s = random.choice((-.5, .5, random.uniform(-.5, .5))), random.choice((.12, .15, 1.83, random.uniform(.1, 1.8))), random.uniform(.012, .04); mesh([(x + s * math.cos(a) * random.uniform(.6, 1.2), -.4035, z + s * .8 * math.sin(a) * random.uniform(.6, 1.5)) for a in [k * .785 for k in range(8)]], [tuple(range(8))], "clay").pass_index = 1
    for x in (-.6, .6): tuft(x, -.45, 12, .16)
    return 1.9, 2.1, [("top", -.53, .53, -.4, 1.87)]


def tegel(x0, x1, y, z0, z1, m="brick", dx=.23, dz=.085, dj=.11):
    r = 0; z = z0
    while z < z1 - .02:
        x = x0 - (dx / 2 if r % 2 else 0)
        while x < x1: a, b = max(x, x0), min(x + dx - .008, x1); box(a, b, y, y + dj, z, min(z + dz - .007, z1), m, .002, .006) if b - a > .03 else None; x += dx
        z += dz; r += 1


def tegelstapel():
    """Travar av nybränt tegel, en låg och en hög, med en presenning över den höga."""
    tegel(-1.5, -.45, -.35, 0, .85); tegel(-.38, 1.0, -.25, 0, 1.68); box(-1.48, -.47, -.3, .5, 0, .84, "brick", 0, 0); box(-.36, .98, -.2, .6, 0, 1.67, "brick", 0, 0)
    for x in (-1.3, -.7, -.1, .7): box(x - .08, x + .08, -.42, .3, -.02, .06, "woodL")
    n = 14; v = [(-.44 + 1.5 * c / n, y, z - (.05 + .05 * math.sin(c * 1.9) if r == 2 else 0)) for r, (y, z) in enumerate(((.6, 1.72), (-.34, 1.72), (-.39, 1.38))) for c in range(n + 1)]; q = n + 1
    mesh(v, [(r * q + c, r * q + c + 1, r * q + q + c + 1, r * q + q + c) for r in range(2) for c in range(n)], "cloth", True)
    cyl((.3, -.41, 1.5), .012, 1.5, "x", "cream", 6)
    for x, z, a in ((1.2, .05, .3), (1.42, .05, -.5), (1.3, .14, .1)): o = box(-.115, .115, -.055, .055, -.04, .04, "brick"); o.location = (x, -.4, z); o.rotation_euler = (0, 0, a)
    for x in (-1.6, -.4, .9, 1.5): tuft(x, -.5, 14, .22)
    return 3.7, 2.1, [("low", -1.5, -.46, -.3, .87), ("high", -.44, 1.05, -.3, 1.74)]


def tegelugn():
    """Tegelbrukets ugn: välvda eldstäder under ett långt plåttak och en hög skorsten."""
    X = 3.1; tegel(-X, X, 0, 0, 2.35); box(-X, X, .1, 3, 0, 2.4, "dark", 0, 0)
    for i in range(5): x = -X + i * 2 * X / 4; box(x - .16, x + .16, -.16, .05, 0, 2.42, "brick", 0, .02)          # strävpelare
    for i, cx in enumerate((-2.32, -.78, .78, 2.32)):
        w, h = .46, .75; v = [(cx - w, -.03, 0), (cx - w, -.03, h)] + [(cx - w * math.cos(math.pi * k / 12), -.03, h + w * math.sin(math.pi * k / 12)) for k in range(1, 12)] + [(cx + w, -.03, h), (cx + w, -.03, 0)]; mesh(v, [tuple(range(len(v)))], "ink")
        for k in range(11): a = math.pi * (k + .5) / 11; o = box(-.05, .05, -.08, .04, -.1, .1, "clay", 0, .01); o.location = (cx - math.cos(a) * (w + .09), 0, h + math.sin(a) * (w + .09)); o.rotation_euler = (0, a - math.pi / 2, 0)
        if i == 1: tegel(cx - w, cx + w, -.06, 0, .85, "clay")                       # igenmurad
        elif i == 2:                                                         # glöd
            for _ in range(16): lathe(0, 0, [(.01, -.05), (.06, 0), (.01, .05)], random.choice(("lit", "fruit", "ink")), 8).location = (cx + random.uniform(-.34, .34), -.08, random.uniform(.03, .16))
            for q in range(4): cyl((cx - .25 + q * .16, -.1, .1), .05, .4, "y", "woodL", 10)
        elif i == 0:
            for q in range(3): box(cx - .3 + q * .02, cx + .3 - q * .05, -.12, -.05, q * .1, q * .1 + .09, "brick")
    for i in range(5): x = -3.3 + i * 6.6 / 4; box(x - .07, x + .07, -1.12, -.98, 0, 2.82, "woodV"); box(x - .14, x + .14, -1.2, -.9, 0, .12, "stone", 0, .03)
    box(-3.45, 3.45, -1.13, -.97, 2.76, 2.92, "woodH")
    for i in range(12): x = -3.5 + i * 7 / 11; mesh([(x + dx, y, z + dz) for y, z in ((-1.5, 2.98), (1.6, 3.9)) for dz in (-.09, 0) for dx in (-.04, .04)], [(0, 1, 3, 2), (0, 4, 5, 1), (0, 2, 6, 4), (1, 5, 7, 3)], "woodL")
    wellpapp(-3.7, 3.7, -1.58, 3.0, 1.7, 3.98, "tin", .15); box(-3.6, 3.6, 1.6, 1.75, 3.94, 4.06, "metal")
    for _ in range(4): x, t = random.uniform(-3.4, 2.6), random.uniform(.05, .7); w = random.uniform(.3, .8); mesh([(x + dx * w, -1.58 + 3.28 * tt, 3.045 + .98 * tt) for tt in (t, t + .22) for dx in (0, 1)], [(0, 1, 3, 2)], "clay").pass_index = 1
    cx = 1.9; n = 34                                                 # skorsten i tegelskift
    for r in range(82):
        z = r * .1; ra = .6 - .0032 * r + (.06 if r in (75, 76, 80, 81) else 0)
        lathe(cx, 2.6, [(ra - .02, z), (ra, z + .008), (ra, z + .088), (ra - .02, z + .096)], "brick" if r % 7 else "clay", 28)
    for z in (4.6, 6.2): lathe(cx, 2.6, [(.53, z), (.53, z + .06)], "metal", 28)
    for x in (-3.5, -1.6, 0, 1.6, 3.5): tuft(x, -1.3, 16, .26)
    lathe(-2.9, -1.35, [(.2, 0), (.24, .3), (.22, .3)], "tinF", 18); o = box(-.02, .02, -.02, .02, 0, 1.3, "woodL", 0, .005); o.location = (-1.75, -.95, .65); o.rotation_euler = (0, .12, 0); box(-1.8, -1.55, -1.02, -.98, .02, .28, "metal")
    return 8.2, 8.35, [("eave", -3.7, 3.7, -1.6, 3.05), ("ridge", -3.6, 3.6, 1.65, 4.06)]


def flakbil():
    """Liten vit flakbil med grönsakslådor, parkerad på grusrenen."""
    def hjul(x):
        lathe(0, 0, [(.02, -.09), (.24, -.09), (.27, -.05), (.27, .05), (.24, .09), (.02, .09)], "ink", 26, "y").location = (x, -.62, .27); cyl((x, -.72, .27), .15, .03, "y", "enamel", 22); cyl((x, -.74, .27), .05, .03, "y", "metal", 14)
    box(-1.65, 1.6, -.6, .7, .3, .42, "ink", 0, .02); hjul(-1.0); hjul(1.05)
    box(-1.7, .55, -.7, .75, .5, .6, "enamel", 0, .015); box(-1.7, .5, -.72, -.68, .56, .86, "enamel", 0, .012); box(-1.72, -1.67, -.7, .75, .56, .86, "enamel")
    for x in (-1.15, -.6, -.05): box(x - .015, x + .015, -.735, -.72, .58, .84, "metal", 0, 0)
    v = [(.6, .42), (1.72, .42), (1.76, .8), (1.68, 1.05), (1.45, 1.68), (1.35, 1.76), (.68, 1.76), (.6, 1.68)]; k = len(v)                    # hytt
    mesh([(x, y, z) for y in (-.7, .7) for x, z in v], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)], "enamel")
    mesh([(x, -.715, z) for x, z in ((.74, 1.12), (1.52, 1.12), (1.35, 1.62), (.74, 1.62))], [(0, 1, 2, 3)], "glass"); box(1.18, 1.21, -.725, -.71, 1.1, 1.62, "enamel", 0, 0)
    for a, b in (((.66, .5), (.68, 1.7)), ((1.56, .5), (1.58, 1.08))): box(a[0], b[0], -.712, -.7, a[1], b[1], "metal", 0, 0)
    box(.8, .94, -.73, -.7, .98, 1.01, "ink"); box(1.68, 1.78, -.6, .6, .42, .54, "ink"); box(1.7, 1.77, -.68, -.5, .66, .8, "lit"); box(-1.74, -1.7, -.68, -.58, .62, .78, "shu"); box(1.5, 1.62, -.84, -.74, 1.1, 1.26, "ink")
    mesh([(1.05 + .27 * math.cos(a) * r, -.712, .3 + .3 * math.sin(a) * r) for r in (1.0, 1.2) for a in [math.pi * i / 10 for i in range(11)]], [(i, i + 1, 12 + i, 11 + i) for i in range(10)], "metal")
    for x, m in ((-1.35, "leaf"), (-.75, "fruit"), (-.15, "leafY")):
        for z in (.62, .72): box(x - .26, x + .26, -.5, -.47, z, z + .08, "woodL")
        for _ in range(14): lathe(0, 0, [(.01, -.06), (.07, 0), (.01, .06)], m, 10).location = (x + random.uniform(-.2, .2), random.uniform(-.4, -.1), .86 + random.uniform(-.02, .06))
    for x in (-1.6, -.4, .3, 1.7): tuft(x, -.75, 13, .2)
    return 4.0, 2.1, [("flak", -1.7, .5, -.6, .9), ("hytt", .64, 1.4, -.6, 1.77)]


def brunn():
    """Gammal brunn med litet tak, vinda och hink."""
    r = 0
    for z in (0, .2, .4, .6):
        for k in range(12): a = 6.283 * (k + .5 * (r % 2)) / 12; o = box(-.17, .17, -.09, .09, 0, .19, "stone", .008, .035); o.location = (math.cos(a) * .62, math.sin(a) * .5, z + .095); o.rotation_euler = (0, 0, a + math.pi / 2)
        r += 1
    lathe(0, 0, [(.5, .7), (.5, .72)], "ink", 20)
    for s in (-1, 1): box(s * .66 - .06, s * .66 + .06, -.08, .06, 0, 1.75, "woodV")
    cyl((0, 0, 1.38), .06, 1.5, "x", "woodL", 12); cyl((0, 0, 1.38), .1, .5, "x", "straw", 14); cyl((.05, -.1, 1.12), .012, .5, "z", "straw", 6); lathe(.05, -.1, [(.1, 0), (.13, .22), (.12, .22)], "woodL", 18).location.z = .7
    box(.78, .82, -.06, .2, 1.36, 1.4, "metal"); roof(-1.15, 1.15, -.62, 1.78, .1, 2.16, "tileB", rafters=False)
    roof_y = 2.2
    for x in (-.9, -.5, .3, .9): tuft(x, -.7, 14, .24)
    clump((.8, -.5, .12), .18, 60, "leaf", .1); lathe(-1.0, -.4, [(.12, 0), (.16, .26), (.15, .26)], "tinF", 18)
    return 2.9, 2.75, [("top", -1.1, 1.1, -.2, 2.12)]


def stockar():
    """Upplag av timmerstockar i två nivåer."""
    def rad(x0, n, z, y=-.3):
        for k in range(n):
            r = .165 + random.uniform(-.012, .008); x = x0 + k * .34; cyl((x, y + .5, z), r, 1.3, "y", "woodD", 20); cyl((x, y - .155, z), r * .93, .02, "y", "woodL", 20)
            for i, (q, m) in enumerate(((.66, "woodH"), (.58, "woodL"), (.34, "woodH"), (.26, "woodL"))): cyl((x, y - .168 - .004 * i, z), r * q, .004, "y", m, 20)      # årsringar
    for i, n in enumerate((8, 7, 6)): rad(-1.3 + i * .17, n, .17 + i * .295)
    for i, n in enumerate((3, 2)): rad(.06 + i * .17, n, 1.055 + i * .295)
    for x in (-1.55, 1.35): box(x - .05, x + .05, -.5, -.4, 0, 1.05, "woodV")
    for x in (-1.5, -.3, .8, 1.5): tuft(x, -.6, 15, .24)
    return 3.6, 1.9, [("low", -1.2, -.12, -.3, .95), ("high", -.1, .9, -.3, 1.53)]


def vagstand():
    """Obemannat vägstånd med grönsaker, burk för mynten och ett litet plåttak."""
    for x in (-1.25, 1.25): box(x - .05, x + .05, -.6, -.5, 0, 2.2, "woodV"); box(x - .05, x + .05, .5, .6, 0, 2.55, "woodV")
    planks(-1.25, 1.25, 0, 2.3, .56, .2, "woodD"); box(-1.4, 1.4, -.62, -.5, 2.12, 2.22, "woodH"); wellpapp(-1.55, 1.55, -.95, 2.22, .8, 2.66, "tinF", .13)
    for z, y in ((.55, -.55), (.95, -.1), (1.35, .25)):
        box(-1.2, 1.2, y, y + .4, z, z + .04, "woodL"); box(-1.22, 1.22, y - .02, y + .01, z - .06, z + .07, "woodH"); x = -1.02
        while x < 1.1:
            m = random.choice(("fruit", "shu", "leafY", "hydV", "yellow", "leaf")); box(x - .15, x + .15, y + .02, y + .3, z + .04, z + .12, "straw", 0, .01)
            for _ in range(8): lathe(0, 0, [(.005, -.05), (.05, 0), (.005, .05)], m, 10).location = (x + random.uniform(-.1, .1), y + random.uniform(.02, .2), z + .15 + random.uniform(-.01, .04))
            x += .36
    box(-1.1, -.55, -.63, -.6, 1.75, 2.05, "cream"); box(-1.04, -.62, -.64, -.63, 1.8, 1.86, "shu", 0, 0); box(-1.04, -.7, -.64, -.63, 1.92, 1.97, "ink", 0, 0)
    lathe(1.0, -.5, [(.06, 0), (.07, .16), (.05, .18)], "glaze", 14).location.z = .6
    noren(-1.2, 1.2, 2.1, "cloth", 8, .22, -.66)
    lathe(1.45, -.6, [(.14, 0), (.18, .3), (.17, .3)], "tinF", 18)
    for k in range(6): clump((1.45 + random.uniform(-.12, .12), -.6, .42 + random.uniform(0, .22)), .1, 34, random.choice(("leaf", "yellow", "leaf")), .08)
    for x in (-1.4, -.4, .6, 1.2): tuft(x, -.75, 14, .2)
    return 3.6, 2.95, [("top", -1.5, 1.5, -.9, 2.27)]


def klippa():
    """Helig sten med halmrep och vita pappersremsor."""
    n, m = 22, 9; v = []
    for j in range(m + 1):
        t = j / m; rr = math.cos(t * 1.5) ** .55
        for k in range(n): a = 6.283 * k / n; q = 1 + .09 * math.sin(a * 3 + j) + .06 * math.sin(a * 5 - j * 1.7); v.append((1.08 * rr * q * math.cos(a), .7 * rr * q * math.sin(a), 1.5 * t))
    mesh(v, [(j * n + k, j * n + (k + 1) % n, j * n + n + (k + 1) % n, j * n + n + k) for j in range(m) for k in range(n)] + [tuple(m * n + k for k in range(n))], "stone")
    p = [(1.1 * math.cos(a), .74 * math.sin(a), .92 + .05 * math.cos(2 * a)) for a in [-math.pi * k / 24 for k in range(25)]]; gren(p, .055, .055, "straw", 10)
    for k in range(3, 23, 3): x, y, z = p[k]; o = box(-.012, .012, -.02, .02, -.13, 0, "straw"); o.location = (x, y - .06, z - .1)
    for k in (5, 10, 14, 19): x, y, z = p[k]; mesh([(x + dx, y - .1, z + dz) for dx, dz in ((0, -.03), (.09, -.03), (.09, -.14), (.03, -.14), (.03, -.17), (.13, -.17), (.13, -.3), (.05, -.3), (.05, -.16), (0, -.14))], [(0, 1, 2, 3, 9), (4, 5, 6, 7, 8)], "white")
    for _ in range(14): a = random.uniform(-3, 0); clump((1.0 * math.cos(a), .68 * math.sin(a) - .05, random.uniform(.05, .6)), .09, 40, "leafD", .06, .6)
    for x in (-1.1, -.5, .4, 1.1): tuft(x, -.8, 15, .26)
    return 2.9, 1.8, [("top", -.75, .75, -.2, 1.46)]


def torii():
    """Röd torii vid vägen till helgedomen."""
    for s in (-1, 1): gren([(s * 1.42, 0, 0), (s * 1.36, 0, 1.5), (s * 1.3, 0, 2.8)], .15, .125, "shu", 18); lathe(s * 1.42, 0, [(.21, 0), (.2, .28), (.17, .32)], "ink", 20)
    box(-1.62, 1.62, -.08, .08, 2.12, 2.32, "shu", 0, .015); box(-.13, .13, -.12, .06, 2.3, 2.8, "woodH"); box(-.09, .09, -.135, -.12, 2.38, 2.72, "ink", 0, 0)
    n = 20
    for z, th, d, m in ((2.76, .16, .11, "shu"), (2.92, .13, .16, "ink")):
        L = 1.95 if m == "ink" else 1.85; v = [(-L + 2 * L * k / n, y, z + dz + .16 * abs(2 * k / n - 1) ** 2.6) for y in (-d, d) for dz in (0, th) for k in range(n + 1)]; q = n + 1
        mesh(v, [(k, k + 1, q + k + 1, q + k) for k in range(n)] + [(q + k, q + k + 1, 3 * q + k + 1, 3 * q + k) for k in range(n)] + [(k, 2 * q + k, 2 * q + k + 1, k + 1) for k in range(n)] + [(0, q, 3 * q, 2 * q), (n, 2 * q + n, 3 * q + n, q + n)], m)
    p = [(-1.2 + 2.4 * k / 16, -.12, 2.08 - .3 * math.sin(math.pi * k / 16)) for k in range(17)]; gren(p, .035, .035, "straw", 8)
    for k in (4, 8, 12): x, y, z = p[k]; mesh([(x + dx, y - .04, z + dz) for dx, dz in ((0, -.03), (.08, -.03), (.08, -.13), (.03, -.13), (.03, -.15), (.12, -.15), (.12, -.27), (.05, -.27), (.05, -.15), (0, -.13))], [(0, 1, 2, 3, 9), (4, 5, 6, 7, 8)], "white")
    for x in (-1.6, -1.2, 1.2, 1.6): tuft(x, -.35, 15, .24)
    return 4.3, 3.4, [("top", -1.75, 1.75, -.1, 3.07)]


def helgedom():
    """Liten helgedom på stensockel, med trappa, lyktor och offerlåda."""
    for i, (w, h) in enumerate(((1.5, .28), (1.32, .28))): z = i * .28; [box(-w + k * 2 * w / 6 + .01, -w + (k + 1) * 2 * w / 6 - .01, -1.0 + i * .2, .9, z, z + h, "stone", .006, .04) for k in range(6)]
    for k in range(3): box(-.45, .45, -1.45 + k * .2, -.7, k * .19, k * .19 + .19, "stone", 0, .02)
    F = .56; box(-1.1, 1.1, -.6, .8, F, F + .1, "woodL"); box(-.8, .8, -.1, .7, F + .1, 1.95, "dark", 0, 0); planks(-.8, .8, F + .1, 1.9, -.12, .16, "woodV")
    for x in (-.8, .8): box(x - .06, x + .06, -.2, -.08, F + .1, 1.95, "shu"); box(x * 1.25 - .05, x * 1.25 + .05, -.6, -.5, F + .1, 1.92, "shu")
    for a, b in ((-.42, 0), (0, .42)): lattice(a + .03, b - .03, F + .22, 1.68, "paper", -.13)
    box(-1.1, 1.1, -.62, -.48, 1.84, 1.95, "shu"); top = roof(-1.5, 1.5, -.95, 1.98, .35, 2.72, "tileT", rafters=False)
    for s in (-1, 1): mesh([(s * .1, .35, top - .1), (s * .2, .35, top - .1), (s * .52, .35, top + .42), (s * .42, .35, top + .42)], [(0, 1, 2, 3)], "woodL")
    p = [(-1.0 + 2 * k / 12, -.68, 1.8 - .16 * math.sin(math.pi * k / 12)) for k in range(13)]; gren(p, .05, .05, "straw", 10)
    lathe(0, -.72, [(.02, .16), (.09, .13), (.1, .05), (.06, 0)], "yellow", 16).location.z = 1.42; cyl((0, -.74, 1.05), .03, .7, "z", "shu", 10)
    box(-.34, .34, -.68, -.48, F + .1, F + .4, "woodH"); [box(-.3 + k * .12, -.24 + k * .12, -.69, -.5, F + .39, F + .42, "woodL", 0, 0) for k in range(6)]
    for s in (-1, 1):                                              # rävar med röda haklappar
        x = s * 1.2; box(x - .16, x + .16, -.95, -.65, .28, .5, "stone"); lathe(x, -.8, [(.12, 0), (.13, .12), (.08, .3), (.05, .34)], "white", 16).location.z = .5; lathe(x, -.84, [(.02, 0), (.075, .05), (.07, .12), (.02, .16)], "white", 14).location.z = .8
        for q in (-.045, .045): mesh([(x + q - .025, -.85, .93), (x + q + .025, -.85, .93), (x + q, -.85, 1.04)], [(0, 1, 2)], "white")
        box(x - .07, x + .07, -.95, -.92, .68, .82, "shu", 0, .01)
    for x in (-1.6, -.8, .8, 1.6): tuft(x, -1.2, 15, .24)
    return 3.7, 3.6, [("eave", -1.5, 1.5, -1.0, 2.08), ("ridge", -1.45, 1.45, .35, top)]


# ------------------------------------------------------------------- kapitel 1 (sommardag)
def fonster(x0, x1, z0, z1, nx=4, nz=3, y=0):
    """Vitmålat skolfönster med gardin och en och annan teckning på rutan."""
    box(x0, x1, y - .03, y - .02, z0, z1, "glass", 0, 0); q = (x1 - x0) * .2
    for a, b in ((x0, x0 + q), (x1 - q, x1)): box(a, b, y - .04, y - .03, z0, z1, "cream", 0, 0)
    for x in (x0 - .05, x1 - .02): box(x, x + .07, y - .1, y - .02, z0 - .05, z1 + .05, "white")
    for z in (z0 - .06, z1): box(x0 - .1, x1 + .1, y - .13, y - .02, z, z + .07, "white")
    for k in range(1, nx): x = x0 + (x1 - x0) * k / nx; h = .028 if k * 2 == nx else .014; box(x - h, x + h, y - .08, y - .035, z0, z1, "white", 0, 0)
    for k in range(1, nz): z = z0 + (z1 - z0) * k / nz; box(x0, x1, y - .075, y - .035, z - .014, z + .014, "white", 0, 0)
    for k in range(nx):
        if random.random() < .45: x = x0 + (x1 - x0) * (k + .5) / nx; box(x - .09, x + .09, y - .05, y - .042, z0 + .1, z0 + .32, random.choice(("yellow", "rust", "cloth", "white")), .01, 0)


def skola():
    """Byskolan: liggande brädpanel, vita fönster, förstukvist med klocka och klocktorn."""
    F, X = .42, 4.1; box(-X, X, .05, 4, 0, 3.2, "dark", 0, 0); n = 13
    for i in range(12): x = -X + i * 2 * X / 12; box(x + .01, x + 2 * X / 12 - .01, -.1, .3, 0, F - .04, "stone", 0, .03)
    z = F
    while z < 3.1:                                          # fjällpanel
        x = -X
        while x < X - .05: w = min(random.uniform(1.6, 2.8), X - x); mesh([(x + dx * (w - .008), yy, zz) for yy, zz in ((-.05, z), (-.01, z + .19), (.05, z), (.05, z + .19)) for dx in (0, 1)], [(0, 1, 3, 2), (0, 4, 5, 1)], "board"); x += w
        z += .175
    for x in (-X, -1.3, 1.3, X): box(x - .08, x + .08, -.09, .06, F - .02, 3.1, "woodV")
    box(-X - .05, X + .05, -.11, 0, F - .06, F + .06, "woodH")
    for a, b in ((-3.75, -2.75), (-2.5, -1.5), (1.5, 2.5), (2.75, 3.75)): fonster(a, b, 1.25, 2.55, y=-.045)
    top = roof(-4.6, 4.6, -.85, 3.05, 1.9, 4.6, "tileB")
    # förstukvist
    PX_, PY = 1.25, -1.5; box(-1.15, 1.15, -.02, .04, F, 2.9, "dark", 0, 0)
    for i, (a, b) in enumerate(((-.95, .02), (-.02, .95))):
        y = -.06 * (i + 1) - .05; box(a, b, y + .02, y + .03, F + .75, 2.35, "glass", 0, 0); box(a, b, y, y + .045, F + .03, F + .75, "woodL")
        for x in (a, b - .08): box(x, x + .08, y - .012, y + .05, F, 2.4, "white")
        for q in (F + .72, 1.75, 2.33): box(a, b, y - .01, y + .05, q, q + .06, "white")
        x = (a + b) / 2; box(x - .015, x + .015, y, y + .04, F + .78, 2.33, "white", 0, 0)
    box(-1.2, 1.2, -.12, 0, 2.4, 2.52, "woodH")
    for k in range(3): box(-1.45 + .0 * k, 1.45, PY - .5 + k * .28, 0, k * .14, k * .14 + .14, "stone", 0, .02)
    for x in (-PX_, PX_): box(x - .08, x + .08, PY - .08, PY + .08, F, 2.85, "woodV"); box(x - .15, x + .15, PY - .15, PY + .15, F - .02, F + .14, "stone", 0, .03)
    for s in (-1, 1): mesh([(s * (PX_ - .06), PY - .04, 2.3), (s * (PX_ - .06), PY - .04, 2.42), (s * (PX_ - .5), PY - .04, 2.78), (s * (PX_ - .62), PY - .04, 2.78)], [(0, 1, 2, 3)], "woodH")
    box(-1.5, 1.5, PY - .08, PY + .08, 2.76, 2.92, "woodH"); A = 4.12; EX = 1.75; E = 2.86       # gavel
    z = 2.92
    while z < A - .2: w = EX * (A - z) / (A - E) - .22; box(-w, w, PY - .02, PY + .03, z, z + .15, "white", 0, .01); z += .16
    for s in (-1, 1):
        for r in range(8):
            t0, t1 = r / 8, (r + 1.25) / 8; P0, P1 = (s * EX * t0, A - (A - E) * t0), (s * EX * t1, A - (A - E) * t1)
            for k in range(9): y = PY - .32 + k * .3; mesh([(x, yy, zz + dz) for dz in (.03, .09) for yy in (y, y + .285) for x, zz in (P0, P1)], BOXF, "tileB")
        mesh([(s * a, yy, b) for yy in (PY - .3, PY - .22) for a, b in ((0, A + .02), (EX + .14, E - .08), (EX + .14, E - .26), (0, A - .18))], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (3, 2, 6, 7), (1, 5, 6, 2)], "white")
    cyl((0, PY + 1.0, A + .1), .1, 2.7, "y", "tileB", 14)
    cyl((0, PY - .06, 3.36), .33, .1, "y", "woodD", 36); cyl((0, PY - .12, 3.36), .28, .05, "y", "cream", 36)
    for k in range(12): a = k * math.pi / 6; o = box(-.008, .008, -.01, .01, -.025, .025, "ink", 0, 0); o.location = (math.sin(a) * .235, PY - .15, 3.36 + math.cos(a) * .235); o.rotation_euler = (0, a, 0)
    for a, l, w in ((2.45, .13, .014), (4.75, .2, .009)): o = box(-w, w, -.008, .008, -l / 2, l / 2, "ink", 0, 0); o.location = (math.sin(a) * l / 2, PY - .16, 3.36 + math.cos(a) * l / 2); o.rotation_euler = (0, a, 0)
    # klocktorn
    ty, tz = 1.9, 4.5; box(-.62, .62, ty - .62, ty + .62, tz, tz + .35, "board", 0, .01); box(-.5, .5, ty + .3, ty + .5, tz, tz + 1.3, "dark", 0, 0)
    for x in (-.54, .54): box(x - .07, x + .07, ty - .6, ty - .46, tz + .3, tz + 1.4, "white")
    box(-.68, .68, ty - .68, ty + .6, tz + .33, tz + .42, "white"); box(-.68, .68, ty - .66, ty + .6, tz + 1.32, tz + 1.5, "white")
    lathe(0, ty - .2, [(.24, .55), (.21, .62), (.17, .85), (.1, .98), (.02, 1.02)], "rust", 24).location.z = tz; box(-.02, .02, ty - .22, ty - .18, tz + 1.0, tz + 1.34, "ink", 0, 0)
    for r in range(4):
        a0, a1 = .95 * (1 - r / 4.3), .95 * (1 - (r + 1.15) / 4.3); z0, z1 = tz + 1.42 + r * .17, tz + 1.42 + (r + 1.15) * .17
        mesh([(sx * a, ty - .1 + sy * a, z) for a, z in ((a0, z0 - .05), (a0, z0), (a1, z1)) for sy in (-1, 1) for sx in (-1, 1)], [(0, 1, 5, 4), (4, 5, 9, 8), (0, 2, 3, 1), (2, 3, 7, 6), (6, 7, 11, 10), (1, 3, 7, 5), (5, 7, 11, 9), (2, 0, 4, 6), (6, 4, 8, 10)], "tileB")
    lathe(0, ty - .1, [(.07, 0), (.09, .1), (.03, .22), (.01, .4)], "metal", 12).location.z = tz + 2.05
    # blomkrukor med blomman för dagen, ett per barn
    for x in [-3.8 + .42 * i for i in range(5)] + [1.95 + .42 * i for i in range(5)]:
        y = -.55; lathe(x, y, [(.1, 0), (.14, .22), (.15, .22), (.15, .26)], random.choice(("cloth", "hyd", "clay")), 18)
        for s in (-1, 1): cyl((x + s * .08, y, .62), .008, .78, "z", "bamboo", 6)
        for q in (.35, .52, .7, .86): clump((x + random.uniform(-.03, .03), y, q), .115, 34, random.choice(("leaf", "leafD")), .075)
        for _ in range(3): lathe(0, 0, [(.001, -.012), (.03, -.02), (.05, 0), (.001, .02)], random.choice(("hyd", "hydV", "hyd")), 12, "y").location = (x + random.uniform(-.1, .1), y - .13, random.uniform(.35, .9))
    for x in (-4.3, -1.75, -1.6, 1.65, 4.2): tuft(x, -.8, random.randint(10, 18), random.uniform(.16, .28))
    return 9.8, 6.75, [("eave", -4.6, 4.6, -.9, 3.15), ("gable", -.5, .5, PY, A + .2), ("ridge", -4.5, 4.5, 1.9, top)]


def gungor():
    """Gungställning med två gungor."""
    for x in (-1.75, 1.75):
        for s in (-1, 1): mesh([(x + dx, s * (.75 - .7 * t) + dy, 2.5 * t) for t in (0, 1) for dy in (-.045, .045) for dx in (-.045, .045)], BOXF, "cloth")
        box(x - .03, x + .03, -.42, .42, 1.05, 1.11, "cloth")
    cyl((0, 0, 2.52), .06, 3.8, "x", "cloth", 16)
    for x, a in ((-.8, 0), (.75, .06)):
        for s in (-.22, .22): cyl((x + s, -.0, 1.5), .014, 2.0, "z", "metal", 8)
        box(x - .28, x + .28, -.12, .12, .47, .52, "rust", .01, .01)
        for s in (-.22, .22): cyl((x + s, 0, 2.52), .075, .05, "x", "metal", 14)
    for x in (-1.75, 1.75, -1.6, 1.6, .1): tuft(x, -.7, 14, .2)
    return 4.4, 2.9, [("beam", -1.9, 1.9, 0, 2.58)]



FRON = {n: 40 + i for i, n in enumerate(("busskur", "skola", "gungor", "automat", "trad", "lonn", "rodlonn", "buske_a", "buske_b", "buske_c", "buske_d", "tegelstapel", "tegelugn", "flakbil",
                                        "brunn", "stockar", "vagstand", "klippa", "torii", "helgedom"))}
