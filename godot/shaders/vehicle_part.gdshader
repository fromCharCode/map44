shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
// Einfarbige Teile von Bussen und Bahnen (Kunststoff, Stahl, Faltenbalg, Dachaufbauten): Farbe und Rauheit wie im
// Modell, dazu Betriebsschmutz von unten, Staub auf waagerechten Flächen, Bremsstaub am Drehgestell und Nässe.
#include "res://shaders/car_common.gdshaderinc"
#include "res://shaders/car_sky.gdshaderinc"

global uniform float wetness;
uniform vec3 albedo : source_color = vec3(0.1);
uniform float rough = 0.5;
uniform float metal = 0.0;
uniform float dirty = 1.0;
uniform float rust = 0.0;                   // 1: Bremsstaub und Rost (Drehgestelle)
uniform float grain = 0.0;                  // 1: genarbter Kunststoff
uniform float rim = 0.0;                    // 1: Felge, Umgebung aus car_rim()

varying vec3 mpos;
varying vec3 mnrm;

void vertex() {
	mpos = VERTEX;
	mnrm = NORMAL;
}

void fragment() {
	float px = length(VERTEX) * 0.0011;
	vec3 mn = normalize(mnrm);
	float g = cc_grime(mpos, mn, 0.61) * dirty;
	g = max(g, dirty * 0.45 * smoothstep(0.55, 1.0, mn.y) * (0.5 + 0.8 * cc_noise(mpos * vec3(3.0, 1.0, 1.3))));
	vec3 col = albedo * (0.88 + 0.24 * cc_noise(mpos * vec3(2.0, 5.0, 2.0)));
	float r = rough;
	float m = metal;
	if (rust > 0.5) {
		float k = cc_noise(mpos * 11.0) * 0.6 + cc_noise(mpos * 37.0) * 0.4;
		// öliger Bremsstaub, Rostfarbe nur in Flecken: flächig aufgetragen sahen Drehgestelle in der Sonne wie Holz aus
		col = mix(col * 0.75, vec3(0.040, 0.030, 0.024), 0.45 + 0.3 * k);
		col = mix(col, vec3(0.105, 0.052, 0.028), smoothstep(0.62, 0.80, k) * 0.55);
		m *= 0.4;
		r = mix(0.6, 0.9, k);
	}
	if (grain > 0.5) {
		r += (cc_noise(mpos * 380.0) - 0.5) * 0.2 * (1.0 - smoothstep(0.0008, 0.0025, px));
	}
	g = clamp(g, 0.0, 1.0) * (1.0 - 0.4 * wetness);
	col = mix(col, vec3(0.105, 0.090, 0.076) * mix(1.0, 0.5, wetness), g * 0.75);
	r = mix(r, 0.85, g * 0.8);
	m *= 1.0 - g * 0.8;
	// Raue Teile wie Reifen und Faltenbalg saugen Wasser auf und werden dunkel, glatte bekommen einen glänzenden Film
	float soak = smoothstep(0.6, 0.8, rough) * (1.0 - metal) * wetness;
	col *= 1.0 - 0.45 * soak;
	r = mix(mix(r, min(r, 0.22), wetness * 0.7), mix(r, 0.62, 0.6), soak);
	if (rim > 0.5) {
		// die Modelle tragen keine Verdeckung: im Mittel sieht eine Felge gut die Hälfte ihrer Umgebung
		vec4 low = car_rim((INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz, col, m, r, clamp(dot(NORMAL, VIEW), 0.0, 1.0));
		EMISSION = low.rgb * 0.6;
		AO = 1.0 - low.a;
		AO_LIGHT_AFFECT = 0.0;
	}
	ALBEDO = col;
	ROUGHNESS = clamp(r, 0.03, 1.0);
	METALLIC = m;
	SPECULAR = mix(0.5, 0.26, soak);
}
