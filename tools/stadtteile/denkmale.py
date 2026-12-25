"""Ordnet die Einträge der Dresdner Kulturdenkmallisten Häusern zu und schreibt denkmale.json: belegtes Baujahr, belegte Merkmale, Art der Zuordnung.

    python denkmale.py <Listenauszug> <Zwischenordner mit teile.pkl>

Listenauszug: [[x, z, Jahr, Name, Adresse, Datierung, Beschreibung, Bild, Liste], ...], gewonnen mit tools/fetch_denkmale.py aus allen 133 Listen der
deutschsprachigen Wikipedia (CC BY-SA 4.0). Übernommen werden nur Tatsachen, keine Textstellen.

Zuordnung: g = Listenpunkt im Grundriss; n = nächstes Haus bis 3 m, Hausnummer widerspricht nicht; h = bis 20 m bei gleicher Hausnummer in derselben Straße.
Liegen zwei Häuser gleich nah und keine Hausnummer entscheidet, bleibt der Eintrag ohne Haus.
Hat das Haus in den Karten keine Hausnummer, prüfen Straße und Nachbarn die Zuordnung (siehe gegenprobe). Ohne diese Probe war dort fast die Hälfte
der prüfbaren Fälle falsch oder zweifelhaft: Der Punkt lag am Schuppen, das gemeinte Haus stand daneben.
"""
import collections
import json
import pickle
import re
import sys
from pathlib import Path

import numpy as np
import shapely

NAH, WEIT, GLEICH = 3.0, 20.0, 0.5
KEIN_HAUS = re.compile(r"^(einfriedung|grab|gedenk|denkmal|brunnen|zierbrunnen|wege?stein|wegesäule|weichbild|garten|park\b|stützmauer|mauer|hofmauer|toranlage|tor\b|pforte|skulptur|plastik|relief|wandbild|mosaik|pflaster|handschwengel|pumpe|"
                       r"brücke|eisenbahnbrücke|kriegerdenkmal|friedhof|steinkreuz|grenzstein|meilenstein|postmeilen|personendampfer|sachgesamtheit|denkmalschutzgebiet|weinberg\b|allee|keller|treppe|königsufer|schiffsmühle|stele|bank\b|sonnenuhr|"
                       r"transformatoren|litfaß|haltestelle|wartehäuschen|telefon|obelisk|säule|wehr\b|mühlgraben|teich|platz\b|straße\b)", re.I)
# Teile eines Hauses und Nebenbauten: Ihr Jahr ist nicht das Baujahr des Hauses
TEIL = re.compile(r"einfriedung|einfassung|pflaster|mauer|(?<!kinder)(?<!pausen)garten(?!stadt|bau|pavillon|haus|heim)|park\b|parkanlage|keller|brunnen|pumpe|weinberg|umbau|anbau|ausbau|umgestalt|erweiter|aufstock|erneuer|sanier|restaurier|\b(?:hof|garten|eisen|haupt)?tore?\b|refraktor|torbogen|torpfeiler|toreinfahrt|toranlage|pforte|portal|grab|(?<!einzel)(?<!kultur)denkmal|"
                  r"gedenk|tafel|inschrift|skulptur|statue|plastik|figur|büste|relief|vase|wappen|pergola|malung|malerei|dekoration|sgraffit|wandbild|deckenbild|gemälde(?!galerie)|stuck|glasfenster|\bfenster|orgel|altar|taufe|kanzel|empore|gestühl|glocke|"
                  r"kruzifix|epitaph|ausstattung|\beinrichtung|(?:innen|laden)einrichtung|laden(?:einbau|zone|front)?\b|vitrine|werbung|treppe|\bflur|haustür|eingangstür|gründungsjahr|vdn|\bplatz\b(?! \d)|allee|teich|gleis|lokomotive|dampfmaschine|kopie|(?:ball|fest|tanz)saal", re.I)
