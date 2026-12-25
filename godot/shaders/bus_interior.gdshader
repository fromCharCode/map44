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
}

void fragment() {
	vec3 c = albedo * texture(tex, UV).rgb;
	c *= 0.90 + 0.20 * cc_noise(mpos * vec3(3.0, 5.0, 2.0));
	vec3 n = normalize(mnrm);
	if (!FRONT_FACING) {
		n = -n;
	}
	float e = line_light(mpos.xy, n.xy, strip) + line_light(mpos.xy, n.xy, vec2(-strip.x, strip.y));
	ALBEDO = c;
	ROUGHNESS = rough;
	METALLIC = metal;
	SPECULAR = 0.4;
	EMISSION = c * vec3(1.0, 0.95, 0.86) * min(e * 0.19 + 0.05, 0.75) * smoothstep(0.25, 0.8, night);
}
