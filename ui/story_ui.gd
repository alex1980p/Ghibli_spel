extends CanvasLayer
## Berättelsen: brevet från mormor och bildtexter längst ner i bild.
## Tryck (mus, pek, Mellanslag/Enter eller handkontroll) för att gå vidare;
## texterna går också vidare av sig själva efter en stund.

signal advanced
signal skip_requested

const Kit := preload("res://ui/ui_kit.gd")

var _root: Control
var _fade: ColorRect
var _caption: Label
var _skip: Button
var _waiting := false
var _wait_id := 0
var _cap_tween: Tween
var skipping := false


func _ready() -> void:
	layer = 27
	process_mode = Node.PROCESS_MODE_ALWAYS
	_root = Kit.full_rect(Control.new())
	_root.theme = Kit.theme()
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)

	var g := Gradient.new()
	g.set_color(0, Color(0.04, 0.03, 0.08, 0.0))
	g.set_color(1, Color(0.04, 0.03, 0.08, 0.6))
	var gt := GradientTexture2D.new()
	gt.gradient = g
	gt.fill_from = Vector2(0, 0)
	gt.fill_to = Vector2(0, 1)
	var bandtex := TextureRect.new()
	bandtex.texture = gt
	bandtex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bandtex.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	bandtex.offset_top = -300
	bandtex.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bandtex.modulate.a = 0.0
	_root.add_child(bandtex)
	_caption = Kit.outlined(Kit.label("", 50, Kit.CREAM, HORIZONTAL_ALIGNMENT_CENTER), 10)
	_caption.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_caption.position = Vector2(-800, -230)
	_caption.size = Vector2(1600, 180)
	_caption.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_caption.modulate.a = 0.0
	_caption.set_meta("band", bandtex)
	_root.add_child(_caption)

	_skip = Kit.button("Hoppa över", 300)
	_skip.custom_minimum_size = Vector2(300, 80)
	_skip.add_theme_font_size_override("font_size", 36)
	_skip.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_skip.position = Vector2(-350, 40)
	_skip.focus_mode = Control.FOCUS_NONE
	_skip.pressed.connect(_on_skip)
	_skip.hide()
	_root.add_child(_skip)

	_fade = Kit.full_rect(ColorRect.new())
	_fade.color = Color(0.02, 0.02, 0.05, 0.0)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_fade)


func show_skip(on: bool) -> void:
	_skip.visible = on


func _on_skip() -> void:
	skipping = true
	skip_requested.emit()
	advanced.emit()


func fade_to(alpha: float, time := 0.5) -> void:
	var tw := create_tween()
	tw.tween_property(_fade, "color:a", alpha, time)
	await tw.finished


func _input(event: InputEvent) -> void:
	if not _waiting:
		return
	var go := false
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		# Klick på "Hoppa över" hanteras av knappen.
		go = not _skip.visible or not _skip.get_global_rect().has_point(_skip.get_global_mouse_position())
	elif event.is_action_pressed("ui_accept") or event.is_action_pressed("jump"):
		go = true
	if go:
		get_viewport().set_input_as_handled()
		advanced.emit()


## Väntar på tryck, eller tills tiden gått ut (auto_time <= 0: bara tryck).
func _wait(auto_time: float) -> void:
	_waiting = true
	_wait_id += 1
	var id := _wait_id
	if auto_time > 0.0:
		var t := get_tree().create_timer(auto_time)
		t.timeout.connect(func(): if _waiting and id == _wait_id: advanced.emit())
	await advanced
	_waiting = false


# ------------------------------------------------------------------ bildtext
func caption(text: String) -> void:
	if skipping:
		return
	var band: Control = _caption.get_meta("band")
	_caption.text = text
	_cap_tween = _new_cap_tween()
	_cap_tween.tween_property(_caption, "modulate:a", 1.0, 0.45)
	_cap_tween.tween_property(band, "modulate:a", 1.0, 0.45)
	await _wait(maxf(3.2, text.length() * 0.075))
	await hide_caption()


func hide_caption() -> void:
	var band: Control = _caption.get_meta("band")
	var tw := _new_cap_tween()
	tw.tween_property(_caption, "modulate:a", 0.0, 0.35)
	tw.tween_property(band, "modulate:a", 0.0, 0.35)
	await tw.finished


## Bara en texttoning åt gången, annars kan en sen intoning vinna över en uttoning.
func _new_cap_tween() -> Tween:
	if _cap_tween and _cap_tween.is_valid():
		_cap_tween.kill()
	_cap_tween = create_tween().set_parallel()
	return _cap_tween


# ------------------------------------------------------------------ brevet
func letter(data: Dictionary) -> void:
	if skipping:
		return
	var page := Kit.full_rect(Control.new())
	page.modulate.a = 0.0
	_root.add_child(page)
	_root.move_child(page, _skip.get_index())
	var dim := Kit.full_rect(ColorRect.new())
	dim.color = Color(0.04, 0.03, 0.08, 0.5)
	page.add_child(dim)
	var center := Kit.full_rect(CenterContainer.new())
	page.add_child(center)
	var paper := PanelContainer.new()
	paper.custom_minimum_size = Vector2(1100, 0)
	paper.rotation = deg_to_rad(-1.2)
	paper.pivot_offset = Vector2(550, 300)
	paper.add_theme_stylebox_override("panel", Kit.box(Color(0.99, 0.96, 0.88), 8, Color(0.85, 0.78, 0.65), 2, 70))
	center.add_child(paper)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 26)
	paper.add_child(col)
	col.add_child(Kit.label(data.greeting, 54))
	col.add_child(Kit.label(data.body, 44, Kit.INK))
	col.add_child(Kit.label(data.sign, 44, Kit.INK_SOFT, HORIZONTAL_ALIGNMENT_RIGHT))
	var more := Kit.label("Tryck för att fortsätta", 30, Color(Kit.INK_SOFT, 0.7), HORIZONTAL_ALIGNMENT_CENTER)
	col.add_child(more)
	var tw := create_tween()
	tw.tween_property(page, "modulate:a", 1.0, 0.7)
	await _wait(0.0)
	var out := create_tween()
	out.tween_property(page, "modulate:a", 0.0, 0.5)
	await out.finished
	page.queue_free()
