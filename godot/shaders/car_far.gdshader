shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
// Fernstufe der Pkw: eine Hülle mit 270 Dreiecken für alle Modelle. Die Lage der Ecken steht je Modell in einer Zeile der
// Datentextur „points“, Teile und Normalen kommen aus vier Ansichten im Atlas (tools/cars/stages.py). Ein MultiMesh zeichnet
// dadurch alle Modelle einer Kachelzelle auf einmal. UV.x = Nummer der Ecke, UV.y = Ansicht (0 rechts, 1 links, 2 oben, 3 Bug,
// 4 Heck, 5 dunkler Fleck am Boden, er ersetzt hier Schatten und Umgebungsverdeckung).
#include "res://shaders/car_stage.gdshaderinc"

uniform sampler2D points : filter_nearest, repeat_disable;
uniform sampler2D colors : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D surface : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float spot = 0.72;                 // Stärke des Bodenflecks

varying vec3 mpos;
varying flat vec3 ax;
varying flat vec3 ay;
varying flat float face;
varying flat vec2 cell;
varying flat vec3 ext;
varying float pk;

void vertex() {
	int row = int(INSTANCE_CUSTOM.z + 0.5);
	face = floor(UV.y + 0.5);
	VERTEX = texelFetch(points, ivec2(int(UV.x + 0.5), row * 2), 0).xyz;
	mpos = VERTEX;
	cell = vec2(float(row % 4) * 256.0, float(row / 4) * 288.0);
	ext = vec3(0.0);
	if (face > 4.5) {
		vec3 c = texelFetch(points, ivec2(0, row * 2), 0).xyz;
		ext = vec3(c.x, c.z, texelFetch(points, ivec2(1, row * 2), 0).z);
	}
	base = st_paint(COLOR.rgb);
	metal_amt = st_metallic(base);
	seed = INSTANCE_CUSTOM.x;
	state = INSTANCE_CUSTOM.y;
	ax = normalize((MODELVIEW_MATRIX * vec4(1.0, 0.0, 0.0, 0.0)).xyz);
	ay = normalize((MODELVIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	NORMAL = face > 4.5 || (face > 1.5 && face < 2.5) ? vec3(0.0, 1.0, 0.0) : face < 0.5 ? vec3(1.0, 0.0, 0.0) : face < 1.5 ? vec3(-1.0, 0.0, 0.0)
			: vec3(0.0, 0.0, face < 3.5 ? -1.0 : 1.0);
	vis = st_vis(distance(MODEL_MATRIX[3].xyz, CAMERA_POSITION_WORLD), INSTANCE_CUSTOM.w);
	if (vis.x >= 1.0 || vis.y <= 0.0) {
		VERTEX = vec3(0.0);
	}
}

void fragment() {
	float h = st_dither(FRAGCOORD.xy);
	if (h < vis.x || h >= vis.y) {
		discard;
	}
	int f = int(face + 0.5);
	vec3 col = vec3(0.0);
	vec3 glow = vec3(0.0);
	float rough = 1.0;
	float metal = 0.0;
	float paint = 0.0;
	if (f == 5) {
		// Halbschatten unter dem Wagen: am Blech dicht, nach 22 cm verschwunden
		vec2 mid = vec2(0.0, 0.5 * (ext.y + ext.z));
		vec2 q = abs(mpos.xz - mid) - vec2(ext.x - 0.34, 0.5 * (ext.z - ext.y) - 0.34);
		float a = 1.0 - clamp(length(max(q, vec2(0.0))) / 0.34, 0.0, 1.0);
		if (st_dither(FRAGCOORD.yx + vec2(37.0, 11.0)) >= spot * a * a * (3.0 - 2.0 * a)) {
			discard;
		}
		SPECULAR = 0.0;
	} else {
		vec3 p = mpos;
		vec2 uv;
		if (f <= 1) {
			uv = vec2((p.z + 2.66667) * 48.0, 96.0 - clamp(p.y, 0.012, 1.985) * 48.0);
		} else if (f == 2) {
			uv = vec2((p.z + 2.66667) * 48.0, 144.0 + clamp(p.x, -0.985, 0.985) * 48.0);
		} else {
			uv = vec2((f == 3 ? 48.0 : 144.0) + clamp(p.x, -0.985, 0.985) * 48.0, 288.0 - clamp(p.y, 0.012, 1.985) * 48.0);
		}
		uv = (uv + cell) / 1024.0;
		vec4 c = texture(colors, uv);
		vec4 s = texture(surface, uv);
		if (s.a < 0.25) {
			discard;                                             // Luft zwischen den Rädern
		}
		vec2 e = s.rg * 2.0 - 1.0;
		float w = sqrt(max(1.0 - dot(e, e), 0.02));
		vec3 n = f <= 1 ? vec3(f == 0 ? w : -w, e.y, e.x) : f == 2 ? vec3(e.x, w, e.y) : vec3(e, f == 3 ? -w : w);
		n = normalize(n);
		NORMAL = normalize(ax * n.x + ay * n.y + cross(ax, ay) * n.z);
		float ndv = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
		float up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
		float g = st_grime(p, n, seed, length(VERTEX) * 0.0011) * (1.0 - 0.45 * wetness);
		float glass = smoothstep(0.96, 1.0, s.b) * (1.0 - c.a);
		g *= 1.0 - glass;
		paint = c.a;
		col = c.rgb + base * st_flop(ndv, up, metal_amt) * c.a;
		col = mix(col, CC_DUST * mix(1.0, 0.55, wetness), g * 0.8);
		rough = mix(1.0 - s.b, mix(0.75, 0.32, wetness), smoothstep(0.07, 0.60, g));
		rough = mix(rough, min(rough, 0.22), wetness * 0.7);
		metal = 0.62 * metal_amt * paint * (1.0 - smoothstep(0.07, 0.45, g));
		float lamp = clamp(s.a * 2.0 - 1.0, 0.0, 1.0);
		if (lamp > 0.02 && state > 0.5) {
			int st = int(state + 0.5);
			float to_eye = dot(VIEW, -cross(ax, ay));
			if (p.z < 0.0) {
				glow = st_lamp(0, p.x, st, to_eye, ndv, night, TIME) * 0.6 + st_lamp(4, p.x, st, to_eye, ndv, night, TIME) * 0.4;
			} else {
				glow = st_lamp(2, p.x, st, to_eye, ndv, night, TIME) * 0.7 + st_lamp(3, p.x, st, to_eye, ndv, night, TIME) * 0.5;
			}
			glow += st_lamp(1, p.x, st, to_eye, ndv, night, TIME) * smoothstep(0.60, 0.74, abs(p.x)) * 0.8;
			glow *= lamp;
		}
	}
	pk = paint;
	ALBEDO = col;
	EMISSION = glow;
	ROUGHNESS = clamp(rough, 0.04, 1.0);
	METALLIC = metal;
}

#include "res://shaders/car_stage_light.gdshaderinc"
