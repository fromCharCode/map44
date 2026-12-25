shader_type spatial;
// Halb freiliegende Baumwurzeln im Erdstreifen (scripts/loebtau_burgk.gd). UV = (rundum, längs) wie an den Stämmen, COLOR.r = Höhe über der
// Erde von 0 bis 1: Unten ist die Wurzel mit Erde verklebt, oben von Schuhen blank getreten.

global uniform float wetness;

uniform sampler2DArray bark_col : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray bark_nrm : filter_linear_mipmap_anisotropic, repeat_enable;

void fragment() {
	vec3 rinde = texture(bark_col, vec3(UV, 0.0)).rgb;
	vec2 m = texture(bark_nrm, vec3(UV, 0.0)).xy * 2.0 - 1.0;
	float hell = dot(rinde, vec3(0.3, 0.6, 0.1));
	vec3 c = mix(vec3(0.052, 0.040, 0.028) * (0.7 + 2.0 * hell), mix(rinde * 0.55, vec3(hell) * vec3(0.78, 0.66, 0.52), 0.35), smoothstep(0.10, 0.75, COLOR.r));
	NORMAL_MAP = vec3(m * 0.5 + 0.5, 1.0);
	NORMAL_MAP_DEPTH = 0.7;
	ALBEDO = c * mix(1.0, 0.62, wetness);
	ROUGHNESS = mix(0.86, 0.45, wetness * 0.8);
	SPECULAR = 0.35;
	AO = mix(0.45, 1.0, smoothstep(0.0, 0.6, COLOR.r));
	AO_LIGHT_AFFECT = 0.4;
}
