extends CanvasLayer
## Titelskärm, kapitelval, paus och kapitelslut. Allt byggs i kod med samma
## pappersstil (ui_kit.gd). Fungerar med mus, pek, tangentbord och handkontroll.

signal play_chapter(index: int)
signal resume
signal restart_stop       ## tillbaka till senaste hållplatsen
signal restart_chapter
signal to_title

const Kit := preload("res://ui/ui_kit.gd")
const Platform := preload("res://device.gd")

var _root: Control
var _page: Control


func _ready() -> void:
	layer = 26
	process_mode = Node.PROCESS_MODE_ALWAYS
	_root = Kit.full_rect(Control.new())
	_root.theme = Kit.theme()
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)


func is_open() -> bool:
	return _page != null


func close() -> void:
	if _page:
		_page.queue_free()
		_page = null


func _new_page(shade: Color) -> Control:
	close()
	_page = Kit.full_rect(Control.new())
	_root.add_child(_page)
	if shade.a > 0.0:
		var bg := Kit.full_rect(ColorRect.new())
		bg.color = shade
		_page.add_child(bg)
	return _page


func _center_panel(page: Control, width := 1000.0) -> VBoxContainer:
	var center := Kit.full_rect(CenterContainer.new())
	page.add_child(center)
	var panel := PanelContainer.new()
	panel.custom_minimum_size = Vector2(width, 0)
	center.add_child(panel)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 22)
	panel.add_child(col)
	return col


# ------------------------------------------------------------------ titel
func show_title() -> void:
	var page := _new_page(Color(0, 0, 0, 0))
	# Mörkare mot vänster så att titeln läses mot himlen.
	var grad := Gradient.new()
	grad.set_color(0, Color(0.05, 0.04, 0.1, 0.55))
	grad.set_color(1, Color(0.05, 0.04, 0.1, 0.0))
	var gt := GradientTexture2D.new()
	gt.gradient = grad
	gt.fill_to = Vector2(1, 0)
	var shade := TextureRect.new()
	shade.texture = gt
	shade.set_anchors_preset(Control.PRESET_LEFT_WIDE)
	shade.offset_right = 1300
	shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(shade)

	var col := VBoxContainer.new()
	col.position = Vector2(120, 150)
	col.add_theme_constant_override("separation", 20)
	page.add_child(col)
	var title := Kit.outlined(Kit.label("Busshållplatsen", 128, Kit.CREAM), 14)
	title.autowrap_mode = TextServer.AUTOWRAP_OFF
	col.add_child(title)
	var sub := Kit.outlined(Kit.label("En sommarresa i fem hållplatser", 46, Color(1.0, 0.9, 0.7)), 8)
	sub.autowrap_mode = TextServer.AUTOWRAP_OFF
	col.add_child(sub)
	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 50)
	col.add_child(gap)

	var play := Kit.button("Fortsätt resan" if Game.has_any_progress() else "Börja resan")
	play.pressed.connect(func(): play_chapter.emit(_first_open_chapter()))
	col.add_child(play)
	var chapters := Kit.button("Kapitel")
	chapters.pressed.connect(show_chapters)
	col.add_child(chapters)
	col.add_child(_sound_button())
	if not OS.has_feature("web") and not Platform.is_mobile():
		var quit := Kit.button("Avsluta")
		quit.pressed.connect(func(): get_tree().quit())
		col.add_child(quit)
	play.grab_focus.call_deferred()


func _first_open_chapter() -> int:
	# Första byggda kapitlet som inte är klart; annars det sista byggda.
	var last := 0
	for i in Game.CHAPTERS.size():
		if not Game.is_built(i):
			break
		last = i
		if not Game.is_completed(Game.CHAPTERS[i].id):
			return i
	return last


func _sound_button() -> Button:
	var b := Kit.button("")
	var refresh := func(): b.text = "Ljud: på" if Game.sound_on else "Ljud: av"
	refresh.call()
	b.pressed.connect(func():
		Game.set_sound(not Game.sound_on)
		refresh.call())
	return b


