extends Node
## Kapitlets regi: titelskärm -> intro -> spel -> kapitelslut, plus paus,
## kontrollpunkter, omstart efter fall, tips och räknare.
## Ligger som noden "Flow" i varje kapitelscen; banans delar hittas via sökvägar.

const Story := preload("res://story.gd")
const Platform := preload("res://device.gd")
const Hud := preload("res://ui/hud.gd")
const Menus := preload("res://ui/menus.gd")
const StoryUI := preload("res://ui/story_ui.gd")
const Chime := preload("res://gameplay/chime.gd")

@export var chapter_id := "kap1"
@export var ground_y := 905.0
@export var goal_x := 16580.0
## Faller spelaren under den här höjden börjar hon om vid senaste hållplatsen.
@export var fall_y := 1500.0

enum State { TITLE, INTRO, PLAY, PAUSED, END }
var state := State.TITLE

@onready var level: Node2D = get_parent()
@onready var player: CharacterBody2D = level.get_node("Player")
@onready var seeds: Node2D = level.get_node("Gameplay/Seeds")
@onready var companion: Node2D = level.get_node("Gameplay/Companion")
var chimes: Array = []
var stops: Array = []
var hud: CanvasLayer
var menus: CanvasLayer
var story: CanvasLayer

var time := 0.0
var run_chimes: Array = []        ## 0/1/2 per klocka (se ui_kit.draw_chime_icon)
var respawn_point := Vector2.ZERO
var _hints_done := {}
var _start_x := 0.0
var _jumped := false
var _spot_hint: Node2D            ## platsen vars tips visas just nu
var _ran := false
var _story: Dictionary
var _glide_audio: AudioStreamPlayer
var _glide_tween: Tween


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_story = Story.chapter(chapter_id)
	if chapter_id != "kap1":         # grunderna är redan inlärda
		for key in ["move", "jump", "run", "glide", "chime"]:
			_hints_done[key] = true
	for c in level.get_node("Gameplay/Chimes").get_children():
		chimes.append(c)
	for s in level.get_node("Gameplay/Stops").get_children():
		stops.append(s)
	var music := level.get_node_or_null("Music")
	if music:
		music.process_mode = Node.PROCESS_MODE_ALWAYS

	# Vindsus i loop medan kappan är utfälld.
	var wav: AudioStreamWAV = load("res://audio/sfx/glide.wav").duplicate()
	wav.loop_mode = AudioStreamWAV.LOOP_FORWARD
	wav.loop_end = wav.data.size() / 2
	_glide_audio = AudioStreamPlayer.new()
	_glide_audio.stream = wav
	_glide_audio.volume_db = -60.0
	add_child(_glide_audio)

	hud = Hud.new()
	menus = Menus.new()
	story = StoryUI.new()
	level.add_child.call_deferred(hud)
	level.add_child.call_deferred(menus)
	level.add_child.call_deferred(story)
	await get_tree().process_frame

	# Koppla ihop banans delar.
	seeds.player = player
	seeds.collected.connect(func(n): hud.set_seeds(n, seeds.total()))
	var saved := Game.chimes_found(chapter_id)
	for c in chimes:
		c.player = player
		c.found_before = saved[c.index]
		c.found.connect(_on_chime)
		run_chimes.append(1 if saved[c.index] else 0)
	for s in stops:
		s.player = player
		s.reached.connect(_on_stop)
	companion.player = player
	companion.hints = chimes
	respawn_point = player.global_position
	_start_x = player.global_position.x
	player.jumped.connect(func(_p, _s): _jumped = true)
	player.glide_changed.connect(_on_glide)
	hud.set_chimes(run_chimes)
	hud.set_seeds(0, seeds.total())
	hud.pause_pressed.connect(_pause.bind(true))
	menus.play_chapter.connect(_on_play_chapter)
	menus.resume.connect(_pause.bind(false))
	menus.restart_stop.connect(_restart_stop)
	menus.restart_chapter.connect(_reload.bind(Game.Start.PLAY))
	menus.to_title.connect(_reload.bind(Game.Start.TITLE))
	story.skip_requested.connect(_on_skip)

	match Game.next_start:
		Game.Start.TITLE:
			_enter_title()
		Game.Start.INTRO:
			_run_intro()
		_:
			companion.appear(true)
			_start_play()


