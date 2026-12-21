"""Bygger den stiliserade krigaren och renderar sprite-bildrutor (transparent, standard 128 px;\nspelet använder 384 px i assets/sprites/player_hd).

Kör från projektroten:
  /Applications/Blender.app/Contents/MacOS/Blender -b -P blender/build_character.py
Valfritt: -- --size 512 --out /någon/mapp   (för förhandsgranskning i högre upplösning)

Karaktären tittar åt höger (+X) i profil. Kameran är ortografisk och fast, så att
fötterna ligger på samma baslinje i alla bildrutor.
Manteln och kjolen deformeras procedurellt per bildruta (vågor i vinden).
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import toon_common as tc  # noqa: E402

ROOT = HERE.parent
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SIZE = int(argv[argv.index("--size") + 1]) if "--size" in argv else 128
OUT = Path(argv[argv.index("--out") + 1]) if "--out" in argv else ROOT / "assets" / "sprites"
OUT.mkdir(parents=True, exist_ok=True)
# --only glide,fall  renderar bara de namngivna animationerna.
ONLY = set(argv[argv.index("--only") + 1].split(",")) if "--only" in argv else None


def wanted(name):
    return ONLY is None or name in ONLY

D = math.radians
# Sen eftermiddag: svalt blått himmelsljus som omgivning, låg varm sol bakifrån.
scene = tc.reset_scene(world_color=(0.55, 0.68, 0.95), world_strength=0.32)
scene.render.resolution_x = SIZE
scene.render.resolution_y = SIZE
scene.render.filter_size = 1.2

# ---------------------------------------------------------------- material
# Varm kantljus från den låga solen bakom karaktären (vänster = -X, lite uppåt).
tc.RIM = ((1.0, 0.76, 0.46), 0.75, (-1.0, 0.0, 0.35))
M = {
    "kimono": tc.toon_material("Kimono", lit=(0.20, 0.19, 0.23), shadow=(0.05, 0.065, 0.1)),
    "kimono_in": tc.toon_material("KimonoInner", lit=(0.13, 0.12, 0.15), shadow=(0.035, 0.045, 0.07)),
    "skin": tc.toon_material("Skin", lit=(1.0, 0.84, 0.66), shadow=(0.72, 0.58, 0.6)),
    "hair": tc.toon_material("Hair", lit=(0.24, 0.17, 0.13), shadow=(0.08, 0.07, 0.1)),
    "hat": tc.toon_material("StrawHat", lit=(0.42, 0.33, 0.22), shadow=(0.11, 0.1, 0.12)),
    "belt": tc.toon_material("Belt", lit=(0.7, 0.45, 0.22), shadow=(0.3, 0.2, 0.17)),
    "metal": tc.toon_material("Metal", lit=(0.78, 0.72, 0.62), shadow=(0.27, 0.31, 0.4),
                              spec=(1.0, 0.97, 0.9), spec_strength=0.5),
    "collar": tc.toon_material("Collar", lit=(0.3, 0.3, 0.34), shadow=(0.12, 0.12, 0.15),
                               spec=(1.0, 0.95, 0.85), spec_strength=0.25),
    "lacquer": tc.toon_material("Lacquer", lit=(0.16, 0.1, 0.09), shadow=(0.06, 0.04, 0.04),
                                spec=(1.0, 0.9, 0.8), spec_strength=0.35),
    "wrap": tc.toon_material("HiltWrap", lit=(0.36, 0.3, 0.26), shadow=(0.14, 0.11, 0.1)),
    "brass": tc.toon_material("Brass", lit=(0.8, 0.62, 0.3), shadow=(0.42, 0.28, 0.14),
                              spec=(1.0, 0.95, 0.7), spec_strength=0.4),
    "tabi": tc.toon_material("Tabi", lit=(0.86, 0.83, 0.78), shadow=(0.55, 0.5, 0.52)),
    "eye": tc.toon_material("Eye", lit=(0.08, 0.05, 0.05), shadow=(0.08, 0.05, 0.05)),
}
OL = 0.022  # konturtjocklek (≈1 px vid 128 px)

# ---------------------------------------------------------------- rigg (tomma pivotpunkter)
root = tc.empty("Root", (0, 0, 0))
hips = tc.empty("Hips", (0, 0, 0.92), root)
torso = tc.empty("TorsoPivot", (0, 0, 0.92), hips)
head = tc.empty("HeadPivot", (0, 0, 1.5), torso)
arm_n = tc.empty("Shoulder_L", (0.0, -0.235, 1.38), torso)   # närmast kameran: metallarmen
elbow_n = tc.empty("Elbow_L", (0.0, -0.235, 1.12), arm_n)
arm_f = tc.empty("Shoulder_R", (0.0, 0.235, 1.38), torso)
elbow_f = tc.empty("Elbow_R", (0.0, 0.235, 1.12), arm_f)
hair_piv = tc.empty("HairStrands", (-0.1, 0, 1.64), head)
legs = {}
for side, y in (("L", -0.085), ("R", 0.085)):
    thigh = tc.empty(f"Thigh_{side}", (0, y, 0.92), hips)
    knee = tc.empty(f"Knee_{side}", (0, y, 0.5), thigh)
    legs[side] = (thigh, knee)


def part(name, bm, mat, piv, outline=OL, **kw):
    ob = tc.mesh_object(name, bm, [M[mat]], outline=outline, **kw)
    tc.attach(ob, piv)
    return ob


# ---------------------------------------------------------------- kropp
part("Torso", tc.lathe([(1.47, 0.08, 0.11), (1.42, 0.15, 0.19), (1.3, 0.16, 0.19),
                        (1.15, 0.15, 0.17), (1.0, 0.15, 0.17)]), "kimono", torso)
# Kimonons V-ringning (mörkare inre lager) syns som en kil framtill.
part("KimonoFold", tc.box((0.02, 0.1, 0.2), (0.15, 0, 1.33)), "kimono_in", torso, outline=0)
part("Belt", tc.lathe([(1.12, 0.165, 0.185), (0.99, 0.168, 0.188)]), "belt", torso)
part("BeltKnot", tc.box((0.05, 0.07, 0.06), (0.17, -0.03, 1.05)), "belt", torso)
skirt = part("Skirt", tc.lathe([(1.02 - 0.8 * i / 9, 0.16 + 0.15 * (i / 9) ** 1.2,
                                 0.18 + 0.12 * (i / 9) ** 1.2, -0.02 * i / 9) for i in range(10)],
                               cap_top=False, cap_bottom=False), "kimono", torso)
part("Collar", tc.lathe([(1.54, 0.062, 0.066), (1.42, 0.075, 0.08)]), "collar", torso)

# ---------------------------------------------------------------- huvud
part("Head", tc.sphere(0.112, (1.0, 0.92, 1.1), (0.01, 0, 1.63)), "skin", head)
part("Jaw", tc.sphere(0.06, (1.0, 0.9, 1.0), (0.06, 0, 1.575)), "skin", head)
part("Nose", tc.cone(0.018, 0.0, 0.04, (0.125, 0, 1.635), 12, Matrix.Rotation(D(90), 4, "Y")),
     "skin", head, outline=0.012)
part("Eye", tc.sphere(0.014, (0.6, 1, 1.3), (0.095, -0.08, 1.648), 10, 8), "eye", head, outline=0)
part("Hair", tc.sphere(0.12, (1.0, 0.98, 1.04), (-0.04, 0, 1.665)), "hair", head)
part("Bangs", tc.cone(0.05, 0.0, 0.11, (0.07, -0.02, 1.68), 10, Matrix.Rotation(D(160), 4, "Y")),
     "hair", head, outline=0.012)
for k, (dz, dy) in enumerate(((0.0, 0.0), (-0.035, -0.05), (-0.03, 0.05))):
    part(f"Strand{k}", tc.cone(0.035, 0.0, 0.17, (-0.17, dy, 1.62 + dz), 10,
                               Matrix.Rotation(D(-100), 4, "Y")), "hair", hair_piv, outline=0.012)
# Vid konformad stråhatt (kasa), något framåtlutad.
hat = tc.empty("HatPivot", (0, 0, 1.72), head)
part("Hat", tc.cone(0.4, 0.0, 0.15, (0, 0, 1.765), 40), "hat", hat)
part("HatKnob", tc.sphere(0.022, (1, 1, 1), (0, 0, 1.84), 10, 8), "hat", hat, outline=0.012)
hat.rotation_euler = (0, D(5), 0)

# ---------------------------------------------------------------- armar
# Vänster (närmast kameran): vid kimonoärm + metallisk underarm och hand.
part("Sleeve_L", tc.lathe([(1.43, 0.075, 0.075, 0.0), (1.1, 0.11, 0.1, -0.02)],
                          cap_bottom=False, offset=(0, -0.235)), "kimono", arm_n)
part("Forearm_L", tc.lathe([(1.13, 0.043, 0.043), (1.0, 0.04, 0.04), (0.985, 0.046, 0.046),
                            (0.97, 0.04, 0.04), (0.87, 0.034, 0.034)], offset=(0, -0.235)), "metal", elbow_n)
part("Hand_L", tc.sphere(0.042, (0.9, 0.75, 1.15), (0.01, -0.235, 0.835)), "metal", elbow_n)
# Höger (bortre): ärm + hand som vilar på svärdsfästet.
part("Sleeve_R", tc.lathe([(1.43, 0.075, 0.075, 0.0), (1.1, 0.11, 0.1, -0.02)],
                          cap_bottom=False, offset=(0, 0.235)), "kimono", arm_f)
part("Forearm_R", tc.lathe([(1.13, 0.04, 0.04), (0.88, 0.034, 0.034)], offset=(0, 0.235)),
     "kimono", elbow_f)
part("Hand_R", tc.sphere(0.04, (1, 0.8, 1.1), (0.0, 0.235, 0.85)), "skin", elbow_f)

# ---------------------------------------------------------------- svärd vid höften
sword = tc.empty("Sword", (0.11, -0.215, 1.03), torso)
X = Matrix.Rotation(D(90), 4, "Y")  # cylinderaxel längs +X
part("Hilt", tc.cone(0.019, 0.017, 0.24, (0.23, -0.215, 1.03), 10, X), "wrap", sword, outline=0.012)
part("Tsuba", tc.cone(0.045, 0.045, 0.012, (0.105, -0.215, 1.03), 16, X), "brass", sword, outline=0.01)
part("Scabbard", tc.cone(0.021, 0.018, 0.74, (-0.27, -0.215, 1.03), 12, X), "lacquer", sword,
     outline=0.012)
sword.rotation_euler = (0, D(-28), 0)

# ---------------------------------------------------------------- ben (hakama) och fötter
for side, (thigh, knee) in legs.items():
    y = -0.085 if side == "L" else 0.085
    part(f"ThighMesh_{side}", tc.lathe([(0.95, 0.1, 0.1), (0.5, 0.088, 0.088)], 16, offset=(0, y)),
         "kimono", thigh)
    part(f"Shin_{side}", tc.lathe([(0.52, 0.086, 0.086), (0.09, 0.097, 0.095)], 16, offset=(0, y)),
         "kimono", knee)
    part(f"Foot_{side}", tc.box((0.2, 0.075, 0.07), (0.06, y, 0.035)), "tabi", knee)

# ---------------------------------------------------------------- mantel (procedurell)
MR, MC = 12, 11  # rader (uppifrån och ned) x kolumner (runt ryggen)


def mantle_coords(t, lift, amp, length=0.95, sail=0.1):
    co = []
    dx, dz = -math.sin(lift), -math.cos(lift)
    nx, nz = dz, -dx
    for r in range(MR):
        v = r / (MR - 1)
        for c in range(MC):
            u = c / (MC - 1)
            phi = D(140) * (u - 0.5)
            tx, ty, tz = -0.03 - 0.13 * math.cos(phi), 0.2 * math.sin(phi), 1.43
            s = v * length
            wave = amp * v ** 1.2 * math.sin(2 * math.pi * (1.1 * v - t) + 2.2 * u)
            billow = sail * math.sin(math.pi * v) * math.cos(phi)
            off = wave + billow
            x = tx + dx * s + nx * off
            z = tz + dz * s + nz * off
            y = ty * (1 + 0.55 * v) + 0.03 * v * math.sin(2 * math.pi * (v - t) + 3 * u)
            co.append((x, y, z))
    return co


import bmesh  # noqa: E402

bm = bmesh.new()
verts = [bm.verts.new(p) for p in mantle_coords(0, D(20), 0.05)]
for r in range(MR - 1):
    for c in range(MC - 1):
        i = r * MC + c
        bm.faces.new((verts[i], verts[i + 1], verts[i + MC + 1], verts[i + MC]))
mantle = part("Mantle", bm, "kimono", torso, thickness=0.014)

skirt_base = [v.co.copy() for v in skirt.data.vertices]


def set_mantle(t, lift, amp, length=0.95, sail=0.1):
    flat = [c for p in mantle_coords(t, lift, amp, length, sail) for c in p]
    mantle.data.vertices.foreach_set("co", flat)
    mantle.data.update()


def set_skirt(t, drift, amp, hem=1.0):
    top, span = 1.02, 0.8
    for v, b in zip(skirt.data.vertices, skirt_base):
        k = min(max((top - b.z) / span, 0.0), 1.0)
        ang = math.atan2(b.y, b.x)
        x = b.x - drift * k * k + amp * k * math.sin(2 * math.pi * t + 3 * k + ang)
        z = top - (top - b.z) * hem
        v.co = (x, b.y, z)
    skirt.data.update()


# ---------------------------------------------------------------- kamera och ljus
cam_data = bpy.data.cameras.new("Cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 2.3
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
cam.location = (-0.12, -6.0, 0.98)
cam.rotation_euler = (D(90), 0, 0)
scene.camera = cam
# Ljuset färdas åt höger, mot kameran och nedåt = sol lågt snett bakom till vänster.
# Ger varmt kantljus på ryggen, hatten och manteln; framsidan ligger i blå skugga.
tc.add_sun((1.0, -0.55, -0.42), color=(1.0, 0.78, 0.5), strength=3.4)


# ---------------------------------------------------------------- poser
def pose(lean=0.0, bob=0.0, near_arm=(0.0, 0.0), far_arm=(-12.0, -40.0),
         legs_rot=((0, 0), (0, 0)), hair=10.0, head_tilt=None, hat_tilt=0.0, sword_tilt=0.0):
    torso.rotation_euler = (0, D(lean), 0)
    hips.location.z = 0.92 + bob
    # Huvudet kompenserar en del av bålens lutning (blicken hålls framåt).
    head.rotation_euler = (0, D(-0.45 * lean if head_tilt is None else head_tilt), 0)
    hat.rotation_euler = (0, D(5 + hat_tilt), 0)
    sword.rotation_euler = (0, D(-28 + sword_tilt), 0)
    arm_n.rotation_euler = (0, D(near_arm[0]), 0)
    elbow_n.rotation_euler = (0, D(near_arm[1]), 0)
    arm_f.rotation_euler = (0, D(far_arm[0]), 0)
    elbow_f.rotation_euler = (0, D(far_arm[1]), 0)
    for (thigh, knee), (a, b) in zip((legs["L"], legs["R"]), legs_rot):
        thigh.rotation_euler = (0, D(a), 0)
        knee.rotation_euler = (0, D(b), 0)
    hair_piv.rotation_euler = (0, D(hair), 0)


def render(path):
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print("Renderade", path)


TAU = 2 * math.pi


def knee_curve(p):
    """Knäböj under ett steg: rakt i isättningen, mest böjt när benet svingas fram."""
    return max(0.0, math.sin(TAU * p + 0.5)) ** 1.2


def stride(p, thigh_amp, knee_lo, knee_hi):
    """Benpar för fas p (0..1). Positivt lår = bakåt (karaktären tittar åt +X)."""
    tl = -thigh_amp * math.cos(TAU * p)
    kl = knee_lo + (knee_hi - knee_lo) * knee_curve(p + 0.5)
    tr = -tl
    kr = knee_lo + (knee_hi - knee_lo) * knee_curve(p)
    return ((tl, kl), (tr, kr))


# Stillastående, 12 bildrutor: lugn andning (bröstkorg och axlar), en aning
# viktförskjutning, och manteln/kjolen/håret rör sig i en mjuk vind.
for i in range(12 if wanted("idle") else 0):
    p = i / 12
    s = math.sin(TAU * p)
    s2 = math.sin(TAU * p * 2 + 0.6)
    pose(lean=0.8 * s, bob=0.007 * s, near_arm=(2.5 * s, -6 - 1.5 * s), far_arm=(-12 + 1.5 * s, -40),
         legs_rot=((0.6 * s, 0.8 + 0.8 * s), (-0.6 * s, 0.8 - 0.8 * s)),
         hair=12 + 5 * s + 3 * s2, head_tilt=-0.8 * s + 0.6 * s2, hat_tilt=0.8 * s2, sword_tilt=0.6 * s)
    set_mantle(p * 2, D(24 + 4 * s + 2 * s2), 0.06)
    set_skirt(p * 2, 0.07 + 0.02 * s, 0.025)
    render(OUT / f"player_idle_{i + 1:02d}.png")

# Lugn löpning/joggning (gångfart), 8 bildrutor: kortare steg, lätt framåtlutning.
for i in range(8 if wanted("walk") else 0):
    p = i / 8
    c2 = math.cos(2 * TAU * p)
    pose(lean=7 + 1.5 * c2, bob=0.022 * (1 - c2) / 2, near_arm=(22 * math.cos(TAU * p), -35),
         far_arm=(-14 - 10 * math.cos(TAU * p), -42), legs_rot=stride(p, 26, 8, 70),
         hair=32 + 8 * math.sin(2 * TAU * p), hat_tilt=-1.5 * c2, sword_tilt=4 * math.sin(2 * TAU * p))
    set_mantle(p * 2, D(46 + 5 * math.sin(2 * TAU * p)), 0.08)
    set_skirt(p * 2, 0.14, 0.035, hem=0.92)
    render(OUT / f"player_walk_{i + 1:02d}.png")

# Spring, 8 bildrutor: djup framåtlutning, långa kliv, manteln fladdrar nästan vågrätt.
for i in range(8 if wanted("run") else 0):
    p = i / 8
    c2 = math.cos(2 * TAU * p)
    pose(lean=14 + 2 * c2, bob=0.045 * (1 - c2) / 2, near_arm=(36 * math.cos(TAU * p), -55),
         far_arm=(-18 - 14 * math.cos(TAU * p), -48), legs_rot=stride(p, 37, 14, 100),
         hair=55 + 9 * math.sin(2 * TAU * p), hat_tilt=-2.5 * c2, sword_tilt=6 * math.sin(2 * TAU * p))
    set_mantle(p * 3, D(68 + 5 * math.sin(2 * TAU * p)), 0.10)
    set_skirt(p * 3, 0.2, 0.045, hem=0.85)
    render(OUT / f"player_run_{i + 1:02d}.png")

# Hopp: på väg upp (tyget släpar nedåt), vändpunkt (tyget svävar), fall (tyget
# blåser uppåt). Två bildrutor var, så att tyget fladdrar även i luften.
AIR = {
    "jump_up": dict(lean=6, bob=0.0, near_arm=(-25, -45), far_arm=(-30, -55),
                    legs_rot=((-42, 70), (18, 95)), hair=-5, hat_tilt=-3,
                    mantle=(12, 0.07), skirt=(0.05, 0.03, 1.0)),
    "jump_apex": dict(lean=3, bob=0.0, near_arm=(-40, -40), far_arm=(-35, -50),
                      legs_rot=((-30, 60), (10, 70)), hair=40, hat_tilt=0,
                      mantle=(55, 0.10), skirt=(0.1, 0.04, 0.92)),
    "fall": dict(lean=-2, bob=0.0, near_arm=(-65, -25), far_arm=(-55, -30),
                 legs_rot=((-16, 12), (12, 30)), hair=95, hat_tilt=4,
                 mantle=(96, 0.11), skirt=(-0.04, 0.05, 0.82)),
    "land": dict(lean=20, bob=-0.13, near_arm=(-20, -60), far_arm=(-25, -60),
                 legs_rot=((-40, 85), (30, 95)), hair=25, hat_tilt=-4,
                 mantle=(38, 0.09), skirt=(0.12, 0.03, 1.0)),
}
for name, a in AIR.items():
    if not wanted(name):
        continue
    frames = 1 if name == "land" else 2
    for k in range(frames):
        t = k / 2
        wob = 1 if k == 0 else -1
        pose(lean=a["lean"], bob=a["bob"], near_arm=a["near_arm"], far_arm=a["far_arm"],
             legs_rot=a["legs_rot"], hair=a["hair"] + 6 * wob, hat_tilt=a["hat_tilt"],
             sword_tilt=3 * wob)
        set_mantle(t, D(a["mantle"][0] + 4 * wob), a["mantle"][1])
        set_skirt(t, *a["skirt"])
        render(OUT / f"player_{name}_{k + 1:02d}.png")

# Glidflyg, 4 bildrutor: kroppen lutar framåt, armarna håller kappan utspänd
# bakom ryggen som ett segel som fångar vinden; benen hänger bakåt.
for i in range(4 if wanted("glide") else 0):
    p = i / 4
    s = math.sin(TAU * p)
    pose(lean=6 + 1.0 * s, bob=0.0, near_arm=(-128 + 4 * s, -8), far_arm=(-118 - 4 * s, -14),
         legs_rot=((10 + 4 * s, 34), (24 - 4 * s, 52)), hair=80 + 6 * s, head_tilt=-4,
         hat_tilt=-4, sword_tilt=3 * s)
    set_mantle(p, D(108 + 3 * s), 0.06, length=0.95, sail=0.34)
    set_skirt(p, -0.02, 0.05, hem=0.84)
    render(OUT / f"player_glide_{i + 1:02d}.png")

# Spara en .blend i vilopose för vidare arbete.
pose(near_arm=(0, -6), hair=12)
set_mantle(0, D(24), 0.06)
set_skirt(0, 0.07, 0.025)
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "character.blend"))
