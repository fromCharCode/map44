class_name Boats
extends Node3D
## Weiße Flotte im Betrieb: elf Schiffe mit festen Liegeplätzen am Terrassenufer, Fahrplan Sommer 2026, Ab- und Anlegen,
## Wenden, Begegnen und Brückendurchfahrten mit umgelegtem Schornstein.
## Jede Lage ist eine reine Funktion der Uhrzeit: Ein Schiff muss nicht mitlaufen, solange niemand hinsieht, und liegt
## nach einem Zeitsprung sofort richtig. Gerechnet wird in Flusskoordinaten s (m flussaufwärts), n (m quer, positiv zum linken
## Ufer) und dem Winkel zur Achse (0 = Bug stromauf). Kurslinien und Liegeplätze: tools/flotte/fahrrinne.py

const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")
const RINNE := "res://assets/models/schiffe/fahrrinne.json"
const SHOW_R := 3000.0           # bis hier wird ein Schiff geladen und gezeigt
const LIGHT_R := 140.0           # bis hier brennen je Schiff bis zu drei Salonleuchten als echte Lichter, darüber genügen die Leuchtflächen
const STROM := 0.9               # Fließgeschwindigkeit der Elbe (m/s), für Räder und Kielwasser
const EINSTIEG := 1800.0         # so lange vor der ersten Fahrt sind Licht und Fahrgäste an Bord (s)
const AUF := 1
const AB := -1

## Heimatliegeplätze nach Fotos 2016 bis 2026, wo es welche gibt (1, 3, 4, 20), sonst nach Länge verteilt. Die Dresden lag 2023 an
## Brücke 1 und 2026 an Brücke 5. Hier liegt sie an 1, denn neben ihr an 5 bliebe Brücke 6 leer und ein Schiff ohne Platz.
const HEIMAT := {"dresden": "1", "cosel": "3", "august": "4", "diesbar": "5", "wehlen": "6", "rathen": "7", "leipzig": "9", "meissen": "12",
	"pillnitz": "14", "pirna": "17", "krippen": "20"}

## Steht die Königin-Carola-Brücke, liegt Brücke 7 genau unter ihrem Seitenbogen: Der Steg entfällt (landings.gd), die Kurort Rathen
## liegt dann in Loschwitz, wo 2026 keine Linie hält. Fahrwasser ist die Mittelöffnung, Höhe an der Kurslinie der Talfahrer gerechnet
## (Bogenscheitel 11,2 m über dem Wasserspiegel). Pfeiler: Abstand zur Strommitte, halbe Länge und halbe Breite mit Vorköpfen.
const CAROLA := "res://assets/bruecken/carola.json"
const CAROLA_BR := {"name": "Königin-Carola-Brücke", "s": 21535.0, "hoehe": 9.9}
const CAROLA_ORT := {"mitte": Vector2(1183.93, -439.30), "laengs": Vector2(0.2113, 0.9774), "pfeiler": [-89.9, -30.75, 30.75, 89.9], "halb": Vector2(2.0, 9.5)}

## Fahrten nach dem Sommerfahrplan 2026: [Halt, Ankunft, Abfahrt]. "ost" und "west" liegen hinter dem Kartenrand.
## Welches Schiff welche Linie fährt, wechselt in Wirklichkeit täglich; die Zuordnung hier ist gesetzt.
const L61 := [["", "", "0:00"], ["blasewitz", "0:48", "0:50"], ["pillnitz", "1:49", "2:10"], ["blasewitz", "2:41", "2:43"], ["", "3:15", ""]]
const L72 := [["", "", "0:00"], ["blasewitz", "0:48", "0:54"], ["", "1:29", ""]]
const L12 := [["", "", "9:30"], ["blasewitz", "10:07", "10:10"], ["pillnitz2", "10:57", "11:00"], ["ost", "11:30", "17:50"], ["pillnitz2", "18:07", "18:10"], ["blasewitz", "18:41", "18:44"], ["", "19:15", ""]]
const L21 := [["", "", "9:45"], ["radebeul", "10:42", "10:45"], ["west", "11:03", "16:12"], ["radebeul", "16:37", "16:40"], ["", "18:15", ""]]
const PLAN := {
	"dresden": [["10:00", L61], ["14:00", L61]],
	"leipzig": [["12:00", L61]],
	"cosel": [["11:00", L72]],
	"pirna": [["13:10", L72], ["15:10", L72]],     # laut Fahrplan zur vollen Stunde; wartet die Einfahrt des Gegenkommers ab
	"august": [["16:00", L72]],
	"krippen": [["19:00", L61]],
	"pillnitz": [["0:00", L12]],
	"meissen": [["0:00", L21]],
}

var plane := [0.0, 0.0, -8.4]
var boats: Array = []            # je Schiff: key, d (Maße), zuege (Abschnitte), heim (Lage), node, res
var focus := Vector3.ZERO
var enabled := true
var env: EnvManager              # für die Beleuchtung; sonst aus dem Elternknoten
var bruecken: Array = []
var karte := Vector2(0.0, 1e9)   # Bereich von s, in dem es Wasserflächen gibt

var _achse := PackedVector2Array()
var _kurs := {AUF: PackedFloat32Array(), AB: PackedFloat32Array()}
var _s0 := 0.0
var _ds := 20.0
var _liege := {}
var _takt := 0.0
var heimat := HEIMAT.duplicate()        # für Vergleichsbilder änderbar, vor setup()
var carola := FileAccess.file_exists(CAROLA)      # ebenso, für den Fahrplantest
static var _wake_mesh: Mesh
static var _wake_mat: ShaderMaterial


func setup(count: int) -> void:
	## count: 0 = keine Schiffe, ab 6 (Vorgabe) die ganze Flotte, dazwischen die ersten der Liste
	if count <= 0:
		return
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(DataPaths.file("elbe.json")))
	var r: Variant = JSON.parse_string(FileAccess.get_file_as_string(RINNE))
	if not (d is Dictionary and r is Dictionary):
		return
	plane = d["plane"]
	_s0 = r["s0"]
	_ds = r["ds"]
	for p: Array in r["achse"]:
		_achse.append(Vector2(p[0], p[1]))
	_kurs[AUF] = PackedFloat32Array(r["berg"])
	_kurs[AB] = PackedFloat32Array(r["tal"])
	bruecken = r["bruecken"]
	if carola:
		bruecken.append(CAROLA_BR)
		if heimat.get("rathen", "") == "7":
			heimat["rathen"] = "loschwitz"
	karte = Vector2(r["karte"][0], r["karte"][1])
	_liege = r["liegeplaetze"]
	for f: Dictionary in SteamerModel.FLEET:
		if count < 6 and boats.size() >= count:
			break
		var key: String = f["key"]
		var b := {"key": key, "d": SteamerModel.daten(key), "node": null, "res": "", "wheel": 0.0, "weg": 0.0, "zuege": []}
		if (b["d"] as Dictionary).is_empty() or not heimat.has(key):
			continue
		b["heim"] = _lage(b, heimat[key], AUF)
		for fahrt: Array in PLAN.get(key, []):
			_fahrt(b, _uhr(fahrt[0]), fahrt[1])
		boats.append(b)
	if OS.has_environment("DRESDEN_BOATS"):
		for b: Dictionary in boats:
			var q := punkt(b["heim"]["s"], b["heim"]["n"])
			print("SCHIFF %s, Brücke %s, bei (%.0f, %.0f), %d Abschnitte" % [b["d"]["name"], heimat[b["key"]], q.x, q.y, (b["zuege"] as Array).size()])


