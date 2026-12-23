"""Kapitel 1: Busshållplatsen (kl. 16.30). Läses av gen_main.py.

Bilderna byggs av blender/byn/bygg_byn.sh (sommar.py och lager.py) till assets/sprites/kap1.
Varje hållplats har sin egen miljö och inget hus eller träd används två gånger.
Höjder (spelarens fötter): vägen 905, buskar ~670, stapel/automat ~530, tak och kronor ~325.
Gående hopp når 415 px, springande 490."""
import json
from pathlib import Path

DIR = Path(__file__).resolve().parents[2] / "assets/sprites/kap1"
SCENE = "main.tscn"
LEVEL_END, CAMERA_RISE, GOAL_X = 17600, 420, 16900
K = 0.875                       # 180 px/m i bilderna -> 158 px/m i spelet
VERGE = 818                     # grusrenen där husen står

FILES = {"shelter": "busskur", "vending": "automat", "tree": "trad", "tree_lonn": "lonn", "tree_rod": "rodlonn",
         **{f"bush_{k}": f"buske_{k}" for k in "abcd"},
         **{k: k for k in ("tegelstapel", "tegelugn", "gungor", "skola", "flakbil", "brunn", "stockar", "vagstand", "klippa", "torii", "helgedom")}}
META = {k: json.loads((DIR / f"{f}.json").read_text()) for k, f in FILES.items()}
TEX_W = {k: m["size"][0] for k, m in META.items()}
TEX_H = {k: m["ground"] for k, m in META.items()}
SURFACES = {k: [(a / m["size"][0], b / m["size"][0], y) for a, b, y in m["surfaces"].values()] for k, m in META.items()}
BASE = {k: VERGE - 24 if k.startswith("tree") else VERGE - 8 if k.startswith("bush") else VERGE for k in FILES}
Z = {k: -2 for k in FILES if k.startswith("tree")}

LEVEL = [(n, t, x, K, False, w) for n, t, x, w in [
    # Risfälten (start): automat -> busskurens tak eller trädkronan.
    ("BushStart", "bush_a", 20, False), ("Shelter", "shelter", 225, True), ("Vending", "vending", 1165, True),
    ("BushA", "bush_b", 1370, True), ("TreeA", "tree", 1495, True),
    # Tegelbruket: låg stapel -> hög stapel -> ugnens plåttak.
    ("Bricks", "tegelstapel", 3150, True), ("Kiln", "tegelugn", 3640, True),
    # Gamla skolan: solrosor -> gungställning -> takfot -> nock.
    ("BushC", "bush_c", 5470, True), ("Swings", "gungor", 5900, True), ("School", "skola", 6560, True),
    # Lönnbacken: flakbil -> brunn -> lönn, och därifrån glidflyg till klocka 2.
    ("Truck", "flakbil", 8650, True), ("Well", "brunn", 9310, True), ("TreeD", "tree_lonn", 9690, True), ("BushD", "bush_d", 10720, False),
    # Ingen avsats i luckan: klockan ska inte gå att nå med ett vanligt hopp.
    ("Logs", "stockar", 12740, True), ("Stand", "vagstand", 13310, True), ("TreeE", "tree_rod", 13800, True),
    # Byvägen: helig sten -> torii -> helgedomens tak.
    ("Rock", "klippa", 15150, True), ("Torii", "torii", 15560, True), ("Shrine", "helgedom", 16210, True)]]

STOPS = [(200, "Risfälten", True), (3080, "Tegelbruket", False), (5880, "Gamla skolan", False), (10950, "Lönnbacken", False), (16840, "Byvägen", False)]
# 1: syns från start, nås från busskurens tak. 2: högt i luften, kräver glidflyg från lönnen. 3: gömd i den röda lönnen.
CHIMES = [(110, 150, False), (11850, 110, False), (14430, 190, True)]
ROAD_ARCS = [2570, 4930, 8110, 14640]
GLIDE_TRAIL = [(12010, 170), (12160, 240), (12310, 310), (12460, 380)]

