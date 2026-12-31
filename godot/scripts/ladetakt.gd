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


# --- Kollisionsnetze der Bauwerke -----------------------------------------------------------------------------------------
# Mesh.get_faces() liest das Netz von der Grafikkarte zurück. Dafür wartet der Hauptfaden, bis sie mit allem fertig ist, und das
# mehrfach je Bauwerk (Carolabrücke: 130-mal). scripts/dev/kollision_vorrat.gd legt die Dreiecke deshalb vorab ab.
const VORRAT := "res://assets/kollision.res"
static var _netze := {}             # Modelldatei + "/" + Netzname -> PackedVector3Array
static var _stand := {}             # Modelldatei -> Prüfsumme beim Ablegen
static var _geladen := false
static var _sperre := Mutex.new()


static func schluessel(m: Mesh) -> String:
	return m.resource_path.get_slice("::", 0) + "/" + m.resource_name


static func flaechen(m: Mesh) -> PackedVector3Array:
	_sperre.lock()
	if not _geladen:
		_geladen = true
		if ResourceLoader.exists(VORRAT):
			var v: Resource = load(VORRAT)
			_netze = v.get_meta("netze")
			_stand = v.get_meta("stand")
	var k := schluessel(m)
	var datei := m.resource_path.get_slice("::", 0)
	if OS.has_feature("editor") and _stand.has(datei) and _stand[datei] != "":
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
		return m.get_faces()
	return f