static func _uhr(t: String) -> float:
	var p := t.split(":")
	return float(p[0]) * 3600.0 + float(p[1]) * 60.0


# --- Flusskoordinaten ------------------------------------------------------------------------------------

func _reihe(a: PackedFloat32Array, s: float) -> float:
	var f := clampf((s - _s0) / _ds, 1.0, a.size() - 2.001)
	var i := int(f)
	return cubic_interpolate(a[i], a[i + 1], a[i - 1], a[mini(i + 2, a.size() - 1)], f - i)


func _mitte(s: float) -> Vector2:
	var f := clampf((s - _s0) / _ds, 1.0, _achse.size() - 2.001)
	var i := int(f)
	return _achse[i].cubic_interpolate(_achse[i + 1], _achse[i - 1], _achse[mini(i + 2, _achse.size() - 1)], f - i)


func _richtung(s: float) -> Vector2:
	return (_mitte(s + 12.0) - _mitte(s - 12.0)).normalized()


func punkt(s: float, n: float) -> Vector2:
	var t := _richtung(s)
	return _mitte(s) + Vector2(-t.y, t.x) * n


func point_at(s: float) -> Vector2:
	## Punkt der Kurslinie stromauf fahrender Schiffe (Abfragen von außen)
	return punkt(s, _reihe(_kurs[AUF], s))


func water_y(x: float, z: float) -> float:
	return plane[0] * x + plane[1] * z + plane[2]


# --- Fahrplan in Bewegungsabschnitte übersetzen ----------------------------------------------------------

func _lage(b: Dictionary, halt: String, dir: int) -> Dictionary:
	## Lage am Anleger, nach den Fotos vom Terrassenufer: Der Ponton liegt unmittelbar vor dem Radkasten am schmalen Vorschiff, der
	## Radkasten ragt dahinter zum Ufer hin. Bei den Salonschiffen steht der Eingangsbogen vor der Auflage des Landgangs.
	if halt == "ost" or halt == "west":
		var s := karte.y + 900.0 if halt == "ost" else karte.x - 900.0
		return {"s": s, "n": _reihe(_kurs[dir], s), "dir": dir, "offen": true, "ufer": 1, "wende": 0.0}
	var l: Dictionary = _liege[halt]
	var d: Dictionary = b["d"]
	var ein: Array = d["einstieg"]
	var s := float(l["s"]) + (1.2 if halt.is_valid_int() and d["rad"] != null else 0.0)      # Mitte des Pontons, siehe fahrrinne.py
	return {"s": s - dir * (float(d["laenge"]) * 0.5 - float(ein[0])), "n": float(l["n"]) - float(l["ufer"]) * (2.85 + float(ein[1])),
		"dir": dir, "halt": halt, "offen": false, "ufer": int(l["ufer"]), "wende": float(l["wende"])}


func _fahrt(b: Dictionary, start: float, halte: Array) -> void:
	var von: Dictionary = b["heim"]
	var ab := 0.0
	for i in halte.size():
		var h: Array = halte[i]
		if i == 0:
			ab = start + _uhr(h[2])
			continue
		var heim: bool = h[0] == ""
		var ziel: Dictionary = b["heim"]
		if not heim:
			var grob: float = _liege[h[0]]["s"] if _liege.has(h[0]) else (1e9 if h[0] == "ost" else -1e9)
			ziel = _lage(b, h[0], AUF if grob > float(von["s"]) else AB)
		_strecke(b, von, ziel, ab, start + _uhr(h[1]))
		if heim:
			break
		ab = start + _uhr(h[2])
		(b["zuege"] as Array).append({"a": start + _uhr(h[1]), "b": ab, "lage": ziel})
		von = ziel


func _winkel(dir: int, ufer: int) -> float:
	## Winkel zur Achse; beim Wenden schwenkt der Bug immer über die Flussseite
	return 0.0 if dir == AUF else -PI * ufer


