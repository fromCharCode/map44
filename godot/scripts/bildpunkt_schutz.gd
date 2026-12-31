extends CompositorEffect
## Schutz gegen ungültige Bildpunkte (shaders/bildpunkt_schutz.glsl) unter Vulkan.
##
## Eine Potenz mit negativer Basis oder die Richtung eines Nullvektors ergibt auf NVIDIA und AMD „keine Zahl“, Metal rechnet
## darüber hinweg. Solche Punkte fallen auf dem Mac deshalb nie auf, unter Windows werden daraus grelle, blinkende Flecken.
## Die bekannten Stellen in den Shadern sind abgesichert, dieser Durchgang fängt den Rest ab, bevor Kantenglättung,
## Hochrechnung und Glühen ihn verteilen.

var _rd: RenderingDevice
var _shader: RID
var _pipe: RID
var _aus := false
var grenze := 40.0


func _init() -> void:
	effect_callback_type = EFFECT_CALLBACK_TYPE_POST_TRANSPARENT
	access_resolved_color = true


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and _rd != null and _shader.is_valid():
		_rd.free_rid(_shader)        # die Pipeline hängt am Shader und geht mit


func _render_callback(_typ: int, daten: RenderData) -> void:
	if _aus:
		return
	if _rd == null and not _bauen():
		_aus = true
		return
	var puffer := daten.get_render_scene_buffers() as RenderSceneBuffersRD
	if puffer == null:
		return
	var gr := puffer.get_internal_size()
	var farbe := puffer.get_color_layer(0)
	if gr.x <= 0 or gr.y <= 0 or not farbe.is_valid():
		return
	if _rd.texture_get_format(farbe).format != RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT:
		_aus = true
		return
	var bild := RDUniform.new()
	bild.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
	bild.binding = 0
	bild.add_id(farbe)
	var satz := UniformSetCacheRD.get_cache(_shader, 0, [bild])
	var werte := PackedInt32Array([gr.x, gr.y]).to_byte_array()
	werte.append_array(PackedFloat32Array([grenze, 0.0]).to_byte_array())
	var liste := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(liste, _pipe)
	_rd.compute_list_bind_uniform_set(liste, satz, 0)
	_rd.compute_list_set_push_constant(liste, werte, werte.size())
	_rd.compute_list_dispatch(liste, (gr.x + 7) / 8, (gr.y + 7) / 8, 1)
	_rd.compute_list_end()


func _bauen() -> bool:
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:
		return false
	var f: RDShaderFile = load("res://shaders/bildpunkt_schutz.glsl")
	var spirv := f.get_spirv() if f else null
	if spirv == null or spirv.compile_error_compute != "":
		push_error("Bildpunktschutz: Shader nicht übersetzt")
		return false
	_shader = _rd.shader_create_from_spirv(spirv, "Bildpunktschutz")
	_pipe = _rd.compute_pipeline_create(_shader)
	return true
