"""Kapitel 2: Byn (kl. 17.15). Läses av gen_main.py; samma namn som konstanterna där.

Bilderna byggs av blender/byn/bygg_byn.sh, som också skriver gåbara ytor till <namn>.json.
Banan: tre kvarter. Två höga byportar stänger gränden, så man måste upp på taken.
Höjder (spelarens fötter): vägen 905, tunnor 613, mur 588, markis 444, takfot ~322, nock ~145,
tvåvåningshusets nock -144. Gående hopp når 415 px, springande 490, markisen ~700."""
import json
from pathlib import Path

BYN = Path(__file__).resolve().parents[2] / "assets/sprites/byn"
SCENE = "kap2.tscn"
LEVEL_END, CAMERA_RISE, GOAL_X = 19300, 700, 18560
K = 0.875                       # 180 px/m i bilderna -> 158 px/m i spelet
VERGE = 818

FILES = {"hus": "hus", "hus_b": "hus_b", "hus_tva": "hus_tva", "affar": "affar", "kura": "kura", "mur": "mur",
         "bush1": "hack", "tunnor": "tunnor", "tree": "kaki", "port": "port", "port_hog": "port_hog",
         "tehus": "tehus", "badhus": "badhus", "bondgard": "bondgard", "staket": "staket", "karra": "karra", "vedtrave": "vedtrave",
         "tree2": "tall", "bush2": "blombuske", "hylla": "blomhylla", "lykta": "stenlykta"}
META = {k: json.loads((BYN / f"{f}.json").read_text()) for k, f in FILES.items()}
TEX_W = {k: m["size"][0] for k, m in META.items()}
TEX_H = {k: m["ground"] for k, m in META.items()}
SURFACES = {k: [(a / m["size"][0], b / m["size"][0], y) for a, b, y in m["surfaces"].values()] for k, m in META.items()}
SURFACES["affar"] = SURFACES["affar"][:1]      # bara markisen: ett gåbart plåttak ovanför skulle fånga upp studsen
BASE = {k: VERGE for k in FILES} | {"tree": VERGE - 24, "tree2": VERGE - 24, "bush1": VERGE - 6, "bush2": VERGE - 6, "tunnor": VERGE + 6, "karra": VERGE + 6, "vedtrave": VERGE + 6, "port": 948, "port_hog": 948}
Z = {"tree": -2, "tree2": -2}

# Varje byggnad och föremål förekommer bara en gång: bygg nytt i blender/byn/bygg.py hellre än att återanvända.
LEVEL = [(n, t, x, K, False, w) for n, t, x, w in [
    # Kvarter 1: upp på taken. Tunnor -> takfot -> tvättlina -> nästa tak.
    ("BushStart", "bush1", -260, False), ("CratesA", "tunnor", 1010, True), ("HouseA", "hus", 1500, True),
    ("HouseB", "hus_b", 3330, True), ("TreeA", "tree2", 4470, True), ("WallA", "mur", 5360, True), ("GateA", "port", 6190, True),
    # Kvarter 2: markisen slungar upp till tvåvåningshuset; hög lina till förrådet; glidlucka.
    ("CratesB", "karra", 6420, True), ("ShopA", "affar", 6960, True), ("TallA", "hus_tva", 8140, True), ("StoreA", "kura", 9880, True),
    ("BushC", "bush2", 10900, True), ("BushD", "hylla", 11520, True),
    # Kvarter 3: den höga porten kräver markisen.
    ("WallB", "staket", 12080, True), ("ShopB", "tehus", 12828, True), ("GateB", "port_hog", 14010, True),
    ("CratesC", "vedtrave", 14500, True), ("HouseC", "badhus", 15030, True), ("HouseD", "bondgard", 16620, True),
    ("TreeB", "tree", 17960, True), ("BushE", "lykta", 18720, False)]]

STOPS = [(200, "Byporten", True), (5290, "Tallen", False), (9490, "Handelsboden", False), (11440, "Förrådet", False),
         (14330, "Övre gränden", False), (18560, "Flodvägen", False)]