func _strecke(b: Dictionary, von: Dictionary, nach: Dictionary, t0: float, t1: float) -> void:
	## Ablegen, Fahrt mit gleichbleibender Geschwindigkeit, Anlegen. Schlüsselbilder: [t, s, n, Winkel, ds, dn, dWinkel]
	var dir := AUF if float(nach["s"]) > float(von["s"]) else AB
	var wende_ab: bool = int(von["dir"]) != dir and not von["offen"]
	var wende_an: bool = int(nach["dir"]) != dir and not nach["offen"]
	var ta := 0.0 if von["offen"] else (300.0 if wende_ab else 120.0)
	var tb := 0.0 if nach["offen"] else (320.0 if wende_an else 135.0)
	var sa := float(von["s"]) + (0.0 if von["offen"] else dir * (185.0 if wende_ab else 95.0))
	var sb := float(nach["s"]) - (0.0 if nach["offen"] else dir * (250.0 if wende_an else 150.0))
	var v := (sb - sa) / (t1 - tb - t0 - ta)
	var z: Array = b["zuege"]
	if not von["offen"]:
		var u: int = von["ufer"]
		var s := float(von["s"])
		var n := float(von["n"])
		var w := _winkel(von["dir"], u)
		var e := _kursbild(t0 + ta, sa, dir, v, u)
		var m := float(von["wende"])
		if wende_ab:
			var w2 := _winkel(dir, u)
			z.append(_manoever([[t0, s, n, w, 0.0, 0.0, 0.0], [t0 + 55.0, s, lerpf(n, m, 0.45), lerpf(w, w2, 0.03), 0.0, (m - n) / 105.0, 0.002 * signf(w2 - w)],
				[t0 + 105.0, s - dir * 4.0, m, lerpf(w, w2, 0.22), 0.05 * dir, 0.0, (w2 - w) / 130.0], [t0 + 200.0, s + dir * 34.0, m, lerpf(w, w2, 0.93), dir * 1.0, 0.0, (w2 - w) / 300.0], e]))
		else:
			z.append(_manoever([[t0, s, n, w, 0.0, 0.0, 0.0], [t0 + 50.0, s + dir * 7.0, lerpf(n, e[2], 0.42), w - u * dir * 0.05, dir * 0.6, (float(e[2]) - n) / 80.0, 0.0], e]))
	z.append({"a": t0 + ta, "b": t1 - tb, "dir": dir, "s": sa, "v": v})
	if not nach["offen"]:
		var u: int = nach["ufer"]
		var s := float(nach["s"])
		var n := float(nach["n"])
		var w := _winkel(nach["dir"], u)
		var e := _kursbild(t1 - tb, sb, dir, v, u)
		var m := float(nach["wende"])
		if wende_an:
			var w1 := _winkel(dir, u)
			# Liegt gleich unterhalb eine Brücke, dreht das Schiff ein Stück weiter oben und lässt sich dann zum Steg sacken
			var vor := 0.0
			for br: Dictionary in bruecken:
				if dir == AB and s - float(br["s"]) > 0.0 and s - float(br["s"]) < 70.0:
					vor = 28.0
			z.append(_manoever([e, [t1 - tb + 90.0, s - dir * (62.0 + vor), m, lerpf(w1, w, 0.08), dir * 1.1, 0.0, (w - w1) / 260.0], [t1 - 105.0, s - dir * (6.0 + vor), m, lerpf(w1, w, 0.93), dir * (0.12 + vor * 0.008), 0.0, (w - w1) / 330.0],
				[t1 - 50.0, s - dir * (1.0 + vor * 0.4), lerpf(n, m, 0.45), w, dir * vor * 0.011, (n - m) / 105.0, 0.0], [t1, s, n, w, 0.0, 0.0, 0.0]]))
		else:
			z.append(_manoever([e, [t1 - 50.0, s - dir * 7.0, lerpf(n, e[2], 0.40), w + u * dir * 0.045, dir * 0.45, (n - float(e[2])) / 85.0, 0.0], [t1, s, n, w, 0.0, 0.0, 0.0]]))


func _kursbild(t: float, s: float, dir: int, v: float, ufer: int) -> Array:
	var k: PackedFloat32Array = _kurs[dir]
	var st := (_reihe(k, s + 6.0) - _reihe(k, s - 6.0)) / 12.0
	return [t, s, _reihe(k, s), _winkel(dir, ufer) + atan(st), v, st * v, 0.0]


func _manoever(bilder: Array) -> Dictionary:
	return {"a": bilder[0][0], "b": bilder[bilder.size() - 1][0], "bilder": bilder}


func lage(b: Dictionary, t: float) -> Dictionary:
	## Lage zur Tagessekunde t: s, n, w (Winkel zur Achse), vs, vn, vw, fest (liegt am Anleger)
	var o := _aus(b["zuege"], t)
	return _daheim(b) if o.is_empty() else o


static func _daheim(b: Dictionary) -> Dictionary:
	var m: Dictionary = b["heim"]
	return {"s": m["s"], "n": m["n"], "w": 0.0, "vs": 0.0, "vn": 0.0, "vw": 0.0, "fest": true, "dienst": false, "halt": m["halt"]}


func _aus(zuege: Array, t: float) -> Dictionary:
	for z: Dictionary in zuege:
		if t < float(z["a"]) or t >= float(z["b"]):
			continue
		if z.has("lage"):
			var l: Dictionary = z["lage"]
			return {"s": l["s"], "n": l["n"], "w": _winkel(l["dir"], l["ufer"]), "vs": 0.0, "vn": 0.0, "vw": 0.0, "fest": true, "dienst": true, "halt": l.get("halt", "")}
		if z.has("bilder"):
			var k: Array = z["bilder"]
			var i := 0
			while i < k.size() - 2 and t >= float(k[i + 1][0]):
				i += 1
			var p: Array = k[i]
			var q: Array = k[i + 1]
			var h := float(q[0]) - float(p[0])
			var u := (t - float(p[0])) / h
			var o := {"fest": false, "dienst": true}
			for j in 3:
				var c := _hermite(p[1 + j], float(p[4 + j]) * h, q[1 + j], float(q[4 + j]) * h, u)
				o[["s", "n", "w"][j]] = c.x
				o[["vs", "vn", "vw"][j]] = c.y / h
			return o
		var s := float(z["s"]) + float(z["v"]) * (t - float(z["a"]))
		var e := _kursbild(t, s, z["dir"], z["v"], 1)
		return {"s": s, "n": e[2], "w": e[3], "vs": e[4], "vn": e[5], "vw": 0.0, "fest": false, "dienst": true}
	return {}


static func _hermite(a: float, da: float, b: float, db: float, u: float) -> Vector2:
	## (Wert, Ableitung nach u)
	var u2 := u * u
	var u3 := u2 * u
	return Vector2(a * (2.0 * u3 - 3.0 * u2 + 1.0) + da * (u3 - 2.0 * u2 + u) + b * (3.0 * u2 - 2.0 * u3) + db * (u3 - u2),
		(b - a) * 6.0 * (u - u2) + da * (3.0 * u2 - 4.0 * u + 1.0) + db * (3.0 * u2 - 2.0 * u))


func klapp(b: Dictionary, s: float) -> float:
	## 0 = Schornstein steht, 1 = umgelegt: nur vor Brücken, unter die er aufrecht nicht passt
	var k := 0.0
	for br: Dictionary in bruecken:
		var d: Dictionary = b["d"]
		if float(br["hoehe"]) < float(d["hoehe"]) + float(d.get("hub", 0.0)) + 0.5:
			var w := absf(s - float(br["s"]))
			# Wer gleich neben der Brücke liegt, legt ihn erst um, wenn das Schiff wirklich darunter fährt
			var neben := absf(float(b["heim"]["s"]) - float(br["s"])) < 115.0
			k = maxf(k, 1.0 - (smoothstep(22.0, 32.0, w) if neben else smoothstep(48.0, 115.0, w)))
	return k


# --- Schiff mit Spieler an Bord (dampfer.gd) und der Weg zurück in den Fahrplan --------------------------

var hindernis := {}              # Schiff des Spielers, solange er es steuert: {b, p, v (Weltebene), bug, lang, breit}


func tageszeit() -> float:
	return fposmod(Timetable.hours * 3600.0 + Timetable.clock_offset, 86400.0)


