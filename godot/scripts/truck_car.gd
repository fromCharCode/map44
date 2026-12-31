class_name TruckCar
extends AICar
## Lkw im Fließverkehr: Verteiler und Sattelzug. Er fährt wie jeder andere Wagen nach dem Verkehrsfluss, nur träger, mit mehr
## Abstand und mit Schleppkurve. Der Auflieger heißt im Modell "Rear", sein Ursprung liegt im Drehpunkt. Fahrereigenart und
## Wegewahl stehen in TrafficFlow und MotorwayFlow.

const SWING := 0.7             # so weit holt ein langes Fahrzeug höchstens aus (m): bleibt bei 3,25 m Streifen knapp im eigenen

var rear: Node3D
var rear_yaw := 0.0            # Knickwinkel (rad)
var rear_len := 5.6            # Drehpunkt -> Achse des Nachläufers
var joint_z := 2.4             # Drehpunkt hinter dem Ursprung (lokales +Z)
const BEND := 1.2              # stärkster Knick (rad), ein Sattelzug knickt beim Rangieren bis etwa 70 Grad
var rear_shape: CollisionShape3D
var hold_t := 0.0              # steht nach einem Zusammenstoß noch so lange
var _man := {}
var _rear_shape_xf := Transform3D.IDENTITY
var _tail := Vector3.INF       # Achse des Nachläufers in der Welt
var _swing_y := 0.0


func _configure() -> void:
	_man = _manifest()
	if _man.is_empty():
		return
	length = float(_man.get("length", length))
	var bmin: Array = _man.get("bbox_min", [-1.3, 0.0, -length * 0.5])
	var bmax: Array = _man.get("bbox_max", [1.3, 3.0, length * 0.5])
	front_ext = -float(bmin[2])
	rear_ext = float(bmax[2])
	width = float(_man.get("width", 2.55))
	var ax: Dictionary = _man.get("axle_z", {})
	axle_f = -float(ax.get("front", -2.92))
	axle_r = float(ax.get("middle", ax.get("rear", 2.92)))
	if _man.has("joint_to_rear_axle"):
		rear_len = float(_man["joint_to_rear_axle"])
	if _man.has("joint_z"):
		joint_z = float(_man["joint_z"])
	_box_size = Vector3(width - 0.1, float(_man.get("height", 3.05)) - 0.45, length)
	rear = model_root.find_child("Rear", true, false) as Node3D
	if rear != null:
		joint_z = rear.position.z


func _make_shapes() -> void:
	if not _man.has("joint_z"):
		super._make_shapes()
		return
	# Vorderwagen fest, die Box des Nachläufers knickt im Gelenk mit. Beim Sattelzug endet die Zugmaschine schon hinter dem
	# Fahrerhaus, und der Auflieger ragt über den Zapfen nach vorn (Maß ab Zapfen, negativ)
	var h := _box_size.y
	var front_end := float(_man.get("cab_end_z", joint_z))
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(_box_size.x, h, front_end + front_ext)
	cs.shape = bs
	cs.position = Vector3(0, 0.35 + h * 0.5, (front_end - front_ext) * 0.5)
	add_child(cs)
	var a := float(_man.get("trailer_front_z", 0.1))
	var b := rear_ext - joint_z
	rear_shape = CollisionShape3D.new()
	var rb := BoxShape3D.new()
	rb.size = Vector3(_box_size.x, h, b - a)
	rear_shape.shape = rb
	_rear_shape_xf = Transform3D(Basis(), Vector3(0, 0.35 + h * 0.5, (a + b) * 0.5))
	rear_shape.transform = Transform3D(Basis(), Vector3(0, 0, joint_z)) * _rear_shape_xf
	add_child(rear_shape)


func _manifest() -> Dictionary:
	var p := CarModel.DIR + "MANIFEST.json"
	if not FileAccess.file_exists(p):
		return {}
	var j = JSON.parse_string(FileAccess.get_file_as_string(p))
	if j is Dictionary and j.has(model_file) and j[model_file] is Dictionary:
		return j[model_file]
	return {}


func player_impact(dv: Vector3, _w_y: float, at: Vector3 = Vector3.INF, n: Vector3 = Vector3.ZERO) -> void:
	# ab 10 t aufwärts: bleibt stehen statt zum Wrack zu werden, mit Beule und Warnblinker, nach schwerem Aufprall für länger
	_hazard_t = 5.0
	speed = 0.0
	hold_t = crash_hold(at, n, dv.length())


