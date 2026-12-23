extends Node2D
## Affärens markis: en avsats som fjädrar. Landar spelaren på den bågnar duken
## (förskjutning i shadow_receiver.gdshader) och slungar upp henne. Håll in hopp
## för högsta höjd. Avsatsen (body) och affärens bild (sprite) ligger i banan.

@export var body: NodePath
@export var sprite: NodePath
@export var bounce := 2350.0
@export var hint_key := "awning"

var _sprite: Sprite2D
var _mat: ShaderMaterial
var _body: Node
var _dip := 0.0
var _v := 0.0


func _ready() -> void:
	add_to_group("hint_spots")
	_body = get_node(body)
	_sprite = get_node(sprite)
	_mat = _sprite.material.duplicate()
	_sprite.material = _mat
	await get_tree().process_frame
	var p := get_tree().get_first_node_in_group("player")
	if p:
		p.landed.connect(_on_landed.bind(p))


func _on_landed(pos: Vector2, _impact: float, surface: Object, player: Node) -> void:
	if surface != _body:
		return
	_v += 900.0
	_mat.set_shader_parameter("dip_x", (pos.x - _sprite.position.x) / (_sprite.texture.get_width() * _sprite.scale.x))
	Game.sfx("boing", -3.0, randf_range(0.96, 1.05))
	player.bounce(bounce)


func _process(delta: float) -> void:
	if absf(_dip) < 0.05 and absf(_v) < 1.0:
		return
	_v += (-620.0 * _dip - 11.0 * _v) * delta
	_dip = clampf(_dip + _v * delta, -24.0, 34.0)
	_mat.set_shader_parameter("dip_px", _dip)
