class_name DamageMech
extends RefCounted
## Technische Folgen eines Unfalls: Kühlmittel, Öl, Temperatur, Motorleistung, Rauch, Brand, Reifen. Rechnet für den
## Spielerwagen und für Verkehrsautos gleich; Lenkung und Reifenkräfte lesen nur die Ergebnisse.
## Verlauf wie an echten Wagen: erst weißer Dampf (Kühler), bei Ölverlust grauer Rauch, bei Überhitzung schwarzer, und
## nur selten daraus ein Brand. Explodieren kann der Wagen erst nach langem Brand, und auch dann nur manchmal.

const BURN_UP := 38.0             # s bis zum Vollbrand
const BLAST_AFTER := 34.0         # s Vollbrand, bevor eine Verpuffung überhaupt möglich ist
const BLAST_ODDS := 0.25
## Warngrenzen für den Spieler. Meldung, Balken im HUD (DamageGauge) und Leuchte im Cockpit lesen dieselben Werte
const COOLANT_LOW := 0.75         # Kühlmittelstand darunter: gelb
const TEMP_HOT := 0.81            # Temperatur darüber: überhitzt, rot
const TEMP_DEAD := 1.05           # Temperatur, bei der der Motor stehen bleibt

var _owner: WeakRef
var dmg: CarDamage:                # schwach gehalten: CarDamage besitzt dieses Objekt, sonst gäbe keiner den anderen frei
	get:
		return _owner.get_ref() if _owner != null else null
	set(v):
		_owner = weakref(v)
var coolant := 1.0
var oil := 1.0
var temp := 0.35                  # 0 kalt .. 1 kocht
var dead := false                 # Motor steht
var fire := 0.0                   # 0 kein Brand .. 1 Vollbrand
var burnt := 0.0                  # 0 .. 1 ausgebrannt
var blasted := false
var health := 1.0                 # Motorleistung 0..1
var steam := 0.0                  # austretender Dampf 0..1
var stage := 0                    # 0 in Ordnung, 1 verliert Kühlmittel, 2 überhitzt, 3 aus, 4 brennt
var tyre := {"FL": 0.0, "FR": 0.0, "RL": 0.0, "RR": 0.0}       # 0 heil .. 1 platt
var beeps := 0                    # Warntöne seit der letzten Reparatur (DamageGauge)
var events: Array = []            # Klangereignisse: ["knall", Stärke] …
var on_blast := Callable()

var _smoke: GPUParticles3D
var _fire: Node3D
var _t := 0.0
var _full := 0.0
var _wet := 1.0                    # Restwasser im Motorraum, dampft nach dem Leerlaufen des Kühlers noch nach
var _drip := 0.0
var _limit := 0.0
var _may_blast := false
var _spark_t := 0.0
var _mark := -1.0                 # Schadensstand, zu dem die Flammen gesetzt sind


func setup(d: CarDamage) -> void:
	dmg = d
	reset()


func reset() -> void:
	coolant = 1.0
	oil = 1.0
	temp = 0.35
	dead = false
	fire = 0.0
	burnt = 0.0
	blasted = false
	health = 1.0
	steam = 0.0
	stage = 0
	beeps = 0
	_full = 0.0
	_wet = 1.0
	_drip = 0.0
	_mark = -1.0
	_may_blast = false
	events.clear()
	for k in tyre:
		tyre[k] = 0.0
	if _smoke != null and is_instance_valid(_smoke):
		_smoke.queue_free()
	_smoke = null
	if _fire != null and is_instance_valid(_fire):
		_fire.queue_free()
	_fire = null


