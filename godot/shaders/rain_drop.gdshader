shader_type spatial;
// Regentropfen als kurzer Bewegungsstrich. Er leuchtet nicht selbst, sondern streut vorhandenes Licht: Himmel bei Tag,
// Laternen und Scheinwerfer bei Nacht, im Gegenlicht am stärksten.
render_mode blend_mix, depth_draw_never, cull_disabled, shadows_disabled, specular_disabled;
uniform float width = 0.0045;          // Breite in Metern
uniform float strength = 0.55;         // Deckkraft bei voller Breite
uniform int zonen = 0;                 // überdachte Kästen in der Nähe (env_manager.gd: _trocken), je drei Zeilen Welt -> Einheitswürfel
uniform vec4 zone_x[4];
uniform vec4 zone_y[4];
uniform vec4 zone_z[4];
varying float v_alpha;

void vertex() {
	vec3 cam = (INV_VIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	vec3 wpos = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float dist = distance(cam, wpos);
	// nie schmaler als ein Bildpunkt (sonst flimmert es), dafür entsprechend durchsichtiger
	float px = dist * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
	float w = max(width, px * 1.15);
	float rnd = fract(sin(float(INSTANCE_ID) * 12.9898) * 43758.5453);
	v_alpha = strength * width / w * (0.55 + 0.45 * rnd) * smoothstep(1.2, 3.5, dist) * (1.0 - smoothstep(15.0, 20.0, dist));
	for (int i = 0; i < zonen; i++) {
		vec4 p = vec4(wpos, 1.0);
		vec3 q = abs(vec3(dot(zone_x[i], p), dot(zone_y[i], p), dot(zone_z[i], p)));
		if (max(q.x, max(q.y, q.z)) < 0.5) {
			w = 0.0;                          // unter einem Dach: kein Tropfen
		}
	}
	// zylindrisches Billboard um die Hochachse
	vec3 to_cam = normalize(vec3(cam.x - wpos.x, 0.0001, cam.z - wpos.z));
	vec3 right = normalize(cross(vec3(0.0, 1.0, 0.0), to_cam));
	float len = 0.55 + 0.6 * fract(rnd * 7.31);
	vec3 world = wpos + right * (UV.x - 0.5) * w + vec3(0.02, 1.0, 0.01) * VERTEX.y * len;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(world, 1.0)).xyz;
	NORMAL = vec3(0.0, 1.0, 0.0);
}

void fragment() {
	ALBEDO = vec3(0.62, 0.65, 0.68);
	ROUGHNESS = 1.0;
	ALPHA = v_alpha * smoothstep(0.0, 0.25, UV.y) * smoothstep(1.0, 0.6, UV.y);
}

void light() {
	float gegen = max(dot(-LIGHT, VIEW), 0.0);
	gegen *= gegen;
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * (0.05 + 0.75 * gegen * gegen);
}