TEXTURES = {"sky": "assets/sprites/kap1/himmel.png", "mountains": "assets/sprites/kap1/berg.png",
            **{f"treeline{i}": f"assets/sprites/kap1/skogsrand{i}.png" for i in (1, 2, 3, 4)},
            "rice": "assets/sprites/kap1/risfalt.png", "ricenear": "assets/sprites/kap1/risnara.png", "road": "assets/sprites/kap1/landsvag.png",
            **{f"cloud_{c}": f"assets/sprites/v2/clouds/cloud_{c}.png" for c in "abc"},
            **{k: f"assets/sprites/kap1/{f}.png" for k, f in FILES.items()}, "grass": "assets/sprites/seamless/fg_grass.png"}
HAZE = "Color(0.72, 0.83, 0.92, 1)"
HAZE_COLOR = {"Mountains": "Color(0.62, 0.77, 0.90, 1)"}
MOUNTAINS_TEX = [("mountains", 3840)]
SPEED = {"sky": 0.02, "mountains": 0.12}
Y_MOTION = {"Sky": 0.04, "Mountains": 0.2, "Treeline": 0.4, "Ricefields": 0.6, "RiceNear": 0.75, "Road": 1.0}
MID_LAYERS = [("Treeline", 0.3, [(f"treeline{i}", 1920) for i in (1, 2, 3, 4)], "Vector2(0, -70)"), ("mist", "MistNear", 480, 110, 0.18),
              ("Ricefields", 0.5, [("rice", 3840)], "Vector2(0, 20)"), ("RiceNear", 0.68, [("ricenear", 3840)], "Vector2(0, 20)"), ("Road", 1.0, [("road", 3840)])]
DEPTH = {"Mountains": (0.06, 0.24, 0.40, 0.66, 0.0, 2.0, 2.0), "Treeline": (0.20, 0.08, 0.40, 0.70, 0.0, 2.0, 2.0),
         "Ricefields": (0.16, 0.0, 0.455, 0.56, 0.0, 2.0, 2.0), "RiceNear": (0.0, 0.0, 0.0, 1.0, 0.0, 2.0, 2.0), "Road": (0.0, 0.0, 0.0, 1.0, 0.0, 2.0, 2.0)}
WIND = {"Ricefields": (1.5, 0.60, 0.46, 0.14), "RiceNear": (3.0, 0.68, 0.59, 0.12), "Road": (9.0, 0.725, 0.60, 0.06)}
SHADOW = {"Mountains": (0.7, 14.0), "Treeline": (0.9, 30.0), "Ricefields": (1.0, 45.0), "RiceNear": (1.0, 55.0), "Road": (1.0, 70.0)}
PROP_PARAMS = "shader_parameter/deepen = 0.3\n"

# Ljusstråket i busskuren och automatens sken.
_x = {n: x + META[t]["size"][0] * K / 2 for n, t, x, *_ in LEVEL}; M = K * 180
_cx, _top = _x["Shelter"], VERGE - 2.55 * M
SHAFT = [(_cx - 1.5 * M, _top), (_cx - .7 * M, _top), (_cx + 1.2 * M, VERGE - .25 * M), (_cx + .1 * M, VERGE - .25 * M)]
CHAPTER_NODES = f'''[node name="ShelterShaft" type="Polygon2D" parent="."]
z_index = -1
material = SubResource("ShaftMat")
polygon = PackedVector2Array({", ".join(f"{x:.0f}, {y:.0f}" for x, y in SHAFT)})
uv = PackedVector2Array(0, 0, 1, 0, 1, 1, 0, 1)

[node name="ShaftDust" type="GPUParticles2D" parent="."]
z_index = -1
material = SubResource("AddBlend")
position = Vector2({_cx:.0f}, {VERGE - 1.5 * M:.0f})
amount = 40
process_material = SubResource("ShaftDustProcess")
texture = SubResource("DotTexture")
lifetime = 9.0
preprocess = 9.0

[node name="VendingLight" type="PointLight2D" parent="."]
position = Vector2({_x["Vending"]:.0f}, {VERGE - 1.32 * M:.0f})
color = Color(0.93, 0.97, 1, 1)
energy = 0.7
texture = SubResource("LightTexture")
texture_scale = 1.6

'''
