class_name NetFix
extends RefCounted
## Ergänzungen am Fahrgraphen einer Kachel, bevor Gleislage (LaneLayout) und Grünzeiten (SignalCtl) gerechnet werden.
## Kanten werden nur angehängt, nie eingefügt oder gelöscht: Zufahrten und Ampeln verweisen mit ihrer Nummer auf sie.


## Straße r als Kante anhängen, wenn an beiden Enden (bis 1 m) schon ein Knoten liegt. Rückgabe: Nummer der Kante oder -1.
## r braucht pts als [x, z, y] und dieselben Felder wie city["roads"] (cls, lanes, oneway, speed, width, name, id).
static func join(graph: Dictionary, r: Dictionary) -> int:
	var pts: Array = r["pts"]
	var a := node_at(graph, pts[0])
	var b := node_at(graph, pts[pts.size() - 1])
	if a < 0 or b < 0 or a == b:
		return -1
	var edges: Array = graph["edges"]
	for e: Dictionary in edges:
		if int(e.get("wid", 0)) == int(r["id"]) and ((int(e["a"]) == a and int(e["b"]) == b) or (int(e["a"]) == b and int(e["b"]) == a)):
			return -1                              # gibt es schon
	return add(graph, a, b, r)


static func add(graph: Dictionary, a: int, b: int, r: Dictionary) -> int:
	var pts: Array = r["pts"]
	var l := 0.0
	for i in pts.size() - 1:
		l += Vector2(pts[i][0], pts[i][1]).distance_to(Vector2(pts[i + 1][0], pts[i + 1][1]))
	var e := {"a": a, "b": b, "pts": pts, "len": l, "wid": int(r["id"]), "name": "", "cls": "residential", "lanes": 1, "oneway": 0,
		"speed": 50.0, "width": 6.0, "bridge": false, "pl": 0.0, "pr": 0.0, "prio": false, "rb": false, "bus": false}
	for k: String in e:
		if r.has(k) and not k in ["a", "b", "len", "wid"]:
			e[k] = r[k]
	(graph["edges"] as Array).append(e)
	return (graph["edges"] as Array).size() - 1


## Nummer des Knotens an der Stelle p ([x, z, ...]) oder -1. Knoten speichern ihren Ort als [x, y, z].
static func node_at(graph: Dictionary, p: Array) -> int:
	for n: Dictionary in graph["nodes"]:
		if Vector2(n["pos"][0], n["pos"][2]).distance_to(Vector2(p[0], p[1])) < 1.0:
			return int(n["id"])
	return -1
