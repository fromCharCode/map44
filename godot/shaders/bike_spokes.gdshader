shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx;
// Speichen eines Fahrrads, auf zwei flache Kegel zwischen Nabe und Felge gezeichnet (tools/blender/rad_parts.py, speichen()).
// Als Netz wären sie schon aus zwei Metern schmaler als ein Bildpunkt und würden flimmern. Hier wird ihre Deckung gerechnet:
// Unter Bildpunktbreite werden sie blasser statt löchrig, am rollenden Rad verwischen sie über den Weg während der Belichtung.
global uniform float wetness;
instance uniform float spin : instance_index(9) = 0.0;       // Drehzahl des Laufrads (rad/s), setzt BikeModel.roll()

const float PER_SIDE = 9.0;      // je Seite 9 ziehende und 9 drückende Speichen, zusammen 36
const float CROSSED = 0.0285;    // Abstand der Speichenlinie von der Nabenmitte (m), dreifach gekreuzt
const float WIRE = 0.0020;
const float SHUTTER = 0.008;    // Belichtungszeit (s)

varying float side;

void vertex() {
	side = VERTEX.x < 0.0 ? 0.5 : 0.0;
}

void fragment() {
	vec2 p = UV;                                             // Lage zur Nabe (oben, hinten) in Metern
	float r = max(length(p), CROSSED + 0.001);
	float a = atan(p.x, p.y);
	float px = max(length(VERTEX) * 0.0011, 0.0003) / max(abs(dot(normalize(NORMAL), VIEW)), 0.12);
	float reach = sqrt(r * r - CROSSED * CROSSED);           // so weit rückt die Linie je Radiant quer
	float pitch = TAU / PER_SIDE;
	float swing = acos(CROSSED / r);
	float wide = min(WIRE + abs(spin) * SHUTTER * reach, pitch * reach);
	float cover = 0.0;
	float bend = 0.0;
	for (int k = 0; k < 2; k++) {
		float g = k == 0 ? 1.0 : -1.0;
		float phi = a - g * swing + (side + (k == 0 ? 0.0 : 0.25)) * pitch;
		float d = (fract(phi / pitch + 0.5) - 0.5) * pitch * reach;
		float w = max(wide, px);
		float c = clamp((0.5 * (wide + px) - abs(d)) / min(wide, px), 0.0, 1.0) * min(1.0, wide / px) * WIRE / wide;
		c = max(c, 0.0);
		cover += c;
		bend += c * clamp(d / (0.5 * w), -1.0, 1.0);
	}
	cover = clamp(cover, 0.0, 1.0);
	// Rundung des Drahts nur, solange er breiter ist als ein Bildpunkt
	vec3 across = normalize(cross(NORMAL, VIEW) + vec3(1e-4));
	NORMAL = normalize(NORMAL + across * bend * 0.6 * clamp(WIRE / px, 0.0, 1.0));
	ALBEDO = vec3(0.52, 0.53, 0.54);
	METALLIC = 0.85;
	ROUGHNESS = mix(0.32, 0.16, wetness);
	ALPHA = cover * smoothstep(0.026, 0.034, length(p));
}
