extends Node
## Autoload "Game": det som ska finnas kvar mellan scener och spelomgångar.
## - Kapitellistan och sparade framsteg (user://save.cfg, i webbläsaren IndexedDB)
## - Ljudeffekter (Game.sfx("seed")) och ljud av/på
## - Vad nästa laddning av ett kapitel ska börja med (titel, intro eller direkt spel)

const SAVE_PATH := "user://save.cfg"

## Resans fem hållplatser. scene = "" betyder att kapitlet inte är byggt än.
const CHAPTERS := [
	{"id": "kap1", "title": "Busshållplatsen", "clock": "16.30", "scene": "res://main.tscn", "chimes": 3},
	{"id": "kap2", "title": "Byn", "clock": "17.15", "scene": "res://kap2.tscn", "chimes": 3},
	{"id": "kap3", "title": "Floden och bron", "clock": "18.00", "scene": "", "chimes": 3},
	{"id": "kap4", "title": "Skogen", "clock": "18.45", "scene": "", "chimes": 3},
	{"id": "kap5", "title": "Festen på kullen", "clock": "19.30", "scene": "", "chimes": 3},
]

const SFX := {
	"chime": preload("res://audio/sfx/chime.wav"),
	"chime_found": preload("res://audio/sfx/chime_found.wav"),
	"seed": preload("res://audio/sfx/seed.wav"),
	"checkpoint": preload("res://audio/sfx/checkpoint.wav"),
	"gust": preload("res://audio/sfx/gust.wav"),
	"click": preload("res://audio/sfx/click.wav"),
	"cloak": preload("res://audio/sfx/cloak.wav"),
	"boing": preload("res://audio/sfx/boing.wav"),
	"meow": preload("res://audio/sfx/meow.wav"),
}

enum Start { TITLE, INTRO, PLAY }
## Hur nästa kapitelladdning börjar. Första gången spelet startar: titelskärmen.
var next_start := Start.TITLE

var sound_on := true
var _cfg := ConfigFile.new()
var _players: Array[AudioStreamPlayer] = []


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_cfg.load(SAVE_PATH)
	sound_on = bool(_cfg.get_value("settings", "sound", true))
	_apply_sound()
	for i in 8:
		var p := AudioStreamPlayer.new()
		p.process_mode = Node.PROCESS_MODE_ALWAYS
		add_child(p)
		_players.append(p)


# ------------------------------------------------------------------ ljud
func sfx(name: String, volume_db := 0.0, pitch := 1.0) -> void:
	for p in _players:
		if not p.playing:
			p.stream = SFX[name]
			p.volume_db = volume_db
			p.pitch_scale = pitch
			p.play()
			return


func set_sound(on: bool) -> void:
	sound_on = on
	_cfg.set_value("settings", "sound", on)
	_save()
	_apply_sound()


func _apply_sound() -> void:
	AudioServer.set_bus_mute(0, not sound_on)


# ------------------------------------------------------------------ framsteg
func chapter_index(id: String) -> int:
	for i in CHAPTERS.size():
		if CHAPTERS[i].id == id:
			return i
	return -1


func is_built(i: int) -> bool:
	return i >= 0 and i < CHAPTERS.size() and CHAPTERS[i].scene != ""


func is_unlocked(i: int) -> bool:
	return i == 0 or is_completed(CHAPTERS[i - 1].id)


func is_completed(id: String) -> bool:
	return bool(_cfg.get_value(id, "completed", false))


func has_any_progress() -> bool:
	return _cfg.has_section("kap1")


func best_time(id: String) -> float:
	return float(_cfg.get_value(id, "best_time", 0.0))


func best_seeds(id: String) -> int:
	return int(_cfg.get_value(id, "best_seeds", 0))


## Vilka vindklockor som någon gång hittats (de sparas direkt när man tar dem).
func chimes_found(id: String) -> Array:
	var n: int = CHAPTERS[chapter_index(id)].chimes
	var saved: Array = _cfg.get_value(id, "chimes", [])
	var out := []
	for i in n:
		out.append(i < saved.size() and bool(saved[i]))
	return out


func record_chime(id: String, index: int) -> void:
	var c := chimes_found(id)
	c[index] = true
	_cfg.set_value(id, "chimes", c)
	_save()


## Sparar ett avslutat kapitel; returnerar true om tiden är nytt rekord.
func finish_chapter(id: String, time: float, seeds: int) -> bool:
	var best := best_time(id)
	var record := best <= 0.0 or time < best
	if record:
		_cfg.set_value(id, "best_time", time)
	_cfg.set_value(id, "best_seeds", maxi(seeds, best_seeds(id)))
	_cfg.set_value(id, "completed", true)
	_save()
	return record


func intro_seen(id: String) -> bool:
	return bool(_cfg.get_value(id, "intro_seen", false))


func mark_intro_seen(id: String) -> void:
	_cfg.set_value(id, "intro_seen", true)
	_save()


func _save() -> void:
	_cfg.save(SAVE_PATH)


static func format_time(sec: float) -> String:
	var s := int(sec)
	return "%d:%02d" % [s / 60, s % 60]
