class_name Peds
extends Node3D
## Fußgänger: gehen auf Gehweg-Pfaden (um Fahrbahnbreite/2 + 1,4 m versetzte Straßenlinien) rund um den Fokus.
## Nicht-physikalisch; spawnen/despawnen wie der Verkehr.
##
## Verhalten (Kennwerte stehen an den Stellen im Code):
##  - Tempo: Erwachsene um 1,34 m/s (Streuung 0,17), Kinder um 1,10, Ältere um 0,92, etwa jeder Achte eilig
##    (1,7–2,05 m/s); die Animation läuft im Verhältnis Tempo / Gangart-Tempo der Figur (kein Gleiten).
##  - Spur: jeder hält seine Spur (rechts der Wegmitte), weicht festen Hindernissen (Bäume, Masten, Möbel, parkende
##    Autos) und anderen Menschen seitlich aus, überholt Langsamere, geht bei Gegenverkehr rechts vorbei und wird
##    langsamer, wenn kein Platz ist. Nie näher als 0,4 m an die Bordsteinkante.
##  - Fahrbahn: 1,25 m voraus wird geprüft, ob Fahrbahn kommt (Einmündung, Überweg, Kreuzung). Gequert wird nur, wenn
##    kein Fahrzeug die Querungslinie in Querungszeit + 2,5 s erreicht; an Ampelknoten zusätzlich nur, wenn alle
##    Zufahrten längs der gequerten Fahrbahn Rot zeigen (SignalCtl). Sonst am Rand warten und schauen ("Look").
##  - Wege: am Wegende weiter auf dem Anschlussweg, an Ecken auf den Gehweg der Querstraße, an Überwegen
##    (city["crossings"]) auf die andere Straßenseite; nur wenn nichts anschließt, umkehren. Hauptstraßen (MAIN) quert
##    niemand außerhalb von Ampel und Überweg. Gehwege enden vor fremden Fahrbahnen und Gleisen, siehe side_walks().
##  - Aufenthalt: vor Schaufenstern stehen bleiben, an Haltestellen warten, aufs Handy schauen, in Gruppen reden;
##    etwa jeder Fünfte ist zu zweit unterwegs (Kinder meist mit Erwachsenen).
##  - Autos: fährt ein Fahrzeug auf jemanden zu, springt er seitlich weg; mitten auf der Fahrbahn rennt er hinüber.
##    Für den Verkehr stehen Peds.on_road_pts / Peds.zebra_waits bereit (Autos halten davor, siehe ai_car.gd).
##  - Anzahl: target_count x Tageszeit (DAY_CURVE) x Wetter (Regen 0,4) x Lage (Läden und Plätze im Umkreis: 0,22 .. 1,4).
##  - Entfernungsstufen: bis 50 m jedes Bild, bis 100 m jedes zweite, darüber jedes vierte; Schatten bis 60 m;
##    Straßen- und Autoprüfungen nur bis 110 m; ab 170 m entfernt.
##
## Figuren: tools/blender/peds_build.py (je Figur ein Mesh, eine Oberfläche; Teilnummer und Helligkeit in der UV,
## Farben je Figur über Instanz-Uniforms von ped.gdshader). Sichtprüfung: tools/blender/peds_check.gd.
## Entwickler-Optionen (nach "--"): --pedparade  alle Figuren in einer Reihe vor der Kamera,
##                                  --peddebug   alle 2 s Zustände und Rechenzeit, jede Querung mit Ampelstand,
##                                  --peddump=<datei>  alle 0,5 s Lagen aller Figuren und Fahrzeuge als JSON-Zeilen.

## Datei, Art (f Frau, m Mann, k Kind, a älter), Schrittzyklus Gehen (m), Laufen (m) – Ausgabe von peds_build.py
## (die Schrittzyklen liest setup() aus den Modellen selbst; die Zahlen hier gelten nur, wenn dort nichts steht)
const MODELS := [
	["ped_frau1", "f", 1.263, 1.903],
	["ped_frau2", "f", 1.233, 1.858],
	["ped_frau3", "f", 1.286, 1.937],
	["ped_frau4", "f", 1.248, 1.880],
	["ped_frau5", "f", 1.218, 1.835],
	["ped_frau6", "f", 1.301, 1.960],
	["ped_mann1", "m", 1.361, 2.050],
	["ped_mann2", "m", 1.331, 2.005],
	["ped_mann3", "m", 1.399, 2.107],
	["ped_mann4", "m", 1.316, 1.982],
	["ped_mann5", "m", 1.346, 2.028],
	["ped_kind1", "k", 0.897, 1.405],
	["ped_kind2", "k", 0.828, 1.297],
	["ped_seniorin", "a", 0.950, 1.801],
	["ped_senior", "a", 1.055, 1.937],
]
## Haltungen, die eine Figur nicht zeigt. Phone: Die Tasche hängt fest an der rechten Hand und stünde waagerecht in der Luft
## (tools/blender/peds_build.py: acc handtasche, aktentasche). Look: Das Kinn hängt nur halb am Kopf und verzieht sich beim Drehen
const OHNE := {"ped_frau5": "Phone", "ped_mann2": "Phone", "ped_seniorin": "Phone", "ped_frau1": "Look", "ped_mann1": "Look"}
const DIR := "res://assets/models/peds/"
const CELL := 100.0          # Raster der Wege und Aufenthaltsorte
const ECELL := 20.0          # Raster der Wegenden
const OCELL := 4.0           # Raster fester Hindernisse
const PCELL := 3.0           # Raster der Fußgänger
const CCELL := 24.0          # Raster der Fahrzeuge
const SCELL := 60.0          # Raster der Ampelknoten
const FAR := 170.0           # ab hier wird entfernt
const MAIN := ["primary", "secondary"]         # queren nur an Ampel oder Überweg
const WALKED := ["residential", "tertiary", "secondary", "primary", "unclassified", "living_street"]     # mit errechneten Gehwegen
## Gesperrte Gehwegseiten: Straßen-ID -> Seiten (0 rechts, 1 links in Richtung der Straßenpunkte). Die errechneten Gehwege kennen
## keine Bauteile. Wo einer durch ein Hindernis läuft, das sich nicht versetzen lässt, kommt er hier hinein.
const NO_WALK := {
	727302180: [1],          # Nossener Brücke, Ostende: Nordseite liegt hinter der Mittelwand der gesperrten Fahrbahn
}
const CARRIAGE := ["primary", "secondary", "tertiary", "residential", "unclassified", "primary_link", "secondary_link", "tertiary_link"]
const PAIR_GAP := 0.72       # Abstand zweier nebeneinander Gehender
const MAX_PEDS := 110
const LONELY := 0.22         # Lage in einer Wohnstraße ohne Läden und Plätze, siehe _update_target()
const TURN_R := 0.3          # Radius des Wendebogens (m)
const BLIND := 120.0         # kürzere Wegreste ohne Anschluss gelten als Sackgasse
const MEDIAN := 1.6          # so viel Platz muss hinter der Gehwegmitte noch sein, bevor die Gegenfahrbahn beginnt
const SEEK := 150.0          # so weit geht jemand bis zum nächsten Überweg
const SLICE_US := 1000       # Rechenzeit je Bild für neue Kacheln, hinter dem Ladebild SLICE_WARM, nach Sprüngen SLICE_HERE
const SLICE_WARM := 8000
const SLICE_HERE := 4000     # während der Fahrt, solange die Wege unter dem Spieler noch fehlen
var skipped_steep := 0       # Diagnose: wegen Böschung/Mauer ausgelassene Gehwege

enum { WALK, STAND, DODGE }

const SKIN := [Color(0.80, 0.62, 0.52), Color(0.77, 0.58, 0.47), Color(0.72, 0.54, 0.43), Color(0.83, 0.66, 0.57), Color(0.75, 0.56, 0.45),
	Color(0.79, 0.60, 0.50), Color(0.81, 0.64, 0.54), Color(0.66, 0.48, 0.36), Color(0.54, 0.38, 0.28), Color(0.40, 0.27, 0.20)]
const HAIR := [Color(0.07, 0.06, 0.05), Color(0.16, 0.11, 0.08), Color(0.27, 0.18, 0.11), Color(0.40, 0.27, 0.15),
	Color(0.58, 0.44, 0.26), Color(0.76, 0.64, 0.42), Color(0.36, 0.19, 0.12), Color(0.33, 0.31, 0.30)]
const HAIR_OLD := [Color(0.62, 0.61, 0.60), Color(0.80, 0.79, 0.77), Color(0.48, 0.47, 0.46), Color(0.88, 0.87, 0.84), Color(0.40, 0.35, 0.30)]
# Oberteile: überwiegend Schwarz, Grau, Marine, Oliv, Beige; kräftige Töne (TOP_VIV) trägt nur etwa jeder Sechste
const TOP := [Color(0.09, 0.10, 0.12), Color(0.11, 0.11, 0.12), Color(0.14, 0.17, 0.24), Color(0.13, 0.16, 0.21), Color(0.22, 0.23, 0.25),
	Color(0.35, 0.36, 0.37), Color(0.52, 0.52, 0.50), Color(0.64, 0.62, 0.57), Color(0.70, 0.69, 0.66), Color(0.25, 0.28, 0.22),
	Color(0.34, 0.34, 0.27), Color(0.38, 0.31, 0.24), Color(0.56, 0.48, 0.38), Color(0.24, 0.31, 0.40), Color(0.40, 0.47, 0.55)]
const TOP_VIV := [Color(0.42, 0.16, 0.16), Color(0.55, 0.31, 0.20), Color(0.62, 0.52, 0.27), Color(0.30, 0.19, 0.25), Color(0.18, 0.33, 0.33),
	Color(0.60, 0.48, 0.50), Color(0.17, 0.28, 0.44)]
const BOTTOM := [Color(0.07, 0.07, 0.09), Color(0.11, 0.12, 0.16), Color(0.15, 0.20, 0.32), Color(0.24, 0.32, 0.46), Color(0.30, 0.30, 0.32),
	Color(0.44, 0.44, 0.44), Color(0.36, 0.30, 0.22), Color(0.58, 0.52, 0.40), Color(0.20, 0.23, 0.18), Color(0.42, 0.50, 0.60)]
const SKIRT := [Color(0.08, 0.08, 0.10), Color(0.16, 0.18, 0.28), Color(0.33, 0.15, 0.16), Color(0.50, 0.45, 0.37), Color(0.26, 0.29, 0.24),
	Color(0.48, 0.33, 0.28), Color(0.34, 0.34, 0.37), Color(0.70, 0.66, 0.56)]
const SHOES := [Color(0.05, 0.05, 0.05), Color(0.10, 0.09, 0.09), Color(0.26, 0.16, 0.10), Color(0.38, 0.26, 0.16), Color(0.62, 0.62, 0.60),
	Color(0.50, 0.50, 0.50), Color(0.16, 0.18, 0.26), Color(0.12, 0.11, 0.11)]
const ACC := [Color(0.07, 0.07, 0.08), Color(0.25, 0.16, 0.10), Color(0.42, 0.29, 0.17), Color(0.14, 0.18, 0.28), Color(0.38, 0.14, 0.14),
	Color(0.30, 0.33, 0.27), Color(0.56, 0.51, 0.43), Color(0.21, 0.31, 0.34), Color(0.55, 0.44, 0.24), Color(0.36, 0.36, 0.38)]
const TOP2 := [Color(0.74, 0.74, 0.72), Color(0.66, 0.70, 0.76), Color(0.62, 0.72, 0.84), Color(0.12, 0.12, 0.14), Color(0.55, 0.55, 0.55),
	Color(0.70, 0.65, 0.55), Color(0.44, 0.17, 0.17), Color(0.22, 0.28, 0.40)]
const TIGHTS := [Color(0.07, 0.07, 0.08), Color(0.14, 0.13, 0.14), Color(0.30, 0.22, 0.18), Color(0.20, 0.20, 0.24)]
## Menschen auf der Straße nach Uhrzeit (0..23 Uhr), 1 = Nachmittagsspitze
const DAY_CURVE := [0.10, 0.06, 0.04, 0.04, 0.05, 0.10, 0.25, 0.50, 0.65, 0.70, 0.78, 0.90, 1.0, 0.95, 0.92, 0.98,
	1.0, 1.0, 0.92, 0.78, 0.60, 0.42, 0.28, 0.16]

const SHADER := "res://shaders/ped.gdshader"
const SHADER_REAL := "res://shaders/ped_real.gdshader"
const SHADER_HAIR := "res://shaders/ped_hair.gdshader"
## Figuren aus tools/peds/build.py bringen vier Netze an einer Armatur mit (Namensende -> sichtbar von, bis in m, 0 = unbegrenzt).
## Die Sichtweiten schalten um: So verformt die Grafikkarte je Figur nur das Netz, das gerade zu sehen ist
const STAGES := {"_mid": Vector2(6.0, 25.0), "_far": Vector2(25.0, 60.0), "_min": Vector2(60.0, 0.0)}
const STAGE_NEAR := Vector2(0.0, 6.0)


class Ped:
	var node: Node3D
	var mesh: MeshInstance3D
	var stages: Array[MeshInstance3D] = []      # alle Netze der Figur (alte Figuren: genau eines)
	var anim: AnimationPlayer
	var mi := 0                  # Modellnummer
	var kind := "m"
	var hs := 1.0                # Größenfaktor
	var walk_v := 1.3            # Geschwindigkeit, bei der "Walk" ohne Gleiten passt (m/s)
	var run_v := 2.8
	var path := {}
	var s := 0.0
	var dir := 1
	var v0 := 1.3                # Wunschgeschwindigkeit
	var v := 0.0
	var slow := 1.0              # Bremsfaktor aus dem Ausweichen
	var lat := 0.0               # Seitenversatz rechts der Gehrichtung
	var lat0 := 0.3              # bevorzugte Spur
	var lat_t := 0.3
	var rt := Vector2.ZERO       # Seite rechts des Weges im letzten Bild
	var off := Vector2.ZERO      # freier Versatz zum Wegpunkt (Ausweichen, Schaufenster, Übergang auf anderen Weg)
	var off_t := Vector2.ZERO
	var pos := Vector2.ZERO
	var hv := Vector2(0, -1)     # Gehrichtung
	var yaw := 0.0
	var face := NAN              # feste Blickrichtung im Stand
	var state := 0
	var t := 0.0                 # Restzeit des Zustands
	var stand_anim := "Idle"
	var arrive := {}             # nach Erreichen von off_t: {yaw, anim, t}
	var wait := false            # steht am Fahrbahnrand
	var wait_t := 0.0
	var wait_max := 30.0
	var on_road := false
	var road_t := 0.0
	var cross := {}
	var run_t := 0.0
	var hurry := false
	var lead: Ped = null         # geht neben dieser Person her
	var mate: Ped = null
	var think_t := 0.0
	var shop_t := 20.0
	var phone_t := 200.0
	var stuck_t := 0.0
	var ghost_t := 0.0
	var dodge_to := Vector2.ZERO
	var cur := ""
	var cur_sp := -1.0
	var acc := 0.0
	var anim_acc := 0.0             # noch nicht abgespielte Zeit der Animation
	var d2 := 0.0
	var fo := 0
	var shadow := true
	var dead := false
	var hot_kind := -1
	var zebra := Vector2.INF     # Fahrbahnpunkt des Überwegs, den die Person gerade nimmt
	var along_t := 0.0
	var turns := 0               # Kehrtwenden im Umkreis von 60 m um turn_p
	var turn_p := Vector2.INF
	var leave := false           # findet keinen Weg weiter: verschwindet, sobald niemand hinsieht
	var back := false            # kehrt nach dem Umsehen um
	var arc := 0.0               # Winkel im Wendebogen (0 = wendet nicht)
	var arc_side := 1.0          # Bogen nach rechts (1) oder links (-1)
	var arc_off := Vector2.ZERO  # Versatz zu Beginn des Bogens
	var want := 0.0              # will über die Hauptstraße: so viele Meter sucht die Person noch nach einem Überweg


var world: World
var focus := Vector3.ZERO
var target_count := 55       # Obergrenze für eine belebte Innenstadtlage am Nachmittag (main.gd: --peds)
var cells := {}              # Vector2i -> Array of paths {pts, cum, len, tile, rid, side, w, bad, dead, nx, xings, cut, over}
var ends := {}               # Vector2i -> Array of [path, 0|1]
var hots := {}               # Vector2i -> Array of {p, yaw, tile, k}  (k: 0 Laden, 1 Haltestelle, 2 sonstiges, 3 Platz)
var sigs := {}               # Vector2i -> Array of {p, tile, apps: [[ang, ph, ctl], ...]}
var peds: Array = []         # Ped
var rng := RandomNumberGenerator.new()
var enabled := true
var models: Array = []       # {scene, kind, walk, run, walk_T, run_T}
var by_kind := {}
var _has_models := false
var _spawn_t := 0.0
var _now := 0.0               # Spielzeit seit dem Start, für vorgemerkte Stehplätze
var _trim_t := 0.0
var _dens_t := 0.0
var _snap_t := 0.0
var _target := 0
var _frame := 0
var _warm := 3.0
var _last_focus := Vector3.ZERO
var _rid := {}               # Kachel -> {Straßen-ID: [Wege rechts, Wege links]}, der längste jeweils zuerst
var _obst := {}              # Vector2i -> Array[Vector3(x, z, Radius)]
var _obst_cells := {}        # Kachel -> Array[Vector2i]
var _obst_jobs: Array = []   # [Kachel, Liste, Art, Index]
signal _slice                # je Bild einmal: Kacheln rechnen weiter (add_tile)
var _slice_end := 0          # bis dahin (µs) darf in diesem Bild an Kacheln gerechnet werden
var _loading := {}           # Kachel -> Nummer des Ladevorgangs, solange ihre Wege unvollständig sind
var _here := ""              # Kachel unter dem Spieler
var _load_no := 0
var _pgrid := {}
var _cars: Array = []        # [pos, vel, speed, halbe Breite, halbe Länge, Sicherheitsabstand seitlich]
var _cgrid := {}
var _tram_last := {}
var _pool := {}              # Modellnummer -> Array[Node3D]
var _main: Node = null
var _debug := false
var _parade := false
var _dump: FileAccess = null
var _dump_t := 0.0
var _dbg_t := 0.0
var _dbg_us := 0
var _dbg_n := 0
var _sp := Vector2.ZERO      # Ergebnis von _sample
var _st := Vector2(0, 1)

## Fußgänger, die gerade auf einer Fahrbahn sind (x, y, z) – für den Verkehr, alle 0,1 s neu
static var on_road_pts := PackedVector3Array()
## Fahrbahnpunkte (Straßenmitte) von Überwegen ohne Ampel, an denen jemand am Rand wartet
static var zebra_waits := PackedVector3Array()
static var _tint_cache := {}


## Steht/geht im Umkreis r um pos ein Fußgänger auf der Fahrbahn? (für traffic/ai_car, falls Autos anhalten sollen)
static func crossing_near(pos: Vector3, r: float) -> bool:
	var r2 := r * r
	for q in on_road_pts:
		if (q.x - pos.x) * (q.x - pos.x) + (q.z - pos.z) * (q.z - pos.z) < r2:
			return true
	return false


