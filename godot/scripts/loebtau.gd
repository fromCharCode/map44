class_name Loebtau
extends RefCounted
## Löbtau: verteilt die vier Schritte des Kachelbaus an die Teile des Viertels. Jeder Teil ist ein eigenes Skript
## scripts/loebtau_<teil>.gd und bringt davon nur die statischen Funktionen mit, die es braucht:
##   daten(tile)          vor dem Gelände: Kartendaten ergänzen oder ersetzen (Brücken, Mauern, Treppen, Wasser)
##   vor(tile, noise)     vor den Gebäuden: Modelle setzen und die ersetzten LoD2-Gebäude herausnehmen
##   nach(tile, noise)    nach den Gebäuden: Zäune, Gräber, Pflanzen, Ausstattung
##   boden(tile, noise)   nach den Straßen: was auf Gehweg und Fahrbahn liegt. Vorher kennt height_at weder Bordsteine noch angehobene Gehwege
## Aufgerufen wird im Faden der Kachel, nicht im Hauptfaden.

const TEILE := ["weisseritz", "kraftwerk", "kirchen", "nord", "burgk", "sued"]
const KACHELN := ["406_5652", "406_5654", "406_5656", "408_5652", "408_5654", "408_5656", "410_5654", "410_5656"]


static func daten(tile: Tile) -> void:
	_rufen("daten", tile, [tile])


static func vor(tile: Tile, noise: Texture2D) -> void:
	_rufen("vor", tile, [tile, noise])


static func nach(tile: Tile, noise: Texture2D) -> void:
	_rufen("nach", tile, [tile, noise])


static func boden(tile: Tile, noise: Texture2D) -> void:
	_rufen("boden", tile, [tile, noise])


static func _rufen(schritt: String, tile: Tile, werte: Array) -> void:
	if not tile.key in KACHELN:
		return
	for t: String in TEILE:
		var pfad := "res://scripts/loebtau_%s.gd" % t
		if World.quitting or not ResourceLoader.exists(pfad):
			continue
		var s := load(pfad) as GDScript
		if s == null or not s.get_script_method_list().any(func(m: Dictionary) -> bool: return m["name"] == schritt):
			continue
		var t0 := Time.get_ticks_msec()
		s.callv(schritt, werte)
		if Time.get_ticks_msec() - t0 > 150: print("Kachel %s: loebtau_%s %s %d ms" % [tile.key, t, schritt, Time.get_ticks_msec() - t0])
