extends Node2D
## Banan: håller ihop kamera, parallax-effekter och atmosfär.

@export var level_end := 17300.0   ## sätts av gen_main.py
@export var camera_rise := 420     ## hur långt kameran får lyfta (px)

@export var cloud_drift_speed := 10.0  ## basfart för molnen (px/s); varje moln får egen fart
const CLOUD_SPAN := 3840.0  ## samma som molnlagrens motion_mirroring
## Molnlager och hur fort de driver i förhållande till basfarten: närmare moln
## ser ut att driva snabbare än de bortom bergen.
const CLOUD_DRIFT := {"CloudsFar": 0.5, "CloudsNear": 1.1}

@onready var player: CharacterBody2D = $Player
var _clouds: Array[Node2D] = []
var _cloud_speeds: Array[float] = []
@onready var pollen: GPUParticles2D = $Pollen
@onready var vending_light: PointLight2D = get_node_or_null("VendingLight")
@onready var rice_layer: ParallaxLayer = get_node_or_null("Background/Ricefields")
@onready var rice_mat: ShaderMaterial = (rice_layer.get_node("Sprite2D") as Sprite2D).material if rice_layer else null

## Fart för risfältets närmaste rader (resten av lagret följer rice_layer.motion_scale).
## Mjuk övergång i shadern gör att fältet inte glider som en stel skiva mot vägen.
@export var rice_near_speed := 0.78
const LAYER_WIDTH := 1920.0

## Gemensam vind: styr träd, buskar, gräs, risfält och pollen via globala
## shader-parametrar (se shaders/wind.gdshaderinc). 0 = stilla, 1 = blåsigt.
@export_range(0.0, 1.5) var wind_strength := 0.6
var _wind_time := 0.0
@onready var _pollen_process: ParticleProcessMaterial = pollen.process_material

var _time := 0.0
var _light_energy := 1.0


func _ready() -> void:
	preload("res://device.gd").apply(self)
	if vending_light:
		_light_energy = vending_light.energy
	# Moln längre fram (större) driver lite snabbare än de mindre/avlägsna.
	for layer_name: String in CLOUD_DRIFT:
		for c: Node in get_node("Background/" + layer_name).get_children():
			_clouds.append(c as Node2D)
			var size_factor := 0.7 + 0.6 * (c as Node2D).scale.x
			_cloud_speeds.append(cloud_drift_speed * CLOUD_DRIFT[layer_name] * size_factor)
	var cam: Camera2D = player.get_node("Camera2D")
	cam.limit_left = 0
	cam.limit_right = int(level_end)
	# Kameran står still i höjdled på marken, taken och i kronorna, men lyfter
	# med vid höga hopp och glid (den sitter en bit under spelaren, se player.tscn).
	cam.limit_top = -camera_rise
	cam.limit_bottom = 1080
	cam.reset_smoothing()


## Samma byformel som wind_gust() i shaders/wind.gdshaderinc.
func wind_gust(world_x: float) -> float:
	var t := _wind_time - world_x / 550.0
	var g := 0.55 * sin(t * 0.42) + 0.30 * sin(t * 1.07 + 1.7) + 0.15 * sin(t * 2.61 + 0.4)
	g = smoothstep(-0.35, 0.95, g)
	return wind_strength * (0.3 + 0.7 * g)


func _process(delta: float) -> void:
	_time += delta
	_wind_time += delta
	RenderingServer.global_shader_parameter_set("wind_time", _wind_time)
	RenderingServer.global_shader_parameter_set("wind_strength", wind_strength)
	for i in _clouds.size():
		var cloud := _clouds[i]
		cloud.position.x = fposmod(cloud.position.x + _cloud_speeds[i] * delta, CLOUD_SPAN)

	# Pollenmolnet följer kamerans mitt; partiklarna själva ligger kvar i världen.
	var cam := get_viewport().get_camera_2d()
	if cam:
		var center := cam.get_screen_center_position()
		pollen.global_position = center
		# Pollenet driver med byarna.
		var gust := wind_gust(center.x)
		_pollen_process.gravity = Vector3(8.0 + 70.0 * gust, -6.0 + 4.0 * gust, 0.0)
		var cam_left := center.x - get_viewport_rect().size.x * 0.5
		RenderingServer.global_shader_parameter_set("camera_left", cam_left)
		if rice_layer:
			var extra := rice_near_speed - rice_layer.motion_scale.x
			rice_mat.set_shader_parameter("near_shift", fposmod(cam_left * extra / LAYER_WIDTH, 1.0))

	if vending_light == null:
		return
	# Varuautomatens lysrör flimrar nästan omärkligt.
	var flicker := 1.0 + 0.04 * sin(_time * 13.0) + 0.03 * sin(_time * 31.0)
	if fmod(_time, 7.3) < 0.06:
		flicker *= 0.75
	vending_light.energy = _light_energy * flicker
