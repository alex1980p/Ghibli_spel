extends AudioStreamPlayer
## Bakgrundsmusik: spelas i loop och tonas in mjukt när spelet startar.

@export_range(-40.0, 6.0) var target_volume_db := -6.0
@export var fade_in_time := 3.0


func _ready() -> void:
	if stream is AudioStreamMP3:
		(stream as AudioStreamMP3).loop = true
	elif stream is AudioStreamOggVorbis:
		(stream as AudioStreamOggVorbis).loop = true
	volume_db = -40.0
	play()
	create_tween().tween_property(self, "volume_db", target_volume_db, fade_in_time) \
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