# ------------------------------------------------------------------ kapitel
func show_chapters() -> void:
	var page := _new_page(Kit.SHADE)
	var col := _center_panel(page, 1240)
	col.add_child(Kit.label("Resan", 64))
	var first: Button
	for i in Game.CHAPTERS.size():
		var ch: Dictionary = Game.CHAPTERS[i]
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 28)
		col.add_child(row)
		var b := Kit.button("%d. %s" % [i + 1, ch.title], 600)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		row.add_child(b)
		var info := Kit.label("", 36, Kit.INK_SOFT)
		info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		info.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		row.add_child(info)
		if not Game.is_built(i):
			b.disabled = true
			info.text = "%s  ·  kommer snart" % ch.clock
			continue
		if not Game.is_unlocked(i):
			b.disabled = true
			info.text = "Låst"
			continue
		var found := Game.chimes_found(ch.id).count(true)
		var best := Game.best_time(ch.id)
		info.text = "%s  ·  klockor %d/%d" % [ch.clock, found, ch.chimes]
		if best > 0.0:
			info.text += "  ·  bästa %s" % Game.format_time(best)
		b.pressed.connect(func(): play_chapter.emit(i))
		if first == null:
			first = b
	var back := Kit.button("Tillbaka")
	back.pressed.connect(show_title)
	col.add_child(back)
	(first if first else back).grab_focus.call_deferred()


# ------------------------------------------------------------------ paus
func show_pause() -> void:
	var page := _new_page(Kit.SHADE)
	var col := _center_panel(page, 700)
	col.add_child(Kit.label("Paus", 64, Kit.INK, HORIZONTAL_ALIGNMENT_CENTER))
	var items := [
		["Fortsätt", resume],
		["Tillbaka till hållplatsen", restart_stop],
		["Börja om kapitlet", restart_chapter],
	]
	var first: Button
	for it in items:
		var b := Kit.button(it[0], 600)
		var sig: Signal = it[1]
		b.pressed.connect(func(): sig.emit())
		col.add_child(b)
		if first == null:
			first = b
	col.add_child(_sound_button())
	var t := Kit.button("Till titeln", 600)
	t.pressed.connect(func(): to_title.emit())
	col.add_child(t)
	first.grab_focus.call_deferred()


# ------------------------------------------------------------------ kapitelslut
## result: title, time, record, chimes (Array 0/1/2), seeds, seeds_total, next
func show_end(result: Dictionary) -> void:
	var page := _new_page(Kit.SHADE)
	var col := _center_panel(page, 1100)
	col.add_child(Kit.label(result.title, 62, Kit.INK, HORIZONTAL_ALIGNMENT_CENTER))

	var stats := HBoxContainer.new()
	stats.alignment = BoxContainer.ALIGNMENT_CENTER
	stats.add_theme_constant_override("separation", 70)
	col.add_child(stats)
	var t := Kit.label("Tid  %s" % Game.format_time(result.time), 46)
	t.autowrap_mode = TextServer.AUTOWRAP_OFF
	stats.add_child(t)
	var s := Kit.label("Lövfrön  %d / %d" % [result.seeds, result.seeds_total], 46)
	s.autowrap_mode = TextServer.AUTOWRAP_OFF
	stats.add_child(s)
	if result.record:
		col.add_child(Kit.label("Nytt rekord!", 40, Kit.ACCENT, HORIZONTAL_ALIGNMENT_CENTER))

	var chimes := Control.new()
	chimes.custom_minimum_size = Vector2(0, 110)
	var states: Array = result.chimes
	chimes.draw.connect(func():
		var w := chimes.size.x
		for i in states.size():
			var at := Vector2(w * 0.5 + (i - (states.size() - 1) * 0.5) * 120.0, 36)
			chimes.draw_circle(at + Vector2(0, 14), 50.0, Color(0.15, 0.2, 0.3, 0.12))
			Kit.draw_chime_icon(chimes, at, 30.0, states[i]))
	col.add_child(chimes)
	var found := states.filter(func(v): return v > 0).size()
	var msg := "Alla vindklockor hittade!" if found == states.size() else "Vindklockor: %d av %d – de saknade klingar någonstans längs vägen." % [found, states.size()]
	col.add_child(Kit.label(msg, 36, Kit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER))
	col.add_child(Kit.label(result.next, 36, Kit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER))

	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 30)
	col.add_child(row)
	var again := Kit.button("Spela igen", 400)
	again.pressed.connect(func(): restart_chapter.emit())
	row.add_child(again)
	var next := Kit.button("Nästa kapitel", 400)
	var n: int = result.get("next_index", -1)
	if Game.is_built(n):
		next.pressed.connect(func(): play_chapter.emit(n))
	else:
		next.disabled = true
		next.tooltip_text = "Kommer snart"
	row.add_child(next)
	var home := Kit.button("Till titeln", 400)
	home.pressed.connect(func(): to_title.emit())
	row.add_child(home)
	(again if next.disabled else next).grab_focus.call_deferred()
