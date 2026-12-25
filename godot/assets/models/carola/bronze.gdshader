shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;

// Gegossene Bronze der Figurengruppen und Tafeln. Muster im Raum, das Netz braucht keine UV.
// COLOR.r = Verdeckung: Sie steuert zusammen mit der Neigung, wo Grünspan, dunkler Sulfid und blankes Metall sitzen.
global uniform float wetness;
global uniform float night;
uniform vec3 metall : source_color = vec3(0.400, 0.300, 0.200);      // Oxidhaut, matt wie Stein und nur an Graten metallisch
uniform vec3 patina : source_color = vec3(0.420, 0.530, 0.455);
uniform vec3 dunkel : source_color = vec3(0.150, 0.130, 0.105);
uniform float alter = 0.62;
uniform float sky_fill = 0.20;             // wie bridge_stone.gdshader: Himmelslicht vor Flächen im Schatten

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
	vec4 w = MODEL_MATRIX * vec4(VERTEX, 1.0);
	wpos = w.xyz;
	wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 n = normalize(wnorm);
	float px = max(length(dFdx(wpos)), length(dFdy(wpos)));
	float ao = COLOR.r;
	float g1 = rausch(wpos * 1.7 + 3.0);
	float g2 = rausch(wpos * 7.0 + 11.0);
	float g3 = mix(0.5, rausch(wpos * 42.0), clamp(0.012 / px, 0.0, 1.0));
	// Wasserläufer: in der Höhe gestreckt
	float lauf = rausch(vec3(wpos.x * 13.0, wpos.y * 0.9, wpos.z * 13.0));
	float oben = smoothstep(-0.15, 0.85, n.y);
	float wand = 1.0 - abs(n.y);
	// Grünspan folgt dem Wasser: Er bleibt in Mulden und Falten stehen, zieht als Ablaufspur die Wände hinab und liegt als dünner
	// Schleier auf ebenen Flächen. Ganz tiefe Winkel sind schwarz, vorstehende Kanten, Knie und Hände dunkel und blank
	float mulde = smoothstep(0.84, 0.44, ao + (g2 - 0.5) * 0.24 + (g3 - 0.5) * 0.08);
	float tief = smoothstep(0.30, 0.10, ao);
	float spur = smoothstep(0.55, 0.78, lauf + (g2 - 0.5) * 0.14) * wand * smoothstep(0.30, 0.60, ao);
	float regen = smoothstep(0.55, 1.0, n.y) * smoothstep(0.35, 0.70, g1 * 0.6 + g2 * 0.4);
	float gruen = clamp((mulde * 0.82 + spur * 0.60 + regen * 0.38) * alter * 1.35, 0.0, 0.88);
	float blank = smoothstep(0.80, 0.96, ao + (g3 - 0.5) * 0.06) * (1.0 - spur * 0.8) * (1.0 - regen * 0.7);
	vec3 col = metall * mix(0.86, 1.14, g1 * 0.4 + g2 * 0.35 + g3 * 0.25);
	col = mix(col, metall * vec3(0.76, 0.72, 0.68), blank);
	col = mix(col, patina * mix(0.78, 1.10, g3), gruen * (1.0 - 0.6 * tief));
	col = mix(col, dunkel, tief * 0.80);
	float nass = wetness * mix(0.4, 1.0, oben);
	ALBEDO = col * mix(1.0, 0.72, nass * gruen);
	METALLIC = mix(0.28, 0.58, blank) * (1.0 - gruen) * (1.0 - tief);
	ROUGHNESS = clamp(mix(mix(mix(0.56, 0.34, blank), 0.82, max(gruen, tief)) + (g3 - 0.5) * 0.14, 0.16, nass * 0.7), 0.12, 1.0);
	SPECULAR = 0.5;
	AO = ao;
	AO_LIGHT_AFFECT = 0.2;
	EMISSION = ALBEDO * vec3(0.97, 0.98, 1.0) * sky_fill * (0.35 + 0.65 * wand) * (1.0 - night) * (1.0 - 0.55 * wetness) * ao;
}
