# Bildinstruktioner – sen eftermiddag vid busskuren

Promptar för de nya målade lagren i spelet. Alla bilder måste ha **samma ljus, samma kameravinkel och samma stil**, annars ser lagren ihopklistrade ut. Klistra därför in **stilblocket** först i varje prompt och sedan bildens egen prompt.

Promptarna är på engelska eftersom bildgeneratorer i regel förstår engelska bäst. Förklaringarna är på svenska.

> **Så blev det (december 2026):** bilderna gjordes i Gemini och kom som 1344×756 JPG.
> JPG och 16:9 fungerar bra (magentakanten blir bara lite mjukare). Lägg nya bilder i
> `assets/raw/` – filnamnen behöver inte stämma, de identifieras och döps om vid bearbetningen.
> `python3 scripts/process_raw.py` frilägger, skalar och gör dem sömlösa till `assets/sprites/v2/`.
> Spara inte om JPG-filerna (varje sparning försämrar kanterna).

> Använd referensbilden (KusArt) bara som stämningsreferens. Skriv inte in konstnärs- eller studionamn i promptarna. Beskriv egenskaperna i stället (det gör stilblocket), så att bilderna blir dina egna.

---

## Gemensamma regler för alla bilder

| Regel | Varför |
|-|-|
| **Sol låg till vänster och lite bakifrån, cirka 16.30 en sommardag** | Karaktären och gräset är redan renderade med det ljuset |
| **Rakt från sidan, i ögonhöjd** (ingen vinkel ovanifrån, inte 3/4-vy) | Det är ett sidoscrollande spel och alla lager måste ses från samma håll |
| **Platt magentabakgrund #FF00FF** för allt utom himlen | Skriptet tar bort magentan automatiskt |
| **Ingen rosa, lila eller magenta i själva motivet** | Sådana färger tas bort tillsammans med bakgrunden. Blommor ska vara vita eller gula. |
| **Ingen skugga eller glöd ut på magentan** | Annars blir det en kant runt motivet |
| **Ingen text, inga logotyper, vattenstämplar eller ramar** | |
| **Störst möjliga upplösning**, gärna 3840 px bred | Skalas ner i spelet; mindre upprepning syns |
| **Lager som upprepas ska vara sömlösa vänster–höger** | Generatorer klarar det sällan perfekt. Skriptet `make_seamless.py` fixar resten. |

**Bildformat:**
- Upprepade lager (himmel, berg, trädlinje, fält, väg): **32:9** om generatorn klarar det, annars **16:9**.
- Fristående objekt (moln, kur, automat, träd, buskar): **16:9 eller 1:1**, med motivet centrerat och luft runt om.

---

## Stilblock (klistra in först i varje prompt)

```
Hand-painted 2D anime background art, gouache and watercolor texture with visible soft brushwork, clean painterly shapes, cinematic and nostalgic Japanese countryside in summer. Late afternoon around 4:30 pm: low warm golden sun from the LEFT and slightly behind the scene, long soft shadows falling to the right, warm golden rim light on left-facing edges, cool blue-teal shadows, deep saturated blue sky. Flat side view at eye level, orthographic feeling, no perspective tilt, no top-down angle. Rich but natural colors, high detail, crisp edges.
```

## Negativt block (om generatorn har fält för negativ prompt)

```
text, letters, signature, watermark, logo, frame, border, people, characters, animals, cars, pink, purple, magenta in the subject, drop shadow on background, glow on background, gradient background, 3/4 view, top-down view, fisheye, blurry, photorealistic photo, 3D render, CGI
```

---

## Lagerkarta (var saker ska hamna i höjdled)

Spelets bild är 1080 px hög. Lagren måste ligga i rätt höjd för att passa ihop och för att karaktären ska springa på vägen. Procenten räknas uppifrån:

```
  0 % ┌───────────────────────────────────────┐
      │ himmel och stackmoln                  │
 42 % │      ▲▲  bergstoppar                  │
 55 % │  ♣♣♣ trädtoppar   ┃ elstolpar        │
 64 % │ ───── horisont / fältets överkant ─── │
 80 % │ risfält                               │
 82 % │ ═════ vägens överkant (grässlänt)  ══ │
 89 % │ ───── karaktärens fötter (y ≈ 965) ── │
 93 % │ - - - vit kantlinje - - - - - - - - - │
100 % └───────────────────────────────────────┘
```

