extends CanvasLayer
## Pekkontroller för mobilen (visas bara där): ◀ ▶ för vänster tumme, Hopp och
## Spring (av/på) för höger tumme. Knapparna trycker samma Input-actions som
## tangentbordet, så spelaren märker ingen skillnad.

const Platform := preload("res://device.gd")

const FILL := Color(1.0, 0.98, 0.92, 0.16)
const FILL_DOWN := Color(1.0, 0.95, 0.80, 0.38)
const EDGE := Color(1.0, 1.0, 1.0, 0.45)
const ICON := Color(1.0, 1.0, 1.0, 0.85)

var _buttons := {}           ## namn -> TouchScreenButton
var _run_on := false
var _art: Node2D
var _rotate: Label


func _ready() -> void:
	layer = 30
	if not Platform.is_mobile():
		queue_free()
		return
	_art = Node2D.new()
	_art.draw.connect(_draw_buttons)
	add_child(_art)
	_add("left", "move_left", 125.0)
	_add("right", "move_right", 125.0)
	_add("jump", "jump", 150.0)
	_add("run", "", 100.0)
	(_buttons.run as TouchScreenButton).pressed.connect(_toggle_run)
	_rotate = Label.new()
	_rotate.text = "Vrid telefonen på tvären"
	_rotate.add_theme_font_size_override("font_size", 96)
	_rotate.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_rotate.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var bg := ColorRect.new()
	bg.color = Color(0.08, 0.1, 0.16, 0.92)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_rotate.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.add_child(_rotate)
	bg.name = "RotatePrompt"
	add_child(bg)
	get_viewport().size_changed.connect(_layout)
	_layout()


func _add(id: String, action: String, radius: float) -> void:
	var b := TouchScreenButton.new()
	var shape := CircleShape2D.new()
	shape.radius = radius
	b.shape = shape
	b.shape_centered = true
	b.passby_press = id in ["left", "right"]   # tummen kan glida mellan ◀ och ▶
	if action != "":
		b.action = action
	b.set_meta("radius", radius)
	add_child(b)
	_buttons[id] = b


func _layout() -> void:
	var size := get_viewport().get_visible_rect().size
	var m := 40.0
	(_buttons.left as Node2D).position = Vector2(m + 135.0, size.y - m - 150.0)
	(_buttons.right as Node2D).position = Vector2(m + 420.0, size.y - m - 150.0)
	(_buttons.jump as Node2D).position = Vector2(size.x - m - 165.0, size.y - m - 175.0)
	(_buttons.run as Node2D).position = Vector2(size.x - m - 480.0, size.y - m - 115.0)
	var window := DisplayServer.window_get_size()
	(get_node("RotatePrompt") as Control).visible = window.y > window.x


## Döljer knapparna under menyer och story (uppmaningen att vrida telefonen ligger kvar).
func set_buttons_visible(on: bool) -> void:
	_art.visible = on
	for b: TouchScreenButton in _buttons.values():
		b.visible = on
	if not on:
		for action in ["move_left", "move_right", "jump"]:
			Input.action_release(action)


func _toggle_run() -> void:
	_run_on = not _run_on
	if _run_on:
		Input.action_press("run")
	else:
		Input.action_release("run")


func _process(_delta: float) -> void:
	_art.queue_redraw()


func _draw_buttons() -> void:
	for id: String in _buttons:
		var b: TouchScreenButton = _buttons[id]
		var r: float = b.get_meta("radius")
		var c := b.position
		var down := b.is_pressed() or (id == "run" and _run_on)
		_art.draw_set_transform(Vector2.ZERO)
		_art.draw_circle(c, r, FILL_DOWN if down else FILL)
		_art.draw_arc(c, r, 0.0, TAU, 48, EDGE, 3.0, true)
		match id:
			"left":
				_art.draw_colored_polygon(PackedVector2Array([c + Vector2(-34, 0), c + Vector2(22, -36), c + Vector2(22, 36)]), ICON)
			"right":
				_art.draw_colored_polygon(PackedVector2Array([c + Vector2(34, 0), c + Vector2(-22, -36), c + Vector2(-22, 36)]), ICON)
			"jump":
				_art.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -44), c + Vector2(40, 8), c + Vector2(14, 8), c + Vector2(14, 40), c + Vector2(-14, 40), c + Vector2(-14, 8), c + Vector2(-40, 8)]), ICON)
			"run":
				# Två chevroner = fart.
				for dx in [-16.0, 14.0]:
					_art.draw_polyline(PackedVector2Array([c + Vector2(dx - 14, -26), c + Vector2(dx + 12, 0), c + Vector2(dx - 14, 26)]), ICON, 9.0, true)