## Nach einem Treffer: Reifen platzen, Brandgefahr auslosen
func judge(sev: float) -> void:
	for k in tyre:
		if float(tyre[k]) < 1.0 and float(dmg.wheel_dmg[k]) > 0.42 and not bool(dmg.wheel_lost[k]):
			burst(k)
	# Kraftstoff am heißen Krümmer: nur bei schweren Treffern und selten
	if fire <= 0.0 and sev > 14.0 and (dmg.front > 0.75 or dmg.rear > 0.85) and dmg._rng.randf() < 0.12:
		fire = 0.02
		_may_blast = dmg._rng.randf() < BLAST_ODDS


## Reifen platzt
func burst(k: String) -> void:
	if float(tyre[k]) < 1.0:
		tyre[k] = 1.0
		events.append(["reifen", 1.0])
		dmg.look.flatten(dmg.wheel_node(k), 1.0, dmg.wheel_radius(k))


## Größe der Flammen 0..1: Ist der Motorraum ausgebrannt, fällt der Brand in sich zusammen und verlischt
func flames() -> float:
	return fire * (1.0 - 0.35 * smoothstep(0.7, 1.0, burnt)) * (1.0 - smoothstep(70.0, 130.0, _full))


func step(delta: float, load: float, speed: float) -> void:
	_t += delta
	var fr := dmg.front
	var leak := clampf((fr - 0.26) / 0.5, 0.0, 1.0)
	coolant = maxf(coolant - leak * delta / 50.0, 0.0)
	var oleak := clampf((fr - 0.50) / 0.5, 0.0, 1.0)
	_wet = move_toward(_wet, 1.0 if coolant > 0.0 else 0.0, delta / 30.0)
	oil = maxf(oil - oleak * delta / 130.0, 0.0)
	var on := 0.0 if dead else 1.0
	var cooling := (0.25 + clampf(speed / 20.0, 0.0, 1.0) * 0.75) * coolant
	var goal := clampf(0.35 + load * 0.25 * on + (1.0 - coolant) * (0.35 + load * 0.5) * on - cooling * 0.1, 0.2, 1.3)
	temp = move_toward(temp, goal, delta * (0.02 if goal > temp else 0.03))
	var hot := clampf((temp - 0.8) / 0.25, 0.0, 1.0)
	if not dead and (temp >= TEMP_DEAD or fire > 0.35 or fr >= 0.97):
		dead = true
		events.append(["aus", 1.0])
	health = 0.0 if dead else clampf(1.0 - 0.62 * fr - 0.1 * dmg.total, 0.22, 1.0) * (1.0 - 0.55 * hot) * lerpf(0.75, 1.0, smoothstep(0.0, 0.25, oil))
	if fire > 0.0:
		fire = minf(fire + delta / BURN_UP, 1.0)
		if fire >= 1.0:
			_full += delta
			burnt = minf(burnt + delta / 40.0, 1.0)
			if _may_blast and not blasted and _full > BLAST_AFTER:
				blasted = true
				if on_blast.is_valid():
					on_blast.call()
	elif hot > 0.9 and oil < 0.6 and dmg._rng.randf() < delta * 0.010:
		fire = 0.02
		_may_blast = dmg._rng.randf() < BLAST_ODDS
	stage = 4 if fire > 0.0 else (3 if dead else (2 if temp > TEMP_HOT else (1 if leak > 0.0 and coolant < COOLANT_LOW else 0)))
	_look(leak, hot)
	_fluids(delta, leak, oleak, speed)


