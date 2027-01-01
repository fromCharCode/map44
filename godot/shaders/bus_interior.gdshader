shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Fahrgastraum der Busse. Nachts beleuchten ihn zwei Lichtbänder an der Decke. Echte Lichter je Bus wären zu teuer,
// deshalb rechnet der Shader ihre Wirkung aus Lage und Neigung der Fläche und gibt sie als Eigenlicht aus.
#include "res://shaders/car_common.gdshaderinc"

global uniform float night;
uniform vec3 albedo : source_color = vec3(0.4);
uniform sampler2D tex : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float rough = 0.6;
uniform float metal = 0.0;
uniform vec2 strip = vec2(0.68, 2.40);      // Abstand von der Wagenmitte und Höhe der Lichtbänder (m)
uniform float art = 0.0;                    // 1 Verkleidung (UV.x = -40: Rückseite eines Sitzes, tools/fahrgastraum/glaetten.py), 2 Sitzbezug
// 1 = die einfachen Sitze verschwinden, scripts/fahrgaeste.gd hat an ihre Stelle die ausgearbeiteten gesetzt
instance uniform float neue_sitze = 0.0;

varying vec3 mpos;
varying vec3 mnrm;

// Beleuchtungsstärke einer langen Leuchte entlang der Wagenachse
float line_light(vec2 p, vec2 n, vec2 l) {
	vec2 d = l - p;
	float r = max(length(d), 0.12);
	return max(dot(n, d / r) * 0.85 + 0.15, 0.0) / r;
}

void vertex() {
	mpos = VERTEX;
	mnrm = NORMAL;
	if (neue_sitze > 0.5 && (art > 1.5 || (art > 0.5 && UV.x < -30.0))) {
		VERTEX = vec3(0.0, 0.35, 0.0);
	}
}

void fragment() {
	vec3 c = albedo * texture(tex, UV).rgb;
	c *= 0.90 + 0.20 * cc_noise(mpos * vec3(3.0, 5.0, 2.0));
	vec3 n = normalize(mnrm);
	if (!FRONT_FACING) {
		n = -n;
	}
	float dicht = 1.0;
	if (art > 0.5 && art < 1.5) {
		// Kunststoffverkleidung: feine Körnung, Fugen zwischen den Teilen, Schmutz über dem Boden. Sitzlehnen sind dunkler
		float px = length(VERTEX) * 0.0011;
		float fein = 1.0 - smoothstep(0.0010, 0.0035, px);
		if (UV.x < -30.0) {
			c *= 0.34;
		} else {
			// Radkästen, Podeste und die Wand unter den Fenstern sind dunkelgrau und fein gesprenkelt, erst darüber wird es hell. Die Maße
			// stehen in tools/blender/bus_build.py (WH, T, ARCH_IN, Z_SILL)
			float wand = step(1.215, abs(mpos.x));
			float oben = 1.0 - smoothstep(-0.002, 0.002, mpos.y - mix(1.102, 1.085, wand));
			float korn = cc_noise(mpos * 520.0);
			vec3 dunkel = mix(vec3(0.075, 0.078, 0.092), vec3(0.070, 0.062, 0.055), wand);
			dunkel *= 1.0 + (smoothstep(0.62, 0.80, korn) * 0.75 - smoothstep(0.38, 0.20, korn) * 0.4) * fein;
			c = mix(c * (0.86 + 0.14 * (cc_noise(mpos * 380.0) - 0.5) * fein), dunkel * (0.85 + 0.30 * cc_noise(mpos * 5.0)), oben);
			// Kanten: Aluprofil an der Fensterbrüstung, oben auf Radkasten und Podest. Darunter eine dunkle Anschlussfuge
			float flach = step(0.6, abs(n.y));
			float y1 = abs(mpos.y - mix(1.091, 1.078, wand));
			float y2 = abs(mpos.y - 0.691) * mix(1.0, 9.0, wand) + 9.0 * step(mpos.z, 4.6);
			float kante = (1.0 - smoothstep(0.008, 0.009 + px, min(y1, y2))) * (1.0 - flach);
			kante = max(kante, flach * (1.0 - smoothstep(0.014, 0.015 + px, abs(abs(mpos.x) - 0.550))) * step(0.9, mpos.y) * step(mpos.y, 1.2));
			c = mix(c, vec3(0.30, 0.30, 0.31), kante);
			c *= 1.0 - 0.6 * (1.0 - flach) * (1.0 - smoothstep(0.001, 0.003 + px, abs(min(y1, y2) - 0.0105)));
			float s = abs(fract(mpos.z / 1.17) - 0.5) * 1.17;
			c *= 1.0 - 0.70 * (1.0 - smoothstep(0.0015, 0.0035 + px, s)) * min(1.0, 0.003 / max(px, 0.0015));
			c = mix(c, vec3(0.15, 0.135, 0.115), 0.50 * smoothstep(0.62, 0.34, mpos.y));
			dicht = 0.55 + 0.45 * smoothstep(0.30, 0.95, mpos.y);
		}
	}
	float e = line_light(mpos.xy, n.xy, strip) + line_light(mpos.xy, n.xy, vec2(-strip.x, strip.y));
	ALBEDO = c;
	ROUGHNESS = rough;
	METALLIC = metal;
	SPECULAR = 0.4;
	// Dach und Wände halten einen Teil des Himmels ab, das Umgebungslicht weiß davon nichts
	AO = 0.62 * dicht;
	AO_LIGHT_AFFECT = 0.0;
	EMISSION = c * vec3(1.0, 0.95, 0.86) * min(e * 0.19 + 0.05, 0.75) * smoothstep(0.25, 0.8, night);
}
