"""Byggsats för byns hus och föremål (Blender). Används av bygg.py.

Enheter: meter. x = höger, y = bort från kameran, z = upp. Fasaden ligger vid y = 0.
Varje föremål får ett eget slump-id; linjepasset (id.png) ritar tusch där id eller
riktning ändras, och akvarell.py målar sedan om färgbilden."""
import bpy, math, random
from mathutils import Vector

MATS = {}
DAGSLJUS = dict(direction=(.72, .60, -.62), energy=5.0, color=(1, .81, .53), sky=(.58, .69, .96), amb=.85)      # kapitel 1; kvällen är light() utan argument


def lin(h): return tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4))


def mat(name, base, dark, grain=None, scale=1.0, rough=.9, var=.25, glow=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = .1
    tc = n.new("ShaderNodeTexCoord"); oi = n.new("ShaderNodeObjectInfo"); mp = n.new("ShaderNodeMapping")
    l.new(tc.outputs["Object"], mp.inputs["Vector"]); mp.inputs["Scale"].default_value = grain or (1, 1, 1)
    add = n.new("ShaderNodeVectorMath"); mul = n.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 57
    l.new(oi.outputs["Alpha"], mul.inputs[0]); l.new(mp.outputs[0], add.inputs[0]); l.new(mul.outputs[0], add.inputs[1])
    no = n.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = scale
    no.inputs["Detail"].default_value = 6; no.inputs["Distortion"].default_value = .6
    l.new(add.outputs[0], no.inputs["Vector"])
    r = n.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position, e[1].position = .36, .62; e[0].color = (*lin(dark), 1); e[1].color = (*lin(base), 1)
    l.new(no.outputs["Fac"], r.inputs[0])
    hs = n.new("ShaderNodeHueSaturation"); mr = n.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 1 - var; mr.inputs["To Max"].default_value = 1 + var
    l.new(oi.outputs["Alpha"], mr.inputs["Value"]); l.new(mr.outputs[0], hs.inputs["Value"])
    l.new(r.outputs[0], hs.inputs["Color"]); l.new(hs.outputs[0], b.inputs["Base Color"])
    if glow:
        l.new(hs.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = glow
    MATS[name] = m


def materials():
    mat("woodV", "9c8268", "635142", (14, 14, .9), 1.6)
    mat("woodH", "ab8d6e", "6f5a47", (.9, 14, 14), 1.6, var=.15)
    mat("woodL", "c4a47e", "8d7257", (.9, 12, 12), 1.5, var=.12)
    mat("woodD", "7a6656", "4d4038", (14, 14, .9), 1.6, var=.2)
    mat("plaster", "eee2c6", "cdbd9c", None, 2.2, var=.03)
    mat("ochre", "d9b67e", "b8925e", None, 2.0, var=.04)
    mat("white", "f3ecdc", "d9d0bd", None, 1.6, var=.03)
    mat("paper", "f7ecd0", "e6d5b0", None, 1.5, var=.05)
    mat("lit", "ffdf9a", "f3bf6c", None, 1.5, var=.08, glow=.4)
    mat("tile", "7d8b9b", "4d5a6c", None, 5, rough=.6, var=.24)
    mat("tileB", "8f8a86", "5d5752", None, 5, rough=.6, var=.24)
    mat("tileF", "8494a4", "64758a", None, .7, rough=.7, var=.1)
    mat("tileG", "988f88", "766d67", None, .7, rough=.7, var=.1)
    mat("tinF", "a3b0a8", "7f918c", None, .9, var=.1)
    mat("lane", "bcb09c", "9c9284", None, .9, var=.035)
    mat("tin", "8fa09b", "5f7270", (1, 1, 1), 4, rough=.6, var=.14)
    mat("stone", "aca596", "7a766d", None, 4, var=.16)
    mat("pave", "b5aa98", "8d8579", None, 3, var=.11)
    mat("earth", "a58c6c", "7f6a52", None, 3, var=.05)
    mat("dark", "4a3d36", "332a28", None, 2, var=.1)
    mat("ink", "2f2a2b", "26211f", None, 2, var=.1)
    mat("cloth", "6a9b98", "4a7a7e", None, 2.5, var=.06)
    mat("rust", "c98a4e", "a4693a", None, 2.5, var=.06)
    mat("indigo", "5a7290", "3f5673", None, 2.5, var=.06)
    mat("cream", "efe4c8", "dccda8", None, 2.5, var=.04)
    mat("clay", "b98763", "8a6047", None, 3, var=.2)
    mat("leaf", "9cad58", "587a40", None, 2.0, var=.22)
    mat("leafD", "7f9a4f", "43653c", None, 2.0, var=.22)
    mat("cedar", "6f8a55", "3c5a40", None, 2.0, var=.2)
    mat("grass", "a3b060", "5f7c3d", None, 3, var=.4)
    mat("fruit", "d9963c", "b8752c", None, 3, var=.15)
    mat("yellow", "ecc850", "d8ac38", None, 3, var=.1)
    mat("tileT", "7fa39a", "4e716c", None, 5, rough=.55, var=.2)
    mat("straw", "c2a878", "8a7350", (12, 1.2, 1.2), 1.5, var=.2)
    mat("strawD", "9b8664", "6b5a42", (12, 1.2, 1.2), 1.5, var=.2)
    mat("brick", "b0765a", "86533f", None, 3, var=.16)
    mat("hyd", "8fa8dc", "6a80bd", None, 3, var=.14)
    mat("hydV", "b59ad2", "8d74b4", None, 3, var=.14)
    mat("asphalt", "aaa59b", "98938b", None, 1.6, var=.03)
    mat("line", "efe9d8", "cfc8b6", None, 5, var=.03)
    mat("gravel", "c4ab84", "9c8463", None, 3, var=.12)
    mat("rice", "b3c95e", "7fa244", None, 2.5, var=.2)
    mat("riceD", "93b350", "648d40", None, 2.5, var=.2)
    mat("fieldA", "b4c763", "93b352", None, 1.1, var=.03)
    mat("fieldB", "9dbb58", "7fa34b", None, 1.1, var=.03)
    mat("fieldC", "cfc873", "b4b45c", None, 1.1, var=.03)
    mat("water", "bcd6de", "94b7c4", None, 1.3, rough=.4, var=.03)
    mat("levee", "97a052", "77743f", None, 3, var=.1)
    mat("path", "d3bd92", "b39b72", None, 2.5, var=.05)
    mat("leafY", "bfc062", "87a04a", None, 2.0, var=.2)
    mat("leafR", "c86a45", "8c4038", None, 2.0, var=.2)
    mat("leafO", "d99a4c", "a8653c", None, 2.0, var=.2)
    mat("shu", "d0583a", "a53f2f", None, 2.2, var=.06)
    mat("cool", "eef6f6", "d6e8ec", None, 1.5, var=.03, glow=.35)
    mat("enamel", "e3e7e2", "c3cdcc", None, 1.6, rough=.5, var=.05)
    for i, (a, b) in enumerate((("86a9c4", "6c93b6"), ("86aa9c", "5f8b98"), ("8fae78", "5f8c7c"), ("86a75a", "4c7a58"), ("7fa04c", "3f6c48"))): mat(f"berg{i}", a, b, None, .5, var=.02)
    mat("glass", "b4ccd4", "86a6b4", None, 1.2, rough=.5, var=.12)
    mat("board", "a98a6b", "715a47", (.8, 14, 14), 1.6, var=.13)
    mat("glaze", "dfe6df", "bccac8", None, 2, var=.06)
    mat("bamboo", "c9b878", "94894f", (9, 9, .8), 1.5, var=.16)
    mat("pine", "6f9058", "35573f", None, 2.0, var=.18)
    mat("metal", "8d9290", "62686a", None, 4, rough=.5, var=.1)


def mesh(v, f, m, smooth=False, name="o"):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f)
    me.materials.append(MATS[m])
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(f))
    o = bpy.data.objects.new(name, me); o.color = (1, 1, 1, random.random()); bpy.context.scene.collection.objects.link(o)
    return o


