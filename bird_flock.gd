extends Node2D
## Små fågelflockar som då och då flyger förbi långt bort, framför bergen.
## Ligger i ett skärmfast parallaxlager; parallaxen räknas här (depth) så att
## flocken glider med landskapet när kameran rör sig. Allt ritas i _draw.

@export var depth := 0.18                       ## parallaxfart (som avståndet till bergen)
@export var interval := Vector2(14.0, 34.0)     ## sekunder mellan flockar
@export var height_range := Vector2(150.0, 380.0)
@export var color := Color(0.22, 0.27, 0.36, 0.75)

var rng := RandomNumberGenerator.new()
var _birds: Array[Dictionary] = []
var _next_flock := 4.0
var _last_cam_x := NAN


func _ready() -> void:
	rng.randomize()


func _process(delta: float) -> void:
	var cam := get_viewport().get_camera_2d()
	var cam_dx := 0.0
	if cam:
		var cx := cam.get_screen_center_position().x
		if not is_nan(_last_cam_x):
			cam_dx = cx - _last_cam_x
		_last_cam_x = cx

	_next_flock -= delta
	if _next_flock <= 0.0:
		_spawn_flock()
		_next_flock = rng.randf_range(interval.x, interval.y)

	var width := get_viewport_rect().size.x
	for i in range(_birds.size() - 1, -1, -1):
		var b := _birds[i]
		b.pos += b.vel * delta
		b.pos.x -= cam_dx * depth
		# Lätt guppande flykt; ibland glidflyg (vingarna stilla).
		b.pos.y += sin(b.phase * 0.25) * 4.0 * delta
		b.glide -= delta
		if b.glide < -rng.randf_range(1.5, 4.0):
			b.glide = rng.randf_range(0.4, 1.2)
		if b.glide <= 0.0:
			b.phase += delta * b.flap_speed
		if b.pos.x < -300.0 or b.pos.x > width + 300.0:
			_birds.remove_at(i)
	queue_redraw()


func _spawn_flock() -> void:
	var width := get_viewport_rect().size.x
	var to_right := rng.randf() < 0.7   # oftast med vinden
	var dir := 1.0 if to_right else -1.0
	var start_x := -120.0 if to_right else width + 120.0
	var y := rng.randf_range(height_range.x, height_range.y)
	var speed := rng.randf_range(70.0, 110.0)
	var count := rng.randi_range(4, 9)
	for k in count:
		# Lös plogformation bakom ledaren.
		var back := float(k) * rng.randf_range(14.0, 26.0)
		var side := (float(k % 2) * 2.0 - 1.0) * floorf(float(k + 1) / 2.0) * rng.randf_range(6.0, 12.0)
		_birds.append({
			"pos": Vector2(start_x - dir * back, y + side + rng.randf_range(-6.0, 6.0)),
			"vel": Vector2(dir * speed * rng.randf_range(0.95, 1.05), rng.randf_range(-3.0, 3.0)),
			"phase": rng.randf() * TAU,
			"flap_speed": rng.randf_range(10.0, 14.0),
			"glide": rng.randf_range(-3.0, 0.0),
			"span": rng.randf_range(8.0, 12.0),
		})


func _draw() -> void:
	for b in _birds:
		var p: Vector2 = b.pos
		var s: float = b.span
		var lift := sin(b.phase) * s * 0.55   # vingspetsarnas höjd
		var body := p + Vector2(0.0, s * 0.12)
		draw_polyline(PackedVector2Array([
			p + Vector2(-s, -lift), p + Vector2(-s * 0.4, -lift * 0.3 - s * 0.12), body,
			p + Vector2(s * 0.4, -lift * 0.3 - s * 0.12), p + Vector2(s, -lift),
		]), color, 1.6, true)
