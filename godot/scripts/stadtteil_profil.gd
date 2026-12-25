class_name StadtteilProfil
extends RefCounted
## Gibt den Häusern das Aussehen ihres Stadtteils: Villen in Blasewitz und Loschwitz, Würfelhäuser in Striesen, Klinker in Pieschen und der Leipziger
## Vorstadt, belegte Baujahre aus den Denkmallisten, Wandfarben je Viertel, Plattenbauten blockweise in einer Farbe.
##
## Entschieden ist alles vorher in tools/stadtteile/tabelle.py. Hier werden nur die Gebäudedaten der Kachel überschrieben, bevor BuildingFix daraus den
## Fassadenplan macht. Häuser mit von Hand festgelegtem Aussehen (LOOK_GID, LOOK_NAME, survey.json) stehen nicht in der Tabelle.
##
## Eintrag je Hauskennung: "#rrggbb" oder [Farbe, Stil, Epoche, Jahr, Block, Oberfläche, Balkon, alter Stil, alte Epoche, Schmuck, weitere Felder], hinten gekürzt.
## Block, Oberfläche und Balkonform gehen als Feld "pf" an BuildingFix._plan (Bedeutung der Zahlen dort).
## Schmuck: 1 Sandstein belegt, 2 Erker, 4 Eckquader, 8 Fensterverdachung, 16 Zwerchhaus oder Schmuckgiebel, 32 Klappläden,
## 64 Ecktürmchen, 128 Fachwerk oder Zierfachwerk, 256 Quader-Erdgeschoss, 512 Epoche nur unsicher geschätzt: schlicht bauen.
## 0 oder -1 heißt: Wert der Karte behalten. Mit altem Stil und alter Epoche gilt der Eintrag nur für Teile dieser Bauart, nicht für Garagen am Haus.

const SCHMUCK := ["erker", "quader", "verdachung", "zwerch", "laeden", "turm", "fachwerk", "rust", "schlicht"]      # Feld Schmuck ab Bit 2, nur aus den Denkmallisten
const DIR := "res://assets/stadtteile/"
static var enabled := not OS.has_environment("MAP44_OHNE_PROFIL")      # aus nur für Vergleichsbilder


static func apply(blds: Array, tile_key: String) -> int:
	## Rückgabe: Zahl der geänderten Gebäudeteile
	var path := DIR + tile_key + ".json"
	if not enabled or not FileAccess.file_exists(path):
		return 0
	var data = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not data is Dictionary or int((data as Dictionary).get("v", 0)) != 1:
		push_warning("Stadtteilprofil %s ist unlesbar" % tile_key)
		return 0
	var table: Dictionary = data["h"]
	var count := blds.size()
	for b: Dictionary in blds:
		var e = table.get(b.gid)
		if e is String:                                   # der häufigste Fall zuerst: nur die Wandfarbe
			b.wall = e
			continue
		if e == null:
			count -= 1
			continue
		var n: int = e.size()
		if n > 8 and e[7] >= 0 and (int(b["style"]) != int(e[7]) or int(b["era"]) != int(e[8])):
			count -= 1
			continue
		if e[0] is String:
			b["wall"] = e[0]
		if n > 1 and e[1] >= 0:
			b["style"] = int(e[1])
		if n > 2 and e[2] >= 0:
			b["era"] = int(e[2])
		if n > 3 and e[3] > 0:
			b["yr"] = int(e[3])
		if n > 4 and (e[4] >= 0 or (n > 5 and e[5] >= 0) or (n > 6 and e[6] >= 0) or n > 9):
			var pf := {}
			if e[4] >= 0:
				pf["block"] = int(e[4])                 # gleiche Zahl an allen Aufgängen eines Plattenbaus
			if n > 5 and e[5] >= 0:
				pf["layer"] = int(e[5])
			if n > 6 and e[6] >= 0:
				pf["balkon"] = int(e[6])
			if n > 9:
				var m := int(e[9])
				if m & 1:
					pf["stein"] = 1                     # Sandsteingliederung belegt, auch wo die Epoche sonst keine hat
				for i in SCHMUCK.size():
					if m & (2 << i):
						pf[SCHMUCK[i]] = 1
			if n > 10 and e[10] is Dictionary:
				pf.merge(e[10])                         # am Straßenfoto abgelesen, etwa gauben (Schlüssel siehe FacadeVorgaben)
			b["pf"] = pf
	return count
