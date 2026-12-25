shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx, shadows_disabled;

// Wellengitter in Geländerrahmen: gekreuzte Drähte, durchsichtig. Deckung je Bildpunkt über die Maschenweite integriert,
// darum flimmert nichts und die Fläche geht in der Ferne in ihren Mittelwert über. UV in Metern.

global uniform float wetness;
uniform vec3 paint : source_color = vec3(0.3);
uniform vec2 pitch = vec2(0.040, 0.040);
uniform float wire = 0.0042;
uniform bool rhombic = false;              // Seilnetz: Maschen stehen auf der Spitze, pitch = Breite und Höhe der Raute

varying vec3 vv;

float cover(float x, float period, float w, float px) {
	float a = (x - px * 0.5) / period;
	float b = (x + px * 0.5) / period;
	float k = w / period;
	float ia = floor(a) * k + min(fract(a), k);
	float ib = floor(b) * k + min(fract(b), k);
	return clamp((ib - ia) / max(b - a, 1e-5), 0.0, 1.0);
}

void vertex() {
	vv = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 uv = UV;
	vec2 pt = pitch;
	if (rhombic) {
		vec2 q = UV / pitch;
		uv = vec2(q.x + q.y, q.x - q.y);
		pt = vec2(1.0);
	}
	// Drahtdicke im selben Maß wie uv: Abstand paralleler Seile einer Raute = Höhe auf die Seite
	float wr = rhombic ? wire * length(vec2(1.0) / pitch) : wire;
	vec2 px = max(vec2(length(vec2(dFdx(uv.x), dFdy(uv.x))), length(vec2(dFdx(uv.y), dFdy(uv.y)))), vec2(1e-5));
	// runde Drähte verdecken bei schrägem Blick mehr als ihre Projektion auf die Fläche
	float c = max(abs(dot(normalize(-vv), NORMAL)), 0.10);
	float a = cover(uv.x, pt.x, min(wr / (rhombic ? sqrt(c) : c), pt.x * 0.92), px.x);
	float b = cover(uv.y, pt.y, rhombic ? min(wr / sqrt(c), 0.92) : wr, px.y);
	// Wölbung des Drahts im Nahbereich
	float near = clamp(wr * 0.52 / px.x, 0.0, 1.0);
	float fx = (fract(uv.x / pt.x) * pt.x / wr - 0.5) * 2.0;
	float fy = (fract(uv.y / pt.y) * pt.y / wr - 0.5) * 2.0;
	vec2 g = vec2(abs(fx) < 1.0 ? fx : 0.0, abs(fy) < 1.0 ? fy : 0.0) * 0.7 * near;
	ALBEDO = paint * mix(1.0, 0.8, wetness);
	METALLIC = 0.35;
	ROUGHNESS = mix(0.5, 0.25, wetness);
	SPECULAR = 0.5;
	NORMAL = normalize(NORMAL + TANGENT * g.x + BINORMAL * g.y);
	ALPHA = clamp(a + b - a * b, 0.0, 1.0);
}
