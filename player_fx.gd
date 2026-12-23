extends Node2D
## Spelarens avtryck i miljön:
## - dammoln från asfalten vid landning, hopp, inbromsning och steg i full fart
## - buskar och träd som gungar till när man landar i dem eller springer förbi
## - löv som yr upp när man landar i en buske eller trädkrona
## Lyssnar på signalerna från player.gd. Dammet ritas i _draw (inga bildfiler).

const ROAD_DUST := Color(0.92, 0.87, 0.77, 0.9)
const ROOF_DUST := Color(0.82, 0.78, 0.70, 0.6)
const MAX_PUFFS := 160

@export var pass_push := 1.0   ## hur mycket buskar/träd rör sig när man springer förbi

var rng := RandomNumberGenerator.new()
var _main: Node
var _player: CharacterBody2D
var _life: Node
var _puffs: Array[Dictionary] = []
## Fjädrar per växt: { sprite, mat, kind, push, pv, squash, sv }
var _plants: Array[Dictionary] = []
var _plant_by_name: Dictionary = {}


func _ready() -> void:
	rng.randomize()
	_main = get_parent()
	_player = _main.get_node("Player")
	_life = _main.get_node_or_null("AmbientLife")
	_player.landed.connect(_on_landed)
	_player.jumped.connect(_on_jumped)
	_player.skidded.connect(_on_skidded)
	_player.footstep.connect(_on_footstep)
	# Egen materialkopia per buske/träd så att var och en kan gunga för sig.
	for n: Node in _main.get_node("Scenery").get_children():
		var spr := n as Sprite2D
		if spr == null or not (spr.material is ShaderMaterial):
			continue
		var kind := "tree" if n.name.begins_with("Tree") else ("bush" if n.name.begins_with("Bush") else "")
		if kind == "":
			continue
		spr.material = spr.material.duplicate()
		var plant := {"sprite": spr, "mat": spr.material, "kind": kind,
			"push": 0.0, "pv": 0.0, "squash": 0.0, "sv": 0.0}
		_plants.append(plant)
		_plant_by_name[String(n.name)] = plant


func _wind(x: float) -> float:
	return _main.wind_gust(x) if _main.has_method("wind_gust") else 0.4


## Avsatsen "BushALedge1" hör till växten "BushA".
func _plant_for(surface: Object) -> Dictionary:
	if surface == null or not (surface is Node):
		return {}
	var n := String((surface as Node).name)
	var i := n.find("Ledge")
	return _plant_by_name.get(n.substr(0, i), {}) if i > 0 else {}


func _surface_kind(surface: Object) -> String:
	if surface == null or not (surface is Node):
		return "none"
	var n := String((surface as Node).name)
	if n.begins_with("Bush"):
		return "bush"
	if n.begins_with("Tree"):
		return "tree"
	if n == "Ground":
		return "road"
	if n == "Rope" or n.contains("Awning"):
		return "none"
	return "roof"


# --- Händelser ------------------------------------------------------------------

func _on_landed(pos: Vector2, impact: float, surface: Object) -> void:
	var strength := clampf(impact / 1500.0, 0.2, 1.0)
	match _surface_kind(surface):
		"road":
			_dust(pos, int(6 + 10 * strength), strength, 0.0, ROAD_DUST)
		"roof":
			_dust(pos, int(3 + 5 * strength), strength * 0.7, 0.0, ROOF_DUST)
		"bush", "tree":
			var plant := _plant_for(surface)
			if not plant.is_empty():
				var tree: bool = plant.kind == "tree"
				plant.sv += (260.0 if tree else 420.0) * strength
				plant.pv += _player.velocity.x * (0.08 if tree else 0.2)
			if _life and _life.has_method("burst_leaves"):
				_life.burst_leaves(pos, int(4 + 8 * strength), _player.velocity.x, 790.0)


func _on_jumped(pos: Vector2, surface: Object) -> void:
	match _surface_kind(surface):
		"road":
			_dust(pos, 4, 0.4, -signf(_player.velocity.x) * 0.5, ROAD_DUST)
		"bush", "tree":
			var plant := _plant_for(surface)
			if not plant.is_empty():
				plant.sv -= 160.0       # avsparken får toppen att fjädra upp
				plant.pv -= _player.velocity.x * 0.12
			if _life and _life.has_method("burst_leaves"):
				_life.burst_leaves(pos, 3, _player.velocity.x, 790.0)


func _on_skidded(pos: Vector2, dir: float) -> void:
	if _surface_kind(_player._surface) == "road":
		_dust(pos + Vector2(dir * 10.0, 0.0), 2, 0.45, dir, ROAD_DUST)


