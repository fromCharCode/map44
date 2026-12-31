shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
// Autolack: farbige Schicht (Uni oder Metallic) unter Klarlack. Der Klarlack ist die Glanzschicht des Materials
// (ROUGHNESS klein, nichtmetallisch): So spiegeln SSR, SDFGI und Himmel in ihm. Godots eigener Clearcoat-Kanal
// spiegelt nur den freien Himmel und ließ die Flanken in Straßenschluchten grau leuchten.
// Die Metallic-Schicht darunter ist breit streuend und hellt zum Licht hin auf (light()).
#include "res://shaders/car_common.gdshaderinc"
#include "res://shaders/car_sky.gdshaderinc"

global uniform float wetness;
uniform vec3 paint : source_color = vec3(0.5);
uniform float flake : hint_range(0.0, 1.0) = 0.6;          // 0 Unilack, 1 kräftiger Metallic
uniform float instance_paint = 0.0;                        // 1: Farbe aus der MultiMesh-Instanz (sRGB)
uniform float baked_ao = 0.0;                              // 1: Verdeckung aus UV2.x
uniform float damage_tint = 0.0;                           // 1: COLOR dunkelt verbeulten Lack ab (CarDamage)
uniform vec2 road_gain = vec2(0.0);                        // gerechnete Fahrbahn: Spiegelung, Streulicht (CarModel.set_quality)
// Rauheit des Klarlacks. Nur bei 0 bleibt der Himmel samt Wolken scharf: Schon ab 0,02 mischt Godot die groben SDFGI-Sonden
// hinein, der Lack spiegelt dann eine graue Fläche und wirkt matt
uniform float coat = 0.0;
uniform float own_sky = 0.0;                               // 1: auch den Himmel aus car_sky() statt aus Godots Umgebung
uniform int livery = 0;                                    // Beklebung: 1 Polizei, 2 Rettungsdienst, 3 Feuerwehr
uniform sampler2D livery_text : filter_linear_mipmap_anisotropic, repeat_disable;
instance uniform float car_seed : instance_index(0) = 0.0;

varying vec3 mpos;
varying vec3 mnrm;
varying flat float seed;
varying flat vec3 base;
varying flat float metal_amt;

vec3 to_lin(vec3 c) {
	return mix(c / 12.92, pow(max((c + 0.055) / 1.055, vec3(0.0)), vec3(2.4)), step(0.04045, c));
}

float band(float y, float a, float b, float w) {
	return smoothstep(a - w, a + w, y) * (1.0 - smoothstep(b - w, b + w, y));
}

// Schriftzug: row = Zeile im Atlas, c = Mitte, h = Höhe (m); q = Lage in der beklebten Ebene, dx/dy deren Ableitung
float lettering(int row, vec2 q, vec2 c, float h, vec2 dx, vec2 dy) {
	vec2 sz = vec2(h * 8.0, h);
	vec2 u = (q - c) / sz + 0.5;
	if (u.x < 0.0 || u.x > 1.0 || u.y < 0.0 || u.y > 1.0) {
		return 0.0;
	}
	vec2 k = vec2(1.0, -0.25) / sz;
	return textureGrad(livery_text, vec2(u.x, (float(row) + 1.0 - u.y) * 0.25), dx * k, dy * k).r;
}