static func material() -> ShaderMaterial:
	var m: ShaderMaterial = _tint_cache.get("mat")
	if m == null:
		m = ShaderMaterial.new()
		m.shader = load(SHADER)
		_tint_cache["mat"] = m
	return m


## Werkstoffe der Figuren mit Texturen: [Haut und Kleidung, Haar]. Die Dateinamen stehen als "extras" an der Armatur
static func real_materials(ex: Dictionary) -> Array:
	var out := []
	for d in [[SHADER_REAL, {"skin_tex": ex["skin"], "cloth_tex": ex["cloth"]}], [SHADER_HAIR, {"hair_tex": ex["hair"]}]]:
		var key := str(d)
		var m: ShaderMaterial = _tint_cache.get(key)
		if m == null:
			m = ShaderMaterial.new()
			m.shader = load(d[0])
			for k: String in d[1]:
				m.set_shader_parameter(k, load(DIR + String(d[1][k]) + ".png"))
			_tint_cache[key] = m
		out.append(m)
	return out


## Werkstoffe einer geladenen Figur, leer bei den Figuren ohne Texturen
static func mats_of(node: Node) -> Array:
	var arm := node.find_child("Armature", true, false)
	var ex: Dictionary = arm.get_meta("extras", {}) if arm else {}
	return real_materials(ex) if ex.has("skin") else []


## Ein Netz einer Figur einrichten: Werkstoffe und, bei Figuren mit Stufen, die Sichtweite (auch für den Fahrgast in taxi_game.gd)
static func fit(q: MeshInstance3D, mats: Array) -> void:
	if mats.is_empty():
		q.set_surface_override_material(0, material())
		return
	var span := STAGE_NEAR
	for k: String in STAGES:
		if String(q.name).ends_with(k):
			span = STAGES[k]
	q.visibility_range_begin = span.x
	q.visibility_range_end = span.y
	q.visibility_range_begin_margin = span.x * 0.05
	q.visibility_range_end_margin = span.y * 0.05
	# gleicher Hüllkörper für alle Stufen: Gemessen wird bis zu seiner Mitte, sonst wäre beim Wechsel kurz keine Stufe zu sehen
	q.custom_aabb = AABB(Vector3(-0.9, -0.1, -0.9), Vector3(1.8, 2.2, 1.8))
	for i in q.mesh.get_surface_count():
		q.set_surface_override_material(i, mats[mini(i, 1)])


## Netze einer frisch erzeugten Figur einsammeln und einrichten
func _adopt(p: Ped) -> void:
	p.stages.clear()
	for x: MeshInstance3D in p.node.find_children("*", "MeshInstance3D", true, false):
		p.stages.append(x)
	p.mesh = p.stages[0] if not p.stages.is_empty() else null
	for q in p.stages:
		q.lod_bias = 2.2                  # sonst werden Schultern, Hutkrempe und Kragen schon aus 2 m eckig
		fit(q, models[p.mi].get("mats", []))


func _set_shadow(p: Ped, on: bool) -> void:
	p.shadow = on
	for q in p.stages:
		q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if on else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func setup(w: World) -> void:
	world = w
	rng.seed = 4711
	_main = get_parent()
	for a in OS.get_cmdline_user_args():
		if a == "--peddebug":
			_debug = true
		elif a == "--pedparade":
			_parade = true
		elif a.begins_with("--peddump="):
			_dump = FileAccess.open(a.trim_prefix("--peddump="), FileAccess.WRITE)
	for def in MODELS:
		var f: String = DIR + String(def[0]) + ".glb"
		if not ResourceLoader.exists(f):
			continue
		var ps := load(f) as PackedScene
		if ps == null:
			continue
		var inst := ps.instantiate()
		var ap := inst.find_child("AnimationPlayer", true, false) as AnimationPlayer
		var m := {"scene": ps, "kind": String(def[1]), "walk": float(def[2]), "run": float(def[3]), "walk_T": 1.06, "run_T": 0.7, "ohne": String(OHNE.get(def[0], ""))}
		# Schrittlängen stehen als glTF-"extras" an der Armatur (peds_build.py); die Tabelle oben ist nur Rückfall
		var armn := inst.find_child("Armature", true, false)
		if armn and armn.has_meta("extras"):
			var ex: Dictionary = armn.get_meta("extras")
			m["walk"] = float(ex.get("walk_len", m["walk"]))
			m["run"] = float(ex.get("run_len", m["run"]))
			m["height"] = float(ex.get("height", 1.75))
			m["cut"] = float(ex.get("cut", 1))
			m["mats"] = mats_of(inst)
		if ap:
			for nm in ap.get_animation_list():
				ap.get_animation(nm).loop_mode = Animation.LOOP_LINEAR
			if ap.has_animation("Walk"):
				m["walk_T"] = ap.get_animation("Walk").length
			if ap.has_animation("Run"):
				m["run_T"] = ap.get_animation("Run").length
		inst.free()
		if not by_kind.has(m["kind"]):
			by_kind[m["kind"]] = []
		(by_kind[m["kind"]] as Array).append(models.size())
		models.append(m)
	_has_models = models.size() > 0
	# Von jedem Modell eine Figur auf Vorrat: Der erste Zugriff kostet einmalig rund 9 ms, die gehören in den Start und nicht ins Spiel
	for i in models.size():
		var spare := _make(models[i]["kind"], i)
		peds.clear()
		spare.node.visible = false
		_pool[i] = [spare.node]


# --- Kacheln -------------------------------------------------------------------------------------
## Trägt eine Kachel ein. Am Stück dauert das über 10 ms, deshalb rechnet jedes Bild nur bis _slice_end weiter. Erst wenn alles
## fertig ist, betritt jemand die Wege: Vorher fehlten Anschlüsse, und halbe Netze sähen wie Sackgassen aus.
func add_tile(tile: Tile) -> void:
	_load_no += 1
	var no := _load_no
	var tkey := tile.key
	var city := tile.city
	_loading[tkey] = no
	if not await _turn_of(tkey, no):
		return
	var life: Dictionary = city.get("life", {})
	var walks: Array = city.get("walks", [])
	if walks.is_empty():
		walks = side_walks(tile.city, tile.road_index)      # im Spiel hat das schon der Ladefaden erledigt (tile.gd)
	var plaza: Dictionary = city.get("plaza", {})
	for h: Array in city.get("hots", []) + plaza.get("spots", []):
		if Time.get_ticks_usec() > _slice_end and not await _turn_of(tkey, no):
			return
		_add_hot(tile.key, h[0], h[1], h[2] if h.size() > 2 else 3)
	var rid := {}
	_rid[tkey] = rid
	var wi := -1
	var fresh := []
	for r in city["roads"]:
		wi += 1
		if Time.get_ticks_usec() > _slice_end and not await _turn_of(tkey, no):
			return
		if r["bridge"]:
			continue
		var pts: Array = r["pts"]
		if pts.size() < 2:
			continue
		if String(r.get("cls", "")) in ["footway", "pedestrian", "path"]:
			var fw = _add_path(tkey, _pts2(pts, 0.0), r, 0)
			if fw != null:
				fresh.append(fw)
			continue
		if walks[wi] == null:
			continue
		var id := int(r["id"])
		for side in 2:
			for part: Array in walks[wi][side]:
				var a = _add_path(tile.key, part[0], r, 1 - side * 2)
				if a == null:
					continue
				a["cut"] = [part[1], part[2]]
				a["over"] = part[3]
				fresh.append(a)
				if not rid.has(id):
					rid[id] = [[], []]
				var list: Array = rid[id][side]
				if not list.is_empty() and float(a["len"]) > float(list[0]["len"]):
					list.push_front(a)
				else:
					list.append(a)
	for e: Array in plaza.get("paths", []):
		if Time.get_ticks_usec() > _slice_end and not await _turn_of(tkey, no):
			return
		var a: Vector2 = e[0]
		var b: Vector2 = e[1]
		var pw = _add_path(tkey, [a, b], {"id": -1, "pts": [[a.x, a.y, 0.0], [b.x, b.y, 0.0]], "width": 3.0, "cls": "pedestrian", "bridge": false}, 0)
		if pw != null:
			pw["cut"] = [false, e[2]]
			pw["plaza"] = true
			fresh.append(pw)
	if tile.road_index != null:
		var at := []
		for c in city.get("crossings", []):
			if Time.get_ticks_usec() > _slice_end and not await _turn_of(tkey, no):
				return
			_land(tile.road_index, c, rid, at)
		for i in at.size():
			if Time.get_ticks_usec() > _slice_end and not await _turn_of(tkey, no):
				return
			_cross_over(at, i)
	if not await _turn_of(tkey, no):
		return
	# Ampelknoten: Zufahrten mit Richtung, Phase und Steuerung
	for sg in _signals(city):
		var key := Vector2i(floori(sg["p"].x / SCELL), floori(sg["p"].y / SCELL))
		if not sigs.has(key):
			sigs[key] = []
		sg["tile"] = tile.key
		(sigs[key] as Array).append(sg)
	# feste Hindernisse nach und nach einsortieren (viele tausend je Kachel)
	_obst_cells[tile.key] = []
	_obst_jobs.append([tile.key, tile.city.get("trees", []), 0, 0])
	_obst_jobs.append([tile.key, tile.city.get("lamps", []), 1, 0])
	_obst_jobs.append([tile.key, life.get("furniture", []), 2, 0])
	_obst_jobs.append([tile.key, tile.city.get("parked", []), 3, 0])
	_obst_jobs.append([tile.key, tile.city.get("signal_heads", []), 1, 0])
	for a: Dictionary in fresh:
		if Time.get_ticks_usec() > _slice_end and not await _turn_of(tkey, no):
			return
		_ensure(a)
	_loading.erase(tkey)


## Auf Rechenzeit warten. false: Die Kachel ist inzwischen weg oder wird neu geladen
func _turn_of(tkey: String, no: int) -> bool:
	# Die Kachel unter dem Spieler geht vor. Reihum bekäme sie neben ladenden Nachbarn nur einen Teil der Zeit
	while Time.get_ticks_usec() > _slice_end or (tkey != _here and _loading.has(_here) and _loading.has(tkey)):
		await _slice
	return _loading.get(tkey, -1) == no


static func _signals(city: Dictionary) -> Array:
	var graph: Dictionary = city.get("graph", {})
	var ctls: Array = graph.get("ctls", [])
	var out := []
	for nd in graph.get("nodes", []):
		if not nd.get("signal", false) or not nd.has("app"):
			continue
		var apps: Array = []
		for a in nd["app"]:
			a = SignalCtl.for_walkers(a)           # VERKEHR: Überwege behalten ihre Ampel, wo die Haltelinie im Platz entfällt
			var ci := int(a[7])
			if int(a[5]) >= 0 and ci >= 0 and ci < ctls.size():
				apps.append([float(a[2]), int(a[5]), ctls[ci]])
		if not apps.is_empty():
			out.append({"p": Vector2(nd["pos"][0], nd["pos"][2]), "apps": apps})
	return out


## Landepunkte eines Überwegs (Zebrastreifen, Furt) auf den Gehwegen: [Fahrbahnpunkt, Straße, [Weg, s, Punkt] je Seite oder leer]
func _land(ri: RoadIndex, c: Array, rid: Dictionary, at: Array) -> void:
	var hit: Dictionary = ri.nearest(c[0], c[1], 2.0)
	if hit.is_empty() or not rid.has(int(hit["road"]["id"])):
		return
	var q := Vector2(hit["px"], hit["pz"])
	var land := []
	for list: Array in rid[int(hit["road"]["id"])]:
		land.append(_nearest_of(list, q, float(hit["road"]["width"]) * 0.5 + 5.5))
	at.append([q, int(hit["road"]["id"]), land])


## Überweg i: Wechsel auf die andere Straßenseite. Bei getrennten Richtungsfahrbahnen fehlt innen der Gehweg, dann führt der Weg
## über beide Fahrbahnen, sofern die zweite gegenüber auch einen Überweg hat
func _cross_over(at: Array, i: int) -> void:
	var q: Vector2 = at[i][0]
	var land: Array = at[i][2]
	if not land[0].is_empty() and not land[1].is_empty():
		_link(land[0], land[1], q)
		return
	var from: Array = land[0] if not land[0].is_empty() else land[1]
	if from.is_empty():
		return
	var n := (q - (from[2] as Vector2)).normalized()
	for j in range(i + 1, at.size()):
		var v: Vector2 = (at[j][0] as Vector2) - q
		if at[j][1] == at[i][1] or v.dot(n) < 3.0 or v.dot(n) > 25.0 or absf(v.cross(n)) > 6.0:
			continue
		for to: Array in at[j][2]:
			if not to.is_empty() and ((to[2] as Vector2) - (at[j][0] as Vector2)).dot(n) > 0.0:
				_link(from, to, q)
				break


static func _link(a: Array, b: Array, q: Vector2) -> void:
	(a[0]["xings"] as Array).append([a[1], b[0], b[1], 0, 0.18, q])
	(b[0]["xings"] as Array).append([b[1], a[0], a[1], 0, 0.18, q])


## Nächster Weg der Liste an q: [Weg, Bogenlänge, Punkt], leer jenseits von reach
func _nearest_of(list: Array, q: Vector2, reach: float) -> Array:
	var best := []
	var bd := reach
	for o: Dictionary in list:
		var s := _project(o, q)
		_sample(o, s)
		var d := _sp.distance_to(q)
		if d < bd:
			bd = d
			best = [o, s, _sp]
	return best


func _add_hot(tkey: String, p: Vector2, yaw: float, k: int) -> void:
	var key := Vector2i(floori(p.x / CELL), floori(p.y / CELL))
	if not hots.has(key):
		hots[key] = []
	hots[key].append({"p": p, "yaw": yaw, "tile": tkey, "k": k})


func remove_tile(tile: Tile) -> void:
	_loading.erase(tile.key)
	for grid in [hots, sigs]:
		for k in grid.keys():
			var arr2: Array = grid[k]
			for i in range(arr2.size() - 1, -1, -1):
				if arr2[i]["tile"] == tile.key:
					arr2.remove_at(i)
			if arr2.is_empty():
				grid.erase(k)
	for k in cells.keys():
		var arr: Array = cells[k]
		for i in range(arr.size() - 1, -1, -1):
			if arr[i]["tile"] == tile.key:
				arr[i]["dead"] = true
				arr[i]["nx"] = [null, null]
				arr[i]["xings"] = []
				arr.remove_at(i)
		if arr.is_empty():
			cells.erase(k)
	for k in ends.keys():
		var arr3: Array = ends[k]
		for i in range(arr3.size() - 1, -1, -1):
			if arr3[i][0]["tile"] == tile.key:
				arr3.remove_at(i)
		if arr3.is_empty():
			ends.erase(k)
	_rid.erase(tile.key)
	for k in _obst_cells.get(tile.key, []):
		_obst.erase(k)
	_obst_cells.erase(tile.key)
	for i in range(_obst_jobs.size() - 1, -1, -1):
		if _obst_jobs[i][0] == tile.key:
			_obst_jobs.remove_at(i)
	for i in range(peds.size() - 1, -1, -1):
		var p: Ped = peds[i]
		if p.path.get("dead", false) or (p.path.is_empty() and Tile.key_at(p.pos.x, p.pos.y) == tile.key):
			_free_ped(i)


## Linie um off nach rechts versetzen (Ecken auf Gehrung, damit der Gehweg in Kurven nicht in die Fahrbahn schneidet)
static func _pts2(pts: Array, off: float) -> Array:
	var res: Array = []
	var n := pts.size()
	for i in n:
		var p := Vector2(pts[i][0], pts[i][1])
		if off != 0.0:
			var t0 := Vector2.ZERO
			var t1 := Vector2.ZERO
			if i > 0:
				t0 = Vector2(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]).normalized()
			if i < n - 1:
				t1 = Vector2(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]).normalized()
			if i == 0:
				t0 = t1
			elif i == n - 1:
				t1 = t0
			var t := (t0 + t1).normalized()
			if t == Vector2.ZERO:
				t = t1
			var miter := 1.0 / maxf(sqrt(maxf((1.0 + t0.dot(t1)) * 0.5, 0.0)), 0.6)
			p += Vector2(-t.y, t.x) * off * miter
		res.append(p)
	return res


## Gehwege beider Seiten je Eintrag von city["roads"]: [rechts, links] oder null, je Seite eine Liste von Stücken
## [Punkte, Anfang gekürzt, Ende gekürzt, erlaubte Querungen einer Hauptstraße [von s, bis s, Mitte, Richtung]]. Rechnet nur mit eigenen Daten und läuft im Ladefaden.
## Die Gehwege sind nur aus der Fahrbahnbreite errechnet. An Plätzen und getrennten Richtungsfahrbahnen liegen Teile davon
## längs auf der Nachbarfahrbahn oder im Gleis, sie entfallen. Quer über eine Einmündung läuft der Weg durch. Über eine
## Hauptstraße nur, wo Ampel oder Überweg sind, sonst endet er am Bordstein und geht um die Ecke weiter (_connect_end).
## Liegt neben der Fahrbahn ein Bahnkörper, verläuft der Gehweg außen daneben (_beside). Steht ein Haus auf der Linie, rückt sie
## an die Fahrbahn heran, und wo auch das nicht reicht, endet der Weg dort.
## Hauptstraßen haben nur dort einen Weg, wo im Bodenbild Gehweg oder Pflaster liegt, und in Tunnelrampen gibt es keinen (_bare).
## Bei dieser Gelegenheit entstehen auch die Wege über Plätze und durch Fußgängerzonen (city["plaza"], siehe PlazaWalks).
static func side_walks(city: Dictionary, ri: RoadIndex, terrain: Terrain = null) -> Array:
	var block := {NOTHING: _new_cell()}
	_block_rails(city.get("rails", []), block)
	_block_roads(ri, block)
	block[HOUSES] = _houses(city)
	var marks := PackedVector2Array()
	for c in city.get("crossings", []):
		marks.append(Vector2(c[0], c[1]))
	var lights := _signals(city)
	var lines := []                            # je Straße [rechts, links] aus _scan() oder null
	var ramps := _ramps(city)
	var open := {}                             # Zelle (2 m) -> Rohenden [Punkt, Straße, begehbar]
	for r in city["roads"]:
		if r["bridge"] or (r["pts"] as Array).size() < 2 or not String(r.get("cls", "")) in WALKED:
			lines.append(null)
			continue
		var both := []
		var shut: Array = NO_WALK.get(int(r["id"]), [])
		for sg: float in [1.0, -1.0]:
			if int(sg < 0.0) in shut:
				both.append({})
				continue
			# Liegt zwischen Bord und Gehweg ein Baumstreifen, steht der Abstand der Gehwegmitte zum Bord an der Straße (walk_l, walk_r)
			var off := float(r["width"]) * 0.5 + float(r.get("walk_r" if sg > 0.0 else "walk_l", 1.4))
			both.append(_scan(_pts2(r["pts"], off * sg), int(r["id"]), block, marks, lights, sg))
		for side in 2:
			var l: Dictionary = both[side]
			if l.is_empty():
				continue
			_bare(l, r, terrain, ramps)
			if int(r.get("oneway", 0)) != 0 and String(r["cls"]) in MAIN:
				_median(l, 1.0 if side == 0 else -1.0, int(r["id"]), block)
			var q: PackedVector2Array = l["q"]
			var ok: PackedByteArray = l["ok"]
			for e in 2:
				var i := 0 if e == 0 else q.size() - 1
				var key := Vector2i((q[i] * 0.5).floor())
				if not open.has(key):
					open[key] = []
				(open[key] as Array).append([q[i], lines.size(), ok[i] != CUT])
		lines.append(both)
	var out := []
	for i in lines.size():
		out.append(null if lines[i] == null else [_parts(lines[i][0], i, open), _parts(lines[i][1], i, open)])
	city["hots"] = _hang_outs(city, block)
	city["plaza"] = PlazaWalks.make(city, terrain, block, out)
	return out


