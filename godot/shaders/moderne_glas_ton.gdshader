shader_type spatial;
render_mode blend_mul, depth_draw_never, cull_back, unshaded, shadows_disabled, fog_disabled;

// Farbe des durchgelassenen Lichts. moderne_glas.gdshader mischt mit vormultipliziertem Alpha und kann den Hintergrund nur grau dämpfen,
// dickes Isolierglas färbt ihn aber grün. Dieser Durchgang läuft vor der Spiegelung (moderne.gd, _scheibe).

uniform vec3 durch = vec3(0.62, 0.78, 0.76);          // linear

void fragment() {
	ALBEDO = durch;
}