## Lage samt Wartezeit und Rückweg. Ohne beides genau die Lage nach Fahrplan
func stand(b: Dictionary, t: float) -> Dictionary:
	if b.has("rueck"):
		var r: Dictionary = b["rueck"]
		if t >= float(r["von"]) - 1.0:
			var l := _aus(r["zuege"], t)
			if not l.is_empty():
				l["dienst"] = true
				l["gaeste"] = r["gaeste"]
				return l
			var plan := lage(b, t)
			if not plan["fest"] or String(plan["halt"]) != String(b["heim"]["halt"]):
				return _daheim(b)                    # die laufende Fahrt fällt aus, bis das Schiff laut Plan wieder hier liegt
		b.erase("rueck")
	var o := lage(b, t - float(b.get("verzug", 0.0)))
	if o["fest"] and not o["dienst"] and naechste_abfahrt(b, t) - t < EINSTIEG:
		o["dienst"] = true
	return o


## Nächster Halt nach der Tagessekunde t: {halt, an, ende = das Schiff verlässt danach die Karte}. halt = Heimatbrücke am Fahrtende
func naechster_halt(b: Dictionary, t: float) -> Dictionary:
	var z: Array = b["rueck"]["zuege"] if b.has("rueck") else b["zuege"]
	var i := 0
	while i < z.size() and t >= float(z[i]["b"]):
		i += 1
	while i < z.size():
		if z[i].has("lage") and float(z[i]["a"]) > t:
			return {"halt": String((z[i]["lage"] as Dictionary).get("halt", "")), "an": z[i]["a"], "ende": bool((z[i]["lage"] as Dictionary).get("offen", false))}
		if i + 1 >= z.size() or float(z[i + 1]["a"]) - float(z[i]["b"]) > 1.0:
			return {"halt": String((b["heim"] as Dictionary)["halt"]), "an": z[i]["b"], "ende": false}
		i += 1
	return {}


## Nächste Abfahrt eines liegenden Schiffs, INF = heute keine mehr
func naechste_abfahrt(b: Dictionary, t: float) -> float:
	for z: Dictionary in b["zuege"]:
		if z.has("lage") and t >= float(z["a"]) and t < float(z["b"]):
			return z["b"]
		if float(z["a"]) > t:
			return z["a"]
	return INF


## Lage des Pontons: Ursprung auf dem Wasserspiegel, x längs, z zum Land
func ponton(halt: String) -> Transform3D:
	var l: Dictionary = _liege[halt]
	var tr := Vector2(l["ponton"][2], l["ponton"][3])
	return Transform3D(Landings._basis(Vector2(-tr.y, tr.x) * float(l["ufer"])), Vector3(l["ponton"][0], water_y(l["ponton"][0], l["ponton"][1]), l["ponton"][1]))


## Flusskoordinaten eines Punkts der Weltebene, ausgehend von einem nahen s
func fluss(p: Vector2, s: float) -> Vector2:
	for i in 4:
		s += (p - _mitte(s)).dot(_richtung(s))
	var t := _richtung(s)
	return Vector2(s, (p - _mitte(s)).dot(Vector2(-t.y, t.x)))


## Wer dem Schiff des Spielers zu nahe käme, wartet und holt die Zeit danach wieder auf. Alle anderen bleiben im Plan
func _ausweichen(b: Dictionary, l: Dictionary, t: float, delta: float) -> void:
	if b.has("eigen") or b.has("rueck") or b["node"] == null:
		return
	var v := float(b.get("verzug", 0.0))
	var takt := float(b.get("takt", 1.0))
	if l["fest"]:
		# am Anleger verstreicht die Wartezeit von selbst, solange der Plan dort noch dieselbe Lage kennt
		if v > 0.0:
			var n := maxf(v - delta * 30.0, 0.0)
			var m := lage(b, t - n)
			v = n if m["fest"] and m["halt"] == l["halt"] else v
		takt = 1.0
	if not hindernis.is_empty():
		var frei := 1.0
		for tau: float in [0.0, 9.0, 18.0, 28.0, 40.0]:
			var q := lage(b, t - v + tau)
			if q["fest"] and l["fest"]:
				continue
			if _beruehrt(b, q, tau):
				frei = 0.0 if tau < 30.0 else 0.4
				break
		takt = move_toward(takt, frei if frei < 1.0 else 1.0 + clampf(v * 0.04, 0.0, 0.25), delta * 0.07)
	else:
		takt = move_toward(takt, 1.0 + clampf(v * 0.04, 0.0, 0.25), delta * 0.07)
	v = maxf(v + (1.0 - takt) * delta, 0.0)
	if v <= 0.01 and absf(takt - 1.0) < 0.02:
		b.erase("verzug")
		b.erase("takt")
		return
	b["verzug"] = v
	b["takt"] = takt
	if not l["fest"]:
		for k: String in ["vs", "vn", "vw"]:
			l[k] = float(l[k]) * takt


func _beruehrt(b: Dictionary, q: Dictionary, tau: float) -> bool:
	var h := hindernis
	var a: Vector2 = h["p"] + (h["v"] as Vector2) * minf(tau, 20.0)
	var p := punkt(q["s"], q["n"])
	var d: Dictionary = b["d"]
	var weit := (float(d["laenge"]) + float(h["lang"])) * 0.5 + 14.0
	if a.distance_squared_to(p) > weit * weit:
		return false
	var ac := _richtung(q["s"])
	var bug := ac * cos(q["w"]) + Vector2(-ac.y, ac.x) * sin(q["w"])
	var e := bug * (float(d["laenge"]) * 0.5 - 3.0)
	var f := (h["bug"] as Vector2) * (float(h["lang"]) * 0.5 - 3.0)
	var g := Geometry2D.get_closest_points_between_segments(p - e, p + e, a - f, a + f)
	return g[0].distance_to(g[1]) < (float(d["breite"]) + float(h["breit"])) * 0.5 + 4.0


## Bewegung durch gegebene Punkte [s, n, Winkel, Fahrt längs]: Dauer je Stück aus Weg, Querweg und Drehung, stetig in Ort und Fahrt
func durch_punkte(l: Dictionary, t: float, punkte: Array) -> Dictionary:
	var k: Array = [[t, float(l["s"]), float(l["n"]), float(l["w"]), float(l["vs"]), float(l["vn"]), float(l["vw"])]]
	for p: Array in punkte:
		var a: Array = k[k.size() - 1]
		var v := maxf((absf(float(a[4])) + absf(float(p[3]))) * 0.5, 0.55)
		var dt := maxf(maxf(absf(float(p[0]) - float(a[1])) / v, absf(float(p[1]) - float(a[2])) / 0.75), maxf(absf(float(p[2]) - float(a[3])) / 0.014, 9.0))
		k.append([float(a[0]) + dt, p[0], p[1], p[2], p[3], 0.0, 0.0])
	for i in range(1, k.size() - 1):
		var h := float(k[i + 1][0]) - float(k[i - 1][0])
		for j: int in [2, 3]:                       # Querfahrt und Drehung laufen durch, wenn es auf beiden Seiten in dieselbe Richtung geht
			var x := float(k[i][j]) - float(k[i - 1][j])
			var y := float(k[i + 1][j]) - float(k[i][j])
			k[i][j + 3] = (x + y) / h * 0.8 if x * y > 0.0 else 0.0
	return _manoever(k)


