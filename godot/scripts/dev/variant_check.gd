extends SceneTree
## Schadensfassungen aller Fahrzeug-Shader kopflos übersetzen (Entwickler).
##   godot --headless --path . -s res://scripts/dev/variant_check.gd [-- --ordner=<Ordner>]
## --ordner nimmt die Shader samt Einbindungen (car_*.gdshaderinc) aus einem anderen Stand, die Schadensteile aus dem Projekt.
## So zeigt sich vor dem Zusammenführen, ob ein Name doppelt vergeben ist oder eine erwartete Funktion fehlt.
## Heißt eine örtliche Variable wie ein uniform, schreibt Godot im übersetzten Text an die Stelle der Variable den Materialwert. Der
## Übersetzer des Editors merkt davon nichts, Metal lehnt den Shader ab, und Godot stürzt beim ersten beschädigten Wagen ab. So war es
## bis zum 24.12. an der Bahn („pane“). Deshalb wird jeder örtliche Name mit allen Einstellungen des fertigen Shaders verglichen.
## Metal erlaubt 31 Übergabewerte, 13 braucht die Engine: mehr als 16 eigene gelten als Fehler, kopflos meldet das sonst niemand

const MAX_VARYING := 16
const OWN := ["damage_smoke", "damage_fire", "damage_haze", "damage_spark", "damage_fluid", "damage_shade"]      # eigene Shader der Effekte, immer aus dem Projekt


class Ear extends Logger:
	var n := 0

	func _log_error(_function: String, _file: String, _line: int, _code: String, _rationale: String, _editor_notify: bool, type: int, _traces: Array[ScriptBacktrace]) -> void:
		n += int(type != ERROR_TYPE_WARNING)


var dir := "res://shaders"


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--ordner="):
			dir = a.substr(9)
	EnvManager.register_globals()
	var ear := Ear.new()
	OS.add_logger(ear)
	var bad := 0
	for nm: String in DamageLook.ADD.keys() + OWN:
		var own := OWN.has(nm)
		var path := "%s/%s.gdshader" % ["res://shaders" if own else dir, nm]
		if not FileAccess.file_exists(path):
			print("FASSUNG %-13s fehlt in %s" % [nm, dir])
			bad += 1
			continue
		var code := FileAccess.get_file_as_string(path)
		if not own:
			code = DamageLook.extend_code(nm, code)
		if dir != "res://shaders" and not own:
			code = _inline(code, {})
		var before := ear.n
		var sh := Shader.new()
		sh.code = code
		var count := sh.get_shader_uniform_list().size()
		var v := _varyings(code, {})
		var twice := _clash(_inline(_inline(code, {}), {}, "res://shaders"))
		var ok := ear.n == before and count > 0 and v <= MAX_VARYING and twice.is_empty()
		if not twice.is_empty():
			print("        doppelt vergeben: ", ", ".join(twice))
		bad += int(not ok)
		print("FASSUNG %-13s %s: %d Werte, %d Übergaben, Umgebung %s" % [nm, "gut" if ok else "FALSCH", count, v, "ja" if code.contains("#define DMG_SKY") else "nein"])
	print("URTEIL %d von %d Fassungen falsch" % [bad, DamageLook.ADD.size() + OWN.size()])
	quit(1 if bad > 0 else 0)


## Einbindungen, die es im fremden Ordner gibt, in den Text holen, jede nur einmal
func _inline(code: String, seen: Dictionary, from := dir) -> String:
	var out := PackedStringArray()
	for z in code.split("\n"):
		var f := z.get_slice("\"", 1).get_file() if z.strip_edges().begins_with("#include") else ""
		if f != "" and FileAccess.file_exists("%s/%s" % [from, f]):
			if not seen.has(f):
				seen[f] = true
				out.append(_inline(FileAccess.get_file_as_string("%s/%s" % [from, f]), seen, from))
		else:
			out.append(z)
	return "\n".join(out)


## Örtliche Variablen und Parameter, die wie ein uniform heißen. Ein varying darf überdeckt werden, das ist in GLSL erlaubt
func _clash(code: String) -> PackedStringArray:
	var types := "(?:float|u?int|bool|[biu]?vec[234]|mat[234])"
	var note := RegEx.create_from_string("//[^\n]*")
	code = note.sub(code, "", true)
	var outer := {}
	for m in RegEx.create_from_string("(?m)^\\s*(?:(?:global|instance)\\s+)?uniform\\s+(?:(?:lowp|mediump|highp)\\s+)*\\w+\\s+(\\w+)").search_all(code):
		outer[m.get_string(1)] = true
	var out := PackedStringArray()
	for z in code.split("\n"):
		if RegEx.create_from_string("\\b(uniform|varying)\\b").search(z) != null:
			continue
		for m in RegEx.create_from_string("\\b" + types + "\\s+(\\w+(?:\\s*,\\s*\\w+)*)\\s*(?=[=;,)\\[])").search_all(z):
			for nm in m.get_string(1).split(","):
				if outer.has(nm.strip_edges()) and not out.has(nm.strip_edges()):
					out.append(nm.strip_edges())
	return out


func _varyings(code: String, seen: Dictionary) -> int:
	var n := 0
	for z in code.split("\n"):
		var t := z.strip_edges()
		if t.begins_with("varying"):
			n += 1
		elif t.begins_with("#include") and not seen.has(t):
			seen[t] = true
			n += _varyings(FileAccess.get_file_as_string(t.get_slice("\"", 1)), seen)
	return n
