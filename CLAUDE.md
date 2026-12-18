# Busshållplatsen – Ghibli-inspirerat plattformsspel

2D-plattformsspel i sen eftermiddagsljus på japansk landsbygd: en väg med busskurar,
varuautomater, buskar och träd framför risfält och berg. Målad stil, mycket liv i
miljön (vind, molnskuggor, fåglar, fjärilar, löv, solkatter).
Spelas på https://alex1980p.github.io/Ghibli_spel/ (GitHub Pages, repo `alex1980p/Ghibli_spel`, publikt).

## Teknik

- **Godot 4.8**, GDScript. Forward+ på dator; webben/mobilen kör **Compatibility (WebGL 2)**.
- `viewport/hdr_2d=true` på dator, `hdr_2d.web=false` på webben (flyttalsbuffertar saknas
  på många mobiler; bilden blir nästan identisk).
- Fönster 1920×1080, `stretch/mode=canvas_items`, `aspect=keep_height`: höjden är alltid
  1080, breda skärmar ser mer landskap, smala får svarta kanter.
- Kommentarer, UI-text och commit-meddelanden på **svenska**.
- Python-verktyg (Pillow, numpy, scipy) i `scripts/` förbereder bilder och genererar scenen.
- Karaktären byggs och renderas i **Blender** (`blender/build_character.py`).

## Mappar

```
main.tscn / main.gd      Huvudscenen (GENERERAS, se nedan) + moln, vind, pollen, automatljus
player.tscn / player.gd  Spelaren: Mario-fysik, animationsval, följdrörelser, signaler
player_fx.gd             Damm, buskar/träd som fjädrar, löv som yr, lövskugga på spelaren
ambient_life.gd          Fjärilar, trollsländor, fallande löv (ritas i _draw)
bird_flock.gd            Fågelflockar långt bort (eget parallaxlager)
music.gd                 Bakgrundsmusik i loop med intoning
device.gd                Mobil? (--mobile, ?mobile, web_android/web_ios) + mobilsänkningar
touch_controls.gd        Pekknappar ◀ ▶ Hopp Spring(av/på) + "Vrid telefonen"
platform.gd/.tscn        GAMLA svävande plattformar, används inte (låt ligga eller ta bort)
shaders/                 Se "Shaders" nedan
assets/raw/              Användarens original från Gemini (1344×756 JPG) – källor, exporteras ej
assets/sprites/v2/       Bearbetade lager (1920 bred, sömlösa) + clouds/ och props/
assets/sprites/player_hd Karaktärens bildrutor, 384×384 (35 st)
assets/sprites/*.png     Äldre lager från första versionen + fg_grass.png (förgrundsgräset, används)
audio/                   Musik (Flying Downhill 2.mp3)
blender/                 character.blend, fg_grass.blend + byggskript (exporteras ej)
scripts/                 Python-verktyg (exporteras ej, har .gdignore)
docs/                    bildinstruktioner.md; *.gif är lokala förhandsinspelningar (gitignorerade)
build/web/               Webbexporten (gitignorerad; kopieras till grenen gh-pages)
```

## Viktigast: main.tscn genereras

`main.tscn` skrivs av **`python3 scripts/gen_main.py`**. Redigera aldrig main.tscn för hand –
ändra i gen_main.py och kör om. Där finns:

- **Banan** `LEVEL`: (namn, textur, x, skala, spegla, gåbar?). Kluster = trappa från vägen:
  buske → automat → busskurens tak / trädkrona. `SURFACES` anger gåbara avsatser
  (andel av bredden, y i texturpixlar) → envägsplattformar under noden `Ledges`
  (heter `<Namn>Ledge<k>`).
- **Mark:** `GROUND_Y = 905` (asfalten där spelaren går), `VERGE_Y = 812` (grusrenen där
  objekten står). `BASE` = var varje objekts fot står.
- **Parallax** (Background): Sky 0.02, CloudsFar 0.04, Mountains 0.12, MistFar, CloudsNear 0.2,
  Birds, SunRays, Treeline 0.3, MistNear, Ricefields 0.5 (närzon 0.78 via shader), Road 1.0.
  Förgrundsgräset 1.3 (eget ParallaxBackground, layer 5, nerflyttat 200 px).
- **Djup/dis/vind/skugga per lager:** tabellerna `DEPTH`, `WIND`, `SHADOW`, `FOLIAGE`.
- Moln (`CLOUD_LAYERS`), dimband, solkatter (`Dapples`), HeatHaze, TouchControls, PostFX.

## Skala (busskuren är referensen)

Bänken i busskuren ≈ 0,45 m → **~158 skärmpixlar per meter**. Busskur skala 0.75,
automat 0.38 (1,83 m), träd 0.82 (~5 m, kronans topp får gå lite ovanför skärmen),
spelaren ~275 px (1,75 m). Nya objekt ska följa samma skala.

## Spelaren

- Fysik skalad ×1,31 när karaktären förstorades: hopp ~415 px gående, ~490 px springande.
  **Banregel:** max stigning per hopp ~260 px; från automatens smala tak måste man hoppa direkt.