BOXF = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]


def box(x0, x1, y0, y1, z0, z1, m, jit=.0, bev=.012):
    a, b, d = (x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2
    v = [(sx * a, sy * b, sz * d) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    o = mesh(v, BOXF, m); o.location = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    if jit: o.rotation_euler = [random.uniform(-jit, jit) for _ in range(3)]
    if bev:
        bv = o.modifiers.new("b", "BEVEL"); bv.width = min(bev, a * .4, b * .4, d * .4); bv.segments = 1
    return o


def lathe(x, y, prof, m, n=24, axis="z"):
    """Svarvad form: prof = [(radie, höjd)]; axis x/y/z = rotationsaxel."""
    v, f = [], []
    for r, h in prof:
        for k in range(n):
            a = 6.28318 * k / n; c, s = r * math.cos(a), r * math.sin(a)
            v.append({"z": (c, s, h), "x": (h, c, s), "y": (c, h, s)}[axis])
    for j in range(len(prof) - 1):
        for k in range(n):
            q = (k + 1) % n; f.append((j * n + k, j * n + q, j * n + n + q, j * n + n + k))
    f.append(tuple(range(n))[::-1]); f.append(tuple(range((len(prof) - 1) * n, len(prof) * n)))
    o = mesh(v, f, m); o.location = (x, y, 0)
    o.data.polygons.foreach_set("use_smooth", [len(p.vertices) == 4 for p in o.data.polygons])
    return o


def cyl(p, r, L, axis, m, n=20):
    o = lathe(0, 0, [(r, -L / 2), (r, L / 2)], m, n, axis); o.location = p; return o


# ------------------------------------------------------------------- tak
_tile_cache = {}


def roof(x0, x1, ey, ez, ry, rz, m="tile", rows=None, ridge=True, rafters=True, cw=.262, ends=True):
    """Tegeltak: nockens linje längs x. (ey, ez) = takfotens, (ry, rz) = nockens läge."""
    L = math.hypot(ry - ey, rz - ez); d = Vector((0, (ry - ey) / L, (rz - ez) / L)); nn = Vector((0, -d.z, d.y))
    P = lambda x, s, h: Vector((x, ey, ez)) + d * s + nn * h
    v = [P(x, s, h) for h in (-.07, 0) for s in (0, L) for x in (x0, x1)]
    mesh(v, BOXF, "woodH")
    if rafters:
        x = x0 + .2
        while x < x1:
            mesh([P(x + sx * .04, s, h) for h in (-.17, -.07) for s in (.08, min(1.7, L)) for sx in (-1, 1)], BOXF, "woodV"); x += .44
        box(x0, x1, ey + .09, ey + .18, ez - .18, ez + .03, "woodH")
    rows = rows or max(2, round(L / .285)); cols = round((x1 - x0) / cw); cw = (x1 - x0) / cols; rl = L / rows; n = 10
    for r in range(rows):
        for c in range(cols):
            cx = x0 + cw * (c + .5); j = random.uniform(-.006, .006); jr = random.uniform(-.012, .012); v, f = [], []
            for s, h in ((r * rl - .05, .075), ((r + 1) * rl + .02, .022)):
                for k in range(n + 1):
                    t = k / n
                    hh = .055 * math.exp(-((t - .72) / .17) ** 2) - .018 * math.sin(min(t / .5, 1) * math.pi)
                    v.append(P(cx + (t - .5) * cw * 1.06 + j, s + jr, h + hh + j))
            for k in range(n + 1): v.append(v[k] - nn * .04)
            for k in range(n): f += [(k, k + 1, n + 2 + k, n + 1 + k), (2 * n + 2 + k, 2 * n + 3 + k, k + 1, k)]
            mesh(v, f, m, True)
    if ends:
        for c in range(cols): cyl(P(x0 + cw * (c + .72), -.06, .09), .062, .05, "y", m)
    if ridge:
        for k, (w, h) in enumerate(((.2, .09), (.17, .08), (.15, .08))):
            x = x0 + .03
            while x < x1 - .05:
                q = min(.62, x1 - .03 - x); box(x, x + q - .006, ry - w, ry + w, rz + .05 + k * .085, rz + .127 + k * .085, m, .002); x += q
        x = x0 + .03
        while x < x1 - .05:
            q = min(.4, x1 - .03 - x); cyl((x + q / 2, ry, rz + .33), .1, q + .01, "x", m); x += q
        for x in (x0, x1): box(x - .09, x + .09, ry - .27, ry + .27, rz - .05, rz + .5, m, 0, .05)
        return rz + .43
    return ez


# ------------------------------------------------------------------- väggdelar
def planks(x0, x1, z0, z1, y=0, w=.19, m="woodV"):
    x = x0
    while x < x1 - .02:
        q = min(w * random.uniform(.85, 1.15), x1 - x); box(x, x + q - .008, y, y + .04, z0, z1, m, .002, .006); x += q


def shoji(x0, x1, y, z0, z1, m="paper", nx=4, nz=6, base=.5):
    box(x0, x1, y + .02, y + .03, z0 + base, z1 - .05, m, 0, 0)
    if base: box(x0, x1, y, y + .045, z0 + .03, z0 + base, "woodL")
    for x in (x0, x1 - .06): box(x, x + .06, y - .012, y + .05, z0 + .02, z1 - .03, "woodH")
    for z in (z0 + base, z1 - .1): box(x0, x1, y - .01, y + .05, z, z + .06, "woodH")
    for k in range(1, nx):
        x = x0 + (x1 - x0) * k / nx; box(x - .009, x + .009, y, y + .03, z0 + base + .05, z1 - .1, "woodH", 0, 0)
    for k in range(1, nz):
        z = z0 + base + .05 + (z1 - .15 - z0 - base) * k / nz; box(x0 + .05, x1 - .05, y, y + .03, z - .009, z + .009, "woodH", 0, 0)


def lattice(x0, x1, z0, z1, m="paper", y=0):
    box(x0, x1, y - .05, y - .035, z0, z1, m, 0, 0)
    for z in (z0 - .06, z1): box(x0 - .05, x1 + .05, y - .11, y - .03, z, z + .06, "woodL")
    for x in (x0 - .05, x1): box(x, x + .05, y - .105, y - .03, z0, z1, "woodL")
    k = x0 + .09
    while k < x1 - .03: box(k - .014, k + .014, y - .085, y - .05, z0, z1, "woodH", 0, 0); k += .098


def noren(x0, x1, top, m, parts=4, h=.63, y=-.14):
    w = (x1 - x0) / parts
    for i in range(parts):
        n = 8; v, f = [], []
        for r in range(7):
            for c in range(n + 1):
                t = c / n; v.append((x0 + i * w + (w - .012) * t, y - .018 * math.sin(t * 6.3 + i) * (r / 6) - .02 * r / 6, top - r * h / 6))
        for r in range(6):
            for c in range(n): a = r * (n + 1) + c; f.append((a, a + 1, a + n + 2, a + n + 1))
        mesh(v, f, m, True)
    box(x0 - .05, x1 + .05, y - .015, y + .01, top - .01, top + .02, "woodL", 0, .005)


# ------------------------------------------------------------------- växter
def clump(c, r, n, m="leaf", size=.12, squash=.8, light=(-.55, -.55, .62), fruit=0):
    """Lövklunga: många blad med gemensam rund skuggning så att den läses som en målad form."""
    v, f, nr = [], [], []; c = Vector(c); L = Vector(light)
    for _ in range(n):
        q = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized()
        if q.y > .55: q.y *= -1
        p = c + Vector((q.x * r, q.y * r, q.z * r * squash)) * random.uniform(.72, 1.06)
        s = size * random.uniform(.6, 1.25); a = random.uniform(-.9, .9) - math.pi / 2 + q.x * .7
        D = Vector((math.cos(a), random.uniform(-.3, .3), math.sin(a))); S = D.cross(Vector((0, -1, random.uniform(-.3, .3)))).normalized() * s * .34
        i = len(v); v += [p - D * s * .5, p + S - D * s * .05, p + D * s * .5, p - S - D * s * .05]; f.append((i, i + 1, i + 2, i + 3))
        nr += [(q + Vector((random.uniform(-.25, .25), -.25, random.uniform(-.25, .25)))).normalized()] * 4
    o = mesh(v, f, m); o.data.polygons.foreach_set("use_smooth", [True] * len(f))
    o.data.normals_split_custom_set_from_vertices(nr); o.pass_index = 1
    for _ in range(fruit):
        q = Vector((random.gauss(0, 1), -abs(random.gauss(0, 1)) - .4, random.gauss(0, .7))).normalized()
        p = c + q * r * 1.02; fr = lathe(0, 0, [(.02, -.05), (.055, -.03), (.065, 0), (.05, .035), (.015, .045)], "fruit", 12); fr.location = p; fr.pass_index = 1
    return o


def tuft(x, y, n, h, m="grass", z=0, spread=.11):
    for _ in range(n):
        bx = x + random.gauss(0, spread); lean = random.gauss(0, .35); hh = h * random.uniform(.5, 1.1); w = .011; v = []
        for k in range(5):
            t = k / 4; ww = w * (1 - t) + .001; xx = bx + lean * hh * t * t; v += [(xx - ww, y, z + hh * t), (xx + ww, y, z + hh * t)]
        o = mesh(v, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(4)], m); o.pass_index = 1


def pot(x, y, r, h, n, tall, m="clay", leaf="leaf", flowers=0):
    lathe(x, y, [(r * .72, 0), (r, h - .04), (r * 1.09, h - .04), (r * 1.09, h), (r * .9, h)], m)
    for k in range(n):
        a = random.uniform(0, 6.28); q = random.random() ** .5
        clump((x + math.cos(a) * r * q * 1.1, y + math.sin(a) * r * .6, h + .06 + random.random() * r * tall), r * .62, 46, leaf, .075)
    for _ in range(flowers):
        a = random.uniform(0, 6.28); lathe(x + math.cos(a) * r * 1.2, y - r * 1.4, [(.01, 0), (.032, .01), (.02, .03)], "yellow", 8).location.z = h + random.random() * r * tall


# ------------------------------------------------------------------- scen
def repeat(P):
    """Kopior ett varv åt vänster och höger så att lagret blir exakt sömlöst."""
    c = bpy.context.scene.collection
    for o in list(c.objects):
        xs = [v.co.x + o.location.x for v in o.data.vertices]
        for s, near in ((P, min(xs) < 6), (-P, max(xs) > P - 6)):      # bara det som når över kanten eller skuggar den
            if near: q = o.copy(); q.location.x += s; c.objects.link(q)


def reset(seed):
    random.seed(seed); bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); materials()


