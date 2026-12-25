shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Innenraum in der Fahrerperspektive: Leder, genarbter Kunststoff, Stoff, Filz, Klavierlack und gebürstetes Metall.
// UV2.x = Lichteinfall durch die Fenster, eingebacken von tools/blender/cars_cockpit.py. Ohne ihn wäre der Fußraum so
// hell wie die Oberseite des Armaturenbretts, weil das Umgebungslicht das Dach nicht kennt.
#include "res://shaders/car_common.gdshaderinc"

uniform vec3 color : source_color = vec3(0.1);
uniform float rough = 0.6;
uniform float metal = 0.0;
uniform sampler2D grain : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float tile = 0.05;         // Kantenlänge der Narbung in Metern
uniform float depth = 0.4;
uniform int look = 0;              // 0 Kunststoff, 1 Leder, 2 Stoff, 3 Filz und Teppich, 4 Hochglanz, 5 Metall gebürstet, 6 Lenkradleder
uniform bool baked = true;

varying vec3 p;
varying vec3 n0;

void vertex() {
	p = VERTEX;
	n0 = NORMAL;
}

void fragment() {
	vec3 n = normalize(n0);
	vec3 w = pow(abs(n), vec3(6.0));
	w /= w.x + w.y + w.z;
	vec3 c = color;
	float r = rough;
	vec3 bump = vec3(0.0);
	float px = length(VERTEX) * 0.0011;
	float up = smoothstep(0.35, 0.95, n.y);
	if (look != 4 && look != 5) {
		vec2 a = texture(grain, p.zy / tile).xy * 2.0 - 1.0;
		vec2 b = texture(grain, p.xz / tile).xy * 2.0 - 1.0;
		vec2 d = texture(grain, p.xy / tile).xy * 2.0 - 1.0;
		bump = vec3(0.0, a.y, a.x) * w.x + vec3(b.x, 0.0, b.y) * w.y + vec3(d.x, d.y, 0.0) * w.z;
		// Vertiefungen der Narbe streuen stärker
		r = clamp(r + dot(bump, bump) * 0.25, 0.05, 1.0);
	}
	float wear = cc_noise(p * 9.0) * 0.6 + cc_noise(p * 31.0) * 0.4;
	if (look == 1 || look == 6) {
		// Gehwege im Leder: glänzender, wo Haut und Kleidung reiben
		r -= 0.10 * smoothstep(0.45, 0.75, wear);
		c *= 0.90 + 0.20 * wear;
	} else if (look == 2) {
		float rib = sin(p.x * 700.0);
		float vis = 1.0 - smoothstep(0.0012, 0.0035, px);
		c *= 1.0 + 0.16 * rib * vis;
		c *= 0.90 + 0.20 * wear;
	} else if (look == 3) {
		c *= 0.92 + 0.16 * mix(0.5, cc_noise(p * 900.0), 1.0 - smoothstep(0.0005, 0.0014, px));
		c *= 0.88 + 0.24 * wear;
	} else if (look == 4) {
		// Klavierlack zeigt Staub und Fingerabdrücke zuerst im Glanz
		float smear = smoothstep(0.52, 0.80, cc_noise(p * 24.0) * 0.55 + cc_noise(p * 70.0) * 0.45);
		r = mix(r, 0.34, smear * 0.55);
	} else if (look == 5) {
		float s = cc_noise(vec3(p.x * 40.0, p.y * 2600.0, p.z * 2600.0));
		float vis = 1.0 - smoothstep(0.0006, 0.0020, px);
		r += (s - 0.5) * 0.18 * vis;
		c *= 0.94 + 0.12 * s * vis;
	}
	if (look == 6) {
		// Naht am Innenring des Lenkrads: heller Faden, alle 6 mm ein Stich (Kranzmitte liegt 35 mm über dem Drehpunkt)
		float rad = length(p.xz);
		float ang = atan(p.z, p.x);
		float inner = smoothstep(0.0, 1.0, -dot(n.xz, p.xz / max(rad, 1e-4)));
		float st = abs(fract(ang * rad / 0.0062 + (p.y - 0.035) * 90.0) - 0.5) * 2.0;
		float line = (1.0 - smoothstep(0.0022, 0.0034, abs(p.y - 0.035))) * step(0.86, inner) * step(0.12, rad);
		c = mix(c, c * 0.35, line * 0.8);
		c = mix(c, vec3(0.16, 0.155, 0.15), line * (1.0 - smoothstep(0.35, 0.60, st)));
	}
	// Staub auf allem, was nach oben zeigt, im Gegenlicht der Scheibe gut zu sehen
	float dust = up * smoothstep(0.35, 0.85, cc_noise(p * 14.0) * 0.5 + cc_noise(p * 95.0) * 0.5);
	c = mix(c, vec3(0.20, 0.19, 0.175), dust * (look == 3 ? 0.10 : 0.07));
	r = mix(r, 0.85, dust * 0.35);
	vec3 m = normalize(n - bump * depth);
	NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(m, 0.0)).xyz);
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
	ALBEDO = c;
	ROUGHNESS = clamp(r, 0.05, 1.0);
	METALLIC = metal;
	SPECULAR = look == 3 || look == 2 ? 0.25 : 0.45;
	AO = baked ? UV2.x : 1.0;
	AO_LIGHT_AFFECT = 0.0;
}