# ------------------------------------------------------------------ lägen
func _set_controls(on: bool) -> void:
	player.controllable = on
	hud.visible = on
	var touch := level.get_node_or_null("TouchControls")
	if touch and touch.has_method("set_buttons_visible"):
		touch.set_buttons_visible(on)


func _enter_title() -> void:
	state = State.TITLE
	_set_controls(false)
	menus.show_title()


func _on_play_chapter(i: int) -> void:
	var ch: Dictionary = Game.CHAPTERS[i]
	if ch.id != chapter_id:
		Game.next_start = Game.Start.PLAY if Game.intro_seen(ch.id) else Game.Start.INTRO
		get_tree().change_scene_to_file(ch.scene)
		return
	menus.close()
	if Game.intro_seen(chapter_id):
		companion.appear()
		_start_play()
	else:
		_run_intro()


func _run_intro() -> void:
	state = State.INTRO
	_set_controls(false)
	menus.close()
	story.show_skip(true)
	if _story.has("letter"):
		await story.letter(_story.letter)
	for step: Dictionary in _story.intro:
		if story.skipping:
			break
		if step.has("event"):
			_event(step.event)
		await story.caption(step.text)
	story.show_skip(false)
	story.skipping = false
	companion.appear()
	Game.mark_intro_seen(chapter_id)
	_start_play()


func _on_skip() -> void:
	pass  # bildtexten som visas tonar ut av sig själv när den får "advanced"


func _event(name: String) -> void:
	match name:
		"gust":
			Game.sfx("gust", -2.0)
			var tw := create_tween()
			tw.tween_property(level, "wind_strength", 1.5, 1.2)
			tw.tween_interval(1.6)
			tw.tween_property(level, "wind_strength", 0.6, 2.5)
			var life := level.get_node_or_null("AmbientLife")
			var cam := get_viewport().get_camera_2d()
			var cx := cam.get_screen_center_position().x if cam else 960.0
			for k in 6:
				get_tree().create_timer(0.2 * k).timeout.connect(func():
					if life:
						life.burst_leaves(Vector2(cx - 900 + 320 * k, 700 - 40 * k), 6, 900.0, ground_y))
			# Mormors vindklockor blåser förbi högt över fälten.
			for k in 3:
				var c := Chime.new()
				c.flying = true
				c.index = k
				c.fly_velocity = Vector2(900 + 120 * k, -60)
				c.position = Vector2(cx - 1150 - 260 * k, 260 + 70 * k)
				level.add_child(c)
				get_tree().create_timer(6.0).timeout.connect(c.queue_free)
		"breeze":
			Game.sfx("chime", -10.0)
			var tw := create_tween()
			tw.tween_property(level, "wind_strength", 1.1, 1.0)
			tw.tween_property(level, "wind_strength", 0.6, 3.0)
		"companion":
			companion.appear()


func _start_play() -> void:
	state = State.PLAY
	time = 0.0
	_set_controls(true)
	if not _hints_done.has("move"):
		_hint("move")


func _pause(on: bool) -> void:
	if on and state != State.PLAY:
		return
	if not on and state != State.PAUSED:
		return
	state = State.PAUSED if on else State.PLAY
	get_tree().paused = on
	hud.visible = not on
	if on:
		menus.show_pause()
	else:
		menus.close()


func _restart_stop() -> void:
	_pause(false)
	_respawn()


func _reload(start: int) -> void:
	get_tree().paused = false
	Game.next_start = start
	get_tree().reload_current_scene()


