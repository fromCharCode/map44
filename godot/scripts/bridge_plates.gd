extends RefCounted
## Oberkante der Brückenplatten aus den Kartendaten (bridge_meshes) an einer Stelle x, z.
## Die Platten reichen 5 bis 20 m über die Widerlager hinaus. Straße und Gleis gelten dort in der Karte nicht mehr als Brücke und
## richteten sich nach dem Gelände, das unter jeder Platte rund 12 cm tiefer liegt: Schienen und Striche verschwanden im Belag.

const CELL := 8.0
const NEAR := 0.6                 # so weit darf die Platte von der erwarteten Höhe abweichen, sonst ist es eine andere Ebene

var _cells := {}                  # Rasterfeld -> Dreiecke, je drei Ecken


func _init(meshes: Array) -> void:
	for bm: Dictionary in meshes:
		for part: String in ["top", "top_conc", "top_walk"]:
			var f: Array = bm.get(part, [])
			for i in range(0, f.size() - 8, 9):
				var a := Vector3(f[i], f[i + 1], f[i + 2])
				var b := Vector3(f[i + 3], f[i + 4], f[i + 5])
				var c := Vector3(f[i + 6], f[i + 7], f[i + 8])
				for x in range(floori(minf(a.x, minf(b.x, c.x)) / CELL), floori(maxf(a.x, maxf(b.x, c.x)) / CELL) + 1):
					for z in range(floori(minf(a.z, minf(b.z, c.z)) / CELL), floori(maxf(a.z, maxf(b.z, c.z)) / CELL) + 1):
						var k := Vector2i(x, z)
						if not _cells.has(k):
							_cells[k] = PackedVector3Array()
						for p: Vector3 in [a, b, c]:
							_cells[k].append(p)            # ohne Umwandlung mit "as", die hängte an eine Kopie an


func top(x: float, z: float, y: float) -> float:
	## oberste Plattenfläche nahe der Höhe y, sonst -INF
	var f = _cells.get(Vector2i(floori(x / CELL), floori(z / CELL)))
	if f == null:
		return -INF
	var t: PackedVector3Array = f
	var best := -INF
	for i in range(0, t.size(), 3):
		var a := t[i]
		var b := t[i + 1] - a
		var c := t[i + 2] - a
		var det := b.x * c.z - c.x * b.z
		if absf(det) < 1e-9:
			continue
		var u := ((x - a.x) * c.z - c.x * (z - a.z)) / det
		var v := (b.x * (z - a.z) - (x - a.x) * b.z) / det
		if u < -1e-4 or v < -1e-4 or u + v > 1.0001:
			continue
		var h := a.y + b.y * u + c.y * v
		if h > best and absf(h - y) < NEAR:
			best = h
	return best
