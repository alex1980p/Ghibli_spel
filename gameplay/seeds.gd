extends Node2D
## Lövfrön: små lysande maskrosfrön i stråk som visar vägen. Alla ritas av den
## här noden (billigt även med hundratals). Plockar man flera i rad stiger tonen.

signal collected(count: int)

@export var points := PackedVector2Array()
@export var pickup_radius := 88.0

const PENTA := [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24]
const GLOW := Color(1.0, 0.86, 0.5)

var player: Node2D
var count := 0
var _taken := PackedByteArray()
var _pops: Array = []        ## [position, ålder]
var _time := 0.0
var _chain := 0
var _chain_timer := 0.0


func _ready() -> void:
	_taken.resize(points.size())


func total() -> int:
	return points.size()


func _process(delta: float) -> void:
	_time += delta
	_chain_timer -= delta
	if _chain_timer <= 0.0:
		_chain = 0
	if player:
		var chest := player.global_position + Vector2(0, -130)
		var r2 := pickup_radius * pickup_radius
		for i in points.size():
			if _taken[i] == 0 and _pos(i).distance_squared_to(chest) < r2:
				_take(i)
	for p in _pops:
		p[1] += delta
	_pops = _pops.filter(func(p): return p[1] < 0.6)
	queue_redraw()


func _pos(i: int) -> Vector2:
	return points[i] + Vector2(3.0 * sin(_time * 1.3 + i * 0.7), 7.0 * sin(_time * 2.0 + i * 1.1))


func _take(i: int) -> void:
	_taken[i] = 1
	count += 1
	_pops.append([_pos(i), 0.0])
	var step: int = PENTA[mini(_chain, PENTA.size() - 1)]
	Game.sfx("seed", -8.0, pow(2.0, step / 12.0))
	_chain += 1
	_chain_timer = 0.9
	collected.emit(count)


func _draw() -> void:
	var cam := get_viewport().get_camera_2d()
	if cam == null:
		return
	var c := cam.get_screen_center_position()
	var half := get_viewport_rect().size * 0.5 + Vector2(80, 80)
	for i in points.size():
		if _taken[i] == 1:
			continue
		var p := _pos(i)
		if absf(p.x - c.x) > half.x or absf(p.y - c.y) > half.y:
			continue
		var pulse := 0.85 + 0.15 * sin(_time * 3.0 + i)
		draw_circle(p, 26.0, Color(GLOW, 0.07 * pulse))
		draw_circle(p, 15.0, Color(GLOW, 0.16 * pulse))
		draw_circle(p, 8.0, Color(1.0, 0.95, 0.8, 0.45))
		# Fjunet: sex små strålar som sakta snurrar.
		var spin := _time * 0.8 + i
		for k in 6:
			var a := spin + k * TAU / 6.0
			var d := Vector2(cos(a), sin(a))
			draw_line(p + d * 2.5, p + d * 9.0, Color(1, 1, 1, 0.85), 1.6, true)
			draw_circle(p + d * 9.5, 1.6, Color(1, 1, 1, 0.9))
		draw_circle(p, 2.6, Color(1.0, 0.97, 0.85))
	for pop in _pops:
		var t: float = pop[1] / 0.6
		var pp: Vector2 = pop[0]
		draw_arc(pp, 10.0 + 34.0 * t, 0, TAU, 24, Color(1, 0.95, 0.75, 0.8 * (1.0 - t)), 2.0, true)
		for k in 5:
			var a := k * TAU / 5.0 + 0.4
			draw_circle(pp + Vector2(cos(a), sin(a)) * (8.0 + 40.0 * t), 2.5 * (1.0 - t), Color(1, 0.95, 0.8, 1.0 - t))
