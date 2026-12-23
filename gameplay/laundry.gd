extends Node2D
## Tvättlina mellan två hus. Linan går att gå på: den sviktar under fötterna,
## och ett hopp från den blir lite högre. Tvätten vajar i samma vind som resten.
## Nodens position är linans vänstra fäste.

@export var width := 500.0
@export var boost := 330.0          ## extra hoppfart från linan (px/s)
@export var seed_value := 1
@export var hint_key := "rope"

const COLORS := [Color("efe4c8"), Color("6a9b98"), Color("c98a4e"), Color("5a7290"), Color("f3ecdc"), Color("d9b67e")]
const INK := Color(0.16, 0.11, 0.09, 0.8)
const SAG := 14.0

var _body: AnimatableBody2D
var _player: CharacterBody2D
var _items: Array[Dictionary] = []
var _y := 0.0
var _v := 0.0
var _time := 0.0
var _foot := 0.5
var _load := 0.0


func _ready() -> void:
	add_to_group("hint_spots")
	z_index = -1
	_body = AnimatableBody2D.new()
	_body.name = "Rope"
	_body.sync_to_physics = false
	var cs := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(width, 20)
	cs.shape = shape
	cs.position = Vector2(width * 0.5, 10 + SAG)
	cs.one_way_collision = true
	_body.add_child(cs)
	add_child(_body)
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var x := 40.0
	while x < width - 90.0:
		var kind := rng.randi() % 3
		var w: float = [rng.randf_range(80, 120), 62.0, rng.randf_range(56, 74)][kind]
		if x + w > width - 30.0:
			break
		_items.append({"x": x, "w": w, "h": [rng.randf_range(110, 150), 84.0, rng.randf_range(80, 110)][kind],
			"kind": kind, "c": COLORS[rng.randi() % COLORS.size()], "p": rng.randf() * TAU})
		x += w + rng.randf_range(14, 40)
	await get_tree().process_frame
	_player = get_tree().get_first_node_in_group("player")
	if _player:
		_player.landed.connect(func(_p, impact, s):
			if s == _body:
				_v += impact * 0.22)
		_player.jumped.connect(func(_p, s):
			if s == _body:
				_v += 260.0
				_player.velocity.y -= boost)


func _physics_process(delta: float) -> void:
	var on: bool = _player != null and _player.is_on_floor() and _player._surface == _body
	_load = move_toward(_load, 1.0 if on else 0.0, delta * 6.0)
	if on:
		_foot = clampf((_player.global_position.x - global_position.x) / width, 0.03, 0.97)
	# Mjukast mitt på linan, stramt vid fästena.
	var target := 34.0 * 4.0 * _foot * (1.0 - _foot) if on else 0.0
	_v += (150.0 * (target - _y) - 9.0 * _v) * delta
	_v = clampf(_v, -420.0, 420.0)
	_y = clampf(_y + _v * delta, -16.0, 62.0)
	_body.position.y = _y


func _rope(t: float) -> float:
	var free := (SAG + _y * 0.6) * 4.0 * t * (1.0 - t)
	var bent := (SAG + _y) * (t / _foot if t < _foot else (1.0 - t) / (1.0 - _foot))
	return lerpf(free, bent, _load)


func _process(delta: float) -> void:
	_time += delta
	queue_redraw()


func _draw() -> void:
	var wind := 0.4
	var level := get_tree().current_scene
	if level and level.has_method("wind_gust"):
		wind = level.wind_gust(global_position.x)
	for it in _items:
		_cloth(it, wind)
	var pts := PackedVector2Array()
	for i in 41:
		pts.append(Vector2(width * i / 40.0, _rope(i / 40.0)))
	draw_polyline(pts, INK, 5.0, true)
	draw_polyline(pts, Color(0.86, 0.76, 0.58), 2.6, true)


func _cloth(it: Dictionary, wind: float) -> void:
	var w: float = it.w
	var h: float = it.h
	var swing := wind * (46.0 + 16.0 * sin(_time * 2.3 + it.p)) + 5.0 * sin(_time * 1.3 + it.p) + _v * 0.03
	var at := func(u: float, v: float) -> Vector2:
		var x: float = it.x + u * w
		return Vector2(x + swing * v * v + 3.0 * wind * sin(_time * 5.0 + it.p + v * 5.0) * v,
			_rope(clampf(x / width, 0.0, 1.0)) + v * h - absf(swing) * 0.18 * v * v + 3.0 * sin(u * 7.0 + it.p + _time * 2.0) * v)
	var outline: Array
	match it.kind:
		1:  # skjorta
			outline = [[0.22, 0], [0.4, 0.05], [0.6, 0.05], [0.78, 0], [1.12, 0.32], [0.95, 0.47], [0.8, 0.34], [0.8, 1], [0.2, 1], [0.2, 0.34], [0.05, 0.47], [-0.12, 0.32]]
		2:  # byxor
			outline = [[0.05, 0], [0.95, 0], [1.0, 1], [0.6, 1], [0.5, 0.42], [0.4, 1], [0.0, 1]]
		_:  # lakan/handduk
			outline = [[0, 0], [0.5, 0.01], [1, 0], [1, 0.33], [1, 0.66], [1, 1], [0.66, 1], [0.33, 1], [0, 1], [0, 0.66], [0, 0.33]]
	var poly := PackedVector2Array()
	var cols := PackedColorArray()
	var c: Color = it.c
	for q: Array in outline:
		poly.append(at.call(q[0], q[1]))
		# Låg sol från vänster: varm vänsterkant, sval skugga åt höger.
		cols.append((c * Color(1.06, 0.98, 0.86)).lerp(c * Color(0.62, 0.66, 0.78), clampf(q[0], 0.0, 1.0) * 0.8 + 0.15 * q[1]))
	draw_polygon(poly, cols)
	for k in 2:   # veck
		var u := 0.36 + 0.3 * k
		draw_polyline(PackedVector2Array([at.call(u, 0.1), at.call(u + 0.03, 0.4)]), Color(0.2, 0.16, 0.2, 0.22), 2.0, true)
	poly.append(poly[0])
	draw_polyline(poly, INK, 2.2, true)
	for u: float in ([0.12, 0.88] if it.kind != 1 else [0.28, 0.72]):   # klädnypor
		var p: Vector2 = at.call(u, 0.0)
		draw_rect(Rect2(p.x - 2.5, p.y - 7, 5, 14), Color(0.78, 0.6, 0.4))
