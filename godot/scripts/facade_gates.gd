class_name FacadeGates
extends RefCounted
## Tore und Vordächer an Hallen, die man kennt (Feuerwache, Lokschuppen). Das Fensterraster der Fassade kennt nur Fenster und
## Haustüren, eine Wache ohne Tore fiel auf. Lage und Zahl stehen je Haus in GATES, gemessen am Luftbild und am DOM1.
## Hinter verglasten Toren liegt eine gebaute Halle mit Fahrzeugen: Der Raumatlas der Fenster kennt nur Büros und Wohnungen.

## a, b: Anfang und Ende der Torreihe an der Wand (x, z), n: Zahl, w und h: lichte Öffnung in m, holz: geschlossene Bogentore
## halle: Tiefe der Fahrzeughalle hinter den Toren
## dach: Vordächer über die ganze Wandflucht [Unterkante über der Bezugshöhe, Ausladung, Dicke]
## mast: [x, z, Fuß, Spitze] über der Bezugshöhe
## tol: zulässiger Abstand der Wand von der Linie a bis b; glas: verglaste Eingangstüren; canopy: [halbe Länge, Ausladung, Höhe über dem Gehweg]; text: [Wort, Abstand von der Mitte, Breite];
## ladder: Notleitern an der Wand [Abstand von der Mitte, Unterkante] bis ladder_top, beides über der Bezugshöhe
const GATES := {
	# Feuer- und Rettungswache Altstadt: 11 verglaste Rolltore im Stützenraster von 4,5 m, helle Vordächer über beiden Geschossen
	"DESNATP16f0000f0": {"a": Vector2(1000.4, 1683.0), "b": Vector2(1043.9, 1706.6), "n": 11, "w": 3.85, "h": 4.1, "halle": 13.0,
			"dach": [[4.42, 1.5, 0.30], [8.75, 1.2, 0.30]], "mast": [961.8, 1635.8, 18.5, 39.7]},
	# Lokschuppen am Neustädter Bahnhof: fünf Bogentore zum Gleis, mit Brettern verschlossen
	"DESNATPU1000JGIC": {"a": Vector2(800.0, -1826.5), "b": Vector2(772.6, -1798.1), "n": 5, "w": 4.4, "h": 5.8, "holz": true},
	# Polizeidirektion, Mittelbau zur Schießgasse: drei Rundbogenportale mit rotbraunen Türen über vier Stufen
	"DESNATPU1000DmpG_2": {"a": Vector2(972.13, -14.29), "b": Vector2(966.83, -3.69), "n": 3, "w": 2.4, "h": 5.3, "portal": 0.6},
	# Erlweinspeicher, mittlerer Turm zur Devrientstraße: verglaster Hoteleingang unter einem 36 m langen Vordach aus Stahl, darüber
	# der Schriftzug (Lage und Maße nach einem Foto von 2007)
	"DESNATPU1000Fu1U_906": {"a": Vector2(112.30, -764.32), "b": Vector2(116.10, -758.20), "n": 3, "w": 2.1, "h": 3.0, "glas": true, "tol": 0.6,
			"canopy": [18.0, 4.6, 4.5], "text": [["MARITIM", -4.35, 6.2], ["HOTEL", 3.45, 4.4]],
			"ladder": [[-24.6, 6.0], [1.0, 9.5], [26.6, 6.0]], "ladder_top": 31.8},
}

## Zinnenkranz auf runden Türmen: Teilkennung -> Höhe der Zinnen. Die Vermessung nimmt ihre Oberkante als Dach (Polizeidirektion:
## 38,7 m, laut DOM1 liegt das Dach zwei Meter tiefer hinter der Brüstung).
const CROWN := {"DESNATPU1000DmpG_0": 0.9, "DESNATPU1000DmpG_1": 0.9}


static func lower(b: Dictionary) -> void:
	## Senkt Wandkrone und Dach des Turms um die Zinnenhöhe
	var c: float = CROWN.get(String(b.get("id", "")), 0.0)
	if c == 0.0 or b.has("_crown"):
		return
	b["_crown"] = c
	b["eave"] = float(b["eave"]) - c
	var r: Array = (b["roof"] as Array).duplicate()
	for i in range(1, r.size(), 3):
		r[i] = float(r[i]) - c
	b["roof"] = r