## Vom Ort l aus nach Hause: einschwenken oder wenden, auf der Kurslinie fahren, anlegen. Danach gilt wieder der Fahrplan
func rueckweg(b: Dictionary, l: Dictionary, t: float) -> void:
	var heim: Dictionary = b["heim"]
	var z: Array = []
	var s := float(l["s"])
	var hs := float(heim["s"])
	var hn := float(heim["n"])
	var m := float(heim["wende"])
	var dir := AUF if hs > s else AB
	var w := wrapf(float(l["w"]), -PI, PI)
	var o := l.duplicate()
	o["w"] = w
	var seite := 1 if w <= 0.0 else -1                 # Drehsinn: stromab heißt je nach Seite -PI oder PI
	var ziel := _winkel(dir, seite)
	var bruecke := NAN                                 # die erste Brücke auf dem Weg
	for br: Dictionary in bruecken:
		var bs := float(br["s"])
		if (bs - s) * dir > -45.0 and (hs - bs) * dir > -20.0 and (is_nan(bruecke) or absf(bs - s) < absf(bruecke - s)):
			bruecke = bs
	var pk: Array = []
	var fern := absf(hs - s) > 430.0
	if (fern or not is_nan(bruecke)) and absf(ziel - w) > 1.1:
		var sd := s
		for br: Dictionary in bruecken:
			if absf(float(br["s"]) - sd) < 95.0:
				sd = float(br["s"]) + (95.0 if s > float(br["s"]) else -95.0)
		var nd := (_reihe(_kurs[AUF], sd) + _reihe(_kurs[AB], sd)) * 0.5
		pk.append([sd, nd, lerpf(w, ziel, 0.45), dir * 0.15])
		pk.append([sd + dir * 28.0, nd, lerpf(w, ziel, 0.95), dir * 1.0])
		s = sd + dir * 28.0
	if fern:
		var s1 := s + dir * 130.0
		var e := _kursbild(0.0, s1, dir, 2.6, seite)
		pk.append([s1, e[2], e[3], dir * 2.6])
		var a := durch_punkte(o, t, pk)
		z.append(a)
		var ende: bool = dir != AUF
		var t1 := float(a["b"]) + maxf(absf(hs - s1) - (250.0 if ende else 150.0), 20.0) / 2.6 + (320.0 if ende else 135.0)
		var h := heim.duplicate()
		var zug := {"zuege": [], "key": b["key"], "d": b["d"], "heim": h}
		_strecke(zug, {"s": s1, "dir": dir, "offen": true}, h, a["b"], t1)
		z.append_array(zug["zuege"])
	else:
		if not is_nan(bruecke):
			for x: float in [-30.0, 30.0]:
				var e := _kursbild(0.0, bruecke + dir * x, dir, 1.5, seite)
				pk.append([bruecke + dir * x, e[2], e[3], dir * 1.5])
			w = ziel
		if absf(w) > 0.5:
			pk.append([hs - dir * 45.0, m, w * 0.85, dir * 0.6])
			pk.append([hs - dir * 6.0, m, w * 0.08, dir * 0.1])
		pk.append([hs - 2.0, lerpf(hn, m, 0.42), 0.0, 0.06])
		pk.append([hs, hn, 0.0, 0.0])
		z.append(durch_punkte(o, t, pk))
	# alle Drehwinkel des Rückwegs an den Drehsinn des ersten Stücks anschließen
	b.erase("verzug")
	b.erase("takt")
	b["rueck"] = {"zuege": z, "von": t, "gaeste": l.get("gaeste", l["dienst"])}


# --- Darstellung -----------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	if not enabled or boats.is_empty():
		return
	if env == null and get_parent() != null:
		env = get_parent().get("env_mgr") as EnvManager
	var t := fposmod(Timetable.hours * 3600.0 + Timetable.clock_offset, 86400.0)
	_takt -= delta
	var alle := _takt <= 0.0
	if alle:
		_takt = 0.3
	for b: Dictionary in boats:
		if b["node"] == null and not alle:
			continue
		var l: Dictionary = (b["eigen"] as Callable).call(t, delta) if b.has("eigen") else stand(b, t)
		if b.has("takt") or not hindernis.is_empty():
			_ausweichen(b, l, t, delta)
		b["jetzt"] = l
		var p := punkt(l["s"], l["n"])
		var weit := Vector2(p.x - focus.x, p.y - focus.z).length()
		var da := float(l["s"]) > karte.x and float(l["s"]) < karte.y
		if b["node"] == null:
			if da and weit < SHOW_R:
				_laden(b)
			if b["node"] == null:
				continue
		elif not da or weit > SHOW_R + 300.0:
			(b["node"] as Node).queue_free()
			b["node"] = null
			b["res"] = ""
			for k: String in ["rueck", "verzug", "takt"]:      # außer Sicht gilt wieder allein der Fahrplan
				b.erase(k)
			continue
		_stellen(b, l, p, weit, t, delta)


func _laden(b: Dictionary) -> void:
	## Modell im Hintergrund laden, damit das erste Schiff in Sichtweite kein Ruckeln auslöst
	var pfad := SteamerModel.PFAD + String(b["key"]) + ".glb"
	if b["res"] is PackedScene:
		pass
	elif String(b["res"]) == "":
		if ResourceLoader.load_threaded_request(pfad) == OK:
			b["res"] = pfad
		return
	else:
		var st := ResourceLoader.load_threaded_get_status(pfad)
		if st == ResourceLoader.THREAD_LOAD_LOADED:
			b["res"] = ResourceLoader.load_threaded_get(pfad)
		else:
			return
	var n := SteamerModel.build(b["key"])
	RenderUtil.gi_off(n)
	add_child(n)
	b["node"] = n
	_ausstatten(b)


## Mitte des Schaufelrads quer zum Schiff: rad[1] ist seine Innenkante, außen endet es knapp unter der Kante des Radkastens
static func _radmitte(d: Dictionary) -> float:
	return (float(d["rad"][1]) + float(d["breite"]) * 0.5 - 0.3) * 0.5


