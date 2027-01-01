"""Fahrplan fürs Spiel aus dem Dresdner GTFS-Ausschnitt (tools/gtfs_dresden.py).

  python tools/gtfs_timetable.py
Ausgabe: godot/assets/fahrplan/timetable.json (liegt im Spielpaket und gilt vor der älteren Datei in den Kartendaten)
  {"source": ..., "days": {"wt": "JJJJMMTT", "sa": ..., "so": ...},
   "stops": [[name, x, z], ...],                       Spielkoordinaten (x = E − 411000, z = −(N − 5656200))
   "lines": [{"ref": "3", "kind": "tram|bus|sbahn|ferry|cable", "agency": ..., "head": Zielhaltestelle,
              "stops": [Halte-Index ...], "t": [Sekunden ab Abfahrt am ersten Halt ...],
              "dep": {"wt": [Sekunden seit Mitternacht ...], "sa": [...], "so": [...]}} ...]}
Eine "line" ist ein Fahrweg (Linie + Haltefolge); Abfahrten je Tagesart: Werktag, Samstag, Sonntag einer gewöhnlichen
Woche ohne Feiertag. Werktag ist der Dienstag, Mittwoch oder Donnerstag mit den meisten Fahrten (Schulzeit, keine Ferien). Quelle: gtfs.de, Daten DELFI e.V. (im Spiel nennen).
"""
import csv
import datetime as dt
import json
from collections import Counter, defaultdict
from pathlib import Path

