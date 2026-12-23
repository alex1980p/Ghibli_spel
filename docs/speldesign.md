# Speldesign – förslag på den längre resan

Status: **fas 1 och 2 klara** (december 2026) – kapitel 1 är spelbart med story, glidflyg,
vindklockor, lövfrön, hållplatser, titelskärm och sparning. Kapitel 2, Byn, har
takvägar, studsande markiser, tvättlinor och katter; alla dess bilder är byggda i kod.
Nästa: fas 3, Floden och bron.

## Kort sagt

Spelet blir en resa längs en landsväg från eftermiddag till kväll, i **fem kapitel**.
Varje kapitel har en egen miljö, ett nytt moment att lära sig och en egen tid på dygnet.
Landskapet förändras alltså både i form och i ljus, så att det känns som en riktig resa
och inte som samma bit som upprepas.

## Story: "Sista bussen"

Huvudpersonen (namnförslag: **Hana**) väntar vid busshållplatsen för att åka till
mormors by, där sommarfesten hålls i kväll. Bussen kommer, men stormbyar har
dragit fram genom dalen, och bussen vänder om. Hon bestämmer sig för att gå.

Stormen har blåst bort byns **vindklockor** (fūrin, de små glasklockorna som hängs
upp på sommaren) och spritt dem längs hela vägen. Utan dem blir festen tyst.
En liten vindande som syns som en virvel av löv, **Fläkten**, följer med henne och
visar vägen. Den hör ihop med spelets vindsystem: när Fläkten blåser rör sig gräs,
träd och löv runt omkring.

- Berättelsen förmedlas med få ord: ett brev från mormor i början, en kort målad bild
  med 1–2 meningar mellan kapitlen, och några pratbubblor från folk längs vägen.
- **Slutet:** Hana når festen i skymningen. Antalet vindklockor du hittat avgör hur
  mycket av festen som ljuder och lyser upp i slutscenen, vilket ger en anledning att
  spela om och hitta alla.
- Inget våld. Utmaningen kommer från hopp, timing, vind och vatten, inte från strider.

## Längd

| | Nu | Förslag |
|-|-|-|
| Banlängd | ca 13 000 px (≈ 80 m, 1–2 min) | 5 kapitel × ca 16 000 px = **≈ 80 000 px (≈ 500 m)** |
| Första genomspelningen | – | **25–40 min**, med misslyckade hopp och letande |
| Snabbaste genomspelning | – | ca 6–8 min, för den som tävlar mot sig själv |

Varje kapitel tar 4–8 minuter, vilket passar en mobilpaus. Det går att utöka med
fler kapitel senare utan att bygga om något.

## Kapitlen

| # | Kapitel | Tid | Miljö | Nytt moment |
|-|-|-|-|-|
| 1 | **Busshållplatsen** | 16.30 | Landsväg vid risfälten: busskur, tegelbruk, gammal skola, lönnar, helgedom | Gå, springa, hoppa, samla vindklockor |
| 2 | **Byn** | 17.15 | Trähus med tegeltak, gränder, tvättlinor, en liten affär, katter på taken | Hoppa mellan tak, studsa på markiser, gungande tvättlinor |
| 3 | **Floden och bron** | 18.00 | Översvämmade risfält, flod, trästockar, gammal hängbro med lösa plankor | Vatten (faller du i börjar du om vid senaste kontrollpunkten), flytande stockar, plankor som rasar |
| 4 | **Skogen** | 18.45 | Ceder- och bambuskog, ljusstrimmor, mossiga stenar, eldflugor i skymningen | **Glidflyg med kappan** och uppvindar som lyfter, bambu som fjädrar |
| 5 | **Festen på kullen** | 19.30 | Kustkulle mot havet, lyktor, festivalstånd, solnedgång | Stormbyar som knuffar dig, avslutande lång glidflygning till festen |

Ljuset ändras gradvis med befintliga `color_grade` och himmelslager: guldigt i kapitel 1,
varmt orange i byn, rosa och lila över floden, blåskymning i skogen och lyktsken i finalen.

## Det som ska göra spelet roligt

