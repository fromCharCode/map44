shader_type spatial;
// Zierrasen angelegter Höfe (rasenfelder.json, tools/rasenfelder.py): eine Fläche je Hof, im Shader auf die Felder
// zugeschnitten. Die Halme davor setzt grass.gdshader; beide benutzen dieselbe Farbe, damit der Übergang nicht auffällt.
render_mode cull_back;

global uniform float wetness;
uniform sampler2DArray albedo_arr : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rh_arr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D feld_tex : filter_linear, repeat_disable;

varying vec3 v_w;

void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	if (texture(feld_tex, UV).r < 0.5) {
		discard;
	}
	float d = distance(v_w, CAMERA_POSITION_WORLD);
	float n4 = texture(noise_tex, v_w.xz * 0.23 + 0.71).r;
	float n21 = texture(noise_tex, v_w.xz * 0.047 + 0.3).r;
	vec3 at = vec3(v_w.xz / 2.0, 6.0);
	vec3 a = texture(albedo_arr, at).rgb;
	float h = texture(rh_arr, at).g;
	// Kachelung in der Ferne: Mittelwert statt Zeichnung
	a = mix(a, textureLod(albedo_arr, vec3(0.5, 0.5, 6.0), 12.0).rgb, smoothstep(10.0, 45.0, d));
	a *= mix(mix(0.42, 1.34, smoothstep(0.15, 0.85, h)), 0.92, smoothstep(8.0, 35.0, d));
	a *= mix(0.84, 1.0, n4) * mix(0.90, 1.02, n21);
	// Blau zu Grün lag im Spiel bei 0,18, auf zwei Fotos des Zwingerhofs bei 0,25 bis 0,30, Rot zu Grün dort bei 0,76 bis 1,05. Gleicher
	// Faktor wie in grass.gdshader
	ALBEDO = a * vec3(1.04, 0.96, 1.29) * mix(1.0, 0.75, wetness);
	ROUGHNESS = mix(0.95, 0.6, wetness);
	SPECULAR = 0.2;
}
