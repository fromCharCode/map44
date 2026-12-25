extends RefCounted
## Zwischenspeicher für die beiden teuren Schritte der Kartenbrücken: eingepasste Geländer (Roads._fit_rails) und die Flächen des
## Mauerwerks (BridgeMasonry.collect). Beide hängen nur von ihren Eingaben ab, der Schlüssel ist deshalb deren Prüfsumme; was
## andere Schritte vorher an den Kacheldaten ändern, zählt von selbst mit. Gerechnet wird beim ersten Besuch, danach gelesen.
##
## Aufbau und Prüfung der Datei wie in street_cache.gd: Bauform, Prüfsumme der Eingaben und des Quelltexts, Länge und Prüfsumme
## des Inhalts müssen stimmen. Im exportierten Spiel zählen die
## übersetzten Skripte. Wer das Verfahren ändert, erhöht zusätzlich CACHE_VER, falls auch die einmal nicht lesbar sind.

const CACHE_VER := 1
const MAGIC := 0x4234344D
const HEAD := 52                         # Bytes vor dem Inhalt
const CODE := ["bridge_cache.gd", "bridge_masonry.gd", "bridge_pen.gd", "bridge_parts.gd", "roads.gd"]
const FIELDS := ["v", "n", "tg", "uv", "uv2", "col", "idx"]

static var aktiv := true                 # Prüfläufe schalten den Speicher ab
static var treffer := 0                  # gelesene Dateien seit dem Start (Diagnose)
static var _code := PackedByteArray()    # Prüfsumme des Quelltexts, einmal je Programmlauf
static var _lock := Mutex.new()


static func file(tile: String, part: String) -> String:
	return TexLib.CACHE_DIR + "bruecken_%s_%s.bin" % [tile, part]


static func rails(tile: String, inputs: Array, make: Callable) -> Array:
	return _hole(tile, "gelaender", inputs, make, func(a: Array) -> Array: return a, func(a: Array) -> Array: return a)


static func masonry(tile: String, data: Dictionary) -> Array:
	return _hole(tile, "mauerwerk", [data], BridgeMasonry.collect.bind(data), _pack, _unpack)


static func _hole(tile: String, part: String, inputs: Array, make: Callable, pack: Callable, unpack: Callable) -> Array:
	if tile == "" or not aktiv:
		return make.call()
	var id := _md5(var_to_bytes(inputs))
	id.append_array(_source())
	var got = _read(file(tile, part), id)
	if got is Array:
		treffer += 1
		return unpack.call(got)
	var res: Array = make.call()
	if not res.is_empty():
		_write(file(tile, part), id, pack.call(res))
	return res


static func _pack(res: Array) -> Array:
	## Netze der Konsolen stehen nur mit ihrem Schlüssel in der Datei, ihre Lagen als flache Zahlenreihe
	var out: Array = []
	for pens: Dictionary in res:
		var o := {}
		for k: Vector2i in pens:
			var p: BridgePen = pens[k]
			var e: Array = []
			for f: String in FIELDS:
				e.append(p.get(f))
			var st := {}
			for m: Mesh in p.stamps:
				var fl := PackedVector3Array()
				for x: Transform3D in p.stamps[m]:
					fl.append_array([x.basis.x, x.basis.y, x.basis.z, x.origin])
				st[BridgeMasonry.stamp_key(m)] = fl
			e.append(st)
			o[k] = e
		out.append(o)
	return out


static func _unpack(got: Array) -> Array:
	var out: Array = []
	for o: Dictionary in got:
		var pens := {}
		for k: Vector2i in o:
			var e: Array = o[k]
			var p := BridgePen.new()
			for i in FIELDS.size():
				p.set(FIELDS[i], e[i])
			var st: Dictionary = e[FIELDS.size()]
			for q: Vector2i in st:
				var fl: PackedVector3Array = st[q]
				var xfs: Array = []
				for i in range(0, fl.size(), 4):
					xfs.append(Transform3D(fl[i], fl[i + 1], fl[i + 2], fl[i + 3]))
				p.stamps[BridgeMasonry.stamp_mesh(q)] = xfs
			pens[k] = p
		out.append(pens)
	return out


static func _md5(b: PackedByteArray) -> PackedByteArray:
	var ctx := HashingContext.new()
	ctx.start(HashingContext.HASH_MD5)
	if not b.is_empty():
		ctx.update(b)
	return ctx.finish()


static func _source() -> PackedByteArray:
	## Prüfsumme der beteiligten Skripte. Im exportierten Spiel liegen sie nur übersetzt vor (.gdc), auch das genügt
	_lock.lock()
	if _code.is_empty():
		var all := PackedByteArray()
		for fn: String in CODE:
			var path := "res://scripts/" + fn
			if not FileAccess.file_exists(path):
				path += "c"
			if FileAccess.file_exists(path):
				all.append_array(FileAccess.get_file_as_bytes(path))
		_code = _md5(all)
	_lock.unlock()
	return _code


static func _read(path: String, want: PackedByteArray) -> Variant:
	## Inhalt oder null: fehlende, veraltete, abgebrochene oder beschädigte Dateien gelten als nicht vorhanden
	if not FileAccess.file_exists(path):
		return null
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null or f.get_length() < HEAD:
		return null
	if f.get_32() != MAGIC or f.get_32() != CACHE_VER or f.get_buffer(16) != want.slice(0, 16):
		return null
	if f.get_buffer(16) != want.slice(16):
		return null
	var raw := f.get_32()
	var n := f.get_32()
	var sum := f.get_32()
	if f.get_length() != HEAD + n:
		return null
	var pack := f.get_buffer(n)
	if pack.size() != n or (hash(pack) & 0xffffffff) != sum:
		return null
	return bytes_to_var(pack.decompress(raw, FileAccess.COMPRESSION_ZSTD))


static func _write(path: String, id: PackedByteArray, data: Array) -> void:
	## erst in eine Nebendatei, die nur vollständig umbenannt wird
	var raw := var_to_bytes(data)
	var pack := raw.compress(FileAccess.COMPRESSION_ZSTD)
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var tmp := path + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		return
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
