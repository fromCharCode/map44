class_name DamageGauge
extends RefCounted
## Motortemperatur als schmaler Balken unter dem Schadensbalken im HUD. Er erscheint erst, wenn Kühlmittel fehlt, ein heiler
## Wagen zeigt nichts Neues. Ab DamageMech.TEMP_HOT wird er rot und blinkt, dazu ertönt höchstens dreimal ein leiser Warnton.
## Hält man an, kühlt der Motor ab und der Balken sinkt sichtbar: Das zeigt ohne Worte, was hilft.
## hud.gd ruft show() beim Zeichnen auf. Ist das HUD ausgeblendet oder das Spiel angehalten, bleibt damit auch der Ton aus.

const SIZE := Vector2(120.0, 7.0)               # wie der Schadensbalken in hud.gd, ebenso Farben und Schrift
const GREEN := Color(0.4, 0.9, 0.4)
const RED := Color(1.0, 0.25, 0.15)
const DROP := 27.0                              # Abstand unter dem Schadensbalken, dazwischen steht die Beschriftung
const COLD := 0.30                              # Temperatur am linken Rand, rechts liegt DamageMech.TEMP_DEAD
const BEEPS := 3                                # je Schaden, erst repair() zählt neu
const RATE := 22050

static var _tone: AudioStreamWAV
static var _player: AudioStreamPlayer
static var _sec := 0


## Länge des Balkens 0..1
static func fill(temp: float) -> float:
	return clampf((temp - COLD) / (DamageMech.TEMP_DEAD - COLD), 0.0, 1.0)


## Farbe zur Temperatur. t = Zeit (s) für das Blinken, einmal je Sekunde und weich, am hellsten zur vollen Sekunde
static func tint(temp: float, t: float) -> Color:
	var c := GREEN.lerp(RED, smoothstep(0.5, DamageMech.TEMP_HOT, temp))
	if temp > DamageMech.TEMP_HOT:
		c.a = 0.70 + 0.30 * cos(TAU * t)
	return c


## hud = Hud (für _text), at = linke obere Ecke des Schadensbalkens
static func show(hud, at: Vector2, car: PlayerCar) -> void:
	var m := car.damage.mech
	if m.coolant >= 1.0:
		return
	warm()
	var t := m._t                                   # Uhr des Schadens, sie steht in der Pause still
	var p := at + Vector2(0.0, DROP)
	hud.draw_rect(Rect2(p, SIZE), Color(0, 0, 0, 0.5))
	hud.draw_rect(Rect2(p, Vector2(SIZE.x * fill(m.temp), SIZE.y)), tint(m.temp, t))
	hud._text("Motortemperatur", p + Vector2(SIZE.x * 0.5, -4.0), 13, Color(1, 1, 1, 0.75), true)
	# der Ton fällt auf den hellsten Augenblick des Blinkens
	var s := int(t)
	if s != _sec and m.temp > DamageMech.TEMP_HOT and not m.dead and m.beeps < BEEPS:
		m.beeps += 1
		_play(hud)
	_sec = s


## Ton vorab berechnen (rund 0,7 ms). DamageSound.warm() erledigt das beim Laden, show() nur, falls das ausblieb
static func warm() -> void:
	if _tone == null:
		_tone = _chime()


static func _play(hud: Node) -> void:
	if _player == null or not is_instance_valid(_player):
		_player = AudioStreamPlayer.new()
		_player.bus = GameSettings.VEHICLE_BUS      # folgt dem Regler für Fahrzeuggeräusche und der Stummschaltung
		_player.stream = _tone
		hud.add_child(_player)
	_player.play()


## Kurzer, abklingender Gong aus zwei Sinustönen, selbst berechnet. So braucht er weder Datei noch Import
static func _chime() -> AudioStreamWAV:
	var n := int(RATE * 0.32)
	var d := PackedByteArray()
	d.resize(n * 2)
	for i in n:
		var t := float(i) / RATE
		var env := minf(t / 0.004, 1.0) * exp(-t * 11.0) * minf((n - i) / 300.0, 1.0)
		d.encode_s16(i * 2, int(32767.0 * 0.30 * env * (sin(TAU * 880.0 * t) + 0.35 * sin(TAU * 1760.0 * t))))
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = RATE
	w.data = d
	return w