NEBENBAU = re.compile(r"nebengeb|seitengeb|hintergeb|remise|scheune|garage|(?<!wohn)stall|pavillon|laube|rückwärtig|werkstatt|wirtschafts(?:geb|trakt)", re.I)
HAUS = re.compile(r"haus(?!tür|eingang|flur|zeichen|marke|brunnen|garten|ausmal|mal|ausstatt)|häus|villa|villen|bau(?:ten)?\b|bebauung|gebäude|hof\b|gut\b|schule|kirche|kapelle|kaserne|fabrik|bahnhof|hotel|gast|mühle|turm|schloss|palais|siedlung|halle|"
                  r"bank|post\b|theater|heim\b|institut|amt\b|pfarr|kino|brauerei|anwesen|wohn|block|museum|klinik|speicher|gericht|verwaltung|atelier|kaufhaus|kindergarten|krippe|hort\b|ordinariat|sanatorium|bad\b|sternwarte|trakt\b|wache\b|station\b|galerie|gaststätte|restaurant", re.I)
ANGABE = re.compile(r"inschrift|schlussstein|sturz|haus(?:eingangs)?tür|eingangstür|kellerfenster|giebel|wetterfahne", re.I)      # Ort der Jahreszahl am Haus
MERKMAL = collections.OrderedDict([
    ("Villa oder Landhaus", r"\b(\w*villa|landhaus|\w*villen)\b"),
    ("Klinkerfassade", r"klinker(?:-(?:sandstein|werkstein|naturstein))*-?(?:fassade|bau|front|architektur|gebäude|mauerwerk|wänd)|(?:sandstein|werkstein)-klinker-(?:fassade|front)|klinkerflächen|(?:roten?|gelben?|weißen?|aus) klinkern?\b"),
    ("Klinker nur als Gliederung", r"klinker(?:glieder|akzent|zier|dekor|eck|fries|bänder|bögen|sockel|rahm|verzier)|klinker-putz|putz-klinker|klinker-werkstein-putz"),
    ("Ziegelfassade", r"ziegelbau|ziegelmauerwerk|verblendziegel|vormauerziegel|ziegelsichtig|ziegelversetzt|backstein"),
    ("Fachwerk", r"(?<!zier)(?<!schmuck)(?<!eisen)(?<!stahl)fachwerk(?!zier|dekor|ornament|form|verzier|träger|bind)"),
    ("Zierfachwerk", r"zierfachwerk|schmuckfachwerk|fachwerkzier|fachwerkdekor|fachwerkornament|fachwerkverzier"),
    ("Holzhaus", r"holzhaus(?!siedlung|gasse)|blockhaus|holzbauweise|holzmontage"),
    ("Veranda", r"veranda|veranden"),
    ("Laden", r"\b(?:eck|erdgeschoss|fleischer|bäcker|milch)?(?:laden|läden)(?!s?gewinn)(?:zone|einbau\w*|vorbau\w*|geschäft|front\w*|anbau|gebäude\w*)?\b"),
    ("Turm", r"eckturm|ecktürm|turmanbau|turmaufbau|turmartig|treppenturm|treppenhausturm|turmaufsatz|turmhaube|türmchen"),
    ("Einfriedung", r"einfriedung|zaun"),
    ("Klappläden", r"klappl[aä]den|fensterläden"),
    ("Balkon", r"balkon"),
    ("Mansarddach", r"mansard"),
    ("Putzfassade", r"(?<!klinker-)(?:putzbau|putzfassade|putz-sandstein|sandstein-putz|putz-werkstein|verputzt)"),
    ("Sandsteinfassade", r"sandsteinfassade|sandsteinverkleidet|sandsteinverblendet|sandsteinbau|sandsteinquaderfassade"),
    ("Jugendstil", r"jugendstil"),
    ("Reform- oder Heimatstil", r"reformstil|heimatstil|reformarchitektur|reformbau"),
    ("Mietvilla", r"mietvilla|mietvillen"),
    ("Offene Bebauung", r"offener bebauung"),
    ("Zaun aus Eisen", r"eisenstaket|(?:schmiede|guss)?eisern\w*\s+(?:\w+\s+)?(?:zaun|einfried|tor)|zaun\w*\s+(?:aus\s+)?(?:schmiede)?eisen|(?:zier)?gitter(?:zaun|tor)|eisenzaun|metallzaun|zaunsfelder schmiedeeisen"),
    ("Zaun aus Holz", r"latten-?zaun|holzzaun|holzstaket|holzlatten"),
    ("Einfriedungsmauer", r"einfriedungsmauer|gartenmauer|bruchsteinmauer"),
    ("Hecke", r"hecken?(?:einfried|einfass|bepflanz|umfried)|\bhecken?\b"),
    # Bauschmuck: Das Spiel zeigt ihn nur, wo er hier steht. Neue Merkmale immer hinten anfügen, die Bits stehen in denkmale.json
    ("Erker", r"(?<!w)(?<!dach)erker"),
    ("Eckquader", r"eck(?:quader|bossen|rustika)|gequaderte\w* (?:gebäude)?ecken|quader(?:n|ung|ungen)? an den (?:gebäude)?ecken"),
    ("Fensterverdachung", r"verdachung|fensterbekrön|fenster(?:über)?giebel"),
    ("Sandsteingliederung", r"(?:sandstein|naturstein|werkstein)-?(?:fenster|tür|fassaden|architektur|eck)?-?(?:glieder|gewänd|einfass|rahm|element|zierelement)|"
                            r"putz-(?:sandstein|naturstein|werkstein)|(?:sandstein|naturstein|werkstein)-putz"),
    ("Zwerchhaus oder Schmuckgiebel", r"zwerch(?:haus|häus|giebel)|dach(?:erker|häus)|(?:schweif|zier|schmuck|schau|treppen|stufen|voluten|staffel|zierfachwerk)giebel"),
    ("Ecktürmchen", r"eckturm|ecktürm|erkerturm|turmerker|(?<!dach)(?<!glocken)türmchen"),
    ("Rustika", r"rustika|rustizier|gequadert\w* (?:erd|sockel)gescho|(?:erd|sockel)gescho\w*quader"),
    ("Seitlicher Eingang", r"seiteneing[aä]ng|seitlich\w*\s+(?:\w+\s+)?(?:haus|treppenhaus)?(?:eing[aä]ng|zug[aä]ng)"),
])
MUSTER = [re.compile(m, re.I) for m in MERKMAL.values()]
VERDECKT = re.compile(r"\w*[^.;]{0,30}\b(?:verkleid|verbretter|verschiefer)|\w*\W+(?:\w+\W+)?verputzt", re.I)      # Fachwerk, das man nicht sieht
FRUEHER = re.compile(r"(ehem\w*\.?|ursprünglich\w*|früher\w*|ohne|einst\w*)\W+(\w+\W+){0,2}$", re.I)
JH = {"anfang": (0, 15), "frühes": (0, 20), "ende": (80, 100), "spätes": (75, 100), "mitte": (40, 60), "m.": (40, 60), "1. hälfte": (0, 50), "2. hälfte": (50, 100), "1. h.": (0, 50), "2. h.": (50, 100),
      "1. viertel": (0, 25), "2. viertel": (25, 50), "3. viertel": (50, 75), "4. viertel": (75, 100), "letztes viertel": (75, 100), "1. v.": (0, 25), "2. v.": (25, 50), "3. v.": (50, 75), "4. v.": (75, 100)}


