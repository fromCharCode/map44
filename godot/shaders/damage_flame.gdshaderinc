// Farbe von Flamme und glühendem Ruß nach der Glut h 0..1: Ruß, dunkles Rot, Orange, Gelborange. Kein Weiß: Benzin und
// Kunststoff brennen mit viel Ruß, auch der Kern bleibt orange. Gleiche Kurve wie ramp() in tools/damage/fire.py
vec3 damage_flame(float h) {
	vec3 c = mix(vec3(0.010, 0.009, 0.008), vec3(0.42, 0.045, 0.004), clamp(h / 0.22, 0.0, 1.0));
	c = mix(c, vec3(1.0, 0.20, 0.016), clamp((h - 0.22) / 0.26, 0.0, 1.0));
	c = mix(c, vec3(1.0, 0.42, 0.060), clamp((h - 0.48) / 0.28, 0.0, 1.0));
	return mix(c, vec3(1.0, 0.62, 0.17), clamp((h - 0.76) / 0.24, 0.0, 1.0));
}
