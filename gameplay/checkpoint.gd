extends Node2D
## Busshållplatsskylt = kontrollpunkt. Rund skylt på en stolpe med en liten
## tidtabell. När spelaren passerar snurrar skylten, lyser varmt och plingar,
## och den blir platsen man börjar om på efter ett fall.
## Nodens position är stolpens fot.

signal reached(stop: Node2D)

@export var stop_name := "Hållplats"
@export var active := false

const POLE_H := 340.0
const RING := Color(0.16, 0.47, 0.52)
const RING_OFF := Color(0.42, 0.52, 0.55)

var player: Node2D
var _spin := -1.0         ## >= 0: snurrar efter aktivering
var _glow := 0.0
var _time := 0.0


func _ready() -> void:
	z_index = -1
	_glow = 1.0 if active else 0.0


## Var spelaren ställs efter ett fall (på vägen bredvid skylten).
func respawn_point(ground_y: float) -> Vector2:
	return Vector2(global_position.x + 60.0, ground_y)


func _process(delta: float) -> void:
	_time += delta
	if not active and player and player.global_position.x > global_position.x - 30.0:
		active = true
		_spin = 0.0
		Game.sfx("checkpoint", -4.0)
		reached.emit(self)
	if _spin >= 0.0:
		_spin += delta
		if _spin > 0.9:
			_spin = -1.0
	_glow = move_toward(_glow, 1.0 if active else 0.0, delta * 2.0)
	queue_redraw()


func _draw() -> void:
	# Skugga åt höger (låg sol från vänster).
	draw_set_transform(Vector2(40, 2), 0.0, Vector2(1.0, 0.18))
	draw_circle(Vector2.ZERO, 46.0, Color(0.1, 0.12, 0.2, 0.25))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	# Betongfot och stolpe (solljus på vänster kant).
	draw_rect(Rect2(-20, -16, 40, 18), Color(0.62, 0.6, 0.56))
	draw_rect(Rect2(-20, -16, 6, 18), Color(0.82, 0.76, 0.64))
	draw_rect(Rect2(-4, -POLE_H, 8, POLE_H - 14), Color(0.5, 0.52, 0.56))
	draw_rect(Rect2(-4, -POLE_H, 2.5, POLE_H - 14), Color(0.92, 0.8, 0.6))
	# Tidtabellen.
	var tt := Rect2(-26, -POLE_H + 64, 52, 74)
	draw_rect(tt, Color(0.95, 0.93, 0.86))
	draw_rect(tt, Color(0.3, 0.3, 0.32), false, 2.0)
	for k in 5:
		draw_line(Vector2(-18, tt.position.y + 14 + k * 12), Vector2(18 - (k % 2) * 8, tt.position.y + 14 + k * 12), Color(0.35, 0.35, 0.4, 0.7), 2.0)
	# Den runda skylten; snurrar runt stolpen när den aktiveras.
	var sx := cos(_spin * TAU * 2.0) if _spin >= 0.0 else 1.0
	var center := Vector2(0, -POLE_H - 6)
	if _glow > 0.01:
		draw_circle(center, 70.0, Color(1.0, 0.85, 0.5, 0.10 * _glow))
		draw_circle(center, 52.0, Color(1.0, 0.9, 0.6, 0.14 * _glow))
	draw_set_transform(center, 0.0, Vector2(maxf(absf(sx), 0.06), 1.0))
	draw_circle(Vector2.ZERO, 40.0, RING_OFF.lerp(RING, _glow))
	draw_circle(Vector2.ZERO, 31.0, Color(0.97, 0.96, 0.92))
	draw_arc(Vector2.ZERO, 40.0, PI * 1.05, PI * 1.6, 12, Color(1, 0.9, 0.7, 0.8), 3.0, true)
	if sx > 0.0:
		# Busspiktogram.
		var ink := Color(0.15, 0.3, 0.35)
		draw_rect(Rect2(-17, -14, 34, 22), ink)
		draw_rect(Rect2(-13, -10, 9, 8), Color(0.97, 0.96, 0.92))
		draw_rect(Rect2(-2, -10, 9, 8), Color(0.97, 0.96, 0.92))
		draw_rect(Rect2(9, -10, 5, 8), Color(0.97, 0.96, 0.92))
		draw_circle(Vector2(-9, 10), 4.5, ink)
		draw_circle(Vector2(9, 10), 4.5, ink)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
