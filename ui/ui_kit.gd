extends RefCounted
## Gemensam stil för menyer och texter: varmt papper, mörkt bläck, mjuka hörn.

const PAPER := Color(0.98, 0.95, 0.87, 0.95)
const PAPER_HOVER := Color(1.0, 0.9, 0.72, 0.98)
const INK := Color(0.22, 0.18, 0.16)
const INK_SOFT := Color(0.42, 0.36, 0.32)
const ACCENT := Color(0.85, 0.47, 0.24)
const CREAM := Color(1.0, 0.97, 0.9)
const SHADE := Color(0.06, 0.05, 0.1, 0.55)

static var _theme: Theme


static func box(bg: Color, radius := 22, border := Color(0, 0, 0, 0), border_w := 0, pad := 24) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.set_corner_radius_all(radius)
	s.set_content_margin_all(pad)
	s.border_color = border
	s.set_border_width_all(border_w)
	s.shadow_color = Color(0.05, 0.03, 0.08, 0.28)
	s.shadow_size = 14
	s.shadow_offset = Vector2(0, 6)
	s.anti_aliasing = true
	return s


static func theme() -> Theme:
	if _theme:
		return _theme
	var t := Theme.new()
	t.default_font_size = 44
	t.set_stylebox("normal", "Button", box(PAPER, 46, Color(0, 0, 0, 0), 0, 18))
	t.set_stylebox("hover", "Button", box(PAPER_HOVER, 46, Color(0, 0, 0, 0), 0, 18))
	t.set_stylebox("pressed", "Button", box(Color(0.95, 0.8, 0.6), 46, Color(0, 0, 0, 0), 0, 18))
	t.set_stylebox("focus", "Button", box(Color(0, 0, 0, 0), 46, ACCENT, 4, 18))
	t.set_stylebox("disabled", "Button", box(Color(0.9, 0.88, 0.84, 0.55), 46, Color(0, 0, 0, 0), 0, 18))
	for c in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		t.set_color(c, "Button", INK)
	t.set_color("font_disabled_color", "Button", Color(INK_SOFT, 0.6))
	t.set_color("font_color", "Label", INK)
	t.set_stylebox("panel", "PanelContainer", box(PAPER, 30, Color(0, 0, 0, 0), 0, 48))
	_theme = t
	return t


static func button(text: String, min_w := 460.0) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(min_w, 92)
	b.focus_mode = Control.FOCUS_ALL
	b.pressed.connect(func(): Game.sfx("click", -6.0))
	return b


static func label(text: String, size := 44, color := INK, align := HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.horizontal_alignment = align
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return l


## Ljus text som ska läsas direkt mot landskapet: mörk kontur och skugga.
static func outlined(l: Label, outline := 10) -> Label:
	l.add_theme_color_override("font_outline_color", Color(0.12, 0.1, 0.14, 0.85))
	l.add_theme_constant_override("outline_size", outline)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.35))
	l.add_theme_constant_override("shadow_offset_y", 4)
	return l


static func full_rect(c: Control) -> Control:
	c.set_anchors_preset(Control.PRESET_FULL_RECT)
	return c


## Liten vindklocka för menyer och HUD. state: 0 = inte hittad, 1 = hittad
## tidigare, 2 = hittad nu.
static func draw_chime_icon(ci: CanvasItem, at: Vector2, s: float, state: int) -> void:
	var glass := Color(0.78, 0.92, 1.0, 0.95) if state == 2 else (Color(0.78, 0.92, 1.0, 0.45) if state == 1 else Color(1, 1, 1, 0.0))
	var edge := Color(1, 1, 1, 0.95) if state > 0 else Color(1, 1, 1, 0.55)
	# Snöre upptill, glaskupa, kläpp och en smal pappersremsa som hänger snett.
	var dark := Color(0.12, 0.1, 0.14, 0.6)
	ci.draw_line(at + Vector2(0, -s * 1.55), at + Vector2(0, -s * 0.95), dark, 4.0, true)
	ci.draw_line(at + Vector2(0, -s * 1.55), at + Vector2(0, -s * 0.95), edge, 2.0, true)
	var dome := PackedVector2Array()
	for k in 13:
		var a := PI + PI * k / 12.0
		dome.append(at + Vector2(cos(a) * 0.95, sin(a) * 0.95) * s)
	if state > 0:
		draw_glow(ci, at, s, state)
		ci.draw_colored_polygon(dome, glass)
		ci.draw_circle(at + Vector2(s * 0.3, -s * 0.45), s * 0.14, Color(0.92, 0.32, 0.25, 0.9 if state == 2 else 0.5))
	ci.draw_polyline(dome + PackedVector2Array([dome[0]]), dark, 5.0, true)
	ci.draw_polyline(dome + PackedVector2Array([dome[0]]), edge, 2.5, true)
	ci.draw_line(at, at + Vector2(0, s * 0.35), edge, 2.0, true)
	var strip := PackedVector2Array([at + Vector2(-s * 0.16, s * 0.35), at + Vector2(s * 0.16, s * 0.35),
		at + Vector2(s * 0.4, s * 1.5), at + Vector2(s * 0.08, s * 1.52)])
	if state > 0:
		ci.draw_colored_polygon(strip, Color(1.0, 0.9, 0.55, 0.95 if state == 2 else 0.5))
	ci.draw_polyline(strip + PackedVector2Array([strip[0]]), edge, 2.0, true)


static func draw_glow(ci: CanvasItem, at: Vector2, s: float, state: int) -> void:
	if state == 2:
		ci.draw_circle(at, s * 1.6, Color(1, 0.9, 0.6, 0.18))