func _ausstatten(b: Dictionary) -> void:
	var n: Node3D = b["node"]
	var d: Dictionary = b["d"]
	b["leinen_an"] = ""
	b["leinen"] = []
	b["rauch"] = null
	b["gischt"] = []
	b["licht"] = []
	var e := n.get_node_or_null("Schornstein") as Node3D
	if e:
		var r := _rauch(String(b["key"]) == "diesbar")
		r.position = Vector3(0.0, float(d["hoehe"]) - e.position.y, 0.0)
		e.add_child(r)
		b["rauch"] = r
	if d["rad"] != null:
		for sg: float in [1.0, -1.0]:
			var g := _gischt()
			g.position = SteamerModel.ort(d, [float(d["rad"][0]) + float(d["radius"]) * 0.9, sg * _radmitte(d), 0.1 - float(d.get("hub", 0.0))])
			n.add_child(g)
			(b["gischt"] as Array).append(g)
	# höchstens drei echte Lichter je Schiff, gleichmäßig aus den Salons gewählt; Strahler und Deckleuchten rechnet ship.gdshader
	var salon: Array = d["salonlicht"]
	for i in mini(3, salon.size()):
		var q: Array = salon[roundi(i * (salon.size() - 1) / 2.0) if salon.size() > 3 else i]
		var o := OmniLight3D.new()
		o.light_color = Color(1.0, 0.74, 0.46)
		o.omni_range = 7.5
		o.omni_attenuation = 1.3
		o.shadow_enabled = false
		o.light_specular = 0.3
		o.visible = false
		o.position = SteamerModel.ort(d, [q[0], 0.0, q[1]])
		n.add_child(o)
		(b["licht"] as Array).append(o)
	var w := MeshInstance3D.new()
	w.name = "Kielwasser"
	w.mesh = _wake()
	w.material_override = _wake_mat
	w.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	w.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	w.position = Vector3(0.0, 0.0, -float(d["laenge"]) * 0.5)
	w.set_instance_shader_parameter("rumpf", Vector4(d["laenge"], float(d["rumpfbreite"]) * 0.5, float(d["rad"][0]) if d["rad"] != null else 0.0, _radmitte(d) if d["rad"] != null else 0.0))
	n.add_child(w)
	b["wake"] = w
	var k := StaticBody3D.new()
	for q: Array in [[float(d["breite"]) if d["rad"] == null else float(d["rumpfbreite"]), 4.0, float(d["laenge"]) * 0.94, 1.2], [d["breite"], 2.6, 12.0 if d["rad"] != null else 40.0, 1.6]]:
		var c := CollisionShape3D.new()
		var x := BoxShape3D.new()
		x.size = Vector3(q[0], q[1], q[2])
		c.shape = x
		c.position.y = q[3]
		k.add_child(c)
	n.add_child(k)
	b["koerper"] = k
	_fahrgaeste(b)


func _leinen(b: Dictionary, halt: String) -> void:
	## Nur am Liegeplatz: Vorleine zum Poller des Pontons, dazu Drahtseile von Bug und Heck zu den Ringen im Kai (Fotos 2016 und
	## 2026). Eine Achterleine zum Ponton haben nur die Salonschiffe, bei den Dampfern liefe sie durch den Radkasten.
	b["leinen_an"] = halt
	b["leinen_neu"] = 0.0
	for m: Node in b.get("leinen", []):
		m.queue_free()
	b["leinen"] = []
	if halt == "":
		return
	var l: Dictionary = _liege[halt]
	var d: Dictionary = b["d"]
	var n: Node3D = b["node"]
	var tr := Vector2(l["ponton"][2], l["ponton"][3])
	var fluss := Vector2(tr.y, -tr.x) * float(l["ufer"])
	var lang := float(d["laenge"])
	var ab: Array = [[4.2, float(d["rumpfbreite"]) * 0.27, 2.0], [lang - 4.0, float(d["rumpfbreite"]) * 0.33, 2.0]]
	for i in (1 if d["rad"] != null else 2):
		var q := Vector2(l["ponton"][0], l["ponton"][1]) + fluss * 1.7
		# Bug zeigt stromauf (0) oder stromab: die Vorleine geht zum vorderen Poller
		var bug := -n.global_basis.z
		q += tr * 4.55 * signf(Vector2(bug.x, bug.z).dot(tr)) * (1.0 if i == 0 else -1.0)
		var ziel := n.global_transform.affine_inverse() * Vector3(q.x, water_y(q.x, q.y) + 1.25, q.y)
		var a := SteamerModel.ort(d, [ab[i][0], float(ab[i][1]) * signf(ziel.x), ab[i][2]])
		(b["leinen"] as Array).append(Landings._trosse(n, a, ziel))
	if not halt.is_valid_int():
		return
	var land := -fluss
	for i in 2:
		var vorn := -n.global_basis.z * (1.0 if i == 0 else -1.0)
		var o := n.global_position + vorn * (lang * 0.5 + (9.0 if i == 0 else 5.0))
		var ring := Landings.ring_nahe(Vector2(o.x, o.z) + land * 16.0, 13.0)
		if not ring.is_finite():
			b["leinen_neu"] = 3.0                  # Kachel fehlt noch, später noch einmal versuchen
			return
		var ziel := n.global_transform.affine_inverse() * (ring + Vector3(0, 0.06, 0))
		var a := SteamerModel.ort(d, [ab[i][0], float(ab[i][1]) * signf(ziel.x), ab[i][2]])
		(b["leinen"] as Array).append(Landings._trosse(n, a, ziel, 22, 0.011, 0.45))


static var _gast_netze := {}
const GAST_STUFEN := [0.0, 40.0, 110.0, 330.0]


static func _gaeste_laden() -> void:
	if not _gast_netze.is_empty():
		return
	_gast_netze[""] = []
	var pfad := SteamerModel.PFAD + "gaeste.glb"
	if not ResourceLoader.exists(pfad):
		return
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/ship_guest.gdshader")
	var g := (load(pfad) as PackedScene).instantiate()
	for mi: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		var t := String(mi.name).split("_L")
		mi.mesh.surface_set_material(0, m)
		if not _gast_netze.has(t[0]):
			_gast_netze[t[0]] = []
		(_gast_netze[t[0]] as Array).append(mi.mesh)
	g.free()