- Huvudet behöver plats: avsatser högre än ~y 300 hamnar med huvudet utanför bild
  (kameran är låst till y 0–1080).
- Sprite: 384 px-rutor, skala 0.8733, `feet_offset = (-20.1, -163.5)` (rutans fotpunkt).
- Animationer: idle 12, walk (jogg i gångfart) 8, run 8, jump_up 2, jump_apex 2, fall 2, land 1.
  Bildtakten följer farten; byte jogg↔spring behåller stegfasen.
- Följdrörelser (bara grafik): lutning med acceleration (`lean_degrees`), squash/stretch vid
  avstamp/landning (`squash_amount`).
- Signaler `landed`, `jumped`, `skidded`, `footstep` driver player_fx.gd.

### Rendera om karaktären

```
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/build_character.py -- --size 384 --out "$PWD/assets/sprites/player_hd"
```
Poserna är funktioner i skriptet (inga Blender-animationer): `pose()`, `stride()`,
`set_mantle()`, `set_skirt()`. Konturer är geometri och skalar med upplösningen.
Ändras antalet rutor måste SpriteFrames i player.tscn uppdateras.

## Shaders

- **Globala uniforms** (project.godot `[shader_globals]`, sätts från main.gd):
  `wind_time`, `wind_strength`, `cloud_shadow_strength`, `camera_left`.
- `wind.gdshaderinc`: `wind_gust(x)` (byar som sveper åt höger) och `wind_flutter`.
  **Samma formel finns i main.gd `wind_gust()`** – ändra båda samtidigt.
- `cloud_shadow.gdshaderinc`: molnskuggor (brus som driver med vinden) + `cs_noise`.
- `dapple.gdshaderinc`: lövskugga/solkatter; `dapple_ground.gdshader` (blend_mul på marken),
  spelaren får samma via `shadow_receiver.gdshader`.
- `depth_layer` (dis, avmättnad, närzon, vajning, molnskugga, molnens mjuka underkant),
  `foliage_sway` (träd/buskar, utökad quad, `push_px`/`squash_px` från player_fx),
  `grass_sway` (förgrundsgräset), `heat_haze` (skärmläsande, av på mobil),
  `color_grade` (efterbehandling), `sun_rays`, `light_shaft`.
- Shaders med `#include` och `hint_screen_texture` fungerar även i Compatibility.

## Test

Mönster som används hela tiden: lägg ett tillfälligt `_autotest/autotest.gd` + `.tscn` i
projektet som instansierar main.tscn, styr `Input.action_press(...)` och sparar bilder, kör

```
/Applications/Godot.app/Contents/MacOS/Godot --path . --resolution 1920x1080 --quit-after 1500 res://_autotest/autotest.tscn
```
och ta sedan bort `_autotest/` (gitignorerad).
- Skärmbilder på dator är **linjära** (hdr_2d): kör `img.linear_to_srgb()`. I Compatibility
  är bilden redan sRGB (format RGBAF – konvertera till RGBA8 innan sparning).
- Mobilläge på datorn: `--rendering-method gl_compatibility --resolution 2340x1080 ... -- --mobile`.
- **Hopptest:** en bot ställs på varje avsats och styr mot nästa (alla par i banan). Ska ge
  0 missar efter ändringar i `LEVEL`/`SURFACES` eller spelarens fysik.
- Kontrollera `mcp__godot__run_project` + `get_debug_output` (inga fel/varningar).

## Publicera (efter användarens ja)

1. `Godot --headless --path . --export-release "Web" build/web/index.html`
   (förinställningen utesluter assets/raw, blender, docs, scripts och gamla .jpg).
2. Commit på `main` (avsluta med Co-Authored-By-raden).
3. `git worktree add <tmp> gh-pages`, kopiera `build/web/*` dit (behåll `.nojekyll`),
   commit, `git worktree remove <tmp>`.
4. `git push origin main gh-pages`; kontrollera att `gh auth status` visar alex1980p aktivt.
5. Verifiera: `gh run list --repo alex1980p/Ghibli_spel` och att
   `curl -sI https://alex1980p.github.io/Ghibli_spel/index.pck` har samma content-length som
   `build/web/index.pck`.
- Mobilens webbläsare kan visa gammal version i upp till ~10 min.
- Att förhandsgranska webbexporten lokalt: en server kan inte läsa ~/Desktop (macOS-skydd) –
  kopiera build/web till en temporär mapp och servera därifrån.

## Fällor

- zsh: `rm mapp/*` utan träffar avbryter hela `&&`-kedjan – använd `find … -delete`.
  Ange hela sökvägen vid `rm -rf` (annars stoppas kommandot av säkerhetskontrollen).
- macOS saknar `timeout`; använd Godots `--quit-after N`.
- BSD-sed saknar `\b`.
- Döp inte egna funktioner till `_set`/`_get` (krockar med Object).
- `platform.gd` är plattformsskriptet för platform.tscn – mobilhjälpen heter `device.gd`.
- Rör inte `.godot/`; kör `--headless --import` efter nya bilder/ljud.
- Commits och git-kommandon: börja med `cd ~/Desktop/Ghibli_spel &&`.