**Ett nytt moment per kapitel.** Varje kapitel lär ut en sak i lugn takt, prövar den
på riktigt och kombinerar den sedan med det tidigare. Svårigheten ökar utan att
spelet blir orättvist.

**Glidflyg, spelets signatur.** Håll inne hopp i luften så vecklar Hana ut kappan och
glider. Vindbyarna som redan finns i spelet bär henne: medvind ger längre glid och
uppvindar lyfter. Det knyter ihop vindsystemet med själva spelandet.

**Samla saker:**
- **Lövfrön** ligger i små stråk och visar vägen. Plockar du många i rad blir det en kedja med ljud.
- **3 vindklockor per kapitel** är gömda på svåra eller hemliga ställen: högt upp i en trädkrona, bakom ett tak, under bron.
- Varje kapitel får en tid och ett antal klockor att slå. Det ger anledning att spela om.

**Rättvist misslyckande:**
- Inga liv. Den som faller i vattnet eller ner i en ravin börjar om vid närmaste **busshållplatsskylt**, som fungerar som kontrollpunkt med 30–60 sekunders mellanrum.
- Omstarten tar mindre än en sekund, så det känns okej att försöka igen.

**Mjuka hjälpmedel för ett bättre hopp:**
- Hoppet går fortfarande att göra en kort stund efter att man lämnat en kant ("coyote time").
- Ett hopp som trycks in strax före landning räknas ("jump buffer").
- Hoppets höjd beror på hur länge knappen hålls.
- De här hjälpmedlen märks inte, men gör att hoppen känns precisa, särskilt på mobil.

**Saker som rör sig:** krokar på tvättlinor, flytande stockar, plankor som rasar,
kråkor som flyger lågt i ett mönster, bambu som slungar uppåt och vindbyar man ser
komma i gräset innan de når en.

**Meny och sparning:**
- En titelskärm med kapitelval.
- Framsteg, bästa tider och hittade klockor sparas i enheten, så man kan fortsätta senare.

## Vad som behövs per kapitel

**Bilder (byggs i kod med Blender + akvarellfilter, som kapitel 1 och 2):**
- 4–5 bakgrundslager: himmel med rätt tid på dygnet, fjärran, mellangrund, mark.
- 8–12 objekt: hus, tak, bro, stockar, träd, buskar, stenar och liknande.

**Jag bygger:**
- banan, mekaniken, effekterna och småfigurerna (vindklocka, skylt, Fläkten, kråkor)
- ljudeffekter, som jag kan göra själv

**Musik:** samma låt fungerar, men ett eget spår för byn eller skogen gör stor skillnad.
Vill du lägga till fler låtar i `audio/` använder jag dem.

## Teknik som behöver byggas om

- **Ett kapitel per scen:** `gen_main.py` görs om till en generator som läser en banbeskrivning per kapitel, så att varje kapitel blir en egen scen. Mobilen laddar då bara ett kapitel i taget, vilket håller minne och nedladdning nere.
- **Gemensamma delar:** spelare, kamera, effekter, vind och pekkontroller blir en delad scen som alla kapitel använder.
- **Banans höjd:** kameran får kunna följa lite uppåt och nedåt, för träd, tak och raviner. I dag är den låst till vägens höjd.
- **Hopptestet** körs per kapitel, så att alla hopp garanterat går att klara.

## Arbetsordning (varje fas går att spela och publicera)

| Fas | Innehåll | Behövs från dig |
|-|-|-|
| **1** | Kapitelsystem, kontrollpunkter, omstart, lövfrön och vindklockor, glidflyg, hoppkänsla, titelskärm, sparning. Dagens bana görs om till ett riktigt **kapitel 1** med story-intro. | Inget, jag gör småfigurerna själv |
| **2** | Kapitel 2: Byn | Inget, bilderna byggs i kod |
| **3** | Kapitel 3: Floden och bron, med vattenshader och flytande stockar | Bilder |
| **4** | Kapitel 4: Skogen, med glidflyg på riktigt och eldflugor | Bilder |
| **5** | Kapitel 5: Festen, slutscen och eftertexter | Bilder, gärna en låt till |

Fas 1 är den viktigaste: när grundkänslan är rolig blir varje nytt kapitel mest
nya bilder och en ny bana.
