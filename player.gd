extends CharacterBody2D
## Spelaren: plattformsfysik i Super Mario Bros-anda.
## Storlek ~1,75 m i busskurens skala; all fysik är skalad med samma faktor (1,31)
## så att hopp och fart känns likadant i förhållande till kroppen.
## - Snabb acceleration, friktion och "sladd" när man vänder.
## - Variabel hopphöjd: släpp hoppknappen tidigt för ett kortare hopp.
## - Coyote time (kan hoppa en kort stund efter att ha gått över en kant)
##   och hoppbuffert (ett tryck strax före landning räknas).
## - Håll Shift (eller X / gamepad-knapp) för att springa snabbare.
## - Glidflyg: tryck hopp igen i luften och håll in, så vecklas kappan ut som ett
##   segel. Fallet bromsas och vindbyarna bär henne framåt.

## Händelser som miljön reagerar på (damm, buskar som gungar, löv som yr).
## surface är kroppen spelaren står/landar på (marken, en avsats …) eller null.
signal landed(pos: Vector2, impact: float, surface: Object)
signal jumped(pos: Vector2, surface: Object)
signal skidded(pos: Vector2, dir: float)
signal footstep(pos: Vector2, speed: float)
signal glide_changed(active: bool)

@export_group("Rörelse")
@export var walk_speed := 734.0
@export var run_speed := 1127.0
@export var acceleration := 3930.0
@export var air_acceleration := 2751.0
@export var ground_friction := 4454.0
@export var air_friction := 917.0
@export var skid_bonus := 3406.0  ## extra inbromsning när man byter riktning

@export_group("Hopp")
@export var jump_velocity := -1808.0
@export var run_jump_bonus := -157.0  ## lite högre hopp i full fart, som i Mario
@export var gravity_up := 3930.0      ## medan man stiger och håller inne hopp
@export var gravity_down := 6288.0    ## fall och när hoppet släppts
@export var jump_cut := 0.45          ## hastighetsfaktor när hoppknappen släpps
@export var max_fall_speed := 2358.0
@export var coyote_time := 0.1
@export var jump_buffer_time := 0.12

@export_group("Glidflyg")
@export var glide_fall_speed := 290.0   ## sjunkfart med utspänd kappa
@export var glide_brake := 5200.0       ## hur snabbt ett fall bromsas när kappan öppnas
@export var glide_top_speed := 1000.0   ## egen fart framåt i glid (vinden kommer ovanpå)
@export var glide_wind_push := 520.0    ## px/s som en full vindby lägger till åt höger

@export_group("Grafik")
## Spritens pixel där fötterna står, relativt bildens mitt (384x384-renderingen).
@export var feet_offset := Vector2(-20.1, -163.5)

@export_group("Skugga")
## Låg sol från vänster: skuggan faller lite åt höger om fötterna.
@export var shadow_offset_x := 34.0
@export var shadow_max_height := 520.0

@export_group("Följdrörelser")
@export var lean_degrees := 5.0        ## lutning in i acceleration / bakåt vid inbromsning
@export var squash_amount := 0.6       ## hur mycket kroppen trycks ihop/sträcks

@onready var sprite: AnimatedSprite2D = $AnimatedSprite2D
@onready var shadow: Sprite2D = $Shadow
@onready var camera: Camera2D = $Camera2D

var _coyote := 0.0
var _buffer := 0.0
var _jumping := false
var _facing := 1.0
var _surface: Object = null       ## det spelaren senast stod på
var _step_dist := 0.0
var _skid_cooldown := 0.0
# Följdrörelser (bara grafik, påverkar inte fysiken).
var _base_scale := Vector2.ONE
var _squash := 0.0          ## >0 = ihoptryckt, <0 = utsträckt
var _squash_v := 0.0
var _lean := 0.0
var _prev_vx := 0.0
var _land_timer := 0.0
var _glide_wanted := false   ## hopp trycktes i luften och hålls in
var gliding := false
## Av när story, menyer eller kapitelslut tar över: spelaren står kvar och
## tar inte emot knappar, men fysik och animationer fortsätter.
var controllable := true
## Extra uppåtkraft från uppvindar (sätts av områden i banan; 0 = ingen).
var updraft := 0.0


func _ready() -> void:
	_ensure_input_actions()
	sprite.offset = feet_offset
	_base_scale = sprite.scale
	floor_snap_length = 10.0
	add_to_group("player")


func _pressed(action: String) -> bool:
	return controllable and Input.is_action_pressed(action)


func _just_pressed(action: String) -> bool:
	return controllable and Input.is_action_just_pressed(action)


## Flyttar spelaren till en kontrollpunkt (efter fall eller "börja om").
func respawn(at: Vector2) -> void:
	global_position = at
	velocity = Vector2.ZERO
	_set_gliding(false)
	_glide_wanted = false
	_jumping = false
	_buffer = 0.0
	_squash = 0.0
	_squash_v = 0.0
	camera.reset_smoothing()


