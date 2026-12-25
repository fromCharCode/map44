class_name BikeRider
extends SkeletonModifier3D
## Hält die Hände beim Lenken an den Griffen. Die Bewegungen des Modells (Ride, Coast, Stand) gelten für geraden Lenker; dreht sich
## die Gabel, wandern die Griffe um bis zu 13 cm. Der Brustkorb dreht dann ein Stück mit, die Arme werden neu gebeugt.

const FOLLOW := 0.55             # Anteil der Lenkerdrehung, den der Oberkörper mitmacht

var steer := 0.0                 # Lenkeinschlag (rad), positiv nach links
var origin := Vector3.ZERO       # Punkt und Richtung der Lenkachse im Modell
var axis := Vector3.UP
var _arm: Array = []             # je Seite [Oberarm, Unterarm, Hand]
var _chest := -1
var _spine := -1


func _find(sk: Skeleton3D) -> bool:
	if _arm.is_empty():
		_chest = sk.find_bone("Chest")
		_spine = sk.find_bone("Spine1")
		for sd: String in ["L", "R"]:
			_arm.append([sk.find_bone("UpperArm_" + sd), sk.find_bone("LowerArm_" + sd), sk.find_bone("Hand_" + sd)])
	return _chest >= 0 and _spine >= 0 and int(_arm[0][2]) >= 0 and int(_arm[1][2]) >= 0


func _process_modification_with_delta(_delta: float) -> void:
	var sk := get_skeleton()
	if sk == null or absf(steer) < 0.004 or not _find(sk):
		return
	var turn := Basis(axis, steer)
	var move := Transform3D(turn, origin - turn * origin)
	var goal: Array[Transform3D] = []
	var bones: Array[Vector2] = []                       # Längen von Ober- und Unterarm
	for a: Array in _arm:
		var h := sk.get_bone_global_pose(a[2])
		var s := sk.get_bone_global_pose(a[0]).origin
		var e := sk.get_bone_global_pose(a[1]).origin
		goal.append(move * h)
		bones.append(Vector2(s.distance_to(e), e.distance_to(h.origin)))
	var c := sk.get_bone_global_pose(_chest)
	c.basis = Basis(Vector3.UP, steer * FOLLOW) * c.basis
	sk.set_bone_global_pose(_chest, c)
	# Reicht der äußere Arm nicht, beugt sich der Rumpf vor
	var lack := 0.0
	for i in 2:
		lack = maxf(lack, sk.get_bone_global_pose(_arm[i][0]).origin.distance_to(goal[i].origin) - 0.995 * (bones[i].x + bones[i].y))
	if lack > 0.0:
		var p := sk.get_bone_global_pose(_spine)
		p.basis = Basis(Vector3.RIGHT, -minf(lack / 0.36, 0.30)) * p.basis
		sk.set_bone_global_pose(_spine, p)
	for i in 2:
		_reach(sk, _arm[i], bones[i], goal[i])


## Arm so beugen, dass die Hand die Lage h erreicht. Der Ellbogen bleibt auf der Seite, auf der er war.
func _reach(sk: Skeleton3D, b: Array, l: Vector2, h: Transform3D) -> void:
	var up := sk.get_bone_global_pose(b[0])
	var lo := sk.get_bone_global_pose(b[1])
	var v := h.origin - up.origin
	var d := minf(v.length(), 0.9995 * (l.x + l.y))
	var u := v.normalized()
	var x := (l.x * l.x - l.y * l.y + d * d) / (2.0 * d)
	var side := (lo.origin - up.origin).slide(u)
	if side.length_squared() < 1e-8:
		side = Vector3.DOWN.slide(u)
	var elbow := up.origin + u * x + side.normalized() * sqrt(maxf(l.x * l.x - x * x, 0.0))
	var hand0 := sk.get_bone_global_pose(b[2]).origin
	up.basis = Basis(Quaternion((lo.origin - up.origin).normalized(), (elbow - up.origin).normalized())) * up.basis
	var low := Transform3D(Basis(Quaternion((hand0 - lo.origin).normalized(), (up.origin + u * d - elbow).normalized())) * lo.basis, elbow)
	sk.set_bone_global_pose(b[0], up)
	sk.set_bone_global_pose(b[1], low)
	sk.set_bone_global_pose(b[2], Transform3D(h.basis, up.origin + u * d))