func _on_footstep(pos: Vector2, speed: float) -> void:
	if _surface_kind(_player._surface) == "road" and speed > 790.0:
		_dust(pos, 1, 0.25, -signf(_player.velocity.x) * 0.6, ROAD_DUST)


# --- Damm -----------------------------------------------------------------------

## bias: -1..1 skjuter dammet åt ett håll (bakåt vid steg/bromsning), 0 = åt båda håll.
func _dust(at: Vector2, count: int, strength: float, bias: float, color: Color) -> void:
	for k in count:
		if _puffs.size() >= MAX_PUFFS:
			return
		var side := rng.randf_range(-1.0, 1.0)
		if bias != 0.0:
			side = signf(bias) * rng.randf_range(0.2, 1.0)
		_puffs.append({
			"pos": at + Vector2(side * 14.0, rng.randf_range(-4.0, 2.0)),
			"vel": Vector2(side * rng.randf_range(160.0, 420.0) * (0.5 + strength), -rng.randf_range(20.0, 110.0) * strength),
			"r": rng.randf_range(8.0, 13.0) * (0.7 + strength * 0.6),
			"grow": rng.randf_range(22.0, 38.0) * (0.6 + strength),
			"t": 0.0, "life": rng.randf_range(0.7, 1.2) * (0.7 + strength * 0.5),
			"color": color,
		})


func _process(delta: float) -> void:
	for i in range(_puffs.size() - 1, -1, -1):
		var p := _puffs[i]
		p.t += delta
		if p.t >= p.life:
			_puffs.remove_at(i)
			continue
		var v: Vector2 = p.vel
		v.x += 40.0 * _wind(p.pos.x) * delta    # vinden tar dammet
		v *= exp(-3.2 * delta)                  # luftmotstånd
		v.y -= 8.0 * delta                      # varmt damm stiger lite
		p.vel = v
		p.pos += v * delta
		p.r += p.grow * delta

	_update_plants(delta)
	_update_player_dapple()
	queue_redraw()


## Spelaren får lövskugga och solkatter när hen står under en trädkrona:
## samma område som markens skugga (noden Dapples/<träd>).
func _update_player_dapple() -> void:
	var mat := _player.get_node("AnimatedSprite2D").material as ShaderMaterial
	if mat == null:
		return
	var px := _player.global_position.x
	var best: ColorRect = null
	for n: Node in _main.get_node("Dapples").get_children():
		var r := n as ColorRect
		if px > r.position.x - 60.0 and px < r.position.x + r.size.x + 60.0:
			best = r
	# Bara nära marken: högt uppe i kronan är det lövverket självt, inte skuggan.
	if best and _player.global_position.y > 700.0:
		mat.set_shader_parameter("dapple_x", best.position.x + best.size.x * 0.5)
		mat.set_shader_parameter("dapple_half_w", best.size.x * 0.5)
	else:
		mat.set_shader_parameter("dapple_half_w", 0.0)


# --- Växter ---------------------------------------------------------------------

func _update_plants(delta: float) -> void:
	var px := _player.global_position.x
	var fast := absf(_player.velocity.x) > 460.0 and _player.is_on_floor()
	for plant in _plants:
		var spr: Sprite2D = plant.sprite
		var tree: bool = plant.kind == "tree"
		# Spring förbi nära en buske/stam: fartvinden knuffar den lite.
		if fast and pass_push > 0.0:
			var w := spr.texture.get_width() * spr.scale.x
			var cx := spr.position.x + w * 0.5
			if absf(px - cx) < w * (0.25 if tree else 0.5):
				plant.pv += signf(_player.velocity.x) * (40.0 if tree else 140.0) * pass_push * delta * 10.0
		# Dämpade fjädrar: gungar tillbaka och klingar av.
		var k := 30.0 if tree else 70.0
		var c := 4.5 if tree else 7.0
		plant.pv += (-k * plant.push - c * plant.pv) * delta
		plant.push += plant.pv * delta
		plant.sv += (-k * 1.4 * plant.squash - c * 1.2 * plant.sv) * delta
		plant.squash += plant.sv * delta
		var mat: ShaderMaterial = plant.mat
		mat.set_shader_parameter("push_px", clampf(plant.push, -40.0, 40.0))
		mat.set_shader_parameter("squash_px", clampf(plant.squash, -20.0, 30.0))


func _draw() -> void:
	for p in _puffs:
		var k: float = p.t / p.life
		var c: Color = p.color
		var a := c.a * pow(1.0 - k, 1.5) * minf(k * 6.0, 1.0)
		# Mjuk kant: flera svaga koncentriska lager, tätast i mitten.
		for j in 6:
			var f := 1.0 - float(j) * 0.15
			draw_circle(p.pos + Vector2(0.0, -p.r * 0.2 * (1.0 - f)), p.r * f, Color(c.r, c.g, c.b, a * 0.17))