## Wo Leute an Läden, Haltestellen, Bänken und Freisitzen stehen: [Punkt, Blickrichtung, Art]. Möbel stehen oft dicht an der Wand,
## deshalb wird rundum die erste Stelle gesucht, an der auch eine kleine Gruppe nicht im Haus steht.
static func _hang_outs(city: Dictionary, block: Dictionary) -> Array:
	var out := []
	var life: Dictionary = city.get("life", {})
	for sh: Array in life.get("shops", []):
		if sh.size() > 9 and String(sh[9]) == "vacant":
			continue
		var n := Vector2(sh[5], sh[6])
		var at := Vector2((float(sh[1]) + float(sh[3])) * 0.5, (float(sh[2]) + float(sh[4])) * 0.5) + n * 1.3
		if not _in_house(block, at):
			out.append([at, atan2(n.x, n.y), 0])             # schaut zum Schaufenster
	for f: Array in life.get("furniture", []):
		var k: int = {"stop_pole": 1, "bus_stop": 1, "cafe_set": 2, "bench": 2, "litfass": 2}.get(f[0], 0)
		if k == 0:
			continue
		for off: Vector2 in [Vector2(0.9, 0.6), Vector2(-0.6, 0.9), Vector2(0.6, -0.9), Vector2(-0.9, -0.6)]:
			var at := Vector2(f[1], f[2]) + off
			if not (_in_house(block, at) or _in_house(block, at + Vector2(0.8, 0.0)) or _in_house(block, at - Vector2(0.8, 0.0)) or _in_house(block, at + Vector2(0.0, 0.8)) or _in_house(block, at - Vector2(0.0, 0.8))):
				out.append([at, float(f[3]), k])
				break
	return out


const DEEP := 6.0              # Raster der Tunnel- und Trogachsen


## Achsen der Tunnel und Rampen: Zelle -> Array[Vector3(x, Höhe, z)]
static func _ramps(city: Dictionary) -> Dictionary:
	var res := {}
	for kind: String in ["tunnels", "troughs"]:
		for t: Dictionary in city.get(kind, []):
			for p: Array in t["pts"]:
				var key := Vector2i(floori(float(p[0]) / DEEP), floori(float(p[1]) / DEEP))
				if not res.has(key):
					res[key] = []
				(res[key] as Array).append(Vector3(p[0], p[2], p[1]))
	return res


## Punkte streichen, neben denen kein Gehweg liegt. Neben Rampen, Zubringern und Mittelstreifen ist im Bodenbild nur Böschung oder
## Rasen, die Leute liefen dort im Hang. Einzelne leere Punkte bleiben, erst ab vier in Folge (gut 6 m) fehlt der Weg wirklich.
## Nebenstraßen am Stadtrand haben oft keinen Gehweg, dort geht man am Rand und niemanden stört es.
static func _bare(l: Dictionary, r: Dictionary, terrain: Terrain, ramps: Dictionary) -> void:
	var q: PackedVector2Array = l["q"]
	var ok: PackedByteArray = l["ok"]
	if terrain != null and terrain._s0 != null and String(r["cls"]) in ["primary", "secondary", "tertiary"]:
		var img := terrain._s0
		var f := float(img.get_width()) / terrain.world_size
		var org := terrain.center - Vector2.ONE * terrain.world_size * 0.5
		var m := img.get_width() - 1
		var from := 0
		for i in q.size() + 1:
			if i < q.size():
				var c := img.get_pixel(clampi(int((q[i].x - org.x) * f), 0, m), clampi(int((q[i].y - org.y) * f), 0, m))
				if maxf(maxf(c.r, c.g), maxf(c.b, c.a)) < 0.4:
					continue
			if i - from >= 4:
				for k in range(from, i):
					ok[k] = CUT
			from = i + 1
	l["ok"] = ok
	if ramps.is_empty():
		return
	var pts: Array = r["pts"]
	var low := []                              # Straßenpunkte, die im Tunnel oder Trog liegen, nicht darüber
	for p: Array in pts:
		var key := Vector2i(floori(float(p[0]) / DEEP), floori(float(p[1]) / DEEP))
		for x in range(key.x - 1, key.x + 2):
			for z in range(key.y - 1, key.y + 2):
				for t: Vector3 in ramps.get(Vector2i(x, z), []):
					if absf(t.x - float(p[0])) < 4.0 and absf(t.z - float(p[1])) < 4.0 and absf(t.y - float(p[2])) < 1.5:
						low.append(p)
	if low.is_empty():
		return
	var reach := float(r["width"]) * 0.5 + 5.0
	for i in q.size():
		var best := INF
		var y := 0.0
		for p: Array in pts:
			var d := Vector2(p[0], p[1]).distance_squared_to(q[i])
			if d < best:
				best = d
				y = p[2]
		var key := Vector2i(floori(q[i].x / DEEP), floori(q[i].y / DEEP))
		for x in range(key.x - 2, key.x + 3):
			for z in range(key.y - 2, key.y + 3):
				for t: Vector3 in ramps.get(Vector2i(x, z), []):
					if Vector2(t.x, t.z).distance_squared_to(q[i]) < reach * reach and absf(t.y - y) < 2.5:
						ok[i] = CUT
	l["ok"] = ok


enum { FREE, OVER, CUT }                       # Punkt eines errechneten Gehwegs: frei, quert erlaubt eine Fahrbahn, gehört weg


## Gehweglinie alle 2 m prüfen: {q: Punkte, ok: FREE|OVER|CUT je Punkt, v: 1 = Eckpunkt der Linie, x: erlaubte Querungen einer
## Hauptstraße [erster Punkt, letzter Punkt, Mitte, Richtung]}. sg: 1 = rechts der Straße, -1 = links
static func _scan(pts: Array, own: int, block: Dictionary, marks: PackedVector2Array, lights: Array, sg: float) -> Dictionary:
	var q := PackedVector2Array([pts[0]])
	var ok := PackedByteArray()
	var v := PackedByteArray([1])
	var hit := []                              # je Punkt [Art, Richtung der gequerten Hauptstraße]
	var dirs := PackedVector2Array()
	var out := PackedFloat32Array()            # je Punkt Versatz nach außen
	var inn := PackedFloat32Array()            # und Versatz zur Fahrbahn hin
	var moved := false
	var drawn := false
	var by := []                               # je Punkt die Häuser, die sein Wegstück berührt, meist keine
	var close := false
	for i in pts.size() - 1:
		var a: Vector2 = pts[i]
		var b: Vector2 = pts[i + 1]
		var d := (b - a).normalized()
		var roads := _roads_by(block, a, b, own)
		if i == 0:
			hit.append(Vector2.ZERO if roads.is_empty() else _state_of(roads, a, d))
			dirs.append(d)
		var near := _houses_by(block, a, b)
		if i == 0:
			by.append(near)
		if not near.is_empty():
			close = true
			if i == 0 and _hits_house(near, a):
				hit[0] = Vector2(IN_HOUSE, 0.0)
				drawn = true
		var n := maxi(int(a.distance_to(b) / 2.0), 1)
		for k in range(1, n + 1):
			var p := a.lerp(b, float(k) / float(n))
			q.append(p)
			v.append(int(k == n))
			dirs.append(d)
			by.append(near)
			if not near.is_empty() and _hits_house(near, p):
				hit.append(Vector2(IN_HOUSE, 0.0))
				drawn = true
			else:
				hit.append(Vector2.ZERO if roads.is_empty() else _state_of(roads, p, d))
	ok.resize(q.size())
	out.resize(q.size())
	for i in range(0, q.size(), 2):            # jeder zweite Punkt genügt, dazwischen gilt der größere Nachbarwert
		if hit[i].x == 3.0:
			out[i] = _beside(block, q[i], Vector2(-dirs[i].y, dirs[i].x) * sg, own)
			moved = moved or out[i] > 0.0
	if moved:
		for i in range(1, q.size(), 2):
			out[i] = maxf(out[i - 1], out[i + 1] if i + 1 < q.size() else 0.0)
		_ramp(out, q)
	if drawn:
		inn.resize(q.size())
		for i in q.size():
			if hit[i].x == IN_HOUSE:
				for e: float in PULL:
					if not _in_house(block, q[i] - Vector2(-dirs[i].y, dirs[i].x) * sg * e):
						inn[i] = e
						break
		_ramp(inn, q)
	if moved or drawn:
		for i in q.size():
			var e := out[i] - (inn[i] if drawn else 0.0)
			if e != 0.0:
				q[i] += Vector2(-dirs[i].y, dirs[i].x) * sg * e
				v[i] = 1
				hit[i] = Vector2(IN_HOUSE, 0.0) if _in_house(block, q[i]) else _state(block, q[i], dirs[i], own)
				by[i] = _houses_by(block, q[i], q[i - 1]) if i > 0 else []
				if i + 1 < q.size():
					by[i + 1] = _houses_by(block, q[i], q[i + 1])
	if close or moved:
		# Auch zwischen zwei freien Punkten kann eine Hausecke im Weg stehen
		for i in range(1, q.size()):
			if not (by[i] as Array).is_empty() and hit[i].x != IN_HOUSE and hit[i - 1].x != IN_HOUSE and (_hits_house(by[i], q[i].lerp(q[i - 1], 0.33)) or _hits_house(by[i], q[i].lerp(q[i - 1], 0.67))):
				hit[i] = Vector2(IN_HOUSE, 0.0)
	var over := []
	var i0 := 0
	while i0 < q.size():
		if hit[i0].x < 0.5:
			i0 += 1
			continue
		var i1 := i0
		var worst := 0.0
		var ang := 0.0
		while i1 < q.size() and hit[i1].x > 0.5:
			worst = maxf(worst, hit[i1].x)
			if hit[i1].x == 2.0:
				ang = hit[i1].y
			i1 += 1
		var use := worst < 2.5 and (i1 - i0) <= 15          # länger als 30 m quert niemand am Stück
		if use and worst == 2.0:
			var mid := q[(i0 + i1 - 1) / 2]
			use = _signal_in(lights, mid, ang) != null
			for m in marks:
				use = use or m.distance_squared_to(mid) < 81.0
			if use:
				over.append([i0, i1 - 1, mid, ang])
		for k in range(i0, i1):
			ok[k] = OVER if use else CUT
		i0 = i1
	return {"q": q, "ok": ok, "v": v, "x": over}


## Schmaler Mittelstreifen einer geteilten Hauptstraße: Liegt dicht hinter der Weglinie schon die andere Fahrbahn, geht dort niemand
## entlang. Der Streifen ist kaum breiter als zwei Personen, wer jemandem ausweicht, stünde sonst auf der Straße.
static func _median(l: Dictionary, sg: float, own: int, block: Dictionary) -> void:
	var q: PackedVector2Array = l["q"]
	var ok: PackedByteArray = l["ok"]
	for i in q.size():
		if ok[i] != FREE:
			continue
		var d := (q[mini(i + 1, q.size() - 1)] - q[maxi(i - 1, 0)]).normalized()
		var p := q[i] + Vector2(-d.y, d.x) * sg * MEDIAN
		var c := _cell_at(block, p)
		var ax: PackedVector2Array = c[0]
		for k in (c[1] as PackedFloat32Array).size():
			if c[3][k] == 1 and c[2][k] != own and absf(d.cross((ax[k * 2 + 1] - ax[k * 2]).normalized())) < 0.5 \
					and Geometry2D.get_closest_point_to_segment(p, ax[k * 2], ax[k * 2 + 1]).distance_squared_to(p) < c[1][k]:
				ok[i] = CUT
				break
	l["ok"] = ok


## Weiche Rampe statt Versprung: höchstens 35 cm Versatz je Meter
static func _ramp(by: PackedFloat32Array, q: PackedVector2Array) -> void:
	for i in range(1, q.size()):
		by[i] = maxf(by[i], by[i - 1] - 0.35 * q[i].distance_to(q[i - 1]))
	for i in range(q.size() - 2, -1, -1):
		by[i] = maxf(by[i], by[i + 1] - 0.35 * q[i].distance_to(q[i + 1]))


## Weg q liegt längs im Gleis: Wie weit muss er nach außen (Richtung n), um neben dem Bahnkörper zu liegen? 0 = geht nicht.
## Folgt dahinter wieder eine Fahrbahn oder ein Gleis, ist es der Mittelstreifen einer geteilten Straße. Dort geht niemand,
## der Gehweg liegt auf der anderen Seite der Richtungsfahrbahn.
static func _beside(block: Dictionary, q: Vector2, n: Vector2, own: int) -> float:
	if _touch(block, q, own) != 1:
		return 0.0
	var e := 0.0
	while e < 8.0:
		e += 0.5
		var t := _touch(block, q + n * e, own)
		if t == 2 or _in_house(block, q + n * e):
			return 0.0
		if t == 1:
			continue
		for k in range(1, 17):
			var m := q + n * (e + float(k))
			if _in_house(block, m):
				return e
			if _touch(block, m, own) != 0:
				return 0.0
		return e
	return 0.0


## 0 frei, 1 Gleis, 2 Fahrbahn
static func _touch(block: Dictionary, q: Vector2, own: int) -> int:
	var c := _cell_at(block, q)
	var ax: PackedVector2Array = c[0]
	var w2: PackedFloat32Array = c[1]
	var ids: PackedInt64Array = c[2]
	var res := 0
	for i in w2.size():
		if ids[i] != own and Geometry2D.get_closest_point_to_segment(q, ax[i * 2], ax[i * 2 + 1]).distance_squared_to(q) < w2[i]:
			if ids[i] != -1:
				return 2
			res = 1
	return res


const NOTHING := Vector2i.MIN                  # Schlüssel in block: leere Zelle
const HOUSES := Vector2i.MAX                   # Schlüssel in block: Häuser der Kachel, siehe _houses()
const IN_HOUSE := 4.0                          # Zustand eines Punkts in _scan() neben denen aus _state(): im Haus oder dicht davor
const WALL_GAP := 0.4                          # so viel Abstand (m) hält die Weglinie zur Hauswand
const PULL := [0.3, 0.6, 0.9]                  # so weit darf sie an die Fahrbahn rücken, dann bleiben 0,5 m bis zum Bordstein


## Häuser je Zelle (RoadIndex.CELL): [Umriss als Rechteck samt WALL_GAP, Ringe aus den Kartendaten, vergrößerte Ringe oder
## null, Richtung der ersten Wand, Ausdehnung längs und quer dazu]. Vergrößert wird erst, wenn wirklich ein Weg vorbeiführt, die meisten Häuser stehen an keinem Gehweg.
## "boden" sind die Umrisse der ergänzten Häuser (facade_parts.gd), auch derer, die zur Nachbarkachel gehören. Bauteile, die erst
## über Kopfhöhe beginnen, lassen den Weg darunter frei.
static func _houses(city: Dictionary) -> Dictionary:
	var cells := {}
	for b: Dictionary in city.get("buildings", []):
		var rings: Array = b.get("rings", [])
		if not rings.is_empty() and (rings[0] as Array).size() > 2 and not (bool(b.get("elev", false)) or float(b.get("min_h", 0.0)) > 2.2):
			_house_cells(cells, rings)
	for rings: Array in city.get("boden", []):
		if not rings.is_empty() and (rings[0] as Array).size() > 2:
			_house_cells(cells, rings)
	return cells


static func _house_cells(cells: Dictionary, rings: Array) -> void:
	var x0 := INF
	var x1 := -INF
	var z0 := INF
	var z1 := -INF
	for p: Array in rings[0]:
		var x: float = p[0]
		var z: float = p[1]
		if x < x0: x0 = x
		if x > x1: x1 = x
		if z < z0: z0 = z
		if z > z1: z1 = z
	var h := [Rect2(x0 - WALL_GAP, z0 - WALL_GAP, x1 - x0 + 2.0 * WALL_GAP, z1 - z0 + 2.0 * WALL_GAP), rings, null, Vector2.RIGHT, Rect2()]
	for cx in range(floori((x0 - WALL_GAP) / RoadIndex.CELL), floori((x1 + WALL_GAP) / RoadIndex.CELL) + 1):
		for cz in range(floori((z0 - WALL_GAP) / RoadIndex.CELL), floori((z1 + WALL_GAP) / RoadIndex.CELL) + 1):
			var key := Vector2i(cx, cz)
			if cells.has(key):
				(cells[key] as Array).append(h)
			else:
				cells[key] = [h]


## Ringe eines Hauses um WALL_GAP vergrößern, Höfe entsprechend kleiner. Dazu das Rechteck in Richtung seiner Wände: Ein Gehweg
## läuft meist gleichlaufend davor entlang und berührt nur das nach Norden ausgerichtete Rechteck.
static func _grow(h: Array) -> void:
	h[2] = _grown(h[1])
	var p: PackedVector2Array = h[2][0]
	var u := (p[1] - p[0]).normalized()
	var u0 := INF
	var u1 := -INF
	var v0 := INF
	var v1 := -INF
	for q in p:
		var x := u.dot(q)
		var y := u.cross(q)
		if x < u0: u0 = x
		if x > u1: u1 = x
		if y < v0: v0 = y
		if y > v1: v1 = y
	h[3] = u
	h[4] = Rect2(u0, v0, u1 - u0, v1 - v0)


static func _grown(rings: Array) -> Array:
	var res := []
	for k in rings.size():
		var poly := PackedVector2Array()
		for p: Array in rings[k]:
			poly.append(Vector2(p[0], p[1]))
		if Geometry2D.is_polygon_clockwise(poly):
			poly.reverse()
		var big := Geometry2D.offset_polygon(poly, WALL_GAP if k == 0 else -WALL_GAP, Geometry2D.JOIN_MITER)
		if not big.is_empty():
			res.append(big[0])
		elif k == 0:
			res.append(poly)
	return res


## Steht an q ein Gebäude (oder ist seine Wand näher als WALL_GAP)?
static func _in_house(block: Dictionary, q: Vector2) -> bool:
	return _hits_house(block[HOUSES].get(Vector2i(floori(q.x / RoadIndex.CELL), floori(q.y / RoadIndex.CELL)), []), q)


static func _hits_house(list: Array, q: Vector2) -> bool:
	for h: Array in list:
		if not (h[0] as Rect2).has_point(q):
			continue
		if h[2] == null:
			_grow(h)
		if Geometry2D.is_point_in_polygon(q, h[2][0]):
			var yard := false
			for k in range(1, h[2].size()):
				yard = yard or Geometry2D.is_point_in_polygon(q, h[2][k])
			if not yard:
				return true
	return false


