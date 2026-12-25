shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, cull_disabled, fog_disabled, skip_vertex_transform;

// Lichtpunkte, die man kilometerweit sieht: Hindernisfeuer des Fernsehturms und Laternen am Elbhang. Ein Quadrat je Licht, immer zur
// Kamera gedreht und nie kleiner als ein paar Bildpunkte, sonst flimmert es. Tiefe wie in moderne_weitsicht.gdshader.
//   INSTANCE_CUSTOM: rgb = Lichtfarbe mal Stärke, a = Halbmesser des Leuchtkörpers in Metern

uniform float an = 0.0;                     // 0 am Tag, 1 bei Nacht
uniform float dunst = 0.00017;
const float NAH = 2600.0;
const float RAUM = 1200.0;

varying vec3 v_farbe;
varying vec2 v_q;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	vec3 r = w - CAMERA_POSITION_WORLD;
	float l0 = max(length(r), 0.01);
	float d = max(l0 - NAH, 0.0);
	float l = min(l0, NAH) + RAUM * d / (d + 4000.0);
	float px = 2.0 / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);      // Winkel eines Bildpunkts
	float gr = max(INSTANCE_CUSTOM.a * 2.6 / l0, 2.2 * px);                 // Halbmesser des Scheins als Winkel
	vec3 v = (VIEW_MATRIX * vec4(CAMERA_POSITION_WORLD + r * (l / l0), 1.0)).xyz;
	v_q = VERTEX.xy * 2.0;
	// ein kleines Stück zur Kamera hin, damit der Halter den Schein nicht abschneidet
	VERTEX = v * (1.0 - min(0.4 / l0, 0.5)) + vec3(v_q * gr * l, 0.0);
	v_farbe = INSTANCE_CUSTOM.rgb * exp(-dunst * l0) * an;
}

void fragment() {
	float q = dot(v_q, v_q);
	float k = exp(-q * 5.0) * smoothstep(1.0, 0.6, q);
	ALBEDO = v_farbe * k;
}
