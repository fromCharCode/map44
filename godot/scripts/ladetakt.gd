class_name Ladetakt
extends RefCounted
## Bremst den Kachelfaden, damit der Hauptfaden beim Nachladen flüssig bleibt.
##
## Netze und MultiMeshes, die der Kachelfaden anlegt, stellt Godot in eine Warteschlange. Auf die Grafikkarte kommen sie erst
## durch den Hauptfaden, beim nächsten Aufruf an den RenderingServer, egal wo im Bild. Liefert der Kachelfaden schneller nach,
## als der Hauptfaden abarbeitet, bleibt er darin hängen: gemessen bis 37 ms, 94 Bilder über 25 ms in 30 Sekunden Fahrt gegen
## 6 ohne Nachladen. Deshalb gibt der Kachelfaden je Bild nur eine begrenzte Menge ab und wartet dann auf das nächste.
##
## Beim Laden vor Spielbeginn und beim Bau auf dem Hauptfaden (World.load_now) wird nicht gebremst.

const JE_BILD := 900                # Menge je Bild, grob in Mikrosekunden des Hauptfadens
const NETZ := 60                    # Grundkosten je Netz oder MultiMesh, dazu 1 je PUNKTE Eckpunkte
const PUNKTE := 60
const EXEMPLARE := 40
const BYTES := 4096                 # Textur: 1 je so viele Bytes, ab 4 MB wartet der Faden also immer
const WARTEN := 50                  # ms

static var an := false              # setzt main.gd, sobald gespielt wird
static var gewartet := 0            # ms, für --attachtrace
static var _offen := 0              # nur der Kachelfaden schreibt hier


static func netz(arr: Array) -> void:
	## nach jedem add_surface_from_arrays
	if not an:
		return
	var v: Variant = arr[Mesh.ARRAY_VERTEX]
	menge(NETZ + (v.size() / PUNKTE if v != null else 0))


static func bild(img: Image) -> ImageTexture:
	## Große Textur anlegen und danach das nächste Bild abwarten. Höhenkarte, Bodenmaske und Belagsbilder einer Kachel kamen sonst mit bis zu 50 MB
	## in einem Bild an, das stand dann 55 bis 88 ms (gemessen unter Vulkan, einzeln 13 bis 29 ms)
	var t := ImageTexture.create_from_image(img)
	menge(img.get_data_size() / BYTES)
	return t


static func szenen(pfade: Array) -> Dictionary:
	## Mehrere Modelle zugleich laden: Pfad -> PackedScene, fehlende stehen nicht drin. Nacheinander kostet das ein Vielfaches. Ohne Grafik (--headless,
	## Prüfläufe) doch nacheinander, der Ersatz-Renderer stürzt beim gleichzeitigen Anlegen der Netze vereinzelt ab (wie blasewitz_villen.gd)
	var einzeln := DisplayServer.get_name() == "headless"
	var da: Array = []
	for p: String in pfade:
		if ResourceLoader.exists(p) and not p in da and (einzeln or ResourceLoader.load_threaded_request(p, "PackedScene") == OK):
			da.append(p)
	var erg := {}
	for p: String in da:
		var s := (load(p) if einzeln else ResourceLoader.load_threaded_get(p)) as PackedScene
		if s != null:
			erg[p] = s
	return erg


static func viele(mm: MultiMesh) -> void:
	## nach dem Füllen eines MultiMesh
	if an:
		menge(NETZ + mm.instance_count / EXEMPLARE)


static func menge(us: int) -> void:
	if not an or OS.get_thread_caller_id() == OS.get_main_thread_id():
		return
	_offen += us
	if _offen < JE_BILD:
		return
	_offen = 0
	var bild := Engine.get_process_frames()
	# Höchstens WARTEN lang: Hält der Kachelfaden hier eine Sperre, auf die der Hauptfaden wartet, käme sonst nie ein neues Bild
	var t0 := Time.get_ticks_msec()
	while an and not World.quitting and Engine.get_process_frames() == bild and Time.get_ticks_msec() - t0 < WARTEN:
		OS.delay_usec(300)
	gewartet += Time.get_ticks_msec() - t0