func _respawn() -> void:
	state = State.INTRO
	await story.fade_to(1.0, 0.25)
	player.respawn(respawn_point)
	await story.fade_to(0.0, 0.35)
	state = State.PLAY


func _finish() -> void:
	state = State.END
	_set_controls(false)
	hud.visible = true
	for step: Dictionary in _story.get("outro", []):
		await story.caption(step.text)
	var record := Game.finish_chapter(chapter_id, time, seeds.count)
	var ch: Dictionary = Game.CHAPTERS[Game.chapter_index(chapter_id)]
	hud.visible = false
	menus.show_end({
		"title": "Kapitel %d klart – %s" % [Game.chapter_index(chapter_id) + 1, ch.title],
		"time": time, "record": record, "chimes": run_chimes,
		"seeds": seeds.count, "seeds_total": seeds.total(),
		"next": _story.get("next", ""),
		"next_index": Game.chapter_index(chapter_id) + 1,
	})


# ------------------------------------------------------------------ händelser
func _on_chime(i: int) -> void:
	run_chimes[i] = 2
	Game.record_chime(chapter_id, i)
	hud.mark_chime(i)
	var n := run_chimes.filter(func(v): return v == 2).size()
	hud.toast("Vindklocka %d av %d" % [n, run_chimes.size()])


func _on_stop(stop: Node2D) -> void:
	respawn_point = stop.respawn_point(ground_y)
	if stop.global_position.x > _start_x + 200.0:
		hud.toast("Hållplats " + stop.stop_name)


func _on_glide(active: bool) -> void:
	if _glide_tween:
		_glide_tween.kill()
	_glide_tween = create_tween()
	if active:
		Game.sfx("cloak", -8.0)
		_hints_done["glide"] = true
		hud.hide_hint()
		if not _glide_audio.playing:
			_glide_audio.play()
		_glide_tween.tween_property(_glide_audio, "volume_db", -12.0, 0.3)
	else:
		_glide_tween.tween_property(_glide_audio, "volume_db", -60.0, 0.4)


func _hint(key: String) -> void:
	_hints_done[key] = true
	hud.hint(Story.HINTS[key][1 if Platform.is_mobile() else 0])


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel") or (event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_P):
		if state == State.PLAY:
			_pause(true)
		elif state == State.PAUSED:
			_pause(false)
		get_viewport().set_input_as_handled()


func _process(delta: float) -> void:
	if state != State.PLAY:
		return
	time += delta
	hud.set_time(time)
	var p := player.global_position
	if p.x > goal_x:
		_finish()
		return
	if p.y > fall_y:
		_respawn()
		return
	_update_hints()


func _update_hints() -> void:
	var p := player.global_position
	# Kapitlets nya moment förklaras första gången man kommer nära dem.
	for spot in get_tree().get_nodes_in_group("hint_spots"):
		if not _hints_done.has(spot.hint_key) and absf(spot.global_position.x - p.x) < 420.0:
			_hint(spot.hint_key)
			_spot_hint = spot
	if _spot_hint and absf(_spot_hint.global_position.x - p.x) > 750.0:
		_spot_hint = null
		hud.hide_hint()
	if _hints_done.has("move") and not _hints_done.has("jump") and absf(p.x - _start_x) > 250.0:
		_hint("jump")
	if _jumped and not _hints_done.has("jumped_ok"):
		_hints_done["jumped_ok"] = true
		if _hints_done.has("jump"):
			hud.hide_hint()
	if Input.is_action_pressed("run"):
		_ran = true
	if not _ran and not _hints_done.has("run") and time > 18.0:
		_hint("run")
	# Kappan förklaras första gången hon står högt uppe (tak eller trädkrona).
	if not _hints_done.has("glide") and player.is_on_floor() and p.y < 560.0:
		_hint("glide")
	if not _hints_done.has("chime"):
		for c in chimes:
			if not c.taken and absf(c.global_position.x - p.x) < 900.0 and time > 9.0:
				_hint("chime")
				break