static func _entry(b: Dictionary) -> Dictionary:
	return GATES.get(String(b.get("id", "")), GATES.get(String(b.get("gid", "")), {}))


static func split(b: Dictionary, p: Dictionary, runs: Array) -> void:
	## Teilt das Wandstück an der Torreihe ab und merkt dort die Tormitten (Meter ab Stückanfang)
	var g := _entry(b)
	if g.is_empty() or b.get("stacked", false):
		return
	var a: Vector2 = g["a"]
	var c: Vector2 = g["b"]
	for run: Dictionary in runs:
		var res: Array = []
		var hit := false
		for s: Dictionary in run["segs"]:
			var e: Vector2 = s["e"]
			var sa: Vector2 = s["a"]
			var t0 := minf((a - sa).dot(e), (c - sa).dot(e))
			var t1 := maxf((a - sa).dot(e), (c - sa).dot(e))
			var ln: float = s["ln"]
			if absf(e.dot((c - a).normalized())) < 0.99 or absf((a - sa).cross(e)) > float(g.get("tol", 2.0)) or t0 < -1.0 or t1 > ln + 1.0:
				res.append(s)
				continue
			hit = true
			t0 = maxf(t0, 0.0)
			t1 = minf(t1, ln)
			for q: Array in [[0.0, t0], [t0, t1], [t1, ln]]:
				if float(q[1]) - float(q[0]) < 0.05:
					continue
				var part := s.duplicate()
				part["a"] = sa + e * float(q[0])
				part["b"] = sa + e * float(q[1])
				part["ln"] = float(q[1]) - float(q[0])
				part["acc"] = float(s["acc"]) + float(q[0])
				part["ga"] = lerpf(s["ga"], s["gb"], float(q[0]) / ln)
				part["gb"] = lerpf(s["ga"], s["gb"], float(q[1]) / ln)
				part["first"] = s["first"] and float(q[0]) < 0.05
				part["last"] = s["last"] and float(q[1]) > ln - 0.05
				if q[0] == t0 and q[1] == t1:
					var mids: Array = []
					for i in int(g["n"]):
						mids.append((float(i) + 0.5) * (t1 - t0) / float(g["n"]))
					part["gates"] = mids
					if g.has("portal"):
						p["nodoor"] = true
					if g.has("holz"):
						part["nowin"] = true
					else:
						# Erdgeschossfenster weichen den Toren, die Reihe darüber bleibt
						part["wmin"] = float(p["gref"]) + float(p["y0"]) + float(p["fh"]) + float(p["wy"]) - 0.25
				res.append(part)
		if hit:
			run["segs"] = res
			run["gate"] = g


static func holes(bld: Buildings, p: Dictionary, run: Dictionary, s: Dictionary) -> Array:
	## Toröffnungen in der Wand, Form wie Buildings._openings: [Anfang, Ende, Oberkante]
	var res: Array = []
	if not s.has("gates") or not (run["gate"] as Dictionary).has("halle"):
		return res
	var g: Dictionary = run["gate"]
	var top := _hall_floor(bld, p, s, g) + float(g["h"])
	var half := float(g["w"]) * 0.5
	for x: float in s["gates"]:
		res.append([(x - half) / float(s["ln"]), (x + half) / float(s["ln"]), top])
	return res


static func _hall_floor(bld: Buildings, p: Dictionary, s: Dictionary, g: Dictionary) -> float:
	## Ein Boden für alle Tore, knapp über dem höchsten Punkt des Geländes in der Halle
	var y := -INF
	var inward := Vector2(-(s["nrm"] as Vector3).x, -(s["nrm"] as Vector3).z)
	for x: float in s["gates"]:
		y = maxf(y, _floor(bld, p["gref"], s, x))
		for k in 5:
			var at: Vector2 = (s["a"] as Vector2) + (s["e"] as Vector2) * x + inward * (float(g["halle"]) * float(k) / 4.0)
			var h := bld._gnd.at(at.x, at.y)
			if not is_nan(h):
				y = maxf(y, h)
	return y + 0.03


# Fahrzeuge hinter den Toren: 0 leer (im Einsatz), 1 Löschfahrzeug, 2 Rettungswagen
const PARKED := [1, 1, 0, 1, 2, 1, 0, 2, 2, 1, 0]


