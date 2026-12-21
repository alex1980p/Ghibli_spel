extends RefCounted
## Berättelsens texter per kapitel. Hålls här så att de är lätta att ändra
## utan att leta i koden.
##
## letter:  brevet som visas före kapitlet (rubrik, brödtext, underskrift)
## intro:   bildtexter i spelet; "event" kör något i scenen samtidigt
## outro:   bildtexter när kapitlets sista hållplats nås
## next:    teaser för nästa kapitel på slutskärmen

const HERO := "Hana"

const CHAPTERS := {
	"kap1": {
		"letter": {
			"greeting": "Kära Hana!",
			"body": "I kväll är det sommarfest i byn vid havet, med lyktor och vindklockor i varje fönster. Ta femtiden från hållplatsen vid risfälten, så möts vi vid lyktorna.",
			"sign": "Kram, Mormor",
		},
		"intro": [
			{"text": "Klockan blir fem. Ingen buss kommer."},
			{"text": "En sen stormby drar genom dalen …", "event": "gust"},
			{"text": "… och för med sig något som klingar högt över fälten."},
			{"text": "Mormors vindklockor. Stormen har spritt dem längs hela vägen."},
			{"text": "En liten virvel av löv stannar vid Hanas fötter, som om den väntade på henne.", "event": "companion"},
			{"text": "– Då går jag. Det är bara fem hållplatser till mormor."},
		],
		"outro": [
			{"text": "Vägen svänger ner mot byn. Någonstans där borta väntar mormor."},
		],
		"next": "Nästa hållplats: Byn – tegeltak, gränder och tvättlinor som gungar i vinden.",
	},
}

## Tips som visas första gången de behövs. Nyckel -> [dator, mobil].
const HINTS := {
	"move": ["Piltangenterna eller A och D för att gå", "Knapparna nere till vänster för att gå"],
	"jump": ["Mellanslag för att hoppa – håll in för högre hopp", "Stora knappen till höger för att hoppa – håll in för högre hopp"],
	"run": ["Håll Shift för att springa och hoppa längre", "Springknappen slår på springet – då hoppar du längre"],
	"glide": ["Tryck hopp igen i luften och håll in – kappan bär dig i vinden", "Tryck hopp igen i luften och håll in – kappan bär dig i vinden"],
	"chime": ["Vindklockor klingar när du är nära. Lyssna efter dem!", "Vindklockor klingar när du är nära. Lyssna efter dem!"],
}


static func chapter(id: String) -> Dictionary:
	return CHAPTERS.get(id, {})
