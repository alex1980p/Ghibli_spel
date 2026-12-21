extends Node2D
## Fläkten: en liten vindande, synlig som en virvel av löv. Följer Hana med en
## mjuk eftersläpning och svävar en bit mot närmaste vindklocka som inte är
## hittad – en diskret ledtråd. Snurrar fortare när den är ivrig.

const LEAF_COLORS := [Color(0.55, 0.72, 0.28), Color(0.78, 0.8, 0.3), Color(0.92, 0.66, 0.25),
	Color(0.45, 0.62, 0.3), Color(0.98, 0.85, 0.45)]
const LEAVES := 9

var player: Node2D
var hints: Array = []        ## noder att leda mot (klockor som inte är hittade)
var _vel := Vector2.ZERO
var _time := 0.0
var _excite := 0.0
var _shown := false


func _ready() -> void:
	z_index = 4
	scale = Vector2(1.7, 1.7)
	modulate.a = 0.0


func appear(instant := false) -> void:
	_shown = true
	if player:
		global_position = player.global_position + Vector2(-80, -260)
	if instant:
		modulate.a = 1.0
	else:
		create_tween().tween_property(self, "modulate:a", 1.0, 1.2)


func _process(delta: float) -> void:
	_time += delta
	if not _shown or player == null:
		return
	var facing := -1.0 if (player.get_node("AnimatedSprite2D") as AnimatedSprite2D).flip_h else 1.0
	var home := player.global_position + Vector2(-110.0 * facing, -300.0 + 12.0 * sin(_time * 1.6))
	var target := home
	var want := 0.0
	var best := 1400.0
	for h: Node2D in hints:
		if not is_instance_valid(h) or h.get("taken"):
			continue
		var d := absf(h.global_position.x - player.global_position.x)
		if d < best:
			best = d
			target = home.lerp(h.global_position + Vector2(0, 30), 0.28)
			want = 1.0 - d / 1400.0
	_excite = lerpf(_excite, want, 1.0 - exp(-2.0 * delta))
	var acc := (target - global_position) * 10.0 - _vel * 4.5
	_vel += acc * delta
	global_position += _vel * delta
	queue_redraw()


func _draw() -> void:
	var speed := 2.6 + 3.0 * _excite
	# Svaga virvelbågar.
	for k in 3:
		var y := 8.0 - k * 22.0
		var r := 14.0 + k * 10.0
		draw_arc(Vector2(0, y), r, _time * speed + k, _time * speed + k + 2.2, 14, Color(1, 1, 1, 0.22), 1.6, true)
	draw_circle(Vector2(0, -18), 40.0, Color(1.0, 0.95, 0.75, 0.05 + 0.06 * _excite))
	# Löven i en spiral: smal nertill, bredare upptill. De som är "bakom" ritas mörkare.
	var order := []
	for i in LEAVES:
		var h := float(i) / (LEAVES - 1)
		var ang := _time * speed * (1.2 - 0.4 * h) + i * 2.4
		order.append([sin(ang), i, ang, h])
	order.sort_custom(func(a, b): return a[0] < b[0])
	for o in order:
		var i: int = o[1]
		var ang: float = o[2]
		var h: float = o[3]
		var r := 10.0 + 26.0 * h
		var p := Vector2(cos(ang) * r, 14.0 - 62.0 * h + sin(ang) * r * 0.28)
		var front: float = 0.65 + 0.35 * (o[0] + 1.0) * 0.5
		var col: Color = LEAF_COLORS[i % LEAF_COLORS.size()]
		_leaf(p, ang * 1.3 + i, Color(col.r * front, col.g * front, col.b * front, 0.95))


func _leaf(p: Vector2, rot: float, col: Color) -> void:
	var pts := PackedVector2Array()
	for k in 8:
		var t := float(k) / 7.0
		pts.append(Vector2(lerpf(-8.0, 8.0, t), -3.6 * sin(t * PI)))
	for k in range(6, 0, -1):
		var t := float(k) / 7.0
		pts.append(Vector2(lerpf(-8.0, 8.0, t), 3.6 * sin(t * PI)))
	var xf := Transform2D(rot, p)
	draw_colored_polygon(xf * pts, col)
	draw_line(xf * Vector2(-7, 0), xf * Vector2(7, 0), Color(col.darkened(0.35), 0.7), 1.0, true)
