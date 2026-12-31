extends RefCounted
## Prüfung der Autobahndecke im fertigen Spielstand (Entwickler), je Kachel nach dem Bau der Straßen. Aufruf über die Umgebungsvariable
## MAP44_AUTOBAHN_PRUEF=<Ordner>: schreibt <Ordner>/<kachel>.json mit Fundstellen, an denen Gelände oder Brückenplatte über der Decke
## liegt, und mit den Oberkanten der Platten. tools/autobahn_bau.py hebt die Decke danach auf die Platten (tools/autobahn_platten.json)

static func _im_tunnel(liste: Array, p: Vector2) -> bool:
	for t: Dictionary in liste:
		for q: Array in t["pts"]:
			if Vector2(q[0], q[1]).distance_to(p) < float(t["w"]) * 0.5 + 4.0:
				return true
	return false


static func laufen(a: Autobahn, ordner: String) -> void:
	var t := a.terrain
	var eck := t.center - Vector2(1000.0, 1000.0)
	var gel := [0, -9.0, 0, 0, 0]          # Fundstellen, größter Abstand, x, z, geprüfte Punkte
	var plt := [0, -9.0, 0, 0, 0]
	var orte := {}
	var punkte: Array = []
	for q: Array in a.daten.get("decke", []):
		var l0 := Vector2(q[2], q[3])
		var r0 := Vector2(q[4], q[5])
		var l1 := Vector2(q[12], q[13])
		var r1 := Vector2(q[14], q[15])
		var ll := ((l1 + r1) - (l0 + r0)).length() * 0.5
		if ll < 0.2:
			continue
		var m0 := (l0 + r0) * 0.5
		var dir := ((l1 + r1) * 0.5 - m0) / ll
		# Platten
		var ns := maxi(int(ceil(ll)), 1)
		for i in ns:
			var s := (i + 0.5) / ns
			var l := l0.lerp(l1, s)
			var r := r0.lerp(r1, s)
			for j in 17:
				var f := 0.01 + 0.98 * j / 16.0
				var p := l.lerp(r, f)
				var y := lerpf(lerpf(q[10], q[20], s), lerpf(q[11], q[21], s), f)
				var top := maxf(ElbBridges.deck_y(p, y), a.roads._plates.top(p.x, p.y, y))
				if top == -INF:
					continue
				plt[4] += 1
				punkte.append_array([snappedf(p.x, 0.01), snappedf(p.y, 0.01), snappedf(top, 0.001)])
				if j < 3 or j > 13:
					continue                              # Kappen am Rand der Platte
				if top - y > plt[1]:
					plt = [plt[0], snappedf(top - y, 0.001), roundi(p.x), roundi(p.y), plt[4]]
				if top > y:
					plt[0] += 1
		if int(q[0]) & 64:
			continue                                      # im Tunnel liegt der Berg über der Decke
		# Gelände, wie es der Shader zeichnet: Netzpunkte auf vollen Metern, unter der Decke abgesenkt
		var box := Rect2(l0, Vector2.ZERO).expand(r0).expand(l1).expand(r1)
		for x in range(ceili(box.position.x), floori(box.end.x) + 1):
			for z in range(ceili(box.position.y), floori(box.end.y) + 1):
				var p := Vector2(x, z)
				var s := (p - m0).dot(dir) / ll
				if s < 0.0 or s > 1.0:
					continue
				var l := l0.lerp(l1, s)
				var r := r0.lerp(r1, s)
				var f := (p - l).dot(r - l) / maxf((r - l).length_squared(), 0.01)
				var u := p - eck
				if f < 0.0 or f > 1.0 or u.x < 0.0 or u.y < 0.0 or u.x > 2000.0 or u.y > 2000.0:
					continue
				var y := lerpf(lerpf(q[10], q[20], s), lerpf(q[11], q[21], s), f)
				var h := t.ground_at(p.x, p.y)
				if roundi(t.belag.get_pixel(mini(int(u.x), 1999), mini(int(u.y), 1999)).g * 255.0) == Autobahn.SENKE:
					h -= 0.12
				if h > y + 1.0 and _im_tunnel(a.roads.city.get("tunnels", []), p):
					continue
				gel[4] += 1
				if h - y > gel[1]:
					gel = [gel[0], snappedf(h - y, 0.001), x, z, gel[4]]
				if h > y:
					gel[0] += 1
					var o := Vector2i(roundi(x / 20.0) * 20, roundi(z / 20.0) * 20)
					orte[o] = maxf(orte.get(o, 0.0), h - y)
	var k := t.data_dir.trim_suffix("/").get_file()
	var liste := orte.keys().map(func(o: Vector2i) -> Array: return [o.x, o.y, snappedf(orte[o], 0.01)])
	var fl := FileAccess.open(ordner.path_join(k + ".json"), FileAccess.WRITE)
	if fl != null:
		fl.store_string(JSON.stringify({"gelaende": gel, "platte": plt, "orte": liste, "punkte": punkte}))
	print("AUTOBAHN_PRUEF ", k, " Gelände ", gel, " Platte ", plt)
	hindernisse(a, a.daten.get("decke", []), ordner)


