extends Node2D
## Bykatt på ett tak: slår med svansen, blinkar och följer Hana med blicken.
## Kommer hon nära reser den öronen och jamar en gång. Nodens position = tassarna.

@export var coat := Color("2f2a2b")
@export var belly := Color("2f2a2b")
@export var flip := false

const RIM := Color(1.0, 0.74, 0.42)
var _time := randf() * 10.0
var _look := 0.0
var _alert := 0.0
var _said := false
var _player: Node2D


func _ready() -> void:
	z_index = -1
	scale = Vector2(-1.25 if flip else 1.25, 1.25)
	await get_tree().process_frame
	_player = get_tree().get_first_node_in_group("player")


func _process(delta: float) -> void:
	_time += delta
	if _player:
		var d := _player.global_position - global_position
		var near := d.length() < 330.0
		_look = lerpf(_look, clampf(d.x / 300.0, -1.0, 1.0) * (-1.0 if flip else 1.0) if d.length() < 900.0 else 0.0, 1.0 - exp(-5.0 * delta))
		_alert = move_toward(_alert, 1.0 if near else 0.0, delta * 4.0)
		if near and not _said:
			_said = true
			Game.sfx("meow", -8.0, randf_range(0.95, 1.15))
		elif d.length() > 1500.0:
			_said = false
	queue_redraw()


func _blob(c: Vector2, r: Vector2, col: Color) -> void:
	var pts := PackedVector2Array()
	for i in 28:
		pts.append(c + Vector2(cos(i * TAU / 28.0) * r.x, sin(i * TAU / 28.0) * r.y))
	draw_colored_polygon(pts, col)


func _draw() -> void:
	var breath := sin(_time * 1.8) * 0.6
	# Svansen: slår lugnt, snabbare när den är nyfiken.
	var tail := PackedVector2Array()
	for i in 12:
		var t := i / 11.0
		tail.append(Vector2(20 + 30 * t, -6 - 20 * t * t + sin(_time * (1.6 + 2.5 * _alert) - t * 2.4) * 9.0 * t))
	for i in 11:
		draw_line(tail[i], tail[i + 1], coat, 8.0 - 3.0 * i / 11.0, true)
	# Kroppen: ljus kant mot solen till vänster, sedan pälsen ovanpå.
	var rim_x := 2.0 if flip else -2.0
	_blob(Vector2(4 + rim_x, -20), Vector2(20, 21 + breath), RIM)
	_blob(Vector2(4, -20), Vector2(20, 20 + breath), coat)
	_blob(Vector2(-6 + rim_x, -28), Vector2(13, 20), RIM)
	_blob(Vector2(-6, -28), Vector2(13, 20 + breath), coat)
	_blob(Vector2(-9, -24), Vector2(6, 12), belly)
	draw_line(Vector2(-11, -16), Vector2(-12, -1), coat, 7.0, true)
	draw_line(Vector2(-3, -16), Vector2(-3, -1), coat, 7.0, true)
	_blob(Vector2(-13, -1.5), Vector2(6, 3), belly)
	_blob(Vector2(-4, -1.5), Vector2(6, 3), belly)
	# Huvudet.
	var h := Vector2(-8 + 4.0 * _look, -54 - 2.0 * _alert + breath)
	for s: float in [-1.0, 1.0]:
		var ear := 15.0 + 3.0 * _alert + (2.0 if fmod(_time + s, 5.0) < 0.15 else 0.0)
		draw_colored_polygon(PackedVector2Array([h + Vector2(s * 14, -4), h + Vector2(s * 11, -5 - ear), h + Vector2(s * 2, -11)]), coat)
	_blob(h + Vector2(rim_x, 0), Vector2(15, 12.5), RIM)
	_blob(h, Vector2(15, 12.5), coat)
	_blob(h + Vector2(4 * _look, 5), Vector2(6, 4.5), belly)
	var open := 0.12 if fmod(_time, 4.3) < 0.16 else 0.75 + 0.25 * _alert
	for s: float in [-1.0, 1.0]:
		var e := h + Vector2(s * 6.0 + 4.0 * _look, -1)
		_blob(e, Vector2(3.4, 3.6 * open), Color(0.95, 0.8, 0.35))
		_blob(e + Vector2(_look, 0), Vector2(1.3, 3.2 * open), Color(0.08, 0.06, 0.06))
	draw_circle(h + Vector2(4 * _look, 4), 1.5, Color(0.45, 0.3, 0.26))
