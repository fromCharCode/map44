extends RefCounted
## Verteilt Rechenarbeit des Kachelbaus auf den Arbeiterpool. Nur für reine Datenarbeit: Knoten, Netze und Physikkörper
## legt weiterhin allein der Kachel-Thread an. Die Aufträge laufen mit niedriger Priorität, der Bildaufbau geht vor.
## Ausnahme ist der Bau auf dem Hauptthread (World.load_now): Für niedrige Priorität gibt es nur wenige Plätze, und die
## können mit Aufträgen belegt sein, die ihrerseits auf den Hauptthread warten (tree_lod.gd baut dort Netze).
## Damit das Ergebnis nicht vom Zufall abhängt, schreibt jedes Paket in einen eigenen Bereich, zusammengesetzt wird in fester
## Reihenfolge.
## Godot 4.7 trägt beim ersten Durchlauf einer Rechenstelle ohne feste Typen (a + b) die passende Rechenfunktion in den Code ein.
## Laufen mehrere Fäden dieselbe Stelle zum ersten Mal gleichzeitig an, liest einer davon einen halben Eintrag und das Programm
## stürzt ab. Jede Art von Auftrag läuft deshalb zuerst WARM lang auf dem aufrufenden Faden, erst der Rest wird verteilt. Das
## geschieht einmal je Programmlauf. Die Art ist der Name der Funktion, Lambdas an den Aufrufstellen brauchen also einen Namen.

const PAKETE := 32                  # deutlich mehr als Plätze: Die Pakete sind sehr verschieden teuer
const WARM := 60000                 # Mikrosekunden

static var _gelaufen := {}          # Art -> bisherige Laufzeit auf einem Faden
static var _sperre := Mutex.new()   # nur für den Zugriff auf _gelaufen, darunter wird nie gewartet


static func run(n: int, f: Callable, art: String = "") -> void:
	## f(i) für i = 0 bis n - 1, wartet auf alle
	var name := art if art != "" else String(f.get_method())
	var ab := 0
	var bisher := _stand(name)
	if bisher < WARM:
		var t0 := Time.get_ticks_usec()
		while ab < n and bisher + Time.get_ticks_usec() - t0 < WARM:
			f.call(ab)
			ab += 1
		_merken(name, bisher + Time.get_ticks_usec() - t0)
	if ab < n:
		wait(_verteilen(n - ab, f if ab == 0 else _versetzt.bind(f, ab)))


static func start(n: int, f: Callable) -> int:
	## Wie run, ohne zu warten. Beim ersten Mal ist die Arbeit bei der Rückkehr schon getan, dann ist die Rückgabe -1
	var name := String(f.get_method())
	if _stand(name) < WARM:
		for i in n:
			f.call(i)
		_merken(name, WARM)
		return -1
	return _verteilen(n, f)


static func wait(id: int) -> void:
	if id >= 0:
		WorkerThreadPool.wait_for_group_task_completion(id)


static func _verteilen(n: int, f: Callable) -> int:
	return WorkerThreadPool.add_group_task(f, n, n, OS.get_thread_caller_id() == OS.get_main_thread_id(), "Kachelbau")


static func _versetzt(i: int, f: Callable, ab: int) -> void:
	f.call(i + ab)


static func _stand(name: String) -> int:
	_sperre.lock()
	var t: int = _gelaufen.get(name, 0)
	_sperre.unlock()
	return t


static func _merken(name: String, t: int) -> void:
	_sperre.lock()
	_gelaufen[name] = t
	_sperre.unlock()


static func each(lst: Array, f: Callable) -> void:
	## f(eintrag, i) für alle Einträge, in zusammenhängenden Paketen
	var m := lst.size()
	run(mini(PAKETE, m), func(t: int) -> void:
		for i in range(m * t / mini(PAKETE, m), m * (t + 1) / mini(PAKETE, m)):
			f.call(lst[i], i), "je_" + f.get_method())


static func collect(lst: Array, f: Callable) -> Array:
	## f(eintrag, ausgabe) hängt an eine Ausgabeliste an; die Listen der Pakete werden in der Reihenfolge der Einträge verbunden
	var m := lst.size()
	var k := mini(PAKETE, m)
	var teile: Array = []
	teile.resize(k)
	run(k, func(t: int) -> void:
		var out: Array = []
		for i in range(m * t / k, m * (t + 1) / k):
			f.call(lst[i], out)
		teile[t] = out, "sammeln_" + f.get_method())
	var res: Array = []
	for t in teile:
		res.append_array(t)
	return res
