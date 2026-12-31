extends RefCounted
## Entwicklerprüfung: Welche statischen Felder halten beim Beenden noch Ressourcen? (--statik, Aufruf am Ende von main.gd _release_statics)
## Godot gibt sie sonst erst nach dem RenderingServer frei, das kann beim Beenden abstürzen.


static func run() -> void:
	var rx := RegEx.create_from_string("(?m)^static var (\\w+)")
	var n := 0
	var orte: Array[String] = ["res://scripts"]
	while not orte.is_empty():
		var ort: String = orte.pop_back()
		for d in DirAccess.get_directories_at(ort):
			orte.append(ort + "/" + d)
		for f in DirAccess.get_files_at(ort):
			if not f.ends_with(".gd") or not ResourceLoader.has_cached(ort + "/" + f):
				continue
			var s := load(ort + "/" + f) as GDScript
			for m in rx.search_all(s.source_code):
				var v: Variant = s.get(m.get_string(1))
				var z := _zahl(v, 0)
				if z > 0:
					n += 1
					print("STATIK %s.%s hält %d Ressourcen (%s)" % [f, m.get_string(1), z, _art(v)])
	print("STATIK ENDE: %d Felder" % n)


static func _zahl(v: Variant, tiefe: int) -> int:
	if tiefe > 6:
		return 0
	if v is Resource:
		return 0 if v is Script else 1
	var z := 0
	if v is Array:
		for e in v:
			z += _zahl(e, tiefe + 1)
	elif v is Dictionary:
		for k in v:
			z += _zahl(k, tiefe + 1) + _zahl(v[k], tiefe + 1)
	return z


static func _art(v: Variant) -> String:
	if v is Resource:
		return (v as Resource).get_class()
	if v is Array and not (v as Array).is_empty():
		return "Array: " + _art(v[0])
	if v is Dictionary and not (v as Dictionary).is_empty():
		return "Dictionary: " + _art((v as Dictionary).values()[0])
	return type_string(typeof(v))
