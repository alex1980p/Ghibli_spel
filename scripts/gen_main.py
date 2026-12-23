"""Genererar kapitlens scener. Kör:  python3 scripts/gen_main.py  (alla) eller … kap2 (ett).

Grundvärdena nedan är kapitel 1 (main.tscn). Andra kapitel har en egen fil,
scripts/kapitel/<id>.py, som anger det som skiljer: samma namn som konstanterna här."""
import json, pathlib, runpy, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
CHAPTER = sys.argv[1] if len(sys.argv) > 1 else ""
if not CHAPTER:                         # utan argument: bygg alla kapitel
    for c in ["kap1"] + sorted(f.stem for f in (HERE / "kapitel").glob("kap*.py")):
        subprocess.run([sys.executable, __file__, c], check=True)
    sys.exit()
OVER = {} if CHAPTER == "kap1" else runpy.run_path(str(HERE / "kapitel" / f"{CHAPTER}.py"))


def C(name, default):
    """Kapitlets eget värde om det finns, annars kapitel 1:s."""
    return OVER.get(name, default)


SCENE = C("SCENE", "main.tscn")
GROUND_Y = 905          # asfaltytan i ground_road.png
VERGE_Y = 812           # där rekvisita står (grusrenen bakom vägen)
# Moln på tre djup. (textur-id, x, y, skala_x, skala_y, spegla, opacitet)
CLOUD_LAYERS = C("CLOUD_LAYERS", {
    # Bortom bergen: små (långt bort), lågt mot horisonten, delvis dolda bakom
    # bergskammarna, disiga undersidor.
    "CloudsFar": {"speed": 0.04, "mat": "CloudFar", "clouds": [
        ("cloud_a", 150, 110, 0.30, 0.30, False, 1.0), ("cloud_b", 1250, 170, 0.26, 0.26, False, 1.0),
        ("cloud_c", 2150, 210, 0.34, 0.34, True, 1.0), ("cloud_a", 2900, 150, 0.25, 0.25, True, 1.0),
        ("cloud_c", 3500, 225, 0.26, 0.26, False, 1.0),
    ]},
    # Framför bergen: bara lite större än de bortre (moln är enorma och även de
    # "närmare" ligger flera km bort), högt på himlen; undersidan når precis ner
    # till bergskammarna.
    "CloudsNear": {"speed": 0.2, "mat": "CloudNear", "clouds": [
        ("cloud_a", 700, -60, 0.42, 0.42, False, 1.0), ("cloud_c", 1900, 90, 0.5, 0.5, False, 1.0),
        ("cloud_b", 2650, 40, 0.38, 0.38, True, 1.0),
    ]},
})
# Texturhöjder (px) och gåbara ovansidor per textur: (x0, x1 som andel av bredden, y i px).
TEX_W = C("TEX_W", {"shelter": 1108, "vending": 463, "tree": 1189, "bush1": 480, "bush2": 591, "bush3": 592})
TEX_H = C("TEX_H", {"shelter": 685, "vending": 779, "tree": 994, "bush1": 214, "bush2": 209, "bush3": 188})
SURFACES = C("SURFACES", {
    "shelter": [(0.03, 0.97, 10)],          # plåttaket
    "vending": [(0.04, 0.96, 10)],          # automatens tak
    "tree": [(0.10, 0.85, 420)],              # mitt i kronan (toppen ligger ovanför skärmen)
    "bush1": [(0.20, 0.75, 34)],
    "bush2": [(0.15, 0.70, 34)],
    "bush3": [(0.20, 0.85, 34)],
})
# Var objektens fot står: busskur och automat på grusrenen, träd en bit bakom.
BASE = C("BASE", {"shelter": VERGE_Y + 3, "vending": VERGE_Y, "tree": VERGE_Y - 22,
        "bush1": VERGE_Y - 8, "bush2": VERGE_Y - 8, "bush3": VERGE_Y - 8})
Z = C("Z", {"tree": -2})

