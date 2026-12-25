class_name VegPack
extends RefCounted
## Entwickler: rohe Mip-Ketten aus tools/blender/veg_pack.py bzw. dem Fernbaum-Bild (veg_impostor.gd) komprimieren und
## als Texture2DArray unter assets/models/vegetation/ ablegen.
##
## Aufruf aus dem laufenden Spiel (Grafik-Labor, Schritt "run"), weil der Platzhalter-Renderer von --headless beim
## Speichern keine Bilddaten zurückgibt:  VegPack.pack("<ordner mit pack.json>")
##
## Ein leerer Eintrag in "layers" oder null in "meta" behält die Schicht der vorhandenen Datei, "@3" übernimmt deren Schicht 3.
##
## Fertige .res statt PNG-Importe: Godots Importer kann eigene Mip-Stufen (Deckung der Alphakante) nicht übernehmen.

const OUT := "res://assets/models/vegetation/"


static func pack(dir: String) -> String:
	var rep := PackedStringArray()
	if not FileAccess.file_exists(dir + "/pack.json"):
		return "pack.json fehlt in " + dir
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir + "/pack.json"))
	for nm in data:
		var a: Dictionary = data[nm]
		var n := int(a["size"])
		var imgs: Array[Image] = []
		var alt: Texture2DArray = load(OUT + String(nm) + ".res") if a["layers"].any(func(q: String) -> bool: return q == "" or q.begins_with("@")) else null
		for fn in a["layers"]:
			if String(fn) == "" or String(fn).begins_with("@"):
				imgs.append(alt.get_layer_data(int(String(fn).substr(1)) if fn != "" else imgs.size()))
				continue
			var img := Image.create_from_data(n, n, true, Image.FORMAT_RGBA8, FileAccess.get_file_as_bytes(dir + "/" + String(fn)))
			match String(a["kind"]):
				"bc1":
					img.convert(Image.FORMAT_RGB8)
					img.compress(Image.COMPRESS_S3TC, Image.COMPRESS_SOURCE_SRGB)
				"bc3":
					img.compress_from_channels(Image.COMPRESS_S3TC, Image.USED_CHANNELS_RGBA)
				"bc5":
					img.compress(Image.COMPRESS_S3TC, Image.COMPRESS_SOURCE_NORMAL)
				"bc7":
					img.compress_from_channels(Image.COMPRESS_BPTC, Image.USED_CHANNELS_RGBA)
			imgs.append(img)
		var t := Texture2DArray.new()
		var err := t.create_from_images(imgs)
		if a.has("meta"):
			for k in a["meta"]:
				var werte = a["meta"][k]
				if werte is Array and alt != null:
					for i in werte.size():
						if werte[i] == null or werte[i] is String:
							werte[i] = alt.get_meta(k)[int(String(werte[i]).substr(1)) if werte[i] is String else i]
				t.set_meta(k, werte)
		if err == OK:
			err = ResourceSaver.save(t, OUT + String(nm) + ".res", ResourceSaver.FLAG_COMPRESS)
		rep.append(str(nm, " ", n, " x ", imgs.size(), " Format ", imgs[0].get_format(), " Mips ", imgs[0].get_mipmap_count(), " -> ", error_string(err)))
	return "\n".join(rep)