## Häuser, deren Rechteck das Wegstück a-b berührt. Meist keins, dann entfällt die Prüfung Punkt für Punkt
static func _houses_by(block: Dictionary, a: Vector2, b: Vector2) -> Array:
	var m := (a + b) * 0.5
	var e := (b - a).abs() * 0.5
	var n := (b - a).orthogonal()
	var na := n.abs()
	var res := []
	var houses: Dictionary = block[HOUSES]
	for cx in range(floori((m.x - e.x) / RoadIndex.CELL), floori((m.x + e.x) / RoadIndex.CELL) + 1):
		for cz in range(floori((m.y - e.y) / RoadIndex.CELL), floori((m.y + e.y) / RoadIndex.CELL) + 1):
			for h: Array in houses.get(Vector2i(cx, cz), []):
				var bb: Rect2 = h[0]
				var c := m - bb.get_center()
				var g := bb.size * 0.5
				# Trennende Achsen: die beiden des Rechtecks und die Senkrechte auf das Wegstück
				if absf(c.x) > e.x + g.x or absf(c.y) > e.y + g.y or absf(c.dot(n)) > na.dot(g):
					continue
				if h[2] == null:
					_grow(h)
				var u: Vector2 = h[3]
				var bu: Rect2 = h[4]
				var ya := u.cross(a) - bu.position.y
				var yb := u.cross(b) - bu.position.y
				if (ya < 0.0 and yb < 0.0) or (ya > bu.size.y and yb > bu.size.y):
					continue
				var xa := u.dot(a) - bu.position.x
				var xb := u.dot(b) - bu.position.x
				if (xa < 0.0 and xb < 0.0) or (xa > bu.size.x and xb > bu.size.x):
					continue
				res.append(h)
	return res


## Stücke einer geprüften Linie. Endet sie auf einer Fahrbahn (Straßen sind in den Daten mitten in der Kreuzung geteilt),
## bleibt das Ende nur stehen, wenn dort ein anderer Gehweg weiterführt, sonst endet das Stück am Bordstein
static func _parts(l: Dictionary, road: int, open: Dictionary) -> Array:
	if l.is_empty():
		return []                                   # gesperrte Seite, siehe NO_WALK
	var q: PackedVector2Array = l["q"]
	var ok: PackedByteArray = l["ok"]
	var v: PackedByteArray = l["v"]
	for e in 2:
		var i := 0 if e == 0 else q.size() - 1
		if ok[i] != OVER:
			continue
		var on := false
		var ck := Vector2i((q[i] * 0.5).floor())
		for cx in range(ck.x - 1, ck.x + 2):
			for cz in range(ck.y - 1, ck.y + 2):
				for o: Array in open.get(Vector2i(cx, cz), []):
					on = on or (o[1] != road and o[2] and (o[0] as Vector2).distance_squared_to(q[i]) < 2.25)
		while not on and i >= 0 and i < q.size() and ok[i] == OVER:
			ok[i] = CUT
			i += 1 if e == 0 else -1
	var out := []
	var run: Array = []
	var first := 0
	var cum := PackedFloat32Array([0.0])
	for i in range(1, q.size()):
		cum.append(cum[i - 1] + q[i].distance_to(q[i - 1]))
	for i in q.size() + 1:
		if i < q.size() and ok[i] != CUT:
			if run.is_empty():
				first = i
			if run.is_empty() or v[i] == 1:
				run.append(q[i])
			continue
		if not run.is_empty() and v[i - 1] == 0 and i - 1 > first:
			run.append(q[i - 1])
		if run.size() > 1:
			var over := []
			for x: Array in l["x"]:
				if x[0] >= first and x[1] < i and ok[x[0]] == OVER and ok[x[1]] == OVER:
					over.append([cum[x[0]] - cum[first], cum[x[1]] - cum[first], x[2], x[3]])
			out.append([run, first > 0, i < q.size(), over])
		run = []
	return out


## Was liegt am Punkt q eines Gehwegs mit Richtung d? x: 0 nichts, 1 quer Nebenstraße oder Gleis, 2 quer Hauptstraße (y: deren
## Richtung), 3 längs auf Fahrbahn oder Gleis. nearest() reicht nicht, die eigene Achse kann näher liegen.
## block sammelt je Zelle (RoadIndex.CELL) alles, was hineinragt: Achsen, Quadrat der halben Breite, Straßen-ID, Hauptstraße.
static func _state(block: Dictionary, q: Vector2, d: Vector2, own: int) -> Vector2:
	var c := _cell_at(block, q)
	var ax: PackedVector2Array = c[0]
	var w2: PackedFloat32Array = c[1]
	var ids: PackedInt64Array = c[2]
	var res := Vector2.ZERO
	for i in w2.size():
		if ids[i] == own or Geometry2D.get_closest_point_to_segment(q, ax[i * 2], ax[i * 2 + 1]).distance_squared_to(q) >= w2[i]:
			continue
		var t := (ax[i * 2 + 1] - ax[i * 2]).normalized()
		if absf(d.cross(t)) < 0.5:
			return Vector2(3.0, 0.0)
		if c[3][i] == 1:
			res = Vector2(2.0, t.angle())
		elif res.x == 0.0:
			res.x = 1.0
	return res


## Fahrbahnen und Gleise, die das Wegstück a-b berühren: [Achse von, bis, Quadrat der halben Breite, Hauptstraße]. Die meisten Stücke
## berühren keine, dann entfällt _state() für alle ihre Punkte.
static func _roads_by(block: Dictionary, a: Vector2, b: Vector2, own: int) -> Array:
	var res := []
	for cx in range(floori(minf(a.x, b.x) / RoadIndex.CELL), floori(maxf(a.x, b.x) / RoadIndex.CELL) + 1):
		for cz in range(floori(minf(a.y, b.y) / RoadIndex.CELL), floori(maxf(a.y, b.y) / RoadIndex.CELL) + 1):
			var c: Array = block.get(Vector2i(cx, cz), [])
			if c.is_empty():
				continue
			var ax: PackedVector2Array = c[0]
			var w2: PackedFloat32Array = c[1]
			var ids: PackedInt64Array = c[2]
			for i in w2.size():
				if ids[i] == own:
					continue
				var near := Geometry2D.get_closest_points_between_segments(a, b, ax[i * 2], ax[i * 2 + 1])
				if near[0].distance_squared_to(near[1]) < w2[i]:
					res.append([ax[i * 2], ax[i * 2 + 1], w2[i], c[3][i]])
	return res


## Wie _state(), aber nur für die Fahrbahnen aus _roads_by()
static func _state_of(roads: Array, q: Vector2, d: Vector2) -> Vector2:
	var res := Vector2.ZERO
	for o: Array in roads:
		if Geometry2D.get_closest_point_to_segment(q, o[0], o[1]).distance_squared_to(q) >= o[2]:
			continue
		var t: Vector2 = (o[1] - o[0]).normalized()
		if absf(d.cross(t)) < 0.5:
			return Vector2(3.0, 0.0)
		if o[3] == 1:
			res = Vector2(2.0, t.angle())
		elif res.x == 0.0:
			res.x = 1.0
	return res


static func _cell_at(block: Dictionary, q: Vector2) -> Array:
	return block.get(Vector2i(floori(q.x / RoadIndex.CELL), floori(q.y / RoadIndex.CELL)), block[NOTHING])


## Fahrbahnen einmal vorab in ihre Zellen eintragen. Für jede Zelle einzeln im Straßenindex nachzuschlagen kostete ein Vielfaches,
## denn dort steht dasselbe Stück in mehreren Zellen, und Klasse und Breite wären jedes Mal neu zu lesen.
static func _block_roads(ri: RoadIndex, block: Dictionary) -> void:
	for o: Dictionary in ri.roads:
		var cls := String(o["cls"])
		if bool(o["bridge"]) or not cls in CARRIAGE:
			continue
		var hw := float(o["width"]) * 0.5 - 0.15
		var id := int(o["id"])
		var main := int(cls in MAIN)
		var pts: Array = o["pts"]
		for i in pts.size() - 1:
			_enter(block, Vector2(pts[i][0], pts[i][1]), Vector2(pts[i + 1][0], pts[i + 1][1]), hw, id, main)


static func _enter(block: Dictionary, a: Vector2, b: Vector2, hw: float, id: int, main: int) -> void:
	for cx in range(floori((minf(a.x, b.x) - hw) / RoadIndex.CELL), floori((maxf(a.x, b.x) + hw) / RoadIndex.CELL) + 1):
		for cz in range(floori((minf(a.y, b.y) - hw) / RoadIndex.CELL), floori((maxf(a.y, b.y) + hw) / RoadIndex.CELL) + 1):
			var key := Vector2i(cx, cz)
			var c: Array = block.get(key, [])
			if c.is_empty():
				c = _new_cell()
				block[key] = c
			c[0].append(a)
			c[0].append(b)
			c[1].append(hw * hw)
			c[2].append(id)
			c[3].append(main)


static func _new_cell() -> Array:
	return [PackedVector2Array(), PackedFloat32Array(), PackedInt64Array(), PackedByteArray()]


## Gleise ebenso. 1,6 m neben der Achse ist frei: Die Wagen sind 2,65 m breit
static func _block_rails(rails: Array, block: Dictionary) -> void:
	for g in rails:
		var gp: Array = g["pts"] if g is Dictionary else g
		for i in gp.size() - 1:
			_enter(block, Vector2(gp[i][0], gp[i][1]), Vector2(gp[i + 1][0], gp[i + 1][1]), 1.6, -1, 0)


func _add_path(tkey: String, pts: Array, r: Dictionary, side: int):
	if pts.size() < 2:
		return null
	var cum := PackedFloat32Array()
	cum.resize(pts.size())
	var L := 0.0
	cum[0] = 0.0
	for i in pts.size() - 1:
		L += (pts[i + 1] as Vector2).distance_to(pts[i])
		cum[i + 1] = L
	if L < 12.0:
		return null
	# Gehweg neben einer Straße, der auf einer Böschung oder Stützmauer landet (Unterführungen, Terrassen): Liegt das
	# Gelände an mehr als einem Viertel der Punkte über 1,2 m neben der Fahrbahnhöhe, entfällt der Weg – sonst liefen
	# Fußgänger schräg an Mauern entlang
	if side != 0 and not bool(r.get("bridge", false)) and world != null:
		var rp: Array = r["pts"]
		if not rp.is_empty() and (rp[0] as Array).size() >= 3:
			var off := 0
			var nsmp := mini(pts.size(), 5)
			for si in nsmp:
				var q: Vector2 = pts[int(float(si) * float(pts.size() - 1) / float(maxi(nsmp - 1, 1)))]
				var best := INF
				var ry := 0.0
				for v in rp:
					var dd := Vector2(v[0], v[1]).distance_squared_to(q)
					if dd < best:
						best = dd
						ry = float(v[2])
				if absf(world.height_at(q.x, q.y) - ry) > 1.2:
					off += 1
			if off * 4 > nsmp:
				skipped_steep += 1
				return null
	var mid: Vector2 = pts[pts.size() / 2]
	var key := Vector2i(floori(mid.x / CELL), floori(mid.y / CELL))
	if not cells.has(key):
		cells[key] = []
	var path := {"pts": pts, "cum": cum, "len": L, "tile": tkey, "rid": int(r["id"]), "side": side, "w": float(r["width"]),
			"bad": 0, "dead": false, "nx": [null, null], "xings": [], "cut": [false, false], "over": [], "r": r}
	cells[key].append(path)
	for e in 2:
		var q: Vector2 = pts[0] if e == 0 else pts[pts.size() - 1]
		var ek := Vector2i(floori(q.x / ECELL), floori(q.y / ECELL))
		if not ends.has(ek):
			ends[ek] = []
		# An der Kachelgrenze ist der Nachbar oft schon angeschlossen, er erfährt hier von seiner Fortsetzung
		for en: Array in ends[ek]:
			var o: Dictionary = en[0]
			if o["tile"] == tkey or o["nx"][en[1]] == null:
				continue
			var op: Array = o["pts"]
			if (op[0] if en[1] == 0 else op[op.size() - 1] as Vector2).distance_squared_to(q) < 2.25:
				(o["nx"][en[1]] as Array).append([path, 0.0 if e == 0 else L, 1 if e == 0 else -1])
		(ends[ek] as Array).append([path, e])
	return path


## Punkt und Richtung auf dem Weg bei Bogenlänge s -> _sp, _st
func _sample(path: Dictionary, s: float) -> void:
	var cum: PackedFloat32Array = path["cum"]
	var pts: Array = path["pts"]
	var lo := 0
	var hi := cum.size() - 1
	while hi - lo > 1:
		var m := (lo + hi) >> 1
		if cum[m] <= s:
			lo = m
		else:
			hi = m
	var a: Vector2 = pts[lo]
	var b: Vector2 = pts[hi]
	var l := cum[hi] - cum[lo]
	_sp = a.lerp(b, clampf((s - cum[lo]) / maxf(l, 0.001), 0.0, 1.0))
	_st = (b - a) / maxf(l, 0.001)


## Bogenlänge des Wegpunkts, der q am nächsten liegt
func _project(path: Dictionary, q: Vector2) -> float:
	var pts: Array = path["pts"]
	var cum: PackedFloat32Array = path["cum"]
	var best := INF
	var bs := 0.0
	for i in pts.size() - 1:
		var a: Vector2 = pts[i]
		var b: Vector2 = pts[i + 1]
		var ab := b - a
		var l2 := ab.length_squared()
		var t := 0.0 if l2 < 1e-6 else clampf((q - a).dot(ab) / l2, 0.0, 1.0)
		var d := q.distance_squared_to(a + ab * t)
		if d < best:
			best = d
			bs = cum[i] + sqrt(l2) * t
	return bs


func _obst_step() -> void:
	## je Bild höchstens 500 Hindernisse einsortieren
	var budget := 500
	while budget > 0 and not _obst_jobs.is_empty():
		var job: Array = _obst_jobs[0]
		var list: Array = job[1]
		var kind: int = job[2]
		var i: int = job[3]
		var cl: Array = _obst_cells.get(job[0], [])
		while i < list.size() and budget > 0:
			var e: Array = list[i]
			i += 1
			budget -= 1
			match kind:
				0:
					_obst_add(cl, float(e[0]), float(e[1]), 0.32)
				1:
					_obst_add(cl, float(e[0]), float(e[1]), 0.2)
				2:
					var nm: String = e[0]
					var r := 0.0
					match nm:
						"bench", "bike_rack", "bicycle", "cafe_set", "glass_containers":
							r = 0.75
						"litfass", "street_cabinet", "construction_fence":
							r = 0.6
						"bin_public", "post_box", "trash_bags", "cardboard":
							r = 0.38
						"hydrant", "bollard", "parking_meter", "stop_pole", "billboard":
							r = 0.22
						"bus_stop":
							r = 1.1
					if r > 0.0:
						_obst_add(cl, float(e[1]), float(e[2]), r)
				3:
					var yw := float(e[2])
					var fx := -sin(yw) * 1.15
					var fz := -cos(yw) * 1.15
					_obst_add(cl, float(e[0]) + fx, float(e[1]) + fz, 1.0)
					_obst_add(cl, float(e[0]) - fx, float(e[1]) - fz, 1.0)
		job[3] = i
		if i >= list.size():
			_obst_jobs.remove_at(0)


## Steht an der Stelle q (Körperradius r) ein festes Hindernis?
func _obst_hit(q: Vector2, r: float) -> bool:
	var cx := floori(q.x / OCELL)
	var cz := floori(q.y / OCELL)
	for ix in range(cx - 1, cx + 2):
		for iz in range(cz - 1, cz + 2):
			var ol = _obst.get(Vector2i(ix, iz))
			if ol == null:
				continue
			for o in ol:
				var rr: float = o.z + r
				if (o.x - q.x) * (o.x - q.x) + (o.y - q.y) * (o.y - q.y) < rr * rr:
					return true
	return false


func _obst_add(cl: Array, x: float, z: float, r: float) -> void:
	var k := Vector2i(floori(x / OCELL), floori(z / OCELL))
	var a = _obst.get(k)
	if a == null:
		a = []
		_obst[k] = a
		cl.append(k)
	(a as Array).append(Vector3(x, z, r))


# --- Ablauf --------------------------------------------------------------------------------------
func _process(delta: float) -> void:
	_here = Tile.key_at(focus.x, focus.z)
	if not _loading.is_empty():
		var calm: bool = _warm <= 0.0 and (_main == null or _main.get("ready_to_play") != false)
		_slice_end = Time.get_ticks_usec() + ((SLICE_HERE if Ladetakt.an else SLICE_WARM) if not calm else (SLICE_HERE if _loading.has(_here) else SLICE_US))
		_slice.emit()
		_slice_end = 0
	if not enabled:
		return
	var t0 := Time.get_ticks_usec()
	_frame += 1
	if focus.distance_to(_last_focus) > 120.0:
		_warm = 2.5                      # Sprung (Start, Teleport): sofort auffüllen, auch im Blickfeld
	_last_focus = focus
	_now += delta
	var playing: bool = _main == null or _main.get("ready_to_play") != false
	# Nach einem Sprung wird die Kachel am Ziel oft erst gebaut. Bis ihre Wege da sind, läuft die Zeit zum Auffüllen nicht ab
	if playing and not cells.is_empty() and not _no_walks_here():
		_warm = maxf(_warm - delta, 0.0)
	_obst_step()
	_snap_t -= delta
	if _snap_t <= 0.0:
		_snapshot(0.1 - _snap_t)
		_snap_t = 0.1
	_dens_t -= delta
	if _dens_t <= 0.0:
		_dens_t = 1.5
		_update_target()
	if _parade:
		if playing and not cells.is_empty() and _has_models and get_viewport().get_camera_3d() != null:
			_parade = false
			_make_parade()
	_spawn_t -= delta
	if peds.size() < _target and _spawn_t <= 0.0:
		_spawn_t = 0.03 if _warm > 0.0 else 0.15
		_try_spawn()
	_trim_t -= delta
	if _trim_t <= 0.0:
		_trim_t = 0.4 if peds.size() < _target + 15 else 0.12
		_trim()
	var f2 := Vector2(focus.x, focus.z)
	_look()
	for i in range(peds.size() - 1, -1, -1):
		var p: Ped = peds[i]
		p.d2 = p.pos.distance_squared_to(f2)
		if p.d2 > FAR * FAR:
			_free_ped(i)
			continue
		# Entfernungsstufen: nah jedes Bild, weiter weg jedes 2./4. Bild (Bewegung und Animation mit Summenzeit)
		var every := 1 if p.d2 < 2500.0 else (2 if p.d2 < 10000.0 else 4)
		if every > 1 and (_frame + p.fo) % every != 0:
			p.acc += delta
			continue
		var dt := delta + p.acc
		p.acc = 0.0
		if p.lead != null:
			_follow(p, dt)
		else:
			p.think_t -= dt
			if p.think_t <= 0.0:
				var td := 0.22 + rng.randf() * 0.06
				_think(p, td - p.think_t)
				p.think_t = td
			_step(p, dt)
		_apply(p, dt)
	if _dump != null:
		# Entwickler: jede halbe Sekunde alle Lagen als JSON-Zeile (Auswertung/Zeichnung außerhalb)
		_dump_t -= delta
		if _dump_t <= 0.0:
			_dump_t = 0.5
			var rows: Array = []
			for q in peds:
				var pp: Ped = q
				rows.append([snappedf(pp.pos.x, 0.01), snappedf(pp.pos.y, 0.01), pp.state, int(pp.wait), int(pp.on_road), snappedf(pp.v, 0.01),
						int(pp.lead != null), pp.kind, pp.get_instance_id() % 100000, pp.cur])
			var cs: Array = []
			for c in _cars:
				cs.append([snappedf(c[0].x, 0.1), snappedf(c[0].y, 0.1), snappedf(c[2], 0.1)])
			_dump.store_line(JSON.stringify({"t": snappedf(Time.get_ticks_msec() / 1000.0, 0.01), "f": [snappedf(focus.x, 0.1), snappedf(focus.z, 0.1)], "target": _target, "peds": rows, "cars": cs}))
			_dump.flush()
	if _debug:
		_dbg_us += Time.get_ticks_usec() - t0
		_dbg_n += 1
		_dbg_t -= delta
		if _dbg_t <= 0.0:
			_dbg_t = 2.0
			var st := [0, 0, 0]
			var nw := 0
			var nr := 0
			var nm := 0
			for q in peds:
				st[(q as Ped).state] += 1
				nw += int((q as Ped).wait)
				nr += int((q as Ped).on_road)
				nm += int((q as Ped).lead != null)
			print("PEDS n=%d ziel=%d gehen=%d stehen=%d ausweichen=%d | warten=%d fahrbahn=%d begleiter=%d | autos=%d | %.2f ms/Bild" % [
				peds.size(), _target, st[0], st[1], st[2], nw, nr, nm, _cars.size(), _dbg_us / 1000.0 / maxf(_dbg_n, 1)])
			_dbg_us = 0
			_dbg_n = 0


