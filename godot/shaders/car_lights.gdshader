shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Fahrzeugleuchten: ein gemeinsames Material, Zustand je Fahrzeug über Instanz-Uniforms
// (MeshInstance3D.set_instance_shader_parameter). Art der Leuchte: kind >= 0 fest (Busse, Bahnen), sonst aus UV.x
// (Pkw, siehe LAMP in tools/blender/cars_skin.py). Blinker links/rechts über das Vorzeichen der Modell-x-Koordinate
// (Fahrzeug schaut nach −Z, rechts = +X).
global uniform float night;
uniform int kind = -1;           // 0 Abblendlicht, 1 Blinker, 2 Rücklicht, 3 Bremslicht, 4 Tagfahrlicht, 5 Rückfahrlicht, 6 Taxischild, 7 Scheinwerfer mit gerechnetem Topf, 8 Umrissleuchte
uniform float dark = 0.0;        // 1: baugleiche Leuchte ohne Strom (Heckscheinwerfer der Bahnen)
uniform sampler2D plates : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
// Feste Plätze, weil Lack, Anbauteile und Leuchten bei Bussen im selben Netz liegen und sich Werte teilen
instance uniform float lights_on : instance_index(1) = 0.0;
instance uniform float brake_on : instance_index(2) = 0.0;
instance uniform float ind_l : instance_index(3) = 0.0;
instance uniform float ind_r : instance_index(4) = 0.0;
instance uniform float run_on : instance_index(5) = 0.0;      // Motor läuft: Tagfahrlicht
instance uniform float reverse_on : instance_index(6) = 0.0;
instance uniform float sign_on : instance_index(7) = -1.0;    // Taxischild 0..1, negativ = folgt dem Fahrlicht
instance uniform float broken : instance_index(8) = 0.0;      // Unfallschaden 0..1
varying float side;
varying vec3 mpos;
varying vec3 axis;
varying vec3 mdir;
varying vec3 mnrm;

// Streuoptik: senkrechte Prismen und waagerechte Stege, aus der Ferne ausgeblendet. 0 Fuge .. 1 Wölbung
float optic(vec3 p, vec2 pitch) {
	vec2 q = vec2(abs(p.x) + abs(p.z) * 0.6, p.y) / pitch;
	vec2 w = fwidth(q);
	vec2 c = 1.0 - pow(abs(fract(q) * 2.0 - 1.0), vec2(4.0));
	return mix(c.x * c.y, 0.72, clamp(max(w.x, w.y) * 1.6 - 0.15, 0.0, 1.0));
}

// Scheinwerfertopf von Bussen und Bahnen: Die Leuchten sind dort ebene Flächen auf der Außenhaut. Der Sehstrahl läuft
// in einen parabolischen Reflektor mit Linse davor, in Einheiten des Lampenradius; so entsteht Tiefe ohne Öffnung im
// Wagenkasten. c = Ort auf der Fläche, d = Strahl (rechts, oben, hinein). Rückgabe: Normale (rechts, oben, heraus) und
// Art der getroffenen Stelle: 0 Reflektor, 1 Linse, 2 Fassung, 3 Rand
vec4 lamp_well(vec2 c, vec3 d, float w) {
	const float WELL = 0.95;        // nicht DEPTH nennen: Godot hält den Shader sonst für einen, der die Tiefe schreibt
	if (dot(c, c) > 0.90) {
		return vec4(0.0, 0.0, 1.0, 3.0);
	}
	vec2 k = d.xy / max(d.z, 0.12);
	vec2 q = c + k * 0.42;
	float r = length(q);
	if (r < 0.47) {
		return vec4(normalize(vec3(q * 1.7, 1.0)), 1.0);
	}
	if (r < 0.56) {
		return vec4(normalize(vec3(q / r * (r - 0.515) * 24.0, 1.0)), 2.0);
	}
	float z = 0.5;
	for (int i = 0; i < 4; i++) {
		vec2 p = c + k * z;
		z -= (z - WELL * (1.0 - dot(p, p))) / max(1.0 + 2.0 * WELL * dot(p, k), 0.35);
		z = clamp(z, 0.0, WELL);
	}
	vec2 p = c + k * z;
	// Facetten des Reflektors, aus der Ferne geglättet
	float fac = 1.0 - smoothstep(0.03, 0.10, w);
	float a = atan(p.y, p.x) * 20.0 / TAU;
	vec2 tang = vec2(-p.y, p.x) / max(length(p), 0.05);
	vec2 tilt = -2.0 * WELL * p + tang * (fract(a) - 0.5) * 0.42 * fac;
	return vec4(normalize(vec3(tilt, 1.0)), 0.0);
}