static func hindernisse(a: Autobahn, decke: Array, ordner: String) -> void:
	## Feste Körper im Fahrraum: ein Quader von 1,9 m Breite und 1,3 m Höhe, 0,45 m über der Decke, auf jedem Fahrstreifen alle 4 m.
	## Läuft, wenn die Kachel im Baum hängt und ihre Kollision steht. Schreibt <kachel>_hindernis.json: [x, z, Höhe, Streifen, Körper]
	var r := a.roads
	for i in 600:
		if not is_instance_valid(r):
			return
		if r.is_inside_tree() and i > 60:
			break
		await (Engine.get_main_loop() as SceneTree).physics_frame
	if not is_instance_valid(r) or not r.is_inside_tree():
		return
	var raum := r.get_world_3d().direct_space_state
	var form := BoxShape3D.new()
	var frage := PhysicsShapeQueryParameters3D.new()
	frage.shape = form
	var funde: Array = []
	var zahl := 0
	for q: Array in decke:
		var l0 := Vector2(q[2], q[3])
		var r0 := Vector2(q[4], q[5])
		var l1 := Vector2(q[12], q[13])
		var r1 := Vector2(q[14], q[15])
		var ll := ((l1 + r1) - (l0 + r0)).length() * 0.5
		if ll < 0.5:
			continue
		var t := ((l1 + r1) - (l0 + r0)).normalized()
		form.size = Vector3(1.9, 1.3, ll * 0.95)
		var w := float(q[8])
		var b := float(q[1])
		for i in maxi(int(w / b + 0.1), 1):
			var f := ((i + 0.5) * minf(b, w) - float(q[6])) / maxf(float(q[7]) - float(q[6]), 0.1)
			var p := l0.lerp(r0, f).lerp(l1.lerp(r1, f), 0.5)
			var y := (lerpf(q[10], q[11], f) + lerpf(q[20], q[21], f)) * 0.5
			frage.transform = Transform3D(Basis(Vector3.UP, atan2(-t.x, -t.y)), Vector3(p.x, y + 1.1, p.y))
			zahl += 1
			for tr: Dictionary in raum.intersect_shape(frage, 4):
				var k: Object = tr["collider"]
				if k is StaticBody3D:
					funde.append([roundi(p.x), roundi(p.y), snappedf(y, 0.1), i, String((k as Node).get_parent().name) + "/" + String((k as Node).name), int(q[0])])
	var kn := a.terrain.data_dir.trim_suffix("/").get_file()
	var fl := FileAccess.open(ordner.path_join(kn + "_hindernis.json"), FileAccess.WRITE)
	if fl != null:
		fl.store_string(JSON.stringify({"zahl": zahl, "funde": funde}))
	print("AUTOBAHN_HINDERNIS ", kn, " ", funde.size(), " von ", zahl)