## Soll-Anzahl: Tageszeit x Wetter x Lage. Die Lage zählt Läden im Umkreis und die Fläche der Plätze, sofern dort etwas los ist:
## Neumarkt oder Prager Straße sind voll, ein gepflasterter Werkhof oder eine Wohnstraße nicht.
func _update_target() -> void:
	var hours := 15.0
	var weather := 0
	var em = _main.get("env_mgr") if _main else null
	if em != null:
		hours = float(em.hours)
		weather = int(em.weather)
	var h0 := int(floor(hours)) % 24
	var day: float = lerpf(DAY_CURVE[h0], DAY_CURVE[(h0 + 1) % 24], hours - floor(hours))
	var wet: float = [1.0, 0.95, 0.4, 0.8][clampi(weather, 0, 3)]
	var shops := 0
	var walks := 0.0             # Meter Wege über Plätze im Umkreis von 120 m
	var f2 := Vector2(focus.x, focus.z)
	var c0 := Vector2i(floori((f2.x - 160.0) / CELL), floori((f2.y - 160.0) / CELL))
	var c1 := Vector2i(floori((f2.x + 160.0) / CELL), floori((f2.y + 160.0) / CELL))
	for cx in range(c0.x, c1.x + 1):
		for cz in range(c0.y, c1.y + 1):
			for h in hots.get(Vector2i(cx, cz), []):
				if h["k"] == 0 and (h["p"] as Vector2).distance_squared_to(f2) < 25600.0:
					shops += 1
			for path: Dictionary in cells.get(Vector2i(cx, cz), []):
				if path.has("plaza") and (path["pts"][0] as Vector2).distance_squared_to(f2) < 14400.0:
					walks += float(path["len"])
	var square := minf(walks / 1500.0, 1.0) * clampf(0.2 + shops / 8.0, 0.2, 1.0)
	var area := clampf(LONELY + shops / 45.0 + square, LONELY, 1.4)
	_target = clampi(roundi(target_count * day * wet * area), 2, MAX_PEDS)


## Zu viele (Abend, Regen, ruhige Gegend): ferne bzw. nicht sichtbare Menschen nach und nach entfernen
func _trim() -> void:
	for i in peds.size():
		var p: Ped = peds[i]
		if p.leave and p.d2 > 400.0 and (p.d2 > 10000.0 or not _in_view(p.pos, 120.0)):
			var m := p.mate
			_free_ped(i)
			if m != null:
				_free_ped(peds.find(m))
			return
	if peds.size() <= _target + 3:
		return
	for attempt in 6:
		var i := rng.randi_range(0, peds.size() - 1)
		var p: Ped = peds[i]
		if p.d2 < 1600.0 or p.on_road:
			continue
		if p.d2 > 12100.0 or not _in_view(p.pos, 200.0):
			if p.mate != null:
				continue
			_free_ped(i)
			return


func _in_view(q: Vector2, max_d: float) -> bool:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return false
	var cp := cam.global_position
	var to := Vector2(q.x - cp.x, q.y - cp.z)
	var d := to.length()
	if d > max_d:
		return false
	var fw := -cam.global_transform.basis.z
	return to.dot(Vector2(fw.x, fw.z)) > 0.35 * d


## Fehlen unter dem Spieler noch die Wege? Wo es keine Kachel gibt (Rand der Karte), kommt auch keine mehr
func _no_walks_here() -> bool:
	return _loading.has(_here) or (world != null and world.available.has(_here) and not _rid.has(_here))


## Momentaufnahme alle 0,1 s: Fahrzeuge (Spieler, Verkehr, Bahnen) und Fußgänger-Raster
func _snapshot(dt: float) -> void:
	_cars.clear()
	_cgrid.clear()
	var f2 := Vector2(focus.x, focus.z)
	if _main != null:
		var pl = _main.get("player")
		if pl != null and is_instance_valid(pl):
			var gp: Vector3 = pl.global_position
			var lv: Vector3 = pl.linear_velocity
			var v2 := Vector2(lv.x, lv.z)
			_cars.append([Vector2(gp.x, gp.z), v2, v2.length(), 0.95, 2.3, 0.5])
		var tr = _main.get("traffic")
		if tr != null:
			for c in tr.cars:
				var cp: Vector3 = c.world_pos()
				var q := Vector2(cp.x, cp.z)
				if q.distance_squared_to(f2) > 48400.0:
					continue
				var sp: float = absf(c.speed)
				var hd: float = c.heading
				_cars.append([q, Vector2(-sin(hd), -cos(hd)) * sp, sp, float(c.width) * 0.5, float(c.length) * 0.5, 0.5])
		var tm = _main.get("trams")
		if tm != null:
			var seen := {}
			for b in tm.section_bodies():
				var bp: Vector3 = (b as Node3D).global_position
				var q2 := Vector2(bp.x, bp.z)
				if q2.distance_squared_to(f2) > 48400.0:
					continue
				var id: int = (b as Node3D).get_instance_id()
				var vel := Vector2.ZERO
				if _tram_last.has(id):
					vel = (q2 - (_tram_last[id] as Vector2)) / maxf(dt, 0.01)
					if vel.length() > 30.0:
						vel = Vector2.ZERO
				seen[id] = q2
				_cars.append([q2, vel, vel.length(), 1.35, 7.5, 0.15])      # Bahn: am Bahnsteig steht man dicht daneben
			_tram_last = seen
	for c in _cars:
		var k := Vector2i(floori(c[0].x / CCELL), floori(c[0].y / CCELL))
		if not _cgrid.has(k):
			_cgrid[k] = []
		(_cgrid[k] as Array).append(c)
	_pgrid.clear()
	on_road_pts.clear()
	zebra_waits.clear()
	if _main != null:
		var me = _main.get("walker")                      # die Spielfigur auf der Fahrbahn hält den Verkehr auf wie jeder andere
		if me != null and me.active and me.on_road:
			on_road_pts.append(me.global_position)
	for q3 in peds:
		var p: Ped = q3
		var k2 := Vector2i(floori(p.pos.x / PCELL), floori(p.pos.y / PCELL))
		if not _pgrid.has(k2):
			_pgrid[k2] = []
		(_pgrid[k2] as Array).append(p)
		if p.on_road:
			on_road_pts.append(Vector3(p.pos.x, p.node.position.y, p.pos.y))
		elif p.wait and p.zebra != Vector2.INF and p.cross.get("sig") == null:
			zebra_waits.append(Vector3(p.zebra.x, p.node.position.y, p.zebra.y))


# --- Verhalten -----------------------------------------------------------------------------------
## Geht die Person gerade frei auf ihren Zielpunkt zu (anderer Weg, Schaufenster, zurück vom Ausweichen)?
## Kleine Versätze (< 1,6 m) werden stattdessen im Weitergehen abgebaut.
func _merging(p: Ped) -> bool:
	var l2 := (p.off_t - p.off).length_squared()
	return l2 > 2.56 or (l2 > 0.0016 and (not p.arrive.is_empty() or p.path.is_empty()))


func _heading(p: Ped) -> Vector2:
	var dv := p.off_t - p.off
	if _merging(p):
		return dv.normalized()
	if p.path.is_empty():
		return p.hv
	_sample(p.path, p.s)
	return _st * float(p.dir)


func _think(p: Ped, td: float) -> void:
	if p.state == DODGE:
		return
	var near := p.d2 < 12100.0
	p.ghost_t = maxf(p.ghost_t - td, 0.0)
	# Schatten nur in der Nähe
	var sh := p.d2 < 3600.0
	if sh != p.shadow and p.mesh != null:
		_set_shadow(p, sh)
	if near and not _cars.is_empty():
		var th := _threat(p)
		if not th.is_empty():
			if p.on_road:
				p.run_t = 1.6                               # mitten auf der Fahrbahn: zügig hinüber
			else:
				_start_dodge(p, th)
				return
	if p.state != WALK or p.arc > 0.0:
		return
	p.want = maxf(p.want - p.v * td, 0.0)
	if not near:
		# weit weg: einfach gehen (dort hält auch kein Auto für sie an)
		p.slow = 1.0
		if p.on_road or p.wait:
			p.on_road = false
			p.wait = false
			p.cross = {}
			p.zebra = Vector2.INF
			p.stand_anim = "Idle"
		return
	var h := _heading(p)
	p.hv = h
	var ahead := p.pos + h * (1.25 + p.v * 0.3)
	if p.on_road:
		p.road_t += td
		var hr := _road_hit(ahead)
		if p.road_t > 1.5 and hr.is_empty() and _road_hit(p.pos).is_empty():
			p.on_road = false
			p.cross = {}
			p.zebra = Vector2.INF
			p.along_t = 0.0
			if p.arrive.is_empty():
				p.off_t = Vector2.ZERO
		elif not hr.is_empty() and not _merging(p) and not p.path.is_empty():
			# der Weg führt längs in einer Fahrbahn weiter (zweite Richtungsfahrbahn, Gleiskörper): umkehren
			if absf(h.x * float(hr["tz"]) - h.y * float(hr["tx"])) < 0.3 and not _beside_walk(p, hr["road"]):
				p.along_t += td
				if p.along_t > 1.2:
					p.along_t = -60.0                         # einmal umkehren und auf demselben Weg wieder hinaus
					p.path["bad"] = int(p.path["bad"]) + 1
					_turn(p)
			elif p.along_t > 0.0:
				p.along_t = 0.0
		if not _merging(p) and not p.path.is_empty():
			_avoid(p, h, td)                                # auch beim Queren aneinander vorbei, aber nicht stehen bleiben
		p.slow = 1.0
		return
	if p.wait:
		_wait_think(p, td)
		return
	var hit := _road_hit(ahead)
	if not hit.is_empty():
		if not _road_hit(p.pos).is_empty():
			p.on_road = true                                # steht schon auf der Fahrbahn (kam aus der Ferne): weiter
			p.road_t = 0.0
			return
		_begin_cross(p, hit, h)
		if p.wait or p.on_road:
			return
	_avoid(p, h, td)
	if not _merging(p) and p.arrive.is_empty() and not p.path.is_empty():
		# Abzweige: Überweg auf die andere Straßenseite, Gehweg der Querstraße an der Ecke
		for x in p.path["xings"]:
			var ds: float = (float(x[0]) - p.s) * p.dir
			if ds <= 0.0 or ds >= p.v * td + 0.25 or not _usable(x[1]):
				continue
			# In eine Sackgasse biegt niemand ab, vor einer Sackgasse nimmt jeder den letzten Abzweig
			if _blind(x[1], float(x[2]), 2):
				continue
			if rng.randf() < float(x[4]) or (p.want > 0.0 and x[5] != null) or _blind(p.path, float(x[0]), p.dir):
				if x[5] != null:
					p.want = 0.0
				_switch_path(p, x[1], float(x[2]), int(x[3]))
				p.zebra = x[5] if x[5] != null else Vector2.INF
				return
		p.shop_t -= td
		if p.shop_t <= 0.0:
			p.shop_t = rng.randf_range(4.0, 10.0)
			if p.lead == null and (_try_spot(p, h) if p.path.has("plaza") else _try_window(p, h)):
				p.shop_t = rng.randf_range(40.0, 120.0)
		p.phone_t -= td
		if p.phone_t <= 0.0:
			p.phone_t = rng.randf_range(90.0, 400.0)
			if p.kind != "k" and p.mate == null:
				p.state = STAND
				p.stand_anim = "Phone"
				p.t = rng.randf_range(6.0, 18.0)
				p.face = NAN


## Fahrbahn unter dem Punkt? Liefert den Straßentreffer oder {}
func _road_hit(q: Vector2) -> Dictionary:
	var hit := world.nearest(q.x, q.y, 9.0)
	if hit.is_empty() or hit["bridge"]:
		return {}
	if float(hit["d"]) < float(hit["road"]["width"]) * 0.5 - 0.15:
		return hit
	return {}


func _begin_cross(p: Ped, hit: Dictionary, h: Vector2) -> void:
	var t := Vector2(hit["tx"], hit["tz"])
	var sn := absf(h.x * t.y - h.y * t.x)
	var w: float = hit["road"]["width"]
	var merging := _merging(p)
	if sn < 0.3:
		if not merging and not p.path.is_empty():
			if _beside_walk(p, hit["road"]):
				return
			# der Weg läuft hier in einer Fahrbahn weiter (z. B. zweite Richtungsfahrbahn): umkehren
			if not _at_end(p):
				p.path["bad"] = int(p.path["bad"]) + 1
				_turn(p)
			return
		sn = 0.3
	var L := minf(w / sn + 1.5, 26.0)
	var ang := atan2(t.y, t.x)
	var minor := String(hit["road"].get("cls", "")) == "service"      # Zufahrten, Parkplatzwege: nie ampelgeregelt
	var sig = null if minor else _signal_for(p.pos + h * (L * 0.5), ang)
	if not merging and not p.path.is_empty() and p.zebra == Vector2.INF:
		var ov := _over_at(p)                       # hat side_walks() schon geprüft, samt Ampel
		if ov.is_empty() and not _may_cross(p.pos, p.pos + h * L):
			if not _at_end(p):                          # Hauptstraßen nur an der Ampel oder am Überweg queren
				_turn(p)
			return
		if sig == null and not minor and not ov.is_empty():
			sig = _signal_for(ov[2], ov[3])
	p.wait_t = 0.0
	p.cross = {"a": p.pos, "h": h, "L": L, "T": L / (p.v0 * 1.15), "sig": sig, "minor": minor}
	if _cross_clear(p):
		p.on_road = true
		p.road_t = 0.0
		if _debug:
			_dbg_cross(p, "ohne Halt")
	else:
		p.wait = true
		p.wait_t = 0.0
		p.wait_max = rng.randf_range(90.0, 130.0) if p.cross["sig"] != null else rng.randf_range(25.0, 45.0)


## Der errechnete Gehweg gehört zu dieser Straße (wer gerade gequert hat, steht noch halb darauf) oder überdeckt nur eine
## Zufahrt: weitergehen
static func _beside_walk(p: Ped, road: Dictionary) -> bool:
	return int(p.path["side"]) != 0 and (int(road["id"]) == int(p.path["rid"]) or String(road.get("cls", "")) == "service")


## Die Fahrbahn voraus liegt am Ende des Weges: gleich hier den Anschluss nehmen, statt vor dem Bordstein umzukehren
func _at_end(p: Ped) -> bool:
	if (float(p.path["len"]) - p.s if p.dir > 0 else p.s) >= 4.0:
		return false
	_path_end(p)
	return true


## Erlaubte Querung, vor oder in der die Person auf ihrem Weg gerade ist, sonst leer
func _over_at(p: Ped) -> Array:
	for o: Array in p.path["over"]:
		if p.s > float(o[0]) - 5.0 and p.s < float(o[1]) + 5.0:
			return o
	return []


## Führt der Weg von a nach b höchstens dort über eine Hauptstraße, wo Ampel oder Überweg sind?
func _may_cross(a: Vector2, b: Vector2) -> bool:
	for f: float in [0.25, 0.5, 0.75]:
		var hit := _road_hit(a.lerp(b, f))
		if hit.is_empty() or not String(hit["road"].get("cls", "")) in MAIN:
			continue
		var q := Vector2(hit["px"], hit["pz"])
		if not _marked(q) and _signal_for(q, atan2(hit["tz"], hit["tx"])) == null:
			return false
	return true


func _marked(q: Vector2) -> bool:
	var tile: Tile = world.tiles.get(Tile.key_at(q.x, q.y))
	if tile == null:
		return false
	for c in tile.city.get("crossings", []):
		if Vector2(c[0], c[1]).distance_squared_to(q) < 81.0:
			return true
	return false


## Wartende am Fahrbahnrand stellen sich nebeneinander statt ineinander (nur seitlich, nicht auf die Fahrbahn)
func _spread(p: Ped) -> void:
	var side := Vector2(-p.hv.y, p.hv.x)
	var ps := 0.0
	var px := floori(p.pos.x / PCELL)
	var pz := floori(p.pos.y / PCELL)
	for ix in range(px - 1, px + 2):
		for iz in range(pz - 1, pz + 2):
			var pl = _pgrid.get(Vector2i(ix, iz))
			if pl == null:
				continue
			for q0 in pl:
				var q: Ped = q0
				if q == p or q.v > 0.3 or q == p.mate or q.lead == p:
					continue
				var d := p.pos - q.pos
				var l := d.length()
				if l >= 0.7:
					continue
				var sd := d.dot(side)
				if absf(sd) < 0.12:
					# (fast) hintereinander oder aufeinander: die Reihenfolge der Objekte entscheidet die Seite
					sd = 0.12 if p.get_instance_id() > q.get_instance_id() else -0.12
				ps += signf(sd) * (0.7 - l)
	if ps != 0.0:
		var mv := side * clampf(ps * 0.6, -0.2, 0.2)
		var same := p.off == p.off_t
		p.off += mv
		if same:
			p.off_t = p.off
		if p.path.is_empty():
			p.pos += mv


func _wait_think(p: Ped, td: float) -> void:
	p.wait_t += td
	_spread(p)
	p.stand_anim = "Look" if p.wait_t < 3.4 or (p.cross.get("sig") == null and fmod(p.wait_t, 9.0) < 3.2) else "Idle"
	if p.wait_t > 0.7 and _cross_clear(p):
		p.wait = false
		p.on_road = true
		p.road_t = 0.0
		p.stand_anim = "Idle"
		if _debug:
			_dbg_cross(p, "nach %.1f s Warten" % p.wait_t)
		return
	if p.wait_t > p.wait_max:
		p.wait = false
		p.stand_anim = "Idle"
		if not _merging(p) and not p.path.is_empty():
			_turn(p)                                        # aufgeben und umkehren
		else:
			p.on_road = true                                # Übergang auf den anderen Weg: jetzt gehen
			p.road_t = 0.0