void vertex() {
	side = VERTEX.x;
	mpos = VERTEX;
	mnrm = NORMAL;
	mdir = VERTEX - (inverse(MODELVIEW_MATRIX) * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	axis = (MODELVIEW_MATRIX * vec4(0.0, 0.0, -1.0, 0.0)).xyz;
}

void fragment() {
	int k = kind >= 0 ? kind : int(floor(UV.x + 0.01));
	vec3 fwd = normalize(axis);
	float to_eye = dot(VIEW, fwd);                     // 1 = Blick genau in den Scheinwerfer
	float face = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	vec3 base = vec3(0.35);
	vec3 glow = vec3(1.0, 0.93, 0.82);
	float e = 0.0;
	float rough = 0.12;
	float metal = 0.0;
	if (k == 7) {
		vec3 n = normalize(mnrm);
		vec3 t = normalize(cross(vec3(0.0, 1.0, 0.0), n));
		vec3 b = cross(n, t);
		vec3 d = normalize(mdir);
		vec2 c = vec2(mod(UV.x, 2.0) - 1.0, 1.0 - UV.y);      // der glTF-Export dreht die Höhe um
		float w = max(fwidth(UV.y), length(vec2(dFdx(UV.y), dFdy(UV.y))));
		vec4 h = lamp_well(c, vec3(dot(d, t), dot(d, b), -dot(d, n)), w);
		vec3 nl = normalize(mat3(VIEW_MATRIX) * (MODEL_NORMAL_MATRIX * (t * h.x + b * h.y + n * h.z)));
		float fr = pow(max(1.0 - face, 0.0), 5.0);
		NORMAL = normalize(mix(nl, NORMAL, smoothstep(0.15, 0.5, fr)));        // flach gesehen spiegelt das Streuglas
		float on = lights_on * (1.0 - dark);
		float beam = pow(clamp(to_eye, 0.0, 1.0), 14.0);
		glow = vec3(1.0, 0.95, 0.88);
		if (h.w > 2.5) {
			base = vec3(0.012);
			rough = 0.35;
			e = on * 0.03 * beam;
		} else if (h.w > 1.5) {
			base = vec3(0.16);
			metal = 1.0;
			rough = 0.3;
			e = on * 0.12;
		} else if (h.w > 0.5) {
			vec3 off = (VIEW - fwd * to_eye) * 0.62 - (nl - fwd * dot(nl, fwd));
			float spot = exp(-dot(off, off) * 22.0) * step(0.0, to_eye);
			base = vec3(0.035, 0.040, 0.048);
			rough = 0.03;
			e = on * (0.18 + 2.0 * spot + 8.0 * beam);
		} else {
			base = vec3(0.72, 0.74, 0.76) * mix(0.35, 1.0, smoothstep(0.25, 0.85, length(c)));
			metal = 1.0;
			rough = 0.14;
			e = on * (0.10 + 1.6 * beam);
		}
	} else if (k == 0) {
		// Linse: aus der Achse gesehen gleißend, von der Seite nur ein schwacher Kern
		float beam = pow(clamp(to_eye, 0.0, 1.0), 14.0);
		float core = pow(max(clamp(dot(NORMAL, fwd), 0.0, 1.0), 0.0), 6.0);
		// Außerhalb des Kegels zeigt die Linse nur das kleine Bild der Lichtquelle, das mit dem Blickwinkel wandert
		vec3 off = (VIEW - fwd * to_eye) * 0.62 - (NORMAL - fwd * dot(NORMAL, fwd));
		float spot = exp(-dot(off, off) * 26.0) * step(0.0, to_eye);
		e = lights_on * (0.10 * core + 1.5 * spot + 9.0 * beam * (0.35 + 0.65 * core));
		base = vec3(0.055, 0.062, 0.072);       // klares Glas vor dunklem Gehäuse, hell wird es nur durch Spiegelung
		glow = vec3(1.0, 0.95, 0.88);
		rough = 0.04;
	} else if (k == 1) {
		float blink = smoothstep(0.45, 0.55, abs(fract(TIME * 1.45 + 0.13) * 2.0 - 1.0));
		e = (side < 0.0 ? ind_l : ind_r) * blink * mix(3.4, 1.8, night) * (0.35 + 0.65 * face);
		base = mix(vec3(0.20, 0.18, 0.16), vec3(0.50, 0.46, 0.40), optic(mpos, vec2(0.007, 0.011)));   // Klarglas über verchromtem Topf
		base *= kind < 0 && UV.y > 0.5 ? 0.22 : 1.0;       // Leiste im Außenspiegel: rauchgraues Glas
		glow = vec3(1.0, 0.36, 0.02);
	} else if (k == 2) {
		e = lights_on * mix(0.95, 0.42, night) * (0.35 + 0.65 * face);
		float o2 = optic(mpos, vec2(0.006, 0.006));
		e *= 0.45 + 0.75 * o2;
		base = vec3(0.24, 0.008, 0.007) * (0.35 + 0.9 * o2);
		glow = vec3(1.0, 0.022, 0.008);
	} else if (k == 3) {
		e = (brake_on * mix(3.6, 1.7, night) + lights_on * 0.06) * (0.35 + 0.65 * face);
		float o3 = optic(mpos, vec2(0.009, 0.009));
		e *= 0.5 + 0.7 * o3;
		base = vec3(0.30, 0.011, 0.009) * (0.30 + 0.95 * o3);
		glow = vec3(1.0, 0.020, 0.008);
	} else if (k == 4) {
		// Tagfahrlicht, nachts als Positionslicht gedimmt
		e = max(run_on * mix(1.6, 0.5, night), lights_on * 0.5) * (0.3 + 0.7 * face) * smoothstep(-0.35, 0.35, to_eye);
		base = vec3(0.34, 0.35, 0.37);
		glow = vec3(0.96, 0.98, 1.0);
		rough = 0.25;
	} else if (k == 5) {
		e = reverse_on * 2.4 * face;
		base = vec3(0.50, 0.48, 0.48) * (0.45 + 0.7 * optic(mpos, vec2(0.007, 0.011)));
	} else if (k == 6) {
		vec2 c = vec2(clamp((UV.x - 6.02) / 0.45, 0.0, 1.0), 1.0 - clamp(UV.y, 0.0, 1.0));
		vec2 uv = (vec2(0.0, 15.0) + c) / vec2(8.0, 16.0);
		vec2 dd = 1.0 / vec2(8.0, 16.0);
		vec3 t = textureGrad(plates, uv, dFdx(c) * dd, dFdy(c) * dd).rgb;
		base = t * 0.85;
		glow = t * vec3(1.0, 0.86, 0.55);
		e = (sign_on < 0.0 ? 0.3 + 0.7 * lights_on : sign_on) * 1.1;
		rough = 0.35;
	} else if (k == 8) {
		// Seiten- und Umrissleuchten der Nutzfahrzeuge: seitlich gelb, vorn weiß, hinten rot (UV.y, MARKER in cars_skin.py)
		float o8 = optic(mpos, vec2(0.008, 0.008));
		glow = UV.y < 0.25 ? vec3(1.0, 0.38, 0.03) : UV.y < 0.7 ? vec3(1.0, 0.95, 0.88) : vec3(1.0, 0.022, 0.008);
		base = (UV.y < 0.25 ? vec3(0.42, 0.17, 0.02) : UV.y < 0.7 ? vec3(0.46, 0.46, 0.45) : vec3(0.26, 0.009, 0.008)) * (0.4 + 0.8 * o8);
		e = lights_on * mix(1.0, 0.55, night) * (0.35 + 0.65 * face) * (0.5 + 0.7 * o8);
	}
	e *= 1.0 - broken;
	ALBEDO = base;
	EMISSION = glow * e;
	ROUGHNESS = rough;
	METALLIC = metal;
	SPECULAR = 0.6;
	AO = 1.0;
}
