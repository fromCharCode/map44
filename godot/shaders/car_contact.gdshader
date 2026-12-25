shader_type spatial;
render_mode blend_mul, cull_front, depth_draw_never, depth_test_disabled, specular_disabled, ambient_light_disabled, fog_disabled;
// Verdeckung der Straße unter und dicht neben einem Fahrzeug. Der Sonnenschatten allein genügt nicht: Im Schatten der Häuser, bei
// bedecktem Himmel und nachts gibt es keinen, und die Wagen schwebten. Gezeichnet wird ein flacher Kasten um den Wagenboden. Aus der
// Tiefe des Bildes folgt, welcher Punkt der Straße darin liegt, der Schatten sitzt deshalb auch auf Bordstein und Schräge auf.
// Ein MultiMesh darf Wagen verschiedener Bauart mischen: INSTANCE_CUSTOM.z = Zeile der Maße, .w = aufgelöst 0..1 (car_contact.gd).
const int ROWS = 32;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform vec4 foot[ROWS];                    // halbe Breite, vorderes Ende (z, negativ), hinteres Ende, Höhe des Bodens über der Straße
uniform vec4 axle[ROWS];                    // Vorderachse z, Hinterachse z, halbe Spur, halbe Reifenbreite
uniform vec2 reach = vec2(120.0, 150.0);    // m: voll bis, verschwunden ab
uniform float sun_share = 0.8;              // Anteil der Sonne am Licht auf offener Straße; ihn wirft der eigene Schatten des Wagens
uniform float strength = 1.0;

varying flat vec3 ox;
varying flat vec3 oy;
varying flat vec3 oz;
varying flat vec3 origin;
varying flat vec4 body;
varying flat vec4 wheels;
varying flat float fade;
varying float dark;

void vertex() {
	int row = clamp(int(INSTANCE_CUSTOM.z + 0.5), 0, ROWS - 1);
	body = foot[row];
	wheels = axle[row];
	float d = distance(MODEL_MATRIX[3].xyz, CAMERA_POSITION_WORLD);
	// umgestürzte und fliegende Wagen haben keinen Boden über der Straße
	fade = strength * (1.0 - INSTANCE_CUSTOM.w) * (1.0 - smoothstep(reach.x, reach.y, d)) * smoothstep(0.55, 0.90, MODEL_MATRIX[1].y);
	mat4 mv = VIEW_MATRIX * MODEL_MATRIX;
	ox = mv[0].xyz;
	oy = mv[1].xyz;
	oz = mv[2].xyz;
	origin = mv[3].xyz;
	VERTEX = vec3(VERTEX.x * (body.x + 0.55), mix(-0.35, 0.14, VERTEX.y * 0.5 + 0.5), mix(body.y - 0.55, body.z + 0.55, VERTEX.z * 0.5 + 0.5));
	if (fade <= 0.004) {
		VERTEX = vec3(0.0);
	}
}

// Anteil des Himmels, den ein Rechteck in Höhe 1 über dem Punkt verdeckt, je Ecke (Raumwinkel mit Kosinus gewichtet)
float corner(vec2 e) {
	vec2 s = sqrt(1.0 + e * e);
	return (e.x / s.x * atan(e.y / s.x) + e.y / s.y * atan(e.x / s.y)) / TAU;
}

void fragment() {
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, textureLod(depth_tex, SCREEN_UV, 0.0).r, 1.0);
	v.xyz /= v.w;
	vec3 g = v.xyz - origin;
	vec3 p = vec3(dot(g, ox), dot(g, oy), dot(g, oz));
	vec2 off = max(vec2(abs(p.x) - body.x, max(body.y - p.z, p.z - body.z)), vec2(0.0));
	float side = length(off);
	if (side > 0.55 || p.y < -0.35 || p.y > 0.14) {
		discard;
	}
	// Wagenboden als Platte über der Straße
	float h = max(body.w - p.y, 0.06);
	vec4 e = vec4(body.x + p.x, body.x - p.x, p.z - body.y, body.z - p.z) / h;
	float occ = min(corner(e.xz) + corner(e.xw) + corner(e.yz) + corner(e.yw), 0.95);
	// daneben verdeckt die Flanke den Himmel, der Lack wirft einen Teil zurück
	float edge = 1.0 - side / 0.55;
	occ = max(occ, 0.28 * (1.0 - side / sqrt(side * side + 1.0))) * edge * edge * (3.0 - 2.0 * edge);
	// am dunkelsten ist es, wo der Reifen aufsteht
	float ax = max(abs(abs(p.x) - wheels.z) - wheels.w, 0.0);
	float az = min(abs(p.z - wheels.x), abs(p.z - wheels.y));
	float tire = (1.0 - smoothstep(0.0, 0.17, ax)) * (1.0 - smoothstep(0.08, 0.32, az));
	occ = 1.0 - (1.0 - occ) * (1.0 - 0.85 * tire);
	// nur die Straße selbst: am Reifen und am Blech läuft der Schatten nach wenigen Zentimetern aus
	dark = occ * fade * (1.0 - smoothstep(0.05, 0.14, p.y)) * smoothstep(-0.35, -0.22, p.y);
	LIGHT_VERTEX = v.xyz;
	NORMAL = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
	ALBEDO = vec3(1.0);
	ROUGHNESS = 1.0;
	EMISSION = vec3(1.0 - dark);
}

void light() {
	// Verdeckt wird nur das Himmelslicht. Wo die Sonne hinkommt, bleibt ihr Anteil stehen, sonst läge ein grauer Saum um den Wagen
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += vec3(dark * sun_share * ATTENUATION);
	}
}
