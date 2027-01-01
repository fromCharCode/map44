shader_type spatial;
render_mode blend_mix, cull_disabled, depth_draw_never, ambient_light_disabled, shadows_disabled;
// Durchsichtiges in und an den Sporthallen: Plexiglas, Schutznetze, Tornetze. COLOR.a Bauart/31, UV in Metern, UV2.x Lampenlicht (0 = draußen)
//   0 Glas, 1 Schutznetz 4,5 cm, 2 Tornetz 4 cm
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform float raum = 0.5;
global uniform float night;

void fragment() {
	int art = int(COLOR.a * 31.0 + 0.5);
	vec3 c = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2));
	bool innen = UV2.x > 0.01;
	float hell = innen ? UV2.x * raum : 0.35 * (1.0 - night);
	ALBEDO = vec3(0.0);
	SPECULAR = 0.0;
	ROUGHNESS = 1.0;
	if (art == 0) {
		float n = abs(dot(normalize(NORMAL), normalize(VIEW)));
		float fres = 0.05 + 0.95 * pow(clamp(1.0 - n, 0.0, 1.0), 5.0);
		float schlieren = texture(noise_tex, UV * vec2(0.6, 0.15)).r;
		EMISSION = vec3(0.80, 0.90, 0.95) * hell * (0.12 + 0.16 * schlieren);
		ALPHA = clamp(0.05 + 0.10 * schlieren * float(innen) + fres * 0.45, 0.0, 0.7);
	} else {
		float m = art == 1 ? 0.045 : 0.04;
		float d = art == 1 ? 0.0022 : 0.003;
		vec2 fw = max(fwidth(UV), vec2(1e-5));
		vec2 e = (0.5 - abs(fract(UV / m) - 0.5)) * m;
		vec2 nahe = clamp((d - e) / fw + 0.5, 0.0, 1.0) * min(vec2(1.0), 2.0 * d / fw);
		float dichte = 1.0 - (1.0 - 2.0 * d / m) * (1.0 - 2.0 * d / m);
		float faden = max(nahe.x, nahe.y);
		EMISSION = c * hell * (art == 1 ? 0.22 : 0.55);
		// Sind die Maschen feiner als ein Bildpunkt, verschwindet das dünne Schutznetz fast: Gemittelt stünde eine graue Scheibe in der Halle,
		// gegen das Gegenlicht der Strahler sieht man dort nur noch die Randseile
		ALPHA = mix(faden, dichte * (art == 1 ? 0.2 : 1.0), smoothstep(0.35, 0.9, max(fw.x, fw.y) / m));
	}
}
