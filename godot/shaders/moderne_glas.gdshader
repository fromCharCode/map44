shader_type spatial;
render_mode blend_premul_alpha, depth_draw_never, cull_back, diffuse_burley, specular_schlick_ggx, specular_occlusion_disabled;

// Klare Scheiben der modernen Bauten: Spiegelung in voller Stärke über der Durchsicht in einen gebauten Innenraum
// (tools/blender/moderne/modlib.py, scheibe_klar). Vormultipliziertes Alpha, sonst schwächte die Tönung auch die Spiegelung ab.
//   UV.x ab Scheibenmitte + 64 x Kennung, UV.y ab Unterkante + 64 x Himmelsrichtung, COLOR.g = Breite / 8 m, COLOR.b = Höhe / 12 m
// Die Rauheit setzt moderne.gd für alle Scheiben an einer Stelle (GLAS_RAU).

global uniform float night;
global uniform float lit_frac;
global uniform float wetness;

#include "res://shaders/moderne_spiegel.gdshaderinc"
#include "res://shaders/moderne_himmel.gdshaderinc"

uniform float glas_rau = 0.0;
uniform float toenung = 0.30;                         // was zwei Scheiben mit Beschichtung verschlucken
uniform vec3 druck = vec3(0.0);                        // aufgedrucktes Punktraster: Farbe mal Deckung
uniform float druck_deckt = 0.0;
uniform float spiegel = 0.87;                         // vier spiegelnde Flächen statt zwei: rund 12 % senkrecht
uniform float schief = 0.0035;                        // Neigung der Scheiben gegeneinander (Bogenmaß)

varying flat float v_id;
varying flat float v_seite;
varying flat vec2 v_gr;
varying vec2 v_p;
varying vec3 v_w;
varying vec3 v_n;
varying float v_f0;

void vertex() {
	v_id = floor(UV.x / 64.0 + 0.5);
	v_seite = floor(UV.y / 64.0 + 0.01);
	v_p = UV - vec2(v_id, v_seite) * 64.0;
	v_gr = max(vec2(COLOR.g * 8.0, COLOR.b * 12.0), vec2(0.1));
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 n = normalize(v_n);
	vec3 rd = normalize(v_w - CAMERA_POSITION_WORLD);
	vec3 t = normalize(vec3(n.z, 0.0001, -n.x));
	// Jede Scheibe sitzt etwas anders, dazu wölbt der Luftdruck das Isolierglas: Spiegelbilder springen an den Pfosten und
	// ziehen sich zum Rand hin zusammen. Mit der Entfernung läuft beides aus, sonst hebt Godot die Rauheit an
	vec2 h = vec2(mh21(vec2(v_id, 3.0 + v_gr.x)), mh21(vec2(v_id + 11.0, v_gr.y))) - 0.5;
	vec2 q = vec2(v_p.x / v_gr.x, v_p.y / v_gr.y - 0.5);
	vec2 kipp = h * 2.0 * schief + q * (mh11(v_id * 3.1 + 0.7) - 0.35) * 0.016;
	kipp *= 1.0 - smoothstep(60.0, 220.0, length(v_w - CAMERA_POSITION_WORLD));
	vec3 gn = normalize(n + t * kipp.x + vec3(0.0, kipp.y, 0.0));
	float c = clamp(-dot(rd, gn), 0.0, 1.0);
	float fr = pow(max(1.0 - c, 0.0), 5.0);
	float vorn = 0.16 * spiegel * spiegel;
	float staub = (0.010 + 0.022 * smoothstep(0.30, 0.0, v_p.y)) * (1.0 - 0.7 * wetness);
	ALBEDO = vec3(0.32, 0.34, 0.32) * staub + druck;
	ALPHA = clamp(mix(1.0 - (1.0 - toenung - vorn - staub) * (1.0 - druck_deckt), 1.0, fr), 0.0, 1.0);
	PREMUL_ALPHA_FACTOR = 1.0;
	ROUGHNESS = glas_rau;
	v_f0 = vorn;
	METALLIC = 0.0;
	NORMAL = normalize((VIEW_MATRIX * vec4(gn, 0.0)).xyz);
	vec3 r = reflect(rd, gn);
	vec4 haus = gegenueber(v_w, n, t, r, int(clamp(v_seite, 0.0, 3.0)), 1.0 - night, lit_frac);
	if (himmel > 0.5) {
		SPECULAR = 0.0;
		EMISSION = mix(mhi_himmel(r), haus.rgb, haus.a) * (vorn + (1.0 - vorn) * fr);
	} else {
		SPECULAR = spiegel;
		RADIANCE = haus;
	}
}

void light() {
	DIFFUSE_LIGHT += LIGHT_COLOR * (ATTENUATION * clamp(dot(NORMAL, LIGHT), 0.0, 1.0) / PI);
	SPECULAR_LIGHT += LIGHT_COLOR * (ATTENUATION * SPECULAR_AMOUNT * mhi_glanz(NORMAL, VIEW, LIGHT, v_f0));
}