static func _hall(bld: Buildings, s: Dictionary, g: Dictionary, y: float) -> void:
	## Fahrzeughalle: helle Wände, Lichtbänder, Fahrzeuge mit der Front zum Tor. Farbe je Punkt, Alpha = Leuchtkraft bei Nacht.
	var net := FacadeSigns.Net.new()
	var nrm: Vector3 = s["nrm"]
	var b := Basis(Vector3((s["e"] as Vector2).x, 0.0, (s["e"] as Vector2).y), Vector3.UP, nrm)
	var o := Vector3((s["a"] as Vector2).x, y, (s["a"] as Vector2).y)
	var xs: Array = s["gates"]
	var dep: float = g["halle"]
	var bay := absf(float(xs[1]) - float(xs[0])) if xs.size() > 1 else float(g["w"]) + 0.65
	var x0 := maxf(minf(xs[0], xs[-1]) - bay * 0.5, 0.05)
	var x1 := minf(maxf(xs[0], xs[-1]) + bay * 0.5, float(s["ln"]) - 0.05)
	var top := float(g["h"]) + 0.16
	var at := func(x: float, h: float, z: float) -> Vector3: return o + b * Vector3(x, h, z)
	var white := Color(0.80, 0.80, 0.77, 0.55)
	# Raum: Rückwand, Seiten, Boden, Decke, alle Flächen nach innen
	net.quad(at.call(x0, 0.0, -dep), at.call(x1, 0.0, -dep), at.call(x1, top, -dep), at.call(x0, top, -dep), nrm, white, Vector2(0.8, 0.0))
	net.quad(at.call(x0, 0.0, 0.0), at.call(x0, 0.0, -dep), at.call(x0, top, -dep), at.call(x0, top, 0.0), b.x, white, Vector2(0.8, 0.0))
	net.quad(at.call(x1, 0.0, 0.0), at.call(x1, 0.0, -dep), at.call(x1, top, -dep), at.call(x1, top, 0.0), -b.x, white, Vector2(0.8, 0.0))
	net.quad(at.call(x0, 0.0, 0.0), at.call(x1, 0.0, 0.0), at.call(x1, 0.0, -dep), at.call(x0, 0.0, -dep), Vector3.UP, Color(0.50, 0.51, 0.50, 0.5), Vector2(0.45, 0.0))
	net.quad(at.call(x0, top, 0.0), at.call(x1, top, 0.0), at.call(x1, top, -dep), at.call(x0, top, -dep), Vector3.DOWN, Color(0.70, 0.70, 0.68, 0.35), Vector2(0.9, 0.0))
	# Schwelle: Der Hof fällt zu einem Ende um eine Stufe ab
	net.box(at.call((x0 + x1) * 0.5, -0.30, 0.02), b, Vector3(x1 - x0, 0.60, 0.10), Color(0.52, 0.51, 0.48, 0.0), Vector2(0.9, 0.0))
	for i in xs.size():
		var x: float = xs[i]
		for z: float in [-3.4, -9.2]:
			net.box(at.call(x, top - 0.10, z), b, Vector3(0.16, 0.08, 3.2), Color(1.0, 0.98, 0.93, 1.0), Vector2(0.5, 0.0))
		# Spinde an der Rückwand, Trennstreifen am Boden, Stützen zwischen den Ständen
		net.box(at.call(x, 0.95, -dep + 0.26), b, Vector3(bay * 0.62, 1.9, 0.5), Color(0.38, 0.42, 0.46, 0.4), Vector2(0.5, 0.0))
		if i > 0:
			var m := (x + float(xs[i - 1])) * 0.5
			net.box(at.call(m, 0.005, -dep * 0.5), b, Vector3(0.10, 0.012, dep - 1.0), Color(0.86, 0.70, 0.16, 0.4), Vector2(0.6, 0.0))
			net.box(at.call(m, top * 0.5, -6.4), b, Vector3(0.30, top, 0.30), white, Vector2(0.8, 0.0))
		var kind: int = PARKED[i % PARKED.size()]
		if kind > 0:
			_vehicle(net, b, at.call(x, 0.0, -1.3 - 0.5 * float(i * 7 % 3)), kind == 2)
	bld._halls.append(net)