// Folien der Einsatzfahrzeuge liegen unter dem Klarlack: Farbe und Anteil (a)
vec4 foil(vec3 p, vec3 n) {
	float w = max(fwidth(p.y), 0.0004);
	bool flank = abs(n.x) > 0.5;
	vec2 q = vec2(-p.z * sign(p.x), p.y);
	vec2 dx = dFdx(q);
	vec2 dy = dFdy(q);
	vec4 c = vec4(0.0);
	if (livery == 1) {
		float b = band(p.y, 0.60, 0.83, w) * step(0.35, abs(n.x) + step(1.9, p.z));
		c = vec4(0.012, 0.055, 0.30, b);
		float neon = band(p.y, 0.565, 0.592, w) * step(0.35, abs(n.x) + step(1.9, p.z));
		c = mix(c, vec4(0.62, 0.72, 0.03, 1.0), neon);
		if (flank) {
			c = mix(c, vec4(0.80, 0.80, 0.80, 1.0), lettering(0, q, vec2(0.15 * sign(p.x), 0.715), 0.20, dx, dy) * b);
		} else if (n.y > 0.7 && p.z < -1.0) {
			vec2 h = vec2(-p.x, p.z);
			c = mix(c, vec4(0.012, 0.055, 0.30, 1.0), lettering(0, h, vec2(0.0, -1.62), 0.17, dFdx(h), dFdy(h)));
		}
	} else if (livery >= 2) {
		vec3 bc = livery == 2 ? vec3(0.78, 0.045, 0.022) : vec3(0.66, 0.72, 0.05);
		vec3 tc = livery == 2 ? vec3(0.80) : vec3(0.02);
		float b = band(p.y, 0.735, 1.015, w) * step(0.35, abs(n.x) + step(2.0, p.z));
		float t = band(p.y, 1.70, 1.76, w) * step(0.35, abs(n.x)) * step(-0.2, p.z);
		c = vec4(bc, max(b, t));
		if (flank) {
			float l = lettering(livery - 1, q, vec2(-0.75 * sign(p.x), 0.875), 0.27, dx, dy) * b;
			l = max(l, lettering(3, q, vec2(-1.45 * sign(p.x), 1.42), 0.34, dx, dy));
			c = mix(c, vec4(p.y > 1.1 ? bc : tc, 1.0), l);
		}
	}
	return c;
}

void vertex() {
	mpos = VERTEX;
	mnrm = NORMAL;
	seed = car_seed + INSTANCE_CUSTOM.x;
	base = cc_coated(mix(paint, to_lin(COLOR.rgb), instance_paint));
	// Weiß und kräftiges Rot/Orange sind meist Unilacke
	float mx = max(base.r, max(base.g, base.b));
	float mn = min(base.r, min(base.g, base.b));
	metal_amt = flake * (1.0 - smoothstep(0.44, 0.56, mn)) * (1.0 - 0.75 * smoothstep(0.55, 0.85, (mx - mn) / max(mx, 0.01)) * step(base.b, base.r));
}

void fragment() {
	float ndv = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float px = length(VERTEX) * 0.0011;
	vec3 col = base;
	// Metallic: schräg gesehen dunkler (Flop), Flocken nur aus der Nähe sichtbar
	// Die Metallplättchen spiegeln breit ihre Umgebung: nach oben gewandte Flächen den Himmel, untere die Straße
	float up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
	float flop = mix(1.0, mix(0.55, 1.12, ndv) * mix(0.62, 1.18, smoothstep(-0.35, 0.85, up)), metal_amt);
	col *= flop;
	float fv = metal_amt * (1.0 - smoothstep(0.0006, 0.0022, px));
	if (fv > 0.01) {
		vec3 h = cc_hash3(floor(mpos * 900.0));
		col *= 1.0 + fv * (h.x - 0.45) * 0.45;
	}
	if (livery > 0) {
		vec4 f = foil(mpos, normalize(mnrm));
		col = mix(col, f.rgb, f.a);
	}
	if (damage_tint > 0.5) {
		col *= COLOR.rgb;
	}
	// Die Normale bleibt bis auf Regentropfen glatt: Godot rechnet Normalensprünge zwischen Bildpunkten in Rauheit um,
	// jede Welligkeit im Lack nähme ihm auf Abstand die scharfe Spiegelung
	float rough = coat;
	vec3 n = NORMAL;
	float g = cc_grime(mpos, normalize(mnrm), seed) * (1.0 - 0.45 * wetness);
	float w = wetness;
	if (w > 0.02) {
		vec3 an = abs(normalize(mnrm));
		vec2 q;
		vec3 ta;
		vec3 tb;
		if (an.y > 0.55) {
			q = mpos.xz; ta = vec3(1, 0, 0); tb = vec3(0, 0, 1);
		} else if (an.x > an.z) {
			q = mpos.zy * vec2(1.0, 0.6); ta = vec3(0, 0, 1); tb = vec3(0, 1, 0);
		} else {
			q = mpos.xy * vec2(1.0, 0.6); ta = vec3(1, 0, 0); tb = vec3(0, 1, 0);
		}
		vec3 d = cc_drops(q, px, w * 0.9, TIME);
		vec3 tilt = mat3(VIEW_MATRIX) * (MODEL_NORMAL_MATRIX * (ta * d.x + tb * d.y));
		n = normalize(n + tilt * 0.8);
		rough = mix(rough, min(coat, 0.03), w);
	}
	NORMAL = n;
	ALBEDO = mix(col, CC_DUST * mix(1.0, 0.55, wetness), g * 0.82);
	ROUGHNESS = mix(rough, mix(0.75, 0.32, wetness), smoothstep(0.07, 0.60, g));
	// Metallic wirft einen Teil der Umgebung gerichtet zurück, sonst wirkt Silber wie matte Grundierung
	METALLIC = 0.62 * metal_amt * (1.0 - smoothstep(0.07, 0.45, g));
	SPECULAR = 0.5;
	AO = mix(1.0, UV2.x, baked_ao);
	// Den Himmel spiegelt der glatte Klarlack aus Godots Umgebung, die Häuser gegenüber rechnet car_town()
	vec3 mirror = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, n), 0.0)).xyz;
	vec4 sky = own_sky > 0.0 ? car_sky(mirror) : car_town(mirror);
	sky.a *= smoothstep(0.35, 0.8, AO) * (1.0 - smoothstep(0.07, 0.35, g));
	vec3 f0 = mix(vec3(0.04), ALBEDO, METALLIC);
	EMISSION = sky.rgb * sky.a * (f0 + (1.0 - f0) * pow(max(1.0 - clamp(dot(n, VIEW), 0.0, 1.0), 0.0), 5.0));
	SPECULAR = 0.5 * (1.0 - sky.a);
	AO_LIGHT_AFFECT = 0.25;
}

