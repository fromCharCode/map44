shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx, specular_occlusion_disabled;

// Gitterroste und Drahtgeflechte als einzelne Fläche. Die Tragstäbe stehen hochkant: Von vorn sieht man hindurch, schräg schließt
// sich die Wand. Jeder Bildpunkt rechnet, welchen Anteil Stäbe samt ihrer Tiefe bedecken, deshalb flimmert auch von weitem nichts.
//   UV in Metern, Stäbe bei Vielfachen von teilung

global uniform float wetness;

#include "res://shaders/moderne_spiegel.gdshaderinc"

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 farbe = vec3(0.15);                      // linear
uniform float rau = 0.55;
uniform float metall = 0.35;
uniform float teilung = 0.069;                        // Abstand, Dicke und Tiefe der Tragstäbe
uniform float dick = 0.022;
uniform float tief = 0.040;
uniform float quer = 0.100;                           // Querstäbe
uniform float quer_d = 0.006;
uniform float quer_t = 0.010;
uniform vec4 feld = vec4(0.608, 2.383, 11.27, 1.265); // Lage und Größe der einzelnen Roste, Größe 0: ein Stück

varying vec3 v_w;
varying vec3 v_n;

void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 n = normalize(v_n);
	vec3 rd = normalize(v_w - CAMERA_POSITION_WORLD);
	vec3 t = normalize(vec3(n.z, 0.0001, -n.x));
	float c = max(abs(dot(rd, n)), 0.015);
	vec3 vorn = dot(rd, n) > 0.0 ? -n : n;
	vec2 versatz = vec2(dot(rd, t), rd.y) / c;          // so weit wandert der Blick je Meter Tiefe zur Seite und nach oben
	vec2 f = fwidth(UV);

	float stirn = gitter(UV.x, f.x, teilung, dick);
	float stab = max(stirn, gitter(UV.x + 0.5 * tief * versatz.x, f.x, teilung, min(dick + tief * abs(versatz.x), teilung)));
	float q_stirn = gitter(UV.y, f.y, quer, quer_d);
	float q = max(q_stirn, gitter(UV.y + 0.5 * quer_t * versatz.y, f.y, quer, min(quer_d + quer_t * abs(versatz.y), quer)));
	float deckt = 1.0 - (1.0 - stab) * (1.0 - q);

	// Flanken der Stäbe zeigen zur Seite, die Stirn nach vorn
	float flanke = clamp((stab - stirn) / max(deckt, 0.001), 0.0, 1.0);
	vec3 seite = -t * sign(versatz.x);

	vec3 col = farbe;
	if (feld.y > 0.0) {
		vec2 z = floor((UV - feld.xz) / feld.yw);
		col *= 0.86 + 0.28 * mh21(z + 3.0);
		// verwitterte Verzinkung: Wolken und Laufspuren unter jedem Stoß
		float unten = 1.0 - fract((UV.y - feld.z) / feld.w);
		col *= 0.78 + 0.44 * texture(noise_tex, UV * vec2(0.11, 0.06)).r;
		col *= 1.0 - 0.28 * smoothstep(0.50, 0.78, texture(noise_tex, UV * vec2(0.63, 0.05) + 0.3).r) * (1.0 - 0.6 * unten);
	}
	ALBEDO = col * mix(1.0, 0.75, flanke) * mix(1.0, 0.75, wetness);
	ALPHA = deckt;
	ROUGHNESS = rau * mix(1.0, 0.65, wetness);
	METALLIC = metall;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(mix(vorn, seite, flanke * 0.85) + vec3(0.0, 0.001, 0.0)), 0.0)).xyz);
}
