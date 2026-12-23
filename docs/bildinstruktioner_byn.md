# Bildinstruktioner – kapitel 2: Byn (kl. 17.15)

> **Behövs inte längre:** byns bilder byggs i kod (`blender/byn/`). Promptarna sparas som reserv.

Hana kommer in i en liten by med trähus, tegeltak, gränder och en liten affär. Hon tar sig
fram över tak, balkonger, murar och markiser. Ljuset är **varmare och lägre** än i kapitel 1.

Samma regler som i `bildinstruktioner.md` gäller: sidovy i ögonhöjd, sol från vänster,
platt magentabakgrund #FF00FF (utom himlen), ingen rosa/lila/magenta i motivet, ingen text,
störst möjliga upplösning. JPG från Gemini går bra.

**Färdiga promptar att klistra in finns i `promptar_byn.md`.** Lägg bilderna i `assets/raw/kap2/`. Filnamnen behöver inte stämma, men skriv gärna
numret först (t.ex. `05 hus.jpg`) så blir det lättare att hålla ordning.

---

## Stilblock för byn (klistra in först i varje prompt)

```
Hand-painted 2D anime background art, gouache and watercolor texture with visible soft brushwork, clean painterly shapes, cinematic and nostalgic small Japanese village in summer. Early evening around 5:15 pm: low warm orange-golden sun from the LEFT and slightly behind the scene, long soft shadows falling to the right, glowing amber rim light on left-facing edges, cool blue-teal shadows, warm peach-gold sky light. Flat side view at eye level, orthographic feeling, no perspective tilt, no top-down angle. Rich but natural colors, high detail, crisp edges.
```

## Negativt block (om det finns fält för det)

```
text, letters, kanji, signs with writing, signature, watermark, logo, frame, border, people, characters, cars, pink, purple, magenta in the subject, drop shadow on background, glow on background, gradient background, 3/4 view, top-down view, perspective street view, fisheye, blurry, photorealistic photo, 3D render, CGI
```

---

## Lagerkarta (samma höjder som kapitel 1)

```
  0 % ┌───────────────────────────────────────┐
      │ kvällshimmel                          │
 45 % │   ⌂⌂  avlägsna kullar och gårdar       │
 52 % │ ▲▲▲ bytaken i mellangrunden ▲▲▲      │
 64 % │ ───── trädgårdar, murar, häckar ───── │
 80 % │                                       │
 82 % │ ═════ dike/kantsten, gränden börjar ═ │
 89 % │ ───── karaktärens fötter ──────────── │
 93 % │ - - - mörkare rand i gatan - - - - -  │
100 % └───────────────────────────────────────┘
```

---

## Bakgrundslager (sömlösa vänster–höger, helst 32:9, annars 16:9)

### 1. Kvällshimmel

Ingen magenta här.

```
[STILBLOCK] Empty early-evening summer sky only, filling the entire image. Smooth vertical gradient from warm medium blue at the top through soft turquoise to a glowing peach-gold haze near the bottom edge. A few thin, high, wispy streaks of cloud lit warm orange on their left side. Subtle painted paper texture. No large clouds, no ground, no mountains, no sun disc visible. Seamless horizontal tiling: the left and right edges must match perfectly.
```

### 2. Avlägsna kullar med gårdar

```
[STILBLOCK] A long horizontal band of distant low green hills with terraced fields, small clusters of farmhouses with dark tiled roofs and a few dark cedar groves, seen from far away, on a perfectly flat solid magenta background (#FF00FF) above and below the band. Hill tops at about 45 % of the image height, the band ends with a straight soft bottom edge at about 70 % of the image height. Strong atmospheric perspective: hazy, soft blue-green and warm gold, sunlit slopes facing left, cool shadowed slopes facing right. Seamless horizontal tiling: the left and right edges must match perfectly.
```

### 3. Bytak i mellangrunden

```
[STILBLOCK] A horizontal strip of a traditional Japanese village in the middle distance: many overlapping dark grey-blue clay tile roofs of one- and two-story wooden houses, one larger curved temple roof, a few garden trees, a small water tower and old wooden utility poles with gently sagging power lines across the whole width, on a perfectly flat solid magenta background (#FF00FF) above and below. Roof ridges between 50 % and 58 % of the image height, flat bottom edge of the strip at about 68 % of the image height. Roofs catching warm orange light on their left slopes, walls in cool blue shade. Seamless horizontal tiling: the left and right edges must match perfectly, including the power lines.
```

### 4. Trädgårdar och murar (närmast bakom gatan)

```
[STILBLOCK] Back gardens of a Japanese village seen from the side at eye level: low grey stone walls with moss, trimmed green hedges, small vegetable plots with bamboo stakes, a few potted plants, pale wooden fences and the lower walls of houses with closed wooden shutters. The strip starts with a soft natural top edge at about 62 % of the image height and fills down to the bottom edge of the image. Everything above is a perfectly flat solid magenta background (#FF00FF). Warm low light from the left grazing the tops of the walls and hedges, long soft shadows to the right. No people, no animals, no readable signs. Seamless horizontal tiling: the left and right edges must match perfectly.
```

### 5. Gränden (löpytan)

Det viktigaste lagret. Gatan måste vara **rak och vågrät** och ligga i rätt höjd.

