shader_type spatial;
// Schattenkörper der Hecken (scripts/garten_lod.gd): auf den letzten Metern sinkt der Quader in den Boden, damit kein Schatten auf
// einmal verschwindet. cam_pos ist die Kamera des Spielers; im Schattendurchgang meldet die Engine die Lichtkamera.

uniform vec3 cam_pos = vec3(0.0);
uniform vec2 ende = vec2(130.0, 160.0);

void vertex() {
	VERTEX.y *= 1.0 - smoothstep(ende.x, ende.y, distance(cam_pos, MODEL_MATRIX[3].xyz));
}