static func _vehicle(net: FacadeSigns.Net, b: Basis, o: Vector3, medic: bool) -> void:
	## Lösch- oder Rettungsfahrzeug aus Quadern, o = Boden unter der Mitte der Front. Es steht hinter Glas und Sprossen, meist im Halbdunkel.
	var w := 2.1 if medic else 2.5
	var paint := Color(0.86, 0.85, 0.80, 0.5) if medic else Color(0.72, 0.07, 0.05, 0.6)
	var band := Color(0.80, 0.12, 0.07, 0.5) if medic else Color(0.90, 0.90, 0.88, 0.5)
	var dark := Color(0.09, 0.09, 0.10, 0.2)
	var roof := 2.25 if medic else 2.85
	var cab := 1.7 if medic else 2.0
	var ln := 5.9 if medic else 7.8
	var add := func(x: float, y: float, z: float, sx: float, sy: float, sz: float, c: Color, m := Vector2(0.35, 0.0)) -> void:
		net.box(o + b * Vector3(x, y, z), b, Vector3(sx, sy, sz), c, m)
	add.call(0.0, 0.52, -ln * 0.5, w - 0.3, 0.30, ln - 0.2, dark)
	add.call(0.0, (0.55 + roof) * 0.5, -cab * 0.5, w, roof - 0.55, cab, paint)
	add.call(0.0, (0.60 + roof + 0.35) * 0.5, -cab - 0.06 - (ln - cab) * 0.5, w, roof + 0.35 - 0.60, ln - cab - 0.06, paint)
	add.call(0.0, 1.38 if not medic else 1.12, -cab * 0.5, w + 0.02, 0.20, cab + 0.02, band)
	add.call(0.0, 0.58, 0.08, w, 0.36, 0.22, band if not medic else dark)
	add.call(0.0, 0.98 if not medic else 0.88, 0.01, w * 0.56, 0.26, 0.05, dark)
	add.call(0.0, roof - 0.66, 0.01, w - 0.26, 0.86, 0.04, Color(0.10, 0.13, 0.15, 0.25), Vector2(0.21, 0.0))
	add.call(0.0, roof - 0.17, 0.08, w - 0.20, 0.10, 0.20, dark)
	for sg: float in [-1.0, 1.0]:
		add.call(sg * (w * 0.5 - 0.27), 0.84, 0.02, 0.32, 0.19, 0.06, Color(0.92, 0.92, 0.90, 0.5), Vector2(0.21, 0.0))
		add.call(sg * (w * 0.5 - 0.35), roof + 0.09, -0.40, 0.42, 0.18, 0.30, Color(0.05, 0.20, 0.80, 0.8), Vector2(0.25, 0.0))
		add.call(sg * (w * 0.5 + 0.17), roof - 0.70, -0.10, 0.20, 0.42, 0.10, dark)
		for z: float in [-1.15, -ln + 1.7]:
			add.call(sg * (w * 0.5 - 0.17), 0.48, z, 0.30, 0.94, 0.94, dark, Vector2(0.9, 0.0))


static func flush(bld: Buildings) -> void:
	## Hallen ohne Sichtweite: Durch die offenen Tore sähe man sonst aus der Ferne quer durch das Haus
	for net: FacadeSigns.Net in bld._halls:
		var mi := MeshInstance3D.new()
		mi.mesh = FacadeSigns.mesh_of(net)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		bld.add_child(mi)
	bld._halls.clear()