# 1: rakt över markisen, nås bara med studs. 2: i luckan efter förrådet, kräver glid. 3: inne i kakiträdet.
CHIMES = [(7460, -270, False), (11820, -210, False), (18330, 395, True)]
ROAD_ARCS = [900, 5700, 14480]
GLIDE_TRAIL = [(11060, -380), (11240, -340), (11420, -300), (11600, -255)]


def rope_seeds(x, y, w): return [(x + w * (i + .5) / 5, y - 85) for i in range(5)]


ROPES = [(2805, 336, 510, 3), (9250, 130, 640, 8), (16036, 336, 570, 21)]     # (x, y, bredd, slump)
EXTRA_SEEDS = [p for x, y, w, _ in ROPES for p in rope_seeds(x, y, w)] + [(7460, 250 - 95 * i) for i in range(5)] + [(13360, 250 - 95 * i) for i in range(5)]

TEXTURES = {"sky": "assets/sprites/byn/himmel.png", "mountains": "assets/sprites/byn/kullar.png", **{f"treeline{i}": f"assets/sprites/byn/bytak{i}.png" for i in (1, 2, 3, 4)},
            "gardens": "assets/sprites/byn/tradgard.png", "road": "assets/sprites/byn/grand.png",
            **{f"cloud_{c}": f"assets/sprites/v2/clouds/cloud_{c}.png" for c in "abc"},
            **{k: f"assets/sprites/byn/{f}.png" for k, f in FILES.items()}, "grass": "assets/sprites/seamless/fg_grass.png"}
CLOUD_TINT, CLOUD_HAZE = "1, 0.9, 0.78", "Color(0.96, 0.84, 0.68, 1)"
HAZE, MIST_COLOR = "Color(0.95, 0.84, 0.68, 1)", "1, 0.88, 0.7"
HAZE_COLOR = {"Mountains": "Color(0.93, 0.84, 0.72, 1)"}
SKY_POS, MOUNTAINS_POS = "Vector2(0, -40)", "Vector2(0, 0)"
SPEED = {"sky": 0.02, "mountains": 0.12}
Y_MOTION = {"Sky": 0.04, "Mountains": 0.3, "Treeline": 0.5, "Gardens": 0.6, "Road": 1.0}
MID_LAYERS = [("Treeline", 0.3, [(f"treeline{i}", 1920) for i in (1, 2, 3, 4)]), ("mist", "MistNear", 560, 150, 0.2), ("Gardens", 0.62, [("gardens", 3840)]), ("Road", 1.0, "road")]
DEPTH = {"Mountains": (0.12, 0.3, 0.42, 0.7, 0.0, 2.0, 2.0), "Treeline": (0.26, 0.18, 0.45, 0.68, 0.08, 2.0, 2.0),
         "Gardens": (0.10, 0.02, 0.55, 0.75, 0.0, 2.0, 2.0), "Road": (0.0, 0.0, 0.0, 1.0, 0.0, 2.0, 2.0)}
WIND = {"Gardens": (4.0, 0.73, 0.55, 0.05)}
SHADOW = {"Mountains": (0.6, 14.0), "Treeline": (0.7, 30.0), "Gardens": (0.8, 50.0), "Road": (0.8, 70.0)}
PROP_PARAMS = "shader_parameter/deepen = 0.12\n"
SHADER_PARAMS = {"grade": {"highlight_tint": "Color(1, 0.74, 0.46, 1)", "split_strength": 0.18, "sun_color": "Color(1, 0.68, 0.36, 1)", "sun_strength": 0.15},
                 "rays": {"ray_color": "Color(1, 0.74, 0.44, 1)"}}

