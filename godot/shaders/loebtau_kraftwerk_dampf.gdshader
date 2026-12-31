shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_lambert, specular_disabled, shadows_disabled, world_vertex_coords;

// Dampffahne über Kühlturm und Schornsteinen: wenige große Karten, die im Vertexschritt aufsteigen, wachsen und mit dem Wind abtreiben.
// Kein Skript je Bild, keine Schatten. INSTANCE_CUSTOM: x Phase, y Drehung, z Größe, w Helligkeit der Quelle bei Nacht

global uniform float night;

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform float dauer = 26.0;                          // Lebenszeit einer Wolke in Sekunden
uniform float hoehe = 62.0;                          // Aufstieg über die Lebenszeit
uniform vec2 wind = vec2(34.0, -30.0);               // Abtrieb in Metern
uniform vec2 weite = vec2(9.0, 30.0);                // Halbmesser am Anfang und am Ende
uniform float dichte = 0.55;

varying flat vec4 v_c;
varying float v_t;
varying vec2 v_r;                                    // Drehung der Karte, damit die Wölbung zur Sonne passt

void vertex() {
	float t = fract(TIME / dauer + INSTANCE_CUSTOM.x);
	v_t = t;
	v_c = INSTANCE_CUSTOM;
	float g = mix(weite.x, weite.y, pow(max(t, 0.0), 0.7)) * INSTANCE_CUSTOM.z;
	vec3 m = MODEL_MATRIX[3].xyz + vec3(wind.x * t * t, hoehe * pow(max(t, 0.0), 0.8), wind.y * t * t);
	vec3 zu = CAMERA_POSITION_WORLD - m;
	zu /= max(length(zu), 0.01);
	vec3 re = normalize(cross(vec3(0.0, 1.0, 0.0), zu) + vec3(1e-4, 0.0, 0.0));
	vec3 ob = cross(zu, re);
	float a = INSTANCE_CUSTOM.y + t * 0.9 * (INSTANCE_CUSTOM.z - 1.0) * 4.0;
	vec2 e = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * (UV * 2.0 - 1.0);
	v_r = vec2(cos(a), sin(a));
	VERTEX = m + (re * e.x + ob * e.y) * g;
	NORMAL = zu;
}

void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	float r = length(q);
	vec2 u = UV * 0.42 + v_c.yx * 1.7;
	float n = texture(noise_tex, u + vec2(0.0, v_t * 0.10)).r * 0.65 + texture(noise_tex, u * 2.7 - vec2(v_t * 0.13, 0.0)).r * 0.35;
	float form = smoothstep(1.0, 0.15, r + (0.5 - n) * 1.1);
	float zeit = smoothstep(0.0, 0.05, v_t) * pow(max(1.0 - v_t, 0.0), 1.5);
	// Ballen wölben sich zum Betrachter, das Rauschen gibt ihnen Zeichnung. Licht und Dämmerung kommen damit aus der Szene
	vec2 k = (q - (n - 0.5) * vec2(1.6, 1.1)) * 0.9;
	NORMAL = normalize(vec3(v_r.x * k.x - v_r.y * k.y, v_r.y * k.x + v_r.x * k.y, 0.75));
	ALBEDO = vec3(0.84, 0.85, 0.86) * (0.82 + 0.30 * n);
	BACKLIGHT = vec3(0.42);
	ROUGHNESS = 1.0;
	// über den angestrahlten Schornsteinen leuchtet der Dampf nachts mit
	EMISSION = vec3(0.10, 0.11, 0.115) * v_c.w * (1.0 - v_t) * smoothstep(0.25, 0.8, night);
	ALPHA = clamp(form * zeit * dichte, 0.0, 1.0);
}
