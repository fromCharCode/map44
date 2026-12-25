extends RefCounted
## Zwischenspeicher für den Straßenraum einer Kachel: Bordlinien, Freitreppen, fertige Bodenmaske und die Höhen, die der Bau
## gegenüber dem Kartenraster ändert. Gerechnet wird das beim ersten Besuch (Terrain.set_roads), danach nur noch gelesen.
##
## Gültig ist eine Datei nur, wenn Bauform (CACHE_VER), Prüfsumme der Eingaben, Länge und Prüfsumme des Inhalts stimmen. In
## der Entwicklung zählt auch der Quelltext der beteiligten Skripte dazu, im exportierten Spiel gibt es ihn nicht: Wer am
## Verfahren etwas ändert, erhöht deshalb CACHE_VER. Geschrieben wird in eine Nebendatei, die erst vollständig umbenannt wird.
## Höhen, Kollision und Kartendaten ändern andere Skripte zur Laufzeit, bevor die Straßen entstehen (Wahrzeichen, Elbbrücken,
## Altstadt in tile.gd). Ihre Prüfsummen vergleicht deshalb erst Terrain.set_roads ("ids"), nicht schon der Schlüssel.
## Schritte, die neben den Höhen auch Netze oder Körper anlegen (Terrain._landings), laufen bei jedem Besuch. Dafür hält die
## Datei unter "vor" den Stand davor, die Prüfsummen danach und den Ausschnitt der Bodenmaske, den diese Schritte lesen;
## "h" und "col" zählen dann ab diesem Stand.
## Vorgebacken liegt die Datei im Datenpaket neben den Kacheltexturen (Terrain.bake_street).

const CACHE_VER := 21
const MAGIC := 0x5334344D
const HEAD := 52                         # Bytes vor dem Inhalt
const NAME := "strasse.bin"
const CODE := ["curb_lines.gd", "terrain.gd", "street_cache.gd", "road_fix.gd", "short_decks.gd"]
const CODE_FREMD := ["landings.gd", "carola.gd", "rail_dam.gd", "bridge_ground.gd", "brook.gd", "bridge_ends.gd", "stream_walls.gd", "stream_bank.gd", "elb_bridge_ends.gd"]        # zählt mit, darf aber fehlen
# Felder der Kartendaten, die terrain.gd und curb_lines.gd lesen
const CITY := ["roads", "rails", "crossings", "barriers", "steps", "height_caps", "_ohne_bord", "_fahrbahn"]
const KEYS := ["p", "n", "y", "h", "d", "e", "isl"]


static func user_file(tile: String) -> String:
	return TexLib.CACHE_DIR + "strasse_" + tile + ".bin"


static func md5(a: PackedFloat32Array) -> PackedByteArray:
	var ctx := HashingContext.new()
	ctx.start(HashingContext.HASH_MD5)
	if not a.is_empty():
		ctx.update(a.to_byte_array())
	return ctx.finish()


static func city_id(city: Dictionary) -> PackedByteArray:
	## Prüfsumme der Kartendaten, die der Straßenraum liest, so wie sie beim Bau vorliegen
	var ctx := HashingContext.new()
	ctx.start(HashingContext.HASH_MD5)
	ctx.update(var_to_bytes(CITY.map(func(k: String) -> Variant: return city.get(k))))
	return ctx.finish()


static func key(dir: String, tile: String, consts: Array) -> PackedByteArray:
	## 16 Bytes Dateien und Konstanten, 16 Bytes Quelltext (Nullen, wenn er nicht vorliegt)
	var ctx := HashingContext.new()
	ctx.start(HashingContext.HASH_MD5)
	ctx.update(var_to_bytes(consts))
	for fn: String in [dir + "city.json", dir + "terrain.json", dir + "splat0.png",
			"res://assets/strasse/boden.json", "res://assets/strasse/gleis/" + tile + ".json",
			"res://assets/strasse/wege/" + tile + ".json", "res://assets/strasse/korrektur/" + tile + ".json",
			"res://assets/bruecken/bahndamm.json",
			"res://assets/bruecken/boden.json",
			"res://assets/bruecken/baeche/" + tile + ".json",
			"res://assets/bruecken/enden.json",
			"res://assets/bruecken/ufermauern.json",
			"res://assets/models/loebtau/weisseritz/senken.json",
			"res://assets/models/bruecken/enden.json",
			"res://assets/models/loebtau/weisseritz/enden.json",
			"res://assets/bruecken/carola.json",
			"res://assets/bruecken/carola_netz.json"]:
		ctx.update((FileAccess.get_md5(fn) + ";").to_utf8_buffer())
	# Schalter der Einträge in korrektur/<kachel>.json. Ohne ihn bleibt der Schlüssel, wie er war
	ctx.update((tile + OS.get_environment("MAP44_BREITEN")).to_utf8_buffer())
	var res := ctx.finish()
	var src := HashingContext.new()
	src.start(HashingContext.HASH_MD5)
	for fn: String in CODE:
		if not FileAccess.file_exists("res://scripts/" + fn):
			res.resize(32)
			return res
		src.update(FileAccess.get_file_as_bytes("res://scripts/" + fn))
	for fn: String in CODE_FREMD:
		src.update((FileAccess.get_md5("res://scripts/" + fn) + ";").to_utf8_buffer())
	res.append_array(src.finish())
	return res