float ggx(float nh, float a) {
	float a2 = a * a;
	float d = nh * nh * (a2 - 1.0) + 1.0;
	return a2 / (PI * d * d);
}

void light() {
	float nl = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	float nv = max(dot(NORMAL, VIEW), 1e-3);
	vec3 h = normalize(LIGHT + VIEW);
	float nh = clamp(dot(NORMAL, h), 0.0, 1.0);
	float lh = clamp(dot(LIGHT, h), 0.0, 1.0);
	float f = 0.04 + 0.96 * pow(max(1.0 - lh, 0.0), 5.0);
	vec3 rad = LIGHT_COLOR * ATTENUATION * nl;
	// Klarlack
	float a = max(ROUGHNESS * ROUGHNESS, 0.0035);
	float vis = 0.25 / max(mix(nl * nv, 1.0, a * 0.5), 1e-3);
	SPECULAR_LIGHT += rad * min(ggx(nh, a) * vis * f, 60.0) * SPECULAR_AMOUNT;
	// Farbschicht: Lambert, bei Metallic ein Teil als breiter Glanz in Lackfarbe
	float mt = metal_amt * (1.0 - smoothstep(0.1, 0.6, ROUGHNESS));
	DIFFUSE_LIGHT += rad / PI * (1.0 - f) * (1.0 - 0.55 * mt);
	DIFFUSE_LIGHT += rad * (1.0 - f) * mt * ggx(nh, 0.22) * 0.26;
	if (LIGHT_IS_DIRECTIONAL && road_gain.y > 0.0) {
		// Nur ohne SDFGI: Dort liefern SDFGI und SSR die Fahrbahn schon, zusammen war die Flanke doppelt so hell wie der Boden.
		// Besonnte Fahrbahn unter dem Horizont: Der Himmel zeigt dort bewusst fast schwarzen Boden, dunkle Autos hatten
		// deshalb Flanken ohne jede Zeichnung. Im Schatten bleibt nur ein Rest, die Straße daneben liegt meist auch darin.
		vec3 up = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
		float high = max(dot(LIGHT, up), 0.0);
		vec3 road = LIGHT_COLOR / PI * high * vec3(0.150, 0.149, 0.145) * mix(0.15, 1.0, ATTENUATION);
		float low = smoothstep(0.03 + ROUGHNESS, -0.12 - ROUGHNESS, dot(reflect(-VIEW, NORMAL), up));
		float fr = 0.04 + 0.96 * pow(max(1.0 - nv, 0.0), 5.0) * (1.0 - 0.7 * ROUGHNESS);
		SPECULAR_LIGHT += road * low * fr * SPECULAR_AMOUNT * road_gain.x;
		DIFFUSE_LIGHT += road * (0.5 - 0.5 * dot(NORMAL, up)) * (1.0 - fr) * road_gain.y;
	}
}
