shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Wandbilder der Bahnbögengalerie: Lackfarbe auf Putz. Die Bilder liegen entzerrt in zwei Atlanten (tools/blender/presse/fotos.py), die UV zeigen
// schon auf ihr Feld. Der Schatten des Bogens steckt zum Teil im Foto, deshalb dunkelt COLOR.r am Rand nur wenig ab.
global uniform float wetness;
global uniform float night;

uniform sampler2D bilder : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D korn_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 masstab = vec2(30.3, 29.0);          // Meter über den ganzen Atlas
uniform float deckung = 0.92;                     // Lack auf Putz bleibt unter dem Weiß der Vorlage

varying vec3 v_n;
varying vec3 v_w;

void vertex() {
	v_n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 n = normalize(v_n);
	vec3 t = normalize(vec3(n.z, 0.0001, -n.x));
	vec3 col = texture(bilder, UV).rgb;
	// Die Laternen stehen dicht vor der Wand, und die Belichtung richtet sich nachts nach der dunklen Umgebung: Ohne Abzug bleichen die Farben aus
	col = mix(col, pow(col, vec3(1.25)) * 0.60, night);
	vec2 m = UV * masstab;
	vec2 k = texture(korn_tex, m * 0.9).xy * 2.0 - 1.0;
	float nah = 1.0 - smoothstep(12.0, 50.0, length(v_w - CAMERA_POSITION_WORLD));
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(n + (t * k.x + vec3(0.0, k.y, 0.0)) * 0.45 * nah), 0.0)).xyz);
	float schmutz = mix(1.0, 0.86, clamp(k.x * 0.5 + 0.5, 0.0, 1.0) * nah);
	ALBEDO = col * (deckung * schmutz * mix(1.0, 0.76, wetness) * mix(0.70, 1.0, COLOR.r));
	ROUGHNESS = mix(0.66, 0.34, wetness);
	SPECULAR = 0.4;
	AO = COLOR.r;
}
