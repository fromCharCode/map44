class_name Erlebnisse
extends RefCounted
## Gemeinsame Liste von allem, was man zu Fuß starten kann: mitfahren, sich hinsetzen, an Bord gehen, ein Haus betreten.
## Jedes Modul meldet seine Angebote hier an. Die Taste (main.gd) und der Hinweis (hud.gd) kennen nur diese Liste, deshalb gibt es überall
## dieselbe Taste (Eingabe, am Gamepad Y) und denselben Hinweis, und zwei Angebote am selben Ort streiten sich nicht: Das nächste gewinnt.
##
##   Erlebnisse.anmelden(&"glocke", {
##       "ort": func() -> Vector3: return Vector3(12.0, 113.0, -40.0),     # Vector3.INF = gerade nirgends
##       "reichweite": 2.5,                                                # Meter
##       "text": func() -> String: return "Glocke läuten",                 # leer = gerade nicht verfügbar
##       "start": func(main: Node) -> void: _laeuten(),
##       "ende": func(main: Node) -> void: _aufhoeren(),
##   })
##
## Pflicht sind diese fünf Schlüssel. Wahlweise dazu:
##   "aktiv"      Callable -> bool. Läuft das Erlebnis noch? Fehlt der Schlüssel, läuft es von start bis zum nächsten Tastendruck (ende).
##                Was sofort vorbei ist, gibt hier false zurück. Wer selbst zum Schluss kommt, kann auch beendet(id) aufrufen.
##   "bereit"     Callable -> bool. false = der Text ist nur eine Auskunft („fährt ab 9:30 Uhr“), die Taste tut nichts
##   "eingabe"    Callable(delta: float) -> bool, je Bild während des Erlebnisses. true = die übrigen Tasten zu Fuß ruhen
##   "abbruch"    Callable(main), statt ende bei der Straßenwahl: nur aufräumen, die Figur wird gleich versetzt
##   "anzeige"    Callable -> Dictionary für die Tafel unten rechts: {linie, ziel, halt, rest, wunsch, hinweis}
##   "ende_text"  String, was die Taste währenddessen tut, Vorgabe „beenden“
##
## ort und text werden acht Mal je Sekunde gefragt, aber nur zu Fuß. Teure Suche gehört trotzdem nicht hinein.

const PFLICHT := ["ort", "reichweite", "text", "start", "ende"]
const TAKT := 0.12

static var _liste := {}             # id -> Angebot
static var _nah: Array = []         # [id, Text, bereit] des nächsten Angebots, leer = keines
static var _laufend: Array = []     # [id] des laufenden Erlebnisses
static var _t := 0.0


static func anmelden(id: StringName, angebot: Dictionary) -> void:
	for k: String in PFLICHT:
		if not angebot.has(k):
			push_error("Erlebnis %s: Schlüssel %s fehlt" % [id, k])
			return
	_liste[id] = angebot


static func abmelden(id: StringName) -> void:
	_liste.erase(id)
	beendet(id)
	if not _nah.is_empty() and _nah[0] == id:
		_nah = []


## Das Erlebnis ist von selbst zu Ende gegangen
static func beendet(id: StringName) -> void:
	if not _laufend.is_empty() and _laufend[0] == id:
		_laufend = []


## Laufendes Erlebnis, leer = keines
static func laeuft() -> StringName:
	if _laufend.is_empty():
		return &""
	var a: Dictionary = _liste.get(_laufend[0], {})
	if a.is_empty() or not (a["ende"] as Callable).is_valid() or (a.has("aktiv") and not bool((a["aktiv"] as Callable).call())):
		_laufend = []
		return &""
	return _laufend[0]


static func starten(main: Node, id: StringName) -> void:
	if not _liste.has(id) or laeuft() != &"":
		return
	_nah = []
	_t = 0.8                         # nach dem Aussteigen nicht sofort wieder anbieten
	_laufend = [id]
	((_liste[id] as Dictionary)["start"] as Callable).call(main)


## Straßenwahl oder Einsteigen ins Taxi: alles zurück auf Anfang
static func abbrechen(main: Node) -> void:
	var id := laeuft()
	_nah = []
	if id == &"":
		return
	var a: Dictionary = _liste[id]
	((a["abbruch"] if a.has("abbruch") else a["ende"]) as Callable).call(main)
	_laufend = []


## Aus main._foot_input, je Bild zu Fuß. true = die Tasten sind hier verbraucht. taxi_nah: Am eigenen Wagen gehört die Taste dem Taxi
static func eingabe(main: Node, delta: float, taxi_nah: bool) -> bool:
	if not main.on_foot():
		_nah = []
		return false
	var pad: bool = main._pad_last and not Input.get_connected_joypads().is_empty()
	var taste := Input.is_action_just_pressed("leave_car") or (pad and Input.is_action_just_released("camera"))
	var id := laeuft()
	if id != &"":
		_nah = []
		var a: Dictionary = _liste[id]
		if taste:
			(a["ende"] as Callable).call(main)
			if not a.has("aktiv"):
				_laufend = []
			return true
		return a.has("eingabe") and bool((a["eingabe"] as Callable).call(delta))
	if taxi_nah:
		_nah = []
		return false
	_t -= delta
	if _t <= 0.0:
		_t = TAKT
		_suchen(main.walker.global_position)
	if taste and not _nah.is_empty():
		if _nah[2]:
			starten(main, _nah[0])
		return true
	return false


static func _suchen(p: Vector3) -> void:
	_nah = []
	var best := INF
	for id: StringName in _liste.keys():
		var a: Dictionary = _liste[id]
		var ort: Callable = a["ort"]
		if not ort.is_valid():
			_liste.erase(id)              # das Modul gibt es nicht mehr, etwa weil seine Kachel entladen ist
			continue
		var o: Vector3 = ort.call()
		if not o.is_finite():
			continue
		var d := o.distance_to(p)
		if d > float(a["reichweite"]) or d >= best:
			continue
		var text := String((a["text"] as Callable).call())
		if text == "":
			continue
		best = d
		_nah = [id, text, not a.has("bereit") or bool((a["bereit"] as Callable).call())]


## Für die HUD: {text, taste} des nächsten Angebots, leer = keines
static func hinweis() -> Dictionary:
	return {} if _nah.is_empty() else {"text": _nah[1], "taste": _nah[2]}


## Für die HUD: Tafel des laufenden Erlebnisses, leer = keines läuft
static func anzeige() -> Dictionary:
	var id := laeuft()
	if id == &"":
		return {}
	var a: Dictionary = _liste[id]
	if a.has("anzeige"):
		return (a["anzeige"] as Callable).call()
	return {"linie": "", "ziel": "", "halt": "", "rest": "", "wunsch": false, "hinweis": "Eingabe: %s" % a.get("ende_text", "beenden")}
