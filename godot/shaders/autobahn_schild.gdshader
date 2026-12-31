shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Vorderseiten der Autobahntafeln aus einem Atlas (tools/autobahn_bilder.py). COLOR.r = 1: LED-Anzeige (leuchtet selbst).
// COLOR.g = 1: Wechselverkehrszeichen, zeigt je nach Verkehr und Nässe ein anderes Feld des Atlas oder bleibt dunkel (AutobahnTempo.shown).
// Reflexfolie RA2/RA3: wirft Licht zur Quelle zurück. Wer am Steuer sitzt, ist nah an den eigenen Scheinwerfern, deshalb
// zählt der Winkel zwischen Licht- und Blickrichtung. Am Tag bleibt die Folie eine gewöhnliche matte Fläche.
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float folie = 7.0;          // Verstärkung im Scheinwerferkegel
uniform float streulicht = 0.075;   // Abblendlicht reicht nur gestreut über die Hell-Dunkel-Grenze zu hohen Tafeln
uniform vec2 wechsel = vec2(0.0);   // Versatz im Atlas vom Feld „120“ zum gezeigten Feld
uniform float wechsel_an = 1.0;     // 0 = Anzeige dunkel, kein Limit
global uniform float night;
varying float schalt;
varying float led;
varying float nah;

void vertex() {
	led = COLOR.r;
	schalt = COLOR.g;
	UV += wechsel * step(0.5, COLOR.g);
	nah = 1.0 - smoothstep(60.0, 260.0, distance(CAMERA_POSITION_WORLD, (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz));
}

void fragment() {
	vec3 t = texture(atlas, UV).rgb * mix(1.0, wechsel_an, step(0.5, schalt));
	ALBEDO = mix(t, vec3(0.012), led);
	ROUGHNESS = mix(0.42, 0.25, led);
	SPECULAR = 0.35;
	METALLIC = 0.0;
	// LED: tagsüber gegen die Sonne lesbar, nachts zurückgeregelt
	vec3 e = led * t * smoothstep(0.02, 0.12, max(t.r, t.g)) * mix(9.0, 0.5, night);
	// gestreutes Fernlicht des eigenen Wagens, nur für Betrachter vor der Tafel
	e += (1.0 - led) * t * streulicht * night * nah * smoothstep(0.35, 0.9, dot(NORMAL, VIEW));
	EMISSION = e;
}

void light() {
	float nl = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	float r = LIGHT_IS_DIRECTIONAL ? 0.0 : smoothstep(0.93, 0.998, dot(LIGHT, VIEW)) * folie * night * (1.0 - led);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * nl * (1.0 + r) / PI;
	vec3 h = normalize(LIGHT + VIEW);
	float g = pow(max(clamp(dot(NORMAL, h), 0.0, 1.0), 0.0), 60.0) * 0.10;
	SPECULAR_LIGHT += LIGHT_COLOR * ATTENUATION * nl * g * SPECULAR_AMOUNT;
}
