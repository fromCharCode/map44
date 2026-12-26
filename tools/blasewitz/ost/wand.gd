extends SceneTree
## Prüfskript: Fassadenplan der Kartenhäuser in Blasewitz, sucht Wände ohne Fenster.
## MAP44_DATA=<Kartendaten> godot --headless --path godot --script ../tools/blasewitz/ost/wand.gd -- alle,kanten | gid4,gid4
## W: je Hauptteil Geschosshöhe, Reihen und freie Wand darüber. K: Wände, deren oberste Reihe knapp nicht unter das Dach passt.
const VILLEN := preload("res://scripts/blasewitz_villen.gd")
func _init() -> void:
	var arg := OS.get_cmdline_user_args(); var want: PackedStringArray = arg[0].split(",") if not arg.is_empty() else PackedStringArray()
	var alle := want.has("alle")
	var eigen := {}
	for o: String in ["ost", "platz", "ufer", "ilgen", "loschwitzer"]:
		var m = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/blasewitz/%s/modelle.json" % o))
		if m is Dictionary:
			for k in m:
				for q: Dictionary in m[k]:
					for g in q.get("gid", q.get("gids", [])) if q.get("gid", q.get("gids", [])) is Array else [q.get("gid", "")]: eigen[str(g)] = true
	for key: String in ["416_5654", "416_5656", "414_5656", "414_5654"]:
		var f := FileAccess.get_file_as_string(DataPaths.file("tiles/%s/city.json" % key))
		if f.is_empty(): continue
		var blds: Array = []
		var city: Dictionary = JSON.parse_string(f)
		for o: String in ["ost", "platz", "ufer"]: VILLEN.aussehen(city, "res://assets/models/blasewitz/%s/" % o)
		for b: Dictionary in city["buildings"]:
			var q: Array = b["pos"]
			if q[0] > 3950.0 and q[0] < 6050.0 and q[1] > -1050.0 and q[1] < 1500.0: blds.append(b)
		var gnd = BuildingFix.load_ground(key, null)
		StadtteilProfil.apply(blds, key)
		BuildingFix.run(blds, gnd, key)
		var bld := Buildings.new(); bld.tile_key = key; bld._gnd = gnd
		for b: Dictionary in blds:
			var g := str(b.get("gid", "")).right(4); var p: Dictionary = b["_p"]
			if eigen.has(str(b.get("gid", ""))): continue
			var h := float(p["h"]); var frei := h - float(p["y0"]) - float(p["rows"]) * float(p["fh"])
			var nw := (int(p["flags"]) & BuildingFix.F_NOWIN) != 0
			if alle:
				if h > 4.5 and float(b.get("_a", 0.0)) > 30.0 and int(p["style"]) != 5 and not b.get("stacked", false):
					print("W|%s|%s|%.0f|%.0f|%.0f|s%d e%d|h %.2f|alt %.2f|fh %.2f|y0 %.2f|rows %d|frei %.2f|lev %d|nw %s" % [key, g, b["pos"][0], b["pos"][1], b.get("_a", 0.0), p["style"], p["era"], h, float(b.get("_old", b["eave"])), p["fh"], p["y0"], p["rows"], frei, int(b.get("levels", 0)), nw])
				if want.has("kanten") and int(p["style"]) != 5 and float(b.get("_a", 0.0)) > 5.0:
					for r: Dictionary in bld._runs(b, p, 0, not b.get("stacked", false)):
						var s: Dictionary = r["segs"][0]
						if s.has("wmax") and not s["nowin"] and float(r["len"]) > 4.0:
							var gref := float(p["gref"]); var fh := float(p["fh"]); var top := float(s["top"]) - gref
							var fehlt := float(p["y0"]) + float(p["wy"]) + float(p["wh"]) + fh * float(int(p["rows"]) - 1) - top      # Sturz der obersten Reihe über der Dachkante
							if fehlt > -0.12 and fehlt < 0.6: print("K|%s|%s|%.0f|%.0f|len %.1f|top %.2f|fehlt %.2f|rows %d|fh %.2f|y0 %.2f|att alt %.2f" % [key, g, b["pos"][0], b["pos"][1], r["len"], top, fehlt, p["rows"], fh, p["y0"], float(b.get("_old", b["eave"]))])
			elif want.has(g):
				print("H|%s|%s|%.0f m²|s%d e%d|h %.2f eave %.2f alt %s|fh %.2f y0 %.2f rows %d wy %.2f wh %.2f|frei %.2f|lev %s|nowin %s|low %s" % [key, g, b.get("_a", 0.0), p["style"], p["era"], h, float(b["eave"]), b.get("_old", "-"), p["fh"], p["y0"], p["rows"], p["wy"], p["wh"], frei, b.get("levels"), nw, b.get("_low", {})])
				for r: Dictionary in bld._runs(b, p, 0, not b.get("stacked", false)):
					var s: Dictionary = r["segs"][0]; var n: Vector3 = s["nrm"]
					if float(r["len"]) > 1.5: print("   %5.2f m az %3.0f n %d nowin %s party %s hid %s top %s wmax %s" % [r["len"], fposmod(rad_to_deg(atan2(n.x, -n.z)), 360.0), r["n"], s["nowin"], s["party"], s["hid"], s.get("top", "-"), s.get("wmax", "-")])
		bld.free()
	quit()
