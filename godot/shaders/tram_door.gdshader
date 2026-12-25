shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
// Leuchten und Taster der Fahrgasttüren (tools/blender/tram/tram_doors.py). UV.x = 4 * Art + 2 + Ort (-1..1), UV.y = Ort.
// Art 0 Türtaster, 1 Taster für Rollstuhl und Kinderwagen, 2 Warnleuchte am Rahmen, 3 Einstiegslicht unter dem Antrieb
global uniform float night;
instance uniform float door_sig : instance_index(12) = 0.0;     // 0 Fahrt, 1 Türen freigegeben, 2 Türen schließen

float ring(float r, float a, float b, float w) {
	return smoothstep(a - w, a + w, r) * (1.0 - smoothstep(b - w, b + w, r));
}

float box(vec2 q, vec2 h, float w) {
	vec2 d = abs(q) - h;
	return 1.0 - smoothstep(-w, w, max(d.x, d.y));
}

void fragment() {
	int kind = clamp(int(floor(UV.x * 0.25)), 0, 3);
	vec2 q = vec2(UV.x - 4.0 * float(kind) - 2.0, 1.0 - UV.y);      // glTF zählt v von oben
	float w = clamp(length(VERTEX) * 0.035, 0.03, 0.4);
	float open = step(0.5, door_sig) * step(door_sig, 1.5);
	float warn = step(1.5, door_sig);
	float blink = step(fract(TIME * 1.7), 0.55);
	vec3 go = vec3(0.05, 1.0, 0.16);
	vec3 halt = vec3(1.0, 0.03, 0.02);
	vec3 col = vec3(0.02);
	vec3 glow = vec3(0.0);
	float rough = 0.35;
	if (kind <= 1) {
		float r = length(q);
		vec3 cap = kind == 0 ? vec3(0.66, 0.42, 0.015) : vec3(0.010, 0.060, 0.30);
		col = mix(cap, vec3(0.30), ring(r, 0.90, 1.2, w));
		float led = ring(r, 0.70, 0.86, w);
		col = mix(col, vec3(0.20, 0.22, 0.20), led);
		float sign_;
		if (kind == 0) {
			// zwei Pfeile nach außen
			vec2 p = vec2(abs(q.x), q.y);
			sign_ = step(0.10, p.x) * (1.0 - smoothstep(-w, w, abs(p.y) - (0.48 - p.x) * 0.9));
		} else {
			sign_ = max(1.0 - smoothstep(0.11 - w, 0.11 + w, length(q - vec2(-0.05, 0.38))), max(ring(length(q - vec2(-0.02, -0.14)), 0.24, 0.36, w), box(q - vec2(0.0, 0.10), vec2(0.06, 0.18), w)));
		}
		col = mix(col, kind == 0 ? vec3(0.02) : vec3(0.70), sign_);
		glow = led * (go * open * 1.6 + halt * warn * blink * 1.2);
	} else if (kind == 2) {
		col = vec3(0.06, 0.05, 0.05);
		glow = (go * open * 1.3 + halt * warn * blink * 2.6) * (0.75 + 0.25 * step(0.25, fract(q.y * 12.0)));
	} else {
		col = vec3(0.55);
		glow = vec3(1.0, 0.95, 0.86) * mix(1.2, 2.4, night) * step(0.5, door_sig);
	}
	ALBEDO = col;
	EMISSION = glow;
	ROUGHNESS = rough;
	SPECULAR = 0.5;
}