## Studs från t.ex. en markis: hopp behöver inte tryckas, men hålls det in blir studsen högre.
func bounce(speed: float) -> void:
	velocity.y = -speed
	_jumping = false
	_coyote = 0.0
	_buffer = 0.0
	_squash_v -= 11.0


func _set_gliding(on: bool) -> void:
	if on != gliding:
		gliding = on
		glide_changed.emit(on)


func _physics_process(delta: float) -> void:
	var on_floor := is_on_floor()
	var fall_speed := velocity.y

	# Coyote time och hoppbuffert.
	if on_floor:
		_coyote = coyote_time
	else:
		_coyote -= delta
	var jump_pressed := _just_pressed("jump")
	if jump_pressed:
		_buffer = jump_buffer_time
		# Ett nytt tryck i luften (inte ett coyote-hopp) vecklar ut kappan.
		if not on_floor and _coyote <= 0.0:
			_glide_wanted = true
	else:
		_buffer -= delta
	if on_floor or not _pressed("jump"):
		_glide_wanted = false
	# Kappan öppnas när hon slutat stiga (ett tryck på väg upp väntar till toppen).
	_set_gliding(_glide_wanted and not on_floor and velocity.y > -60.0)

	# Gravitation: lättare på väg upp så länge knappen hålls in, tyngre i fall.
	if gliding:
		velocity.y = move_toward(velocity.y, glide_fall_speed, glide_brake * delta)
		velocity.y -= updraft * delta
	elif not on_floor:
		var rising := velocity.y < 0.0 and _pressed("jump")
		var g := gravity_up if rising else gravity_down
		velocity.y = minf(velocity.y + (g - updraft) * delta, max_fall_speed)

	# Hopp (med buffert + coyote time).
	if _buffer > 0.0 and _coyote > 0.0:
		var speed_ratio := clampf(absf(velocity.x) / run_speed, 0.0, 1.0)
		velocity.y = jump_velocity + run_jump_bonus * speed_ratio
		jumped.emit(global_position, _surface)
		_squash_v -= 9.0        # avstampet sträcker kroppen
		_buffer = 0.0
		_coyote = 0.0
		_jumping = true

	# Variabel hopphöjd: kapa uppåtfarten när knappen släpps.
	if _jumping and velocity.y < 0.0 and not _pressed("jump"):
		velocity.y *= jump_cut
		_jumping = false
	if velocity.y >= 0.0:
		_jumping = false

	# Horisontell rörelse med acceleration, friktion och sladd.
	var dir := Input.get_axis("move_left", "move_right") if controllable else 0.0
	var top_speed := run_speed if _pressed("run") else walk_speed
	if gliding:
		top_speed = maxf(glide_top_speed, absf(velocity.x) * 0.98)
	if dir != 0.0:
		var accel := acceleration if on_floor else air_acceleration
		if absf(velocity.x) > 10.0 and signf(dir) != signf(velocity.x):
			accel += skid_bonus if on_floor else air_friction
			if on_floor and absf(velocity.x) > 390.0 and _skid_cooldown <= 0.0:
				skidded.emit(global_position, signf(velocity.x))
				_skid_cooldown = 0.08
		velocity.x = move_toward(velocity.x, dir * top_speed, accel * delta)
		_facing = signf(dir)
	else:
		var friction := ground_friction if on_floor else air_friction
		velocity.x = move_toward(velocity.x, 0.0, friction * delta)

	# Vindbyarna bär den som glider (samma byar som får gräset att böja sig).
	if gliding:
		var level := get_parent()
		if level and level.has_method("wind_gust"):
			velocity.x += glide_wind_push * float(level.wind_gust(global_position.x)) * delta * 2.0

	move_and_slide()
	_emit_ground_events(on_floor, fall_speed, delta)
	_animate(delta)
	_update_shadow()


func _emit_ground_events(was_on_floor: bool, fall_speed: float, delta: float) -> void:
	_skid_cooldown -= delta
	if not is_on_floor():
		return
	_surface = _floor_collider()
	if not was_on_floor:
		landed.emit(global_position, fall_speed, _surface)
		_step_dist = 0.0
		var impact := clampf(fall_speed / max_fall_speed, 0.0, 1.0)
		_squash_v += 4.0 + 12.0 * impact
		if impact > 0.3:
			_land_timer = lerpf(0.06, 0.16, impact)
	elif absf(velocity.x) > 390.0:
		_step_dist += absf(velocity.x) * delta
		if _step_dist > 160.0:
			_step_dist = 0.0
			footstep.emit(global_position, absf(velocity.x))


func _floor_collider() -> Object:
	for i in get_slide_collision_count():
		var c := get_slide_collision(i)
		if c.get_normal().y < -0.7:
			return c.get_collider()
	return null


