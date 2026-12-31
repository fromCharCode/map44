// Beleuchtung der einfachen Stufen: dieselbe Rechnung wie light() in car_paint.gdshader, für Lack und alle übrigen Teile zugleich.
// Voraussetzung: „varying float pk“ (Lackanteil), gesetzt in fragment().
uniform vec2 road_gain = vec2(0.0);      // siehe car_paint.gdshader

float st_ggx(float nh, float a) {
	float a2 = a * a;
	float d = nh * nh * (a2 - 1.0) + 1.0;
	return a2 / (PI * d * d);
}

void light() {
	float nl = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	float nv = max(dot(NORMAL, VIEW), 1e-3);
	vec3 h = normalize(LIGHT + VIEW);
	float nh = clamp(dot(NORMAL, h), 0.0, 1.0);
	float lh = clamp(dot(LIGHT, h), 0.0, 1.0);
	// blanke Teile (Felgen, Zierleisten) spiegeln in ihrer eigenen Farbe, der Lack unter dem Klarlack nicht
	float bare = METALLIC * (1.0 - pk);
	vec3 f = mix(vec3(0.04), ALBEDO, bare);
	f += (1.0 - f) * pow(max(1.0 - lh, 0.0), 5.0);
	vec3 rad = LIGHT_COLOR * ATTENUATION * nl;
	float a = max(ROUGHNESS * ROUGHNESS, 0.0035);
	float g = 0.25 / max(mix(nl * nv, 1.0, a * 0.5), 1e-3);
	SPECULAR_LIGHT += rad * min(st_ggx(nh, a) * g * f, vec3(60.0)) * SPECULAR_AMOUNT;
	float mt = metal_amt * pk * (1.0 - smoothstep(0.1, 0.6, ROUGHNESS));
	float dif = 1.0 - f.g;
	DIFFUSE_LIGHT += rad / PI * dif * (1.0 - 0.55 * mt);
	DIFFUSE_LIGHT += rad * dif * mt * st_ggx(nh, 0.22) * 0.26;
	if (LIGHT_IS_DIRECTIONAL && road_gain.y > 0.0) {
		vec3 up = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
		float high = max(dot(LIGHT, up), 0.0);
		vec3 road = LIGHT_COLOR / PI * high * vec3(0.150, 0.149, 0.145) * mix(0.15, 1.0, ATTENUATION);
		float low = smoothstep(0.03 + ROUGHNESS, -0.12 - ROUGHNESS, dot(reflect(-VIEW, NORMAL), up));
		float fr = 0.04 + 0.96 * pow(max(1.0 - nv, 0.0), 5.0) * (1.0 - 0.7 * ROUGHNESS);
		SPECULAR_LIGHT += road * low * fr * SPECULAR_AMOUNT * road_gain.x;
		DIFFUSE_LIGHT += road * (0.5 - 0.5 * dot(NORMAL, up)) * (1.0 - fr) * pk * road_gain.y;
	}
}
