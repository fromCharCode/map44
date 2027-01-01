shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// Fußgänger mit fotografischer Haut und genähter Kleidung (tools/peds/build.py). Farben je Figur wie in ped.gdshader über
// Instanz-Uniforms; die Texturen tragen nur die Abweichung vom Mittel, 0,5 linear bedeutet unverändert.
// UV2.x = Teil (0 Haut, 1 Haar, 2 Oberteil, 3 Hose, 4 Schuhe, 5 Zubehör, 6 Auge, 7 Hemd), UV2.y = eingebackene Verdeckung.
#include "res://shaders/car_common.gdshaderinc"
#include "res://shaders/ped_light.gdshaderinc"

global uniform float wetness;
uniform sampler2D skin_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;     // rgb Haut, Augen, Schuhe; a Brauen
uniform sampler2D cloth_tex : filter_linear_mipmap_anisotropic, repeat_disable;                  // rg Normale, b Verdeckung, a Muster
instance uniform vec3 c_skin = vec3(0.6, 0.34, 0.23);
instance uniform vec3 c_hair = vec3(0.05, 0.04, 0.03);
instance uniform vec3 c_top = vec3(0.1, 0.1, 0.15);
instance uniform vec3 c_bottom = vec3(0.05, 0.05, 0.08);
instance uniform vec3 c_shoes = vec3(0.02, 0.02, 0.02);
instance uniform vec3 c_acc = vec3(0.1, 0.06, 0.04);
instance uniform vec3 c_top2 = vec3(0.7, 0.7, 0.7);
instance uniform vec4 c_look = vec4(1.75, 0.5, 1.0, 1.0);

void vertex() {
	if (innen > 0.0) {
		int part = int(UV2.x + 0.5);
		if (part == 5) {
			VERTEX = vec3(0.0, 0.12, 0.04);                          // Umhängetasche im Sitzen ablegen
		} else if (part == 2) {
			VERTEX.y = max(VERTEX.y, -0.006);                        // Jackensaum liegt auf dem Sitz auf
		}
	}
}

void fragment() {
	int part = int(UV2.x + 0.5);
	float ao = UV2.y;
	float px = length(VERTEX) * 0.0011;                              // Größe eines Bildpunkts in Metern
	float near = 1.0 - smoothstep(0.0012, 0.0045, px);
	// Beide Texturen vor der Verzweigung lesen: Innerhalb fehlen an den Teilgrenzen gültige Ableitungen
	vec4 s = texture(skin_tex, UV);
	vec4 k = texture(cloth_tex, UV);
	vec3 c;
	vec3 nm = vec3(0.5, 0.5, 1.0);
	float rough = 0.9;
	float spec = 0.3;
	float h = 0.0;
	bool cloth = false;
	if (part == 0) {
		c = mix(vec3(dot(c_skin, vec3(0.3, 0.55, 0.15))), c_skin, 0.84) * s.rgb * 2.0;
		c = mix(c, c_hair * 0.7, s.a * 0.85);
		// Poren, Talgglanz auf Stirn und Nase (dort ist die Verdeckung am kleinsten), trockene Hände
		float pore = cc_noise(vec3(UV * 900.0, c_look.y * 9.0));
		rough = 0.46 + 0.12 * cc_noise(vec3(UV * 120.0, 3.0)) + 0.10 * pore * near;
		h = pore * 0.00012 * near;
		spec = 0.42;
	} else if (part == 6) {
		c = s.rgb;
		rough = 0.08;                                                // nasse Hornhaut
		spec = 0.55;
		ao = ao * 0.7 + 0.1;
	} else if (part == 1) {
		c = c_hair * 0.75;                                           // Kopfhaut unter der Frisur, in der Ferne das ganze Haar
		rough = 0.6;
	} else if (part == 4) {
		c = c_shoes * s.rgb * 2.0;
		rough = 0.40 + 0.20 * cc_noise(vec3(UV * 160.0, 1.0));
		spec = 0.45;
	} else if (part == 5) {
		float grain = cc_noise(vec3(UV * 620.0, 5.0));
		c = c_acc * (0.82 + 0.20 * grain * near + 0.18 * cc_noise(vec3(UV * 40.0, 2.0)));
		rough = 0.55 + 0.15 * grain;
		h = grain * 0.00025 * near;
	} else {
		c = part == 2 ? c_top : (part == 3 ? c_bottom : c_top2);
		nm.xy = k.rg;
		ao *= mix(0.35, 1.0, k.b);
		c *= 0.25 + 0.75 * pow(max(k.a * 2.0, 0.0), 1.4);
		// Gewebe: feine Körnung, die mit der Entfernung verschwindet, statt zu flimmern
		float weave = sin(UV.x * 5200.0) * sin(UV.y * 5200.0) * (1.0 - smoothstep(0.0003, 0.0008, px));
		c *= 1.0 + 0.10 * weave + 0.10 * (cc_noise(vec3(UV * 700.0, 7.0)) - 0.5) * near;
		rough = 0.92;
		cloth = true;
	}
	if (part != 6) {
		c = mix(vec3(dot(c, vec3(0.3, 0.55, 0.15))), c, 0.90);       // wie ped.gdshader: im Sonnenlicht nicht bunter als die Stadt
	}
	if (h > 0.0) {
		vec3 dpx = dFdx(VERTEX);
		vec3 dpy = dFdy(VERTEX);
		vec3 r1 = cross(dpy, NORMAL);
		vec3 r2 = cross(NORMAL, dpx);
		float det = dot(dpx, r1);
		vec3 g = sign(det) * (dFdx(h) * r1 + dFdy(h) * r2);
		NORMAL = normalize(abs(det) * NORMAL - g * step(1e-14, abs(det)));
	}
	if (cloth || part == 1) {
		float wt = (1.0 - innen) * wetness * 0.6;
		c *= 1.0 - 0.45 * wt;
		rough = mix(rough, 0.55, wt);
	}
	NORMAL_MAP = nm;
	NORMAL_MAP_DEPTH = 1.0;
	flesh = part == 0 ? 1.0 : (cloth ? 0.5 : 0.25);
	gloss = spec;
	ALBEDO = min(c * 0.92, vec3(0.62));
	ROUGHNESS = rough;
	SPECULAR = spec;
	EMISSION = lampen(ALBEDO, NORMAL, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz, ao);
	AO = mix(0.25, 1.0, ao) * mix(1.0, 0.45, innen);
	AO_LIGHT_AFFECT = 0.20 * (1.0 - innen);
}