PROP_MAT = {t: f"Awning_{t}" for t in ("affar", "tehus")}
EXTRA_RES = f'''[ext_resource type="Script" path="res://gameplay/awning.gd" id="awning"]
[ext_resource type="Script" path="res://gameplay/laundry.gd" id="laundry"]
[ext_resource type="Script" path="res://gameplay/cat.gd" id="cat"]

'''
for _t, _id in PROP_MAT.items():
    _m = META[_t]["surfaces"]["awning"]; _h = META[_t]["size"][1]
    EXTRA_RES += f'''[sub_resource type="ShaderMaterial" id="{_id}"]
shader = ExtResource("receiver")
shader_parameter/shadow_amount = 1.0
shader_parameter/shadow_drift = 70.0
shader_parameter/ground_y = {VERGE}.0
{PROP_PARAMS}shader_parameter/dip_y0 = {(_m[2] - 50) / _h:.3f}
shader_parameter/dip_y1 = {(_m[2] + 45) / _h:.3f}

'''
CHAPTER_NODES = "".join(f'''[node name="Lamp{i}" type="PointLight2D" parent="."]
position = Vector2({x}, {y})
color = Color(1, 0.78, 0.45, 1)
energy = {e}
texture = SubResource("LightTexture")
texture_scale = {s}

''' for i, (x, y, e, s) in enumerate([(7460, 690, .7, 2.0), (13360, 690, .7, 2.0), (8560, 620, .4, 1.2), (3840, 640, .4, 1.2), (15520, 640, .4, 1.2)]))
# Portarna är massiva hela vägen ner.
for n, t, x, k, _, w in LEVEL:
    if t.startswith("port"):
        cx = x + TEX_W[t] * K / 2; top = BASE[t] - TEX_H[t] * K + META[t]["surfaces"]["top"][2] * K + 24
        EXTRA_RES += f'[sub_resource type="RectangleShape2D" id="{n}Solid"]\nsize = Vector2(118, {905 - top:.0f})\n\n'
        CHAPTER_NODES += f'''[node name="{n}Body" type="StaticBody2D" parent="."]
position = Vector2({cx:.0f}, {(905 + top) / 2:.0f})

[node name="Shape" type="CollisionShape2D" parent="{n}Body"]
shape = SubResource("{n}Solid")

'''
GAMEPLAY_EXTRA = '[node name="Extras" type="Node2D" parent="Gameplay"]\n\n'
for n, t in (("ShopA", "affar"), ("ShopB", "tehus")):
    a, b, y = META[t]["surfaces"]["awning"]
    GAMEPLAY_EXTRA += f'''[node name="{n}Awning" type="Node2D" parent="Gameplay/Extras"]
position = Vector2({next(l[2] for l in LEVEL if l[0] == n) + round((a + b) / 2 * K)}, {VERGE - round((META[t]["ground"] - y) * K)})
script = ExtResource("awning")
body = NodePath("../../../Ledges/{n}Ledge1")
sprite = NodePath("../../../Scenery/{n}")

'''
for i, (x, y, w, seed) in enumerate(ROPES):
    GAMEPLAY_EXTRA += f'''[node name="Laundry{i + 1}" type="Node2D" parent="Gameplay/Extras"]
position = Vector2({x}, {y - 14})
script = ExtResource("laundry")
width = {w}.0
seed_value = {seed}

'''
CATS = [(2350, 147, "2f2a2b", "2f2a2b", False), (8900, 153, "c98a4e", "f3ecdc", True), (13700, 148, "8f8a86", "f3ecdc", True), (17500, 143, "c98a4e", "f3ecdc", False)]
for i, (x, y, c, b, f) in enumerate(CATS):
    col = lambda h: "Color(" + ", ".join(f"{int(h[j:j + 2], 16) / 255:.3f}" for j in (0, 2, 4)) + ", 1)"
    GAMEPLAY_EXTRA += f'''[node name="Cat{i + 1}" type="Node2D" parent="Gameplay/Extras"]
position = Vector2({x}, {y})
script = ExtResource("cat")
coat = {col(c)}
belly = {col(b)}
flip = {str(f).lower()}

'''