func _look(leak: float, hot: float) -> void:
	# Kocht der Motor, treibt der Überdruck das Wasser aus dem Leck. Gerade dann, wenn die Meldung „Motor überhitzt“ erscheint, muss
	# es also kräftig dampfen. Vorher hing der Dampf nur am Leck und war bei leerem Kühler fast weg
	var boil := smoothstep(0.62, 0.90, temp) * smoothstep(0.0, 0.10, leak)
	steam = clampf(leak + 0.6 * boil, 0.0, 1.0) * _wet
	var power := flames()
	# weißer Dampf (Kühler) oder grauer Ölrauch. Brennt der Wagen, geht beides im schwarzen Qualm des Feuers unter;
	# ist er ausgebrannt, schwelt er noch eine Weile
	var amount := maxf((0.12 + 0.68 * steam) * smoothstep(0.0, 0.05, steam), hot) * (1.0 - smoothstep(0.03, 0.30, fire))
	amount = maxf(amount, 0.30 * smoothstep(60.0, 120.0, _full) * (1.0 - smoothstep(240.0, 300.0, _full)))
	if amount < 0.03:
		if _smoke != null and is_instance_valid(_smoke):
			_smoke.emitting = false
	else:
		if _smoke == null or not is_instance_valid(_smoke):
			_smoke = DamageFx.make_smoke(dmg.model, dmg.engine_point())
			_smoke.amount = 96                               # im Stand davon nur 58 %, siehe DamageFx.set_smoke
		_smoke.position = dmg.engine_point()
		var grey := clampf((1.0 - oil) * 1.2 + hot * 0.5 + burnt, 0.0, 1.0) * (1.0 - 0.7 * steam * (1.0 - burnt))
		# Bei 0,34 war die Fahne am stehenden Wagen vor hellem Himmel kaum zu sehen, obwohl der Kühler offen war
		DamageFx.set_smoke(_smoke, Color(0.86, 0.87, 0.88, lerpf(0.34, 0.56, steam)).lerp(Color(0.34, 0.34, 0.35, 0.50), grey), amount, true)
	if fire > 0.0:
		var mark := dmg.front + dmg.total + float(dmg.parts.has(1) and bool(dmg.parts[1]["gone"]))
		if _fire == null or not is_instance_valid(_fire):
			_fire = DamageFx.make_fire(dmg.model, dmg.engine_point())
			_mark = -1.0
		if absf(mark - _mark) > 0.001:                       # nach jedem weiteren Treffer liegen die Spalte anders
			_mark = mark
			DamageFx.place_fire(_fire, dmg.engine_point(), dmg.fire_gaps())
		DamageFx.set_fire(_fire, power, _t)
	dmg.set_burn(maxf(burnt, smoothstep(0.25, 1.0, fire) * 0.35))


func _fluids(delta: float, leak: float, oleak: float, speed: float) -> void:
	_drip -= delta * (1.0 + speed * 0.35)
	if _drip > 0.0 or (leak <= 0.0 and oleak <= 0.0):
		return
	_drip = 0.45
	var r := dmg._rng
	var at := dmg.model.global_transform * (dmg.engine_point() + Vector3(r.randf_range(-0.35, 0.35), -0.2, r.randf_range(-0.3, 0.3)))
	var fx := DamageFx.of(dmg.car)
	if leak > 0.0 and coolant > 0.0:
		fx.drip(at, r.randf_range(0.10, 0.26) if speed > 1.0 else r.randf_range(0.18, 0.55), 0.0)
	if oleak > 0.0 and oil > 0.0 and r.randf() < 0.5:
		fx.drip(at + Vector3(r.randf_range(-0.1, 0.1), 0, 0.25), r.randf_range(0.06, 0.20), 1.0)


## Funken an nackter Felge oder schleifendem Achsstummel. k = Rad, contact = Aufstandspunkt
func wheel_sparks(delta: float, k: String, contact: Vector3, vel: Vector3) -> void:
	if (float(tyre[k]) < 1.0 and not bool(dmg.wheel_lost[k])) or vel.length() < 5.0:
		return
	_spark_t -= delta
	if _spark_t > 0.0:
		return
	_spark_t = 0.07
	DamageFx.of(dmg.car).sparks(contact, -vel.normalized() + Vector3.UP * 0.35, clampf(vel.length() / 40.0, 0.08, 0.5), vel)


## Haftung eines Rads 0..1
func grip(k: String) -> float:
	return (1.0 - 0.25 * float(dmg.wheel_dmg[k])) * (1.0 - 0.42 * float(tyre[k]))
