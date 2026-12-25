class_name DamageSound
extends RefCounted
## Klänge rund um Unfälle, räumlich am Ort des Geschehens. Einzelklänge kommen aus einem festen Vorrat an Abspielern
## (der älteste wird übernommen), Dauergeräusche hängen am jeweiligen Wagen und entstehen erst, wenn sie gebraucht werden.

const POOL := 10
const KINDS := {
	"schwer": ["impact/impact_heavy_", 4], "leicht": ["impact/impact_light_", 4], "dumpf": ["impact/bump_", 3],
	"glas": ["impact/glass_break_", 2],
}

static var _pool: Array[AudioStreamPlayer3D] = []
static var _next := 0
static var _cache := {}


static func clear() -> void:
	_pool.clear()
	_cache.clear()
	_next = 0


static func _stream(path: String) -> AudioStream:
	if not _cache.has(path):
		_cache[path] = load(path) if ResourceLoader.exists(path) else null
	return _cache[path]


## Alle Klänge und die Abspieler vorab anlegen
static func warm(host: Node3D) -> void:
	for k in KINDS:
		for i in int(KINDS[k][1]):
			_stream("res://assets/audio/%s%d.ogg" % [KINDS[k][0], i + 1])
	for n in ["scrape", "flat", "hiss", "fire", "rattle", "exhaust", "gear"]:
		_stream("res://assets/audio/damage/%s_loop.wav" % n)
	DamageGauge.warm()
	_fill(host)


static func _fill(host: Node3D) -> void:
	if not _pool.is_empty() and is_instance_valid(_pool[0]):
		return
	_pool.clear()
	for i in POOL:
		var n := AudioStreamPlayer3D.new()
		n.bus = GameSettings.VEHICLE_BUS
		n.unit_size = 7.0
		n.max_distance = 160.0
		n.attenuation_filter_cutoff_hz = 9000.0
		host.add_child(n)
		_pool.append(n)


## Einzelklang. host = Knoten, unter dem die Abspieler hängen (DamageFx)
static func shot(host: Node3D, kind: String, at: Vector3, vol: float, pitch := 1.0) -> void:
	_fill(host)
	var k: Array = KINDS[kind]
	var st := _stream("res://assets/audio/%s%d.ogg" % [k[0], 1 + randi() % int(k[1])])
	if st == null:
		return
	var p := _pool[_next]
	_next = (_next + 1) % POOL
	p.stream = st
	p.volume_db = linear_to_db(clampf(vol, 0.001, 1.5))
	p.pitch_scale = pitch
	p.global_position = at
	p.play()


var _loops := {}                       # Name -> [Abspieler, Lautstärke jetzt]


## Dauergeräusch auf eine Lautstärke zuführen; bei 0 hält der Abspieler an
func loop(host: Node3D, name: String, at: Vector3, vol: float, pitch: float, delta: float) -> void:
	if not _loops.has(name):
		if vol <= 0.001:
			return
		var st := _stream("res://assets/audio/damage/%s_loop.wav" % name) as AudioStreamWAV
		if st == null:
			return
		st.loop_mode = AudioStreamWAV.LOOP_FORWARD
		st.loop_begin = 0
		st.loop_end = int(st.get_length() * st.mix_rate)
		var p := AudioStreamPlayer3D.new()
		p.stream = st
		p.bus = GameSettings.VEHICLE_BUS
		p.unit_size = 5.0
		p.max_distance = 90.0
		p.volume_db = -60.0
		host.add_child(p)
		_loops[name] = [p, 0.0]
	var e: Array = _loops[name]
	var pl: AudioStreamPlayer3D = e[0]
	e[1] = move_toward(float(e[1]), vol, delta * (6.0 if vol > float(e[1]) else 3.0))
	if float(e[1]) <= 0.001:
		if pl.playing:
			pl.stop()
		return
	pl.position = at
	pl.volume_db = linear_to_db(float(e[1]))
	pl.pitch_scale = clampf(pitch, 0.3, 3.0)
	if not pl.playing:
		pl.play(randf() * pl.stream.get_length())


func stop() -> void:
	for k in _loops:
		var p: AudioStreamPlayer3D = _loops[k][0]
		if is_instance_valid(p):
			p.queue_free()
	_loops.clear()
