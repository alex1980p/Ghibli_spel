extends RefCounted
## Plattformsanpassning: samma spel på dator och i mobilens webbläsare.
## Testa mobilläget på datorn:  godot --path . -- --mobile   (eller ?mobile i webbadressen)

static var _mobile := -1


static func is_mobile() -> bool:
	if _mobile < 0:
		_mobile = 1 if _detect_mobile() else 0
	return _mobile == 1


static func _detect_mobile() -> bool:
	if OS.get_cmdline_user_args().has("--mobile"):
		return true
	if OS.has_feature("web") and bool(JavaScriptBridge.eval("location.search.indexOf('mobile') >= 0", true)):
		return true
	return OS.has_feature("mobile") or OS.has_feature("web_android") or OS.has_feature("web_ios")


## Mobil: stäng av det som kostar mest men syns minst.
static func apply(main: Node) -> void:
	if not is_mobile():
		return
	# Värmedallringen kräver en extra kopia av hela skärmen varje bildruta.
	var haze := main.get_node_or_null("HeatHaze")
	if haze:
		haze.queue_free()
	var pollen := main.get_node_or_null("Pollen") as GPUParticles2D
	if pollen:
		pollen.amount = maxi(pollen.amount / 2, 8)