## Nach einem Unfall länger liegengeblieben: Dann gehört er nicht mehr zum Verkehrsfluss, sondern ist ein Hindernis, an dem
## die anderen vorbeifahren. Kurz vor der Weiterfahrt reiht er sich wieder ein.
func standing() -> bool:
	return hold_t > 8.0


## Steht außerhalb des Verkehrsflusses: Die Zeit läuft weiter, Warnblinker bleiben an (hold_t = INF: für immer)
func _hold(delta: float) -> bool:
	if slot >= 0 or hold_t <= 0.0 or wrecked:
		return false
	hold_t -= delta
	speed = 0.0
	_hazard_t = maxf(_hazard_t - delta, 0.0)
	_update_lights(delta)
	return true


func _place(delta: float) -> void:
	super(delta)
	if rear != null and not wrecked:
		_tow()


## Der Nachläufer zieht seine Achse dem Drehpunkt nach (Schleppkurve), so wie im Wagen selbst die Hinterachse der
## Vorderachse folgt. Gerechnet wird mit Orten statt mit Winkelgeschwindigkeiten: Das bleibt bei jeder Bildrate genau und
## setzt den Hebel von selbst an der Hinterachse an, nicht an der Fahrzeugmitte.
func _tow() -> void:
	var hx := pos.x + sin(heading) * joint_z
	var hz := pos.z + cos(heading) * joint_z
	var dx := hx - _tail.x
	var dz := hz - _tail.z
	var l := sqrt(dx * dx + dz * dz)
	if not (l > rear_len * 0.6 and l < rear_len * 1.6):
		# neu eingesetzt oder umgesetzt: gestreckt auf die Bahn stellen, die er gerade gefahren ist
		var p := _way_pt(way_s - (front_ext + joint_z + rear_len), _side - lane_shift)
		dx = hx - p.x
		dz = hz - p.z
		l = sqrt(dx * dx + dz * dz)
		if l < 1.0:
			dx = -sin(heading)
			dz = -cos(heading)
	rear_yaw = clampf(wrapf(atan2(-dx, -dz) - heading, -PI, PI), -BEND, BEND)
	var h := heading + rear_yaw
	_tail = Vector3(hx + sin(h) * rear_len, pos.y, hz + cos(h) * rear_len)
	rear.transform.basis = Basis(Vector3.UP, rear_yaw)
	if rear_shape != null:
		rear_shape.transform = Transform3D(Basis(Vector3.UP, rear_yaw), Vector3(0, 0, joint_z)) * _rear_shape_xf


## Ausholen: Die hinteren Achsen schneiden die Kurve, deshalb fährt die Vorderachse nach außen versetzt. Maß ist die
## Richtungsänderung der Bahn vom Heck bis wenige Meter voraus, der Versatz wächst nur mit dem gefahrenen Weg.
func _swing(delta: float) -> float:
	var reach := axle_f + axle_r + (rear_len if rear != null else 0.0)
	if reach < 4.0 or delta <= 0.0:
		return _swing_y
	_way_pt(way_s - (front_ext - axle_f) - reach)
	var t0 := _wt
	_way_pt(way_s - (front_ext - axle_f) + 5.0)
	var ang := t0.angle_to(_wt)                    # rechts positiv
	# Abrollmaß im stationären Kreis ist Radstand² / (2 Radius). In einer Ecke stellt sich davon gut die Hälfte ein
	var cut := (pow(axle_f + axle_r, 2.0) + (rear_len * rear_len if rear != null else 0.0)) / 24.0 * 0.6
	var want := -signf(ang) * minf(cut, SWING) * smoothstep(0.25, 1.1, absf(ang))
	_swing_y = move_toward(_swing_y, want, 0.11 * speed * delta)
	return _swing_y


func _take_driver(i: int) -> void:
	super(i)
	kind = Kind.TRUCK


func _drive(delta: float) -> void:
	if not _hold(delta):
		super(delta)


func _special_limit(delta: float) -> float:
	if hold_t > 0.0:
		hold_t -= delta
		return 0.0
	return super(delta)


func mass_kg() -> float:
	return 24000.0 if rear != null else 9500.0
