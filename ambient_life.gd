extends Node2D
## Liv i luften nära vägen: fjärilar, trollsländor och löv som singlar ner från
## träden. Allt ritas i _draw (inga bildfiler) och påverkas av samma vind som
## resten av scenen (main.wind_gust). Bara det som syns runt kameran simuleras.

@export var butterfly_count := 5
@export var dragonfly_count := 2
@export var leaf_interval := Vector2(1.2, 3.5)   ## sekunder mellan löv per träd i bild
@export var max_leaves := 40

const VERGE_TOP := 640.0     ## högsta flyghöjd för fjärilar (skärmens y)
const VERGE_BOTTOM := 800.0  ## vägrenens gräs
const ROAD_Y := 905.0
const FLEE_RADIUS := 140.0

const BUTTERFLY_COLORS := [
	Color(0.97, 0.97, 0.92), Color(0.98, 0.95, 0.80), Color(1.0, 0.90, 0.42), Color(0.98, 0.80, 0.45),
]
const LEAF_COLORS := [
	Color(0.46, 0.62, 0.22), Color(0.58, 0.68, 0.25), Color(0.72, 0.70, 0.30), Color(0.40, 0.55, 0.24),
]

var rng := RandomNumberGenerator.new()
var _main: Node
var _player: Node2D
var _trees: Array[Sprite2D] = []
var _landing: Array[Vector2] = []     ## buskarnas toppar: där fjärilar kan landa
var _butterflies: Array[Dictionary] = []
var _dragonflies: Array[Dictionary] = []
var _leaves: Array[Dictionary] = []
var _leaf_timers: Dictionary = {}
var _view := Rect2()


func _ready() -> void:
	rng.randomize()
	_main = get_parent()
	_player = _main.get_node("Player")
	for n: Node in _main.get_node("Scenery").get_children():
		if n.name.begins_with("Tree"):
			_trees.append(n as Sprite2D)
	for n: Node in _main.get_node("Ledges").get_children():
		if n.name.begins_with("Bush"):
			var shape := (n.get_node("Shape") as CollisionShape2D).shape as RectangleShape2D
			var top := (n as Node2D).position
			for k in 3:
				_landing.append(top + Vector2((k - 1) * shape.size.x * 0.3, -6.0))
	_update_view()
	for i in butterfly_count:
		_butterflies.append(_new_butterfly(_random_point_in_view()))
	for i in dragonfly_count:
		_dragonflies.append(_new_dragonfly(_random_point_in_view()))


func _wind(x: float) -> float:
	return _main.wind_gust(x) if _main.has_method("wind_gust") else 0.4


func _update_view() -> void:
	var cam := get_viewport().get_camera_2d()
	var size := get_viewport_rect().size
	var center := cam.get_screen_center_position() if cam else size * 0.5
	_view = Rect2(center - size * 0.5, size)


func _random_point_in_view() -> Vector2:
	return Vector2(rng.randf_range(_view.position.x, _view.end.x),
		rng.randf_range(VERGE_TOP, VERGE_BOTTOM))


func _process(delta: float) -> void:
	_update_view()
	var player_pos := _player.global_position + Vector2(0.0, -105.0)
	for b in _butterflies:
		_update_butterfly(b, delta, player_pos)
	for d in _dragonflies:
		_update_dragonfly(d, delta, player_pos)
	_update_leaves(delta)
	queue_redraw()


# --- Fjärilar -----------------------------------------------------------------

func _new_butterfly(at: Vector2) -> Dictionary:
	return {
		"pos": at, "target": _random_point_in_view(), "state": "fly", "timer": 0.0,
		"phase": rng.randf() * TAU, "flap": rng.randf_range(13.0, 17.0),
		"speed": rng.randf_range(55.0, 85.0), "size": rng.randf_range(1.7, 2.3),
		"color": BUTTERFLY_COLORS[rng.randi() % BUTTERFLY_COLORS.size()], "facing": 1.0,
	}