static func build(bld: Buildings, walls: Buildings.Surf, p: Dictionary, keys: Array, run: Dictionary) -> void:
	var g: Dictionary = run["gate"]
	var gref: float = p["gref"]
	var ww: float = g["w"]
	for s: Dictionary in run["segs"]:
		var o := FacadeRelief._out_at(bld._relief, bld._cell_of, p, s["a"], s["b"])
		for d: Array in g.get("dach", []):
			o.put("box", "w", float(s["ln"]) * 0.5, gref + float(d[0]), s["ln"], d[2], d[1])
		if g.has("portal") and s.has("gates"):
			_portals(bld, walls, p, keys, s, o, g)
			continue
		for i in (s.get("gates", []) as Array).size():
			var x: float = s["gates"][i]
			# Der Boden steigt am Lokschuppen zur Mitte der Wand um einen Meter: jedes Tor steht auf seinem eigenen Stück
			var y := _floor(bld, gref, s, x)
			if g.has("holz"):
				o.put("gate_arch", "h", x, y, ww, g["h"])
				# Einfassung aus gelbem Ziegel, Bogen über dem Kämpfer
				o.put("arch", "y", x, y + float(g["h"]) * 0.62, ww + 0.1, float(g["h"]) * 0.78, 1.0)
				for sg: float in [-1.0, 1.0]:
					o.put("box", "y", x + sg * (ww * 0.5 + 0.22), y, 0.42, float(g["h"]) * 0.62, 0.06)
				continue
			if g.has("halle"):
				y = _hall_floor(bld, p, s, g)
				if i == 0:
					_hall(bld, s, g, y)
				o.put("box", "gx", x, y, ww, g["h"], 0.012)
			var k3: Vector4 = keys[3]
			if g.has("glas"):
				k3.w = 0.0                                   # eine Scheibe je Flügel, Rahmen und Kämpfer sitzen davor
				bld._window_quad(walls, keys[0], p, keys[2], k3, s, x, y + 0.04, ww, g["h"], 0.02, i * 5 + 3, 0.072)
				for sg: float in [-1.0, 0.0, 1.0]:
					o.put("box", "i", x + sg * (ww * 0.5 + 0.06), y, 0.12 if sg != 0.0 else 0.08, float(g["h"]) + 0.12, 0.17)
				for h: float in [0.0, 2.25, float(g["h"])]:
					o.put("box", "i", x, y + h, ww, 0.12, 0.16)
				continue
			# Rahmen, Sprossen der Sektionen und das helle Milchglasfeld
			for sg: float in [-1.0, 1.0]:
				o.put("box", "i", x + sg * (ww * 0.5 + 0.07), y, 0.16, float(g["h"]) + 0.14, 0.12)
			o.put("box", "i", x, y + float(g["h"]), ww, 0.16, 0.12)
			for k in 5:
				o.put("slab", "i", x, y + 0.04 + float(k) * float(g["h"]) / 5.0, ww, 0.09, 0.05)
			o.put("slab", "w", x, y + 0.13 + float(g["h"]) / 5.0, ww, float(g["h"]) / 5.0 - 0.09, 0.03)


static func _floor(bld: Buildings, gref: float, s: Dictionary, x: float) -> float:
	## Gelände 60 cm vor der Wand an der Stelle x
	var at: Vector2 = (s["a"] as Vector2) + (s["e"] as Vector2) * x + Vector2((s["nrm"] as Vector3).x, (s["nrm"] as Vector3).z) * 0.6
	var y := bld._gnd.at(at.x, at.y)
	return gref + lerpf(s["ga"], s["gb"], x / float(s["ln"])) if is_nan(y) else y


static func _portals(bld: Buildings, walls: Buildings.Surf, p: Dictionary, keys: Array, s: Dictionary, o: FacadeRelief.Out, g: Dictionary) -> void:
	## Portale einer Reihe liegen auf gleicher Höhe hinter einer gemeinsamen Freitreppe, auch wenn der Gehweg davor fällt
	var xs: Array = s["gates"]
	var y := -INF
	for x: float in xs:
		y = maxf(y, _floor(bld, p["gref"], s, x))
	for x: float in xs:
		_portal(bld, walls, p, keys, s, o, x, y, g)
	for k in 4:
		o.put("box", "s", (float(xs[0]) + float(xs[-1])) * 0.5, y - 0.5, absf(float(xs[-1]) - float(xs[0])) + float(g["w"]) + 1.55,
			0.5 + float(g["portal"]) * float(4 - k) / 4.0, 0.30 * float(k + 1))


