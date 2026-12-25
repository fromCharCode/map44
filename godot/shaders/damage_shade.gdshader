shader_type spatial;
render_mode unshaded, cull_disabled;
// Schatten eines beschädigten Wagens (scripts/damage_look.gd). Den Schatten wirft ein einfacher Körper dicht unter dem Blech
// (Knoten „Shade“, tools/blender/cars_shade.py). Hier verformt er sich mit demselben Gitter wie die Karosserie.
// Lose Teile stehen ab und passen nicht mehr in diesen Körper: Sie werfen ihren Schatten selbst (dmg_shade = 1), der
// Körper weicht an ihrer Stelle zurück.
#include "res://shaders/damage_core.gdshaderinc"

uniform int dmg_shade = 0;                 // 0 Schattenkörper, 1 Karosserienetz, von dem nur die losen Teile stehen bleiben
uniform int dmg_loose = 0;                 // Bit je Bauteil, das lose hängt
uniform vec3 dmg_mir_lo[2];                // Kästen der Außenspiegel L und R im heilen Wagen
uniform vec3 dmg_mir_hi[2];

bool off(int part) {
	return dmg_flag[part].x > 0.5 || ((dmg_loose >> part) & 1) != 0;
}

void vertex() {
	vec3 v;
	vec3 n;
	vec4 f;
	ivec3 id;
	float e;
	if (dmg_shade == 1) {
		if (((dmg_loose >> int(CUSTOM0.x + 0.5)) & 1) == 0) {
			VERTEX = vec3(0.0, -50.0, 0.0);
		} else {
			dmg_vertex(VERTEX, vec3(0.0, 1.0, 0.0), CUSTOM0, MODEL_MATRIX, true, v, n, f, id, e);
			VERTEX = v;
		}
	} else {
		// Der Körper kennt keine Bauteile, sie folgen aus der Lage. Spiegel sind eigene Netzstücke und dürfen ganz verschwinden
		vec3 p = VERTEX + dmg_off;
		int part = 0;
		float down = 0.0;
		bool gone = false;
		for (int i = 0; i < 2; i++) {
			if (all(greaterThan(p, dmg_mir_lo[i] - 0.02)) && all(lessThan(p, dmg_mir_hi[i] + 0.02))) {
				part = 13 + i;
				gone = off(part);
			}
		}
		float sh = (p.z - dmg_hood_box.x) / (dmg_hood_box.y - dmg_hood_box.x);
		float sl = (p.z - dmg_lid_box.x) / (dmg_lid_box.y - dmg_lid_box.x);
		if (part == 0 && sh > 0.0 && sh < 1.0 && abs(p.x) < 0.80 && p.y > mix(dmg_hood_box.z, dmg_hood_box.w, sh) - 0.07) {
			part = off(1) ? 0 : 1;
			down = off(1) ? 0.22 : 0.0;
		} else if (part == 0 && sl > 0.0 && sl < 1.0 && abs(p.x) < 0.70 && p.y > mix(dmg_lid_box.z, dmg_lid_box.w, sl) - 0.07) {
			part = off(2) ? 0 : 2;
			down = off(2) ? 0.22 : 0.0;
		}
		if (gone) {
			VERTEX = vec3(0.0, -50.0, 0.0);
		} else {
			// Art 2 wie der Unterbau: Das Netz ist grob und weicht dort zurück, wo sich das Blech in Falten legt
			dmg_vertex(p, vec3(0.0, 1.0, 0.0), vec4(float(part), -1.0, 0.5, 2.0), MODEL_MATRIX, true, v, n, f, id, e);
			v.y -= down;
			// hinter fehlenden oder hängenden Stoßfängern liegt der Träger ein Stück tiefer
			if (p.y < dmg_lo.y + 0.75) {
				v.z += off(7) ? 0.12 * smoothstep(dmg_lo.z + 0.55, dmg_lo.z + 0.35, p.z) : 0.0;
				v.z -= off(8) ? 0.12 * smoothstep(dmg_lo.z + dmg_size.z - 0.55, dmg_lo.z + dmg_size.z - 0.35, p.z) : 0.0;
			}
			VERTEX = v - dmg_off;
		}
	}
}

void fragment() {
	ALBEDO = vec3(0.0);
}