# --- Freigeben in kleinen Mengen --------------------------------------------------------------------------------------------
# Ein Netz verschwindet erst zwei Bilder nach seiner letzten Verwendung von der Grafikkarte, und zwar im Hauptfaden. Die Einzelteile eines
# großen Bauwerks haben Tausende Puffer: Gingen sie auf einmal, stand das Bild unter Vulkan 0,1 bis 0,6 s. Deshalb hält sie diese Liste
# fest und lässt je Bild nur wenige los.
const PUFFER_JE_BILD := 240

static var _abfall: Array[Mesh] = []
static var _abfall_sperre := Mutex.new()


static func freigeben(m: Mesh) -> void:
	if m == null or m is Netzplatz or not an or World.quitting:         # hinter dem Ladebild darf alles auf einmal gehen
		return
	_abfall_sperre.lock()
	_abfall.append(m)
	_abfall_sperre.unlock()


## Einmal je Bild im Hauptfaden (World._process)
static func aufraeumen() -> void:
	if _abfall.is_empty():
		return
	_abfall_sperre.lock()
	var n := 0
	while n < PUFFER_JE_BILD and not _abfall.is_empty():
		n += 20 * maxi(_abfall.pop_back().get_surface_count(), 1)     # Eckpunkte, Merkmale, Indizes je vereinfachter Stufe, dazu das Schattennetz
	_abfall_sperre.unlock()


# --- Kollisionsnetze der Bauwerke -----------------------------------------------------------------------------------------
# Mesh.get_faces() liest das Netz von der Grafikkarte zurück. Dafür wartet der Hauptfaden, bis sie mit allem fertig ist, und das
# mehrfach je Bauwerk (Carolabrücke: 130-mal). scripts/dev/kollision_vorrat.gd legt die Dreiecke deshalb vorab ab.
const VORRAT := "res://assets/kollision.res"
static var _netze := {}             # Modelldatei + "/" + Netzname -> PackedVector3Array
static var _stand := {}             # Modelldatei -> Prüfsumme beim Ablegen
static var _geladen := false
static var _sperre := Mutex.new()


static func schluessel(m: Mesh) -> String:
	return _datei(m) + "/" + m.resource_name


static func _datei(m: Mesh) -> String:
	return (m as Netzplatz).datei if m is Netzplatz else m.resource_path.get_slice("::", 0)


static func flaechen(m: Mesh) -> PackedVector3Array:
	if not m is Netzplatz and m.get_surface_count() == 0:       # Blasewitz: Die Dreiecke kommen dort aus der Sammeldatei (haus_sammel.gd)
		return PackedVector3Array()
	_sperre.lock()
	if not _geladen:
		_geladen = true
		if ResourceLoader.exists(VORRAT):
			var v: Resource = load(VORRAT)
			_netze = v.get_meta("netze")
			_stand = v.get_meta("stand")
	var k := schluessel(m)
	var datei := _datei(m)
	if OS.has_feature("editor") and _stand.has(datei) and _stand[datei] != "" and FileAccess.file_exists(datei):      # im Paket fehlt die Modelldatei
		# Entwicklerstand: Ein neueres Modell macht den Vorrat ungültig
		if FileAccess.get_md5(datei) != _stand[datei]:
			push_warning("Kollisionsvorrat veraltet, scripts/dev/kollision_vorrat.gd ausführen: " + datei)
			_stand.erase(datei)
			for q: String in _netze.keys():
				if q.begins_with(datei + "/"):
					_netze.erase(q)
		else:
			_stand[datei] = ""
	var f: PackedVector3Array = _netze.get(k, PackedVector3Array())
	_sperre.unlock()
	if f.is_empty():
		if OS.has_feature("editor"):
			print("Kollisionsvorrat: fehlt ", k)
		if m is Netzplatz:
			return (((load(Geruest.teile_datei(datei)) as Resource).get_meta("netze") as Dictionary)[(m as Netzplatz).kennung] as Mesh).get_faces()
		return m.get_faces()
	return f
