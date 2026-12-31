shader_type spatial;

// Gesimse, Sockel und plastische Bauteile: dieselben Oberflächen wie die Wand (Texturfeld), dreiseitig in Weltkoordinaten
// aufgetragen. Farbe und Oberfläche kommen je Bauteil über die Vertex- bzw. Instanzfarbe: Alpha * 8 = Oberfläche + 0,5,
// bei nachts angestrahlten Bauten + 0,85.

global uniform float wetness;
global uniform float night;
global uniform float lit_frac;

uniform sampler2DArray wall_alb : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray wall_nrh : filter_linear_mipmap_anisotropic, repeat_enable;

const float TILE[8] = float[8](2.0, 4.0, 3.0, 3.0, 1.4, 2.71, 2.0, 2.12);

varying vec3 wp;
varying vec3 wn;
varying vec4 tone;            // Farbe linear, Alpha wie oben. Nicht flat: im Tunnel der Durchfahrten verläuft die Helligkeit zwischen den Ecken
varying vec3 l_u;

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// Bauteile sind ungleichmäßig skaliert: Normale mit der inversen Transponierten drehen
	wn = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	vec3 c = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2));
	tone = vec4(c * min(1.0, 0.58 / max(dot(c, vec3(0.2126, 0.7152, 0.0722)), 0.001)), COLOR.a);
}

void fragment() {
	int layer = clamp(int(tone.a * 8.0), 0, 7);
	float s = 1.0 / TILE[layer];
	vec3 n = normalize(wn);
	vec3 an = abs(n);
	// Hauptrichtung genügt: Bauteile sind kantig, weiche Übergänge brächten nur drei statt einem Zugriff
	vec2 uv;
	vec3 tx;
	vec3 ty;
	if (an.y > an.x && an.y > an.z) {
		uv = wp.xz * s;
		tx = vec3(1.0, 0.0, 0.0);
		ty = vec3(0.0, 0.0, 1.0);
	} else {
		vec3 h = normalize(vec3(-n.z, 0.0, n.x) + vec3(1e-5, 0.0, 0.0));
		uv = vec2(dot(wp, h), wp.y) * s;
		tx = h;
		ty = vec3(0.0, 1.0, 0.0);
	}
	vec3 alb = texture(wall_alb, vec3(uv, float(layer))).rgb * 2.5;
	vec3 nrh = texture(wall_nrh, vec3(uv, float(layer))).rgb;
	float grain = 0.40;
	if (layer == 7) {
		alb = mix(vec3(1.0), mix(vec3(dot(alb, vec3(0.30, 0.59, 0.11))), alb, 0.6), 0.50);      // wie die Wand: feinkörniger Sandstein
		grain = 0.30;
	}
	vec3 tint = tone.rgb;
	float var = textureLod(wall_alb, vec3(wp.xz * 0.11 + wp.y * 0.07, 1.0), 3.0).g * 2.5;     // großräumige Unterschiede
	vec3 c = tint * alb * mix(0.78, 1.12, clamp(var - 0.4, 0.0, 1.0));
	// Staub und Ruß liegen auf den Oberseiten, Unterseiten sind vor Regen geschützt und bleiben dunkel
	float top = smoothstep(0.35, 0.9, n.y);
	float under = smoothstep(-0.3, -0.9, n.y);
	c = mix(c, c * vec3(0.42, 0.42, 0.40), top * 0.75);
	c *= 1.0 - 0.10 * under;
	// Anstrahlung von unten, passend zur Wand (facade.gdshader)
	float flood = step(0.68, fract(tone.a * 8.0)) * night * smoothstep(0.02, 0.12, lit_frac);
	EMISSION = c * vec3(1.0, 0.76, 0.46) * 0.024 * flood * (1.0 + 0.6 * under - 0.6 * top);
	float wet = wetness * mix(0.35, 1.0, top);
	ALBEDO = c * (1.0 - 0.35 * wet);
	ROUGHNESS = mix(clamp(nrh.z, 0.5, 1.0), 0.30, wet * 0.6);
	SPECULAR = 0.35;
	AO = 1.0 - 0.15 * under;
	AO_LIGHT_AFFECT = 0.2;
	vec2 nm = nrh.xy * 2.0 - 1.0;
	NORMAL = normalize((VIEW_MATRIX * vec4(n + tx * nm.x * grain + ty * nm.y * grain, 0.0)).xyz);
	l_u = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
}

float pow5(float x) {
	float x2 = x * x;
	return x2 * x2 * x;
}

void light() {
	// Diffus nach Burley, Glanz nach GGX wie die Wand; dazu Rückstrahlung vom besonnten Boden, sonst stehen Unterseiten
	// von Gesimsen und Fensterbänken als schwarze Striche in der Fassade
	float nl = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	if (LIGHT_IS_DIRECTIONAL) {
		float up = dot(NORMAL, l_u);
		DIFFUSE_LIGHT += LIGHT_COLOR * vec3(1.0, 0.95, 0.86) * (0.16 * (0.5 - 0.5 * up) * max(dot(LIGHT, l_u), 0.0) / PI);
	}
	if (nl * ATTENUATION > 1e-5) {                      // im Schatten ist nichts zu rechnen
		vec3 H = normalize(LIGHT + VIEW);
		float nv = clamp(dot(NORMAL, VIEW), 0.0, 1.0) + 1e-4;
		float lh = clamp(dot(LIGHT, H), 0.0, 1.0);
		float nh = clamp(dot(NORMAL, H), 0.0, 1.0);
		float f90 = 2.0 * lh * lh * ROUGHNESS - 0.5;
		float fd = (1.0 + f90 * pow5(1.0 - nv)) * (1.0 + f90 * pow5(1.0 - nl));
		DIFFUSE_LIGHT += LIGHT_COLOR * (ATTENUATION * nl * fd / PI);
		float a = ROUGHNESS * ROUGHNESS;
		float k = nh * a;
		k = a / max(1.0 - nh * nh + k * k, 1e-6);
		float D = k * k / PI;
		float G = 0.5 / max(mix(2.0 * nl * nv, nl + nv, a), 1e-4);
		float F = 0.02 + 0.98 * pow5(1.0 - lh);
		SPECULAR_LIGHT += LIGHT_COLOR * (min(D * G * F, 64.0) * nl * ATTENUATION * SPECULAR_AMOUNT);
	}
}