def nummern(t):
    out = set()
    t = t.lower().replace("–", "-")
    for a, b in re.findall(r"\b(\d+)[a-z]?\s*-\s*(\d+)[a-z]?\b", t):
        if 0 < int(b) - int(a) <= 40:
            out.update(str(i) for i in range(int(a), int(b) + 1, 2))
    out.update(re.findall(r"\b\d+[a-z]?\b", t))
    return out


def passt(a, b):
    """Gleiche Hausnummer; 5 und 5a gelten als gleich, 5a und 5b nicht."""
    return bool(a & b) or any(x.rstrip("abcdefghij") == y or y.rstrip("abcdefghij") == x for x in a for y in b)


def strasse(t):
    t = re.sub(r"\(.*?\)", "", t)
    m = re.match(r"\s*([^\d;,]+)", t)
    return norm(m.group(1)) if m else ""


def norm(s):
    return re.sub(r"[^a-zäöüß0-9]", "", re.sub(r"str\.|strasse", "straße", s.lower()))


def stuecke(q):
    q = re.sub(r"\((?:einzeldenkmal|sachgesamtheit|ehem)[^)]*\)", " ", q, flags=re.I)
    return [a for a in re.split(r"[,;:/]|\b(?:und|mit|sowie|nebst|vom?|des|eines|einer)\b", q) if a.strip()]


def nur_teil(q):
    """Nennt die Bezeichnung nur ein Teil des Hauses (Ausmalung, Portal, Einfriedung, Umbau) und kein Gebäude?"""
    s = stuecke(q)
    haus = [a for a in s if re.search(r"\b(?!treppenhaus)\w*(?:haus|häuser|gebäude)\b", a, re.I) or HAUS.search(a) and not TEIL.search(a)]
    return bool(s) and not haus and any(TEIL.search(a) for a in s)