func _dbg_cross(p: Ped, how: String) -> void:
	var st := "keine Ampel"
	if p.cross.get("sig") != null:
		var names := ["Rot", "Rot-Gelb", "Grün", "Gelb"]
		st = "Ampel, Querverkehr:"
		for a in p.cross["sig"]:
			st += " " + names[SignalCtl.state(a[2], a[1])]
	print("PEDS quert bei (%.0f, %.0f) %s, %.1f m, %s%s%s" % [p.pos.x, p.pos.y, how, float(p.cross["L"]), st,
			", eilig" if p.hurry else "", ", Überweg" if p.zebra != Vector2.INF else ""])


func _signal_for(q: Vector2, ang: float):
	var near := []
	var cx := floori(q.x / SCELL)
	var cz := floori(q.y / SCELL)
	for ix in range(cx - 1, cx + 2):
		for iz in range(cz - 1, cz + 2):
			near.append_array(sigs.get(Vector2i(ix, iz), []))
	return _signal_in(near, q, ang)


static func _signal_in(lights: Array, q: Vector2, ang: float):
	var best = null
	var bd := 484.0                     # Ampelknoten höchstens 22 m von der Querungsmitte
	for sg in lights:
		var d := (sg["p"] as Vector2).distance_squared_to(q)
		if d < bd:
			bd = d
			best = sg
	if best == null:
		return null
	var res: Array = []
	for a in best["apps"]:
		if absf(cos(float(a[0]) - ang)) >= 0.6:           # Zufahrten längs der zu querenden Fahrbahn
			res.append(a)
	return res if not res.is_empty() else null


func _cross_clear(p: Ped) -> bool:
	var c := p.cross
	var T: float = c["T"]
	if c["sig"] != null:
		var red := true
		for a in c["sig"]:
			if SignalCtl.state(a[2], a[1]) != SignalCtl.RED or SignalCtl.state(a[2], a[1], SignalCtl.clock + minf(T * 0.7, 6.0)) != SignalCtl.RED:
				red = false
				break
		if not red:
			# Eilige gehen bei Rot, wenn weit und breit nichts kommt
			if not (p.hurry and p.wait_t > 4.0 and _gap_clear(c["a"], c["h"], c["L"], T + 6.0)):
				return false
	return _gap_clear(c["a"], c["h"], c["L"], T)


## Kommt in der Zeit T (plus Sicherheit) ein Fahrzeug über die Querungslinie a -> a + h * L?
## Gerechnet wird mit der Geradeausfahrt jedes Fahrzeugs: Schnittpunkt seiner Fahrlinie mit der Querungslinie.
## Wer parallel zur Gehrichtung fährt (Verkehr auf der Straße, an der man entlanggeht), kreuzt nicht.
func _gap_clear(a: Vector2, h: Vector2, L: float, T: float) -> bool:
	for c in _cars:
		var cp: Vector2 = c[0]
		var sp: float = c[2]
		var hl: float = c[4]
		var r := cp - a
		if r.length_squared() > 22500.0:
			continue
		if sp < 0.6:
			var al := r.dot(h)
			if al > -1.0 and al < L + 1.0 and absf(h.x * r.y - h.y * r.x) < hl + 0.8:
				return false                                # steht auf der Querung
			continue
		var vd: Vector2 = (c[1] as Vector2) / sp
		var den := vd.x * h.y - vd.y * h.x
		if absf(den) < 0.25:
			# fährt längs: nur gefährlich, wenn es auf der Querungslinie selbst entlangkommt
			var al2 := r.dot(h)
			if absf(h.x * r.y - h.y * r.x) < float(c[3]) + 1.0 and al2 > -sp * (T + 2.0) - hl and al2 < L + sp * (T + 2.0) + hl:
				return false
			continue
		var tc := (-r.x * h.y + r.y * h.x) / den            # Strecke des Fahrzeugs bis zur Querungslinie
		var u := (-r.x * vd.y + r.y * vd.x) / den           # Stelle auf der Querungslinie
		if u > -1.8 and u < L + 1.8 and tc > -(hl + 1.0) and tc < sp * (T + 2.5) + hl + 3.0:
			return false
	return true


## Fährt ein Fahrzeug auf die Person zu? -> [Fahrzeug, seitlicher Abstand mit Vorzeichen] oder []
func _threat(p: Ped) -> Array:
	var cx := floori(p.pos.x / CCELL)
	var cz := floori(p.pos.y / CCELL)
	for ix in range(cx - 1, cx + 2):
		for iz in range(cz - 1, cz + 2):
			var list = _cgrid.get(Vector2i(ix, iz))
			if list == null:
				continue
			for c in list:
				var sp: float = c[2]
				if sp < 1.5:
					continue
				var vd: Vector2 = (c[1] as Vector2) / sp
				var rel: Vector2 = p.pos - (c[0] as Vector2)
				var along := rel.dot(vd)
				var hl: float = c[4]
				if along < -hl or along > hl + sp * 1.3 + 2.0:
					continue
				var side := vd.x * rel.y - vd.y * rel.x
				if absf(side) < float(c[3]) + float(c[5]):
					return [c, side]
	return []


func _start_dodge(p: Ped, th: Array) -> void:
	var c: Array = th[0]
	var side: float = th[1]
	var vd: Vector2 = (c[1] as Vector2).normalized()
	var perp := Vector2(-vd.y, vd.x) * (1.0 if side >= 0.0 else -1.0)
	p.arc = 0.0
	p.back = false
	p.dodge_to = p.off + perp * (float(c[3]) + 1.4 - absf(side))
	p.state = DODGE
	p.t = 0.0
	p.wait = false
	p.arrive = {}
	p.off_t = Vector2.ZERO
	p.face = NAN


## Seitlich ausweichen: freie Spur zwischen Hindernissen und anderen Menschen suchen, sonst langsamer werden
func _avoid(p: Ped, h: Vector2, td: float) -> void:
	var right := Vector2(-h.y, h.x)
	var merging := _merging(p) or p.path.is_empty()
	var lo := -1.2
	var hi := 1.2
	var lo2 := -1.2                     # erweiterter Bereich, nur wenn sonst kein Durchkommen ist
	var hi2 := 1.2
	var wr := PAIR_GAP if p.mate != null else 0.0
	if not merging:
		var road_left: bool = int(p.path["side"]) * p.dir > 0
		if int(p.path["side"]) != 0:
			lo = -1.0
			hi = 1.0
			lo2 = -1.0 if road_left else -1.9          # zur Fahrbahn nie näher als 0,4 m an die Kante
			hi2 = 1.9 if road_left else 1.0
	hi -= wr
	hi2 -= wr
	var blocked: Array = []             # [a, b, v längs, fwd] in Verschiebung relativ zur jetzigen Lage
	var probe := p.pos + h * 1.3
	# feste Hindernisse
	var ox := floori(probe.x / OCELL)
	var oz := floori(probe.y / OCELL)
	for ix in range(ox - 1, ox + 2):
		for iz in range(oz - 1, oz + 2):
			var ol = _obst.get(Vector2i(ix, iz))
			if ol == null:
				continue
			for o in ol:
				var rel := Vector2(o.x - p.pos.x, o.y - p.pos.y)
				var fwd := rel.dot(h)
				var r: float = o.z
				if fwd < -0.2 or fwd > 3.6 + r:
					continue
				var sd := rel.dot(right)
				if absf(sd) > r + 2.6:
					continue
				blocked.append([sd - r - 0.34 - wr, sd + r + 0.34, 0.0, fwd - r])
	# andere Menschen
	if p.ghost_t <= 0.0:
		var px := floori(probe.x / PCELL)
		var pz := floori(probe.y / PCELL)
		for ix in range(px - 1, px + 2):
			for iz in range(pz - 1, pz + 2):
				var pl = _pgrid.get(Vector2i(ix, iz))
				if pl == null:
					continue
				for q0 in pl:
					var q: Ped = q0
					if q == p or q == p.mate or q.lead == p or q.dead:
						continue
					var rel2 := q.pos - p.pos
					var fwd2 := rel2.dot(h)
					if fwd2 < -0.2 or fwd2 > 2.8:
						continue
					var sd2 := rel2.dot(right)
					if absf(sd2) > 2.4:
						continue
					var qv := q.hv.dot(h) * q.v
					if qv >= p.v0 - 0.08 and fwd2 > 0.7:
						continue                            # geht vor mir mindestens so schnell: kein Hindernis
					var a := sd2 - 0.62 - wr
					var b := sd2 + 0.62
					if qv < -0.2:
						a -= 0.35                           # Gegenverkehr: rechts aneinander vorbei
					if q.mate != null and q.lead == null:
						var qr := Vector2(-q.hv.y, q.hv.x).dot(right) * PAIR_GAP
						a = minf(a, a + qr)
						b = maxf(b, b + qr)
					blocked.append([a, b, maxf(qv, 0.0), fwd2 - 0.3])
	var want := 0.0 if merging else clampf(p.lat0, lo, hi) - p.lat
	if blocked.is_empty():
		# freie Bahn: nur gemächlich zur gewohnten Spur zurück (sonst Schlangenlinien um jeden Mast)
		p.lat_t = move_toward(p.lat, p.lat + want, 0.07)
		p.slow = 1.0
		p.stuck_t = 0.0
		return
	var best := INF
	var bx := 0.0
	var cands: Array = [want, 0.0]
	for bl in blocked:
		cands.append(float(bl[0]) - 0.03)
		cands.append(float(bl[1]) + 0.03)
	if not merging:
		for pass_i in 2:
			var l0 := lo if pass_i == 0 else lo2
			var h0 := hi if pass_i == 0 else hi2
			for x in cands:
				var xv: float = x
				if p.lat + xv < l0 - 0.001 or p.lat + xv > h0 + 0.001:
					continue
				var free := true
				for bl in blocked:
					if xv > float(bl[0]) and xv < float(bl[1]):
						free = false
						break
				if not free:
					continue
				var cost := absf(xv) + 0.3 * absf(xv - want)
				if cost < best:
					best = cost
					bx = xv
			if best < INF:
				break
	if best < INF:
		p.lat_t = p.lat + bx
		p.stuck_t = 0.0
		# was jetzt noch direkt vor mir ist, gibt das Tempo vor, bis die Spur frei ist
		var vmax := p.v0
		for bl in blocked:
			if 0.0 > float(bl[0]) + 0.12 and 0.0 < float(bl[1]) - 0.12 and float(bl[3]) < 1.1:
				vmax = minf(vmax, float(bl[2]) + maxf(float(bl[3]) - 0.35, 0.0) * 1.2)
		p.slow = clampf(vmax / p.v0, 0.0, 1.0)
	else:
		# keine freie Spur: hinter dem Vordermann bleiben / kurz warten
		var vmax2 := p.v0
		for bl in blocked:
			if 0.0 > float(bl[0]) + 0.1 and 0.0 < float(bl[1]) - 0.1:
				vmax2 = minf(vmax2, float(bl[2]) + maxf(float(bl[3]) - 0.45, 0.0) * 1.0)
		p.slow = clampf(vmax2 / p.v0, 0.0, 1.0)
		if p.slow < 0.25:
			p.stuck_t += td
			if p.stuck_t > 3.0:
				p.ghost_t = 2.5                             # festgefahren: kurz aneinander vorbeidrängeln
				p.stuck_t = 0.0
		else:
			p.stuck_t = 0.0


## Schaufenster in der Nähe ansteuern
func _try_window(p: Ped, h: Vector2) -> bool:
	if rng.randf() > (0.5 if p.kind != "k" else 0.15) or p.hurry or p.mate != null:
		return false
	var arr: Array = hots.get(Vector2i(floori(p.pos.x / CELL), floori(p.pos.y / CELL)), [])
	for hot in arr:
		if hot["k"] != 0:
			continue
		var d: Vector2 = (hot["p"] as Vector2) - p.pos
		var l2 := d.length_squared()
		if l2 > 42.0 or l2 < 1.0 or d.dot(h) < 1.0:
			continue
		if not _road_hit(hot["p"]).is_empty() or not _road_hit(p.pos + d * 0.5).is_empty() or _obst_hit(hot["p"], 0.45):
			continue
		_sample(p.path, p.s)
		var right := Vector2(-_st.y, _st.x) * float(p.dir)
		p.off_t = (hot["p"] as Vector2) + Vector2(rng.randf_range(-0.5, 0.5), rng.randf_range(-0.5, 0.5)) - (_sp + right * p.lat)
		p.arrive = {"yaw": float(hot["yaw"]), "anim": "Idle" if rng.randf() < 0.75 else "Phone", "t": rng.randf_range(4.0, 14.0)}
		return true
	return false


## Auf einem Platz stehen bleiben: allein mit Blick auf Kirche oder Schloss, zu zweit im Gespräch
func _try_spot(p: Ped, h: Vector2) -> bool:
	if p.hurry or rng.randf() > 0.6:
		return false
	for hot: Dictionary in hots.get(Vector2i(floori(p.pos.x / CELL), floori(p.pos.y / CELL)), []):
		if hot["k"] != 3 or float(hot.get("until", 0.0)) > _now:
			continue
		var d: Vector2 = (hot["p"] as Vector2) - p.pos
		var l2 := d.length_squared()
		if l2 > 64.0 or l2 < 3.0 or d.dot(h) < 0.0 or _obst_hit(hot["p"], 0.45):
			continue
		# Der Abstecher führt vom Weg herunter: weder das Ziel noch die Strecke dahin darf auf Fahrbahn oder Gleis liegen
		if not _road_hit(hot["p"]).is_empty() or not _road_hit(p.pos + d * 0.5).is_empty():
			continue
		var taken := false
		for q in _pgrid.get(Vector2i(floori(hot["p"].x / PCELL), floori(hot["p"].y / PCELL)), []):
			taken = taken or (q as Ped).pos.distance_squared_to(hot["p"]) < 2.5
		if taken:
			continue
		_sample(p.path, p.s)
		var right := Vector2(-_st.y, _st.x) * float(p.dir)
		p.off_t = (hot["p"] as Vector2) - (_sp + right * p.lat)
		# Schaut ein Paar gemeinsam, muss die Blickrichtung zur Gehrichtung passen, sonst stünde einer hinter dem anderen
		var ahead := Vector2(-sin(float(hot["yaw"])), -cos(float(hot["yaw"]))).dot(d.normalized())
		var talk := p.mate != null and (rng.randf() < 0.7 or absf(ahead) < 0.7)
		# Die Begleitung steht rechts, gemessen an der Richtung, aus der die beiden kommen
		var yaw := atan2(d.y, -d.x) if talk else float(hot["yaw"])
		var anim := "Talk"
		if not talk:
			anim = "Phone" if rng.randf() < 0.2 and p.kind != "k" else ("Look" if rng.randf() < 0.3 else "Idle")
		var stay := rng.randf_range(12.0, 45.0)
		p.arrive = {"yaw": yaw, "anim": anim, "t": stay}
		# Vormerken, sonst laufen zwei auf denselben Fleck zu und stehen ineinander
		hot["until"] = _now + stay + d.length() / maxf(p.v0, 0.5)
		return true
	return false


## Umkehren: stehen bleiben, umsehen, dann im kleinen Bogen zurück. Auf der Fahrbahn und nach langem Warten ohne Pause
func _turn(p: Ped) -> void:
	# Wer im selben Umkreis zum dritten Mal kehrtmacht, sitzt fest: stehen bleiben, aufs Telefon sehen, bei Gelegenheit verschwinden
	if p.pos.distance_squared_to(p.turn_p) > 3600.0:
		p.turn_p = p.pos
		p.turns = 0
	p.turns += 1
	var waited := p.wait
	p.wait = false
	if p.turns >= 3:
		p.turns = 1
		p.leave = true
		p.stand_anim = "Phone" if p.kind != "k" else "Idle"
		p.t = rng.randf_range(25.0, 60.0)
	elif p.on_road or waited:
		_start_arc(p)
		return
	else:
		p.stand_anim = "Look"
		p.t = rng.randf_range(1.8, 4.0)
	p.state = STAND
	p.back = true
	p.face = NAN


func _start_arc(p: Ped) -> void:
	p.back = false
	p.state = WALK
	p.stand_anim = "Idle"
	p.arc = 0.001
	p.arc_side = -1.0 if p.lat > 0.0 else 1.0            # zur Wegmitte hin
	p.arc_off = p.off


## Halbkreis mit TURN_R um den Umkehrpunkt, danach gilt die Gegenrichtung
func _step_arc(p: Ped, dt: float) -> void:
	p.v = move_toward(p.v, 0.6, 1.6 * dt)
	p.arc += p.v * dt / TURN_R
	_sample(p.path, p.s)
	var d := _st * float(p.dir)
	var side := Vector2(-d.y, d.x) * p.arc_side
	if p.arc < PI:
		p.off = p.arc_off + d * TURN_R * sin(p.arc) + side * TURN_R * (1.0 - cos(p.arc))
		p.hv = d * cos(p.arc) + side * sin(p.arc)
		return
	p.arc = 0.0
	p.rt = Vector2.ZERO
	p.dir = -p.dir
	p.lat = -(p.lat + p.arc_side * 2.0 * TURN_R)
	p.lat_t = clampf(p.lat0, -0.9, 0.9)
	p.off = p.arc_off
	p.off_t = Vector2.ZERO
	p.hv = -d


## Auf einen anderen Weg wechseln: Lage bleibt, der Versatz zum neuen Wegpunkt wird im Gehen abgebaut
func _switch_path(p: Ped, path: Dictionary, s: float, dir: int) -> void:
	_ensure(path)
	_sample(path, s)
	if dir == 2:
		dir = 1 if rng.randf() < 0.5 else -1
	elif dir == 0:
		dir = 1 if _st.dot(p.hv) >= 0.0 else -1
	if _blind(path, s, dir) and not _blind(path, s, -dir):
		dir = -dir
	var right := Vector2(-_st.y, _st.x) * float(dir)
	p.arc = 0.0
	p.rt = Vector2.ZERO
	p.path = path
	p.s = s
	p.dir = dir
	p.lat = clampf(p.lat0, -0.9, 0.9 - (PAIR_GAP if p.mate != null else 0.0))
	p.lat_t = p.lat
	p.off = p.pos - (_sp + right * p.lat)
	p.off_t = Vector2.ZERO
	p.arrive = {}


func _ensure(path: Dictionary) -> void:
	for e in 2:
		if path["nx"][e] == null:
			_connect_end(path, e)


## Endet der Weg in Richtung dir (2 = egal) nach weniger als BLIND Metern ohne Abzweig und ohne Anschluss? Führt der Anschluss
## selbst nur in eine Sackgasse, zählt er nicht, deep begrenzt diese Suche
func _blind(path: Dictionary, s: float, dir: int, deep := 2) -> bool:
	if dir == 2 or dir == 0:
		return _blind(path, s, 1, deep) and _blind(path, s, -1, deep)
	if (float(path["len"]) - s if dir > 0 else s) > BLIND:
		return false
	for x: Array in path["xings"]:
		if (float(x[0]) - s) * dir > 1.0 and _usable(x[1]):
			return false
	_ensure(path)
	for c: Array in path["nx"][1 if dir > 0 else 0]:
		if _usable(c[0]) and (deep <= 0 or not _blind(c[0], c[1], c[2], deep - 1)):
			return false
	return true


static func _usable(path: Dictionary) -> bool:
	return not path["dead"] and int(path["bad"]) < 2