from pyproj import Transformer

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "raw" / "gtfs" / "dresden"
OUT = ROOT / "godot" / "assets" / "fahrplan" / "timetable.json"
TO_UTM = Transformer.from_crs("EPSG:4326", "EPSG:25833", always_xy=True)
KIND = {"0": "tram", "3": "bus", "4": "ferry", "6": "cable", "7": "cable", "2": "sbahn", "1": "sbahn"}
DOW = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def rd(name):
    with open(SRC / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def ostern(y):
    a, b, c = y % 19, y // 100, y % 100
    h = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    k = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7
    m = (a + 11 * h + 22 * k) // 451
    return dt.date(y, (h + k - 7 * m + 114) // 31, (h + k - 7 * m + 114) % 31 + 1)


def feiertage(y):
    """Gesetzliche Feiertage in Sachsen, dazu Heiligabend und Silvester (eigener Fahrplan)."""
    o, weihnacht = ostern(y), dt.date(y, 12, 25)
    advent4 = weihnacht - dt.timedelta(days=weihnacht.weekday() + 1)
    fest = {dt.date(y, m, d) for m, d in ((1, 1), (5, 1), (10, 3), (10, 31), (12, 24), (12, 25), (12, 26), (12, 31))}
    return fest | {o + dt.timedelta(days=n) for n in (-2, 0, 1, 39, 49, 50)} | {advent4 - dt.timedelta(days=32)}


def secs(t):
    h, m, s = t.split(":")
    return int(h) * 3600 + int(m) * 60 + int(s)


def main():
    cal = rd("calendar.csv")
    exc = rd("calendar_dates.csv")
    start = min(dt.datetime.strptime(c["start_date"], "%Y%m%d").date() for c in cal)
    def active(day):
        ds = day.strftime("%Y%m%d")
        on = {c["service_id"] for c in cal if c[DOW[day.weekday()]] == "1" and c["start_date"] <= ds <= c["end_date"]}
        for e in exc:
            if e["date"] == ds:
                (on.add if e["exception_type"] == "1" else on.discard)(e["service_id"])
        return on
    trips = {r["trip_id"]: r for r in rd("trips.csv")}
    je_dienst = Counter(r["service_id"] for r in trips.values())
    # Wochen ohne Feiertag ab Fahrplanbeginn, daraus die mit dem stärksten Werktag. Früher galt fest der Mittwoch der ersten vollen Woche:
    # Das war der Buß- und Bettag 2026, im Spiel fuhren Bahnen und Busse deshalb werktags nach dem Sonntagsfahrplan.
    d0 = start + dt.timedelta(days=(7 - start.weekday()) % 7)
    ende = max(dt.datetime.strptime(c["end_date"], "%Y%m%d").date() for c in cal)
    wahl = []
    for w in range(10):
        mo = d0 + dt.timedelta(days=7 * w)
        woche = [mo + dt.timedelta(days=n) for n in range(7)]
        if woche[6] > ende or any(t in feiertage(t.year) for t in woche):
            continue
        fahrten = [sum(je_dienst[s] for s in active(t)) for t in woche]
        print(f"  Woche ab {mo}: Fahrten Mo bis So {fahrten}")
        n = max((1, 2, 3), key=lambda i: fahrten[i])
        wahl.append((fahrten[n], -w, {"wt": woche[n], "sa": woche[5], "so": woche[6]}))
    days = max(wahl, key=lambda x: x[:2])[2]
    act = {k: active(v) for k, v in days.items()}
    routes = {r["route_id"]: r for r in rd("routes.csv")}
    agency = {}
    for r in rd("agency.csv"):
        agency[r["agency_id"]] = r["agency_name"]
    stops_src = {r["stop_id"]: r for r in rd("stops.csv")}
    st = defaultdict(list)
    with open(SRC / "stop_times.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            st[r["trip_id"]].append((int(r["stop_sequence"]), r["stop_id"], secs(r["departure_time"] or r["arrival_time"])))
    stop_idx, stops_out = {}, []

    def sidx(sid):
        if sid not in stop_idx:
            s = stops_src[sid]
            e, n = TO_UTM.transform(float(s["stop_lon"]), float(s["stop_lat"]))
            stop_idx[sid] = len(stops_out)
            stops_out.append([s["stop_name"], round(e - 411000.0, 1), round(-(n - 5656200.0), 1)])
        return stop_idx[sid]
    pat = {}
    for tid, lst in st.items():
        tr = trips.get(tid)
        if tr is None or len(lst) < 2:
            continue
        lst.sort()
        r = routes[tr["route_id"]]
        key = (tr["route_id"], tuple(s for _, s, _ in lst))
        t0 = lst[0][2]
        p = pat.get(key)
        if p is None:
            p = pat[key] = {"ref": r["route_short_name"].replace("F ", "F"), "kind": KIND.get(r["route_type"], "bus"),
                            "agency": agency.get(r["agency_id"], ""), "head": stops_src[lst[-1][1]]["stop_name"],
                            "stops": [sidx(s) for _, s, _ in lst], "t": [t - t0 for _, _, t in lst],
                            "dep": {"wt": [], "sa": [], "so": []}}
        for k in act:
            if tr["service_id"] in act[k]:
                p["dep"][k].append(t0)
    lines = []
    for p in pat.values():
        if not any(p["dep"].values()):
            continue
        for k in p["dep"]:
            p["dep"][k] = sorted(set(p["dep"][k]))
        lines.append(p)
    lines.sort(key=lambda p: (p["kind"], len(p["ref"]), p["ref"], -len(p["dep"]["wt"])))
    out = {"source": "gtfs.de – Soll-Fahrplandaten, bereitgestellt von DELFI e.V.",
           "days": {k: v.strftime("%Y%m%d") for k, v in days.items()}, "stops": stops_out, "lines": lines}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    n = defaultdict(lambda: [0, 0])
    for p in lines:
        n[p["kind"]][0] += 1
        n[p["kind"]][1] += len(p["dep"]["wt"])
    print(f"{len(lines)} Fahrwege, {len(stops_out)} Halte, {OUT.stat().st_size / 1e6:.1f} MB; Tage {out['days']}")
    for k, (a, b) in sorted(n.items()):
        print(f"  {k}: {a} Fahrwege, {b} Fahrten am Werktag")
    for ref in ("3", "11", "62"):
        ps = [p for p in lines if p["ref"] == ref][:2]
        for p in ps:
            d = p["dep"]["wt"]
            gaps = sorted(b - a for a, b in zip(d[:-1], d[1:]))
            print(f"  Linie {ref} -> {p['head']}: {len(p['stops'])} Halte, Fahrzeit {p['t'][-1] // 60} min, {len(d)} Fahrten, "
                  f"Takt (Median) {gaps[len(gaps) // 2] // 60 if gaps else '-'} min, erste {d[0] // 3600}:{d[0] % 3600 // 60:02d}" if d else f"  Linie {ref}: nur Wochenende")


if __name__ == "__main__":
    main()
