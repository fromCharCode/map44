shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;

// Bildfeld aus Betonplatten mit farbigem Splitt (Westseite des Kulturpalasts). UV läuft einmal über das ganze Feld, die Fugen sind
// Geometrie. Nachts liegt das gebackene Licht der Dachuntersicht darauf (COLOR.a), wie bei landmark_stone.gdshader.
global uniform float wetness;

uniform sampler2D bild : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D korn_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 groesse = vec2(30.0, 10.4);
uniform float flut = 0.0;
uniform vec3 flut_farbe : source_color = vec3(1.0, 0.86, 0.68);
uniform float flut_kraft = 0.013;

varying vec3 v_n;
varying vec3 v_w;

void vertex() {
	v_n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 n = normalize(v_n);
	vec3 t = normalize(vec3(n.z, 0.0001, -n.x));
	vec3 col = texture(bild, vec2(UV.x, 1.0 - UV.y)).rgb;
	vec2 k = texture(korn_tex, UV * groesse * 1.3).xy * 2.0 - 1.0;
	float nah = 1.0 - smoothstep(15.0, 60.0, length(v_w - CAMERA_POSITION_WORLD));
	vec3 wn = normalize(n + (t * k.x + vec3(0.0, k.y, 0.0)) * 0.6 * nah);
	NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);
	ALBEDO = col * mix(1.0, 0.72, wetness);
	ROUGHNESS = mix(0.82, 0.5, wetness);
	SPECULAR = 0.35;
	AO = mix(1.0, COLOR.r, 0.65);
	float e = min(-log(1.0 - 0.985 * COLOR.a * COLOR.a) / 1.6, 1.3);
	EMISSION = col * flut_farbe * (e * flut * flut_kraft * 14.0);
}