static func _portal(bld: Buildings, walls: Buildings.Surf, p: Dictionary, keys: Array, s: Dictionary, o: FacadeRelief.Out, x: float, y: float, g: Dictionary) -> void:
	## Bogenportal: Oberlicht als Bogenfenster mit Sprossen, davor zwei verglaste Türflügel aus gestrichenem Holz, Bogenrahmen
	var ww: float = g["w"]
	var foot := y + float(g["portal"])
	var k3: Vector4 = keys[3]
	k3.w = float(2 | (4 << 8))
	bld._window_quad(walls, keys[0], p, keys[2], k3, s, x, foot, ww, g["h"], 0.02, int(x) * 3 + 1)
	o.put("arch", "w", x, foot + float(g["h"]) - ww * 0.5, ww + 0.02, ww + 0.02, 1.6)
	var leaf := 2.95                                   # Höhe der Türflügel, darüber Kämpfer und Oberlicht
	for sg: float in [-1.0, 1.0]:
		o.put("box", "w", x + sg * (ww * 0.5 + 0.16), foot, 0.32, float(g["h"]) - ww * 0.5, 0.10)
		o.put("slab", "b", x + sg * (ww * 0.5 - 0.10), foot, 0.20, leaf, 0.07)
		o.put("slab", "b", x + sg * ww * 0.25, foot, ww * 0.5 - 0.2, 0.95, 0.06)
		o.put("slab", "b", x + sg * ww * 0.25, foot + leaf - 0.22, ww * 0.5 - 0.2, 0.22, 0.06)
	o.put("slab", "b", x, foot, 0.26, leaf, 0.08)
	o.put("box", "b", x, foot + leaf, ww, 0.26, 0.12)


static func cellar(bld: Buildings, walls: Buildings.Surf, p: Dictionary, keys: Array, run: Dictionary) -> void:
	## Kellerfenster im hohen Sockel, unter jeder Fensterachse eines. Das Raster im Shader beginnt erst über dem Sockel.
	var c: Array = p["cellar"]
	var gref: float = p["gref"]
	var off := 0.012 if bare(p) else 0.072             # vor dem vorspringenden Sockel, sonst verdeckt er die Fenster
	for s: Dictionary in run["segs"]:
		if s["nowin"] or s["hid"] or float(s["wmin"]) > gref + float(c[2]) or maxf(s["ga"], s["gb"]) > float(c[2]) - 0.3:
			continue
		for ax: Array in FacadeRelief._axes_of(p, run, s):
			if absf(float(run["door"]) - float(s["acc"]) - float(ax[0])) > 1.6 and not FacadeRelief._in_opening(s, ax[0], float(c[0]) * 0.5 + 0.25):
				bld._window_quad(walls, keys[0], p, keys[2], keys[3], s, ax[0], gref + float(c[2]), c[0], c[1], 0.08, int(ax[1]) * 7 + 2, off)
		if bare(p):
			# Abschluss des Sockels: Gurt, an den Portalen unterbrochen
			var o := FacadeRelief._out_at(bld._relief, bld._cell_of, p, s["a"], s["b"])
			var x0 := 0.0
			var half := float((run.get("gate", {}) as Dictionary).get("w", 0.0)) * 0.5 + 0.32
			for x: float in (s.get("gates", []) as Array) + [float(s["ln"]) + half]:
				if x - half - x0 > 0.1:
					o.put("box", "w", (x0 + x - half) * 0.5, gref + float(p["y0"]) - 0.32, x - half - x0, 0.24, 0.09)
				x0 = x + half


const GATE_PAINT := [Color(0.17, 0.25, 0.20, 1.5 / 8.0), Color(0.30, 0.22, 0.16, 1.5 / 8.0), Color(0.31, 0.15, 0.13, 1.5 / 8.0),
	Color(0.38, 0.30, 0.22, 1.5 / 8.0), Color(0.33, 0.36, 0.37, 1.5 / 8.0)]


