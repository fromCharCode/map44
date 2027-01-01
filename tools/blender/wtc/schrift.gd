extends SceneTree
## Schreibt die Umrisse der Schriftzüge als Dreiecke nach schrift.json. wandbau.py setzt sie dann in die Modelle, das Spiel braucht dafür keine Schrift.
## Aufruf: godot --headless --path godot --script <dieser Pfad>

const ZEILEN := {
	"NotoSans-CondensedBold": ["WORLD", "TRADE", "CENTER", "DRESDEN", "WORLD TRADE CENTER", "HOTEL"],
	"NotoSans-CondensedSemiBold": ["Am Dreikaiserhof"],
	"NotoSerif-SemiBold": ["Herzlich Willkommen"],
}


func _init() -> void:
	var aus := {}
	for f: String in ZEILEN:
		for t: String in ZEILEN[f]:
			var m := TextMesh.new()
			m.font = load("res://assets/fonts/%s.ttf" % f)
			m.font_size = 64
			m.pixel_size = 1.0
			m.depth = 0.0
			m.curve_step = 4.0
			m.text = t
			var a := m.get_mesh_arrays()
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
			var p: Array = []
			for i in idx:
				p.append([snappedf(v[i].x, 0.01), snappedf(v[i].y, 0.01)])
			aus[t] = p
			print(t, " Dreiecke ", p.size() / 3)
	var d := FileAccess.open((get_script() as Script).resource_path.get_base_dir().path_join("schrift.json"), FileAccess.WRITE)
	d.store_string(JSON.stringify(aus))
	d.close()
	quit()
