shader_type spatial;
render_mode cull_disabled, unshaded;
// Schattenkörper der Pkw (84 Dreiecke, wirft nur Schatten): Lage der Ecken wie bei car_far.gdshader aus der Datentextur.
// Kurz vor dem Ende der Reichweite sinkt der Körper zum Boden, der Schatten zieht sich dadurch ein, statt zu verschwinden.
uniform sampler2D points : filter_nearest, repeat_disable;
uniform vec2 reach = vec2(48.0, 60.0);

void vertex() {
	int row = int(INSTANCE_CUSTOM.z + 0.5) * 2 + 1;
	VERTEX = texelFetch(points, ivec2(int(UV.x + 0.5), row), 0).xyz;
	// im Schattendurchgang ist die Kamera das Licht, gebraucht wird die Entfernung zum Betrachter
	float d = distance(MODEL_MATRIX[3].xyz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	float k = (1.0 - smoothstep(reach.x, reach.y, d)) * (1.0 - INSTANCE_CUSTOM.w);
	VERTEX = k < 0.02 ? vec3(0.0) : VERTEX * vec3(1.0, k, 1.0);
}