static func leaves(bld: Buildings, p: Dictionary, ps: Dictionary) -> void:
	## Tor einer Durchfahrt im Altbau: zwei Flügel aus Rahmen und Brettern, am Straßenende nach innen an die Seitenwände aufgeschlagen
	var w: float = ps["w"]
	var h: float = ps["h"]
	if p["mono"] or int(p["era"]) > 10 or not (int(p["style"]) in [0, 1, 6]) or w > 4.2 or h < 2.4 or not ps.has("_rim") or h > 4.4:
		return
	var pts: Array = ps["pts"]
	var rim: Array = ps["_rim"]
	var best := 0.35
	var end := -1
	for i in 2:
		var e: Vector2 = (ps["_ends"] as Array)[i]
		var a := Vector2(pts[-i][0], pts[-i][1])
		var c := Vector2(pts[1 - 3 * i][0], pts[1 - 3 * i][1])
		var out := (a - c).normalized()
		# schräge Durchgänge bleiben offen, der Flügel passte dort nicht an die Wand
		if e == Vector2.ZERO or absf(e.cross(out)) < 0.9 or a.distance_to(c) < w * 0.5 + 1.0:
			continue
		var side := bld._street_side((ps["_at"] as Array)[i], out)
		if side > best:
			best = side
			end = i
	if end < 0:
		return
	var n := (rim[0] as PackedVector2Array).size()
	var foot := float(pts[-end][2]) + 0.03
	var wide := w * 0.5 - 0.02
	var tall := h - 0.07
	var seed: float = p["seed"]
	for sd in 2:
		var r: PackedVector2Array = rim[sd]
		var a := r[0] if end == 0 else r[n - 1]
		var d := ((r[1] if end == 0 else r[n - 2]) - a).normalized()
		var p0 := a + d * 0.32
		var p1 := p0 + d * wide
		# Die Vorderseite des Flügels zeigt zur Mitte der Durchfahrt
		var mid := Vector2(pts[-end][0], pts[-end][1]) - a
		var turn := Vector2(d.y, -d.x).dot(mid) < 0.0
		var o := FacadeRelief._out_at(bld._relief, bld._cell_of, p, p1 if turn else p0, p0 if turn else p1)
		o.cols["t"] = GATE_PAINT[int(FacadeRelief._h11(seed * 53.9) * 4.999)]
		o.put("box", "t", wide * 0.5, foot, wide, tall, 0.05)
		for x: float in [0.07, wide - 0.07]:
			o.put("box", "t", x, foot, 0.14, tall, 0.085)
		for y: Vector2 in [Vector2(0.0, 0.30), Vector2(1.05, 0.14), Vector2(tall - 0.16, 0.16)]:
			o.put("box", "t", wide * 0.5, foot + y.x, wide - 0.28, y.y, 0.08)
		for k in maxi(int((wide - 0.28) / 0.16), 1) - 1:
			o.put("box", "t", 0.14 + (wide - 0.28) * float(k + 1) / float(maxi(int((wide - 0.28) / 0.16), 1)), foot + 0.30, 0.022, tall - 0.46, 0.058)
		for y: float in [0.55, tall - 0.55]:
			o.put("box", "i", wide * (0.72 if turn else 0.28), foot + y, wide * 0.5, 0.05, 0.095)


static func bare(p: Dictionary) -> bool:
	## Gequaderter Sockel mit Kellerfenstern: Die Fugen zeichnet der Fassadenshader, ein glatter Vorsatz davor würde sie verdecken
	return p.has("cellar") and (int(p["flags"]) & BuildingFix.F_RUST) != 0


static func top(bld: Buildings, b: Dictionary, p: Dictionary) -> void:
	## Aufsätze über der Wandkrone: Zinnen und Sendemast
	if b.has("_crown"):
		var r := _ring(b)
		var turn := 0.0                                # Vorzeichen des Umlaufs, wie in Buildings._runs
		for i in r.size():
			turn += r[i].cross(r[(i + 1) % r.size()])
		for i in r.size():
			var a := r[i]
			var c := r[(i + 1) % r.size()]
			var ln := a.distance_to(c)
			if ln < 0.6:
				continue
			var e := FacadeRelief._out_at(bld._relief, bld._cell_of, p, a if turn > 0.0 else c, c if turn > 0.0 else a)
			e.put("box", "w", ln * 0.5, float(b["ref"]) + float(b["eave"]), ln * 0.55, b["_crown"], 0.4, -0.36)
	_mast(bld, b, p)
	_canopy(bld, b, p)


