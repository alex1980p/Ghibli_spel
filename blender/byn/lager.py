"""Byns bakgrundslager i Blender (sömlösa i sidled):
Blender -b --factory-startup -P blender/byn/lager.py -- <utmapp> bytak tradgard grand"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
args = sys.argv[sys.argv.index("--") + 1:]; OUT = args[0]; W, H = 1920, 1080
# Bytaken är fyra skärmar breda (delas i bytak1–4.png) så att de aldrig upprepas under banan; trädgårdarna två.
WIDE = {"bytak": 4, "tradgard": 2, "skogsrand": 4, "risfalt": 2, "risnara": 2, "landsvag": 2, "berg": 2}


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


def pagoda(x, y):
    z = 0
    for i, w in enumerate((3.4, 2.9, 2.4)):
        box(x - w, x + w, y + .9, y + 4, z, z + 2.5, "ochre", 0, 0)
        for q in (-.95, -.33, .33, .95): box(x + q * w - .09, x + q * w + .09, y + .8, y + .9, z, z + 2.5, "rust", 0, 0)
        box(x - w - .3, x + w + .3, y + .6, y + .8, z + .55, z + .7, "rust", 0, 0); box(x - .5, x + .5, y + .82, y + .88, z + .75, z + 1.9, "lit", 0, 0)
        far_roof(x - w - 1.3, x + w + 1.3, y - .5, z + 2.4, 2.2, 1.15, "tileF", .7); z += 3.0
    cyl((x, y + 1.7, z + 1.3), .07, 2.8, "z", "metal", 8)
    for k in range(5): cyl((x, y + 1.7, z + .9 + k * .32), .28 - k * .03, .06, "z", "metal", 12)


def brandtorn(x, y):
    """Brandtorn av trä med klocka."""
    T = 9.6
    for s in (-1, 1): mesh([(x + s * (1.5 - .85 * t) + q, y, T * t) for t in (0, 1) for q in (-.11, .11)], [(0, 1, 3, 2)], "woodD")
    for k in range(5):
        z0, z1 = T * k / 5, T * (k + 1) / 5; w0, w1 = 1.5 - .85 * k / 5, 1.5 - .85 * (k + 1) / 5
        box(x - w1, x + w1, y - .06, y, z1 - .08, z1 + .08, "woodD", 0, 0)
        for s in (-1, 1): mesh([(x + s * w0, y, z0), (x + s * w0, y, z0 + .16), (x - s * w1, y, z1), (x - s * w1, y, z1 - .16)], [(0, 1, 2, 3)], "woodD")
    box(x - 1.2, x + 1.2, y - .3, y + 1.2, T, T + .14, "woodL"); box(x - 1.2, x + 1.2, y - .3, y - .22, T + .75, T + .85, "woodL")
    for q in (-1.1, -.55, 0, .55, 1.1): box(x + q - .05, x + q + .05, y - .3, y - .22, T, T + (2.1 if abs(q) > 1 else .8), "woodL", 0, 0)
    lathe(x, y + .3, [(.3, 1.2), (.26, 1.5), (.14, 1.8)], "metal", 14).location.z = T; far_roof(x - 1.7, x + 1.7, y - .7, T + 2.05, 1.3, .95, "tileF", .3)


def skola(x, y):
    """Byskolan: lång, vit, två våningar och klocktorn."""
    far_house(x, y, 17, True, "tileG", "white"); far_house(x + 6.2, y - 1, 4.6, True, "tileF", "white")
    box(x + 7.4, x + 9.6, y - .4, y + 1.6, 6.4, 8.6, "white", 0, 0); far_roof(x + 6.9, x + 10.1, y - .8, 8.5, 1.4, .95, "tileF", .3)
    cyl((x + 8.5, y - .45, 7.8), .5, .08, "y", "cream", 20); cyl((x + 8.5, y - .5, 7.8), .05, .08, "y", "ink", 8); box(x + 8.47, x + 8.53, y - .52, y - .47, 7.8, 8.2, "ink", 0, 0); box(x + 8.5, x + 8.75, y - .52, y - .47, 7.77, 7.83, "ink", 0, 0)


def bytak():
    P = W / 30; x = -.5; k = 0
    while x < P - 6.5:                               # bortre raden
        w = random.uniform(7, 10); w = P - .5 - x if P - .5 - x - w < 7 else w
        far_house(x, 13, w - .2, k % 3 != 1, random.choice(["tileF", "tileF", "tileG", "tileB"]), random.choice(["plaster", "ochre", "white", "woodL"])); x += w + random.choice((0, 0, 1.2)); k += 1
    far_house(25, 9.5, 12, True, "tileF", "woodD"); far_roof(23.6, 38.4, 7.6, 5.6, 4.2, 3.4, "tileF", .6)      # templet
    brandtorn(88, 10); pagoda(141, 9.5); skola(196, 9.5)
    for x, y, h, w in ((133, 11, 9, 1.8), (149.5, 11, 8, 2.0), (192, 11, 7.5, 1.8), (232, 12, 9.5, 2.2), (112, 12, 8.5, 2.0)): blob_tree(x, y, h, w, "cedar")
    x = .8; k = 0
    while x < P - 7:
        w = random.uniform(6.6, 8.4); w = P - 1.2 - x if P - 1.2 - x - w < 7 else w
        far_house(x, random.uniform(-.5, 2), w, k % 3 == 1, random.choice(["tileF", "tileF", "tileG", "tileB", "tileT", "strawD"]), random.choice(["plaster", "ochre", "white", "woodL"])); x += w
        if x < P - 8: blob_tree(x + .9, 1, random.uniform(3.6, 6.2), random.uniform(1.1, 1.6), random.choice(["leafD", "cedar", "leaf"])); x += random.uniform(1.2, 2.4)
        k += 1
    for dx in (-.7, .7): box(14.9 + dx - .07, 14.9 + dx + .07, 10, 10.15, 0, 8.6, "metal")     # vattentorn
    lathe(14.9, 10, [(.1, 8.5), (1.15, 8.6), (1.15, 10), (.2, 10.6)], "tinF")
    # elstolpar och ledningar
    n = round(P / 16); xs = [4.5 + P * i / n for i in range(n)]
    for i, x in enumerate(xs):
        cyl((x, -2, 4.2), .11, 8.4, "z", "woodD", 10)
        for z, w in ((7.9, 1), (7.3, .8)): box(x - w, x + w, -2.12, -2, z, z + .13, "woodD")
        for z, off in ((8.05, -.9), (8.05, .9), (7.45, .7)):
            v = []; q = P / n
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
    # andra halvan: bönor, pumpor, fågelskrämma och en lång mur
    fence(15.1, 17.5, 1.1); hedge(17.7, 20.4, 1.1, 1.1); wall(20.8, 25.1, 1.2); fence(25.3, 27.0, 1.1); hedge(27.1, 29.7, 1.2, .8)
    for i in range(6):
        x = 15.5 + .5 * i
        for s in (-1, 1): mesh([(x + s * .2, .1, 0), (x + s * .2 + .03, .1, 0), (x - s * .04 + .03, .1, 1.45), (x - s * .04, .1, 1.45)], [(0, 1, 2, 3)], "bamboo")
        for z in (.2, .45, .7, .95, 1.2): clump((x + random.uniform(-.1, .1), .04, z), .14, 40, random.choice(("leaf", "leafD")), .1)
    for i in range(7):
        x = 18.6 + .5 * i; clump((x, -.1, .14), .24, 60, "leafD", .2, .5); r = random.uniform(.11, .17)
        lathe(x + .15, -.35, [(.01, 0), (r * .8, .01), (r, r * .6), (r * .7, r * 1.15), (.02, r * 1.1)], "fruit", 14); cyl((x + .15, -.35, r * 1.2), .015, .07, "z", "leafD", 6)
    for i in range(10): x = 22.4 + .3 * i; clump((x, -.05, .16), .13, 50, random.choice(("leaf", "leaf", "rust")), .14, .8)
    x = 27.9; cyl((x, .3, .75), .025, 1.5, "z", "woodL", 8); cyl((x, .3, 1.1), .02, 1.15, "x", "woodL", 8)          # fågelskrämma
    mesh([(x - .5, .26, 1.16), (x + .5, .26, 1.16), (x + .5, .26, .95), (x + .2, .26, .93), (x + .27, .26, .45), (x - .27, .26, .42), (x - .2, .26, .93), (x - .5, .26, .95)], [(0, 6, 7), (0, 1, 2, 3, 4, 5, 6)], "indigo")
    lathe(x, .28, [(.02, 1.18), (.12, 1.24), (.13, 1.34), (.06, 1.42)], "cream", 14); lathe(x, .28, [(.3, 1.38), (.05, 1.56), (.01, 1.57)], "straw", 18)
    for i in range(4): clump((26.7 + .8 * i, -.1, .12), .16, 60, "leaf", .15, .6)
    for x in [3.9 + .42 * i for i in range(5)] + [6.2 + .42 * i for i in range(7)]:      # tomatkäppar och grönsaker
        cyl((x, .1, .6), .014, 1.2, "z", "woodL", 8)
        for z in (.2, .4, .6, .8, .98): clump((x + random.uniform(-.06, .06), .06, z), .11, 34, "leaf", .1)
        for _ in range(3): lathe(0, 0, [(.01, -.03), (.035, 0), (.01, .03)], "fruit", 10).location = (x + random.uniform(-.1, .1), -.08, random.uniform(.3, .9))
    for x in [.5 + .34 * i for i in range(9)] + [9.7 + .34 * i for i in range(9)]: clump((x, -.1, .1), .15, 60, "leaf", .15, .6)
    for x in (9.0, 12.62, 13.1, 14.7, 20.55, 25.5, 25.9, 26.25, 29.75):                       # solrosor
        h = random.uniform(1.25, 1.5); cyl((x, .4, h / 2), .016, h, "z", "leafD", 8)
        for z in (.4, .7, .95): clump((x, .36, z * h), .1, 14, "leaf", .2)
        o = lathe(0, 0, [(.001, -.02), (.14, 0), (.14, .02), (.001, .03)], "yellow", 14, "y"); o.location = (x, .3, h); lathe(0, 0, [(.001, -.02), (.06, 0), (.05, .02), (.001, .02)], "woodD", 14, "y").location = (x, .25, h)
    for _ in range(240): tuft(random.uniform(0, P), random.uniform(-1.8, -.3), 5, .2)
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


# ------------------------------------------------------------------- kapitel 1 (sommardag)
def samma_id(*obs):
    """Samma linje-id: ingen tuschkant mellan strån, fält och vallar (annars blir gräset svart)."""
    for o in obs: o.color = (1, 1, 1, .5)


def berg():
    """Skogsklädda berg som riktig terräng: fem kedjor med ryggar och raviner i lågt sidoljus."""
    from mathutils import noise as N
    P = W / 40; NX = 900
    def fbm(x, y, f, okt, sd):                                 # periodisk i x: runt en cirkel i brusrymden
        a = 6.28318 * x / P; q = P / 6.28318; h, amp = 0, 1
        for o in range(okt): h += amp * (1 - 2 * abs(N.noise(Vector((q * math.cos(a) * f, q * math.sin(a) * f, y * f + sd + o * 7.3))))); amp *= .5; f *= 2.03
        return h
    #      bakåt, bas, topp, frekvens, trädtextur
    for i, (y0, b, t, f, tr) in enumerate(((60, .2, 2.6, .07, 0), (44, -2.2, 5.4, .085, .04), (30, -1.3, 3.8, .11, .10), (17, -1.6, 3.2, .14, .17), (6, -1.6, 2.2, .2, .24))):
        NY = 34; D = 9.0; v = []
        for j in range(NY + 1):
            u = j / NY
            for k in range(NX):
                x = P * k / NX; m = .55 + .45 * N.noise(Vector((math.cos(6.28318 * k / NX) * 2.2, math.sin(6.28318 * k / NX) * 2.2, i * 5.1))) * 1.6
                z = b + t * (u ** .85) * (.35 + .75 * max(0, m)) + (.25 + u * .9) * .62 * fbm(x, u * D * .55, f, 4, i * 11) * (.5 + .16 * t)
                if tr: z += tr * abs(N.noise(Vector((x * 3.1 / (1 + 0 * u), u * D * 2.6, i * 3)))) * 2.2
                v.append((x, y0 - D * (1 - u), z - 2.2 * (1 - u)))
        o = mesh(v, [(j * NX + k, j * NX + (k + 1), (j + 1) * NX + k + 1, (j + 1) * NX + k) for j in range(NY) for k in range(NX - 1)], f"berg{i}", True); o.pass_index = 1
        e = [];                                                       # sista kolumnen tillbaka till x = P
        for j in range(NY + 1): e += [v[j * NX + NX - 1], (P, *v[j * NX][1:])]
        o = mesh(e, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(NY)], f"berg{i}", True); o.pass_index = 1; o.color = bpy.context.scene.collection.objects[-2].color
    repeat(P); cam(40, math.radians(4), 700)


def sommartrad(x, y, h, w):
    """Lövträd i skogsranden: synlig stam, ljus vänstersida, blågrön skugga."""
    cyl((x, y, h * .28), .05 * w + .06, h * .56, "z", "woodD", 8)
    for _ in range(int(20 * w)):
        a, q = random.uniform(0, 6.28), random.random() ** .5; dx, dz = math.cos(a) * q, math.sin(a) * q
        clump((x + dx * w, y + random.uniform(-.5, .4) - .3 * (1 - q), h * .66 + dz * h * .29), random.uniform(.42, .72), 130, "leafY" if dz - dx > .95 else "leaf" if dz - dx > -.1 else "leafD", .19)


def skogsrand():
    P = W / 44; box(0, P, -2, 6, -1.5, 0, "leafD", 0, 0)
    for _ in range(int(P * 3.2)): clump((random.uniform(0, P), random.uniform(3.2, 4.2), random.uniform(.3, 2.6)), random.uniform(.6, 1.0), 90, "cedar", .3)       # tät bortre rand
    land = [(24, 7), (52, 9), (85, 8), (118, 12), (151, 9)]; x = 1.5                      # luckor för landmärken
    while x < P - 2:
        w = random.uniform(1.5, 3.1)
        if not any(a - 1 < x + w and x - w < a + b for a, b in land): sommartrad(x, random.uniform(.5, 2.6), random.uniform(4.2, 5.2) + w * .85, w)
        x += w * random.uniform(1.1, 2.2)
    for a, b in land:                                         # låga träd bakom landmärkena
        for i in range(5): sommartrad(a + b * i / 4, 3.4, random.uniform(3.4, 4.6), 1.4)
    far_house(24, 1.5, 7, False, "strawD", "plaster")                        # gård med vasstak
    for i in range(3):                                          # växthus
        q = 53 + i * 2.5; v = [(q + 1.15 * (1 - math.cos(math.pi * k / 10)), yy, .7 + 1.25 * math.sin(math.pi * k / 10)) for yy in (0, 3) for k in range(11)]; box(q, q + 2.3, .02, 3, 0, .7, "glaze", 0, 0)
        mesh(v, [(k, k + 1, k + 12, k + 11) for k in range(10)] + [tuple(range(11))], "glaze")
        for k in (2, 5, 8): cyl((v[k][0], -.03, v[k][2] / 2), .03, v[k][2], "z", "metal", 6)
    for s in (-1, 1): cyl((89 + s * 1.7, .5, 2.6), .2, 5.2, "z", "shu", 12)          # torii i skogsbrynet
    box(86.4, 91.6, .3, .7, 5.0, 5.4, "shu"); box(86.1, 91.9, .2, .8, 5.4, 5.62, "ink"); box(87, 91, .4, .6, 4.1, 4.4, "shu")
    far_house(118, 1.2, 6.5, True, "tileG", "white"); lathe(127, 2, [(1.2, 0), (1.2, 4.6), (.9, 5.4), (.1, 5.9)], "tinF", 20)      # gård med silo
    for dx in (-.8, .8): box(155.5 + dx - .08, 155.5 + dx + .08, .9, 1.05, 0, 7.4, "metal")
    lathe(155.5, 1, [(.1, 7.3), (1.2, 7.4), (1.2, 8.8), (.2, 9.4)], "tinF", 20)
    for _ in range(int(P * 1.6)): clump((random.uniform(0, P), random.uniform(-.6, .4), random.uniform(.05, .45)), random.uniform(.3, .55), 80, random.choice(("leaf", "leafD", "leafY")), .2)
    n = 10; xs = [5 + P * i / n for i in range(n)]                    # elstolpar
    for i, x in enumerate(xs):
        cyl((x, -1, 4.0), .12, 8.0, "z", "woodL", 10)
        for z, w in ((7.4, .95), (6.8, .75)): box(x - w, x + w, -1.12, -1, z, z + .13, "woodL")
        for z, off in ((7.56, -.85), (7.56, .85), (6.95, .65)):
            v = []; q = P / n
            for j in range(25): t = j / 24; zz = z - 3.0 * t * (1 - t); v += [(x + off + q * t, -1, zz - .017), (x + off + q * t, -1, zz + .017)]
            mesh(v, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(24)], "ink").pass_index = 1
    repeat(P); cam(44, math.radians(5), 752)


# Risfälten målas som en kuliss rakt framifrån: rad = bildrad, storleken krymper mot horisonten.
R = lambda row: (1080 - row) / 100


def falt(x0, x1, r0, r1, y, m):
    o = mesh([(x0, y, R(r1)), (x1, y, R(r1)), (x1, y, R(r0)), (x0, y, R(r0))], [(0, 1, 2, 3)], m)
    samma_id(o); return o


def plantor(pts, y, m, blad=9):
    """pts: (x, bildrad, höjd i px). Alla i samma rad blir ett objekt."""
    v, f = [], []
    for x, row, h in pts:
        h /= 100
        for _ in range(blad):
            a = random.gauss(0, .42); hh = h * random.uniform(.65, 1.1); w = h * .075; i = len(v)
            for k in range(4): t = k / 3; ww = w * (1 - t) + .001; xx = x + math.sin(a) * hh * t ** 1.5; zz = R(row) + hh * t * (1 - .18 * t * abs(a)); yo = random.uniform(-.01, .01); v += [(xx - ww, y + yo, zz), (xx + ww, y + yo, zz)]
            f += [(i + 2 * k, i + 2 * k + 1, i + 2 * k + 3, i + 2 * k + 2) for k in range(3)]
    o = mesh(v, f, m); o.pass_index = 1; samma_id(o); return o


def vall(P, row, th, y, gras=1.0):
    falt(0, P, row - th * .5, row + th * .5, y, "levee"); falt(0, P, row + th * .3, row + th * .75, y - .01, "earth")
    plantor([(random.uniform(0, P), row - th * .2 + random.uniform(-.2, .4) * th, th * random.uniform(.7, 1.6)) for _ in range(int(P * 7 * gras))], y - .02, "leaf", 5)


def risfalt():
    P = W / 100; falt(0, P, 494, 760, 9, "fieldB"); rows = [494, 501, 510, 522, 538, 560, 592, 640, 700]
    for i in range(len(rows) - 1):
        a, b = rows[i], rows[i + 1]; x = 0; y = 8 - i
        while x < P - .1:
            w = min(random.uniform(5, 11), P - x); w = P - x if P - x - w < 4 else w; m = random.choice(("fieldA", "fieldB", "fieldC", "water", "water", "water")); falt(x, x + w, a, b, y, m)
            if i >= 2:                                 # såddrader som löper ihop bortåt
                n = 0; row = a + (b - a) * .12
                while row < b:
                    s = (row - 484) / 100; cx = x + w / 2; st = .08 + .22 * s; k = max(1, int(w / st)); sh = 1 - .28 * (b - row) / (b - a)
                    plantor([(cx + (j - k / 2 + .5) * st * sh * w / (k * st), row, 6 + 17 * s) for j in range(k)], y - .006 - .002 * n, "rice" if m != "fieldC" else "riceD", 5); row += 3.5 + 9 * s; n += 1
            x += w
        th = 1.5 + i * 1.5; vall(P, b, th, y - .5, .6 + .1 * i)
    for x, d in ((3.2, 3.4), (12.5, -2.6), (19.3, 2.2), (28.0, 3.8), (34.5, -2.4)):      # grusvägar in mot horisonten
        mesh([(x - .32, .3, R(700)), (x + .32, .3, R(700)), (x + d + .035, .3, R(497)), (x + d - .035, .3, R(497))], [(0, 1, 2, 3)], "path")
        for s in (-1, 1): plantor([(x + d * t + s * (.36 - .3 * t), 700 - 203 * t, 16 - 12 * t) for t in [i / 40 for i in range(40)]], .25, "leaf", 5)
    for x, row in ((7.4, 566), (8.0, 574), (22.6, 548), (31.2, 585), (31.9, 578)):        # hägrar
        h = (row - 470) / 420; lathe(0, 0, [(.01, -.5 * h), (.13 * h, -.2 * h), (.12 * h, .15 * h), (.01, .5 * h)], "white", 12, "x").location = (x, .1, R(row) + .42 * h)
        box(x + .36 * h, x + .42 * h, .08, .12, R(row) + .42 * h, R(row) + .95 * h, "white", 0, 0); box(x + .36 * h, x + .62 * h, .08, .12, R(row) + .9 * h, R(row) + .97 * h, "yellow", 0, 0)
        for q in (-.05, .07): box(x + q * h, x + q * h + .015, .08, .1, R(row), R(row) + .3 * h, "ink", 0, 0)
    x, row = 16.2, 575; box(x - .35, x + .35, .1, .3, R(row), R(row) + .5, "woodD"); mesh([(x - .5, .05, R(row) + .46), (x + .5, .05, R(row) + .46), (x + .34, .2, R(row) + .8), (x - .34, .2, R(row) + .8)], [(0, 1, 2, 3)], "tinF"); box(x - .1, x + .1, .08, .1, R(row), R(row) + .34, "dark", 0, 0)     # redskapsbod
    repeat(P); camera_ortho(W, H, 100, (W / 200, 0, 5.4))


def risnara():
    P = W / 100; falt(0, P, 626, 1080, 1.6, "water"); vall(P, 622, 12, 1.5, 1.6); row, n = 636, 0
    for _ in range(90): x = random.uniform(0, P); w = random.uniform(.2, 1.1); r = random.uniform(632, 800); falt(x, x + w, r, r + 2.5, 1.59, "white")      # himmelsblänk
    while row < 1010:
        s = (row - 600) / 100; plantor([(j * .48 + random.uniform(-.03, .03) + .02, row, 26 + 17 * s) for j in range(int(P / .48))], 1.57 - .012 * n, random.choice(("rice", "riceD")), 13); row += 13 + 5 * s; n += 1
    repeat(P); camera_ortho(W, H, 100, (W / 200, 0, 5.4))


def landsvag():
    P = W / 157; S = .35
    box(0, P, -4.4, 1.62, -.2, 0, "asphalt", 0, 0)
    for i in range(7): x, y, w = random.uniform(0, P), random.uniform(-2.8, .9), random.uniform(.6, 1.5); mesh([(x + w * math.cos(a) * random.uniform(.8, 1.1), y + .45 * math.sin(a) * random.uniform(.8, 1.1), .003 + .0007 * i) for a in [k * .449 for k in range(14)]], [tuple(range(14))], "asphalt").pass_index = 1       # lagningar
    for _ in range(26):                                     # sprickor
        x, y = random.uniform(0, P), random.uniform(-3.2, 1.4); v = []; d = random.choice((-1, 1)); L = random.randint(7, 15)
        for k in range(L): v += [(x, y, .008), (x + .014, y + .024 * (1 - k / L), .008)]; x += random.uniform(.04, .2); y += d * random.uniform(-.03, .13)
        mesh(v, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(L - 1)], "dark").pass_index = 1
    for y, w in ((1.28, .12), (-2.05, .17)):                       # slitna kantlinjer
        x = 0
        while x < P - .02: q = min(random.uniform(.5, 1.6), P - x); mesh([(x, y + random.uniform(0, .02), .009), (x + q - random.choice((0, 0, .03, .07)), y + random.uniform(0, .02), .009), (x + q - random.choice((0, .02, .05)), y + w - random.uniform(0, .03), .009), (x + random.uniform(0, .02), y + w - random.uniform(0, .03), .009)], [(0, 1, 2, 3)], "line").color = (1, 1, 1, .8); x += q
    box(0, P, 1.6, 3.1, -.2, .02, "gravel", 0, 0); start = len(bpy.context.scene.collection.objects); box(0, P, 2.5, 3.2, -.2, .05, "leaf", 0, 0)
    for _ in range(620): r = random.uniform(.012, .05); lathe(0, 0, [(r, 0), (r * .8, r * .5), (r * .2, r * .7)], random.choice(("stone", "stone", "gravel")), 8).location = (random.uniform(0, P), 1.56 + 1.3 * random.random() ** 1.3, .02)
    for _ in range(170): tuft(random.uniform(0, P), random.uniform(1.62, 2.7), random.randint(4, 8), random.uniform(.08, .16), z=.02, spread=.07)
    for _ in range(330): y = random.uniform(2.4, 3.1); clump((random.uniform(0, P), y, .07), random.uniform(.09, .19), 80, random.choice(("leaf", "leaf", "leafD", "leafD", "leafY")), .065, .8)
    for _ in range(1900): y = 2.35 + .85 * random.random() ** .8; tuft(random.uniform(0, P), y, random.randint(7, 12), random.uniform(.16, .30) + .1 * (y - 2.4), random.choice(("grass", "rice", "rice", "riceD")), z=.04, spread=.13)
    samma_id(*list(bpy.context.scene.collection.objects)[start:])
    for _ in range(26):                                     # högre örter
        x, y = random.uniform(0, P), random.uniform(2.7, 3.1); h = random.uniform(.4, .62); cyl((x, y, h / 2), .008, h, "z", "leafD", 6)
        for k in range(6): clump((x + (-1) ** k * .05, y, h * (.3 + .13 * k)), .06, 12, "leaf", .08)
    for _ in range(150): lathe(0, 0, [(.001, 0), (.03, .01), (.012, .028)], random.choice(("yellow", "white", "white", "hyd")), 8).location = (random.uniform(0, P), random.uniform(2.4, 3.1), random.uniform(.18, .38))
    repeat(P); cam(157, math.asin(S), 905)


KAP1 = ("berg", "skogsrand", "risfalt", "risnara", "landsvag")
for name in args[1:]:
    W = 1920 * WIDE.get(name, 1); reset({"bytak": 7, "tradgard": 3, "grand": 5, "skogsrand": 6, "berg": 13, "risfalt": 8, "risnara": 9, "landsvag": 10}[name]); globals()[name](); light(**(DAGSLJUS if name in KAP1 else {})); render(f"{OUT}/{name}", 32); print("KLAR", name)