func _fahrgaeste(b: Dictionary) -> void:
	## Fahrgäste auf den Bänken und an der Reling, dazu der Schiffsführer. Sichtbar nur, solange das Schiff Dienst hat.
	_gaeste_laden()
	var d: Dictionary = b["d"]
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(String(b["key"]))
	var wer := {}
	var belegt := {}
	b["belegt"] = belegt                          # diese Plätze sind für den Spieler nicht frei
	b["steher"] = []                              # Orte der stehenden Gäste, um sie geht der Spieler herum
	var setzen := func(haltung: String, p: Array, hoch: float) -> void:
		if not wer.has(haltung):
			wer[haltung] = []
		var o := SteamerModel.ort(d, p) + Vector3(0, hoch, 0)
		(wer[haltung] as Array).append(Transform3D(Basis(Vector3.UP, deg_to_rad(float(p[3]) + rng.randf_range(-9.0, 9.0))).scaled(Vector3.ONE * rng.randf_range(0.94, 1.05)), o))
	var i := 0
	var plaetze: Array = d.get("plaetze", [])
	while i < plaetze.size():
		# gruppenweise besetzen: An einem Tisch sitzen meist mehrere, dafür bleiben andere leer
		var voll := rng.randf() < 0.42
		for j in range(i, mini(i + 4, plaetze.size())):
			if voll and rng.randf() < 0.8:
				belegt[j] = true
				setzen.call("kind0" if rng.randf() < 0.1 else "sitzt%d" % rng.randi_range(0, 3), plaetze[j], 0.45)
		i += 4
	for p: Array in d.get("steher", []):
		if rng.randf() < 0.24:
			setzen.call(["lehnt0", "lehnt1", "steht0", "steht1"][rng.randi_range(0, 3)], p, 0.0)
			(b["steher"] as Array).append(SteamerModel.ort(d, p))
	if d.has("fuehrer"):
		setzen.call("fuehrer", d["fuehrer"], 0.0)
	var w := Node3D.new()
	w.name = "Fahrgäste"
	var gruppen: Array = []                       # wer wo sitzt: An Bord treten nahe beim Spieler bessere Figuren an diese Stellen (dampfer_gaeste.gd)
	b["gast_gruppen"] = gruppen
	for h: String in wer:
		var netze: Array = _gast_netze.get(h, [])
		var cd: Array = []
		for _x in (wer[h] as Array).size():
			cd.append(Color(rng.randf() * rng.randf(), rng.randf(), rng.randf(), rng.randf()))
		var mms: Array = []
		gruppen.append({"haltung": h, "lage": wer[h], "farben": cd, "netze": mms})
		for st in netze.size():
			var mm := MultiMesh.new()
			mms.append(mm)
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = true
			mm.mesh = netze[st]
			RenderUtil.fill_multimesh(mm, wer[h], Transform3D.IDENTITY, [], cd)
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_begin = GAST_STUFEN[st]
			mi.visibility_range_end = GAST_STUFEN[st + 1]
			mi.custom_aabb = SteamerModel.huelle(netze, wer[h])
			if h == "fuehrer":
				mi.add_to_group("schiffsfuehrer")
			w.add_child(mi)
			if st == 1:
				# Schatten der Fahrgäste nur in der Nähe, geworfen von der einfacheren Figur
				var sm := mi.duplicate() as MultiMeshInstance3D
				sm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
				sm.visibility_range_begin = 0.0
				sm.visibility_range_end = 70.0
				w.add_child(sm)
	(b["node"] as Node3D).add_child(w)
	b["gaeste"] = w


func _stellen(b: Dictionary, l: Dictionary, p: Vector2, weit: float, t: float, delta: float) -> void:
	var n: Node3D = b["node"]
	var d: Dictionary = b["d"]
	var ac := _richtung(l["s"])
	var bug := ac * cos(l["w"]) + Vector2(-ac.y, ac.x) * sin(l["w"])
	var u: float = float(l["vs"]) * cos(l["w"]) + float(l["vn"]) * sin(l["w"])       # Fahrt voraus über Grund
	var durch: float = l.get("wasser", u + STROM * cos(l["w"]))                       # Fahrt durchs Wasser
	var ph := float(b["heim"]["s"]) * 0.37
	var rau := 0.35 if l["fest"] else 1.0
	var roll := sin(t * 0.62 + ph) * 0.0055 * rau + clampf(float(l["vw"]) * u * 0.9, -0.03, 0.03)
	var pitch := sin(t * 0.47 + ph * 1.7) * 0.0016 * rau
	var hub := sin(t * 0.81 + ph * 0.6) * 0.018 * rau
	n.global_transform = Transform3D(Basis(Vector3.UP, atan2(-bug.x, -bug.y)) * Basis(Vector3.FORWARD, roll) * Basis(Vector3.RIGHT, pitch), Vector3(p.x, water_y(p.x, p.y) - 0.03 + hub + float(d.get("hub", 0.0)), p.y))
	# Schaufelräder drehen etwas schneller als die Fahrt durchs Wasser (Schlupf), beim Manövrieren auch rückwärts
	if d["rad"] != null:
		var om := 0.0 if l["fest"] else clampf(float(l.get("rad", durch * 1.25)) / (float(d["radius"]) * 0.82), -4.2 if l.has("rad") else -2.2, 5.5 if l.has("rad") else 3.6)
		b["wheel"] = fposmod(float(b["wheel"]) + om * delta, TAU)
		for r: String in ["Rad_S", "Rad_B"]:
			(n.get_node(r) as Node3D).rotation.x = -float(b["wheel"])
	var kl := klapp(b, l["s"])
	var e := n.get_node_or_null("Schornstein") as Node3D
	if e:
		e.rotation.x = deg_to_rad(86.0) * smoothstep(0.0, 1.0, kl)
	if String(l.get("halt", "")) != String(b.get("leinen_an", "")):
		_leinen(b, String(l.get("halt", "")))
	elif float(b.get("leinen_neu", 0.0)) > 0.0 and weit < 400.0:
		b["leinen_neu"] = float(b["leinen_neu"]) - delta
		if float(b["leinen_neu"]) <= 0.0:
			_leinen(b, String(l.get("halt", "")))       # legt das Schiff gerade ab, gibt es keinen Anleger mehr
	b["weg"] = fposmod(float(b["weg"]) + durch * delta, 4096.0)
	var w: MeshInstance3D = b["wake"]
	w.visible = not l["fest"] and weit < 1500.0
	if w.visible:
		# Das Kielwasser liegt auf dem Wasserspiegel. Rollte und stampfte es mit dem Schiff, tauchte es stellenweise unter und wäre hart abgeschnitten
		var hoch := Vector3(-plane[0], 1.0, -plane[1]).normalized()
		var achtern := Vector3(-bug.x, -plane[0] * bug.x - plane[1] * bug.y, -bug.y).normalized()
		w.global_transform = Transform3D(Basis(hoch.cross(achtern), hoch, achtern), Vector3(p.x, water_y(p.x, p.y), p.y) - achtern * float(d["laenge"]) * 0.5)
		w.set_instance_shader_parameter("fahrt", Vector2(durch, b["weg"]))
		if l.has("bogen"):
			w.set_instance_shader_parameter("bogen", l["bogen"])
	var rauch: GPUParticles3D = b["rauch"]
	if rauch:
		rauch.emitting = l["dienst"] and weit < 1200.0
		rauch.amount_ratio = 0.45 if l["fest"] else clampf(0.55 + absf(float(l.get("rad", durch))) * 0.14, 0.0, 1.0)
		(rauch.process_material as ParticleProcessMaterial).gravity = Vector3(0.9, 0.35, 0.25)
	for g: GPUParticles3D in b["gischt"]:
		g.emitting = not l["fest"] and weit < 260.0
		g.amount_ratio = clampf(absf(float(l.get("rad", durch))) / 2.4, 0.2 if not l.has("rad") else 0.02, 1.0)
	# Nach Betriebsschluss bleibt an Bord nur die Notbeleuchtung an
	(b["gaeste"] as Node3D).visible = l.get("gaeste", l["dienst"])
	var nacht := smoothstep(0.2, 0.7, float(env.night_value)) if env else 0.0
	# Am Liegeplatz sind die Salons auf den Nachtfotos dunkel, es brennt nur Arbeitslicht. Zu sehen sind die Schiffe an den Strahlern
	# über Radkasten und Eingangsbogen (ship.gdshader, strahler)
	var hell := 1.0 if l["dienst"] else (0.22 if t > 6.0 * 3600.0 and t < 23.5 * 3600.0 else 0.08)
	if b.get("hell", -1.0) != hell:
		b["hell"] = hell
		SteamerModel.salonlicht(b["key"], hell, 1.0 if l["dienst"] else 0.10)
	var an := nacht > 0.02 and weit < LIGHT_R
	for o: OmniLight3D in b["licht"]:
		o.visible = an
		o.light_energy = 1.5 * nacht * hell * (1.0 - smoothstep(LIGHT_R * 0.7, LIGHT_R, weit))


