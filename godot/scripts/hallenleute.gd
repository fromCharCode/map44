class_name Hallenleute
extends DampferGaeste
## Menschen in Bahnhofshallen, Museen und Einkaufspassagen. Ein Aufruf je Bauwerk stellt alle auf:
##
##   Hallenleute.einrichten(knoten, wer, raeume, rng)
##     knoten   steht ohne Versatz in der Welt, an ihm hängen die Figuren
##     wer      {Haltung: [Transform3D]}, Haltungen wie an Bord: steht0, steht1, lehnt0, lehnt1 (Ursprung am Boden), sitzt0 bis sitzt3 und
##              kind0 (Ursprung auf der Sitzfläche); Blick nach +z
##     raeume   [Transform3D], Kästen wie in der Gruppe „trocken“: Ursprung = Mitte, Skalierung = Größe. Das Feld wird nicht kopiert,
##              die Kästen dürfen also auch nach dem Aufruf dazukommen
##
## Von Weitem sind es die einfachen Figuren der Weißen Flotte. Wer in der Halle steht, sieht an den nächsten sechs Plätzen dafür die
## Figuren der Fußgänger, nach demselben Verfahren wie an Deck (dampfer_gaeste.gd). Außerhalb der Kästen ruht das Ganze.

const ZUGLEICH := 6
const AB := 8.0                      # ab hier die gute Figur
const BIS := 10.0                    # und sie bleibt bis hier, sonst wechselte sie beim Umhergehen ständig
const STUFEN := [0.0, 60.0, 130.0, 230.0]
const ZELLE := 70.0                  # Die Stufen zählen ab der Mitte eines Netzes. In einem einzigen für 260 m Halle stünde an ihren Enden die grobe Figur vor dem Spieler

var _raeume: Array = []


static func einrichten(knoten: Node3D, wer: Dictionary, raeume: Array, rng: RandomNumberGenerator) -> void:
	Boats._gaeste_laden()
	var gruppen: Array = []
	for h: String in wer:
		var netze: Array = Boats._gast_netze.get(h, [])
		if netze.is_empty():
			continue
		var zellen := {}
		for x: Transform3D in wer[h]:
			var z := Vector2i(floori(x.origin.x / ZELLE), floori(x.origin.z / ZELLE))
			if not zellen.has(z):
				zellen[z] = {"haltung": h, "lage": [], "farben": [], "netze": []}
				gruppen.append(zellen[z])
			(zellen[z]["lage"] as Array).append(x)
			(zellen[z]["farben"] as Array).append(Color(rng.randf() * rng.randf(), rng.randf(), rng.randf(), rng.randf()))
		for gr: Dictionary in zellen.values():
			var huelle := SteamerModel.huelle(netze, gr["lage"])
			for st in mini(netze.size(), STUFEN.size() - 1):
				var mm := MultiMesh.new()
				mm.transform_format = MultiMesh.TRANSFORM_3D
				mm.use_custom_data = true
				mm.mesh = netze[st]             # vor dem Füllen, sonst liest Godot den Puffer von der Grafikkarte zurück
				RenderUtil.fill_multimesh(mm, gr["lage"], Transform3D.IDENTITY, [], gr["farben"])
				(gr["netze"] as Array).append(mm)
				var mi := MultiMeshInstance3D.new()
				mi.multimesh = mm
				mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				mi.visibility_range_begin = STUFEN[st]
				mi.visibility_range_end = STUFEN[st + 1]
				mi.custom_aabb = huelle
				knoten.add_child(mi)
	if not ResourceLoader.exists(SITZE):
		return
	var g := Hallenleute.new()
	g.name = "Leute_nah"
	g._b = {"key": String(knoten.name), "d": {}, "gast_gruppen": gruppen}
	g._sitze = load(SITZE) as GDScript
	g._raeume = raeume
	knoten.add_child(g)


func _im_raum(p: Vector3) -> bool:
	for r: Transform3D in _raeume:
		var q := (r.affine_inverse() * p).abs()
		if maxf(q.x, maxf(q.y, q.z)) < 0.5:
			return true
	return false


## Höchstens eine neue Figur je Aufruf, das Anlegen dauert ein bis zwei Millisekunden
func _process(delta: float) -> void:
	_pause -= delta
	if _pause > 0.0:
		return
	_pause = 0.05
	var cam := get_viewport().get_camera_3d()
	if cam == null or not is_visible_in_tree():
		return
	var ich := global_transform.affine_inverse() * cam.global_position
	var drin := _im_raum(ich)
	if not drin and _fein.is_empty():
		_pause = 0.5
		return
	var gruppen: Array = _b["gast_gruppen"]
	var best := Vector2i(-1, -1)
	var best_d := AB
	var letzter := Vector2i(-1, -1)               # die gute Figur, die am weitesten weg ist
	var letzter_d := 0.0
	var anders := {}
	for g in gruppen.size():
		var lage: Array = gruppen[g]["lage"]
		for k in lage.size():
			var d := ich.distance_to((lage[k] as Transform3D).origin + Vector3(0.0, 0.8, 0.0))
			if d > BIS and _fein.is_empty():
				continue
			var wer := Vector2i(g, k)
			if _fein.has(wer):
				if d > BIS:
					_weg(wer, anders)
				elif d > letzter_d:
					letzter_d = d
					letzter = wer
			elif drin and d < best_d and not _ohne.has(wer):
				best_d = d
				best = wer
	if best.x >= 0 and _fein.size() >= ZUGLEICH and letzter_d > best_d + 1.0:
		_weg(letzter, anders)                     # dichtes Gedränge: Die nächsten zählen
	if best.x >= 0 and _fein.size() < ZUGLEICH:
		var f := _figur(String(gruppen[best.x]["haltung"]), gruppen[best.x]["lage"][best.y], best)
		if f:
			_fein[best] = f
			anders[best.x] = true
		else:
			_ohne[best] = true
	for g: int in anders:
		_einfache_zeigen(g)


func _weg(wer: Vector2i, anders: Dictionary) -> void:
	(_fein[wer] as Node).queue_free()
	_fein.erase(wer)
	anders[wer.x] = true