def gobo(cx, cz, n=900, sx=1.5, sz=1.15, y=-4.8):
    """Löv utanför bild som kastar solkatter på fasaden."""
    for _ in range(n):
        c = Vector((cx + random.gauss(0, sx), y + random.gauss(0, .5), cz + random.gauss(0, sz))); r = random.uniform(.06, .16); a = random.uniform(0, 6.28)
        o = mesh([c + Vector((math.cos(a + q) * r, .3 * r * math.sin(q), math.sin(a + q) * r * .7)) for q in (0, 1.57, 3.14, 4.71)], [(0, 1, 2, 3)], "leaf")
        o.visible_camera = False


def light(direction=(.78, .60, -.40), energy=4.6, color=(1, .70, .40), sky=(.62, .68, .92), amb=.86):
    s = bpy.data.lights.new("sun", "SUN"); s.energy = energy; s.color = color; s.angle = .012
    o = bpy.data.objects.new("sun", s); bpy.context.scene.collection.objects.link(o); o.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (*sky, 1); b.inputs[1].default_value = amb


def camera_persp(W, H, px, mid_z, dist=17.0, eye=1.6):
    sc = bpy.context.scene; cam = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", cam); sc.collection.objects.link(o); sc.camera = o
    o.location = (0, -dist, eye); o.rotation_euler = (math.pi / 2, 0, 0); cam.sensor_width = 36; cam.sensor_fit = "HORIZONTAL"
    cam.lens = 36 * (dist - 1) * px / W; cam.shift_y = (mid_z - eye) * px / W
    sc.render.resolution_x, sc.render.resolution_y = W, H

    def project(x, y, z):
        k = px * (dist - 1) / (y + dist)
        return W / 2 + x * k, H / 2 - ((z - eye) * k - (mid_z - eye) * px)
    return project


