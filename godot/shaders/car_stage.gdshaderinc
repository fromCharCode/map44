// Gemeinsames der einfachen Stufen für geparkte Autos und fernen Verkehr (car_mid, car_far). Bewusst ohne „instance uniform“:
// Jede Instanz damit belegt 16 Plätze im globalen Puffer, und im MultiMesh gälte der Wert ohnehin für alle Autos zugleich.
// Je Auto: COLOR = Lackfarbe (sRGB), INSTANCE_CUSTOM = (Kennzahl 0..1, Leuchten als Bitmuster, Modellzeile, aufgelöst 0..1).
// Leuchten: 1 Bremse, 2 Blinker links, 4 Blinker rechts, 8 Fahrlicht, 16 Tagfahrlicht, 32 rückwärts.
#include "res://shaders/car_common.gdshaderinc"

global uniform float wetness;
global uniform float night;
// Entfernung zur Kamera in m: beginnt, voll ab, voll bis, endet. Im Übergang wird je Bildpunkt entschieden, beide Stufen
// benutzen dasselbe Muster gegenläufig: Zusammen decken sie jeden Bildpunkt genau einmal.
uniform vec4 reach = vec4(-2.0, -1.0, 100000.0, 200000.0);

varying flat vec3 base;
varying flat float metal_amt;
varying flat float seed;
varying flat float state;
varying flat vec2 vis;

vec3 st_lin(vec3 c) {
	return mix(c / 12.92, pow(max((c + 0.055) / 1.055, vec3(0.0)), vec3(2.4)), step(0.04045, c));
}

// dieselbe Lackfarbe wie in car_paint.gdshader
vec3 st_paint(vec3 srgb) {
	return cc_coated(st_lin(srgb));
}

float st_metallic(vec3 b) {
	float mx = max(b.r, max(b.g, b.b));
	float mn = min(b.r, min(b.g, b.b));
	return 0.77 * (1.0 - smoothstep(0.44, 0.56, mn)) * (1.0 - 0.75 * smoothstep(0.55, 0.85, (mx - mn) / max(mx, 0.01)) * step(b.b, b.r));
}

vec2 st_vis(float d, float gone) {
	float a = clamp((d - reach.x) / max(reach.y - reach.x, 0.01), 0.0, 1.0);
	float b = clamp((reach.w - d) / max(reach.w - reach.z, 0.01), 0.0, 1.0);
	return vec2(1.0 - a, b * (1.0 - gone));
}

float st_dither(vec2 p) {
	return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))) * 0.998 + 0.001;
}

float st_flop(float ndv, float up, float metal) {
	return mix(1.0, mix(0.55, 1.12, ndv) * mix(0.62, 1.18, smoothstep(-0.35, 0.85, up)), metal);
}

// Straßenschmutz wie cc_grime, das feine Rauschen verschwindet mit der Entfernung, sonst flimmert es
float st_grime(vec3 p, vec3 n, float sd, float px) {
	float amount = cc_dirty(sd);
	float f1 = 1.0 - smoothstep(0.05, 0.11, px);
	float f2 = 1.0 - smoothstep(0.012, 0.03, px);
	float rough = f1 > 0.0 ? mix(0.5, cc_noise(p * vec3(5.0, 9.0, 3.2) + sd * 40.0), f1) : 0.5;
	float edge = f1 > 0.0 ? mix(0.5, cc_noise(vec3(p.x * 2.0, 1.0, p.z * 2.6) + sd * 23.0), f1) : 0.5;
	float low = cc_sill(p.y, edge * 0.6 + rough * 0.4, sd);
	float nz = rough * 0.6;
	nz += f2 > 0.0 ? mix(0.5, cc_noise(p * vec3(19.0, 27.0, 15.0) + sd * 17.0), f2) * 0.4 : 0.2;
	float tail = smoothstep(1.7, 2.5, p.z) * (1.0 - smoothstep(0.45, 0.95, p.y)) * 0.45;
	float film = 0.015 + 0.030 * smoothstep(0.2, 1.0, n.y);
	return clamp((low + tail) * (0.35 + 0.95 * nz) + film * nz, 0.0, 1.0) * amount;
}

// Leuchtdichte je Leuchtenart, Mittelwerte von car_lights.gdshader. to_eye: 1 = Blick genau in den Scheinwerfer
vec3 st_lamp(int kind, float x, int s, float to_eye, float face, float dark_out, float time) {
	float on = float((s >> 3) & 1);
	if (kind == 0) {
		return vec3(1.0, 0.95, 0.88) * on * (0.12 + 7.0 * pow(clamp(to_eye, 0.0, 1.0), 14.0));
	} else if (kind == 1) {
		float blink = smoothstep(0.45, 0.55, abs(fract(time * 1.45 + 0.13) * 2.0 - 1.0));
		return vec3(1.0, 0.36, 0.02) * float((s >> (x < 0.0 ? 1 : 2)) & 1) * blink * mix(3.4, 1.8, dark_out) * (0.35 + 0.65 * face);
	} else if (kind == 2) {
		return vec3(1.0, 0.022, 0.008) * on * mix(0.95, 0.42, dark_out) * (0.35 + 0.65 * face) * 0.95;
	} else if (kind == 3) {
		return vec3(1.0, 0.020, 0.008) * (float(s & 1) * mix(3.6, 1.7, dark_out) + on * 0.06) * (0.35 + 0.65 * face) * 0.95;
	} else if (kind == 4) {
		return vec3(0.96, 0.98, 1.0) * max(float((s >> 4) & 1) * mix(1.6, 0.5, dark_out), on * 0.5) * (0.3 + 0.7 * face) * smoothstep(-0.35, 0.35, to_eye);
	} else if (kind == 5) {
		return vec3(1.0, 0.93, 0.82) * float((s >> 5) & 1) * 2.4 * face;
	}
	return vec3(1.0, 0.70, 0.12) * (0.3 + 0.7 * on) * 0.8;
}