---

## 1. Himmel → `bg_sky.jpg`

Den bakersta bilden. Den ska **inte** ha magentabakgrund och **inte** några stora moln, eftersom de är egna lager.

```
[STILBLOCK] Empty summer sky only, filling the entire image. Smooth vertical gradient from deep saturated cobalt blue at the top to a pale warm cyan-white haze near the bottom edge. A few very thin, high, wispy cirrus streaks drifting diagonally, catching faint golden light on their left side. Subtle painted paper texture. No cumulus clouds, no ground, no mountains, no sun disc visible. Seamless horizontal tiling: the left and right edges must match perfectly.
```

## 2–4. Tre stackmoln → `cloud_a.jpg`, `cloud_b.jpg`, `cloud_c.jpg`

Generera tre olika moln, ett per bild. Byt ut formbeskrivningen i början av prompten:
- **A:** `a very tall towering cumulonimbus with a cauliflower top`
- **B:** `a wide, medium-height cumulus cluster`
- **C:** `a smaller, rounder cumulus with a few detached puffs`

```
[STILBLOCK] A single isolated [FORM] cloud, centered with generous empty space around it, on a perfectly flat solid magenta background (#FF00FF). Lit by low warm sun from the left: bright cream-gold highlights on the left and top puffs, soft cool blue-grey shadows (no purple) on the right side and the flatter underside. Fluffy painted volumes with crisp outer edges, no wisps touching the image border. Nothing else in the image.
```

## 5. Avlägsna berg → `bg_mountains.jpg`

```
[STILBLOCK] A long horizontal band of distant mountain ridges seen from far away, on a perfectly flat solid magenta background (#FF00FF) above and below the band. Ridge tops at about 42 % of the image height, the band ends with a straight soft bottom edge at about 70 % of the image height. Strong atmospheric perspective: hazy desaturated blue and blue-green, farther ridges paler, warm sunlit slopes facing left, cool blue shadowed slopes facing right. No trees in detail, no buildings. Seamless horizontal tiling: the left and right edges must match perfectly.
```

## 6. Trädlinje med elstolpar → `mid_treeline.jpg`

```
[STILBLOCK] A horizontal strip of dense dark-green deciduous tree line and low forested hills in the middle distance, with a row of old wooden utility poles carrying gently sagging power lines running across the whole width, on a perfectly flat solid magenta background (#FF00FF) above and below. Tree tops at about 50–58 % of the image height, flat bottom edge of the strip at about 68 % of the image height. Poles evenly spaced (about 4 per image width), thin and slightly irregular. Trees lit by warm low sun from the left with golden rim light, cool blue-green shadows on the right. Seamless horizontal tiling: the left and right edges must match perfectly, including the power lines.
```

## 7. Risfält → `mid_ricefields.jpg`

```
[STILBLOCK] Wide flat green rice paddy fields in the middle ground, viewed from the side at eye level, with neat horizontal rows of young rice plants, thin earthen dividing paths and a few small irrigation channels reflecting the warm sky. The fields start with a soft natural top edge at about 62 % of the image height and fill down to the bottom edge of the image. Everything above the fields is a perfectly flat solid magenta background (#FF00FF). Golden afternoon light grazing the tops of the plants from the left, long soft shadows to the right. No buildings, no people, no road. Seamless horizontal tiling: the left and right edges must match perfectly.
```

## 8. Väg (löpytan) → `ground_road.jpg`

Det viktigaste lagret, eftersom karaktären springer här. Vägen måste vara **rak och vågrät** och ligga i rätt höjd.

