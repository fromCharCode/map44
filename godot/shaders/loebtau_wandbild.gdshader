shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Bemalte Betonwand an der Rampe südlich der Freiberger Straße. Das Foto zeigt ein buntes Wandbild in Blau, Türkis und Violett;
// hier steht eine eigene, freie Fläche aus Wellenbändern in diesen Farben, nicht das wirkliche Bild.
// Bauteilkoordinaten wie bridge_stone.gdshader: UV in Metern, UV2 = (unter der Krone, über dem Fuß), COLOR = (Verdeckung, Bauteil / 16).

global uniform float wetness;

float hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	float px = max(length(fwidth(UV)), 1e-4);
	float fleck = vnoise(UV * 0.8 + 5.0);
	float fein = vnoise(UV * 11.0);
	vec3 beton = mix(vec3(0.300, 0.290, 0.262), vec3(0.420, 0.405, 0.365), fleck * 0.7 + fein * 0.3);
	vec3 col = beton;
	if (COLOR.g < 0.2) {
		vec2 q = UV + vec2(vnoise(UV * 0.45) * 2.6, vnoise(UV * 0.6 + 20.0) * 1.3);
		float welle = q.y * 1.1 + sin(q.x * 0.55) * 0.55 + sin(q.x * 0.21 + 1.7) * 0.8;
		float band = floor(welle * 1.6);
		float w = fract(welle * 1.6);
		float ton = hash(vec2(band, floor(q.x * 0.16)));
		vec3 a = mix(vec3(0.045, 0.150, 0.300), vec3(0.100, 0.330, 0.420), ton);
		vec3 b = mix(vec3(0.190, 0.090, 0.330), vec3(0.420, 0.180, 0.400), ton);
		vec3 farbe = mix(a, b, smoothstep(0.35, 0.65, vnoise(vec2(q.x * 0.13, band * 0.4))));
		farbe = mix(farbe, vec3(0.550, 0.620, 0.660), (1.0 - smoothstep(0.03, 0.06 + px, w)) * 0.7);
		farbe *= 0.86 + 0.28 * fein;
		// unten Spritzwasser, oben ein Rest nackter Beton, an wenigen Stellen abgeplatzt
		float deckt = smoothstep(0.06, 0.12, UV2.x) * smoothstep(0.05, 0.30, UV2.y - 0.12) * step(0.10, vnoise(UV * 2.3 + 8.0));
		col = mix(beton, farbe, deckt * 0.92);
		// Dehnfugen alle 6 m
		float x = abs(fract(UV.x / 6.0) - 0.5) * 6.0;
		col *= mix(1.0, 0.35, (1.0 - smoothstep(0.008, 0.016 + px, 3.0 - x)) * (1.0 - smoothstep(0.05, 0.25, px)));
	}
	col *= mix(0.7, 1.0, smoothstep(0.0, 0.5, UV2.y));
	float wet = wetness * 0.75;
	ALBEDO = col * mix(1.0, 0.68, wet);
	ROUGHNESS = mix(0.86, 0.4, wet);
	SPECULAR = 0.35;
	AO = COLOR.r;
	AO_LIGHT_AFFECT = 0.3;
}
