class_name VegImpostor
extends RefCounted
## Entwickler: Fernbaum-Ansichten aus den Nahmodellen aufnehmen (8 x 8 Richtungen der oberen Halbkugel, siehe
## shaders/tree_far.gdshader). Schreibt je Modell zwei Rohbilder (RGBA float16, linear); tools/blender/veg_far_pack.py
## verkleinert sie und legt die Mip-Ketten für veg_pack.gd an.
##
## Braucht einen echten Renderer, deshalb Aufruf aus dem laufenden Spiel (Grafik-Labor, Schritt "run"):
##   await VegImpostor.bake(main, "<ausgabeordner>")
## Mit nur = ["linde_a", …] werden allein diese Arten aufgenommen, die übrigen Schichten bleiben beim Packen stehen.

const GRID := 8
const FRAME := 192
const SS := 2

const CODE := """
shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2DArray leaf_col : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2DArray bark_col : source_color, filter_linear_mipmap, repeat_enable;
uniform int pass_id = 0;
uniform float cy;
uniform float rad;
instance uniform vec3 dir;
varying vec3 v_n;
varying vec3 v_p;
varying flat float lay;
void vertex() { v_n = NORMAL; v_p = (VERTEX - vec3(0.0, cy, 0.0)) / rad; lay = floor(UV2.x + 0.5); }
void fragment() {
	vec3 c;
	if (lay < 63.5) {
		vec4 t = texture(leaf_col, vec3(UV, lay));
		if (t.a < 0.5) { discard; }
		c = t.rgb * mix(vec3(0.90, 0.93, 0.97), vec3(1.11, 1.07, 0.95), COLOR.g);
	} else {
		c = texture(bark_col, vec3(UV, lay - 64.0)).rgb;
		if (lay > 68.5 && lay < 69.5) { c = mix(c * vec3(0.92, 1.05, 1.15), c * vec3(1.75, 1.22, 0.86), smoothstep(0.28, 0.62, UV2.y)); }
	}
	if (pass_id == 1) {
		vec3 n = normalize(v_n);
		n /= abs(n.x) + abs(n.y) + abs(n.z);
		vec2 e = n.y >= 0.0 ? n.xz : (1.0 - abs(n.zx)) * sign(n.xz);
		c = vec3(e * 0.5 + 0.5, COLOR.r);
	} else if (pass_id == 2) {
		c = vec3(dot(v_p, dir) * 0.5 + 0.5);
	}
	ALBEDO = c;
}
"""


static func _oct_dec(e: Vector2) -> Vector3:
	var t := Vector2(e.x - e.y, e.x + e.y) * 0.5
	return Vector3(t.x, 1.0 - absf(t.x) - absf(t.y), t.y).normalized()


static func bake(host: Node, out: String, nur: Array = []) -> String:
	var tree := host.get_tree()
	await tree.process_frame
	var names: Array = TreeModels.TREES
	DirAccess.make_dir_recursive_absolute(out)
	var sh := Shader.new()
	sh.code = CODE
	var info := {}
	for nm in names:
		if not nur.is_empty() and not nur.has(nm):
			continue
		var mesh: Mesh = TreeModels.raw_lods(nm)[0]
		var bb := mesh.get_aabb()
		var c := Vector3(0, bb.get_center().y, 0)
		var rad := 0.0
		var pv: PackedVector3Array = mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		for v in pv:
			rad = maxf(rad, v.distance_squared_to(c))
		rad = sqrt(rad) * 1.01
		var n := GRID * FRAME * SS
		var vp := SubViewport.new()
		vp.size = Vector2i(n, n)
		vp.own_world_3d = true
		vp.transparent_bg = true
		vp.use_hdr_2d = true
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		host.add_child(vp)
		var cam := Camera3D.new()
		cam.projection = Camera3D.PROJECTION_ORTHOGONAL
		cam.size = 2.0 * rad * GRID
		cam.position = Vector3(0, 0, rad * 3.0)
		cam.near = 0.1
		cam.far = rad * 6.0
		vp.add_child(cam)
		var mat := ShaderMaterial.new()
		mat.shader = sh
		mat.set_shader_parameter("leaf_col", TreeModels.tex("veg_leaf_col"))
		mat.set_shader_parameter("bark_col", TreeModels.tex("veg_bark_col"))
		mat.set_shader_parameter("cy", c.y)
		mat.set_shader_parameter("rad", rad)
		for j in GRID:
			for i in GRID:
				var d := _oct_dec(Vector2(i, j) / (GRID - 1.0) * 2.0 - Vector2.ONE)
				var r := Vector3(0, 1, 0.0001).cross(d).normalized()
				var u := d.cross(r)
				# Zeilen r, u, d: dreht die Blickrichtung d auf +Z (zur Kamera)
				var b := Basis(Vector3(r.x, u.x, d.x), Vector3(r.y, u.y, d.y), Vector3(r.z, u.z, d.z))
				var at := Vector3((i + 0.5 - GRID * 0.5) * 2.0 * rad, (GRID * 0.5 - j - 0.5) * 2.0 * rad, 0)
				var mi := MeshInstance3D.new()
				mi.mesh = mesh
				mi.material_override = mat
				mi.transform = Transform3D(b, at - b * c)
				mi.extra_cull_margin = 100.0
				mi.lod_bias = 100.0
				vp.add_child(mi)
				mi.set_instance_shader_parameter("dir", d)
		for p in 3:
			mat.set_shader_parameter("pass_id", p)
			for f in 3:
				await tree.process_frame
			await RenderingServer.frame_post_draw
			var img := vp.get_texture().get_image()
			img.convert(Image.FORMAT_RGBAH)
			var f := FileAccess.open("%s/%s_%d.f16" % [out, nm, p], FileAccess.WRITE)
			f.store_buffer(img.get_data())
			f.close()
		info[nm] = {"cy": c.y, "rad": rad}
		print(nm, " Mitte ", c.y, " Radius ", rad)
		vp.queue_free()
		await tree.process_frame
	var fi := FileAccess.open(out + "/far.json", FileAccess.WRITE)
	fi.store_string(JSON.stringify({"grid": GRID, "frame": FRAME, "ss": SS, "order": names, "models": info}, "\t"))
	fi.close()
	return "%d Modelle aufgenommen" % info.size()
