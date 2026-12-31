class_name AutobahnTempo
extends RefCounted
## Tempolimits der Autobahnen nach OSM-Nummer (assets/autobahn_tempo.json, erzeugt von tools/autobahn_tempo.py). Die Kacheln
## unterscheiden „unbegrenzt“ nicht von „keine Angabe“, beides steht dort als 100. Verkehr und Beschilderung lesen deshalb hier.

const FILE := "res://assets/autobahn_tempo.json"
const FREE := 0                  # unbegrenzt
const VBA := -1                  # Wechselverkehrszeichen, siehe shown()
const UNKNOWN := -3              # Weg nicht in der Tabelle

static var _limit := {}
static var _left := {}
static var _dtv := {}


static func _load() -> void:
	if not _limit.is_empty():
		return
	_limit[-1] = UNKNOWN
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(FILE)) if FileAccess.file_exists(FILE) else null
	if not d is Dictionary:
		return
	for k in d.get("limit", {}):
		_limit[int(k)] = int(d["limit"][k])
	for k in d.get("links", []):
		_left[int(k)] = true
	for k in d.get("dtv", {}):
		_dtv[int(k)] = float(d["dtv"][k])


## km/h, FREE, VBA oder UNKNOWN
static func limit(wid: int) -> int:
	_load()
	return _limit.get(wid, UNKNOWN)


## Hat dieser Weg seinen zusätzlichen Fahrstreifen links statt rechts?
static func extra_left(wid: int) -> bool:
	_load()
	return _left.has(wid)


## Kfz je Tag im ganzen Querschnitt, 0 = unbekannt
static func per_day(wid: int) -> float:
	_load()
	return _dtv.get(wid, 0.0)


## Anzeige der Wechselverkehrszeichen auf der A 4: im Berufsverkehr 100, tagsüber und bei Nässe 120, sonst dunkel (0 = kein Limit).
## Die wirklichen Schaltzeiten sind nicht bekannt, die Stufen folgen der üblichen Schaltung nach Verkehrsstärke.
static func shown(hour: float, rain: float) -> int:
	var h := fposmod(hour, 24.0)
	if (h >= 6.5 and h < 8.5) or (h >= 15.0 and h < 18.0) or rain > 0.75:
		return 100 if rain > 0.75 or h < 12.0 else 120
	if rain > 0.3 or (h >= 6.0 and h < 19.5):
		return 120
	return FREE