## Nächster Überweg auf diesem Weg ab s bis SEEK: [Entfernung, Richtung] oder leer
func _seek(path: Dictionary, s: float) -> Array:
	var best := []
	for x: Array in path["xings"]:
		var d := absf(float(x[0]) - s)
		if x[5] != null and d > 1.0 and d < (SEEK if best.is_empty() else float(best[0])) and _usable(x[1]):
			best = [d, 1 if float(x[0]) > s else -1]
	return best


func _add_xing(path: Dictionary, s: float, o: Dictionary, so: float, dcode: int, prob: float) -> void:
	for x in path["xings"]:
		if x[1] == o and absf(float(x[0]) - s) < 1.5:
			return
	(path["xings"] as Array).append([s, o, so, dcode, prob, null])


## Gehrichtung nach dem Wechsel auf einen Weg der Länge l bei Bogenlänge s: vom nahen Ende weg, in der Mitte beliebig (2)
static func _dcode(s: float, l: float) -> int:
	var m := minf(18.0, l * 0.5)
	return 1 if s < m else (-1 if s > l - m else 2)


## Anschlüsse eines Wegendes (einmal je Ende): Fortsetzung am selben Punkt, Gehwege der Querstraßen an der Ecke
## (Schnittpunkt der Gehweglinien, noch vor der Fahrbahn), sonst gegenüberliegender Gehweg. Ein gekürztes Ende liegt am
## Bordstein der querenden Straße oder dort, wo die Linie in eine Nachbarfahrbahn einschwenkt: Weiter geht es auf jedem Gehweg
## im Umkreis von 7 m, zu dem keine Fahrbahn dazwischenliegt.
func _connect_end(path: Dictionary, e: int) -> void:
	var nx: Array = []
	path["nx"][e] = nx
	var pts: Array = path["pts"]
	var cum: PackedFloat32Array = path["cum"]
	var short: bool = path["cut"][e]
	var n := pts.size()
	var E: Vector2 = pts[n - 1] if e == 1 else pts[0]
	var s_end: float = float(path["len"]) if e == 1 else 0.0
	var ck := Vector2i(floori(E.x / ECELL), floori(E.y / ECELL))
	for ix in range(ck.x - 1, ck.x + 2):
		for iz in range(ck.y - 1, ck.y + 2):
			for en in ends.get(Vector2i(ix, iz), []):
				var o: Dictionary = en[0]
				if o == path or o["dead"]:
					continue
				var op: Array = o["pts"]
				var oq: Vector2 = op[0] if en[1] == 0 else op[op.size() - 1]
				if oq.distance_squared_to(E) < 2.25:
					nx.append([o, 0.0 if en[1] == 0 else float(o["len"]), 1 if en[1] == 0 else -1])
	var cont := not nx.is_empty()
	var tile: Tile = world.tiles.get(path["tile"])
	var sides: Dictionary = _rid.get(path["tile"], {})
	if tile != null and tile.road_index != null:
		var rp: Array = path["r"]["pts"]
		var N := Vector2(rp[rp.size() - 1][0], rp[rp.size() - 1][1]) if e == 1 else Vector2(rp[0][0], rp[0][1])
		var rids := {}
		var ri: RoadIndex = tile.road_index
		var at := E if short else N
		var c0 := Vector2i(((at - Vector2.ONE * 14.0) / RoadIndex.CELL).floor()) if short else Vector2i((at / RoadIndex.CELL).floor())
		var c1 := Vector2i(((at + Vector2.ONE * 14.0) / RoadIndex.CELL).floor()) if short else c0
		for cx in range(c0.x, c1.x + 1):
			for cz in range(c0.y, c1.y + 1):
				for seg in ri.cells.get(Vector2i(cx, cz), []):
					var cp := Geometry2D.get_closest_point_to_segment(at, Vector2(seg[0], seg[1]), Vector2(seg[2], seg[3]))
					var reach := float(ri.roads[seg[4]]["width"]) * 0.5 + 8.0 if short else 1.22
					if cp.distance_squared_to(at) < reach * reach:
						rids[int(ri.roads[seg[4]]["id"])] = true
		if not short:
			rids.erase(int(path["rid"]))
		# Endstück (18 m), ohne Fortsetzung um 14 m über das Ende hinaus verlängert (Gehweg gegenüber)
		var tail: Array = []            # [Punkt, s]
		var i := n - 1 if e == 1 else 0
		var stp := -1 if e == 1 else 1
		while i >= 0 and i < n:
			tail.append([pts[i], cum[i]])
			if absf(cum[i] - s_end) > 18.0:
				break
			i += stp
		var ext := Vector2.ZERO
		if not cont and not short and tail.size() > 1:
			ext = E + ((E - (tail[1][0] as Vector2)).normalized()) * 14.0
		for rid in rids:
			for list: Array in sides.get(rid, []):
				for o: Dictionary in list:
					if o != path:
						_connect_to(path, e, o, tail, E, ext, cont, short)
	if nx.is_empty() and tile != null and tile.road_index != null:
		_connect_near(path, e, E, tile.road_index, sides)
	if nx.is_empty():
		# Gegenüberliegender Gehweg derselben Straße. Gekürzte Seiten enden an verschiedenen Stellen, deshalb zählt der
		# nächste Punkt, und nur in Straßenbreite
		var own: Array = sides.get(int(path["rid"]), [])
		if own.size() == 2 and int(path["side"]) != 0:
			var to := _nearest_of(own[1 if int(path["side"]) > 0 else 0], E, float(path["w"]) + 6.0)
			if not to.is_empty() and _may_cross(E, to[2]):
				nx.append([to[0], to[1], _dcode(to[1], float(to[0]["len"]))])


## Kein Anschluss in Laufrichtung (Fahrbahn wechselt die Breite, Fortsetzung liegt im Gleis): die zwei nächsten Gehwege bis 15 m,
## notfalls über eine Nebenstraße
func _connect_near(path: Dictionary, e: int, E: Vector2, ri: RoadIndex, sides: Dictionary) -> void:
	var c0 := Vector2i(((E - Vector2.ONE * 24.0) / RoadIndex.CELL).floor())
	var c1 := Vector2i(((E + Vector2.ONE * 24.0) / RoadIndex.CELL).floor())
	var seen := {}
	var found := []
	for cx in range(c0.x, c1.x + 1):
		for cz in range(c0.y, c1.y + 1):
			for seg in ri.cells.get(Vector2i(cx, cz), []):
				var id := int(ri.roads[seg[4]]["id"])
				if seen.has(id):
					continue
				seen[id] = true
				for list: Array in sides.get(id, []):
					for o: Dictionary in list:
						if o == path:
							continue
						var to := _nearest_of([o], E, 15.0)
						if not to.is_empty() and _may_cross(E, to[2]):
							found.append([(to[2] as Vector2).distance_to(E), o, to[1]])
	found.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for f: Array in found.slice(0, 2):
		var dc := _dcode(f[2], float(f[1]["len"]))
		(path["nx"][e] as Array).append([f[1], f[2], dc])
		_add_xing(f[1], f[2], path, float(path["len"]) if e == 1 else 0.0, -1 if e == 1 else 1, 0.15)


## Anschluss eines Wegendes E an den Weg o einer Querstraße: Schnittpunkt mit dem Endstück oder mit dessen Verlängerung ext
func _connect_to(path: Dictionary, e: int, o: Dictionary, tail: Array, E: Vector2, ext: Vector2, cont: bool, short: bool) -> void:
	var nx: Array = path["nx"][e]
	var op: Array = o["pts"]
	var oc: PackedFloat32Array = o["cum"]
	var ol := float(o["len"])
	for j in op.size() - 1:
		var a: Vector2 = op[j]
		var b: Vector2 = op[j + 1]
		if a.distance_squared_to(E) > 3600.0 and b.distance_squared_to(E) > 3600.0:
			continue
		for k in tail.size() - 1:
			var X = Geometry2D.segment_intersects_segment(tail[k][0], tail[k + 1][0], a, b)
			if X == null:
				continue
			var so: float = oc[j] + a.distance_to(X)
			var ms: float = float(tail[k][1]) + (float(tail[k + 1][1]) - float(tail[k][1])) * ((tail[k][0] as Vector2).distance_to(X) / maxf((tail[k][0] as Vector2).distance_to(tail[k + 1][0]), 0.001))
			_add_xing(path, ms, o, so, _dcode(so, ol), 0.3 if cont else 0.8)
			_add_xing(o, so, path, ms, -1 if e == 1 else 1, 0.25)
			if not short:
				return
			break
		if ext != Vector2.ZERO:
			var X2 = Geometry2D.segment_intersects_segment(E, ext, a, b)
			if X2 != null and _may_cross(E, X2):
				var so2: float = oc[j] + a.distance_to(X2)
				nx.append([o, so2, _dcode(so2, ol)])
				return
	if short:
		var to := _nearest_of([o], E, 7.0)
		if to.is_empty() or not _road_hit(E.lerp(to[2], 0.5)).is_empty():
			return
		nx.append([o, to[1], _dcode(to[1], ol)])
		# Auch der andere Weg soll hierher abzweigen können, sonst betritt das Stück nie wieder jemand
		_add_xing(o, to[1], path, float(path["len"]) if e == 1 else 0.0, -1 if e == 1 else 1, 0.25)


## Wegende: auf den anschließenden Weg übergehen (Fortsetzung, andere Straßenseite), sonst umkehren
func _path_end(p: Ped) -> void:
	var path := p.path
	var e := 1 if p.dir > 0 else 0
	if path["nx"][e] == null:
		_connect_end(path, e)
	p.s = clampf(p.s, 0.0, float(path["len"]))
	var go := (path["nx"][e] as Array).filter(func(c: Array) -> bool: return _usable(c[0]) and not _blind(c[0], c[1], 2))
	if path.has("plaza") and go.size() > 1:
		go = _onward(p, go)
	if go.is_empty():
		_turn(p)
		return
	var c2: Array = go[rng.randi_range(0, go.size() - 1)]
	# Endet der Weg am Bordstein, wollen viele hinüber: Sie gehen den Quergehweg bis zum nächsten Überweg entlang
	if p.want > 0.0 or (path["cut"][e] and rng.randf() < 0.6):
		var near := []
		for c: Array in go:
			var to := _seek(c[0], c[1])
			if not to.is_empty() and (near.is_empty() or to[0] < near[0]) and (p.want <= 0.0 or to[0] < p.want):
				near = to
				c2 = [c[0], c[1], to[1]]
		if not near.is_empty() and p.want <= 0.0:
			p.want = float(near[0]) + 10.0
	_switch_path(p, c2[0], float(c2[1]), int(c2[2]))


## Wer einen Platz überquert, geht an den Knoten ungefähr geradeaus weiter und schlägt keine Haken
func _onward(p: Ped, go: Array) -> Array:
	_sample(p.path, p.s)
	var d := _st * float(p.dir)
	go = go.filter(func(c: Array) -> bool: return _open(c[0]))
	for least: float in [0.55, 0.0]:
		var res := go.filter(func(c: Array) -> bool:
			if absi(int(c[2])) != 1:
				return true
			_sample(c[0], c[1])
			return (_st * float(c[2])).dot(d) > least)
		if not res.is_empty():
			return res
	return go


## Steht auf dem Weg über den Platz etwas, das nur als Modell da ist (Denkmalsockel, Brunnenrand, Bude)? Einmal je Weg mit einem
## Strahl in Hüfthöhe geprüft, sobald ihn jemand betreten will. Vorher sind die Körper der Kachel womöglich noch nicht da.
func _open(path: Dictionary) -> bool:
	if not path.has("plaza"):
		return true
	if not path.has("open"):
		var pts: Array = path["pts"]
		var a: Vector2 = pts[0]
		var b: Vector2 = pts[pts.size() - 1]
		var side := (b - a).normalized().orthogonal() * 0.5
		var free := true
		for sg: float in [-1.0, 1.0]:
			var from := a + side * sg
			var to := b + side * sg
			var q := PhysicsRayQueryParameters3D.create(Vector3(from.x, world.height_at(from.x, from.y) + 0.9, from.y),
					Vector3(to.x, world.height_at(to.x, to.y) + 0.9, to.y), 1)
			free = free and get_world_3d().direct_space_state.intersect_ray(q).is_empty()
		path["open"] = free
		if not free:
			path["bad"] = 2
	return path["open"]


func _step(p: Ped, dt: float) -> void:
	match p.state:
		STAND:
			p.v = move_toward(p.v, 0.0, 4.0 * dt)
			p.t -= dt
			if p.t <= 0.0:
				_leave_stand(p)
		DODGE:
			var dv := p.dodge_to - p.off
			var l := dv.length()
			if l > 0.05:
				p.v = 3.3
				var stp := minf(p.v * dt, l)
				p.off += dv / l * stp
				if p.path.is_empty():
					p.pos += dv / l * stp
				p.hv = dv / l
			else:
				p.v = 0.0
				p.stand_anim = "Look"
				p.t += dt
				if p.t > 1.3:
					p.stand_anim = "Idle"
					if p.path.is_empty():
						p.state = STAND
						p.t = rng.randf_range(5.0, 20.0)
					else:
						p.state = WALK
		_ when p.arc > 0.0:
			_step_arc(p, dt)
		_:
			var vt := p.v0 * p.slow
			if p.wait:
				vt = 0.0
			elif p.on_road:
				vt = p.v0 * 1.15
			if p.v < 0.5 and not p.on_road and absf(angle_difference(p.yaw, atan2(-p.hv.x, -p.hv.y))) > 0.8:
				vt = minf(vt, 0.25)                     # erst in Gehrichtung drehen, dann losgehen
			if p.run_t > 0.0:
				p.run_t -= dt
				vt = maxf(vt, 3.0)
			p.v = move_toward(p.v, vt, (2.2 if vt > p.v else 3.5) * dt)
			var dv2 := p.off_t - p.off
			var l2 := dv2.length()
			var free_walk := _merging(p)
			if l2 > 0.04 and not free_walk and p.v > 0.2:
				p.off += dv2 / l2 * minf(0.6 * dt, l2)          # kleiner Versatz: im Weitergehen abbauen
			if free_walk:
				# freier Weg zum Zielpunkt (zurück auf den Gehweg, zum Schaufenster, auf den nächsten Weg)
				var stp2 := minf(p.v * dt, l2)
				p.off += dv2 / l2 * stp2
				p.hv = dv2 / l2
			elif not p.arrive.is_empty():
				p.off = p.off_t
				p.state = STAND
				p.face = float(p.arrive["yaw"])
				p.stand_anim = String(p.arrive["anim"])
				p.t = float(p.arrive["t"])
				p.arrive = {}
			elif not p.path.is_empty():
				p.s += float(p.dir) * p.v * dt
				if p.s < 0.0 or p.s > float(p.path["len"]):
					_path_end(p)
				if p.v > 0.2:
					p.lat = move_toward(p.lat, p.lat_t, 0.75 * dt)
	if not p.path.is_empty():
		_sample(p.path, p.s)
		var d := _st * float(p.dir)
		var right := Vector2(-d.y, d.x)
		# An einer Ecke dreht sich die Seite schlagartig. Der Unterschied geht in den Versatz und wird im Gehen abgebaut
		if p.rt != Vector2.ZERO:
			p.off += (p.rt - right) * p.lat
		p.rt = right
		p.pos = _sp + right * p.lat + p.off
		if p.state == WALK and p.arc <= 0.0 and not _merging(p):
			var dl := p.lat_t - p.lat
			var ov := p.off_t - p.off
			var side_v := right * clampf(dl, -0.75, 0.75)
			if ov.length_squared() > 0.0016:
				side_v += ov.normalized() * 0.6
			p.hv = (d * maxf(p.v, 0.3) + side_v * (1.0 if p.v > 0.2 else 0.0)).normalized()


## Nach dem Stehen: zurück auf den Weg bzw. (frisch Gesetzte) zum nächsten Gehweg gehen
func _leave_stand(p: Ped) -> void:
	if p.back and not p.path.is_empty():
		_start_arc(p)
		return
	p.back = false
	if p.path.is_empty():
		var hit := world.nearest(p.pos.x, p.pos.y, 30.0)
		var best := []
		if not hit.is_empty():
			for list: Array in (_rid.get(Tile.key_at(float(hit["px"]), float(hit["pz"])), {}) as Dictionary).get(int(hit["road"]["id"]), []):
				var to := _nearest_of(list, p.pos, 20.0)
				if not to.is_empty() and (best.is_empty() or (to[2] as Vector2).distance_to(p.pos) < (best[2] as Vector2).distance_to(p.pos)):
					best = to
		if best.is_empty():
			best = _nearest_plaza(p.pos, 25.0)
		if best.is_empty() or best[0]["dead"]:
			p.t = rng.randf_range(15.0, 40.0)
			return
		p.hv = Vector2(-sin(p.yaw), -cos(p.yaw))
		_switch_path(p, best[0], float(best[1]), 1 if rng.randf() < 0.5 else -1)
		p.off = p.pos - (_sp_for(p))
	p.state = WALK
	p.off_t = Vector2.ZERO
	p.face = NAN
	p.stand_anim = "Idle"
	p.hot_kind = -1


## Nächster Weg über einen Platz: [Weg, s, Punkt] oder leer
func _nearest_plaza(q: Vector2, r: float) -> Array:
	var list := []
	for cx in range(floori((q.x - 50.0) / CELL), floori((q.x + 50.0) / CELL) + 1):
		for cz in range(floori((q.y - 50.0) / CELL), floori((q.y + 50.0) / CELL) + 1):
			for path: Dictionary in cells.get(Vector2i(cx, cz), []):
				if path.has("plaza") and _usable(path) and _open(path):
					list.append(path)
	return _nearest_of(list, q, r)


func _sp_for(p: Ped) -> Vector2:
	_sample(p.path, p.s)
	var d := _st * float(p.dir)
	return _sp + Vector2(-d.y, d.x) * p.lat


## Begleitung: geht rechts neben der führenden Person her
func _follow(p: Ped, dt: float) -> void:
	var L := p.lead
	if L.dead:
		p.lead = null
		return
	var right := Vector2(-L.hv.y, L.hv.x)
	var talk := L.state == STAND and L.stand_anim == "Talk"
	var tgt := L.pos + right * (PAIR_GAP + (0.35 if talk else 0.0))
	var d := tgt - p.pos
	var l := d.length()
	if l > 3.0:
		p.pos = tgt
	elif l > 0.01:
		p.pos += d * minf(1.0, (1.0 - exp(-7.0 * dt)))
	p.v = move_toward(p.v, L.v, 3.0 * dt)
	p.hv = L.hv
	p.state = L.state
	p.on_road = L.on_road
	p.path = L.path
	p.face = L.face
	if talk:
		p.face = atan2(right.x, right.y)              # im Gespräch der führenden Person zugewandt
	if L.state == STAND or L.wait:
		p.stand_anim = L.stand_anim if L.stand_anim != "Phone" else "Idle"
	if L.state == DODGE:
		p.stand_anim = "Look"
	p.think_t -= dt
	if p.think_t <= 0.0:
		p.think_t = 0.5
		var sh := p.d2 < 3600.0
		if sh != p.shadow and p.mesh != null:
			_set_shadow(p, sh)


