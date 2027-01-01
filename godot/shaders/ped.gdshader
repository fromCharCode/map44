shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// Fußgänger. Teilfarben je Figur (linear); Teilnummer in UV.x, Helligkeit in UV.y (tools/blender/peds_build.py).
// UV2 = Ruhelage (x, z) und COLOR.g = Ruhelage y: Stoffmuster und Falten hängen damit am Körper und schwimmen beim
// Gehen nicht. COLOR.r = eingebackene Verdeckung, COLOR.b = Haaransatz und Bartschatten auf der Haut.
#include "res://shaders/car_common.gdshaderinc"

global uniform float wetness;
instance uniform vec3 c_skin = vec3(0.7, 0.5, 0.4);
instance uniform vec3 c_hair = vec3(0.05, 0.04, 0.03);
instance uniform vec3 c_top = vec3(0.1, 0.1, 0.15);
instance uniform vec3 c_bottom = vec3(0.05, 0.05, 0.08);
instance uniform vec3 c_shoes = vec3(0.02, 0.02, 0.02);
instance uniform vec3 c_acc = vec3(0.1, 0.06, 0.04);
instance uniform vec3 c_top2 = vec3(0.7, 0.7, 0.7);
// x Körpergröße im Modell (m), y Zufallszahl 0..1, z Oberteil (0 T-Shirt, 1 Pullover, 2 Kapuzenpulli, 3 Jacke, 4 Mantel,
// 5 Kleid), w Art (0 Frau, 1 Mann, 2 Kind, 3 Ältere)
instance uniform vec4 c_look = vec4(1.75, 0.5, 1.0, 1.0);

varying vec3 rest;
varying float ao;
varying float stub;
#include "res://shaders/ped_light.gdshaderinc"

void vertex() {
	rest = vec3(UV2.x, COLOR.g * 2.0 - 1.0, (1.0 - UV2.y) * 2.0);
	ao = COLOR.r;
	stub = COLOR.b;
	if (innen > 0.0) {
		int part = int(floor(UV.x * 8.0));
		float z = rest.z / c_look.x;
		if (part == 5 && (z < 0.66 || (c_look.z < 3.5 && z < 0.90))) {
			VERTEX = vec3(0.0, 0.12, 0.04);                     // Taschen und Rucksäcke legt man im Sitzen ab, Schals und Mützen bleiben
		} else if (part == 2) {
			VERTEX.y = max(VERTEX.y, -0.006);                   // Mantelsaum liegt auf dem Sitz (Nullpunkt der Figur) auf
		}
	}
}

float bell(float x, float c, float w) {
	x = (x - c) / w;
	return exp(-x * x);
}

// Faltenwurf in Metern. arm = Ärmel (außen am Körper), sonst Rumpf oder Bein
float folds(vec3 r, int part, float H, float num) {
	float warp = cc_noise(r * 6.0 + num * 13.0) * 2.0 - 1.0;
	float z = r.z / H;
	float w = 0.25;
	float a;
	if (part == 3) {
		// Hose: Kniekehle, Stauchung über dem Schuh, Schrittfalten
		w += 0.8 * bell(z, 0.285, 0.035) + 0.95 * bell(z, 0.065, 0.045) + 0.7 * bell(z, 0.50, 0.035);
		a = cc_noise(vec3(r.x * 14.0, r.y * 10.0, r.z * 34.0 + warp * 2.4));
	} else {
		float arm = smoothstep(0.088, 0.105, abs(r.x) / H);
		w += mix(0.75 * bell(z, 0.585, 0.045) + 0.35 * bell(z, 0.70, 0.05), 0.95 * bell(z, 0.605, 0.045) + 0.7 * bell(z, 0.475, 0.03), arm);
		a = cc_noise(vec3(r.x * 12.0 + r.z * 6.0 * sign(r.x), r.y * 12.0, r.z * mix(24.0, 36.0, arm) + warp * 2.2));
	}
	a = 1.0 - abs(a * 2.0 - 1.0);                      // Grate statt Buckel
	return a * a * w * 0.0034 + cc_noise(r * 21.0) * 0.0009;      // die großen Falten stecken im Modell
}

