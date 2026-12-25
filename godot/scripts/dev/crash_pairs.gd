extends RefCounted
## Paarvergleich der Bildzeit (Entwickler), im Studio (damage_cost.gd) und in der Stadt. Die Wagen jeder Gruppe stehen am selben Ort,
## gezeichnet wird immer nur eine. Zwischen den Gruppen wird alle paar Bilder gewechselt: Der Rechner ist selten frei, seine
## Schwankungen treffen so alle Gruppen gleich und fallen im Unterschied je Runde heraus

## Brände: Zahl der brennenden Wagen, dahinter, was am ersten fehlt: s sein Schatten, l sein Licht samt Schatten, q der Qualm
const FIRES := ["neu", "brand1", "brand1s", "brand1l", "brand1q", "brand2", "brand4"]

var main: Node
var out := ""                            # Ordner für je ein Bild der Zustände
var latest := 1 << 40                    # Uhrzeit des Programms (ms), zu der eine Messung spätestens endet
var lines := PackedStringArray()
var broken := false


func _init(p_main: Node) -> void:
	main = p_main


func say(t: String) -> void:
	print(t)
	lines.append(t)


## In der Stadt: vier beschädigte gegen vier heile Wagen nah und fern, dann Brände. secs je Messung
func city(secs: float) -> String:
	await group("neu")
	await group("heil")
	heal()
	var vp := main.get_viewport()
	var mode := vp.scaling_3d_mode
	var size := vp.scaling_3d_scale
	for sight in ["alle", "fern"]:
		show("neu")
		say(await CrashScene.view(main, sight))
		say(await CrashScene._load_up(main, sight))
		await pairs(["heil", "neu"], secs, sight)
	CrashScene._cars = cars["neu"]
	show("neu")
	say(await CrashScene.fire(main, 4))
	say(await CrashScene.view(main, "alle"))
	await pairs(FIRES, secs * 1.6, "alle")
	vp.scaling_3d_mode = mode
	vp.scaling_3d_scale = size
	for w: Node in cars["neu"] + cars["heil"] + bits["neu"]:
		if is_instance_valid(w):
			w.queue_free()
	await CrashScene.clear(main)
	return "\n".join(lines)


func heal() -> void:
	for w: DamageWreck in cars["heil"]:
		w.damage.repair()                        # räumt auch die Teile dieser Wagen weg
	bits["heil"] = []


var cars := {}                           # Gruppe -> vier Wagen
var bits := {}                           # Gruppe -> abgefallene Teile


func group(nm: String) -> void:
	CrashScene._cars = []
	var had := DamageDebris.list.size()
	say(nm + ": " + await CrashScene.cars(main))
	await CrashScene._wait(main, 1.5)
	cars[nm] = CrashScene._cars
	bits[nm] = []
	for e: Array in DamageDebris.list.slice(had):
		bits[nm].append(e[0])
	if nm != "heil":
		DamageDebris.list.resize(had)            # aus der Liste, sonst räumt die Obergrenze sie weg, sobald die nächste Gruppe Teile verliert
	for w: RigidBody3D in cars[nm] + bits[nm]:
		w.freeze = true
		w.collision_layer = 0
		w.collision_mask = 0
		w.visible = false


func show(state: String) -> void:
	var fires := int(state.trim_prefix("brand").left(1)) if state.begins_with("brand") else 0
	var nm := "neu" if state.begins_with("brand") else state
	for g: String in cars:
		for w in cars[g] + bits[g]:
			if not is_instance_valid(w):
				say("ABBRUCH: In Gruppe %s fehlt ein Wagen oder Teil" % g)
				broken = true
				return
			w.visible = g == nm
	for i in 4:
		var f: Node3D = cars["neu"][i].damage.mech._fire
		if f != null and is_instance_valid(f):
			f.visible = i < fires
			# set_fire() stellt Sichtbarkeit und Schatten des Lichts in jedem Bild selbst, deshalb hier über Maske und Entfernung
			var l := f.get_node("Schein") as OmniLight3D
			l.shadow_caster_mask = 0 if state.ends_with("s") else 0xFFFFFFFF
			l.distance_fade_begin = 0.0 if state.ends_with("l") else 90.0
			l.distance_fade_length = 0.1 if state.ends_with("l") else 30.0
			(f.get_node("Qualm") as Node3D).visible = not state.ends_with("q")