# Skala: busskuren är referensen (bänken 0,45 m -> ~158 skärmpixlar per meter).
# Automat 1,83 m, träd ~5 m, spelaren ~1,75 m.
# Banan: (namn, textur, x, skala, spegla, gåbar?). Varje kluster är en trappa
# från vägen: buske -> automat -> tak/trädkrona. Max stigning per hopp ~260 px
# (spelaren når ~415 px gående och ~490 px springande).
SHELTER = (250, 0.75)
VENDING = (1150, 0.38)
LEVEL_END = C("LEVEL_END", 17300)
CAMERA_RISE = C("CAMERA_RISE", 420)
LEVEL = C("LEVEL", [
    ("BushStart", "bush2", 60, 0.6, False, False),
    # Start: buske -> automat -> busskurens tak, och vidare upp i trädet.
    ("Shelter", "shelter", SHELTER[0], SHELTER[1], False, True),
    ("Vending", "vending", VENDING[0], VENDING[1], False, True),
    ("BushA", "bush1", 1330, 0.7, False, True),
    ("TreeA", "tree", 1500, 0.82, False, True),
    # B: buske -> automat -> träd.
    ("BushB", "bush3", 3200, 0.7, False, True),
    ("VendingB", "vending", 3620, 0.38, False, True),
    ("TreeB", "tree", 3750, 0.82, False, True),
    ("BushB2", "bush1", 4700, 0.55, True, False),
    # C: mellanhållplats med träd bakom.
    ("BushC", "bush2", 5600, 0.7, False, True),
    ("VendingC", "vending", 6000, 0.38, False, True),
    ("ShelterC", "shelter", 6230, 0.75, False, True),
    ("TreeC", "tree", 7350, 0.82, False, True),
    ("BushC2", "bush3", 8300, 0.55, True, False),
    # D
    ("BushD", "bush1", 9200, 0.7, False, True),
    ("VendingD", "vending", 9500, 0.38, False, True),
    ("TreeD", "tree", 9700, 0.82, False, True),
    ("BushD2", "bush3", 10600, 0.6, True, False),
    # Glidluckan: öppen väg efter träd D där vindklocka 2 svävar högt upp.
    # Ingen avsats ligger så nära att den nås med ett vanligt hopp.
    # E: två buskar, två automater i rad, träd.
    ("BushE", "bush2", 12650, 0.6, False, True),
    ("BushE2", "bush3", 12950, 0.75, False, True),
    ("VendingE", "vending", 13400, 0.38, False, True),
    ("VendingE2", "vending", 13580, 0.38, False, True),
    ("TreeE", "tree", 13800, 0.82, False, True),
    # Slut: hållplatsen vid målet.
    ("BushF", "bush1", 15100, 0.7, False, True),
    ("VendingF", "vending", 15400, 0.38, False, True),
    ("EndShelter", "shelter", 15630, 0.75, False, True),
    ("BushF2", "bush2", 16800, 0.6, True, False),
])


# Solkatter: lövskugga på marken under varje träd (kronan ~5-94 % av bredden).
# Låg sol från vänster -> skuggan förskjuts lite åt höger.
DAPPLE_Y0, DAPPLE_Y1 = 778, 952


def tree_shade(x, sc, tex="tree"):
    w = TEX_W[tex] * sc
    cx = x + w * 0.5
    half = w * 0.46
    return cx, cx + 40 - half, cx + 40 + half


def dapple_mats():
    out = ""
    for name, tex, x, sc, flip, walk in LEVEL:
        if tex.startswith("tree"):
            cx, l, r = tree_shade(x, sc, tex)
            out += f'''[sub_resource type="ShaderMaterial" id="Dapple_{name}"]
shader = ExtResource("dapple")
shader_parameter/tree_x = {cx:.1f}
shader_parameter/ground_y = 860.0

'''
    return out


def dapple_nodes():
    out = '''[node name="Dapples" type="Node2D" parent="."]
z_index = -5

'''
    for name, tex, x, sc, flip, walk in LEVEL:
        if tex.startswith("tree"):
            cx, l, r = tree_shade(x, sc, tex)
            out += f'''[node name="{name}" type="ColorRect" parent="Dapples"]
material = SubResource("Dapple_{name}")
offset_left = {l:.0f}.0
offset_top = {DAPPLE_Y0}.0
offset_right = {r:.0f}.0
offset_bottom = {DAPPLE_Y1}.0
mouse_filter = 2

'''
    return out


PROP_MAT = C("PROP_MAT", {})


def prop(name, tex, x, sc, flip):
    y = BASE[tex] - round(TEX_H[tex] * sc)
    kind = "tree" if tex.startswith("tree") else ("bush" if tex.startswith("bush") else None)
    mat = f'material = SubResource("Foliage_{kind}")\n' if kind else 'material = SubResource("ShadowProp")\n'
    if tex in PROP_MAT:
        mat = f'material = SubResource("{PROP_MAT[tex]}")\n'
    return f'''[node name="{name}" type="Sprite2D" parent="Scenery"]
{mat}z_index = {Z.get(tex, -1)}
position = Vector2({x}, {y})
scale = Vector2({sc}, {sc})
texture = ExtResource("{tex}")
centered = false
flip_h = {str(flip).lower()}
'''


def ledges(name, tex, x, sc, flip):
    """Envägsavsatser (hoppa upp underifrån, landa ovanpå) på objektets ovansida."""
    top = BASE[tex] - TEX_H[tex] * sc
    w = TEX_W[tex] * sc
    out = []
    for k, (x0, x1, y) in enumerate(SURFACES[tex]):
        if flip:
            x0, x1 = 1 - x1, 1 - x0
        left, right, surf = x + x0 * w, x + x1 * w, top + y * sc
        out.append((f"{name}Ledge{k + 1}", (left + right) / 2, surf, right - left))
    return out