void fragment() {
	int part = int(floor(UV.x * 8.0));
	float sh = (1.0 - UV.y) * 2.0;
	float H = c_look.x;
	float num = c_look.y;
	int kind = int(c_look.w + 0.5);
	int cut = int(c_look.z + 0.5);
	float px = length(VERTEX) * 0.0011;
	float near = 1.0 - smoothstep(0.0012, 0.0045, px);     // Gewebe, Nähte, Gesicht
	float mid = 1.0 - smoothstep(0.006, 0.022, px);        // Falten
	vec3 c = vec3(0.5);
	float rough = 0.92;
	float spec = 0.3;
	float h = 0.0;
	float z = rest.z / H;
	vec3 r = rest;
	bool cloth = false;
	// Kopfmaße: f.x Abstand zur Mitte, f.y Höhe über dem Kinn, bezogen auf einen 23,5 cm hohen Kopf
	float hh = H / (kind == 2 ? 6.3 : 7.5);
	float k = hh / 0.235;
	vec2 f = vec2(abs(r.x), r.z - (H - hh)) / k;
	float fy = r.y / k - 0.012;
	if (kind == 2) {
		f.y = f.y < 0.1055 ? f.y * 1.1232 : mix(0.1185, 0.235, (f.y - 0.1055) / 0.1295);   // Kindergesicht sitzt tiefer
	}
	if (part == 0) {
		c = mix(vec3(dot(c_skin, vec3(0.3, 0.55, 0.15))), c_skin, 0.80);      // im Sonnenlicht wirkt Haut sonst orange
		rough = 0.50;
		spec = 0.42;
		float front = smoothstep(0.02, 0.05, fy);
		if (f.y > -0.09) {
			// Durchblutung: Wangen, Nase, Ohren; Stirn und Kinn etwas gelblicher
			float ear = smoothstep(0.069, 0.076, f.x);
			float flush = 0.9 * bell(f.x, 0.040, 0.017) * bell(f.y, 0.086, 0.018) + 0.9 * bell(f.x, 0.0, 0.014) * bell(f.y, 0.082, 0.014) + 0.5 * bell(f.x, 0.0, 0.020) * bell(f.y, 0.022, 0.012);
			c = mix(c, c * vec3(1.05, 0.72, 0.66), 0.50 * max(flush * front, ear));
			// Augen: Schatten am inneren Winkel, Wimpernkranz, feuchte Lidkante
			vec2 e = vec2(f.x - 0.0315, f.y - 0.1185);
			c *= 1.0 - 0.22 * front * (1.0 - smoothstep(0.6, 1.5, length(e / vec2(0.022, 0.014))));
			c *= mix(vec3(1.0), vec3(0.90, 0.80, 0.80), front * bell(e.x, -0.004, 0.012) * bell(e.y, -0.012, 0.004));
			float lash = 1.0 - smoothstep(0.0008, 0.0026, abs(e.y - 0.0042 * (1.0 - e.x * e.x / 0.000235)));
			c *= 1.0 - (kind == 0 ? 0.80 : 0.60) * lash * step(abs(e.x), 0.0152) * front * near;
			// Brauen aus einzelnen Haaren
			float bx = (f.x - 0.0085) / 0.0385;
			float by = f.y - (0.1355 + 0.0052 * sin(clamp(bx, 0.0, 1.0) * 2.3));
			float bw = (kind == 1 || kind == 3 ? 0.0036 : 0.0025) * (1.15 - 0.6 * clamp(bx, 0.0, 1.0));
			float brow = (1.0 - smoothstep(bw * 0.45, bw * 1.25, abs(by))) * smoothstep(-0.02, 0.10, bx) * (1.0 - smoothstep(0.90, 1.04, bx));
			brow *= 0.55 + 0.75 * cc_noise(vec3(f.x * 900.0 + by * 700.0, by * 260.0, num * 9.0));
			c = mix(c, c_hair * 0.8, clamp(brow, 0.0, 1.0) * 0.82 * front);
			// Lippen
			float lx = f.x / 0.0248;
			float arc = sqrt(max(1.0 - lx * lx, 0.0));
			float ly = f.y - 0.0494;
			float lip = lx < 1.0 ? 1.0 - smoothstep(0.70, 1.08, ly > 0.0 ? ly / (0.0064 * arc * (1.0 - 0.16 * bell(f.x, 0.0, 0.003)) + 1e-4) : -ly / (0.0082 * arc + 1e-4)) : 0.0;
			lip *= front * smoothstep(0.070, 0.078, fy);
			vec3 lipc = c * vec3(0.90, 0.56, 0.54);
			if (kind == 0 && num > 0.62) {
				lipc = mix(lipc, vec3(0.30, 0.045, 0.050), 0.55);
			}
			c = mix(c, lipc, lip * 0.85);
			rough = mix(rough, 0.36, lip);
			c *= 1.0 - 0.55 * front * near * (1.0 - smoothstep(0.0004, 0.0018, abs(ly))) * step(lx, 1.0);
			// Bartschatten, Haaransatz
			float grain = cc_noise(vec3(r.x * 900.0, r.y * 900.0, r.z * 420.0));
			if (kind == 1) {
				float beard = (1.0 - smoothstep(0.060, 0.078, f.y - 0.55 * max(f.x - 0.030, 0.0))) * smoothstep(-0.034, -0.014, f.y + 0.25 * (fy - 0.06)) * smoothstep(-0.01, 0.02, fy) * (1.0 - lip);
				c = mix(c, c * vec3(0.66, 0.68, 0.72) + c_hair * 0.05, beard * smoothstep(0.25, 0.9, num) * (0.50 + 0.3 * grain));
				rough = mix(rough, 0.62, beard);
			}
			c = mix(c, c_hair * 0.9, clamp((stub - 0.06) * (0.55 + 0.5 * mix(0.5, grain, near)), 0.0, 0.92));
			if (kind == 3) {
				float wr = cc_noise(vec3(f.x * 26.0, 0.0, f.y * 170.0)) * bell(f.y, 0.162, 0.018) + cc_noise(vec3(f.x * 60.0 - f.y * 60.0, 1.0, f.y * 110.0)) * bell(f.x, 0.058, 0.010) * bell(f.y, 0.115, 0.018);
				h += wr * 0.0016 * near;
				c *= 1.0 - 0.16 * wr * front;
				c = mix(c, c * vec3(0.88, 0.76, 0.66), 0.30 * smoothstep(0.68, 0.80, cc_noise(r * 150.0)));      // Altersflecken
			}
		} else {
			// Hände, Knie, Ellbogen: rötliche Knöchel
			c = mix(c, c * vec3(1.02, 0.78, 0.72), 0.22 * smoothstep(0.35, 0.80, cc_noise(r * 22.0)));
		}
		c *= 0.97 + 0.06 * cc_noise(r * 60.0);
		h += (cc_noise(r * 420.0) * 0.00010 + cc_noise(r * 900.0) * 0.00006) * near;
		rough += 0.10 * (cc_noise(r * 140.0) - 0.5);
	} else if (part == 1) {
		// Haar: Strähnen von oben nach unten
		c = c_hair;
		rough = 0.48;
		spec = 0.4;
		float s = cc_noise(vec3(r.x * 210.0, r.y * 210.0, r.z * 14.0)) * 0.65 + cc_noise(vec3(r.x * 70.0, r.y * 70.0, r.z * 9.0)) * 0.35;
		c *= mix(1.0, 0.55 + 0.9 * s, mid);
		h = s * 0.0022 * mid;
	} else if (part == 2 || part == 3 || part == 7) {
		cloth = true;
		c = part == 2 ? c_top : (part == 3 ? c_bottom : c_top2);
		// An der Schulter ist der Ärmel aus der Bauhaltung zurückgedreht, die Ruhelage dort stark gestaucht: Muster ausblenden
		float shear = bell(abs(r.x) / H, 0.088, 0.030) * smoothstep(0.64, 0.72, z);
		h = folds(r, part, H, num) * mid * (1.0 - shear);
		float near_all = near;
		near *= 1.0 - shear;
		bool front = r.y > 0.0;
		float ax = abs(r.x);
		if (part == 3) {
			bool denim = c.b > c.r * 1.35;
			if (denim) {
				float wear = bell(z, 0.40, 0.07) * smoothstep(0.02, 0.06, r.y / H * 1.75) + 0.8 * bell(z, 0.29, 0.03) * step(0.0, r.y);
				c = mix(c, vec3(0.17, 0.21, 0.28), 0.30 * wear + 0.10 * cc_noise(r * vec3(40.0, 40.0, 12.0)));
				float tw = sin((r.x + r.y) * 2600.0 + r.z * 2600.0);
				c *= 1.0 + 0.16 * tw * near * (1.0 - smoothstep(0.0004, 0.0009, px));
			}
			float seam = 1.0 - smoothstep(0.0010, 0.0028, abs(r.y));
			c *= 1.0 - 0.35 * seam * near * step(z, 0.52);
			h -= 0.0016 * seam * near * step(z, 0.52);
		} else if (part == 2) {
			if (cut == 1 || cut == 2) {
				// Strick bzw. Sweatstoff, Bündchen gerippt
				float rib = sin(atan(r.y, ax + 1e-3) * 150.0);
				h += (cc_noise(vec3(r.x * 500.0, r.y * 500.0, r.z * 330.0)) * 0.0007 + 0.0007 * rib * step(z, 0.565)) * near;
			} else if (cut == 3 && num > 0.55) {
				// Steppjacke: waagerechte Kammern
				float q = r.z / 0.088 + 0.25 * cc_noise(r * 7.0);
				float puff = pow(abs(sin(q * PI)), 0.55);
				h += puff * 0.011 * mid;
				c *= 0.72 + 0.32 * puff;
				rough = 0.55;
			} else if (cut == 0 && num > 0.6) {
				// Ringelshirt
				c = mix(c, vec3(0.62, 0.61, 0.58), step(0.62, fract(r.z / 0.042)) * 0.85);
			} else if (cut == 4) {
				float hb = cc_noise(vec3(r.x * 330.0, r.y * 330.0, r.z * 330.0));
				c *= 0.86 + 0.28 * hb * mid;
			}
			if (cut >= 1 && cut <= 4) {
				// Taschen und seitliche Nähte
				float pk = (1.0 - smoothstep(0.0012, 0.0032, abs((ax - 0.062 * H) + (r.z - 0.60 * H) * 0.45))) * step(abs(z - 0.60), 0.028) * (front ? 1.0 : 0.0);
				c *= 1.0 - 0.55 * pk * near * step(2.0, float(cut));
			}
			if (cut == 0 || cut == 5) {
				h *= 0.75;
			}
		} else if (part == 7 && cut >= 3) {
			// Hemd in der offenen Jacke: Knopfleiste
			float b = length(vec2(r.x, (fract(r.z / 0.085) - 0.5) * 0.085));
			c *= 1.0 - 0.55 * near * (1.0 - smoothstep(0.0035, 0.0050, b));
			c *= 1.0 - 0.30 * near * (1.0 - smoothstep(0.0006, 0.0020, abs(r.x - 0.012)));
		}
		near = near_all;
		float weave = sin(r.x * 3100.0) * sin(r.z * 3100.0) * (1.0 - smoothstep(0.0003, 0.0008, px));
		c *= 1.0 + 0.10 * weave;
	} else if (part == 4) {
		c = c_shoes;
		rough = 0.42;
		spec = 0.45;
		// helle oder dunkle Laufsohle, Schnürung
		float lace = step(0.05 * H, r.z) * 0.0 + (1.0 - smoothstep(0.0015, 0.0030, abs(fract((r.y - 0.02) / 0.016) - 0.5) * 0.016)) * step(abs(abs(r.x) - 0.049 * H), 0.016) * step(0.02, r.y) * step(r.y, 0.10) * step(0.030 * H, r.z);
		c = mix(c, vec3(0.45), lace * 0.6 * near);
		c *= 0.85 + 0.3 * cc_noise(r * 40.0);
	} else if (part == 5) {
		c = c_acc;
		if (abs(UV.y - 0.53) < 0.012 && f.y > 0.12) {
			c *= 1.0 - 0.70 * smoothstep(0.1705, 0.1720, f.y) * (1.0 - smoothstep(0.1900, 0.1915, f.y));   // Hutband
		}
		rough = 0.62;
		h = cc_noise(r * 55.0) * 0.0016 * mid + cc_noise(r * 380.0) * 0.0003 * near;
		c *= 0.86 + 0.28 * cc_noise(r * 16.0);
	} else if (sh > 1.6 && f.y > 0.05) {
		// Augapfel: Lederhaut, Regenbogenhaut mit dunklem Rand, Pupille, nasse Hornhaut
		vec2 e = vec2(f.x - 0.0315, f.y - 0.1188);
		float q = length(e);
		vec3 iris = num < 0.45 ? vec3(0.10, 0.17, 0.22) : (num < 0.65 ? vec3(0.13, 0.15, 0.08) : vec3(0.075, 0.035, 0.014));
		iris *= 0.7 + 0.7 * cc_noise(vec3(atan(e.y, e.x) * 7.0, q * 500.0, num * 31.0));
		c = vec3(0.40, 0.355, 0.33) * mix(1.0, 0.55, smoothstep(0.006, 0.0135, abs(e.x)));
		c = mix(c, iris * mix(1.0, 0.35, smoothstep(0.0042, 0.0058, q)), 1.0 - smoothstep(0.0054, 0.0062, q));
		c *= mix(0.03, 1.0, smoothstep(0.0019, 0.0026, q));
		c *= 1.0 - 0.65 * smoothstep(0.0000, 0.0038, e.y);                 // Schatten des Oberlids
		sh = 1.0;
		rough = 0.10;
		spec = 0.5;
	} else {
		// Sohlen, Brillengestelle
		c = vec3(0.42);
		rough = f.y > 0.0 ? 0.30 : 0.78;
		c *= f.y > 0.0 ? 1.0 : 0.80 + 0.35 * cc_noise(r * 70.0);
	}
	if (part != 6) {
		c = mix(vec3(dot(c, vec3(0.3, 0.55, 0.15))), c, 0.88);  // Stoffe im Sonnenlicht nicht bunter als die Stadt
	}
	// Normalen aus der Höhe h (Bildschirmableitungen, wie beim klassischen Bump-Mapping)
	vec3 n = FRONT_FACING ? NORMAL : -NORMAL;
	vec3 dpx = dFdx(VERTEX);
	vec3 dpy = dFdy(VERTEX);
	vec3 r1 = cross(dpy, n);
	vec3 r2 = cross(n, dpx);
	float det = dot(dpx, r1);
	vec3 g = sign(det) * (dFdx(h) * r1 + dFdy(h) * r2);
	n = normalize(abs(det) * n - g * step(1e-14, abs(det)));
	NORMAL = n;
	if (cloth || part == 1) {
		float wt = (1.0 - innen) * wetness * (0.35 + 0.65 * smoothstep(0.55, 0.85, z));      // nasse Schultern und Haare
		c *= 1.0 - 0.45 * wt;
		rough = mix(rough, 0.55, wt);
	}
	flesh = part == 0 ? 1.0 : (cloth ? 0.5 : 0.25);
	gloss = spec;
	ALBEDO = min(c * sh * 0.92, vec3(0.60));
	ROUGHNESS = rough;
	SPECULAR = spec;
	EMISSION = lampen(ALBEDO, n, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz, ao);
	AO = mix(0.30, 1.0, ao) * mix(1.0, 0.45, innen);
	AO_LIGHT_AFFECT = 0.20 * (1.0 - innen);
}