static func _teilchen(anzahl: int, dauer: float, groesse: float, farbe: Color) -> GPUParticles3D:
	var ps := GPUParticles3D.new()
	ps.amount = anzahl
	ps.lifetime = dauer
	ps.local_coords = false
	ps.emitting = false
	ps.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var q := QuadMesh.new()
	q.size = Vector2.ONE * groesse
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_PER_VERTEX      # sonst leuchtet der Rauch nachts
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.vertex_color_use_as_albedo = true
	m.albedo_color = farbe
	m.albedo_texture = _puff_tex()
	m.roughness = 1.0
	m.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	q.material = m
	ps.draw_pass_1 = q
	return ps


static func _verlauf(werte: Array) -> CurveTexture:
	var c := Curve.new()
	c.max_value = 4.0
	for w: Vector2 in werte:
		c.add_point(w)
	var t := CurveTexture.new()
	t.curve = c
	return t


static func _blende(a: float) -> GradientTexture1D:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.08, 0.5, 1.0])
	g.colors = PackedColorArray([Color(1, 1, 1, 0.0), Color(1, 1, 1, a), Color(1, 1, 1, a * 0.4), Color(1, 1, 1, 0.0)])
	var t := GradientTexture1D.new()
	t.gradient = g
	return t


static func _rauch(kohle: bool) -> GPUParticles3D:
	## Kaum sichtbare Abgasfahne: Die Kessel laufen mit Heizöl, nur die Diesbar wird mit Kohle gefeuert. Auf den Aufnahmen fahrender
	## Schiffe von 2010 bis 2024 ist über dem Schornstein fast nichts zu sehen
	var ps := _teilchen(70, 9.0, 1.0, Color(0.22, 0.22, 0.22) if kohle else Color(0.55, 0.55, 0.56))
	ps.visibility_aabb = AABB(Vector3(-50, -20, -50), Vector3(100, 70, 100))
	var pm := ParticleProcessMaterial.new()
	pm.direction = Vector3(0, 1, 0)
	pm.spread = 7.0
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = 0.3
	pm.initial_velocity_min = 1.8
	pm.initial_velocity_max = 2.8
	pm.damping_min = 0.25
	pm.damping_max = 0.45
	pm.angle_min = -180.0
	pm.angle_max = 180.0
	pm.scale_min = 0.9
	pm.scale_max = 1.5
	pm.scale_curve = _verlauf([Vector2(0, 1.0), Vector2(0.3, 2.4), Vector2(1, 5.0)])
	pm.color_ramp = _blende(0.20 if kohle else 0.09)
	pm.turbulence_enabled = true
	pm.turbulence_noise_strength = 0.35
	pm.turbulence_noise_scale = 5.0
	ps.process_material = WERKSTOFF_VORRAT.teilchen("Rauch", pm)
	return ps


static func _gischt() -> GPUParticles3D:
	## Spritzwasser hinter dem Radkasten
	var ps := _teilchen(70, 0.9, 0.34, Color(0.72, 0.74, 0.74))
	ps.visibility_aabb = AABB(Vector3(-6, -3, -6), Vector3(12, 8, 16))
	var pm := ParticleProcessMaterial.new()
	pm.direction = Vector3(0, 0.75, 1)
	pm.spread = 24.0
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(1.0, 0.1, 0.5)
	pm.initial_velocity_min = 1.0
	pm.initial_velocity_max = 2.6
	pm.gravity = Vector3(0, -9.0, 0)
	pm.scale_min = 0.4
	pm.scale_max = 1.3
	pm.color_ramp = _blende(0.55)
	ps.process_material = WERKSTOFF_VORRAT.teilchen("Gischt", pm)
	return ps


static func _wake() -> Mesh:
	## Kielwasser aller Schiffe: Netz 48 x 230 m ab 8 m vor dem Bug, Maße kommen je Schiff als Instanzwerte (shaders/ship_wake.gdshader)
	if _wake_mesh == null:
		_wake_mat = ShaderMaterial.new()
		_wake_mat.shader = load("res://shaders/ship_wake.gdshader")
		_wake_mat.set_shader_parameter("ripple_tex", load("res://assets/water/waves_ripple.png"))
		_wake_mat.render_priority = 1
		var pm := PlaneMesh.new()
		pm.size = Vector2(48.0, 230.0)
		pm.subdivide_width = 15
		pm.subdivide_depth = 57
		pm.center_offset = Vector3(0.0, 0.035, 107.0)
		_wake_mesh = pm
	return _wake_mesh


static var _puff: GradientTexture2D


static func _puff_tex() -> GradientTexture2D:
	if _puff == null:
		var g := Gradient.new()
		g.set_color(0, Color(1, 1, 1, 1))
		g.set_color(1, Color(1, 1, 1, 0))
		_puff = GradientTexture2D.new()
		_puff.gradient = g
		_puff.fill = GradientTexture2D.FILL_RADIAL
		_puff.fill_from = Vector2(0.5, 0.5)
		_puff.fill_to = Vector2(1.0, 0.5)
		_puff.width = 64
		_puff.height = 64
	return _puff
