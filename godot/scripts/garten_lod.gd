extends Node3D
## Hecken, Sträucher, Blumen und Beeterde einer Kachel mit wenigen Knoten (gefüllt von park_gardens.gd).
##
## Fern: je Art und Feld ein MultiMesh mit dem gröbsten Netz. Es hängt nur im Szenenbaum, solange die Kamera in Sichtweite ist.
## Nah: je Art und Stufe ein einziges MultiMesh rund um die Kamera, nach WEG Metern Fahrt neu zusammengestellt.
## Ein Knoten je 24-m-Gruppe und Stufe war einfacher, eine Kachel voller Vorgärten kam damit aber auf über 2000 Knoten.
## Den genauen Wechsel der Stufen rechnet der Shader je Stück (TreeModels.shrub_material), hier darf nur nichts fehlen.
## Die Puffer entstehen im Kachel-Thread, _process legt je Bild höchstens BUDGET lang MultiMeshes daraus an.

const FACH := 8.0                              # Kantenlänge der Fächer für die Auswahl rund um die Kamera
const WEG := 3.0                               # so weit fährt die Kamera bis zur nächsten Auswahl
const VORLAUF := 2.5                           # Fahrt in den Bildern, bis alle Netze nachgezogen sind
const ZUSCHLAG := WEG + VORLAUF + FACH * 0.7072
const BUDGET := 500                            # Mikrosekunden je Bild
## [Netz, nur Schatten, ab, bis] in Metern bei Grafikstufe „Hoch“; Grenzen wie in TreeModels.set_quality
const STUFEN := [[0, false, 0.0, 16.0], [1, false, 12.0, 42.0]]
const STUFE_WEIT := 2
const STUFE_SCHATTEN := [2, true, 0.0, TreeModels.SHRUB_CAST]


class Art:
	var faecher := {}                      # Vector2i -> PackedFloat32Array
	var breite := 12                       # Zahlen je Stück im Puffer, 16 mit Zusatzdaten
	var stufen: Array = []                 # wie STUFEN
	var netze: Array = []
	var stoffe: Array = []
	var fest := false                      # Grenzen gelten auf jeder Grafikstufe
	var knoten := {}                       # Stufe -> [MultiMeshInstance3D, Fächer]


class Feld:
	var puffer := PackedFloat32Array()     # leer: netz steht für sich (Beeterde)
	var breite := 12
	var huelle := AABB()
	var netz: Mesh
	var stoff: Material
	var sicht := 0.0
	var koerper := false                   # Heckenkörper (TreeModels.hecken_koerper)
	var nur_schatten := false
	var ab := 0.0                          # Körper einer freiwachsenden Hecke: beginnt hier (TreeModels.garten_weit)
	var knoten: GeometryInstance3D


var feld := 250.0
var arten := {}                         # Name -> Art
var felder := {}                        # [Name, Feld] -> Feld
var koerper_ab := {}                    # Name -> Meter, vor fern() einzutragen (Feld.ab)
var _offen: Array = []
var _auge := Vector3(1e9, 0.0, 1e9)
var _guete := -1


func _init() -> void:
	name = "GartenLod"
	# sonst gleiten neu belegte Stücke einen Physikschritt lang an ihren Platz
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF


# ------------------------------------------------------------------ Füllen (Kachel-Thread)

## Stücke eines Modells aus TreeModels.SHRUBS; wirft = Schatten aus dem groben Netz im Nahbereich. koerper = Lagen der Heckenkörper
## (TreeModels.hecken_koerper), sie ersetzen das gröbste Netz
func stuecke(modell: String, xfs: Array, sicht: float, wirft := false, koerper: Array = []) -> void:
	var a: Art = arten.get(modell)
	if a == null:
		a = Art.new()
		a.netze = TreeModels.raw_lods(modell)
		a.stoffe = [TreeModels.shrub_material(0), TreeModels.shrub_material(1), TreeModels.shrub_material(2)]
		if not koerper.is_empty():
			a.stoffe = [TreeModels.hecken_material(0), TreeModels.hecken_material(1)]
		a.stufen = STUFEN + ([STUFE_SCHATTEN] if wirft else [])
		arten[modell] = a
	_einsortieren(a, xfs, [])
	if koerper.is_empty():
		fern(modell, xfs, a.netze[STUFE_WEIT], null, sicht)
	else:
		fern(modell + " Körper", koerper, TreeModels.hecken_koerper(modell), null, sicht, false, [], true)


## Karten, die es nur im Nahbereich gibt (Blumen)
func karten(modell: String, xfs: Array, zusatz: Array, netz: Mesh, stoff: Material, sicht: float) -> void:
	var a: Art = arten.get(modell)
	if a == null:
		a = Art.new()
		a.breite = 16
		a.netze = [netz]
		a.stoffe = [stoff]
		a.stufen = [[0, false, 0.0, sicht]]
		a.fest = true
		arten[modell] = a
	_einsortieren(a, xfs, zusatz)