func _update_butterfly(b: Dictionary, delta: float, player_pos: Vector2) -> void:
	# Utanför bild: flytta in vid närmaste kant i stället för att simulera bort i tomma intet.
	if not _view.grow(500.0).has_point(b.pos):
		var x := _view.position.x - 80.0 if rng.randf() < 0.5 else _view.end.x + 80.0
		b.pos = Vector2(x, rng.randf_range(VERGE_TOP, VERGE_BOTTOM))
		b.state = "fly"
		b.target = _random_point_in_view()

	var near_player: bool = (b.pos as Vector2).distance_to(player_pos) < FLEE_RADIUS
	if near_player and b.state != "flee":
		b.state = "flee"
		b.timer = rng.randf_range(1.0, 1.6)
		var away: Vector2 = ((b.pos as Vector2) - player_pos).normalized()
		b.target = (b.pos as Vector2) + Vector2(away.x * 220.0, -rng.randf_range(120.0, 200.0))

	match b.state:
		"land":
			b.phase += delta * 2.5    # vingarna öppnas och stängs långsamt
			b.timer -= delta
			if b.timer <= 0.0:
				b.state = "fly"
				b.target = _random_point_in_view()
		_:
			var to: Vector2 = (b.target as Vector2) - (b.pos as Vector2)
			var spd: float = b.speed * (2.2 if b.state == "flee" else 1.0)
			var step := to.normalized() * spd
			step.x += 25.0 * _wind(b.pos.x)          # vinden knuffar
			step.y += sin(b.phase * 0.18) * 45.0      # fladdrig, guppande bana
			b.pos += step * delta
			b.phase += delta * b.flap
			if absf(step.x) > 5.0:
				b.facing = signf(step.x)
			if b.state == "flee":
				b.timer -= delta
				if b.timer <= 0.0:
					b.state = "fly"
					b.target = _random_point_in_view()
			elif b.state == "approach":
				if to.length() < 8.0:
					b.pos = b.target
					b.state = "land"
					b.timer = rng.randf_range(2.5, 6.0)
			elif to.length() < 12.0:
				# Ibland landar fjärilen på en buske en stund.
				var spot := _landing_in_view()
				if spot != Vector2.INF and rng.randf() < 0.35:
					b.target = spot
					b.state = "approach"
				else:
					b.target = _random_point_in_view()


func _landing_in_view() -> Vector2:
	var options: Array[Vector2] = []
	for p in _landing:
		if _view.has_point(p):
			options.append(p)
	return options[rng.randi() % options.size()] if options.size() > 0 else Vector2.INF


func _draw_butterfly(b: Dictionary) -> void:
	var s: float = b.size
	var open := sin(b.phase)          # -1..1: vingarna slår upp och ner
	if b.state == "land":
		open = 0.55 + 0.45 * sin(b.phase)  # sittande: långsamt öppna/stänga uppåt
	# Undvik helt platta (degenererade) vingar i vändläget.
	open = signf(open) * maxf(absf(open), 0.18) if open != 0.0 else 0.18
	var c: Color = b.color
	var edge := c.darkened(0.45)
	draw_set_transform(b.pos, 0.0, Vector2(b.facing, 1.0) * s)
	# Bakvinge (rundad) och framvinge (spetsigare, större), sedda från sidan.
	var hind := PackedVector2Array([
		Vector2(-0.5, 0.0), Vector2(-4.0, -3.5 * open), Vector2(-3.2, -6.0 * open), Vector2(-0.5, -5.0 * open),
	])
	var fore := PackedVector2Array([
		Vector2(0.5, 0.0), Vector2(-1.5, -6.5 * open), Vector2(2.5, -9.5 * open),
		Vector2(5.5, -8.5 * open), Vector2(4.0, -4.0 * open),
	])
	draw_colored_polygon(hind, c.darkened(0.1))
	draw_colored_polygon(fore, c)
	hind.append(hind[0])
	fore.append(fore[0])
	draw_polyline(hind, edge, 0.5)
	draw_polyline(fore, edge, 0.5)
	# Mörk vingspets på framvingen.
	draw_line(Vector2(2.5, -9.5 * open), Vector2(5.5, -8.5 * open), edge, 1.0)
	# Kropp och antenner.
	draw_line(Vector2(-3.5, 0.3), Vector2(3.0, 0.0), Color(0.16, 0.13, 0.10), 1.2)
	draw_line(Vector2(3.0, -0.3), Vector2(5.5, -3.5), Color(0.16, 0.13, 0.10), 0.4)
	draw_line(Vector2(3.0, -0.3), Vector2(6.2, -2.6), Color(0.16, 0.13, 0.10), 0.4)
	draw_set_transform(Vector2.ZERO)