func _animate(delta: float) -> void:
	sprite.flip_h = _facing < 0.0
	sprite.offset = Vector2(-feet_offset.x if sprite.flip_h else feet_offset.x, feet_offset.y)
	var speed := absf(velocity.x)
	_land_timer -= delta

	if gliding:
		_play("glide")
		sprite.speed_scale = 1.0
	elif not is_on_floor():
		# Upp, vändpunkt och fall har egna bilder där tyget släpar, svävar och blåser upp.
		if velocity.y < -450.0:
			_play("jump_up")
		elif velocity.y < 450.0:
			_play("jump_apex")
		else:
			_play("fall")
		sprite.speed_scale = 1.0
	elif _land_timer > 0.0:
		_play("land")
	elif speed > 25.0:
		# Jogg i gångfart, spring när man håller springknappen; bildtakten följer farten
		# så att fötterna inte glider.
		if speed > walk_speed * 1.08:
			_play("run", true)
			sprite.speed_scale = clampf(speed / run_speed, 0.7, 1.3)
		else:
			_play("walk", true)
			sprite.speed_scale = clampf(speed / walk_speed, 0.45, 1.3)
	else:
		_play("idle")
		sprite.speed_scale = 1.0

	# Lutning: in i accelerationen, bakåt vid inbromsning, lite framåt i luften.
	var ax := (velocity.x - _prev_vx) / maxf(delta, 1e-4)
	_prev_vx = velocity.x
	var target := clampf(ax / 6000.0, -1.0, 1.0) * lean_degrees
	if not is_on_floor():
		target = clampf(velocity.x / run_speed, -1.0, 1.0) * lean_degrees * 0.4
	_lean = lerpf(_lean, target, 1.0 - exp(-10.0 * delta))
	sprite.rotation = deg_to_rad(_lean)

	# Squash & stretch med en dämpad fjäder (landning trycker ihop, avstamp sträcker).
	_squash_v += (-420.0 * _squash - 18.0 * _squash_v) * delta
	_squash = clampf(_squash + _squash_v * delta, -0.35, 0.35)
	var k := _squash * squash_amount * 0.35
	sprite.scale = _base_scale * Vector2(1.0 + k, 1.0 - k)


## Byter animation; mellan jogg och spring behålls steget så att benen inte hoppar.
func _play(anim: String, keep_phase := false) -> void:
	if sprite.animation == anim:
		return
	var frame := sprite.frame
	var progress := sprite.frame_progress
	var from_cycle := sprite.animation in ["walk", "run"]
	sprite.play(anim)
	if keep_phase and from_cycle:
		sprite.set_frame_and_progress(frame, progress)


## Lägger skuggan på marken/plattformen under spelaren; den krymper och
## bleknar med höjden. (Skuggnoden är top_level så att den inte följer med i hoppet.)
func _update_shadow() -> void:
	var from := global_position + Vector2(0, -4)
	var query := PhysicsRayQueryParameters2D.create(from, from + Vector2(0, shadow_max_height))
	query.exclude = [get_rid()]
	var hit := get_world_2d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		shadow.visible = false
		return
	var height: float = hit.position.y - global_position.y
	var k := clampf(1.0 - height / shadow_max_height, 0.0, 1.0)
	shadow.visible = true
	shadow.global_position = Vector2(global_position.x + shadow_offset_x, hit.position.y)
	shadow.scale = Vector2(4.45, 0.55) * lerpf(0.5, 1.0, k)
	shadow.modulate.a = k


## Skapar tangent- och handkontrollsbindningar om projektet saknar dem.
func _ensure_input_actions() -> void:
	var keys := {
		"move_left": [KEY_LEFT, KEY_A],
		"move_right": [KEY_RIGHT, KEY_D],
		"jump": [KEY_SPACE, KEY_W, KEY_UP, KEY_Z],
		"run": [KEY_SHIFT, KEY_X],
	}
	var buttons := {
		"move_left": [JOY_BUTTON_DPAD_LEFT],
		"move_right": [JOY_BUTTON_DPAD_RIGHT],
		"jump": [JOY_BUTTON_A],
		"run": [JOY_BUTTON_X, JOY_BUTTON_B],
	}
	if InputMap.has_action("jump"):
		return  # redan konfigurerat (t.ex. i projektinställningarna)
	for action: String in keys:
		if not InputMap.has_action(action):
			InputMap.add_action(action, 0.3)
		for k: Key in keys[action]:
			var ev := InputEventKey.new()
			ev.physical_keycode = k
			InputMap.action_add_event(action, ev)
		for b: JoyButton in buttons[action]:
			var jb := InputEventJoypadButton.new()
			jb.button_index = b
			InputMap.action_add_event(action, jb)
	# Vänster styrspak.
	for pair in [["move_left", -1.0], ["move_right", 1.0]]:
		var axis := InputEventJoypadMotion.new()
		axis.axis = JOY_AXIS_LEFT_X
		axis.axis_value = pair[1]
		InputMap.action_add_event(pair[0], axis)
