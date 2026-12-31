class_name MiniMap
extends Control
## Minimap (Luftbild, nach Fahrtrichtung gedreht) oder große Karte (M).

var car: PlayerCar
var walker: Walker = null          # gesetzt, solange jemand zu Fuß unterwegs ist
var traffic: Traffic
var world: World
var big := false

const SMALL := 220.0
const RANGE_SMALL := 260.0     # Meter Kantenlänge
const PX_PER_M := 2.048


const DOT_T := 1.0 / 15.0      # so oft werden die Fahrzeugpunkte neu gesetzt: In der Zeit rückt keiner weiter als zwei Bildpunkte

var _map: Node2D               # Luftbild in Kartenmetern, je Bild wird nur seine Lage gesetzt
var _dots: Node2D              # Fahrzeuge in Kartenmetern
var _top: Control              # Pfeil, abgestelltes Taxi, Rahmen
var _shown_tex: Array = []
var _shown_top: Array = []
var _dot_t := 0.0
var _sc := 1.0


func _ready() -> void:
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_map = Node2D.new()
	_dots = Node2D.new()
	_top = Control.new()
	_top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for n: CanvasItem in [_map, _dots, _top]:
		add_child(n)
	_map.draw.connect(_draw_map)
	_dots.draw.connect(_draw_dots)
	_top.draw.connect(_draw_top)


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	var vp := get_viewport_rect().size
	var was := size
	if big:
		var s := minf(vp.x, vp.y) * 0.82
		size = Vector2(s, s)
		position = (vp - size) * 0.5
	else:
		size = Vector2(SMALL, SMALL)
		position = Vector2(24.0, vp.y - SMALL - 24.0)
	if size != was:
		queue_redraw()
	if car == null or world == null:
		return
	# Karte und Punkte liegen in Metern, Lage und Drehung setzt eine einzige Verschiebung
	_sc = size.x / (3500.0 if big else RANGE_SMALL)
	var cp := walker.global_position if walker else car.global_position
	var car_yaw := atan2(car.global_transform.basis.z.x, car.global_transform.basis.z.z)
	var yaw := walker.cam_yaw if walker else car_yaw
	var rot := 0.0 if big else yaw
	var x := Transform2D(rot, Vector2(_sc, _sc), 0.0, Vector2.ZERO)
	x.origin = size * 0.5 - x.basis_xform(Vector2(cp.x, cp.z))
	_map.transform = x
	_dots.transform = x
	var tex: Array = []
	for t: Tile in world.tiles.values():
		if t.terrain != null and t.terrain.ortho_tex != null:
			tex.append([t.terrain.ortho_tex, Vector2(t.terrain.center.x - 1000.0, t.terrain.center.y - 1000.0)])
	if tex != _shown_tex:
		_shown_tex = tex
		_map.queue_redraw()
	_dot_t += delta
	if _dot_t >= DOT_T:
		_dot_t = 0.0
		_dots.queue_redraw()
	# Pfeil und abgestelltes Taxi
	var off := Vector2.INF
	if walker:
		off = (Vector2(car.global_position.x - cp.x, car.global_position.z - cp.z) * _sc).rotated(rot)
	# Die Bildschirmdrehung läuft im Uhrzeigersinn, der Kurs dagegen: ohne Minus zeigte der Pfeil auf der großen Karte nach Osten statt Westen
	var h := 0.0 if not big else (-walker.facing() if walker else -car_yaw)
	if walker and not big:
		h = yaw - walker.facing()
	var top: Array = [size, snappedf(h, 0.005), off.snappedf(0.25) if walker else off, snappedf(rot - car_yaw, 0.005) if walker else 0.0]
	if top != _shown_top:
		_shown_top = top
		_top.size = size
		_top.queue_redraw()


func _draw() -> void:
	if car != null and world != null:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.06, 0.08, 1.0))


func _draw_map() -> void:
	for e: Array in _shown_tex:
		_map.draw_texture_rect(e[0], Rect2(e[1], Vector2(2000.0, 2000.0)), false, Color(1, 1, 1, 0.96))


func _draw_dots() -> void:
	if traffic and car:
		var cp := walker.global_position if walker else car.global_position
		traffic.draw_dots(_dots, cp, _sc, Color(1.0, 0.8, 0.2))       # Verkehr: auch die fernen Fahrzeuge


func _draw_top() -> void:
	if _shown_top.is_empty():
		return
	var me := size * 0.5
	var h: float = _shown_top[1]
	var o: Vector2 = _shown_top[2]
	if o != Vector2.INF:
		# abgestelltes Taxi: gelber Wagen, außerhalb des Ausschnitts am Rand
		var lim := size.x * 0.5 - 10.0
		var far := maxf(absf(o.x), absf(o.y)) > lim
		if far:
			o *= lim / maxf(absf(o.x), absf(o.y))
		_top.draw_set_transform(me + o, 0.0 if far else float(_shown_top[3]))
		_top.draw_rect(Rect2(-5.0, -8.0, 10.0, 16.0), Color(1.0, 0.82, 0.1))
		_top.draw_rect(Rect2(-5.0, -8.0, 10.0, 16.0), Color(0.1, 0.1, 0.1), false, 1.5)
		_top.draw_set_transform_matrix(Transform2D.IDENTITY)
	var pts := PackedVector2Array([me + Vector2(0, -10).rotated(h), me + Vector2(7, 8).rotated(h), me + Vector2(0, 3).rotated(h), me + Vector2(-7, 8).rotated(h)])
	_top.draw_colored_polygon(pts, Color(0.2, 0.7, 1.0))
	pts.append(pts[0])
	_top.draw_polyline(pts, Color.WHITE, 1.5)
	_top.draw_rect(Rect2(Vector2.ZERO, size), Color(1, 1, 1, 0.35), false, 2.0)