# --- Trollsländor ---------------------------------------------------------------

func _new_dragonfly(at: Vector2) -> Dictionary:
	return {
		"pos": at, "from": at, "target": at, "state": "hover", "timer": rng.randf_range(0.5, 2.0),
		"t": 0.0, "dur": 0.3, "phase": rng.randf() * TAU, "facing": 1.0,
		"color": Color(0.20, 0.42, 0.48) if rng.randf() < 0.6 else Color(0.62, 0.22, 0.16),
	}


func _update_dragonfly(d: Dictionary, delta: float, player_pos: Vector2) -> void:
	if not _view.grow(400.0).has_point(d.pos):
		var x := _view.position.x - 60.0 if rng.randf() < 0.5 else _view.end.x + 60.0
		d.pos = Vector2(x, rng.randf_range(VERGE_TOP - 40.0, ROAD_Y - 60.0))
		d.state = "hover"
		d.timer = 0.2
	d.phase += delta * 40.0
	if d.state == "hover":
		# Står nästan still i luften, med små ryck.
		d.pos += Vector2(sin(d.phase * 0.07), cos(d.phase * 0.05)) * 6.0 * delta
		d.timer -= delta
		var scared: bool = (d.pos as Vector2).distance_to(player_pos) < FLEE_RADIUS
		if d.timer <= 0.0 or scared:
			d.state = "dart"
			d.from = d.pos
			var reach := rng.randf_range(80.0, 260.0) * (1.8 if scared else 1.0)
			var ang := rng.randf_range(-0.6, 0.6) + (0.0 if rng.randf() < 0.5 else PI)
			var tgt: Vector2 = (d.pos as Vector2) + Vector2(cos(ang), sin(ang)) * reach
			tgt.y = clampf(tgt.y, VERGE_TOP - 60.0, ROAD_Y - 50.0)
			d.target = tgt
			d.t = 0.0
			d.dur = rng.randf_range(0.18, 0.4)
			d.facing = signf(tgt.x - d.pos.x) if absf(tgt.x - d.pos.x) > 1.0 else d.facing
	else:
		d.t += delta / d.dur
		var k := clampf(d.t, 0.0, 1.0)
		k = 1.0 - pow(1.0 - k, 3.0)    # snabb start, mjuk inbromsning
		d.pos = (d.from as Vector2).lerp(d.target, k)
		if d.t >= 1.0:
			d.state = "hover"
			d.timer = rng.randf_range(0.6, 2.5)


func _draw_dragonfly(d: Dictionary) -> void:
	draw_set_transform(d.pos, 0.0, Vector2(d.facing, 1.0) * 1.7)
	var c: Color = d.color
	# Två vingpar som surrar (genomskinliga, snabbt fladdrande).
	var w := Color(0.95, 0.97, 1.0, 0.45)
	var flick := sin(d.phase) * 3.0
	draw_line(Vector2(2.0, -1.0), Vector2(-3.0, -7.0 - flick), w, 2.2)
	draw_line(Vector2(0.0, -1.0), Vector2(-6.0, -6.0 + flick), w, 2.0)
	# Lång, smal kropp och huvud.
	draw_line(Vector2(-14.0, 0.5), Vector2(4.0, 0.0), c, 1.6)
	draw_circle(Vector2(5.0, 0.0), 1.6, c.darkened(0.2))
	draw_set_transform(Vector2.ZERO)


# --- Löv ------------------------------------------------------------------------