static func read(path: String, want: PackedByteArray) -> Dictionary:
	## Inhalt oder {}: fehlende, veraltete, abgebrochene oder beschädigte Dateien gelten als nicht vorhanden
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null or f.get_length() < HEAD:
		return {}
	if f.get_32() != MAGIC or f.get_32() != CACHE_VER or f.get_buffer(16) != want.slice(0, 16):
		return {}
	var code := f.get_buffer(16)
	var own := want.slice(16)
	if own.count(0) < 16 and code != own:
		return {}
	var raw := f.get_32()
	var n := f.get_32()
	var sum := f.get_32()
	if f.get_length() != HEAD + n:
		return {}
	var pack := f.get_buffer(n)
	if pack.size() != n or (hash(pack) & 0xffffffff) != sum:
		return {}
	var v = bytes_to_var(pack.decompress(raw, FileAccess.COMPRESSION_ZSTD))
	return v if v is Dictionary and (v as Dictionary).has_all(["bord", "treppen", "lift", "h", "col", "maske", "ids"]) else {}


static func write(path: String, id: PackedByteArray, data: Dictionary) -> int:
	## Größe der Datei in Bytes, 0 bei einem Fehler (dann wird beim nächsten Besuch wieder gerechnet)
	var raw := var_to_bytes(data)
	var pack := raw.compress(FileAccess.COMPRESSION_ZSTD)
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var tmp := path + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		return 0
	f.store_32(MAGIC)
	f.store_32(CACHE_VER)
	f.store_buffer(id)
	f.store_32(raw.size())
	f.store_32(pack.size())
	f.store_32(hash(pack) & 0xffffffff)
	f.store_buffer(pack)
	var ok := f.get_error() == OK
	f.close()
	if not ok or DirAccess.rename_absolute(tmp, path) != OK:
		DirAccess.remove_absolute(tmp)
		return 0
	return HEAD + pack.size()


static func pack_curbs(curbs: Array) -> Dictionary:
	## alle Linien hintereinander, dazu die Punktzahl je Linie (negativ = geschlossen)
	var res := {"m": PackedInt32Array()}
	for k: String in KEYS:
		res[k] = curbs[0][k].duplicate() if not curbs.is_empty() else null
		for i in range(1, curbs.size()):
			res[k].append_array(curbs[i][k])
	for c: Dictionary in curbs:
		res["m"].append(-c["p"].size() if bool(c["closed"]) else c["p"].size())
	return res


static func unpack_curbs(q: Dictionary) -> Array:
	var res: Array = []
	var o := 0
	for m: int in q["m"]:
		var c := {"closed": m < 0}
		for k: String in KEYS:
			c[k] = q[k].slice(o, o + absi(m))
		o += absi(m)
		res.append(c)
	return res


static func diff(a: PackedFloat32Array, b: PackedFloat32Array) -> Array:
	## geänderte Werte als [Anfang und Länge je Lauf, Werte]
	const B := 80
	var runs := PackedInt32Array()
	var val := PackedFloat32Array()
	var end := -1
	for o in range(0, b.size(), B):
		var x := a.slice(o, o + B)
		var y := b.slice(o, o + B)
		if x == y:
			continue
		for i in y.size():
			if x[i] != y[i]:
				if o + i == end:
					runs[runs.size() - 1] += 1
				else:
					runs.append(o + i)
					runs.append(1)
				end = o + i + 1
				val.append(y[i])
	return [runs, val]


static func apply(h: PackedFloat32Array, d: Array) -> void:
	var runs: PackedInt32Array = d[0]
	var val: PackedFloat32Array = d[1]
	var j := 0
	for i in range(0, runs.size(), 2):
		var o := runs[i]
		for q in runs[i + 1]:
			h[o + q] = val[j]
			j += 1