func _apply(p: Ped, dt: float) -> void:
	var want := p.yaw
	if p.v > 0.12:
		want = atan2(-p.hv.x, -p.hv.y)
	elif not is_nan(p.face):
		want = p.face
	elif p.wait:
		want = atan2(-p.hv.x, -p.hv.y)
	var moved := p.v > 0.01 or absf(angle_difference(p.yaw, want)) > 0.01 or p.state == DODGE or p.lead != null
	if moved:
		# Ein Mensch dreht sich mit gut 200 Grad je Sekunde, beim Ausweichen doppelt so schnell
		var most := (8.0 if p.state == DODGE or p.run_t > 0.0 else 3.8) * dt
		p.yaw += clampf(angle_difference(p.yaw, want) * (1.0 - exp(-(7.0 if p.v > 0.12 else 4.0) * dt)), -most, most)
		var y := Carola.steg(p.path, p.s, world.height_at(p.pos.x, p.pos.y))    # carola: Gehwege und Treppen der Königin-Carola-Brücke
		p.node.transform = Transform3D(Basis(Vector3.UP, p.yaw).scaled(Vector3(p.hs, p.hs, p.hs)), Vector3(p.pos.x, y, p.pos.y))
	if p.anim == null:
		return
	var nm := _haltung(p)
	var sp := 1.0
	if p.v > 0.12:
		if p.v > 2.3:
			nm = "Run"
			sp = p.v / p.run_v
		else:
			nm = "Walk"
			sp = p.v / p.walk_v
	if nm != p.cur:
		if p.anim.has_animation(nm):
			p.anim.play(nm, 0.25)
		p.cur = nm
	if absf(sp - p.cur_sp) > 0.02:
		p.cur_sp = sp
		p.anim.speed_scale = sp
	# Außerhalb des Blickfelds reichen sechs Haltungen je Sekunde (für den Schatten): Das Skelett ist das Teuerste an einer Figur
	p.anim_acc += dt
	if p.anim_acc < 0.16 and _unseen(p):
		return
	p.anim.advance(p.anim_acc)
	p.anim_acc = 0.0


var _cam_p := Vector3.ZERO
var _cam_f := Vector3.FORWARD
var _cam_c := -1.0             # Kosinus des halben Blickwinkels über Eck, -1 = alles gilt als sichtbar


func _look() -> void:
	var c := get_viewport().get_camera_3d()
	if c == null:
		_cam_c = -1.0
		return
	var s := get_viewport().get_visible_rect().size
	var a := s.x / maxf(s.y, 1.0)
	_cam_p = c.global_position
	_cam_f = -c.global_transform.basis.z
	_cam_c = cos(minf(atan(tan(deg_to_rad(c.fov) * 0.5) * sqrt(1.0 + a * a)) + 0.12, PI * 0.9))


func _unseen(p: Ped) -> bool:
	## Spitze des Blickkegels 3 m hinter der Kamera: Wer dicht daneben steht, zählt noch als sichtbar
	var v := p.node.position + Vector3(0.0, 0.9, 0.0) - _cam_p + _cam_f * 3.0
	return v.dot(_cam_f) < v.length() * _cam_c


# --- Entstehen und Vergehen ----------------------------------------------------------------------
func _pick_kind(alone: bool) -> String:
	var hours := 15.0
	var em = _main.get("env_mgr") if _main else null
	if em != null:
		hours = float(em.hours)
	var dayt := hours >= 7.0 and hours < 20.0
	var r := rng.randf()
	var kid := (0.04 if alone else 0.10) if dayt else 0.0
	var old := 0.20 if dayt else 0.06
	if r < kid and by_kind.has("k"):
		return "k"
	if r < kid + old and by_kind.has("a"):
		return "a"
	return "f" if (rng.randf() < 0.5 and by_kind.has("f")) or not by_kind.has("m") else "m"


func _make(kind: String, only := -1) -> Ped:
	var p := Ped.new()
	p.kind = kind
	p.fo = rng.randi() % 4
	p.think_t = rng.randf() * 0.25
	if not _has_models:
		var mi := MeshInstance3D.new()
		var cm := CapsuleMesh.new()
		cm.radius = 0.25
		cm.height = 1.75
		mi.mesh = cm
		mi.position.y = 0.88
		p.node = Node3D.new()
		p.node.add_child(mi)
		CarModel.gi_receive(p.node)
		add_child(p.node)
	else:
		var list: Array = by_kind.get(kind, [])
		if list.is_empty():
			list = range(models.size())
		if only >= 0:
			list = [only]
		p.mi = list[rng.randi() % list.size()]
		var m: Dictionary = models[p.mi]
		var pool: Array = _pool.get(p.mi, [])
		if not pool.is_empty():
			p.node = pool.pop_back()
			p.node.visible = true
		else:
			p.node = (m["scene"] as PackedScene).instantiate() as Node3D
			CarModel.gi_receive(p.node)
			add_child(p.node)
		p.anim = p.node.find_child("AnimationPlayer", true, false) as AnimationPlayer
		if p.anim:
			p.anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		_adopt(p)
		p.hs = rng.randf_range(0.955, 1.045)
		p.walk_v = float(m["walk"]) * p.hs / float(m["walk_T"])
		p.run_v = float(m["run"]) * p.hs / float(m["run_T"])
		_dress(p)
		_set_shadow(p, true)
	# Gehgeschwindigkeit: Erwachsene um 1,34 m/s, Kinder und Ältere langsamer, etwa jeder Achte eilig
	match kind:
		"k":
			p.v0 = clampf(rng.randfn(1.10, 0.15), 0.8, 1.45)
		"a":
			p.v0 = clampf(rng.randfn(0.92, 0.12), 0.65, 1.15)
		_:
			p.v0 = clampf(rng.randfn(1.34, 0.17), 0.95, 1.75)
			if rng.randf() < 0.12:
				p.hurry = true
				p.v0 = rng.randf_range(1.7, 2.05)
	p.lat0 = rng.randf_range(-0.1, 0.65)
	p.lat = p.lat0
	p.lat_t = p.lat0
	p.shop_t = rng.randf_range(3.0, 30.0)
	p.phone_t = rng.randf_range(30.0, 400.0)
	peds.append(p)
	return p


func _lin(c: Color) -> Vector3:
	var l := c.srgb_to_linear()
	return Vector3(l.r, l.g, l.b)


func _pick(pal: Array) -> Color:
	return pal[rng.randi() % pal.size()]


## Haut, Haar und Kleidung auswürfeln (Instanz-Uniforms: ein gemeinsames Material für alle Figuren)
func _dress(p: Ped) -> void:
	if p.mesh == null:
		return
	var name: String = MODELS[p.mi][0] if p.mi < MODELS.size() else ""
	var top := _pick(TOP_VIV) if rng.randf() < 0.17 else _pick(TOP)
	var bottom := _pick(BOTTOM)
	if name in ["ped_frau2", "ped_kind2", "ped_seniorin"]:
		bottom = _pick(SKIRT)
	if name == "ped_frau4" and rng.randf() < 0.6:
		top = [Color(0.48, 0.20, 0.21), Color(0.20, 0.28, 0.40), Color(0.70, 0.64, 0.50), Color(0.27, 0.37, 0.32), Color(0.10, 0.10, 0.12),
				Color(0.62, 0.45, 0.39)][rng.randi() % 6]
	if p.kind == "k" and rng.randf() < 0.5:
		top = [Color(0.58, 0.20, 0.18), Color(0.19, 0.34, 0.54), Color(0.70, 0.57, 0.24), Color(0.25, 0.42, 0.30), Color(0.62, 0.38, 0.46),
				Color(0.40, 0.55, 0.62)][rng.randi() % 6]
	var hair := _pick(HAIR_OLD) if p.kind == "a" else _pick(HAIR)
	if p.kind == "m" and rng.randf() < 0.12:
		hair = _pick(HAIR_OLD)
	var top2 := _pick(TIGHTS) if name in ["ped_frau2", "ped_seniorin"] else _pick(TOP2)
	var acc := _pick(ACC)
	if (acc.r - top.r) * (acc.r - top.r) + (acc.g - top.g) * (acc.g - top.g) + (acc.b - top.b) * (acc.b - top.b) < 0.006:
		acc = _pick(ACC)
	var md: Dictionary = models[p.mi]
	var look := {"c_skin": _lin(_pick(SKIN)), "c_hair": _lin(hair), "c_top": _lin(top), "c_bottom": _lin(bottom), "c_shoes": _lin(_pick(SHOES)),
			"c_acc": _lin(acc), "c_top2": _lin(top2), "c_look": Vector4(float(md.get("height", 1.75)), rng.randf(), float(md.get("cut", 1.0)),
			float({"f": 0, "m": 1, "k": 2, "a": 3}[p.kind]))}
	for q in p.stages:
		for k: String in look:
			q.set_instance_shader_parameter(k, look[k])


func _haltung(p: Ped) -> String:
	return "Idle" if p.stand_anim == String(models[p.mi]["ohne"]) else p.stand_anim


func _place(p: Ped) -> void:
	p.node.transform = Transform3D(Basis(Vector3.UP, p.yaw).scaled(Vector3(p.hs, p.hs, p.hs)),
			Vector3(p.pos.x, world.height_at(p.pos.x, p.pos.y), p.pos.y))
	p.cur = ""
	p.cur_sp = -1.0
	if p.anim:
		var nm := "Walk" if p.state == WALK else _haltung(p)
		if p.anim.has_animation(nm):
			p.anim.play(nm)
			p.anim.seek(rng.randf() * p.anim.get_animation(nm).length, true)
			p.cur = nm


func _try_spawn() -> void:
	if not hots.is_empty() and rng.randf() < 0.2 and _try_spawn_standing():
		return
	if cells.is_empty():
		return
	for attempt in 10:
		var ang := rng.randf() * TAU
		var rad := lerpf(15.0, 125.0, pow(rng.randf(), 1.3))       # zur Mitte hin etwas dichter
		var q := Vector2(focus.x + cos(ang) * rad, focus.z + sin(ang) * rad)
		var arr: Array = cells.get(Vector2i(floori(q.x / CELL), floori(q.y / CELL)), [])
		if arr.is_empty():
			continue
		var path: Dictionary = arr[rng.randi_range(0, arr.size() - 1)]
		if int(path["bad"]) >= 2 or _loading.has(path["tile"]) or not _open(path):
			continue
		var s := rng.randf_range(0.0, float(path["len"]))
		_sample(path, s)
		var pos2 := _sp
		var d2 := Vector2(pos2.x - focus.x, pos2.y - focus.z).length_squared()
		if d2 < 196.0 or d2 > 150.0 * 150.0:
			continue
		if _warm <= 0.0 and _in_view(pos2, 55.0):
			continue                                        # nicht vor den Augen des Spielers erscheinen
		if not _road_hit(pos2).is_empty():
			# Errechnete Gehwege queren Einmündungen zu Recht. Nur kartierte Fußwege können ganz auf einer Fahrbahn liegen
			if int(path["side"]) == 0:
				path["bad"] = int(path["bad"]) + 1
			continue
		var alone := rng.randf() > 0.22
		var kind := _pick_kind(alone)
		if kind == "k" and rng.randf() < 0.75:
			alone = false
		var lead_kind := kind
		if not alone and kind == "k":
			lead_kind = "f" if rng.randf() < 0.6 else "m"   # Kinder meist in Begleitung
		var blind := [_blind(path, s, -1), _blind(path, s, 1)]
		if blind[0] and blind[1]:
			if (path["xings"] as Array).is_empty():
				path["bad"] = 2                             # Insel ohne Anschluss: Dort liefe man nur hin und her
			continue
		var p := _make(lead_kind)
		p.path = path
		p.s = s
		p.dir = 1 if blind[0] or (not blind[1] and rng.randf() < 0.5) else -1
		p.state = WALK
		p.v = p.v0
		_sample(path, s)
		var d := _st * float(p.dir)
		p.hv = d
		p.yaw = atan2(-d.x, -d.y)
		if not alone and peds.size() < MAX_PEDS:
			p.lat0 = rng.randf_range(-0.3, 0.1)
			p.lat = p.lat0
			p.lat_t = p.lat0
			p.hurry = false
			var m := _make(kind if kind == "k" else _pick_kind(false))
			m.lead = p
			p.mate = m
			p.v0 = minf(minf(p.v0, m.v0 * 1.08), 1.45)
			p.v = p.v0
			m.v = p.v0
			m.state = WALK
			m.yaw = p.yaw
			m.pos = pos2 + Vector2(-d.y, d.x) * (p.lat + PAIR_GAP)
			_place(m)
		p.pos = pos2 + Vector2(-d.y, d.x) * p.lat
		_place(p)
		return


func _try_spawn_standing() -> bool:
	## Stehende Menschen an Läden, Cafés, Haltestellen (einzeln oder in kleinen Gruppen)
	for attempt in 8:
		var ang := rng.randf() * TAU
		var rad := rng.randf_range(12.0, 115.0)
		var q := Vector2(focus.x + cos(ang) * rad, focus.z + sin(ang) * rad)
		var arr: Array = hots.get(Vector2i(floori(q.x / CELL), floori(q.y / CELL)), [])
		if arr.is_empty():
			continue
		var h: Dictionary = arr[rng.randi_range(0, arr.size() - 1)]
		if h["k"] != 1:
			var h2: Dictionary = arr[rng.randi_range(0, arr.size() - 1)]
			if h2["k"] == 1:
				h = h2                                      # an Haltestellen stehen mehr Leute als vor Läden
		var base: Vector2 = h["p"]
		var bd := Vector2(base.x - focus.x, base.y - focus.z).length_squared()
		if bd < 100.0 or bd > 150.0 * 150.0 or float(h.get("until", 0.0)) > _now:
			continue
		if _warm <= 0.0 and _in_view(base, 55.0):
			continue
		if not _road_hit(base).is_empty():
			continue
		# schon besetzt?
		var taken := false
		for q0 in _pgrid.get(Vector2i(floori(base.x / PCELL), floori(base.y / PCELL)), []):
			if ((q0 as Ped).pos).distance_squared_to(base) < 2.5:
				taken = true
				break
		if taken:
			continue
		var k: int = h["k"]
		var n := 1
		if rng.randf() < (0.6 if k == 1 else 0.4):
			n = 2 + rng.randi() % (3 if k == 3 else 2)
		var yaw0: float = h["yaw"]
		var turn := rng.randf() * TAU
		var stay := rng.randf_range(40.0, 150.0) if k == 1 else rng.randf_range(12.0, 60.0)
		h["until"] = _now + stay
		var group := []
		for i in n:
			if peds.size() >= MAX_PEDS:
				break
			# Wer miteinander redet, steht im Kreis, zu zweit gut einen Meter auseinander
			var spot := base
			if n > 1:
				spot += Vector2.from_angle(turn + TAU * float(i) / float(n) + rng.randf_range(-0.2, 0.2)) * (0.36 + 0.1 * float(n))
			if k == 1:
				spot = base + Vector2(cos(yaw0), -sin(yaw0)) * (float(i) * 0.9 - 0.4 * float(n - 1)) + Vector2(rng.randf_range(-0.2, 0.2), rng.randf_range(-0.2, 0.2))
			# nicht in Bank, Mülleimer, Mast oder Baum stellen: ein Stück weiterrücken, sonst weglassen
			var tries := 0
			while _obst_hit(spot, 0.3) and tries < 5:
				tries += 1
				spot += Vector2(cos(float(tries) * 2.4 + yaw0), sin(float(tries) * 2.4 + yaw0)) * 0.55
			if tries >= 5 or not _road_hit(spot).is_empty() or group.any(func(m: Ped) -> bool: return m.pos.distance_squared_to(spot) < 0.36):
				continue
			var p := _make(_pick_kind(n == 1))
			p.pos = spot
			p.yaw = yaw0
			p.state = STAND
			p.hot_kind = k
			p.t = stay + rng.randf_range(0.0, 2.5) * float(i)
			var r := rng.randf()
			p.stand_anim = "Phone" if r < (0.4 if k == 1 else 0.25) and p.kind != "k" else ("Look" if r > 0.9 else "Idle")
			if k == 1:
				p.yaw = yaw0 + rng.randf_range(-0.5, 0.5)
			group.append(p)
		# Erst wenn alle stehen, ist klar, wo die anderen sind: Hindernisse können jemanden verschoben oder verhindert haben
		var mid := Vector2.ZERO
		for p: Ped in group:
			mid += p.pos / group.size()
		for p: Ped in group:
			if group.size() > 1 and k != 1:
				p.yaw = atan2(p.pos.x - mid.x, p.pos.y - mid.y) + rng.randf_range(-0.25, 0.25)      # einander zugewandt
				p.stand_anim = "Talk" if rng.randf() < 0.7 else "Idle"
			p.face = p.yaw
			p.hv = Vector2(-sin(p.yaw), -cos(p.yaw))
			_place(p)
		return true
	return false


## Entwickler: alle Figuren nebeneinander vor die Kamera stellen
func _make_parade() -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var fw3 := -cam.global_transform.basis.z
	var fw := Vector2(fw3.x, fw3.z).normalized()
	var right := Vector2(-fw.y, fw.x)
	var c := Vector2(cam.global_position.x, cam.global_position.z) + fw * 6.5
	var anims := ["Idle", "Walk", "Talk", "Phone", "Look", "Walk", "Idle", "Run"]
	for i in models.size():
		var p := _make(String(models[i]["kind"]))
		if p.mi != i:
			# gewünschtes Modell erzwingen
			p.node.queue_free()
			p.mi = i
			p.node = (models[i]["scene"] as PackedScene).instantiate() as Node3D
			CarModel.gi_receive(p.node)
			add_child(p.node)
			p.anim = p.node.find_child("AnimationPlayer", true, false) as AnimationPlayer
			p.anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
			_adopt(p)
			_dress(p)
		p.hs = 1.0
		var row := i / 8
		p.pos = c + right * ((i % 8) - 3.5) * 0.95 + fw * (row * 2.2)
		p.yaw = atan2(fw.x, fw.y) + (0.5 if i % 3 == 1 else (-0.4 if i % 3 == 2 else 0.0))
		p.face = p.yaw
		p.state = STAND
		p.t = 1e9
		p.stand_anim = anims[i % anims.size()]
		p.hv = Vector2(-sin(p.yaw), -cos(p.yaw))
		_place(p)


func _free_ped(i: int) -> void:
	var p: Ped = peds[i]
	p.dead = true
	if p.mate != null:
		# Begleitung geht allein weiter
		var m := p.mate
		m.lead = null
		m.path = p.path
		m.s = p.s
		m.dir = p.dir
		m.lat = clampf(p.lat + PAIR_GAP, -1.0, 1.0)
		m.lat_t = m.lat
		m.lat0 = m.lat
		m.off = Vector2.ZERO
		m.off_t = Vector2.ZERO
		if m.path.is_empty():
			m.state = STAND
			m.t = 10.0
		p.mate = null
	if p.lead != null:
		p.lead.mate = null
		p.lead = null
	if _has_models and p.anim != null:
		p.node.visible = false
		if not _pool.has(p.mi):
			_pool[p.mi] = []
		if (_pool[p.mi] as Array).size() < 12:
			(_pool[p.mi] as Array).append(p.node)
		else:
			p.node.queue_free()
	else:
		p.node.queue_free()
	peds.remove_at(i)