## Stücke mit nur einem Netz, je Feld ein MultiMesh; zusatz = Color je Stück für den Shader. Ohne stoff gilt der Laubstoff, bei
## Schattenkörpern der von TreeModels.heckenschatten
func fern(modell: String, xfs: Array, netz: Mesh, stoff: Material, sicht: float, nur_schatten := false, zusatz: Array = [], koerper := false) -> void:
	var gruppen := {}
	var werte := {}
	for i in xfs.size():
		var x: Transform3D = xfs[i]
		var k := Vector2i(floori(x.origin.x / feld), floori(x.origin.z / feld))
		if not gruppen.has(k):
			gruppen[k] = []
			werte[k] = []
		gruppen[k].append(x)
		if not zusatz.is_empty():
			werte[k].append(zusatz[i])
	var teil := netz.get_aabb().grow(0.2)
	for k: Vector2i in gruppen:
		var f: Feld = felder.get([modell, k])
		if f == null:
			f = Feld.new()
			f.netz = netz
			f.stoff = stoff
			f.sicht = sicht
			f.koerper = koerper
			f.ab = koerper_ab.get(modell, 0.0)
			f.nur_schatten = nur_schatten
			f.breite = 12 if zusatz.is_empty() else 16
			f.huelle = gruppen[k][0] * teil
			felder[[modell, k]] = f
		for x: Transform3D in gruppen[k]:
			f.huelle = f.huelle.merge(x * teil)
		f.puffer.append_array(_puffer(gruppen[k], werte[k]))


## Ein fertiges Netz (Beeterde), das wie ein Feld nur in Sichtweite eingehängt wird
func einzeln(netz: Mesh, stoff: Material, sicht: float) -> void:
	var f := Feld.new()
	f.netz = netz
	f.stoff = stoff
	f.sicht = sicht
	f.huelle = netz.get_aabb()
	felder[["netz", felder.size()]] = f


static func _einsortieren(a: Art, xfs: Array, zusatz: Array) -> void:
	var gruppen := {}
	for i in xfs.size():
		var o: Vector3 = (xfs[i] as Transform3D).origin
		var k := Vector2i(floori(o.x / FACH), floori(o.z / FACH))
		if not gruppen.has(k):
			gruppen[k] = [[], []]
		gruppen[k][0].append(xfs[i])
		if not zusatz.is_empty():
			gruppen[k][1].append(zusatz[i])
	for k: Vector2i in gruppen:
		var p := _puffer(gruppen[k][0], gruppen[k][1])
		if a.faecher.has(k):
			p = (a.faecher[k] as PackedFloat32Array) + p
		a.faecher[k] = p


static func _puffer(xfs: Array, zusatz: Array) -> PackedFloat32Array:
	var n := 12 if zusatz.is_empty() else 16
	var p := PackedFloat32Array()
	p.resize(xfs.size() * n)
	var j := 0
	for i in xfs.size():
		var x: Transform3D = xfs[i]
		for r in 3:
			p[j + r * 4] = x.basis.x[r]
			p[j + r * 4 + 1] = x.basis.y[r]
			p[j + r * 4 + 2] = x.basis.z[r]
			p[j + r * 4 + 3] = x.origin[r]
		if n == 16:
			var c: Color = zusatz[i]
			p[j + 12] = c.r
			p[j + 13] = c.g
			p[j + 14] = c.b
			p[j + 15] = c.a
		j += n
	return p


# ------------------------------------------------------------------ Zeigen (Hauptfaden)

func _process(_delta: float) -> void:
	var kam := get_viewport().get_camera_3d()
	if kam != null:
		schritt(kam.global_position)


## Ein Bild lang arbeiten. Die nahen Stufen kommen zuerst dran, ein fehlendes Feld in 200 m fällt weniger auf
func schritt(auge: Vector3) -> void:
	if TreeModels.quality != _guete or auge.distance_squared_to(_auge) > WEG * WEG:
		_planen(auge)
	var t0 := Time.get_ticks_usec()
	while not _offen.is_empty():
		var o = _offen.pop_front()
		if o is Feld:
			_umhaengen(o)
		else:
			_nah(o[0], o[1])
		if Time.get_ticks_usec() - t0 > BUDGET:
			break


