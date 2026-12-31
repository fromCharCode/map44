extends Node
## Hält die Bildrate auf Systemen ohne Metal: misst die Rechenzeit der Grafikkarte und nimmt bei Bedarf Aufwand zurück.
##
## Gilt nur bei automatischer 3D-Auflösung. Wer im Pausenmenü eine feste Auflösung wählt, behält sie. Die innere Auflösung sinkt in
## kleinen Schritten, FSR2 rechnet sie wieder hoch. Hat die Karte Luft, geht es zurück. Die gefundene Stufe steht in den
## Einstellungen und gilt ab dem nächsten Start.

const ZU_LANG := 14.5            # ms je Bild: ab hier eine Stufe sparen (60 Bilder/s brauchen 16,7)
const ZIEL := 12.5               # ms, die nach dem Wechsel erwartet werden
const LUFT := 13.0               # ms, die eine Stufe höher voraussichtlich höchstens kosten darf
const FENSTER := 1.0             # Sekunden je Messung
const VIEL := 17.5               # ms: So viel zu lang sieht man sofort, dann genügt eine Messung statt zweier
const RUHE := 4.0                # nach einem Wechsel nicht messen
const WARTEN := 20.0             # so lange muss Luft sein, bevor es wieder hoch geht
const PROBE := 4.5               # mal so lange, wenn die Rechnung keine Luft zeigt: Bei wenig Last takten Karten herunter und wirken langsamer
const BILD := 16.9               # ms je Bild: Nur wenn die Bildrate wirklich unter 60 liegt, wird gespart

var env: EnvManager
var zu_lang := ZU_LANG           # --bildrate=<ms> setzt eine andere Grenze (Test)

var _rid: RID
var _zeiten := PackedFloat32Array()
var _uhr := -8.0                 # Spielbeginn: erst laden lassen
var _knapp := 0                  # Messungen hintereinander über der Grenze
var _frei := 0.0                 # Sekunden mit Luft
var _geduld := 1.0
var _bilder := 0
var _hoch_seit := INF            # Sekunden seit dem letzten Schritt nach oben


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	_rid = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(_rid, true)


func _process(delta: float) -> void:
	if env.render_scale > 0.0:
		return
	_uhr += delta
	_hoch_seit += delta
	_bilder += 1
	if _uhr < 0.0:
		_bilder = 0
		return
	var ms := RenderingServer.viewport_get_measured_render_time_gpu(_rid)
	if ms > 0.0:
		_zeiten.append(ms)
	if _uhr < FENSTER:
		return
	var bild := _uhr * 1000.0 / _bilder
	_uhr = 0.0
	_bilder = 0
	if _zeiten.size() < 10:
		_zeiten.clear()
		return
	_zeiten.sort()
	var m := _zeiten[_zeiten.size() * 7 / 10]         # die längeren Bilder zählen, einzelne Ausreißer nicht
	_zeiten.clear()
	var grenze := zu_lang / ZU_LANG
	if m > zu_lang and bild > BILD * grenze:
		_frei = 0.0
		_knapp += 1
		if (_knapp >= 2 or m > VIEL * grenze) and env.sparen < EnvManager.SPAREN.size() - 1:
			var s := env.sparen + 1
			while s < EnvManager.SPAREN.size() - 1 and m * _anteil(s) / _anteil(env.sparen) > ZIEL * grenze:
				s += 1
			if _hoch_seit < 60.0:
				_geduld = minf(_geduld * 3.0, 30.0)            # die Stufe darüber war zu viel, so bald nicht wieder versuchen
			_setze(s, m)
		return
	_knapp = 0
	if env.sparen > 0 and bild < BILD * grenze:
		_frei += FENSTER
		var luft := m * _anteil(env.sparen - 1) / _anteil(env.sparen) < LUFT * grenze
		if _frei >= WARTEN * _geduld * (1.0 if luft else PROBE):
			_hoch_seit = 0.0
			_setze(env.sparen - 1, m)
	else:
		_frei = 0.0


static func _anteil(s: int) -> float:
	## Aufwand der Stufe gegenüber voller Güte: rund 60 % hängen an der Zahl der Bildpunkte (Loschwitzer Straße: 20,6 ms bei 87 %
	## innerer Auflösung, 18,0 bei 77 %, 15,7 bei 67 %, 14,0 bei 59 %)
	var f: float = EnvManager.SPAREN[s]
	return (0.4 + 0.6 * f * f) * (1.0 if s == 0 else 0.97)


func _setze(s: int, m: float) -> void:
	print("Bildrate: Grafikkarte braucht %.1f ms, Sparstufe %d -> %d" % [m, env.sparen, s])
	env.set_sparen(s)
	GameSettings.sparen = s
	GameSettings.save_settings()
	_knapp = 0
	_frei = 0.0
	_uhr = -RUHE
