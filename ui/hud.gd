extends CanvasLayer
## Spelets HUD: vindklockor och lövfrön uppe till vänster, tid och paus uppe
## till höger, korta meddelanden i mitten och tips längst ner.

signal pause_pressed

const Kit := preload("res://ui/ui_kit.gd")

var chime_states: Array = []   ## 0/1/2 per klocka, se Kit.draw_chime_icon
var _pulse := []
var _root: Control
var _icons: Control
var _seeds: Label
var _time: Label
var _toast: Label
var _hint: PanelContainer
var _hint_label: Label
var _toast_tween: Tween
var _hint_tween: Tween


func _ready() -> void:
	layer = 25
	process_mode = Node.PROCESS_MODE_ALWAYS
	_root = Kit.full_rect(Control.new())
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.theme = Kit.theme()
	add_child(_root)

	_icons = Control.new()
	_icons.position = Vector2(48, 34)
	_icons.size = Vector2(300, 140)
	_icons.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_icons.draw.connect(_draw_icons)
	_root.add_child(_icons)

	_seeds = Kit.outlined(Kit.label("", 40, Kit.CREAM))
	_seeds.position = Vector2(112, 100)
	_seeds.autowrap_mode = TextServer.AUTOWRAP_OFF
	_root.add_child(_seeds)

	var right := HBoxContainer.new()
	right.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	right.position = Vector2(-330, 30)
	right.size = Vector2(290, 100)
	right.alignment = BoxContainer.ALIGNMENT_END
	right.add_theme_constant_override("separation", 26)
	_root.add_child(right)
	_time = Kit.outlined(Kit.label("0:00", 44, Kit.CREAM))
	_time.autowrap_mode = TextServer.AUTOWRAP_OFF
	right.add_child(_time)
	var pause := Kit.button("II", 96)
	pause.custom_minimum_size = Vector2(96, 96)
	pause.focus_mode = Control.FOCUS_NONE
	pause.add_theme_font_size_override("font_size", 38)
	pause.pressed.connect(func(): pause_pressed.emit())
	right.add_child(pause)

	_toast = Kit.outlined(Kit.label("", 58, Kit.CREAM, HORIZONTAL_ALIGNMENT_CENTER), 12)
	_toast.set_anchors_preset(Control.PRESET_CENTER_TOP)
	_toast.position = Vector2(-700, 150)
	_toast.size = Vector2(1400, 90)
	_toast.modulate.a = 0.0
	_root.add_child(_toast)

	_hint = PanelContainer.new()
	_hint.add_theme_stylebox_override("panel", Kit.box(Color(0.1, 0.09, 0.14, 0.62), 40, Color(0, 0, 0, 0), 0, 26))
	_hint_label = Kit.label("", 38, Kit.CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	_hint_label.autowrap_mode = TextServer.AUTOWRAP_OFF
	_hint.add_child(_hint_label)
	_hint.modulate.a = 0.0
	_root.add_child(_hint)


func set_chimes(states: Array) -> void:
	chime_states = states.duplicate()
	_pulse.resize(states.size())
	_pulse.fill(0.0)
	_icons.queue_redraw()


func mark_chime(i: int) -> void:
	chime_states[i] = 2
	_pulse[i] = 1.0


func set_seeds(n: int, total: int) -> void:
	_seeds.text = "%d / %d" % [n, total]


func set_time(sec: float) -> void:
	_time.text = Game.format_time(sec)


func toast(text: String, hold := 1.8) -> void:
	_toast.text = text
	if _toast_tween:
		_toast_tween.kill()
	_toast_tween = create_tween()
	_toast_tween.tween_property(_toast, "modulate:a", 1.0, 0.25)
	_toast_tween.tween_interval(hold)
	_toast_tween.tween_property(_toast, "modulate:a", 0.0, 0.6)


func hint(text: String, hold := 6.0) -> void:
	_hint_label.text = text
	_hint.reset_size()
	var vp := _root.get_viewport_rect().size
	_hint.position = Vector2((vp.x - _hint.size.x) * 0.5, vp.y * 0.70)
	if _hint_tween:
		_hint_tween.kill()
	_hint_tween = create_tween()
	_hint_tween.tween_property(_hint, "modulate:a", 1.0, 0.4)
	_hint_tween.tween_interval(hold)
	_hint_tween.tween_property(_hint, "modulate:a", 0.0, 0.8)


func hide_hint() -> void:
	if _hint.modulate.a <= 0.0:
		return
	if _hint_tween:
		_hint_tween.kill()
	_hint_tween = create_tween()
	_hint_tween.tween_property(_hint, "modulate:a", 0.0, 0.5)


func _process(delta: float) -> void:
	var any := false
	for i in _pulse.size():
		if _pulse[i] > 0.0:
			_pulse[i] = maxf(_pulse[i] - delta * 0.8, 0.0)
			any = true
	if any:
		_icons.queue_redraw()


func _draw_icons() -> void:
	# Lövfröikonen bredvid räknaren.
	var sp := Vector2(28, 96)
	_icons.draw_circle(sp, 20.0, Color(1, 0.86, 0.5, 0.25))
	for k in 6:
		var d := Vector2.from_angle(k * TAU / 6.0 + 0.3)
		_icons.draw_line(sp + d * 3.0, sp + d * 12.0, Color(0.12, 0.1, 0.14, 0.6), 4.0, true)
		_icons.draw_line(sp + d * 3.0, sp + d * 12.0, Color(1, 1, 1, 0.95), 2.0, true)
	_icons.draw_circle(sp, 4.0, Color(1, 0.97, 0.85))
	for i in chime_states.size():
		var p: float = _pulse[i] if i < _pulse.size() else 0.0
		var s := 24.0 * (1.0 + 0.5 * p)
		var at := Vector2(30 + i * 74, 34)
		if p > 0.0:
			_icons.draw_circle(at, 60.0 * p, Color(1, 0.92, 0.6, 0.35 * p))
		Kit.draw_chime_icon(_icons, at, s, chime_states[i])
