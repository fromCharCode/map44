shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Bossiertes Wechselmauerwerk aus rötlichem Naturstein mit hellen, leicht vorstehenden Mörtelfugen (Pfeiler und Widerlager
// der Autobahnbrücke A 4). UV in Metern, UV2 = (unter Oberkante, über Fuß), COLOR = (Verdeckung, Bauart, Breite, im
// Wasser) wie bei bridge_stone.gdshader. Bauart 9 ist das ausgemauerte Mittelfeld der Pfeiler.

#include "res://shaders/eb_bossage.gdshaderinc"

global uniform float wetness;

uniform sampler2D face_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float tile_m = 2.0;
// lineare Albedowerte, nach Fotos von 2019 und 2025
uniform vec3 stone_col = vec3(0.225, 0.128, 0.104);
uniform vec3 warm_col = vec3(0.262, 0.142, 0.104);
uniform vec3 grey_col = vec3(0.190, 0.140, 0.125);
uniform vec3 mortar_col = vec3(0.330, 0.265, 0.225);
uniform vec3 panel_col = vec3(0.165, 0.120, 0.108);

const vec3 FACE_MEAN = vec3(0.63, 0.352, 0.171);

void fragment() {
	vec2 uv = UV;
	float below = max(UV2.x, 0.0);
	float above = UV2.y;
	bool panel = int(COLOR.g * 16.0 + 0.5) == 9;
	vec2 dx = dFdx(uv);
	vec2 dy = dFdy(uv);
	float px = max(max(length(dx), length(dy)), 1e-4);
	vec2 id;
	vec4 e;
	if (panel) {
		e = bs_panel(uv, id);
	} else {
		e = bs_stones(uv, id);
	}
	float ed = min(min(e.x, e.y), min(e.z, e.w));
	float jw = panel ? 0.006 : 0.012;
	// unter einem Bildpunkt Fugenbreite bleibt der mittlere Farbanteil stehen
	float joint = (1.0 - smoothstep(jw - 0.002, jw + max(px, 0.004), ed)) * clamp(jw * 2.4 / px, 0.0, 1.0);
	float h1 = bs_hash(id + 7.3);
	float h2 = bs_hash(id + 31.7);
	float h3 = bs_hash(id + 63.1);

	// je Stein ein anderer Ausschnitt der Bruchfläche, davon nur Helligkeit und Relief
	vec2 tuv = uv / tile_m + vec2(h1, h2) * 5.0;
	float grain = dot(textureGrad(face_albedo, tuv, dx / tile_m, dy / tile_m).rgb / FACE_MEAN, vec3(0.3, 0.45, 0.25));
	vec3 fn = textureGrad(face_normal, tuv, dx / tile_m, dy / tile_m).rgb * 2.0 - 1.0;
	float rough = textureGrad(face_rough, tuv, dx / tile_m, dy / tile_m).r;

	vec3 col = mix(stone_col, h2 > 0.5 ? warm_col : grey_col, h1 * h1 * 0.9);
	if (panel) {
		col = panel_col;
	}
	col *= mix(0.80, 1.22, h3) * mix(0.72, 1.28, clamp(grain * 0.5, 0.0, 1.0));
	float cloud = bs_noise(uv * vec2(0.23, 0.35) + 3.0) + bs_noise(uv * vec2(0.9, 1.3) + 9.0) * 0.5;
	col *= 1.0 + cloud * 0.22;
	// Unterkante der Bosse liegt im eigenen Schatten
	float lip = (1.0 - smoothstep(0.0, 0.07, e.z - jw)) * (1.0 - joint) * clamp(0.05 / px, 0.0, 1.0);
	col *= 1.0 - lip * (panel ? 0.15 : 0.34);
	vec3 jcol = panel ? panel_col * 0.42 : mortar_col * (0.92 + cloud * 0.30);
	col = mix(col, jcol, joint * 0.9);
	// Läufer unter dem Betonkopf, Schmutz und Bewuchs am Fuß
	float run = smoothstep(0.12, 0.55, bs_noise(vec2(uv.x * 2.1, uv.y * 0.14 + 4.0))) * exp(-below * 0.45);
	col *= 1.0 - run * 0.34;
	float foot = exp(-max(above, 0.0) * 2.6);
	col = mix(col, vec3(0.095, 0.078, 0.058), foot * (0.35 + 0.4 * clamp(cloud + 0.4, 0.0, 1.0)));

	float w = clamp(wetness * 0.55 * (0.7 + 0.6 * run), 0.0, 1.0);
	ALBEDO = col * mix(1.0, 0.58, w);
	ROUGHNESS = clamp(mix(mix(0.80, 1.0, rough), 0.36, w * 0.85), 0.2, 1.0);
	SPECULAR = mix(0.32, 0.5, w);
	AO = COLOR.r * (1.0 - 0.3 * lip);
	AO_LIGHT_AFFECT = 0.25;
	vec2 g = bs_relief(uv, e, id, px, panel ? 0.35 : 1.0) * (1.0 - joint * 0.8);
	g += fn.xy * 0.55 * clamp(0.05 / px, 0.15, 1.0);
	NORMAL = normalize(NORMAL + TANGENT * g.x + BINORMAL * g.y);
}
