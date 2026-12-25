extends SceneTree
## Vorbacken BC-komprimierter Texturen für das exportierte Spiel (die Exportvorlagen haben keinen BC-Kompressor).
##   godot --headless --path godot -s res://scripts/dev/bake_textures.gd -- --texcache
##       -> res://texcache/*.res (TexLib-Materialsätze, landen im .pck)
##   godot --headless --path godot -s res://scripts/dev/bake_textures.gd -- --tiles_src=<dir> --tiles_out=<dir> [--part=i/n]
##       -> <tiles_out>/<kachel>/tex_splat1.res, tex_splat2.res, tex_ortho.res und strasse.bin (für das Datenpaket)
##       strasse.bin (fertiger Straßenraum, siehe street_cache.gd) entsteht nur in einem eigenen Ausgabeordner, nie in den Kartendaten
##       Scheitert eine Kachel, endet der Lauf dort mit Fehlercode 1
## Aufgerufen von tools/package_release.sh.


class Waechter extends Logger:
	## Zählt Skriptfehler: Godot rechnet danach weiter und meldete eine halbfertige Kachel als gelungen
	var fehler := 0
	var _sperre := Mutex.new()       # der Straßenbau rechnet in mehreren Fäden

	func _log_error(_function: String, _file: String, _line: int, _code: String, _rationale: String, _editor_notify: bool, error_type: int, _backtraces: Array[ScriptBacktrace]) -> void:
		if error_type == ERROR_TYPE_SCRIPT:
			_sperre.lock()
			fehler += 1
			_sperre.unlock()


func _init() -> void:
	var args := {}
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("=", true, 1)
		args[kv[0]] = kv[1] if kv.size() > 1 else ""
	if args.has("texcache"):
		_bake_texcache()
	if args.has("tiles_src"):
		if not _bake_tiles(String(args["tiles_src"]), String(args.get("tiles_out", args["tiles_src"])), String(args.get("part", "0/1"))):
			quit(1)                      # package_release.sh bricht damit ab, statt ein lückenhaftes Datenpaket zu packen
			return
	quit()


func _bake_texcache() -> void:
	TexLib.bake_dir = "res://texcache/"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(TexLib.bake_dir))
	var n := 0
	var d := DirAccess.open(TexLib.ROOT)
	for sub in d.get_directories():
		if not FileAccess.file_exists(TexLib.ROOT + sub + "/albedo.jpg"):
			continue
		for kind in ["albedo", "normal", "rough"]:
			TexLib.image(sub, kind, 1024)
			n += 1
			if sub in TexLib.BIG_SETS and kind != "rough":
				TexLib.image(sub, kind, 2048)
				n += 1
	n += Terrain.bake_ground(TexLib.bake_dir)        # Quellen liegen hinter .gdignore und fehlen im Paket
	TexLib.bake_dir = ""
	print("BAKE texcache: %d Bilder -> res://texcache/" % n)


func _mangel(dir: String) -> String:
	## Fehlende oder abgeschnittene Eingaben der Kachel. Ohne Kollisionsraster baute das Spiel klaglos weiter
	for f in ["city.json", "terrain.json", "splat0.png", "splat1.png", "splat2.png", "ortho.jpg", "cover.png"]:
		if not FileAccess.file_exists(dir + f):
			return f + " fehlt"
	var meta = JSON.parse_string(FileAccess.get_file_as_string(dir + "terrain.json"))
	if not (meta is Dictionary) or int(meta.get("width", 0)) <= 0:
		return "terrain.json unlesbar"
	var w := int(meta["width"])
	for q in [["terrain.f32", w * w * 4], ["terrain_col.f32", (w + 1) * (w + 1) * 4]]:
		if FileAccess.get_size(dir + q[0]) != q[1]:
			return "%s hat nicht %d Bytes" % q
	return ""


func _bake_tiles(src: String, out: String, part: String) -> bool:
	var wacht := Waechter.new()
	OS.add_logger(wacht)
	var pi := int(part.get_slice("/", 0))
	var pn := maxi(int(part.get_slice("/", 1)), 1)
	var d := DirAccess.open(src)
	if d == null:
		push_error("Kein Kachelordner: " + src)
		return false
	var keys := Array(d.get_directories())
	keys.sort()
	var n := 0
	var t0 := Time.get_ticks_msec()
	for i in keys.size():
		if i % pn != pi:
			continue
		var k: String = keys[i]
		var sd := src.path_join(k) + "/"
		if not FileAccess.file_exists(sd + "ortho.jpg"):
			continue
		var od := out.path_join(k) + "/"
		var mangel := _mangel(sd)
		if mangel != "":
			push_error("Abbruch, Eingaben der Kachel %s: %s" % [k, mangel])
			return false
		DirAccess.make_dir_recursive_absolute(od)
		var imgs := Terrain.prepare_images(sd)
		for key in Terrain.BAKED:
			if ResourceSaver.save(imgs[key], od + String(Terrain.BAKED[key]), ResourceSaver.FLAG_COMPRESS) != OK:
				push_error("Abbruch, Kacheltextur nicht geschrieben: %s/%s" % [k, Terrain.BAKED[key]])
				return false
		if od.simplify_path() != sd.simplify_path() and Terrain.bake_street(sd, od, imgs) == 0:
			push_error("Abbruch, Straßenraum nicht vorgebacken: " + k)
			return false
		if wacht.fehler > 0:
			push_error("Abbruch, %d Skriptfehler beim Vorbacken von %s" % [wacht.fehler, k])
			return false
		n += 1
	OS.remove_logger(wacht)
	print("BAKE Kacheln Teil %d/%d: %d Kacheln in %.0f s" % [pi, pn, n, (Time.get_ticks_msec() - t0) / 1000.0])
	return true
