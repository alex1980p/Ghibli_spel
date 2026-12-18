"""Bygger förgrundsgräs med små vita vildblommor och renderar fg_grass.png (1920x1080).

Kör från projektroten:
  /Applications/Blender.app/Contents/MacOS/Blender -b -P blender/build_fg_grass.py
Valfritt: -- --scale 0.25 --out /mapp  (snabb förhandsgranskning)

Gräset står nära kameran medan fokus ligger långt bort (kort skärpedjup), så
stråna blir mjukt oskarpa. Samma toon-princip som karaktären: Shader to RGB ->
ColorRamp styr blandningen mellan skugg- och ljusfärg, men grundfärgen kommer
från en färgattribut per strå för naturlig variation.
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import toon_common as tc  # noqa: E402

ROOT = HERE.parent
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SCALE = float(argv[argv.index("--scale") + 1]) if "--scale" in argv else 1.0
OUT = Path(argv[argv.index("--out") + 1]) if "--out" in argv else ROOT / "assets" / "sprites"
OUT.mkdir(parents=True, exist_ok=True)

random.seed(7)
D = math.radians
scene = tc.reset_scene(world_color=(0.55, 0.68, 0.95), world_strength=0.3)
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = int(100 * SCALE)
scene.eevee.taa_render_samples = 128
ee = scene.eevee
for attr, val in (("use_bokeh_jittered", True), ("bokeh_max_size", 200.0), ("bokeh_overblur", 10.0)):
    if hasattr(ee, attr):
        setattr(ee, attr, val)


# ---------------------------------------------------------------- toon-material med färgattribut
def toon_attr_material(name, lit_tint, shadow_tint, attr="Col"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    col = nodes.new("ShaderNodeAttribute")
    col.attribute_name = attr
    # Diffus + genomlysning: strån i motljus lyser igenom (varm glöd i kanterna).
    diff = nodes.new("ShaderNodeBsdfDiffuse")
    trans = nodes.new("ShaderNodeBsdfTranslucent")
    trans.inputs["Color"].default_value = (0.75, 0.75, 0.75, 1.0)
    add = nodes.new("ShaderNodeAddShader")
    links.new(diff.outputs[0], add.inputs[0])
    links.new(trans.outputs[0], add.inputs[1])
    s2r = nodes.new("ShaderNodeShaderToRGB")
    links.new(add.outputs[0], s2r.inputs[0])
    ramp = tc._ramp(nodes, [(0.0, 0.0), (0.14, 0.5), (0.38, 1.0)])
    links.new(s2r.outputs["Color"], ramp.inputs["Fac"])

    def mul(tint):
        m = nodes.new("ShaderNodeMix")
        m.data_type = "RGBA"
        m.blend_type = "MULTIPLY"
        tc._sock(m.inputs, "Factor", "VALUE").default_value = 1.0
        links.new(col.outputs["Color"], tc._sock(m.inputs, "A", "RGBA"))
        tc._sock(m.inputs, "B", "RGBA").default_value = (*tc.srgb(tint), 1.0)
        return tc._sock(m.outputs, "Result", "RGBA")

    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    links.new(ramp.outputs["Color"], tc._sock(mix.inputs, "Factor", "VALUE"))
    links.new(mul(shadow_tint), tc._sock(mix.inputs, "A", "RGBA"))
    links.new(mul(lit_tint), tc._sock(mix.inputs, "B", "RGBA"))
    emit = nodes.new("ShaderNodeEmission")
    links.new(tc._sock(mix.outputs, "Result", "RGBA"), emit.inputs["Color"])
    links.new(emit.outputs[0], out.inputs["Surface"])
    return mat


# Sen eftermiddag i motljus: gyllene ljuston, sval blågrön skuggton.
MAT = toon_attr_material("GhibliGrass", lit_tint=(1.1, 1.0, 0.8), shadow_tint=(0.64, 0.74, 0.82))

# Mörkare, något dovare gröna toner (förgrunden ligger i motljus).
GREENS = [(0.36, 0.5, 0.2), (0.3, 0.44, 0.2), (0.42, 0.55, 0.22), (0.24, 0.38, 0.2),
          (0.48, 0.56, 0.25), (0.33, 0.47, 0.27), (0.28, 0.42, 0.24)]

bm = bmesh.new()
col_layer = bm.loops.layers.float_color.new("Col")


def blade(base, height, width, lean, turn, curl, color, segs=9):
    """Avsmalnande, böjt grässtrå. Färgen mörknar mot roten."""
    rot = Matrix.Rotation(turn, 3, "Z")
    side = rot @ Vector((1, 0, 0))
    bend = rot @ Vector((0, 1, 0)) * curl + Vector((lean, 0, 0))
    rows = []
    for i in range(segs + 1):
        t = i / segs
        center = Vector(base) + Vector((0, 0, height * t)) + bend * (height * t * t)
        center.z -= abs(curl) * height * 0.25 * t ** 3  # toppen hänger lite
        w = width * (1 - t) ** 0.85 * (1 + 0.6 * math.sin(math.pi * t) * 0.3)
        rows.append((bm.verts.new(center - side * w / 2), bm.verts.new(center + side * w / 2), t))
    for (a0, b0, t0), (a1, b1, t1) in zip(rows, rows[1:]):
        f = bm.faces.new((a0, b0, b1, a1))
        for loop, t in zip(f.loops, (t0, t0, t1, t1)):
            shade = 0.55 + 0.45 * min(t * 1.6, 1.0)
            loop[col_layer] = (*tc.srgb(tuple(c * shade for c in color)), 1.0)


def flower(pos, size, facing):
    """Liten vit vildblomma: fem kronblad + gul mitt, något vänd mot kameran."""
    m = Matrix.Translation(pos) @ Matrix.Rotation(facing, 4, "X")
    petal_col = (*tc.srgb((0.95, 0.96, 1.0)), 1.0)  # lätt kall vit, värms av solen
    center_col = (*tc.srgb((0.98, 0.8, 0.25)), 1.0)
    for k in range(5):
        a = 2 * math.pi * k / 5 + random.uniform(-0.2, 0.2)
        ret = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=1.0)
        pm = (m @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((size * 0.95, 0, 0))
              @ Matrix.Diagonal((size * 0.75, size * 0.42, size * 0.12, 1)))
        bmesh.ops.transform(bm, matrix=pm, verts=ret["verts"])
        for f in {f for v in ret["verts"] for f in v.link_faces}:
            for loop in f.loops:
                loop[col_layer] = petal_col
    ret = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=1.0)
    bmesh.ops.transform(bm, matrix=m @ Matrix.Translation((0, 0, size * 0.1))
                        @ Matrix.Diagonal((size * 0.4, size * 0.4, size * 0.25, 1)), verts=ret["verts"])
    for f in {f for v in ret["verts"] for f in v.link_faces}:
        for loop in f.loops:
            loop[col_layer] = center_col


# Kamera: horisontell, 35 mm, 0,5 m över marken. Gräset står 0,3–1,6 m framför
# kameran; rötterna hamnar under bildkanten och huvudmassan i nedersta ~25 % av bilden.
CAM_Z = 0.5
# Främre, höga strån (mycket oskarpa) + bakre, kortare rad (något skarpare).
for n, (y0, y1, h0, h1, w) in enumerate(((0.3, 0.7, 0.26, 0.42, 0.028),
                                          (0.7, 1.6, 0.22, 0.36, 0.026))):
    count = 420 if n == 0 else 520
    for _ in range(count):
        y = random.uniform(y0, y1)
        half_w = y * math.tan(D(29)) + 0.05
        x = random.uniform(-half_w, half_w)
        h = random.uniform(h0, h1) * random.choice((1, 1, 1, 1.15))
        blade((x, y, -0.02), h, w * random.uniform(0.7, 1.4), random.uniform(-0.25, 0.25),
              random.uniform(0, math.pi), random.uniform(-0.5, 0.5), random.choice(GREENS))

# Glesa, höga strån som sticker upp över gräsmattan.
for _ in range(70):
    y = random.uniform(0.4, 0.95)
    half_w = y * math.tan(D(29)) + 0.05
    x = random.uniform(-half_w, half_w)
    h = random.uniform(0.45, 0.5 + 0.14 * y)
    blade((x, y, -0.02), h, 0.022 * random.uniform(0.8, 1.3), random.uniform(-0.3, 0.3),
          random.uniform(0, math.pi), random.uniform(-0.7, 0.7), random.choice(GREENS))

for _ in range(28):
    y = random.uniform(0.55, 1.5)
    half_w = y * math.tan(D(27))
    x = random.uniform(-half_w, half_w)
    h = random.uniform(0.18, 0.3)
    lean = random.uniform(-0.12, 0.12)
    blade((x, y, -0.02), h, 0.006, lean, random.uniform(0, math.pi), 0.0, (0.36, 0.55, 0.22), segs=6)
    flower(Vector((x + lean * h, y, h - 0.005)), random.uniform(0.008, 0.012), D(random.uniform(55, 80)))

grass = tc.mesh_object("FG_Grass", bm, [MAT], smooth=True)

cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 35
cam_data.dof.use_dof = True
cam_data.dof.focus_distance = 6.0
cam_data.dof.aperture_fstop = 2.0
cam_data.dof.aperture_blades = 7
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
cam.location = (0, 0, CAM_Z)
cam.rotation_euler = (D(90), 0, 0)
scene.camera = cam

# Låg sol snett bakifrån till vänster: ljuset färdas mot kameran (motljus).
tc.add_sun((0.6, -1.0, -0.35), color=(1.0, 0.78, 0.5), strength=3.2)

scene.render.filepath = str(OUT / "fg_grass.png")
bpy.ops.render.render(write_still=True)
print("Renderade", scene.render.filepath)
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "fg_grass.blend"))
