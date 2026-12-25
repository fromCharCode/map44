shader_type spatial;
render_mode unshaded, shadows_disabled, cull_back;
// Innen- und Außenspiegel aus Fahrersicht. Ein echtes Spiegelbild bräuchte einen zweiten Durchgang der ganzen Stadt;
// ein Metallspiegel ohne Umgebungssonde zeigte nur schwarzen Boden. Hier wird der gespiegelte Sehstrahl an der Querachse
// des Wagens nach vorn geklappt und das Bild der Straße voraus benutzt, leicht unscharf: Straßenschlucht, Himmel und
// Lichter stimmen in Farbe, Helligkeit und Perspektive. Die Normalen der Außenspiegel richtet car_cockpit.gd aus.
uniform sampler2D screen : hint_screen_texture, filter_linear_mipmap, repeat_disable;
uniform sampler2D depth_map : hint_depth_texture, filter_nearest, repeat_disable;
uniform float clear_dist = 3.5;            // näher liegt nur das Cockpit selbst
// Eigener Wagen im Außenspiegel: halbe Breite, Gürtellinie, halbe Breite der Scheiben, Heck (m). x = 0: Innenspiegel
uniform vec4 flank = vec4(0.0);
uniform vec3 paint : source_color = vec3(0.5);

varying flat vec3 car_x;
varying flat vec3 car_y;
varying flat vec3 car_z;
varying vec3 at;                           // Ort auf dem Glas in Fahrzeugkoordinaten

void vertex() {
	car_x = normalize(MODEL_MATRIX[0].xyz);
	car_y = normalize(MODEL_MATRIX[1].xyz);
	car_z = normalize(MODEL_MATRIX[2].xyz);
	at = VERTEX;
}

float far_away(vec2 uv, mat4 inv_p) {
	vec4 p = inv_p * vec4(uv * 2.0 - 1.0, texture(depth_map, uv).r, 1.0);
	return smoothstep(clear_dist * 0.7, clear_dist, -p.z / p.w);
}

void fragment() {
	vec3 v = normalize(VERTEX);
	vec3 r = (INV_VIEW_MATRIX * vec4(reflect(v, NORMAL), 0.0)).xyz;
	vec3 l = vec3(dot(r, car_x), dot(r, car_y), dot(r, car_z));
	// Winkel gegen die Fahrzeugachse; nach unten gestaucht, weil dort im Bild voraus schon die eigene Haube liegt
	float az = clamp(atan(l.x, l.z), -0.6, 0.6);
	float el = asin(clamp(l.y, -1.0, 1.0));
	el = el < 0.0 ? -0.10 * (1.0 - exp(el / 0.10)) : el * 0.8;
	// Dreht der Fahrer den Kopf zum Spiegel, läge die Straße voraus außerhalb des Bildes: Bildausschnitt mitnehmen
	vec3 f = -INV_VIEW_MATRIX[2].xyz;
	float look = atan(dot(f, car_x), -dot(f, car_z));
	float lim = max(atan(1.0 / PROJECTION_MATRIX[0][0]) - 0.45, 0.05);
	float s = az + look - clamp(look, -lim, lim);
	vec3 w = car_x * (sin(s) * cos(el)) + car_y * sin(el) - car_z * (cos(s) * cos(el));
	vec4 c = PROJECTION_MATRIX * vec4((VIEW_MATRIX * vec4(w, 0.0)).xyz * 60.0, 1.0);
	vec2 uv = c.xy / max(c.w, 1e-3) * 0.5 + 0.5;
	// Ersatzfarben für verdeckte Stellen: Himmel oben, Straße unten, beides aus dem unscharfen Gesamtbild
	vec3 mean = textureLod(screen, vec2(0.5, 0.30), 7.0).rgb;
	vec3 col = mean * mix(0.45, 1.15, smoothstep(-0.05, 0.12, el));
	vec2 q = clamp(uv, vec2(0.03), vec2(0.97));
	float ok = c.w > 0.0 ? 1.0 - smoothstep(0.0, 0.10, length(uv - q)) : 0.0;
	ok *= far_away(q, INV_PROJECTION_MATRIX);
	col = mix(col, textureLod(screen, q, 1.5).rgb, ok);
	if (flank.x > 0.0) {
		// Die eigene Wagenseite am inneren Rand gibt dem Bild den Bezug, ohne sie wirkt es wie ein Aufkleber
		float ax = abs(at.x);
		float inward = -l.x * sign(at.x);
		float fall = max(-l.y, 1e-4);
		float t_body = max(max(ax - flank.x, 0.0) / max(inward, 1e-4), max(at.y - flank.y, 0.0) / fall);
		float t_glass = max(ax - flank.z, 0.0) / max(inward, 1e-4);
		float z_body = at.z + l.z * t_body;
		float y_body = at.y + l.y * t_body;
		float y_glass = at.y + l.y * t_glass;
		float hit_body = (1.0 - smoothstep(flank.w - 0.12, flank.w, z_body)) * step(ax - inward * t_body, flank.x + 0.005);
		float hit_glass = (1.0 - smoothstep(flank.w - 0.85, flank.w - 0.65, at.z + l.z * t_glass)) * step(flank.y, y_glass) * step(y_glass, 1.38);
		vec3 side = mean * (paint * mix(0.45, 1.0, smoothstep(0.35, flank.y, y_body)) + 0.06);
		col = mix(col, side, hit_body);
		col = mix(col, mean * 0.30, hit_glass * step(t_glass, t_body));
	}
	// leicht getöntes Glas, am Rand abgedunkelt
	ALBEDO = col * vec3(0.74, 0.77, 0.79);
}
