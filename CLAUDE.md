# Busshållplatsen – Ghibli-inspirerat plattformsspel

2D-plattformsspel i sen eftermiddagsljus på japansk landsbygd: en väg förbi en
busskur, ett tegelbruk, en gammal skola och en helgedom, framför risfält och berg. Målad stil, mycket liv i
miljön (vind, molnskuggor, fåglar, fjärilar, löv, solkatter).
Spelas på https://alex1980p.github.io/Ghibli_spel/ (GitHub Pages, repo `alex1980p/Ghibli_spel`, publikt).

Resan och storyn ("Sista bussen", fem kapitel) står i `docs/speldesign.md`. **Fas 1 är klar:**
kapitel 1 med titelskärm, story, glidflyg, lövfrön, vindklockor, hållplatser och sparning.
**Fas 2 är klar:** kapitel 2, Byn (`kap2.tscn`). **Båda kapitlens miljöer byggs i kod** med samma
teknik (Blender + akvarellfilter), så att de ser ut som samma spel. Bara molnen och förgrundsgräset är målade bilder.
Kapitel 3–5 återstår.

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
main.tscn / main.gd      Kapitel 1 (GENERERAS, se nedan) + moln, vind, pollen, automatljus
game.gd                  Autoload "Game": kapitellista, sparning (user://save.cfg), ljudeffekter
story.gd                 Alla storytexter och tips per kapitel – ändra texter här
gameplay/flow.gd         Kapitlets regi (nod "Flow"): titel -> intro -> spel -> slut, paus, omstart
gameplay/seeds.gd        Lövfrön (alla ritas av en nod), tonen stiger i kedjor
gameplay/chime.gd        Vindklocka: klingar på håll, kan gömmas i lövverk; flying=true i introt
gameplay/checkpoint.gd   Busshållplatsskylt = kontrollpunkt
gameplay/awning.gd       Markis som studsar (spelarens bounce()), duken bågnar via dip_* i shadow_receiver
gameplay/laundry.gd      Tvättlina man går på: sviktar, ger högre hopp, tvätten vajar (ritas i _draw)
gameplay/cat.gd          Bykatt på taken (ritas i _draw)
kap2.tscn                Kapitel 2 (GENERERAS)
gameplay/companion.gd    Fläkten, lövvirveln som följer Hana och leder mot klockor
ui/                      ui_kit (stil), hud, menus (titel/kapitel/paus/slut), story_ui (brev, texter)
player.tscn / player.gd  Spelaren: Mario-fysik, glidflyg, animationsval, följdrörelser, signaler
player_fx.gd             Damm, buskar/träd som fjädrar, löv som yr, lövskugga på spelaren
ambient_life.gd          Fjärilar, trollsländor, fallande löv (ritas i _draw)
bird_flock.gd            Fågelflockar långt bort (eget parallaxlager)
music.gd                 Bakgrundsmusik i loop med intoning
device.gd                Mobil? (--mobile, ?mobile, web_android/web_ios) + mobilsänkningar
touch_controls.gd        Pekknappar ◀ ▶ Hopp Spring(av/på) + "Vrid telefonen"
platform.gd/.tscn        GAMLA svävande plattformar, används inte (låt ligga eller ta bort)
shaders/                 Se "Shaders" nedan
assets/raw/              Användarens original från Gemini (1344×756 JPG) – källor, exporteras ej
assets/sprites/kap1/     Kapitel 1:s bilder + .json med gåbara ytor (GENERERAS av blender/byn/bygg_byn.sh)
assets/sprites/v2/       clouds/ används; resten är kapitel 1:s gamla Gemini-bilder (används ej, utesluts ur webben)
assets/sprites/byn/      Byns bilder + .json med gåbara ytor (GENERERAS av blender/byn/bygg_byn.sh)
assets/sprites/player_hd Karaktärens bildrutor, 384×384 (35 st)
assets/sprites/*.png     Äldre lager från första versionen + fg_grass.png (förgrundsgräset, används)
audio/                   Musik (Flying Downhill 2.mp3); audio/sfx/ genereras av scripts/gen_sfx.py
blender/                 character.blend, fg_grass.blend + byggskript (exporteras ej)
scripts/                 Python-verktyg (exporteras ej, har .gdignore)
docs/                    bildinstruktioner.md; *.gif är lokala förhandsinspelningar (gitignorerade)
build/web/               Webbexporten (gitignorerad; kopieras till grenen gh-pages)
```

## Viktigast: scenerna genereras

`main.tscn` (kapitel 1) och `kap2.tscn` skrivs av **`python3 scripts/gen_main.py`** (lägg till `kap2`
för bara ett). Redigera aldrig scenerna för hand. Varje kapitel har en egen
`scripts/kapitel/<id>.py`: `OVER["NAMN"]` måste finnas där, `C("NAMN", standard)` får finnas där.
Nytt kapitel: ny fil där + rad i `CHAPTERS` (game.gd) + texter i story.gd. Där finns:

- **Banan** `LEVEL`: (namn, textur, x, skala, spegla, gåbar?). Kluster = trappa från vägen:
  till exempel automat → busskurens tak / trädkrona, eller tegelstapel → ugnens tak. `SURFACES` anger gåbara avsatser
  (andel av bredden, y i texturpixlar) → envägsplattformar under noden `Ledges`
  (heter `<Namn>Ledge<k>`).
- **Mark:** `GROUND_Y = 905` (asfalten där spelaren går), `VERGE = 818` (grusrenen där
  objekten står). `BASE` = var varje objekts fot står.
- **Parallax** (Background): Sky 0.02, CloudsFar 0.04, Mountains 0.12, MistFar, CloudsNear 0.2,
  Birds, SunRays, Treeline 0.3, MistNear, Ricefields 0.5, RiceNear 0.68, Road 1.0.
  Förgrundsgräset 1.3 (eget ParallaxBackground, layer 5, nerflyttat 200 px).
- **Djup/dis/vind/skugga per lager:** tabellerna `DEPTH`, `WIND`, `SHADOW`, `FOLIAGE`.
- Moln (`CLOUD_LAYERS`), dimband, solkatter (`Dapples`), HeatHaze, TouchControls, PostFX.
- **Spelinnehåll:** `STOPS` (hållplatser), `CHIMES` (vindklockor), `seed_points()` (lövfrön:
  längs alla avsatser, hoppbågar över vägen, `GLIDE_TRAIL`), `GOAL_X`, `LEVEL_END`.
  Hamnar under noden `Gameplay` + noden `Flow`.
- Parallax i höjdled: `Y_MOTION` per lager (kameran lyfter vid höga hopp, avlägsna lager
  följer mindre).

## Spelets flöde

- `Game.next_start` (TITLE / INTRO / PLAY) avgör hur nästa laddning av kapitlet börjar;
  "Spela igen" och "Till titeln" laddar om scenen.
- Paus = `get_tree().paused`; Flow, menyer, HUD, story och musiken har PROCESS_MODE_ALWAYS.
- Spelaren har `controllable` (av under story/menyer) och `respawn(pos)`.
- Faller spelaren under `fall_y` (1500) börjar hon om vid senaste hållplatsen (för kommande kapitel).
- Ritad grafik för föremål (inga bilder): klockor, frön, skyltar och Fläkten ritas i `_draw`.
- Typsnittet är Godots standard: använd inte ovanliga tecken (pilar, ✦, ↻) – de saknas på webben.

## Vindklockor och glid (banregler)

- Byn: två portar (`GateA/B`) stänger gränden och kan inte hoppas över från marken. Markisen når
  ~700 px med hopp intryckt. Lägg inga gåbara ytor rakt ovanför en markis (de fångar upp studsen).

- Spelarens bröst = fötter − 130 px; upplockningsradie klocka 100, frö 88.
- Från vägen når bröstet högst y ≈ 274 → en klocka med y < ~170 nås inte från marken.
- Glidklockan (kap 1 nr 2, x 11850, y 110) ligger i en öppen lucka efter lönnen: vanligt hopp från
  kronan når 253 px från den, från stockarna 379; glid når den. Flyttas lönnen eller stockarna måste det testas om (bot som hoppar från varje avsats mot klockan).

## Bilderna byggs i kod (blender/byn/, båda kapitlen)

- `bygg_byn.sh [namn …]` renderar i Blender och målar om till akvarell. En rendering i taget:
  tre samtidigt tar slut på grafikminnet. Kör `--import` och gen_main.py efteråt.
- `lib.py` byggsats (tak, plankor, shoji, lövklungor, ljus, kamera), `bygg.py` Byns hus och föremål,
  `sommar.py` kapitel 1:s (ljus `DAGSLJUS`),   `lager.py` alla landskapslager (sömlösa via `repeat(P)`), `himmel.py`/`himmel_dag.py` himlar (numpy),
  `akvarell.py` filtret: penselfläckar + papperskorn + tusch där objekt-id/riktning ändras.
- **Ingen byggnad får upprepas** (användarens önskan): varje hus och föremål används en gång per bana.
  Behövs ett till, skriv en ny funktion i `bygg.py` + frö i `SEEDS` + rad i `FILES` (kap2.py), eller i
  `sommar.py` + `FRON` + `SOMMAR` i bygg_byn.sh + `FILES` (kap1.py).
- `samma_id(…)` ger flera föremål samma linje-id: använd det på gräs och fält, annars blir de svarta av tusch.
- Bytaken och skogsranden är 7680 px breda (`bytak1–4.png`, `skogsrand1–4.png`) så att de inte börjar om under banan; trädgårdarna 3840 px i
  en bild. Lager med vind/närzon (`WIND`, near) måste vara en enda bild, annars syns skarven.
- 180 px/m i bilderna, skala 0,875 i spelet (= 158 px/m). Gåbara ytor räknas ut från modellen.
- .import-filerna i assets/sprites/byn och kap1 har förlustkomprimering (0,9): halverar tillskottet i webbfilen.
- `deepen` i shadow_receiver (hur mycket bilden mörkas): kapitel 1 använder 0,3, byn 0,12.

## Skala

**~158 skärmpixlar per meter** överallt: bilderna byggs i 180 px/m och läggs in med skala 0,875.
Bänken i busskuren ≈ 0,45 m, automaten 1,83 m, träden ~5 m, spelaren ~275 px (1,75 m).

## Spelaren

- Fysik skalad ×1,31 när karaktären förstorades: hopp ~415 px gående, ~490 px springande.
  **Banregel:** max stigning per hopp ~260 px; från automatens smala tak måste man hoppa direkt.
- Huvudet behöver plats: avsatser högre än ~y 300 hamnar med huvudet utanför bild.
  Kameran sitter 260 px under spelaren (player.tscn) och får lyfta 420 px (`CAMERA_RISE` i
  main.gd): på marken, taken och i kronorna står den still, vid höga hopp/glid följer den med.
- **Glidflyg:** tryck hopp igen i luften och håll in. Sjunkfart 290 px/s, vindbyarna
  (`wind_gust`) knuffar åt höger. Signal `glide_changed`.
- Sprite: 384 px-rutor, skala 0.8733, `feet_offset = (-20.1, -163.5)` (rutans fotpunkt).
- Animationer: idle 12, walk (jogg i gångfart) 8, run 8, jump_up 2, jump_apex 2, fall 2, land 1,
  glide 4.
  Bildtakten följer farten; byte jogg↔spring behåller stegfasen.
- Följdrörelser (bara grafik): lutning med acceleration (`lean_degrees`), squash/stretch vid
  avstamp/landning (`squash_amount`).
- Signaler `landed`, `jumped`, `skidded`, `footstep` driver player_fx.gd.

### Rendera om karaktären

```
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/build_character.py -- --size 384 --out "$PWD/assets/sprites/player_hd"
```
Poserna är funktioner i skriptet (inga Blender-animationer): `pose()`, `stride()`,
`set_mantle()`, `set_skirt()`. `-- --only glide,fall` renderar bara vissa animationer
(rendera gärna till en temporär mapp först och titta). Konturer är geometri och skalar med upplösningen.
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
- **Hopptest:** en bot ställs på varje avsats och styr mot nästa (alla par i banan) och bromsar i luften som en spelare. Ska ge
  0 missar efter ändringar i `LEVEL`/`SURFACES` eller spelarens fysik.
- Kontrollera `mcp__godot__run_project` + `get_debug_output` (inga fel/varningar).
- Lager måste vara två bilder breda (3840), annars saknas landskap till höger på skärmar > 1920.
- Snabb fysik i test: `--fixed-fps 60 --disable-vsync` (inte `Engine.time_scale`, det ger för grova steg).
- Test som går igenom menyer/story skriver till sparfilen: ta bort
  `~/Library/Application Support/Godot/app_userdata/Ghibli-spel/save.cfg` efteråt.
  Sätt `process_mode = ALWAYS` på testnoden om den pausar spelet.

## Publicera (efter användarens ja)

1. `Godot --headless --path . --export-release "Web" build/web/index.html`
   (förinställningen utesluter assets/raw, blender, docs, scripts, _autotest och bilder som inte används längre).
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
