shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back, specular_occlusion_disabled;

// Fernstufe des World Trade Centers: ein Werkstoff für das ganze Bauteil, damit jedes Teil mit einem Zeichenaufruf auskommt.
// COLOR.rgb = Farbe (linear), COLOR.a: 0,5 bis 1 feste Fläche, 1 ohne und 0,5 mit vollem Kunstlicht bei Nacht; unter 0,5 Glas,
// dann ist COLOR.a * 2 der Zufallswert der Scheibe, COLOR.r die Spiegelung, COLOR.g > 0,5 ein Laden, COLOR.b das Rollo

global uniform float night;
global uniform float lit_frac;
global uniform float wetness;

#include "res://shaders/moderne_himmel.gdshaderinc"

varying vec3 v_w;

float h11(float p) {
	p = fract(p * 0.1031);
	p *= p + 33.33;
	p *= p + p;
	return fract(p);
}

void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	if (COLOR.a > 0.497) {
		float l = clamp((1.0 - COLOR.a) * 2.0, 0.0, 1.0);
		ALBEDO = COLOR.rgb * mix(1.0, 0.72, wetness * step(0.5, n.y));
		ROUGHNESS = mix(0.82, 0.35, wetness * step(0.5, n.y));
		EMISSION = COLOR.rgb * vec3(1.0, 0.80, 0.56) * (l * l * 0.6 * night);
		SPECULAR = 0.4;
	} else {
		vec3 rd = normalize(v_w - CAMERA_POSITION_WORLD);
		float cz = clamp(-dot(rd, n), 0.0, 1.0);
		float fr = COLOR.r + (1.0 - COLOR.r) * pow(1.0 - cz, 5.0);
		vec3 r = reflect(rd, n);
		float tag = 1.0 - night;
		float h = COLOR.a * 2.0;
		vec3 bild = vec3(0.0);
		if (himmel > 0.5) {
			float haus = 1.0 - smoothstep(0.17, 0.27, r.y);
			bild = mix(mhi_himmel(r), vec3(0.12, 0.115, 0.10) * tag + vec3(0.008, 0.006, 0.004) * night, haus);
		}
		float laden = step(0.5, COLOR.g);
		float an = mix(step(h11(h * 57.0 + 1.3), lit_frac * 0.42), smoothstep(0.02, 0.10, lit_frac) * mix(0.16, 0.6, step(0.38, h11(h * 71.0 + 2.1))), laden);
		vec3 lampe = mix(vec3(1.0, 0.88, 0.70), vec3(0.93, 0.97, 1.0), h11(h * 91.0 + 3.0));
		EMISSION = bild * fr + (vec3(0.030) * tag + lampe * an * night * 0.24) * (1.0 - fr);
		ALBEDO = vec3(0.36) * COLOR.b * (1.0 - fr) + vec3(0.010);
		ROUGHNESS = 0.12;
		SPECULAR = himmel > 0.5 ? 0.0 : 0.6;
	}
}
