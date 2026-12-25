extends SceneTree
## Feste Prüffälle für LaneLayout, ohne Kartendaten: godot --headless --path . --script res://scripts/dev/lane_layout_test.gd
## Zwei Gleise liegen 1,325 m neben der Achse, der Bahnkasten reicht damit bis 2,65 m und der Gleisbereich bis 3,30 m.

const TWO := [-1.325, 1.325]
var bad := 0


func _init() -> void:
	# [Name, halbe Fahrbahn, Streifen beider Richtungen, Gleise, Grenzen rechts, Mitten rechts, Leitlinien rechts]
	_case("zwei Streifen, R 1,80", 5.10, 2, TWO, [0.0, 5.10], [2.55], [])
	_case("zwei Streifen, R 1,85", 5.15, 2, TWO, [2.65, 5.15], [3.90], [])
	_case("vier Streifen, R 1,80", 5.10, 4, TWO, [0.0, 2.55, 5.10], [3.825, 1.275], [])
	_case("vier Streifen, R 2,95", 6.25, 4, TWO, [0.0, 2.65, 6.25], [4.45, 1.325], [])
	_case("vier Streifen, R 4,55", 7.85, 4, TWO, [0.0, 2.65, 7.85], [5.25, 1.325], [])
	_case("vier Streifen, R 4,60", 7.90, 4, TWO, [2.65, 5.275, 7.90], [6.5875, 3.9625], [5.275])
	_case("sechs Streifen, R 7,35", 10.65, 6, TWO, [2.65, 5.3167, 7.9833, 10.65], [9.3167, 6.65, 3.9833], [5.3167, 7.9833])
	_case("vier Streifen ohne Gleise", 6.0, 4, [], [0.0, 3.0, 6.0], [4.5, 1.5], [3.0])
	_case("ein Gleis auf der Achse, 6,9 m", 3.45, 2, [0.0], [0.0, 3.45], [2.425], [])
	# Gleise am linken Rand (in Wegrichtung): links bleibt nichts daneben, rechts viel
	_case("Gleise am linken Rand", 5.30, 2, [-3.80, -1.10], [0.225, 5.30], [2.7625], [], -2.45)
	_case("Gleise am linken Rand, Gegenrichtung", 5.30, 2, [1.10, 3.80], [2.45, 5.30], [3.875], [], 2.45)
	_case("Gleis am rechten Rand", 7.0, 2, [6.3], [0.0, 4.975], [2.4875], [])
	print("LaneLayout: %s" % ("alle Fälle richtig" if bad == 0 else "%d Fälle falsch" % bad))
	quit(1 if bad > 0 else 0)


func _case(what: String, half: float, lanes: int, tracks: Array, g: Array, c: Array, l: Array, m := 0.0) -> void:
	var e := {"cls": "secondary", "width": half * 2.0, "lanes": lanes, "oneway": 0, "pl": 0.0, "pr": 0.0, "tracks": PackedFloat32Array(tracks)}
	var res := [LaneLayout.borders(e, 1), LaneLayout.centers(e, 1), LaneLayout.lines(e, 1)]
	var ok := _same(res[0], g) and _same(res[1], c) and _same(res[2], l) and absf(LaneLayout.axis(e, 1) - m) < 0.01
	# Gegenrichtung derselben Straße, gespiegelt aufgeschrieben, muss dasselbe ergeben
	var back := e.duplicate()
	var t := PackedFloat32Array()
	for k in range(tracks.size() - 1, -1, -1):
		t.append(-float(tracks[k]))
	back["tracks"] = t
	ok = ok and _same(LaneLayout.borders(back, -1), g) and _same(LaneLayout.centers(back, -1), c)
	bad += 0 if ok else 1
	print("%s  %s: Grenzen %s, Mitten %s, Leitlinien %s, Achse %.2f" % ["richtig" if ok else "FALSCH ", what, res[0], res[1], res[2], LaneLayout.axis(e, 1)])


func _same(a: PackedFloat32Array, b: Array) -> bool:
	if a.size() != b.size():
		return false
	for k in a.size():
		if absf(a[k] - float(b[k])) > 0.01:
			return false
	return true
