@tool
extends StaticBody2D
## Svävande gräsplattform. Ritas med kod i samma varma Ghibli-palett som bakgrunden
## och har envägskollision (man kan hoppa upp genom den underifrån).
## Nodens origo är plattformens ovansida, mitt på.

@export var width := 300.0:
	set(v):
		width = maxf(v, 80.0)
		_rebuild()
@export var thickness := 52.0:
	set(v):
		thickness = v
		_rebuild()

const EARTH := Color(0.47, 0.34, 0.22)
const EARTH_DARK := Color(0.33, 0.23, 0.17)
const GRASS := Color(0.47, 0.68, 0.26)
const GRASS_DARK := Color(0.32, 0.52, 0.22)
const GRASS_LIGHT := Color(0.66, 0.8, 0.36)
const FLOWER := Color(0.98, 0.97, 0.92)

var _shape: CollisionShape2D


func _ready() -> void:
	_rebuild()


func _rebuild() -> void:
	if not is_inside_tree():
		return
	if _shape == null:
		_shape = CollisionShape2D.new()
		add_child(_shape)
	var rect := RectangleShape2D.new()
	rect.size = Vector2(width - 16.0, 24.0)
	_shape.shape = rect
	_shape.position = Vector2(0, 12)
	_shape.one_way_collision = true
	queue_redraw()


func _draw() -> void:
	var w := width * 0.5
	var t := thickness
	var rng := RandomNumberGenerator.new()
	rng.seed = int(width * 31.0 + thickness)

	# Jordkropp som smalnar av nedåt, med mörkare undersida.
	var body := PackedVector2Array([
		Vector2(-w + 4, 4), Vector2(w - 4, 4), Vector2(w - 18, t * 0.55),
		Vector2(w * 0.45, t), Vector2(0, t * 1.12), Vector2(-w * 0.4, t * 0.98),
		Vector2(-w + 16, t * 0.5),
	])
	draw_colored_polygon(body, EARTH)
	var under := PackedVector2Array([
		Vector2(w - 18, t * 0.55), Vector2(w * 0.45, t), Vector2(0, t * 1.12),
		Vector2(-w * 0.4, t * 0.98), Vector2(-w + 16, t * 0.5), Vector2(0, t * 0.75),
	])
	draw_colored_polygon(under, EARTH_DARK)
	# Små stenar i jorden.
	for i in int(width / 70.0):
		var p := Vector2(rng.randf_range(-w * 0.7, w * 0.7), rng.randf_range(t * 0.3, t * 0.7))
		draw_circle(p, rng.randf_range(3.0, 6.0), EARTH_DARK.lightened(0.15))

	# Gräskant med rundade ändar.
	draw_rect(Rect2(-w, -8, width, 20), GRASS)
	draw_circle(Vector2(-w, 2), 10, GRASS)
	draw_circle(Vector2(w, 2), 10, GRASS)
	draw_rect(Rect2(-w, 8, width, 6), GRASS_DARK)
	draw_line(Vector2(-w + 6, -6), Vector2(w - 6, -6), GRASS_LIGHT, 3.0)

	# Grästuvor och några vita vildblommor.
	for i in int(width / 9.0):
		var x := rng.randf_range(-w, w)
		var h := rng.randf_range(8.0, 22.0)
		var lean := rng.randf_range(-6.0, 6.0)
		var c := GRASS_DARK if rng.randf() < 0.4 else GRASS_LIGHT
		draw_colored_polygon(PackedVector2Array([
			Vector2(x - 3, -4), Vector2(x + 3, -4), Vector2(x + lean, -4 - h)]), c)
	for i in maxi(1, int(width / 110.0)):
		var fp := Vector2(rng.randf_range(-w * 0.8, w * 0.8), rng.randf_range(-14.0, -8.0))
		for k in 5:
			var a := TAU * k / 5.0
			draw_circle(fp + Vector2(cos(a), sin(a)) * 3.5, 2.6, FLOWER)
		draw_circle(fp, 2.0, Color(0.98, 0.8, 0.3))