## Alle Zustände reihum, je Runde in anderer Reihenfolge. Nach jedem Wechsel zählen die ersten Bilder nicht, sie enthalten noch den
## vorigen Zustand. Ausgabe: Unterschied zum ersten Zustand als Mittel über alle Runden mit Standardfehler
func pairs(states: Array, secs: float, sight: String) -> void:
	const SKIP := 4
	const TAKE := 8
	var vp := main.get_viewport()
	var cap := Engine.max_fps
	var sync := DisplayServer.window_get_vsync_mode()
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)        # sonst rastet die Bildzeit auf Vielfache des Bildschirmtakts ein
	var ms := {}
	var info := {}
	for s: String in states:
		ms[s] = PackedFloat32Array()
	var until := 0
	var hidden := 0
	var turn := -2                               # zwei Runden zum Einschwingen: erste Zeichnung, Pipelines
	while until == 0 or Time.get_ticks_msec() < until:
		var order := states.duplicate()
		order.shuffle()
		for s: String in order:
			show(s)
			if broken:
				return
			for i in SKIP:
				await main.get_tree().process_frame
			var t := Time.get_ticks_usec()
			for i in TAKE:
				await main.get_tree().process_frame
				hidden += int(not DisplayServer.window_can_draw())
			if turn >= 0:
				ms[s].append((Time.get_ticks_usec() - t) / 1000.0 / TAKE)
			if turn == 0:
				var part := PackedStringArray()
				for kind in [Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_TYPE_SHADOW]:
					part.append("%d Aufrufe, %.3f Mio. Dreiecke" % [vp.get_render_info(kind, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME),
						vp.get_render_info(kind, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME) / 1e6])
				info[s] = "sichtbar %s, Schatten %s" % [part[0], part[1]]
				if out != "":
					vp.get_texture().get_image().save_jpg("%s/kosten_%s_%s.jpg" % [out, sight, s], 0.88)
		turn += 1
		if turn == 0:
			until = mini(Time.get_ticks_msec() + int(secs * 1000.0), latest)
	Engine.max_fps = cap
	DisplayServer.window_set_vsync_mode(sync)
	if turn < 3:
		say("PAARE %s: NICHT verwertbar, nach %d ms nur %d Runden. Beim ersten Lauf nach einer Shaderänderung übersetzt Metal lange" % [sight, Time.get_ticks_msec(), maxi(turn, 0)])
		return
	for s: String in states:
		var d := PackedFloat32Array()
		for i in ms[s].size():
			d.append(ms[s][i] - ms[states[0]][i])
		var all := ms[s].duplicate() as PackedFloat32Array
		all.sort()
		d.sort()
		var cut := d.size() / 10                 # je zehn Prozent an beiden Enden: Aussetzer durch andere Programme
		var mean := 0.0
		var n := d.size() - 2 * cut
		for i in range(cut, d.size() - cut):
			mean += d[i] / n
		var sq := 0.0
		for v in d:                              # gestutztes Mittel: Streuung mit auf die Grenzen gezogenen Randwerten
			var c := clampf(v, d[cut], d[d.size() - 1 - cut])
			sq += (c - mean) * (c - mean) / (d.size() - 1)
		var err := sqrt(sq) / (0.8 * sqrt(float(d.size())))
		say("PAARE %s %-7s Bild im Median %.2f ms, gegen %s %+.2f ms, Standardfehler %.2f, %d Runden, %s" % [sight, s, all[all.size() / 2], states[0], mean, err, d.size(), info.get(s, "")])
	say("PAARE %s: %s" % [sight, "NICHT verwertbar, Fenster war in %d Bildern verdeckt" % hidden if hidden > 0 else "Fenster war immer sichtbar"])
