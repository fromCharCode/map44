#[compute]
#version 450

// Ersetzt ungültige (NaN, unendlich) und negative Bildpunkte im HDR-Bild durch das Mittel ihrer gültigen Nachbarn.
// Ein einziger solcher Punkt reicht sonst: Kantenglättung und Hochrechnung tragen ihn von Bild zu Bild weiter, das Glühen
// macht einen großen weißen Fleck daraus. Geprüft wird das Bitmuster, isnan() dürfen Treiber wegkürzen.

layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;
layout(rgba16f, set = 0, binding = 0) uniform image2D bild;
layout(push_constant, std430) uniform Params {
	ivec2 size;
	float grenze;        // hellster zulässiger Wert, 0 = ohne Grenze
	float frei;
} pc;

bool kaputt(vec3 c) {
	uvec3 u = floatBitsToUint(c) & uvec3(0x7f800000u);
	return u.x == 0x7f800000u || u.y == 0x7f800000u || u.z == 0x7f800000u;
}

void main() {
	ivec2 p = ivec2(gl_GlobalInvocationID.xy);
	if (p.x >= pc.size.x || p.y >= pc.size.y) {
		return;
	}
	vec4 c = imageLoad(bild, p);
	if (!kaputt(c.rgb)) {
		if (c.r < 0.0 || c.g < 0.0 || c.b < 0.0) {
			imageStore(bild, p, vec4(max(c.rgb, vec3(0.0)), c.a));
		}
		float m = max(c.r, max(c.g, c.b));
		if (m > 16.0) {
			// einzelner Glanzpunkt (Sonne auf Chrom oder Nässe), viel heller als alles ringsum: auf das Vierfache des hellsten
			// Nachbarn begrenzen, sonst blitzt er von Bild zu Bild auf. Lampen und Spiegelbilder sind mehrere Punkte groß
			float h = 0.5;
			for (int y = -1; y <= 1; y++) {
				for (int x = -1; x <= 1; x++) {
					if (x == 0 && y == 0) {
						continue;
					}
					vec3 q = imageLoad(bild, clamp(p + ivec2(x, y), ivec2(0), pc.size - 1)).rgb;
					if (!kaputt(q)) {
						h = max(h, max(q.r, max(q.g, q.b)));
					}
				}
			}
			if (m > h * 4.0) {
				c.rgb = max(c.rgb, vec3(0.0)) * (h * 4.0 / m);
				m = h * 4.0;
				imageStore(bild, p, c);
			}
			// Laternen in Pfützen und Sonne auf Autolack kommen auf mehrere Tausend, Lampen selbst bleiben unter 32. Ungebremst
			// flackern solche Glanzlichter im Glühen und in der Hochrechnung, sobald Regen oder Fahrt die Fläche bewegt
			if (pc.grenze > 0.0 && m > pc.grenze) {
				imageStore(bild, p, vec4(max(c.rgb, vec3(0.0)) * (pc.grenze / m), c.a));
			}
		}
		return;
	}
	vec3 sum = vec3(0.0);
	float n = 0.0;
	for (int i = 0; i < 24; i++) {
		// drei Ringe zu acht Richtungen, der innerste mit gültigen Punkten zählt
		if (i % 8 == 0 && n > 0.0) {
			break;
		}
		int r = i / 8 * 2 + 1;
		int k = i % 8;
		ivec2 d = ivec2(k < 3 ? 1 : (k < 6 ? -1 : 0), k % 3 == 0 ? 1 : (k % 3 == 1 ? -1 : 0));
		if (k == 6) {
			d = ivec2(0, 1);
		} else if (k == 7) {
			d = ivec2(0, -1);
		}
		vec3 q = imageLoad(bild, clamp(p + d * r, ivec2(0), pc.size - 1)).rgb;
		if (!kaputt(q)) {
			sum += max(q, vec3(0.0));
			n += 1.0;
		}
	}
	imageStore(bild, p, vec4(n > 0.0 ? sum / n : vec3(0.0), 1.0));
}
