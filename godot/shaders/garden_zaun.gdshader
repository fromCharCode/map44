shader_type spatial;
// Lattenzaun und Maschendraht der Kleingärten: Flächen mit ausgeschnittenen Löchern, von beiden Seiten sichtbar. COLOR = Anstrich, UV in Metern,
// UV2.x = Bauteil (6 Latten, 8 Geflecht), UV2.y = Höhe des Zauns. Getrennt von garden.gdshader, siehe dort.
render_mode cull_disabled;

global uniform float wetness;
uniform sampler2D noise_tex : filter_linear_mipmap_anisotropic, repeat_enable;

varying flat float kind;

float h1(float x) { return fract(sin(x * 127.1) * 43758.5453); }

void vertex() {
	kind = floor(UV2.x + 0.5);
}

void fragment() {
	vec2 p = UV;
	float fw = max(fwidth(p.x), fwidth(p.y));
	vec3 c = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2));
	float rough = 0.85;
	if (kind == 6.0) {
		// senkrechte Latten 9 cm mit 5 cm Lücke, oben gerundet; die Querriegel liegen dahinter
		float x = p.x / 0.14;
		float f = fract(x);
		float id = floor(x);
		float top = UV2.y - 0.05 - 0.05 * h1(id) - pow(abs(f / 0.64 - 0.5) * 2.0, 3.0) * 0.04;
		bool lath = f < 0.64 && p.y < top;
		bool rail = (abs(p.y - 0.25) < 0.035 || abs(p.y - UV2.y * 0.74) < 0.035);
		if (!lath && !rail) {
			discard;
		}
		float grain = texture(noise_tex, vec2(p.x * 9.0, p.y * 0.35 + h1(id))).r;
		c *= (0.7 + 0.5 * h1(id * 3.0)) * (0.7 + 0.6 * grain);
		c = mix(c, vec3(0.17, 0.155, 0.135) * (0.6 + 0.8 * grain), 0.55 * COLOR.a);
		c *= lath ? 1.0 : 0.6;
		c *= mix(0.6, 1.0, smoothstep(0.0, 0.3, p.y));
	} else {
		// Drahtgeflecht 5 cm, 3 mm stark; in der Ferne deckt es nur noch anteilig (Punktmuster, TAA glättet)
		vec2 q = vec2(p.x + p.y, p.x - p.y) / 0.0707;
		vec2 g = abs(fract(q) - 0.5);
		float w = fw / 0.0707;
		float wire = clamp((0.5 + 0.03 + w * 0.5 - max(1.0 - max(g.x, g.y), 0.5)) / max(w, 0.02), 0.0, 1.0) * clamp(0.10 / max(w, 0.10), 0.12, 1.0);
		float post = step(abs(fract(p.x / 2.5) - 0.5), 0.012) + step(UV2.y - 0.03, p.y);
		float n = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))) + fract(TIME * 41.7));
		if (max(wire, post) <= n) {
			discard;
		}
		rough = 0.5;
	}
	ALBEDO = c * mix(1.0, 0.62, wetness);
	ROUGHNESS = mix(rough, rough * 0.45, wetness);
}