```
[STILBLOCK] A straight, perfectly horizontal country road seen exactly from the side, running across the full width of the image. From top to bottom: a narrow strip of tall wild grass and small white wildflowers starting at about 78 % of the image height, then a thin gravel shoulder, then a worn grey-blue asphalt road surface from about 83 % to the bottom of the image, with one continuous faded white edge line at about 93 % of the image height. Warm golden light on the asphalt, the grass verge casting soft shadows to the right onto the road, subtle cracks and patches. Everything above the grass strip is a perfectly flat solid magenta background (#FF00FF). No cars, no road signs, no markings other than the single white line. Seamless horizontal tiling: the left and right edges must match perfectly.
```

## 9. Busskur med betongplatta → `prop_shelter.jpg`

```
[STILBLOCK] A single old rural Japanese wooden bus shelter, seen straight from the front at eye level, centered, standing on a low rectangular weathered concrete platform with a little grass growing at its edges. Open front, dark weathered wooden plank walls, a slightly sloping roof of corrugated metal over wooden beams, a long wooden bench inside and a faded paper timetable board on the back wall. Warm low sun from the left: a bright diagonal shaft of sunlight falling into the shelter from the upper left onto the back wall and bench, the rest of the interior in cool blue shade. No vending machine, no people. Isolated on a perfectly flat solid magenta background (#FF00FF) with empty space around it, no ground beyond the concrete platform.
```

## 10. Varuautomat → `prop_vending.jpg`

```
[STILBLOCK] A single old Japanese drink vending machine, seen straight from the front at eye level, centered. White and pale blue body with light rust streaks and faded stickers, a softly glowing lit display window with rows of colorful drink bottles and cans, small illuminated buttons. Warm sunlight on its left side, cool blue shade on the right side. Isolated on a perfectly flat solid magenta background (#FF00FF) with empty space around it, no ground, no shadow on the background, no readable text or brand names.
```

## 11. Stort lövträd → `prop_tree.jpg`

```
[STILBLOCK] A single large, full, round-crowned deciduous tree in summer, seen from the side at eye level, centered, with a sturdy trunk and visible roots at the base. Dense painted leaf clusters: bright warm yellow-green where the low sun hits from the left, deep cool blue-green shadows on the right and underneath, a few sky holes through the crown. Isolated on a perfectly flat solid magenta background (#FF00FF) with empty space around it, no ground, no grass under it.
```

## 12. Buskar → `prop_bushes.jpg`

```
[STILBLOCK] Three separate small roadside bushes and wild grass clumps of different sizes, arranged side by side with clear empty space between them, seen from the side at eye level. Some tiny white and yellow wildflowers. Lit by warm low sun from the left, cool shadows on the right. Isolated on a perfectly flat solid magenta background (#FF00FF), no ground.
```

---

## Valfritt: objekt som kan ersätta de svävande plattformarna

Om du vill att banan ska kännas lika verklig som referensen kan jag bygga hinder och plattformar av saker som hör hemma i miljön. Det enda kravet är att de har en **plan ovansida** att stå på.

```
[STILBLOCK] [OBJEKT], seen exactly from the side at eye level, centered, with a clearly flat walkable top surface. Lit by warm low sun from the left, cool shadows on the right. Isolated on a perfectly flat solid magenta background (#FF00FF) with empty space around it, no ground.
```

Förslag på `[OBJEKT]`:
- `a low old stone retaining wall with moss`
- `a stack of three round hay bales wrapped in pale plastic`
- `a small wooden rice storage shed with a flat tin roof`
- `a short weathered wooden fence section`
- `a concrete irrigation culvert block`

---

## Checklista innan du skickar bilderna

- [ ] Solen kommer från **vänster** i alla bilder (titta på var skuggorna hamnar)
- [ ] Bakgrunden är **ren magenta** utan toning, skugga eller glöd (gäller inte himlen)
- [ ] Ingen rosa eller lila i själva motivet
- [ ] Vägen är **vågrät** och den vita linjen ligger cirka 93 % ner i bilden
- [ ] Ingen text och inga vattenstämplar
- [ ] Lägg bilderna (JPG eller PNG) i `assets/raw/` – exakta filnamn behövs inte

När bilderna ligger på plats frilägger, skalar och gör jag dem sömlösa, och sätter in dem i banan med rätt parallaxdjup. Jag justerar också marknivån efter vägen.
