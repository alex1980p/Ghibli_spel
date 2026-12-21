extends Node2D
## Vindklocka (fūrin): glasklocka med en pappersremsa som fladdrar i vinden.
## Klingar då och då när spelaren är i närheten, så att den går att hitta på
## hörseln. Ligger den gömd bakom en trädkrona syns bara små glimtar.
## Används också (flying = true) för klockorna som blåser förbi i introt.

signal found(index: int)

@export var index := 0
## Ritas bakom lövverket; glimtar ritas framför så att man anar den.
@export var hidden_in_foliage := false
@export var pickup_radius := 100.0

const GLASS := Color(0.78, 0.92, 1.0, 0.6)
const PAPER := [Color(1.0, 0.9, 0.55), Color(0.75, 0.88, 1.0), Color(1.0, 0.78, 0.72)]

var player: Node2D
var taken := false
var found_before := false     ## hittad i en tidigare omgång: ritas blekare
var flying := false
var fly_velocity := Vector2.ZERO
var _time := 0.0
var _ring_timer := 2.0
var _vanish := -1.0           ## >= 0: håller på att lyftas bort efter upplockning
var _audio: AudioStreamPlayer2D
var _glint: Node2D


func _ready() -> void:
	_time = randf() * 10.0
	_ring_timer = randf_range(1.0, 3.0)
	scale = Vector2(1.7, 1.7)
	if flying:
		return
	_audio = AudioStreamPlayer2D.new()
	_audio.stream = Game.SFX.chime
	_audio.max_distance = 2200.0
	_audio.attenuation = 1.6
	_audio.volume_db = -6.0
	add_child(_audio)
	if hidden_in_foliage:
		z_index = -3
		_glint = Node2D.new()
		_glint.z_as_relative = false
		_glint.z_index = 2
		_glint.draw.connect(_draw_glints)
		add_child(_glint)


func _process(delta: float) -> void:
	_time += delta
	if flying:
		position += fly_velocity * delta
		fly_velocity.y += sin(_time * 2.0) * 30.0 * delta
		rotation = 0.35 * sin(_time * 6.0)
		queue_redraw()
		return
	if _vanish >= 0.0:
		_vanish += delta
		position.y -= 120.0 * delta
		modulate.a = clampf(1.0 - _vanish / 1.1, 0.0, 1.0)
		if _vanish > 1.1:
			hide()
			set_process(false)
		queue_redraw()
		return
	if player and not taken:
		var chest := player.global_position + Vector2(0, -130)
		var d := global_position.distance_to(chest)
		if d < pickup_radius:
			_collect()
			return
		_ring_timer -= delta
		if _ring_timer <= 0.0:
			_ring_timer = randf_range(2.6, 4.8)
			if d < 2000.0:
				_audio.pitch_scale = randf_range(0.97, 1.04)
				_audio.play()
	queue_redraw()
	if _glint:
		_glint.queue_redraw()


func _collect() -> void:
	taken = true
	_vanish = 0.0
	Game.sfx("chime_found", -2.0)
	found.emit(index)


func _wind() -> float:
	var level := get_parent()
	while level and not level.has_method("wind_gust"):
		level = level.get_parent()
	return float(level.wind_gust(global_position.x)) if level else 0.4


func _draw() -> void:
	var wind := _wind() if not flying else 1.0
	var sway := 0.10 * sin(_time * 1.7) + 0.22 * wind * (0.6 + 0.4 * sin(_time * 3.1))
	var a := 1.0 if not found_before else 0.55
	# Ett mjukt sken så att den syns mot himlen och lövverket.
	var pulse := 0.8 + 0.2 * sin(_time * 2.2)
	draw_circle(Vector2(0, 40), 46.0, Color(1.0, 0.9, 0.6, 0.06 * pulse * a))
	draw_circle(Vector2(0, 40), 28.0, Color(1.0, 0.95, 0.75, 0.10 * pulse * a))
	draw_set_transform(Vector2.ZERO, sway, Vector2.ONE)
	draw_line(Vector2(0, 0), Vector2(0, 20), Color(0.25, 0.2, 0.18, 0.9 * a), 1.5, true)
	# Glaskupan (halvklot) med kant och reflex.
	var dome := PackedVector2Array()
	for k in 17:
		var ang := PI + PI * k / 16.0
		dome.append(Vector2(cos(ang) * 17.0, 40.0 + sin(ang) * 20.0))
	dome.append(Vector2(17.0, 41.0))
	dome.append(Vector2(-17.0, 41.0))
	draw_colored_polygon(dome, Color(GLASS, GLASS.a * a))
	draw_polyline(dome, Color(1, 1, 1, 0.85 * a), 1.6, true)
	draw_arc(Vector2(0, 40), 13.0, PI * 1.15, PI * 1.45, 8, Color(1, 1, 1, 0.9 * a), 2.2, true)
	# Målad guldfisk och en våglinje.
	draw_circle(Vector2(6, 32), 3.8, Color(0.92, 0.32, 0.25, 0.9 * a))
	draw_line(Vector2(-12, 36), Vector2(-4, 34), Color(0.3, 0.5, 0.85, 0.8 * a), 1.4, true)
	# Kläpp och snöre.
	draw_line(Vector2(0, 22), Vector2(0, 52), Color(0.25, 0.2, 0.18, 0.9 * a), 1.2, true)
	draw_circle(Vector2(0, 44), 2.4, Color(0.85, 0.75, 0.55, a))
	# Pappersremsan fladdrar mer än klockan.
	var flutter := 0.25 * sin(_time * 5.3 + index) * (0.4 + wind) + 0.3 * wind
	draw_set_transform(Vector2(0, 52).rotated(sway), sway + flutter, Vector2.ONE)
	var col: Color = PAPER[index % PAPER.size()]
	var strip := PackedVector2Array([Vector2(-6, 0), Vector2(6, 0), Vector2(6.5, 44), Vector2(-5.5, 46)])
	draw_colored_polygon(strip, Color(col, 0.95 * a))
	draw_polyline(strip + PackedVector2Array([strip[0]]), Color(0.3, 0.25, 0.2, 0.35 * a), 1.0, true)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


## Glimtar som syns genom lövverket (för gömda klockor).
func _draw_glints() -> void:
	if taken:
		return
	for k in 4:
		var ph := fmod(_time * 0.6 + k * 0.27, 1.0)
		var alpha := sin(ph * PI)
		var p := Vector2(18.0 * sin(k * 2.3 + _time * 0.4), 30.0 + 22.0 * cos(k * 1.7)) + Vector2(0, -20.0 * ph)
		_glint.draw_circle(p, 1.8 + 1.5 * alpha, Color(1.0, 0.97, 0.8, 0.85 * alpha))
		_glint.draw_line(p - Vector2(6 * alpha, 0), p + Vector2(6 * alpha, 0), Color(1, 1, 1, 0.6 * alpha), 1.0, true)
		_glint.draw_line(p - Vector2(0, 6 * alpha), p + Vector2(0, 6 * alpha), Color(1, 1, 1, 0.6 * alpha), 1.0, true)
