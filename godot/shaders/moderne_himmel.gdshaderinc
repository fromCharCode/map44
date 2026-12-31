// Himmel in den Scheiben der modernen Bauten. Mit SDFGI spiegeln durchsichtige Flächen nur die groben Lichtsonden, darin fehlt der Himmel:
// Der Glasturm der Manufaktur kam auf ein Sechstel der Helligkeit im Foto und wirkte unverglast. Deshalb wird der Himmel hier selbst
// abgefragt, aus denselben Tafeln wie beim Autoglas (scripts/car_sky.gd): klarer Himmel als kleine Tafel, Wolken aus der Wolkenkarte.
// Fehlen die Tafeln (himmel = 0), bleibt es bei Godots Spiegelung.
global uniform vec4 cloud_state;
global uniform vec4 cloud_drift;
uniform sampler2DArray cloud_map : filter_linear, repeat_disable;
uniform sampler2D sky_dome : filter_linear, repeat_enable, hint_default_black;     // x Himmelsrichtung, y Wurzel aus dem Sinus der Höhe
uniform float himmel = 0.0;

vec4 mhi_wolke(vec3 dir, vec2 drift, float ebene) {
	// Schnitt mit der Kugelschale in 1,65 km Höhe wie cloud_at() in sky.gdshader
	float m = 6371.12 * dir.y;
	float d = 19497.0 / (m + sqrt(m * m + 19497.0));
	vec3 p = vec3(dir.x * d + drift.x, dir.y * d, dir.z * d + drift.y);
	p.xz /= abs(p.x) + abs(p.y) + abs(p.z);
	return textureLod(cloud_map, vec3(vec2(p.x + p.z, p.x - p.z) * 0.5 + 0.5, ebene), 0.0);
}

// Leuchtdichte des Himmels in Richtung dir (Welt); unter dem Horizont gilt der Dunst am Horizont
vec3 mhi_himmel(vec3 dir) {
	vec3 col = textureLod(sky_dome, vec2(atan(dir.x, dir.z) / TAU + 0.03125, (sqrt(max(dir.y, 0.0)) * 4.0 + 0.5) / 5.0), 0.0).rgb;
	if (cloud_state.w > 0.5) {
		vec3 cd = normalize(vec3(dir.x, max(dir.y, 0.022), dir.z));
		vec4 cl = mix(mhi_wolke(cd, cloud_drift.xy, cloud_state.x), mhi_wolke(cd, cloud_drift.zw, cloud_state.y), cloud_state.z);
		col = col * cl.a + cl.rgb;
	}
	return col;
}

// Glanz der Sonne auf glattem Glas. Eigene Lichtrechnung, weil SPECULAR die Umgebungsspiegelung mit abschaltet.
// Die Breite entspricht den leicht welligen Tafeln, sonst blitzt nur ab und zu ein einzelner Bildpunkt auf
float mhi_glanz(vec3 n, vec3 v, vec3 l, float f0) {
	float nl = clamp(dot(n, l), 0.0, 1.0);
	float nv = max(dot(n, v), 0.02);
	vec3 h = normalize(l + v);
	float nh = clamp(dot(n, h), 0.0, 1.0);
	float f = f0 + (1.0 - f0) * pow(max(1.0 - clamp(dot(l, h), 0.0, 1.0), 0.0), 5.0);
	const float a2 = 0.00002;
	float d = nh * nh * (a2 - 1.0) + 1.0;
	return min(a2 / (PI * d * d) * 0.25 / max(nl * nv, 0.02) * f, 40.0) * nl;
}