func _update_leaves(delta: float) -> void:
	for tree in _trees:
		var tex_size := tree.texture.get_size() * tree.scale
		var rect := Rect2(tree.position, tex_size)
		if not _view.grow(200.0).intersects(rect):
			continue
		var timer: float = _leaf_timers.get(tree, rng.randf_range(0.0, leaf_interval.y))
		timer -= delta * (0.6 + _wind(rect.get_center().x))   # fler löv när det blåser
		if timer <= 0.0 and _leaves.size() < max_leaves:
			var start := rect.position + Vector2(rng.randf_range(0.2, 0.8), rng.randf_range(0.12, 0.5)) * rect.size
			_leaves.append({
				"pos": start, "vy": rng.randf_range(35.0, 60.0), "phase": rng.randf() * TAU,
				"spin": rng.randf_range(2.0, 4.5) * (1.0 if rng.randf() < 0.5 else -1.0),
				"rot": rng.randf() * TAU, "size": rng.randf_range(6.5, 10.0),
				"color": LEAF_COLORS[rng.randi() % LEAF_COLORS.size()],
				"ground": rng.randf_range(VERGE_BOTTOM - 10.0, ROAD_Y + 60.0), "landed": -1.0,
			})
			timer = rng.randf_range(leaf_interval.x, leaf_interval.y)
		_leaf_timers[tree] = timer

	for i in range(_leaves.size() - 1, -1, -1):
		var l := _leaves[i]
		if l.landed >= 0.0:
			l.landed += delta
			if l.landed > 5.0:
				_leaves.remove_at(i)
			continue
		var gust := _wind(l.pos.x)
		l.phase += delta * 2.2
		# Löv som yrt upp (burst_leaves) har en egen fart som avtar.
		var iv: Vector2 = l.get("ivel", Vector2.ZERO)
		if iv != Vector2.ZERO:
			l.pos += iv * delta
			iv = iv * exp(-3.0 * delta)
			l.ivel = iv if iv.length() > 5.0 else Vector2.ZERO
		# Pendlar fram och tillbaka medan det faller, och driver med vinden.
		l.pos += Vector2(60.0 * gust + sin(l.phase) * 38.0, l.vy * (0.75 + 0.25 * cos(l.phase * 2.0))) * delta
		l.rot += l.spin * delta
		if l.pos.y >= l.ground:
			l.pos.y = l.ground
			l.landed = 0.0
		if not _view.grow(600.0).has_point(l.pos):
			_leaves.remove_at(i)


## Löv som yr upp när spelaren landar i en buske eller trädkrona.
func burst_leaves(at: Vector2, count: int, push_x: float, ground_y: float) -> void:
	for k in count:
		if _leaves.size() >= max_leaves + 20:
			return
		_leaves.append({
			"pos": at + Vector2(rng.randf_range(-40.0, 40.0), rng.randf_range(-10.0, 10.0)),
			"ivel": Vector2(rng.randf_range(-170.0, 170.0) + push_x * 0.35, -rng.randf_range(160.0, 340.0)),
			"vy": rng.randf_range(35.0, 60.0), "phase": rng.randf() * TAU,
			"spin": rng.randf_range(3.0, 6.0) * (1.0 if rng.randf() < 0.5 else -1.0),
			"rot": rng.randf() * TAU, "size": rng.randf_range(6.0, 9.0),
			"color": LEAF_COLORS[rng.randi() % LEAF_COLORS.size()],
			"ground": maxf(ground_y, at.y + 20.0) + rng.randf_range(0.0, 110.0), "landed": -1.0,
		})


func _draw_leaf(l: Dictionary) -> void:
	var s: float = l.size
	var c: Color = l.color
	if l.landed >= 0.0:
		c.a = clampf(1.0 - (l.landed - 3.5) / 1.5, 0.0, 1.0)
		draw_set_transform(l.pos, l.rot, Vector2(1.0, 0.35))
	else:
		# Bladet vänds medan det faller (skalas i höjdled).
		draw_set_transform(l.pos, l.rot, Vector2(1.0, maxf(absf(cos(l.phase * 1.7)), 0.15)))
	draw_colored_polygon(PackedVector2Array([
		Vector2(-s, 0.0), Vector2(-s * 0.3, -s * 0.45), Vector2(s * 0.5, -s * 0.35),
		Vector2(s, 0.0), Vector2(s * 0.5, s * 0.35), Vector2(-s * 0.3, s * 0.45),
	]), c)
	draw_line(Vector2(-s, 0.0), Vector2(s, 0.0), c.darkened(0.25), 0.8)
	draw_set_transform(Vector2.ZERO)


# --- Ritning --------------------------------------------------------------------

func _draw_ellipse(center: Vector2, radius: Vector2, c: Color) -> void:
	var pts := PackedVector2Array()
	for k in 10:
		var a := TAU * float(k) / 10.0
		pts.append(center + Vector2(cos(a) * radius.x, sin(a) * radius.y))
	draw_colored_polygon(pts, c)


func _draw() -> void:
	for l in _leaves:
		_draw_leaf(l)
	for d in _dragonflies:
		_draw_dragonfly(d)
	for b in _butterflies:
		_draw_butterfly(b)