def camera_ortho(W, H, px, center, pitch=0.0):
    sc = bpy.context.scene; cam = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", cam); sc.collection.objects.link(o); sc.camera = o
    cam.type = "ORTHO"; cam.ortho_scale = max(W, H) / px; cam.clip_end = 400
    d = Vector((0, math.cos(pitch), -math.sin(pitch))); o.location = Vector(center) - d * 60; o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = W, H


def render(out, samples=48):
    sc = bpy.context.scene; r = sc.render; r.film_transparent = True; r.image_settings.color_mode = "RGBA"; r.image_settings.color_depth = "16"
    sc.view_settings.view_transform = "Standard"; r.engine = "CYCLES"; c = sc.cycles; c.samples = samples; c.use_denoising = True; c.max_bounces = 4
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices()
    for dv in p.devices: dv.use = True
    c.device = "GPU"; r.filepath = out + "_color.png"; bpy.ops.render.render(write_still=True)
    m = bpy.data.materials.new("id"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    oi = n.new("ShaderNodeObjectInfo"); g = n.new("ShaderNodeNewGeometry"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["True Normal"], sp.inputs[0])
    cb = n.new("ShaderNodeCombineColor"); l.new(oi.outputs["Alpha"], cb.inputs[0])
    inv = n.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; l.new(oi.outputs["Object Index"], inv.inputs[1])
    for i, a in ((1, 0), (2, 2)):   # växter (pass_index 1) får ingen linje mellan enskilda blad
        q = n.new("ShaderNodeMath"); q.operation = "MULTIPLY"; l.new(sp.outputs[a], q.inputs[0]); l.new(inv.outputs[0], q.inputs[1])
        w = n.new("ShaderNodeMath"); w.operation = "MULTIPLY_ADD"; w.inputs[1].default_value = .5; w.inputs[2].default_value = .5; l.new(q.outputs[0], w.inputs[0]); l.new(w.outputs[0], cb.inputs[i])
    e = n.new("ShaderNodeEmission"); l.new(cb.outputs[0], e.inputs[0]); o = n.new("ShaderNodeOutputMaterial"); l.new(e.outputs[0], o.inputs[0])
    bpy.context.view_layer.material_override = m; sc.view_settings.view_transform = "Raw"; c.samples = 1; c.use_denoising = False; c.filter_width = .01
    r.resolution_percentage = 200; r.filepath = out + "_id.png"; bpy.ops.render.render(write_still=True)
