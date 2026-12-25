"""Schilder ohne Personennamen: Praxen, Kanzleien, Handwerker und Läden, die nach einer Privatperson heißen, zeigen nur ihre Gattung.

  ladenart.py <laeden.json> <auswahl.json> <ausgabe.json>

laeden.json: je Laden der Karte [Kachel, x, z, Name, Sparte, OSM-Art, OSM-Angaben, Zahl gleicher Namen]. auswahl.json: von Hand gelesene Liste
{"namen": [[Art, Name]], "kette": [Name], "einzeln": [Name]}: Läden mit Personennamen, dasselbe bei Vertragshändlern, und Familiennamen, die
nur bei mindestens vier Läden derselben Art als Firma gelten. Beide Dateien enthalten Namen und liegen deshalb nicht im Projekt.
Ausgabe: {"arten": [Schrift], "schilder": [[x in cm, z in cm, Nummer der Schrift]]}, gelesen von FacadeSigns.sign_text(). Ein Laden wird an seiner Lage
erkannt, damit auch in der Tabelle kein Name steht.
Quelle der Arten: © OpenStreetMap-Mitwirkende (ODbL 1.0).
"""
import collections
import json
import sys

# Arten, deren Kartenname nie auf dem Schild steht
IMMER = ("healthcare=", "craft=", "office=", "amenity=doctors", "amenity=dentist", "amenity=clinic", "amenity=veterinary", "amenity=driving_school",
         "shop=massage", "shop=car_repair", "shop=car", "shop=funeral_directors", "shop=tailor", "shop=motorcycle", "shop=tyres")
FACH = {"general": "Praxis für Allgemeinmedizin", "ophthalmology": "Augenarztpraxis", "gynaecology": "Frauenarztpraxis", "paediatrics": "Kinderarztpraxis",
        "dermatology": "Hautarztpraxis", "orthopaedics": "Praxis für Orthopädie", "otolaryngology": "HNO-Praxis", "internal": "Praxis für Innere Medizin",
        "psychiatry": "Praxis für Psychiatrie", "neurology": "Praxis für Neurologie", "urology": "Praxis für Urologie", "surgery": "Chirurgische Praxis",
        "cardiology": "Praxis für Kardiologie", "radiology": "Radiologische Praxis", "orthodontics": "Praxis für Kieferorthopädie",
        "psychotherapy": "Praxis für Psychotherapie", "psychotherapist": "Praxis für Psychotherapie", "physiotherapy": "Physiotherapie", "child_psychiatry": "Praxis für Kinderpsychiatrie"}
HEIL = {"dentist": "Zahnarztpraxis", "physiotherapist": "Physiotherapie", "podiatrist": "Praxis für Podologie", "speech_therapist": "Praxis für Logopädie",
        "alternative": "Naturheilpraxis", "dialysis": "Dialysepraxis", "urologist": "Praxis für Urologie", "clinic": "Medizinisches Zentrum", "centre": "Medizinisches Zentrum",
        "counselling": "Beratungsstelle", "optometrist": "Augenoptik"}
# Wort im Namen -> Schrift, das erste Wort gilt. Vorn die Arztpraxen, danach je Art
ARZT = (("kieferorth", "Praxis für Kieferorthopädie"), ("zahn", "Zahnarztpraxis"), ("dental", "Zahnarztpraxis"), ("tierarzt", "Tierarztpraxis"), ("augen", "Augenarztpraxis"),
        ("frauen", "Frauenarztpraxis"), ("gyn", "Frauenarztpraxis"), ("kinder", "Kinderarztpraxis"), ("haut", "Hautarztpraxis"), ("dermat", "Hautarztpraxis"), ("hno", "HNO-Praxis"),
        ("orthop", "Praxis für Orthopädie"), ("physio", "Physiotherapie"), ("ergo", "Ergotherapie"), ("logop", "Praxis für Logopädie"), ("psych", "Praxis für Psychotherapie"),
        ("chirurg", "Chirurgische Praxis"), ("radiolog", "Radiologische Praxis"), ("kardio", "Praxis für Kardiologie"), ("urolog", "Praxis für Urologie"), ("neuro", "Praxis für Neurologie"),
        ("naturheil", "Naturheilpraxis"), ("heilpraktik", "Naturheilpraxis"), ("allgemein", "Praxis für Allgemeinmedizin"), ("hausarzt", "Hausarztpraxis"), ("hausärzt", "Hausarztpraxis"),
        ("kanzlei", "Rechtsanwälte"), ("rechtsanw", "Rechtsanwälte"), ("steuer", "Steuerberatung"), ("notar", "Notariat"), ("hebamme", "Hebammenpraxis"))