def nennt_haus(q):
    return any(HAUS.search(a) and not TEIL.search(a) and not NEBENBAU.search(a) for a in stuecke(re.sub(r"\beine[sr]\b.*", "", q)))


def nur_nebenbau(q):
    return bool(NEBENBAU.search(q)) and not any(HAUS.search(NEBENBAU.sub("", re.sub(r"\b\w*(?:nebengeb|seitengeb|hintergeb)\w*", "", a, flags=re.I))) for a in stuecke(q))


def zeiten(dat, name=""):
    """Alle (Jahr oder None, von, bis) der Datierung in der Folge der Liste. Angaben, die nur ein Teil des Hauses betreffen, zählen nicht (siehe nur_teil)."""
    teile = re.split(r"[,;]\s*(?=(?:um|nach|vor|ab|bez\.|bezeichnet|\d|anfang|ende|mitte|älter|m\.|spätes|im kern|wohl|letztes))", dat, flags=re.I)
    glied = [g for g in re.sub(r"\([^)]*\)", "", name).split(":")[-1].split(";") if g.strip()]
    benannt = len(glied) > 1 and re.search(r"haus|häus|villa|gebäude", glied[0], re.I)
    sache = re.split(r"[,/]|\b(?:und|mit|sowie|nebst)\b", glied[-1])[0] if glied and not benannt else ""
    teil, neben, aus = nur_teil(name), nur_nebenbau(name) or bool(NEBENBAU.search(sache)), []
    for t in teile:
        k = re.search(r"\(([^)]*[a-zäöü]{4}[^)]*)\)", t, re.I)
        k = k and k.group(1)
        if k and not teil and re.search(r"\bbez(?:\.|eichnet)", t, re.I) and ANGABE.search(k) and not re.search(r"\btor|scheune|stall|einfried", k, re.I):
            k = None
        if nur_teil(k) or not neben and nur_nebenbau(k) or teil and not HAUS.search(k) if k else teil:
            continue
        m = re.search(r"\b(1[0-9]{3}|20[0-2][0-9])\b", t)
        if m:
            aus.append((int(m.group(1)),) * 3)
            continue
        m = re.search(r"\b(1[0-9]{2}0|20[0-2]0)er\b", t)
        if m:
            aus.append((None, int(m.group(1)), int(m.group(1)) + 9))
            continue
        m = re.search(r"((?:anfang|frühes|ende|spätes|mitte|m\.|letztes viertel|[1-4]\. (?:hälfte|viertel|h\.|v\.))\s*)?(?:des )?(1[5-9]|20)\. ?(?:jh|jahrh)", t, re.I)
        if m:
            a, b = JH.get((m.group(1) or "").strip().lower(), (0, 100))
            c = (int(m.group(2)) - 1) * 100
            aus.append((None, c + a, c + b))
    return aus


def zeit(dat, name=""):
    return next(iter(zeiten(dat, name)), (None, None, None))


def merkmale(name, dat, text):
    bits = 0
    t = name + ". " + text
    for i, r in enumerate(MUSTER):
        q = name + " " + dat if i in (0, 18) else t
        for m in r.finditer(q):
            if (i in (1, 3, 8, 11) or i >= 24) and FRUEHER.search(q[max(0, m.start() - 30):m.start()]):
                continue
            if i == 4 and VERDECKT.match(q[m.end():]):
                continue
            bits |= 1 << i
            break
    if bits & 2 and re.search(r"klinker-putz|putz-klinker|klinker-werkstein-putz", t, re.I):
        bits = bits & ~2 | 4
    return bits


def zahl(q):
    return int(re.match(r"\d+", q).group())


def gegenprobe(i, nr, s, st, geo, hn, baum, flaeche):
    """Haus ohne eigene Hausnummer: None, wenn nichts dagegen spricht, sonst der Grund der Ablehnung."""
    if s in st and st[s].distance(geo[i]) > 60.0:
        return "Straße liegt woanders"
    nb = sorted((geo[j].distance(geo[i]), j) for j in baum.query(geo[i], predicate="dwithin", distance=45.0) if j != i)
    if any(d < 10.0 and flaeche[j] > 2.0 * flaeche[i] and not (hn[j] and nr and not passt(nr, hn[j])) for d, j in nb):
        return "Nebengebäude"
    if not nr or s not in st:
        return None
    nb = [j for d, j in nb if hn[j] and st[s].distance(geo[j]) < 25.0][:4]
    if any(nr & hn[j] for j in nb):
        return "Nachbar trägt die Hausnummer"
    if nb and min(abs(zahl(a) - zahl(b)) for j in nb for a in hn[j] for b in nr) > 6:
        return "Nummern der Nachbarn passen nicht"
    return None