```
[STILBLOCK] A straight, perfectly horizontal narrow village lane seen exactly from the side, running across the full width of the image. From top to bottom: a low strip of weeds and small yellow flowers along a stone curb starting at about 78 % of the image height, then a narrow open concrete drainage gutter with a few metal grates, then a worn pale grey paved lane from about 83 % to the bottom of the image, with patches of packed earth, small cracks and one continuous slightly darker band of old paving at about 93 % of the image height. Warm orange light on the paving, soft blue shadows from the curb falling to the right. Everything above the weed strip is a perfectly flat solid magenta background (#FF00FF). No cars, no signs, no road markings. Seamless horizontal tiling: the left and right edges must match perfectly.
```

---

## Objekt (16:9 eller 1:1, motivet centrerat med luft runt)

För alla objekt: lägg till i slutet
`Isolated on a perfectly flat solid magenta background (#FF00FF) with empty space around it, no ground, no shadow on the background.`

Hana ska kunna **stå på** taknockar, balkonger, murar och markiser, så de ska vara tydliga och
inte för branta.

### 6. Lågt trähus (ett plan)

```
[STILBLOCK] A single old one-story Japanese wooden house seen exactly from the long side at eye level, centered. Dark weathered wooden walls, sliding paper and glass doors partly open, a narrow wooden veranda along the front, a gently sloping dark grey clay tile roof with a long straight horizontal ridge on top and deep eaves. A wind chime hook under the eaves (empty). Warm orange sun on the left end and roof slope, cool blue shade on the right.
```

### 7. Tvåvåningshus med balkong

```
[STILBLOCK] A single two-story Japanese wooden village house seen exactly from the side at eye level, centered. Ground floor with a sliding wooden door and potted plants, a small lower tile roof running across between the floors, an upper floor with a wooden balcony and a straight railing, then a gently sloping dark grey clay tile roof with a straight horizontal ridge. Warm orange sun on the left, cool blue shade on the right.
```

### 8. Liten affär med markis

Markisen blir en studsmatta i spelet.

```
[STILBLOCK] A small old Japanese village corner shop seen straight from the front at eye level, centered. One story, wooden facade with glass sliding doors, shelves of goods visible inside in warm light, a slanted striped canvas awning in faded teal and cream stretched out over the entrance, wooden crates of vegetables and a small bench in front, a low flat tin roof above. Blank wooden sign board with no writing. Warm orange sun on the left, cool blue shade on the right.
```

### 9. Vitt förrådshus (kura)

```
[STILBLOCK] A single traditional Japanese storehouse (kura) seen exactly from the side at eye level, centered. Thick white plaster walls with a black and grey diamond-patterned lower wall, one small heavy wooden window shutter, a compact dark tile roof with a straight flat ridge on top. Warm orange light on the left wall, cool blue shade on the right.
```

### 10. Stenmur med häck

```
[STILBLOCK] A long low stone garden wall with moss, about chest height, with a neatly trimmed green hedge growing on top of it, seen exactly from the side at eye level, centered. The top of the hedge is flat and level. Warm low light from the left, cool shadows on the right.
```

### 11. Vattentunnor och lådor

```
[STILBLOCK] A small group of old wooden rain barrels and stacked wooden crates, with a watering can and a couple of clay pots, seen from the side at eye level, centered. The tallest crates have flat walkable tops at different heights, like a little staircase. Warm low light from the left, cool shadows on the right.
```

### 12. Trädgårdsträd (kaki)

```
[STILBLOCK] A single medium-sized persimmon tree in summer seen from the side at eye level, centered, with a slightly crooked trunk and a wide, layered, fairly flat-topped crown of glossy green leaves with a few small unripe green-orange fruits. Bright warm leaves where the sun hits from the left, cool blue-green shadows on the right and underneath.
```

### 13. Katter (valfritt men roligt)

Två bilder, eller båda på samma bild med luft emellan. Undvik grå-rosa toner i öron och nos.

```
[STILBLOCK] Two separate small village cats seen from the side, with clear empty space between them: one ginger-and-white cat sitting upright with its tail curled around its paws, and one black cat lying stretched out lazily. Warm orange rim light from the left, cool shadows on the right.
```

---

## Valfritt: mellanbild mellan kapitel 1 och 2

En bild som visas med 1–2 meningar text när kapitel 2 börjar. Ingen magenta här, 16:9.

```
[STILBLOCK] A wide scenic view of a winding country road leading down from rice fields into a small Japanese village with dark tile roofs, a few trees and a temple roof, early evening, warm orange sun from the left, long shadows, a few leaves swirling in the wind above the road. No people.
```

---

## Checklista

- [ ] Solen från **vänster** i alla bilder, och ljuset varmare/orange jämfört med kapitel 1
- [ ] Ren magenta bakom allt utom himlen och mellanbilden
- [ ] Ingen rosa eller lila i motivet (inte heller i markisen eller kattnosar)
- [ ] Gränden är **vågrät** och den mörkare randen ligger cirka 93 % ner
- [ ] Taknockar, balkonger och murkrön är raka och tydliga
- [ ] Ingen text, inga skyltar med skrift
- [ ] Allt ligger i `assets/raw/kap2/`