WORT = {
    "shop=bakery": (("feinbäck", "Feinbäckerei"), ("konditorei", "Bäckerei & Konditorei"), ("caf", "Bäckerei & Café"), ("", "Bäckerei")),
    "shop=pastry": (("caf", "Konditorei & Café"), ("", "Konditorei")),
    "shop=butcher": (("feinkost", "Fleischerei & Feinkost"), ("", "Fleischerei")),
    "shop=hairdresser": (("barber", "Barbershop"), ("kosmetik", "Friseur & Kosmetik"), ("haarstudio", "Haarstudio"), ("salon", "Friseursalon"), ("coiffeur", "Coiffeur"), ("", "Friseur")),
    "shop=beauty": (("fußpflege", "Kosmetik & Fußpflege"), ("nagel", "Nagelstudio"), ("beauty", "Beautysalon"), ("", "Kosmetikstudio")),
    "shop=florist": (("gärtnerei", "Gärtnerei"), ("gartenbau", "Gartenbau"), ("florist", "Floristik"), ("", "Blumen")),
    "shop=garden_centre": (("gartenbau", "Gartenbau"), ("baumschule", "Baumschule"), ("", "Gärtnerei")),
    "shop=jewelry": (("goldschmied", "Goldschmiede"), ("uhr", "Uhren & Schmuck"), ("schmuckw", "Schmuckwerkstatt"), ("", "Juwelier")),
    "amenity=restaurant": (("gasthaus", "Gasthaus"), ("gaststätte", "Gaststätte"), ("wirtshaus", "Wirtshaus"), ("caf", "Café"), ("", "Restaurant")),
    "amenity=fast_food": (("döner", "Döner Kebap"), ("restaurant", "Restaurant"), ("wein", "Weingut"), ("", "Imbiss")),
    "amenity=cafe": (("eis", "Eiscafé"), ("bäckerei", "Bäckerei & Café"), ("bistro", "Bistro"), ("", "Café")),
    "amenity=pub": (("", "Bierstube"),), "amenity=bar": (("", "Bar"),), "amenity=ice_cream": (("", "Eisdiele"),), "amenity=biergarten": (("", "Biergarten"),),
    "tourism=guest_house": (("apartment", "Apartments"), ("", "Pension")), "tourism=hotel": (("pension", "Pension"), ("landhaus", "Landhaus"), ("", "Hotel")),
    "shop=supermarket": (("edeka", "EDEKA"), ("rewe", "REWE"), ("", "Supermarkt")),
    "shop=convenience": (("reformhaus", "Reformhaus"), ("drogerie", "Drogerie"), ("hofladen", "Hofladen"), ("", "Lebensmittel")),
    "shop=clothes": (("berufsbekl", "Berufsbekleidung"), ("lederw", "Lederwaren"), ("herrena", "Herrenausstatter"), ("braut", "Brautmoden"), ("textil", "Textilien"), ("schneiderei", "Maßschneiderei"), ("", "Mode")),
    "shop=shoes": (("schuhmacher", "Schuhmacherei"), ("", "Schuhe")), "shop=books": (("antiquariat", "Buchhandlung & Antiquariat"), ("", "Buchhandlung")),
    "shop=art": (("galerie", "Galerie"), ("atelier", "Atelier"), ("", "Kunsthandlung")), "shop=furniture": (("büro", "Büromöbel"), ("raumaus", "Raumausstatter"), ("", "Möbel")),
    "shop=doityourself": (("farben", "Farben"), ("fliesen", "Fliesen"), ("parkett", "Parkett"), ("mietger", "Mietgeräte"), ("naturbau", "Naturbaustoffe"), ("eisen", "Eisenwaren"), ("", "Baustoffe")),
    "shop=beverages": (("brauerei", "Hausbrauerei"), ("", "Getränkemarkt")), "shop=electronics": (("antennen", "Antennentechnik"), ("elektro", "Elektro"), ("", "Radio & Fernsehen")),
    "shop=kiosk": (("lotto", "Lotto & Presse"), ("", "Kiosk")), "shop=laundry": (("waschladen", "Waschsalon"), ("", "Wäscherei")), "shop=copyshop": (("büro", "Bürobedarf"), ("", "Copyshop")),
    "shop=wine": (("weinbau", "Weinbau"), ("winzer", "Weinbau"), ("", "Weinhandlung")), "shop=farm": (("obst", "Obsthof"), ("", "Hofladen")), "shop=toys": (("modell", "Modellbau"), ("", "Spielwaren")),
    "shop=musical_instrument": (("geigen", "Geigenbau"), ("piano", "Pianos"), ("", "Instrumentenbau")), "shop=greengrocer": (("gärtnerei", "Gärtnerei"), ("", "Obst & Gemüse")),
    "shop=furnishing": (("", "Raumausstatter"),), "shop=stationery": (("schreibw", "Schreibwaren"), ("", "Bürobedarf")), "shop=post_office": (("", "Schreibwaren"),),
    "shop=antiques": (("antiquariat", "Antiquariat"), ("", "Antiquitäten")), "shop=caravan": (("", "Wohnmobile"),), "shop=hifi": (("", "Radio & Fernsehen"),),
    "shop=curtain": (("", "Gardinen"),), "shop=pottery": (("porzellan", "Porzellanmalerei"), ("", "Keramikwerkstatt")), "shop=locksmith": (("", "Schlüsseldienst"),),
    "shop=car": (("", "Autohaus"),), "shop=car_repair": (("reifen", "Reifenservice"), ("karosserie", "Karosseriebau"), ("lack", "Autolackiererei"), ("zweirad", "Zweiradwerkstatt"), ("", "Autowerkstatt")),
    "craft=electrician": (("", "Elektroinstallation"),), "craft=hvac": (("", "Heizung & Sanitär"),), "craft=hvac; plumber": (("", "Heizung & Sanitär"),),
}
EINFACH = {
    "amenity=veterinary": "Tierarztpraxis", "amenity=doctors": "Arztpraxis", "amenity=dentist": "Zahnarztpraxis", "amenity=clinic": "Medizinisches Zentrum", "amenity=driving_school": "Fahrschule",
    "amenity=car_rental": "Autovermietung", "amenity=post_office": "Schreibwaren", "office=company": "Büro", "office=political_party": "Bürgerbüro",
    "shop=massage": "Massage", "shop=funeral_directors": "Bestattungen", "shop=tailor": "Schneiderei", "shop=motorcycle": "Motorräder", "shop=tyres": "Reifenservice", "shop=optician": "Augenoptik",
    "shop=hearing_aids": "Hörgeräte", "shop=medical_supply": "Sanitätshaus", "shop=bicycle": "Fahrräder", "shop=travel_agency": "Reisebüro", "shop=tattoo": "Tattoo", "shop=gift": "Geschenke",
    "shop=interior_decoration": "Raumausstatter", "shop=cosmetics": "Kosmetik", "shop=kitchen": "Küchenstudio", "shop=mobile_phone": "Telefonladen", "shop=car_parts": "Autoteile", "shop=computer": "Computer",
    "shop=outdoor": "Sport", "shop=sports": "Sport", "shop=photo": "Foto", "shop=alcohol": "Weinhandlung", "shop=deli": "Feinkost", "shop=fabric": "Stoffe", "shop=pet": "Tierbedarf", "shop=bed": "Betten",
    "shop=paint": "Farben", "shop=newsagent": "Presse", "shop=newspaper": "Presse", "shop=tobacco": "Tabakwaren", "shop=tea": "Teeladen", "shop=dry_cleaning": "Textilpflege", "shop=music": "Schallplatten",
    "shop=craft": "Uhren", "shop=sewing": "Nähmaschinen", "shop=trade": "Fachhandel", "shop=second_hand": "An- & Verkauf", "shop=hardware": "Werkzeuge", "shop=watches": "Uhren", "shop=wigs": "Perücken",
    "shop=chemist": "Drogerie", "shop=bag": "Lederwaren", "shop=perfumery": "Parfümerie", "shop=houseware": "Haushaltswaren", "shop=frame": "Bilderrahmen", "shop=window_blind": "Markisen",
    "shop=groundskeeping": "Gartentechnik", "shop=security": "Sicherheitstechnik", "shop=lighting": "Elektro", "shop=glaziery": "Glaserei", "shop=glass": "Glaserei", "shop=radiotechnics": "Radio & Fernsehen",
    "shop=wool": "Handarbeiten", "shop=flooring": "Bodenbeläge", "shop=bathroom_furnishing": "Bäder", "shop=electrical": "Elektromaschinen", "shop=atv": "Quads", "shop=yes": "Gravuren", "shop=no": "Brennstoffe",
    "shop=survey_equipment": "Vermessungstechnik", "shop=interior_decoration;folk_art": "Kunsthandwerk", "shop=appliance": "Haushaltsgeräte", "shop=trophy": "Pokale", "shop=greengrocer;florist": "Obst, Gemüse, Blumen",
    "shop=spices": "Gewürze",
    "craft=agricultural_engines": "Landmaschinen", "craft=atelier": "Atelier", "craft=bakery": "Bäckerei", "craft=beekeeper": "Imkerei", "craft=blacksmith": "Schmiede", "craft=bookbinder": "Buchbinderei",
    "craft=brewery": "Brauerei", "craft=builder": "Baubetrieb", "craft=cabinet_maker": "Tischlerei", "craft=carpenter": "Tischlerei", "craft=carpet_layer": "Bodenleger", "craft=caterer": "Partyservice",
    "craft=cleaners": "Gebäudereinigung", "craft=cleaning": "Gebäudereinigung", "craft=clockmaker": "Uhrmacher", "craft=computer": "Computer", "craft=confectionery": "Konditorei",
    "craft=construction_company": "Baubetrieb", "craft=dental_technician": "Zahntechnik", "craft=dressmaker": "Schneiderei", "craft=electronics_repair": "Reparaturdienst", "craft=floorer": "Fußbodenleger",
    "craft=gardener": "Gartenbau", "craft=glaziery": "Glaserei", "craft=handicraft": "Kunsthandwerk", "craft=insulation": "Isolierungen", "craft=jeweller": "Goldschmiede", "craft=joiner": "Tischlerei",
    "craft=key_cutter": "Schlüsseldienst", "craft=laser_cleaning": "Laserreinigung", "craft=locksmith": "Schlosserei", "craft=metal_construction": "Metallbau", "craft=musical_instrument": "Instrumentenbau",
    "craft=optician": "Augenoptik", "craft=painter": "Malerbetrieb", "craft=photographer": "Fotostudio", "craft=plumber": "Sanitärinstallation", "craft=pottery": "Töpferei", "craft=restoration": "Restaurierung",
    "craft=roofer": "Dachdecker", "craft=saddler": "Sattlerei", "craft=sculptor": "Bildhauer", "craft=shoemaker": "Schuhmacherei", "craft=signmaker": "Werbetechnik", "craft=stonemason": "Steinmetz",
    "craft=sun_protection": "Sonnenschutz", "craft=tailor": "Schneiderei", "craft=tiler": "Fliesenleger", "craft=tinsmith": "Klempnerei", "craft=upholsterer": "Polsterei", "craft=watchmaker": "Uhrmacher",
    "craft=winery": "Weinbau",
}
# Läden ohne auffindbare Art: nach einem Wort im Namen, sonst nach der Sparte der Karte
OHNE = (("bäckerei", "Bäckerei"), ("blumen", "Blumen"), ("obst", "Obst & Gemüse"), ("foto", "Foto"), ("fahrzeug", "Autowerkstatt"), ("friseur", "Friseur"), ("restaurant", "Restaurant"), ("atelier", "Atelier"))
SPARTE = {"food": "Feinkost", "super": "Lebensmittel", "fashion": "Mode", "service": "Service", "home": "Fachgeschäft", "gastro": "Restaurant", "health": "Arztpraxis", "hotel": "Pension", "other": "Fachgeschäft"}


