shader_type spatial;
render_mode skip_vertex_transform, depth_draw_always, shadows_disabled, specular_schlick_ggx, cull_back;

// Fernsehturm und Elbhang jenseits der geladenen Kacheln, bis 12 km weit weg. Die Kamera sieht nur 4 km weit: Eckpunkte rücken auf ihrem
// Sehstrahl näher heran. Das ändert am Bild nichts, nur die Tiefe, und die Reihenfolge bleibt erhalten.
// Der Dunst rechnet mit der wahren Entfernung und nimmt seine Farbe vom Himmel dahinter (Bildschirmtextur vor den durchsichtigen Flächen).

global uniform float night;

uniform sampler2D himmel : hint_screen_texture, filter_nearest, repeat_disable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 farbe = vec3(0.5);
uniform float rau = 0.8;
uniform float metall = 0.0;
uniform bool boden = false;                 // Gelände: Farbe aus den Eckpunkten
uniform float dunst = 0.00017;              // Nebeldichte, setzt moderne_fern.gd aus der Umgebung
const float NAH = 2600.0;                   // bis hier bleibt die Tiefe, wie sie ist
const float RAUM = 1200.0;                  // darin liegt alles Weitere

varying vec3 v_w;
varying float v_l;

void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 r = v_w - CAMERA_POSITION_WORLD;
	v_l = length(r);
	float d = max(v_l - NAH, 0.0);
	float l = min(v_l, NAH) + RAUM * d / (d + 4000.0);
	VERTEX = (VIEW_MATRIX * vec4(CAMERA_POSITION_WORLD + r * (l / max(v_l, 0.01)), 1.0)).xyz;
	NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

float zufall(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

void fragment() {
	vec3 a = farbe * mix(0.55, 1.0, COLOR.r);
	float r = rau;
	float m = metall;
	if (boden) {
		a = COLOR.rgb * COLOR.rgb;
		float wald = UV.y;
		// Baumkronen: Flecken in zwei Größen, verschwinden, wenn sie kleiner als ein Bildpunkt werden
		float px = v_l * length(fwidth(SCREEN_UV));      // Größe eines Bildpunkts am Hang in Metern
		float n1 = texture(noise_tex, v_w.xz * 0.0013).r;
		float n2 = texture(noise_tex, v_w.xz * 0.0085 + vec2(v_w.y * 0.004)).r;
		a *= mix(1.0, 0.45 + 0.7 * n1 + 0.45 * n2, mix(0.35, 1.0, wald));
		// einzelne Häuser am Hang: helle Wände und rote Dächer in Feldern von 16 m
		vec2 z = vec2(v_w.x + v_w.z * 0.31, v_w.z - v_w.x * 0.31) / 16.0;
		vec2 id = floor(z);
		float h = zufall(id);
		vec2 q = abs(fract(z) - 0.5);
		float da = step(1.0 - 0.42 * UV.x, h) * step(max(q.x, q.y), 0.36);
		vec3 haus = mix(vec3(0.36, 0.33, 0.28), vec3(0.23, 0.075, 0.045), step(0.52, zufall(id + 7.3)));
		a = mix(a, haus * (0.7 + 0.5 * zufall(id + 3.1)), da * smoothstep(7.5, 2.6, px));
		r = mix(0.95, 0.12, COLOR.a);
	}
	ALBEDO = a;
	ROUGHNESS = r;
	METALLIC = m;
	SPECULAR = boden ? mix(0.15, 0.5, COLOR.a) : 0.5;
	float t = exp(-dunst * v_l);
	FOG = vec4(textureLod(himmel, SCREEN_UV, 0.0).rgb, 1.0 - t);
}