func _planen(auge: Vector3) -> void:
	_auge = auge
	_guete = TreeModels.quality
	_offen.clear()
	for a: Art in arten.values():
		for s in a.stufen.size():
			_offen.append([a, s])
	for f: Feld in felder.values():
		var d := auge.distance_to(auge.clamp(f.huelle.position, f.huelle.end))
		# Eingehängt wird, bevor das erste Stück einzublenden beginnt; 30 m Spielraum, damit ein Feld nicht ständig kommt und geht
		if (f.knoten == null and d < f.sicht + WEG + VORLAUF) or (f.knoten != null and d > f.sicht + 30.0):
			_offen.append(f)


func _umhaengen(f: Feld) -> void:
	if f.knoten != null:
		f.knoten.queue_free()
		f.knoten = null
		return
	if f.stoff == null and f.ab > 0.0:
		f.stoff = TreeModels.garten_weit(f.ab, f.sicht)
	if f.stoff == null:                         # hier und nicht beim Füllen: TreeModels führt die Stoffe im Hauptfaden
		f.stoff = TreeModels.heckenschatten(f.sicht) if f.nur_schatten else TreeModels.shrub_weit(f.sicht, f.koerper)
	if f.puffer.is_empty():
		var mi := MeshInstance3D.new()
		mi.mesh = f.netz
		f.knoten = mi
	else:
		f.knoten = _vielfach(f.netz, f.puffer, f.breite, f.huelle)
	_einhaengen(f.knoten, f.stoff, f.nur_schatten)


func _einhaengen(n: GeometryInstance3D, stoff: Material, nur_schatten: bool) -> void:
	n.material_override = stoff
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if nur_schatten else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	add_child(n)


static func _vielfach(netz: Mesh, puffer: PackedFloat32Array, breite: int, huelle: AABB) -> MultiMeshInstance3D:
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = _netze(netz, puffer, breite)
	mi.custom_aabb = huelle
	return mi


static func _netze(netz: Mesh, puffer: PackedFloat32Array, breite: int) -> MultiMesh:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = breite == 16
	mm.mesh = netz
	mm.instance_count = puffer.size() / breite
	mm.buffer = puffer
	return mm


func _nah(a: Art, s: int) -> void:
	var stufe: Array = a.stufen[s]
	var k: float = 1.0 if a.fest else [0.6, 0.8, 1.0][_guete]
	var weit := float(stufe[3]) * k + ZUSCHLAG
	var innen := float(stufe[2]) * k - ZUSCHLAG
	var liste: Array = []
	var huelle := AABB()
	var r := ceili(weit / FACH)
	var cx := floori(_auge.x / FACH)
	var cz := floori(_auge.z / FACH)
	for ix in range(cx - r, cx + r + 1):
		for iz in range(cz - r, cz + r + 1):
			var f := Vector2i(ix, iz)
			if not a.faecher.has(f):
				continue
			var y: float = a.faecher[f][7]             # Höhe des ersten Stücks
			var d := _auge.distance_to(Vector3((ix + 0.5) * FACH, y, (iz + 0.5) * FACH))
			if d > weit or d < innen:
				continue
			var h := AABB(Vector3(ix * FACH - 1.5, y - 3.0, iz * FACH - 1.5), Vector3(FACH + 3.0, 10.0, FACH + 3.0))
			huelle = h if liste.is_empty() else huelle.merge(h)
			liste.append(f)
	var alt: Array = a.knoten.get(s, [])
	# Die feinste Stufe ist teuer, dort zählt jedes Stück einzeln und die Auswahl ändert sich auch bei gleichen Fächern
	var genau: bool = s == 0 and not a.fest
	if not alt.is_empty() and not genau and alt[1] == liste:
		return
	var puffer := PackedFloat32Array()
	var grenze := pow(float(stufe[3]) * k + WEG + VORLAUF, 2.0)
	for f: Vector2i in liste:
		var p: PackedFloat32Array = a.faecher[f]
		if genau:
			for i in range(0, p.size(), 12):
				if Vector3(p[i + 3], p[i + 7], p[i + 11]).distance_squared_to(_auge) < grenze:
					puffer.append_array(p.slice(i, i + 12))
		else:
			puffer.append_array(p)
	if puffer.is_empty():
		if not alt.is_empty():
			(alt[0] as Node).queue_free()
			a.knoten.erase(s)
		return
	if alt.is_empty():
		var mi := _vielfach(a.netze[stufe[0]], puffer, a.breite, huelle)
		_einhaengen(mi, a.stoffe[stufe[0]], stufe[1])
		a.knoten[s] = [mi, liste]
	else:
		# frisches MultiMesh: Im alten hielte TAA den Platzwechsel der Stücke für eine Bewegung und verwischte sie
		(alt[0] as MultiMeshInstance3D).multimesh = _netze(a.netze[stufe[0]], puffer, a.breite)
		(alt[0] as MultiMeshInstance3D).custom_aabb = huelle
		alt[1] = liste