static func _canopy(bld: Buildings, b: Dictionary, p: Dictionary) -> void:
	## Langes Vordach: Kragträger, Lamellen und Randträger auf schlanken Stützen, darüber einzelne Buchstaben vor der Wand
	var g := _entry(b)
	if not g.has("canopy"):
		return
	var mid: Vector2 = ((g["a"] as Vector2) + (g["b"] as Vector2)) * 0.5
	var e := ((g["b"] as Vector2) - (g["a"] as Vector2)).normalized()
	if Vector2(e.y, -e.x).dot(mid - Vector2(b["pos"][0], b["pos"][1])) < 0.0:
		e = -e                                             # die Wand läuft so, dass die Normale nach außen zeigt
	var nrm := Vector2(e.y, -e.x)
	var half: float = g["canopy"][0]
	var deep: float = g["canopy"][1]
	var o := FacadeRelief._out_at(bld._relief, bld._cell_of, p, mid - e * half, mid + e * half)
	var ground := func(x: float, out: float) -> float:
		var at := mid + e * (x - half) + nrm * out
		var y := bld._gnd.at(at.x, at.y)
		return float(p["gref"]) if is_nan(y) else y
	var y := -INF
	for k in 10:
		y = maxf(y, ground.call(half * 2.0 * float(k) / 9.0, deep * 0.5))
	y += float(g["canopy"][2])
	for k in 17:
		o.put("box", "i", 0.06 + (half * 2.0 - 0.12) * float(k) / 16.0, y, 0.12, 0.28, deep)
	for k in int(deep / 0.3):
		o.put("box", "i", half, y + 0.28, half * 2.0, 0.05, 0.10, 0.15 + float(k) * 0.3)
	o.put("box", "i", half, y - 0.03, half * 2.0, 0.36, 0.10, deep)
	for k in 5:
		var x := 0.3 + (half * 2.0 - 0.6) * float(k) / 4.0
		var foot: float = ground.call(x, deep - 0.6)
		o.put("box", "i", x, foot - 0.1, 0.14, y - foot + 0.1, 0.14, deep - 0.67)
	var basis := Basis(Vector3(-e.x, 0.0, -e.y), Vector3.UP, Vector3(nrm.x, 0.0, nrm.y))
	for t: Array in g.get("text", []):
		# Abstand von der Mitte zählt vom Betrachter aus nach rechts, gegen die Laufrichtung der Wand
		var at := mid - e * float(t[1]) + nrm * 0.12
		FacadeSigns._label(bld, t[0], Vector3(at.x, float(p["gref"]) + 8.4, at.y), basis, 0.95, t[2], 1, Color(0.16, 0.24, 0.58), false, 400.0)
	for l: Array in g.get("ladder", []):
		var x := half - float(l[0])
		var y0 := float(p["gref"]) + float(l[1])
		var up := float(g["ladder_top"]) - float(l[1])
		for sg: float in [-0.24, 0.24]:
			o.put("box", "z", x + sg, y0, 0.05, up, 0.05, 0.18)
		for k in int(up / 0.33):
			o.put("box", "z", x, y0 + 0.15 + float(k) * 0.33, 0.45, 0.03, 0.03, 0.19)


static func _mast(bld: Buildings, b: Dictionary, p: Dictionary) -> void:
	## Sendemast auf dem Turm: dünnes Rohr mit zwei Antennenkränzen
	var m: Array = _entry(b).get("mast", [])
	if m.is_empty() or not Geometry2D.is_point_in_polygon(Vector2(m[0], m[1]), b["_poly"] if b.has("_poly") else _ring(b)):
		return
	var at := Vector2(m[0], m[1])
	var o := FacadeRelief._out_at(bld._relief, bld._cell_of, p, at, at + Vector2(1.0, 0.0))
	var y0 := float(b["ref"]) + float(m[2])
	var hgt := float(m[3]) - float(m[2])
	o.put("box", "z", 0.0, y0, 0.34, hgt * 0.62, 0.34, -0.17)
	o.put("box", "z", 0.0, y0 + hgt * 0.62, 0.18, hgt * 0.38, 0.18, -0.09)
	for k: float in [0.55, 0.78]:
		for i in 3:
			var w := TAU * float(i) / 3.0
			o.put("box", "z", cos(w) * 0.42, y0 + hgt * k, 0.16, 1.6, 0.12, sin(w) * 0.42 - 0.06)


static func _ring(b: Dictionary) -> PackedVector2Array:
	var r := PackedVector2Array()
	for q: Array in b["rings"][0]:
		r.append(Vector2(q[0], q[1]))
	return r
