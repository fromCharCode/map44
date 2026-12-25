extends SceneTree
## Welche geneigten Dächer sind im Luftbild rot, ohne dass die Kartendaten das wissen? Schreibt je Kachel die Kennungen (gid) der
## betroffenen Häuser. scripts/buildings.gd (_roof_tone) deckt sie mit Ziegeln, die zufällig braunen Dächer daneben mit Schiefer.
##   MAP44_DATA=<Kartendaten> DACH_AUS=godot/assets/models/facade/rote_daecher.json godot --headless --path godot --script ../tools/dachfarben.gd
## Rot heißt: Über 30 % der hellen Bildpunkte im Grundriss liegen im Farbton zwischen Orange und Rot (tex_ortho.res).
const P := {"rot": [[.52,.27,.20],[.46,.23,.17],[.58,.31,.22],[.40,.21,.17]], "dunkel": [[.20,.21,.24],[.25,.26,.29],[.17,.18,.20]], "mittel_braun": [[.36,.30,.27],[.44,.30,.24]], "mittel_grau": [[.30,.29,.29]]}
func klasse(c: String) -> String:
	if c.length() < 7: return "?"
	var v := [c.substr(1, 2).hex_to_int(), c.substr(3, 2).hex_to_int(), c.substr(5, 2).hex_to_int()]
	for k: String in P:
		for b: Array in P[k]:
			var f: float = (v[0] + v[1] + v[2]) / ((b[0] + b[1] + b[2]) * 255.0)
			if f >= 0.89 and f <= 1.11 and absf(v[0] - b[0] * f * 255.0) <= 1.3 and absf(v[1] - b[1] * f * 255.0) <= 1.3 and absf(v[2] - b[2] * f * 255.0) <= 1.3: return k
	return "sonst"
func _bild(r: Resource) -> Image:
	return r as Image if r is Image else (r as Texture2D).get_image()
var BASE := OS.get_environment("MAP44_DATA").trim_suffix("/") + "/tiles/"      # Ordner der Kartendaten
var _keys := PackedStringArray()
var _aus := {}
var _zahl := [0, 0, 0]
var _m := Mutex.new()
func _init() -> void:
	for k in DirAccess.get_directories_at(BASE):
		if FileAccess.file_exists(BASE + k + "/tex_ortho.res") and FileAccess.file_exists(BASE + k + "/city.json"): _keys.append(k)
	_keys.sort()
	var t0 := Time.get_ticks_msec()
	WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(_kachel, _keys.size(), 3))
	var f := FileAccess.open(OS.get_environment("DACH_AUS"), FileAccess.WRITE); var o := {}
	for k in _keys:
		if _aus.has(k): o[k] = _aus[k]
	f.store_string(JSON.stringify(o)); f.close()
	print("FERTIG %d Kacheln, %d geneigte Dächer ohne sichere Farbe gemessen, davon rot %d, ohne Messung %d, %d s" % [_keys.size(), _zahl[0], _zahl[1], _zahl[2], (Time.get_ticks_msec() - t0) / 1000])
	quit()
func _kachel(i: int) -> void:
	var k := _keys[i]; var img := _bild(ResourceLoader.load(BASE + k + "/tex_ortho.res", "", ResourceLoader.CACHE_MODE_IGNORE))
	if img.is_compressed(): img.decompress()
	var w := img.get_width(); var p := k.split("_"); var x0 := float(p[0]) * 1000.0 - 411000.0; var z0 := 5656200.0 - (float(p[1]) + 2.0) * 1000.0
	var l := []; var a := [0, 0, 0]
	for b: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(BASE + k + "/city.json"))["buildings"]:
		var ri = b.get("rinfo")
		if not ri is Dictionary or str(ri.get("shape", "flat")) == "flat" or (b["rings"] as Array).is_empty() or str(b.get("gid", "")) == "": continue
		if klasse(str(b.get("roof_col"))) in ["rot", "sonst", "?"]: continue
		var ring := PackedVector2Array(); var r := Rect2(b["rings"][0][0][0], b["rings"][0][0][1], 0, 0)
		for q: Array in b["rings"][0]: ring.append(Vector2(q[0], q[1])); r = r.expand(Vector2(q[0], q[1]))
		var n := 0; var rot := 0; var st := 0.5 if r.get_area() < 120.0 else 0.8; var y := r.position.y + 0.3
		while y < r.end.y:
			var x := r.position.x + 0.3
			while x < r.end.x:
				var ix := int((x - x0) / 2000.0 * w); var iy := int((y - z0) / 2000.0 * w)
				if ix >= 0 and iy >= 0 and ix < w and iy < w and Geometry2D.is_point_in_polygon(Vector2(x, y), ring):
					var c := img.get_pixel(ix, iy)
					if c.v > 0.27: n += 1; rot += int((c.h < 0.078 or c.h > 0.94) and c.s > 0.196)
				x += st
			y += st
		if n < 20: a[2] += 1; continue
		a[0] += 1
		if float(rot) / n > 0.30: a[1] += 1; l.append(str(b["gid"]))
	_m.lock(); _aus[k] = l; for j in 3: _zahl[j] += a[j]
	_m.unlock()