scenery = "\n".join(prop(n, t, x, sc, f) for (n, t, x, sc, f, _) in LEVEL)
LEDGES = [l for (n, t, x, sc, f, walk) in LEVEL if walk for l in ledges(n, t, x, sc, f)]
ledge_subres = "\n".join(f'''[sub_resource type="RectangleShape2D" id="{n}Shape"]
size = Vector2({w:.0f}, 20)
''' for (n, cx, y, w) in LEDGES)
ledge_nodes = "\n".join(f'''[node name="{n}" type="StaticBody2D" parent="Ledges"]
position = Vector2({cx:.0f}, {y:.0f})

[node name="Shape" type="CollisionShape2D" parent="Ledges/{n}"]
position = Vector2(0, 10)
shape = SubResource("{n}Shape")
one_way_collision = true
''' for (n, cx, y, w) in LEDGES)

# ---------------------------------------------------------------- spelinnehåll
# Hållplatsskyltar = kontrollpunkter (x, namn, aktiv från början).
STOPS = C("STOPS", [(200, "Risfälten", True), (4300, "Tegelbruket", False), (6120, "Gamla skolan", False),
         (10950, "Lönnbacken", False), (16520, "Byvägen", False)])
STOP_Y = 850
GOAL_X = C("GOAL_X", 16580)          # kapitlet är klart när spelaren passerar hit
# Vindklockor: (x, y, gömd i lövverk?). Se docs/speldesign.md.
# 1: syns från start, nås från busskurens tak (klättra).
# 2: högt i luften mellan träd C och D – kräver glidflyg från trädkronan.
# 3: gömd i krona E, syns bara som glimtar och hörs.
CHIMES = C("CHIMES", [(110, 150, False), (11700, 110, False), (14430, 190, True)])


def ledge_named(prefix):
    return [l for l in LEDGES if l[0].startswith(prefix)][0]