def gattung(art, name, cat, t):
    s = name.lower()
    if art == "?":
        return next((v for w, v in ARZT if w in s), "Arztpraxis") if cat == "health" else next((v for w, v in OHNE if w in s), SPARTE.get(cat, "Fachgeschäft"))
    if art.startswith("healthcare="):
        kind = art.split("=")[1].split(";")[0]
        fach = FACH.get(t.get("healthcare:speciality", "").split(";")[0].strip())
        if kind == "doctor":
            return fach or next((v for w, v in ARZT if w in s), "Arztpraxis")
        return next((v for w, v in ARZT[:1] if w in s), HEIL.get(kind, "Praxis")) if kind == "dentist" else HEIL.get(kind, "Praxis")
    return next(v for w, v in WORT[art] if w in s) if art in WORT else EINFACH.get(art, "Handwerk" if art.startswith("craft=") else "Fachgeschäft")


def main():
    shops, pick = json.load(open(sys.argv[1], encoding="utf-8")), json.load(open(sys.argv[2], encoding="utf-8"))
    named, dealer, single = {tuple(q) for q in pick["namen"]}, set(pick["kette"]), set(pick["einzeln"])
    many = collections.Counter((q[5], q[3]) for q in shops)
    text, out, num = [], {}, collections.Counter()
    for _tile, x, z, name, cat, art, t, _n in shops:
        brand = bool(t.get("brand") or t.get("brand:wikidata"))
        pharm = "pharmacy" in art or "apothek" in name.lower()
        hit = (art, name) in named or name in dealer or (name in single and not brand and many[art, name] < 4)
        hit = hit or (art.startswith(IMMER) and not brand and not pharm) or (cat == "health" and not pharm)
        if not hit or cat == "vacant":
            continue
        s = gattung(art, name, cat, t)
        if s not in text:
            text.append(s)
        out[round(x * 100), round(z * 100)] = text.index(s)
        num[s] += 1
    json.dump({"arten": text, "schilder": [[x, z, n] for (x, z), n in sorted(out.items())]}, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(len(out), "Schilder:", num.most_common())


if __name__ == "__main__":
    main()