def haeuser(z):
    F = {k: i for i, k in enumerate(z["feld"])}
    H = {}
    for i, t in enumerate(z["teile"]):
        if t[F["stacked"]]:
            continue
        H.setdefault(t[F["gid"]], []).append(i)
    return F, H


def main():
    L = json.load(open(sys.argv[1], encoding="utf-8"))
    z = pickle.load(open(Path(sys.argv[2]) / "teile.pkl", "rb"))
    F, H = haeuser(z)
    T = z["teile"]
    P = shapely.from_wkb(z["ringe"])
    fl = shapely.area(P)
    gid, geo, hn, dk = [], [], [], []
    for g, ii in H.items():
        if sum(fl[i] for i in ii) < 40 or max(T[i][F["first"]] for i in ii) - min(T[i][F["ref"]] for i in ii) < 4.5 and max(T[i][F["eave"]] for i in ii) < 3.6:
            continue
        gid.append(g)
        geo.append(shapely.union_all(P[ii]) if len(ii) > 1 else P[ii[0]])
        hn.append(set().union(*[nummern(T[i][F["hn"]]) for i in ii]))
        dk.append(next((T[i][F["dk"]] for i in ii if T[i][F["dk"]]), None))
    baum = shapely.STRtree(geo)
    flaeche = shapely.area(np.array(geo, object))
    st = {}
    for n, ls in z["strassen"].items():
        st.setdefault(norm(n), []).extend(shapely.LineString(p) for p in ls)
    st = {n: shapely.union_all(ls) for n, ls in st.items()}
    listen = sorted({a[8] for a in L})
    neu, art, ohne = {}, collections.Counter(), collections.Counter()
    for a in L:
        name, adr, dat = a[3], a[4], a[5]
        if KEIN_HAUS.search(name.strip()):
            ohne["kein Haus"] += 1
            continue
        jahr, von, bis = zeit(dat, name)
        bits = merkmale(name, dat, a[6])
        if von is None and not bits & 0b1111111:
            ohne["ohne Zeit und Merkmal"] += 1
            continue
        p = shapely.Point(a[0], a[1])
        nr = nummern(re.sub(r"^[^\d]*", "", adr))
        s = strasse(adr)
        k = sorted((float(geo[i].distance(p)), i) for i in baum.query(p, predicate="dwithin", distance=WEIT))
        wahl = []
        gl = [(d, i) for d, i in k if nr and hn[i] and passt(nr, hn[i]) and (s not in st or st[s].distance(geo[i]) < 60.0)]
        if k:
            d, i = k[0]
            wider = bool(nr and hn[i] and not passt(nr, hn[i]))
            grund = None if hn[i] and nr else gegenprobe(i, nr, s, st, geo, hn, baum, flaeche)
            if d == 0.0 and not (wider and (gl or not dk[i])) and (dk[i] or not grund):
                wahl = [(d, i, "g")]
            elif d <= NAH and not wider and grund:
                ohne[grund] += not gl
            elif d <= NAH and not wider:
                zweit = [x for x in k[1:] if x[0] - d < GLEICH and not (nr and hn[x[1]] and not passt(nr, hn[x[1]]))]
                if not zweit or passt(nr, hn[i]):
                    wahl = [(d, i, "n")]
                elif not gl:
                    ohne["zwei gleich nahe Häuser"] += 1
        wahl += [(d, i, "h") for d, i in gl if i not in [w[1] for w in wahl]]
        if not wahl:
            ohne["kein passendes Haus"] += 1
        for d, i, w in wahl:
            e = [jahr, von, bis, w, round(d, 1), bits, listen.index(a[8]), adr.strip()]
            rang = (0 if jahr else 1, "gnh".index(w) if w != "h" else 0, d)
            if i not in neu or rang < neu[i][0]:
                neu[i] = (rang, e)
    for i, (_, e) in neu.items():
        art[(e[3], "neu" if not dk[i] else "schon in der Karte")] += 1
    # Die Karte übernimmt aus jedem Eintrag im Grundriss das erste Jahr. Stammt es nur aus einem Teileintrag, gilt es nicht als Baujahr
    im = {}
    for a in L:
        if a[2]:
            for i in baum.query(shapely.Point(a[0], a[1]), predicate="dwithin", distance=NAH):
                im.setdefault(int(i), []).append(a)
    teil = {}
    for i, d in enumerate(dk):
        ein = [(a, zeiten(a[5], a[3])) for a in im.get(i, []) if d and d[0]]
        if any(a[2] == d[0] for a, _ in ein) and not any(j[1] - 3 <= d[0] <= j[2] + 3 for _, z in ein for j in z):
            q = next(a for a, _ in ein if a[2] == d[0])
            wahr = next((j[0] or (j[1] + j[2]) // 2 for _, z in ein for j in z), None)
            if wahr is None and nennt_haus(q[3]):        # altes Haus, an dem nur ein Teil datiert ist: Das Jahr bleibt der beste Anhalt
                continue
            teil[gid[i].removeprefix("DESNAT")] = [d[0], wahr, q[3][:70], q[5][:70], q[4]]
    aus = {gid[i].removeprefix("DESNAT"): e for i, (_, e) in sorted(neu.items(), key=lambda t: gid[t[0]])}
    ziel = Path(__file__).parent / "denkmale.json"
    kopf = {"quelle": "Listen der Kulturdenkmale in Dresden, deutschsprachige Wikipedia, CC BY-SA 4.0; übernommen sind nur Jahreszahlen, Adressen und Merkmale", "stand": "2026-12-24",
            "feld": ["jahr", "von", "bis", "zuordnung", "abstand_m", "merkmale", "liste", "adresse"], "zuordnung": {"g": "Listenpunkt im Grundriss", "n": "nächstes Haus bis 3 m", "h": "gleiche Hausnummer und Straße bis 20 m"},
            "merkmale": {str(1 << i): n for i, n in enumerate(MERKMAL)}, "listen": listen,
            "teil_erklaerung": "Häuser, deren Jahr in der Karte nur ein Teil betrifft: [Jahr der Karte, richtiges Jahr oder null, Eintrag, Datierung, Adresse]", "teil": teil}
    with open(ziel, "w", encoding="utf-8") as f:
        f.write(json.dumps(kopf, ensure_ascii=False, indent=1)[:-2] + ',\n "haus": {\n' + ",\n".join(json.dumps(k) + ":" + json.dumps(v, ensure_ascii=False, separators=(",", ":")) for k, v in aus.items()) + "\n}}\n")
    print(len(L), "Einträge,", len(aus), "Häuser,", ziel.stat().st_size // 1024, "KB;", dict(ohne))
    print("Jahr nur aus einem Teileintrag:", len(teil), "davon mit anderem belegtem Jahr", sum(v[1] is not None for v in teil.values()))
    for k, v in sorted(art.items()):
        print(k, v)
    print("Merkmale:", {n: sum(bool(e[5] >> i & 1) for e in aus.values()) for i, n in enumerate(MERKMAL)})
    # Hausnummernprobe: Einträge bis 3 m ohne Rücksicht auf die Nummer
    q = collections.Counter()
    for a in L:
        if KEIN_HAUS.search(a[3].strip()):
            continue
        p = shapely.Point(a[0], a[1])
        nr = nummern(re.sub(r"^[^\d]*", "", a[4]))
        k = sorted((float(geo[i].distance(p)), i) for i in baum.query(p, predicate="dwithin", distance=WEIT))[:1]
        if k and nr and hn[k[0][1]]:
            d = k[0][0]
            b = "im Grundriss" if d == 0 else "bis 1 m" if d <= 1 else "bis 2 m" if d <= 2 else "bis 3 m" if d <= 3 else "über 3 m"
            q[b, passt(nr, hn[k[0][1]])] += 1
    for b in ("im Grundriss", "bis 1 m", "bis 2 m", "bis 3 m", "über 3 m"):
        r, f = q[b, True], q[b, False]
        print("Nummernprobe", b, r, f, "%.0f %%" % (100 * r / max(r + f, 1)))


if __name__ == "__main__":
    main()