def seed_points():
    pts = []
    # Några på marken vid starten, för att lära ut att de plockas.
    pts += [(780 + 95 * i, 830) for i in range(4)]
    # Längs alla gåbara avsatser (lönar sig att klättra).
    for (n, cx, y, w) in LEDGES:
        k = max(2, min(5, int(w // 115)))
        pts += [(cx - (k - 1) * 55 + i * 110, y - 85) for i in range(k)]
    # Hoppbågar över vägen mellan klustren.
    import math
    for x0 in C("ROAD_ARCS", [2250, 4850, 8350, 14650]):
        pts += [(x0 + i * 120, 830 - 300 * math.sin(math.pi * i / 4)) for i in range(5)]
    # Glidstråk efter klocka 2, ner mot buskarna.
    pts += GLIDE_TRAIL + C("EXTRA_SEEDS", [])
    return pts


GLIDE_TRAIL = C("GLIDE_TRAIL", [(11860, 170), (12010, 240), (12160, 310), (12310, 380)])


def gameplay_nodes():
    out = '[node name="Gameplay" type="Node2D" parent="."]\n\n[node name="Stops" type="Node2D" parent="Gameplay"]\n\n'
    for k, (x, name, active) in enumerate(STOPS):
        out += f'''[node name="Stop{k + 1}" type="Node2D" parent="Gameplay/Stops"]
position = Vector2({x}, {STOP_Y})
script = ExtResource("stop")
stop_name = "{name}"
active = {str(active).lower()}

'''
    out += '[node name="Chimes" type="Node2D" parent="Gameplay"]\n\n'
    for k, (x, y, hidden) in enumerate(CHIMES):
        out += f'''[node name="Chime{k + 1}" type="Node2D" parent="Gameplay/Chimes"]
position = Vector2({x}, {y})
script = ExtResource("chime")
index = {k}
hidden_in_foliage = {str(hidden).lower()}

'''
    pts = ", ".join(f"{x:.0f}, {y:.0f}" for x, y in seed_points())
    out += f'''[node name="Seeds" type="Node2D" parent="Gameplay"]
z_index = 1
script = ExtResource("seeds")
points = PackedVector2Array({pts})

'''
    return out


sh_x, sh_s = SHELTER
v_x, v_s = VENDING
SHELTER_TOP = VERGE_Y + 3 - round(TEX_H.get("shelter", 685) * sh_s)
SH_W = round(1108 * sh_s)
V_TOP = VERGE_Y - round(TEX_H.get("vending", 779) * v_s)
VENDING_LIGHT = (v_x + round(463 * v_s / 2), V_TOP + round(779 * v_s * 0.28))
SHAFT = [(sh_x + 0.20 * SH_W, SHELTER_TOP + 140), (sh_x + 0.36 * SH_W, SHELTER_TOP + 140),
         (sh_x + 0.74 * SH_W, VERGE_Y - 40), (sh_x + 0.52 * SH_W, VERGE_Y - 40)]
SHAFT_STR = ", ".join(f"{x:.0f}, {y:.0f}" for x, y in SHAFT)
DUST = (sh_x + 0.48 * SH_W, (SHELTER_TOP + VERGE_Y) / 2)

CLOUD_TINT = C("CLOUD_TINT", "1, 1, 1")


def cloud_layer(name):
    cfg = CLOUD_LAYERS[name]
    nodes = "\n".join(f'''[node name="Cloud{k+1}" type="Sprite2D" parent="Background/{name}"]
modulate = Color({CLOUD_TINT}, {a})
material = SubResource("{cfg["mat"]}")
position = Vector2({x}, {y})
scale = Vector2({sx}, {sy})
texture = ExtResource("{t}")
centered = false
flip_h = {str(f).lower()}
''' for k, (t, x, y, sx, sy, f, a) in enumerate(cfg["clouds"]))
    return f'''[node name="{name}" type="ParallaxLayer" parent="Background"]
motion_scale = Vector2({cfg["speed"]}, 0.1)
motion_mirroring = Vector2(3840, 0)

{nodes}'''


# Parallaxfarter: lagom stora steg mellan grannlager så att inget lager
# "glider" tydligt över ett annat. Vägen (1.0) följer spelvärlden.
SPEED = C("SPEED", {"sky": 0.02, "clouds": 0.06, "mountains": 0.12, "treeline": 0.3,
         "rice": 0.5, "rice_near": 0.78, "road": 1.0})
HAZE = C("HAZE", "Color(0.72, 0.83, 0.92, 1)")
# Djupmaterial per lager: (haze_top, haze_bottom, haze_y0, haze_y1, desat, near_y0, near_y1)
DEPTH = C("DEPTH", {
    "Mountains": (0.10, 0.22, 0.40, 0.70, 0.05, 2.0, 2.0),
    "Treeline": (0.20, 0.10, 0.40, 0.70, 0.06, 2.0, 2.0),
    "Ricefields": (0.14, 0.0, 0.47, 0.60, 0.0, 0.50, 0.57),
    "Road": (0.0, 0.0, 0.0, 1.0, 0.0, 2.0, 2.0),
})
# Vind per lager: (sway_px, sway_base, sway_top, sheen). sway_base/top i UV.y:
# där strånas rötter resp. toppar sitter. Vägrenens gräs i ground_road.png
# sitter mellan rad ~610 (toppar) och ~780 (rötter).
WIND = C("WIND", {
    "Treeline": (1.5, 0.70, 0.40, 0.04),
    "Ricefields": (2.0, 0.62, 0.47, 0.18),
    "Road": (12.0, 0.725, 0.565, 0.06),
})
# Molnskuggor per lager: (styrka, drift px/s i lagrets koordinater).
# Långt bort glider skuggorna långsammare och syns svagare.
SHADOW = C("SHADOW", {"Mountains": (0.7, 14.0), "Treeline": (0.9, 30.0), "Ricefields": (1.0, 45.0), "Road": (1.0, 70.0)})
# Träd och buskar: (bend_px, flutter_px, flutter_speed, bend_curve, margin_px)
FOLIAGE = C("FOLIAGE", {"tree": (18.0, 5.0, 0.8, 1.8, 34.0), "bush": (14.0, 6.0, 1.4, 1.3, 26.0)})


def depth_mat(name):
    ht, hb, y0, y1, ds, n0, n1 = DEPTH[name]
    return f'''[sub_resource type="ShaderMaterial" id="{name}Depth"]
shader = ExtResource("depth")
shader_parameter/haze_color = {HAZE}
shader_parameter/haze_top = {ht}
shader_parameter/haze_bottom = {hb}
shader_parameter/haze_y0 = {y0}
shader_parameter/haze_y1 = {y1}
shader_parameter/desaturate = {ds}
shader_parameter/near_y0 = {n0}
shader_parameter/near_y1 = {n1}
shader_parameter/near_shift = 0.0
''' + ("" if name not in WIND else
        "shader_parameter/sway_px = {}\nshader_parameter/sway_base = {}\n"
        "shader_parameter/sway_top = {}\nshader_parameter/sheen = {}\n".format(*WIND[name])) + ("" if name not in SHADOW else
        "shader_parameter/shadow_amount = {}\nshader_parameter/shadow_drift = {}\n".format(*SHADOW[name]))


def foliage_mat(kind):
    b, f, sp, cu, m = FOLIAGE[kind]
    return f'''[sub_resource type="ShaderMaterial" id="Foliage_{kind}"]
shader = ExtResource("foliage")
shader_parameter/bend_px = {b}
shader_parameter/flutter_px = {f}
shader_parameter/flutter_speed = {sp}
shader_parameter/bend_curve = {cu}
shader_parameter/margin_px = {m}
shader_parameter/shadow_amount = 1.0
shader_parameter/shadow_drift = {SHADOW["Road"][1]}
shader_parameter/ground_y = {VERGE_Y}.0
'''


SHADOW_PROP = f'''[sub_resource type="ShaderMaterial" id="ShadowProp"]
shader = ExtResource("receiver")
shader_parameter/shadow_amount = 1.0
shader_parameter/shadow_drift = {SHADOW["Road"][1]}
shader_parameter/ground_y = {VERGE_Y}.0
{C("PROP_PARAMS", "")}'''


# Bergen tonas mot himlens blå vid horisonten (inte mjölkvitt), så att de inte
# ser dimmigare ut än molnen bakom dem.
HAZE_COLOR = C("HAZE_COLOR", {"Mountains": "Color(0.56, 0.72, 0.88, 1)"})
depth_subres = SHADOW_PROP + "\n" + "\n".join(foliage_mat(k) for k in FOLIAGE) + "\n" + "\n".join(depth_mat(n) for n in DEPTH).replace(
    'id="MountainsDepth"]\nshader = ExtResource("depth")\nshader_parameter/haze_color = ' + HAZE,
    'id="MountainsDepth"]\nshader = ExtResource("depth")\nshader_parameter/haze_color = ' + HAZE_COLOR["Mountains"])
# Molnen ligger bakom bergen: deras nedre del (närmast horisonten) tonas mot dis
# så att de läses som längre bort än bergskammarna.
CLOUD_HAZE = C("CLOUD_HAZE", "Color(0.74, 0.84, 0.94, 1)")
depth_subres += f'''
[sub_resource type="ShaderMaterial" id="CloudFar"]
shader = ExtResource("depth")
shader_parameter/haze_color = {CLOUD_HAZE}
shader_parameter/haze_top = 0.08
shader_parameter/haze_bottom = 0.48
shader_parameter/haze_y0 = 0.3
shader_parameter/haze_y1 = 1.0
shader_parameter/desaturate = 0.1
shader_parameter/near_y0 = 2.0
shader_parameter/near_y1 = 2.0
shader_parameter/near_shift = 0.0
shader_parameter/fade_y0 = 0.5
shader_parameter/fade_y1 = 1.0
shader_parameter/fade_wobble = 0.06

[sub_resource type="ShaderMaterial" id="CloudNear"]
shader = ExtResource("depth")
shader_parameter/haze_color = {CLOUD_HAZE}
shader_parameter/haze_top = 0.0
shader_parameter/haze_bottom = 0.12
shader_parameter/haze_y0 = 0.5
shader_parameter/haze_y1 = 1.0
shader_parameter/desaturate = 0.0
shader_parameter/near_y0 = 2.0
shader_parameter/near_y1 = 2.0
shader_parameter/near_shift = 0.0
shader_parameter/fade_y0 = 0.58
shader_parameter/fade_y1 = 1.0
shader_parameter/fade_wobble = 0.06
'''


def mist(name, y, h, alpha):
    """Svag horisontslöja: ligger fast på skärmen (den är jämn i x-led)."""
    return f'''[node name="{name}" type="ParallaxLayer" parent="Background"]
motion_scale = Vector2(0, 0)

[node name="Band" type="TextureRect" parent="Background/{name}"]
modulate = Color(1, 1, 1, {alpha})
offset_left = -400.0
offset_top = {y}.0
offset_right = 2320.0
offset_bottom = {y + h}.0
texture = SubResource("MistTex")
expand_mode = 1
mouse_filter = 2
'''


# Hur mycket varje lager följer kameran i höjdled (när den lyfter vid höga hopp).
Y_MOTION = C("Y_MOTION", {"Sky": 0.04, "Mountains": 0.2, "Treeline": 0.4, "Ricefields": 0.6, "Road": 1.0})


# tex: en bild (läggs två gånger: en räcker inte på skärmar bredare än 1920) eller en lista
# [(bild, bredd), …] som läggs efter varandra innan lagret börjar om.
def layer(name, scale, tex, pos="Vector2(0, 0)"):
    mat = f'material = SubResource("{name}Depth")\n' if name in DEPTH else ""
    parts = [(tex, 1920)] * 2 if isinstance(tex, str) else tex
    out, x = [], 0
    for i, (t, w) in enumerate(parts):
        out.append(f'''[node name="Sprite2D{i + 1 if i else ""}" type="Sprite2D" parent="Background/{name}"]
{mat}position = {pos.replace("Vector2(0,", f"Vector2({x},")}
texture = ExtResource("{t}")
centered = false
''')
        x += w
    return f'''[node name="{name}" type="ParallaxLayer" parent="Background"]
motion_scale = Vector2({scale}, {Y_MOTION[name]})
motion_mirroring = Vector2({x}, 0)

''' + "\n".join(out)

def radial(id_, size, stops, colors):
    return f'''[sub_resource type="Gradient" id="{id_}Grad"]
offsets = PackedFloat32Array({stops})
colors = PackedColorArray({colors})

[sub_resource type="GradientTexture2D" id="{id_}"]
gradient = SubResource("{id_}Grad")
width = {size}
height = {size}
fill = 1
fill_from = Vector2(0.5, 0.5)
fill_to = Vector2(1, 0.5)
'''

TEXTURES = C("TEXTURES", {
    "sky": "assets/sprites/v2/bg_sky.png",
    "cloud_a": "assets/sprites/v2/clouds/cloud_a.png",
    "cloud_b": "assets/sprites/v2/clouds/cloud_b.png",
    "cloud_c": "assets/sprites/v2/clouds/cloud_c.png",
    "mountains": "assets/sprites/v2/bg_mountains.png",
    "treeline": "assets/sprites/v2/mid_treeline.png",
    "rice": "assets/sprites/v2/mid_ricefields.png",
    "road": "assets/sprites/v2/ground_road.png",
    "shelter": "assets/sprites/v2/props/prop_shelter.png",
    "vending": "assets/sprites/v2/props/prop_vending.png",
    "tree": "assets/sprites/v2/props/prop_tree.png",
    "bush1": "assets/sprites/v2/props/bush_1.png",
    "bush2": "assets/sprites/v2/props/bush_2.png",
    "bush3": "assets/sprites/v2/props/bush_3.png",
    "grass": "assets/sprites/seamless/fg_grass.png",
})
tex_res = "\n".join(f'[ext_resource type="Texture2D" path="res://{q}" id="{i}"]' for i, q in TEXTURES.items())

# Det som bara finns i kapitel 1: ljusstråket i busskuren och automatens sken.
CHAPTER_NODES = f'''[node name="ShelterShaft" type="Polygon2D" parent="."]
z_index = -1
material = SubResource("ShaftMat")
polygon = PackedVector2Array({SHAFT_STR})
uv = PackedVector2Array(0, 0, 1, 0, 1, 1, 0, 1)

[node name="ShaftDust" type="GPUParticles2D" parent="."]
z_index = -1
material = SubResource("AddBlend")
position = Vector2({DUST[0]:.0f}, {DUST[1]:.0f})
amount = 40
process_material = SubResource("ShaftDustProcess")
texture = SubResource("DotTexture")
lifetime = 9.0
preprocess = 9.0

[node name="VendingLight" type="PointLight2D" parent="."]
position = Vector2{VENDING_LIGHT}
color = Color(0.93, 0.97, 1, 1)
energy = 1.1
texture = SubResource("LightTexture")
texture_scale = 1.6

'''
chapter_nodes = C("CHAPTER_NODES", CHAPTER_NODES)
if CHAPTER == "kap1":
    mid_layers = "\n".join([layer("Treeline", SPEED["treeline"], "treeline", "Vector2(0, -70)"), mist("MistNear", 480, 110, 0.22),
                            layer("Ricefields", SPEED["rice"], "rice", "Vector2(0, 20)"), layer("Road", SPEED["road"], "road")])
else:
    mid_layers = "\n".join(mist(*l[1:]) if l[0] == "mist" else layer(*l) for l in OVER["MID_LAYERS"])
MIST = C("MIST_COLOR", "0.85, 0.91, 0.97")
SHADER_PARAMS = C("SHADER_PARAMS", {})


def params(name):
    return "".join(f"shader_parameter/{k} = {v}\n" for k, v in SHADER_PARAMS.get(name, {}).items())


s = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://main.gd" id="main"]
[ext_resource type="Script" path="res://bird_flock.gd" id="birds"]
[ext_resource type="Script" path="res://ambient_life.gd" id="life"]
[ext_resource type="Script" path="res://player_fx.gd" id="playerfx"]
[ext_resource type="Script" path="res://music.gd" id="music"]
[ext_resource type="Script" path="res://touch_controls.gd" id="touch"]
[ext_resource type="Script" path="res://gameplay/flow.gd" id="flow"]
[ext_resource type="Script" path="res://gameplay/seeds.gd" id="seeds"]
[ext_resource type="Script" path="res://gameplay/chime.gd" id="chime"]
[ext_resource type="Script" path="res://gameplay/checkpoint.gd" id="stop"]
[ext_resource type="Script" path="res://gameplay/companion.gd" id="companion"]
[ext_resource type="AudioStream" path="res://audio/Flying Downhill 2.mp3" id="bgm"]
{tex_res}
[ext_resource type="Shader" path="res://shaders/sun_rays.gdshader" id="rays"]
[ext_resource type="Shader" path="res://shaders/light_shaft.gdshader" id="shaft"]
[ext_resource type="Shader" path="res://shaders/dapple_ground.gdshader" id="dapple"]
[ext_resource type="Shader" path="res://shaders/heat_haze.gdshader" id="haze"]
[ext_resource type="Shader" path="res://shaders/grass_sway.gdshader" id="sway"]
[ext_resource type="Shader" path="res://shaders/color_grade.gdshader" id="grade"]
[ext_resource type="Shader" path="res://shaders/depth_layer.gdshader" id="depth"]
[ext_resource type="Shader" path="res://shaders/foliage_sway.gdshader" id="foliage"]
[ext_resource type="Shader" path="res://shaders/shadow_receiver.gdshader" id="receiver"]
[ext_resource type="PackedScene" path="res://player.tscn" id="player"]

{C("EXTRA_RES", "")}[sub_resource type="Environment" id="Env"]
background_mode = 3
glow_enabled = true
glow_levels/1 = 0.0
glow_levels/2 = 0.6
glow_levels/3 = 1.0
glow_levels/4 = 0.8
glow_levels/5 = 0.6
glow_intensity = 0.55
glow_strength = 1.0
glow_bloom = 0.04
glow_blend_mode = 1
glow_hdr_threshold = 0.85

{depth_subres}
[sub_resource type="Gradient" id="MistGrad"]
offsets = PackedFloat32Array(0, 0.5, 1)
colors = PackedColorArray({MIST}, 0, {MIST}, 1, {MIST}, 0)

[sub_resource type="GradientTexture2D" id="MistTex"]
gradient = SubResource("MistGrad")
width = 8
height = 128
fill_from = Vector2(0, 0)
fill_to = Vector2(0, 1)

[sub_resource type="ShaderMaterial" id="SunRaysMat"]
shader = ExtResource("rays")
{params("rays")}
[sub_resource type="ShaderMaterial" id="ShaftMat"]
shader = ExtResource("shaft")

[sub_resource type="ShaderMaterial" id="SwayMat"]
shader = ExtResource("sway")

[sub_resource type="ShaderMaterial" id="GradeMat"]
shader = ExtResource("grade")
{params("grade")}
[sub_resource type="ShaderMaterial" id="HazeMat"]
shader = ExtResource("haze")

{dapple_mats()}
{radial("LightTexture", 512, "0, 0.35, 1", "1, 1, 1, 1, 1, 1, 1, 0.45, 1, 1, 1, 0")}
{radial("DotTexture", 24, "0, 0.4, 1", "1, 1, 1, 1, 1, 1, 1, 0.5, 1, 1, 1, 0")}
[sub_resource type="WorldBoundaryShape2D" id="GroundShape"]
normal = Vector2(0, -1)

[sub_resource type="WorldBoundaryShape2D" id="LeftWallShape"]
normal = Vector2(1, 0)

[sub_resource type="WorldBoundaryShape2D" id="RightWallShape"]
normal = Vector2(-1, 0)

[sub_resource type="Gradient" id="SparkleGrad"]
offsets = PackedFloat32Array(0, 0.12, 0.24, 0.36, 0.5, 0.62, 0.76, 0.88, 1)
colors = PackedColorArray(1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0.35, 1, 1, 1, 1, 1, 1, 1, 0.45, 1, 1, 1, 1, 1, 1, 1, 0.4, 1, 1, 1, 0.9, 1, 1, 1, 0)

[sub_resource type="GradientTexture1D" id="SparkleTex"]
gradient = SubResource("SparkleGrad")

[sub_resource type="ParticleProcessMaterial" id="PollenProcess"]
particle_flag_disable_z = true
emission_shape = 3
emission_box_extents = Vector3(1150, 620, 1)
direction = Vector3(1, -0.2, 0)
spread = 180.0
initial_velocity_min = 6.0
initial_velocity_max = 24.0
gravity = Vector3(5, -6, 0)
scale_min = 0.35
scale_max = 1.1
color = Color(1.3, 1.05, 0.6, 0.9)
color_ramp = SubResource("SparkleTex")
hue_variation_min = -0.03
hue_variation_max = 0.03
turbulence_enabled = true
turbulence_noise_strength = 2.0
turbulence_noise_scale = 6.0
turbulence_influence_min = 0.04
turbulence_influence_max = 0.12

[sub_resource type="ParticleProcessMaterial" id="ShaftDustProcess"]
particle_flag_disable_z = true
emission_shape = 3
emission_box_extents = Vector3(150, 190, 1)
direction = Vector3(0.3, 1, 0)
spread = 180.0
initial_velocity_min = 2.0
initial_velocity_max = 9.0
gravity = Vector3(0, 1.5, 0)
scale_min = 0.12
scale_max = 0.35
color = Color(1.4, 1.15, 0.75, 0.9)
color_ramp = SubResource("SparkleTex")
turbulence_enabled = true
turbulence_noise_strength = 1.5
turbulence_noise_scale = 3.0
turbulence_influence_min = 0.05
turbulence_influence_max = 0.15

[sub_resource type="CanvasItemMaterial" id="AddBlend"]
blend_mode = 1

{ledge_subres}
[node name="Main" type="Node2D"]
script = ExtResource("main")
level_end = {LEVEL_END}.0
camera_rise = {CAMERA_RISE}

[node name="WorldEnvironment" type="WorldEnvironment" parent="."]
environment = SubResource("Env")

[node name="Background" type="ParallaxBackground" parent="."]

{layer("Sky", SPEED["sky"], "sky", C("SKY_POS", "Vector2(0, 0)"))}
{cloud_layer("CloudsFar")}
{layer("Mountains", SPEED["mountains"], "mountains", C("MOUNTAINS_POS", "Vector2(0, -150)"))}
{mist("MistFar", 430, 130, 0.16)}
{cloud_layer("CloudsNear")}
[node name="Birds" type="ParallaxLayer" parent="Background"]
motion_scale = Vector2(0, 0)

[node name="Flocks" type="Node2D" parent="Background/Birds"]
script = ExtResource("birds")

[node name="SunRays" type="ParallaxLayer" parent="Background"]
motion_scale = Vector2(0, 0)

[node name="ColorRect" type="ColorRect" parent="Background/SunRays"]
material = SubResource("SunRaysMat")
offset_left = -400.0
offset_right = 2320.0
offset_bottom = 1080.0
mouse_filter = 2

{mid_layers}
{dapple_nodes()}[node name="Scenery" type="Node2D" parent="."]

{scenery}
{chapter_nodes}[node name="Ground" type="StaticBody2D" parent="."]
position = Vector2(0, {GROUND_Y})

[node name="Path" type="CollisionShape2D" parent="Ground"]
shape = SubResource("GroundShape")

[node name="LeftWall" type="CollisionShape2D" parent="Ground"]
shape = SubResource("LeftWallShape")

[node name="RightWall" type="CollisionShape2D" parent="Ground"]
position = Vector2({LEVEL_END}, 0)
shape = SubResource("RightWallShape")

[node name="Ledges" type="Node2D" parent="."]

{ledge_nodes}
{gameplay_nodes()}{C("GAMEPLAY_EXTRA", "")}[node name="AmbientLife" type="Node2D" parent="."]
script = ExtResource("life")

[node name="Player" parent="." instance=ExtResource("player")]
position = Vector2(560, {GROUND_Y})

[node name="PlayerFX" type="Node2D" parent="."]
script = ExtResource("playerfx")

[node name="Companion" type="Node2D" parent="Gameplay"]
script = ExtResource("companion")

[node name="Pollen" type="GPUParticles2D" parent="."]
z_index = 5
material = SubResource("AddBlend")
amount = 45
process_material = SubResource("PollenProcess")
texture = SubResource("DotTexture")
lifetime = 12.0
preprocess = 12.0
local_coords = false
visibility_rect = Rect2(-1400, -800, 2800, 1600)

[node name="Foreground" type="ParallaxBackground" parent="."]
layer = 5

[node name="Grass" type="ParallaxLayer" parent="Foreground"]
z_index = 10
motion_scale = Vector2(1.3, 1)
motion_offset = Vector2(0, 200)
motion_mirroring = Vector2(3840, 0)

[node name="Sprite2D" type="Sprite2D" parent="Foreground/Grass"]
material = SubResource("SwayMat")
texture = ExtResource("grass")
centered = false

[node name="Sprite2D2" type="Sprite2D" parent="Foreground/Grass"]
material = SubResource("SwayMat")
position = Vector2(1920, 0)
texture = ExtResource("grass")
centered = false

[node name="Music" type="AudioStreamPlayer" parent="."]
stream = ExtResource("bgm")
script = ExtResource("music")

[node name="HeatHaze" type="CanvasLayer" parent="."]
layer = 4

[node name="Copy" type="BackBufferCopy" parent="HeatHaze"]
copy_mode = 2

[node name="Band" type="ColorRect" parent="HeatHaze"]
material = SubResource("HazeMat")
offset_top = 760.0
offset_right = 1920.0
offset_bottom = 910.0
mouse_filter = 2

[node name="TouchControls" type="CanvasLayer" parent="."]
script = ExtResource("touch")

[node name="PostFX" type="CanvasLayer" parent="."]
layer = 20

[node name="Copy" type="BackBufferCopy" parent="PostFX"]
copy_mode = 2

[node name="ColorGrade" type="ColorRect" parent="PostFX"]
material = SubResource("GradeMat")
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2

[node name="Flow" type="Node" parent="."]
script = ExtResource("flow")
chapter_id = "{CHAPTER}"
ground_y = {GROUND_Y}.0
goal_x = {GOAL_X}.0
'''
HERE.parent.joinpath(SCENE).write_text(s)
print("ok", SCENE, len(LEDGES), "avsatser", len(seed_points()), "frön")
