extends RefCounted
## Blasewitz, östlicher Teil: Häuser an Tolkewitzer Straße, Draesekestraße, Maystraße und den Nebenstraßen. Aufgerufen von blasewitz.gd.
## Modelle: tools/blasewitz/ost/haeuser.py, Vorgaben für Häuser ohne Modell: tools/blasewitz/ost/vorgaben.py

const VILLEN := preload("res://scripts/blasewitz_villen.gd")


# Was der Laserscan als Baum gemeldet hat, ist hier ein Dach: [x, z, Umkreis]. Ecklaube Tolkewitzer Straße / Reinhold-Becker-Straße (Modell rb7)
const KEIN_BAUM := [[5553.4, 205.1, 2.6]]


static func daten(tile: Tile) -> void:
	for k: Array in KEIN_BAUM:
		tile.city["trees"] = (tile.city.get("trees", []) as Array).filter(func(b: Array) -> bool:
			return Vector2(b[0], b[1]).distance_to(Vector2(k[0], k[1])) > float(k[2]))


static func vor(tile: Tile, noise: Texture2D) -> void:
	VILLEN.vor(tile, noise, "res://assets/models/blasewitz/ost/")
