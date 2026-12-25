shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;

// Elbsandstein der Bildhauerarbeiten. Muster im Raum: keine UV im Netz und keine Mauerfugen auf den Figuren.
// Farben wie bridge_stone.gdshader, damit Sockel und Figur zusammenpassen. COLOR.r = Verdeckung.
global uniform float wetness;
global uniform float night;
uniform sampler2D face_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float tile_m = 2.0;
uniform vec3 fresh_col = vec3(0.500, 0.390, 0.260);
uniform vec3 aged_col = vec3(0.300, 0.222, 0.150);
uniform vec3 crust_col = vec3(0.085, 0.074, 0.064);
uniform float age = 0.27;
uniform float sky_fill = 0.17;                                // wie bridge_stone.gdshader: Himmelslicht vor Flächen im Schatten

const vec3 FACE_MEAN = vec3(0.63, 0.352, 0.171);

varying vec3 wpos;
varying vec3 wnorm;

float hash31(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

float rausch(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash31(i), hash31(i + vec3(1.0, 0.0, 0.0)), f.x), mix(hash31(i + vec3(0.0, 1.0, 0.0)), hash31(i + vec3(1.0, 1.0, 0.0)), f.x), f.y),
		mix(mix(hash31(i + vec3(0.0, 0.0, 1.0)), hash31(i + vec3(1.0, 0.0, 1.0)), f.x), mix(hash31(i + vec3(0.0, 1.0, 1.0)), hash31(i + vec3(1.0)), f.x), f.y), f.z);
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 n = normalize(wnorm);
	vec3 g = pow(abs(n), vec3(4.0));
	g /= g.x + g.y + g.z;
	vec3 q = wpos / tile_m;
	vec3 face = (texture(face_albedo, q.zy).rgb * g.x + texture(face_albedo, q.xz).rgb * g.y + texture(face_albedo, q.xy).rgb * g.z) / FACE_MEAN;
	float rau = texture(face_rough, q.zy).r * g.x + texture(face_rough, q.xz).r * g.y + texture(face_rough, q.xy).r * g.z;
	float korn = dot(face, vec3(0.3, 0.45, 0.25));
	float px = max(length(dFdx(wpos)), length(dFdy(wpos)));
	float ao = COLOR.r;
	float fleck = rausch(wpos * 0.9 + 5.0) * 0.6 + rausch(wpos * 2.6 + 17.0) * 0.4;
	float fein = mix(0.5, rausch(wpos * 11.0 + 3.0), clamp(0.05 / px, 0.0, 1.0));
	float oben = smoothstep(0.25, 0.85, n.y);
	float wand = 1.0 - smoothstep(0.35, 0.85, abs(n.y));
	float lauf = rausch(vec3(wpos.x * 9.0, wpos.y * 0.7, wpos.z * 9.0));
	// Regen wäscht vorstehende Flächen hell, in Mulden und Untersichten bleibt schwarze Kruste
	float mulde = smoothstep(0.80, 0.30, ao + (fein - 0.5) * 0.20);
	float p = age + (fleck - 0.5) * 0.55 + (fein - 0.5) * 0.18 + (1.0 - korn) * 0.30;
	p += mulde * 0.34 + smoothstep(-0.2, -0.8, n.y) * 0.22;
	p += (smoothstep(0.58, 0.90, lauf) * 0.26 - smoothstep(0.42, 0.10, lauf) * 0.16) * wand;
	p += oben * (0.10 + 0.22 * fleck);
	p = clamp(p, 0.0, 0.95);
	vec3 col = p < 0.5 ? mix(fresh_col, aged_col, p * 2.0) : mix(aged_col, crust_col, p * 2.0 - 1.0);
	col *= mix(0.78, 1.22, clamp(korn * 0.5, 0.0, 1.0));
	// Flechten und Moos nur auf waagerechten Flächen, fleckig
	float moos = smoothstep(0.58, 0.80, fein * 0.45 + fleck * 0.65) * oben * smoothstep(0.95, 0.55, ao);
	col = mix(col, vec3(0.105, 0.115, 0.050), moos * 0.55);
	float nass = wetness * mix(0.45, 1.0, oben);
	ALBEDO = col * mix(1.0, 0.62, nass);
	ROUGHNESS = clamp(mix(0.80 + 0.18 * rau, 0.42, nass * 0.8), 0.2, 1.0);
	SPECULAR = 0.4;
	AO = ao;
	AO_LIGHT_AFFECT = 0.15;
	EMISSION = ALBEDO * vec3(0.97, 0.98, 1.0) * sky_fill * (0.35 + 0.65 * wand) * (1.0 - night) * (1.0 - 0.55 * wetness) * ao;
}
