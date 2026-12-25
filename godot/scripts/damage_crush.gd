class_name DamageCrush
extends RefCounted
## Ein Aufprall als Vorgang statt als Augenblick: Die Karosserie gibt nach einem Kraft-Weg-Gesetz nach (Kraft je Meter
## Breite = A + B · Weg, Werte in der Größenordnung veröffentlichter Crashtest-Auswertungen), der Wagen fährt in dieser
## Zeit weiter in das Hindernis hinein. Ein Mast trifft nur wenige Spalten und dringt deshalb tiefer ein als eine Wand.

const LAW := {"front": [48e3, 520e3, 0.95], "rear": [45e3, 380e3, 0.80], "left": [26e3, 420e3, 0.42], "right": [26e3, 420e3, 0.42]}
const SPREAD := 0.24              # so viel Breite zieht das Blech neben einem schmalen Hindernis mit (m)
const E_BACK := 0.10              # Rückfederung

var side := "front"
var axis := Vector3.FORWARD       # Stoßachse im Wagen, zeigt nach innen
var gaps := PackedFloat32Array()  # Luft bis zum Hindernis je Spalte (INF = frei)
var du := 0.1
var depth := 0.0                  # vorausberechneter Endweg
var x := 0.0                      # bisheriger Weg
var t := 0.0
var done := false
var cp := Vector3.ZERO            # Angriffspunkt im Wagen
var n := Vector3.ZERO             # Welt: vom Hindernis zum Wagen
var mu := 0.45
var speed0 := 0.0                 # Annäherung beim ersten Kontakt (m/s)
var other: RigidBody3D            # beweglicher Gegner, sonst fest


static func force(p_side: String, p_gaps: PackedFloat32Array, p_du: float, px: float, hard := 1.0) -> float:
	var l: Array = LAW[p_side]
	var f := 0.0
	var hit := 0
	for g in p_gaps:
		if g < px:
			f += p_du * (float(l[0]) + float(l[1]) * (px - g)) * hard
			hit += 1
	if hit > 0 and hit * p_du < 0.9:
		f *= (hit * p_du + SPREAD) / (hit * p_du)
	return f


## Weg, nach dem die Bewegungsenergie aufgezehrt ist
static func predict(p_side: String, p_gaps: PackedFloat32Array, p_du: float, m_eff: float, v: float, hard := 1.0) -> float:
	var e := 0.5 * m_eff * v * v
	var c := 0.0
	var top: float = LAW[p_side][2]
	while c < top:
		c += 0.01
		e -= force(p_side, p_gaps, p_du, c, hard) * 0.01
		if e <= 0.0:
			break
	return c


## Trägheit um die Hochachse. „inertia“ ist null, solange sie niemand setzt, Godot rechnet dann intern mit dem Wert der Form.
## Ein Stoß genau durch die Mitte ergäbe damit 0/0 und eine ungültige Lage
static func yaw_inertia(b: RigidBody3D) -> float:
	return b.inertia.y if b.inertia.y > 0.0 else b.mass * 2.05


## Ein Physikschritt. Ändert die Geschwindigkeit des Wagens (und des Gegners), Rückgabe: Kraft in N
func step(body: RigidBody3D, dt: float) -> float:
	t += dt
	var com := body.global_transform * body.center_of_mass
	var p := body.global_transform * cp
	var r := p - com
	r.y *= 0.2                                  # die Kraft greift am Längsträger an, sonst bäumt sich der Wagen auf
	var v := body.linear_velocity + body.angular_velocity.cross(r)
	if other != null and is_instance_valid(other):
		v -= other.linear_velocity
	var vn := -v.dot(n)
	if vn <= 0.05 or t > 0.45 or x >= depth + 0.12:
		done = true
		return 0.0
	x += vn * dt
	var iy := yaw_inertia(body)
	var k := r.cross(n).y
	var inv := 1.0 / body.mass + k * k / iy
	if other != null and is_instance_valid(other):
		inv += 1.0 / other.mass
	var f := force(side, gaps, du, x)
	if x > depth:
		f *= 1.0 + (x - depth) * 40.0             # Rest der Energie schluckt der steife Kern
	var j := minf(f * dt, vn * (1.0 + E_BACK) / inv)
	if j >= vn / inv:
		done = true
	var tang := v + n * vn
	tang.y = 0.0
	var imp := n * j
	if tang.length() > 0.2:
		imp -= tang.normalized() * minf(mu * j, tang.length() / inv * 0.5)
	body.linear_velocity += imp / body.mass
	body.angular_velocity.y += r.cross(imp).y / iy
	if other != null and is_instance_valid(other):
		other.linear_velocity -= imp / other.mass
	return f
