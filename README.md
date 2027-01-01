# Map44 – Dresden

Ein Open-World-Spiel in **ganz Dresden**: 117 Kacheln à 2 × 2 km, gebaut aus offenen Geodaten (Gelände, Luftbilder,
3D-Gebäude, Straßen, Bäume, Haltestellen). Fahr durch die Altstadt, über die Elbbrücken, neben echten DVB-Linien her –
mit Verkehr, Fußgängern, Straßenbahnen und Bussen nach Fahrplan, Tag/Nacht und Wetter. Gebaut mit Godot 4.7.

*An open-world driving game set in all of Dresden, generated from open geodata (terrain, aerial imagery, 3D buildings,
streets, street trees, transit stops). Installers below download the game (~2.5 GB) and the map data (~5 GB once; updates only fetch changed map packs).*

## Schnell installieren

**Linux** (x86_64) – im Terminal:

```bash
curl -fsSL https://raw.githubusercontent.com/fromCharCode/map44/main/install/install.sh | bash
```

Danach starten mit `map44` oder über das Startmenü („Map44 – Dresden“).

**Windows 10/11** (x64) – in PowerShell:

```powershell
irm https://raw.githubusercontent.com/fromCharCode/map44/main/install/install.ps1 | iex
```

Danach starten über Startmenü oder Desktop („Map44 Dresden“). Windows SmartScreen kann beim ersten Start warnen
(das Spiel ist nicht signiert): „Weitere Informationen“ → „Trotzdem ausführen“.

**macOS 11+** (Apple Silicon und Intel) – im Terminal:

```bash
curl -fsSL https://raw.githubusercontent.com/fromCharCode/map44/main/install/install-macos.sh | bash
```

Die App landet als `Map44` in `~/Applications` (Finder, Launchpad, oder `map44` im Terminal), die Kartendaten im
Benutzer-Datenordner des Spiels (`~/Library/Application Support/Godot/app_userdata/Dresden/data`). Die App ist nur
ad-hoc signiert (nicht notarisiert): Meldet macOS beim ersten Start, sie sei nicht verifiziert, unter
Systemeinstellungen → Datenschutz & Sicherheit „Trotzdem öffnen“ wählen.

Alle Installer laden die neueste Version aus den [Releases](https://github.com/fromCharCode/map44/releases), prüfen die
Prüfsummen und setzen abgebrochene Downloads fort. Erneut ausführen = Update (die Kartendaten werden nur neu geladen,
wenn sich ihre Version ändert). Deinstallieren unter Linux/macOS: `… install.sh | bash -s -- --uninstall` bzw.
`… install-macos.sh | bash -s -- --uninstall`.

Beim ersten Start übersetzt der Grafiktreiber die Shader, und das Spiel legt Zwischenspeicher für Straßen und Brücken an. Das
dauert einmalig einige Minuten, danach lädt es deutlich schneller.

**Manuell:** Das Spielpaket liegt wegen der Größengrenze von GitHub in Teilen vor. Alle Teile eines Systems aus dem neuesten
Release laden und zusammensetzen, danach entpacken:

```bash
cat map44-linux-x86_64.zip.* > map44-linux-x86_64.zip                                             # Linux, macOS
copy /b map44-windows-x86_64.zip.001+map44-windows-x86_64.zip.002 map44-windows-x86_64.zip        # Windows (cmd)
```

Die Pakete der Kartendaten nennt das Manifest `map44-data-v….manifest` im zugehörigen Daten-Release (`data-v…`), je Zeile mit
dem Release, in dem das Paket liegt. Sie kommen in denselben Ordner (es entsteht `data/`), dann `map44.x86_64` bzw.
`map44.exe` starten.

### Systemanforderungen

- 64-Bit Linux, Windows 10/11 (Vulkan) oder macOS 11+ (Metal), möglichst eine Grafikkarte mit 8 GB Speicher
- 16 GB RAM, rund 15 GB freier Platz während der Installation (danach rund 9 GB)
- Seit Version 0.5.0 ist die Grafik deutlich anspruchsvoller. Gemessen auf einem Apple M5 Pro in 1080p: rund 40 bis 55
  Bilder pro Sekunde. Auf schwächeren Geräten die Grafikstufe mit F2 senken. Über 1200 Bildzeilen rechnet das Spiel intern
  kleiner und skaliert mit FSR 2 bzw. MetalFX hoch. Unter Windows und Linux senkt es bei automatischer Auflösung die innere
  Auflösung von selbst ein Stück, wenn die Grafikkarte keine 60 Bilder pro Sekunde schafft
- Der allererste Start dauert einige Minuten, weil die Grafikkarte die Shader vorbereitet. Danach geht es schnell
- Ruckelt es, hilft das Leistungsprotokoll `leistung.txt` weiter. Windows: `%APPDATA%\Godot\app_userdata\Dresden`,
  Linux: `~/.local/share/godot/app_userdata/Dresden`, macOS: `~/Library/Application Support/Godot/app_userdata/Dresden`

## Steuerung

| Aktion | Tastatur | Gamepad (Xbox-Belegung) |
|---|---|---|
| Gas / Bremse / Lenken | W / S / A, D (oder Pfeiltasten) | RT / LT / linker Stick |
| Handbremse | Leertaste | RB |
| Kamera wechseln / zurückschauen | C / B (halten) | Y / LB (halten) |
| Umschauen | Maus | rechter Stick |
| Licht / Hupe | L / X | Steuerkreuz hoch / L3 |
| Tempomat an/aus, ±5 km/h | V, Punkt / Komma | Steuerkreuz runter, links / rechts |
| Befehlsübersicht | H | |
| Gang hoch / runter | E / Q | A / X |
| Automatik ↔ Manuell | F | R3 |
| Karte | M | Steuerkreuz runter oder Back |
| Auto zurücksetzen | R | B |
| Aus- und einsteigen | Eingabe | Y halten, zu Fuß Y |
| Taxi herbeirufen (zu Fuß) | P | B |
| Gehen / rennen / springen | W, A, S, D / Umschalt / Leertaste | linker Stick / A oder RB / X |
| Figur wechseln (zu Fuß) | F | Steuerkreuz hoch |
| In Bahn, Bus, Bergbahn oder Dampfer ein- und aussteigen | Eingabe | Y |
| Mitfahren: Platz wechseln / Ansicht wechseln | W, A, S, D / C | linker Stick / X |
| Dampfer steuern: Maschinentelegraf / Ruder / Dampfpfeife | W, S / A, D / Leertaste | |
| Tageszeit vor / zurück | T / G | Steuerkreuz rechts / links |
| Reparieren, Wetter | F5, F6 | |
| Straße wählen (Teleport) | F3 | |
| Grafikqualität, Schaden an/aus | F2, F4 | |
| Leistung an dieser Stelle messen | F8 | |
| Pause / Menü | Esc | Start |

## Was drin ist

- Ganz Dresden aus Geodaten: Gelände (DGM1), Luftbilder, 3D-Gebäude (LoD2) mit Fassaden nach Baujahr, Bauart und
  Stadtteil. Viele Wandfarben sind an Straßenfotos abgelesen, Erker und Klinker nur gesetzt, wo sie belegt sind
- Eigene Modelle der Altstadt (Frauenkirche, Hofkirche, Residenzschloss, Zwinger, Semperoper, Brühlsche Terrasse,
  Neumarkt, Kulturpalast …), dazu Bauten in Neustadt, Loschwitz, Pillnitz und weiteren Stadtteilen, Kirchen, Denkmäler und
  das Hochhaus am Pirnaischen Platz mit „Naddl und Ronny siegt“
- Löbtau als Schwerpunkt: Kesselsdorfer, Tharandter, Reisewitzer, Burgk- und Grumbacher Straße, Friedens- und
  Hoffnungskirche, Annenfriedhof, Weißeritz mit ihren Brücken und das Heizkraftwerk Nossener Brücke
- Blasewitz mit 418 einzeln nachgebauten Häusern: Schillerplatz, Loschwitzer Straße mit der Villa Ilgen, die Villen am
  Elbufer, Tolkewitzer, Draeseke- und Maystraße, dazu Vorgärten, Zäune und Pforten
- Postplatz mit Käseglocke und Postmeilensäule, World Trade Center, Freiberger Straße, Haus der Presse, Messegelände,
  Huschhalle, Dynamo-Stadion, Elbepark und Simmel-Center, dazu die Bahnbögengalerie mit den echten Wandbildern
- Zum Betreten: Hauptbahnhof, Bahnhof Neustadt, Eisenbahnmuseum mit Drehscheibe und Führerständen, Straßenbahnmuseum
  Trachenberge, Eishalle und Ballsporthalle
- Trachenberge, Maxim-Gorki-, Hans-Sachs-, Wald- und Rückertstraße mit ihren Kleingärten, dazu die Wertstoffhöfe
- Mitfahren in Straßenbahn, Bus, Standseilbahn und Schwebebahn
- Die Schiffe der Weißen Flotte mit ihren Anlegestellen, zum Mitfahren und selbst Steuern
- Tageslicht mit gerechneten Wolken, Regen, nassen Straßen und beleuchteten Nächten
- Straßen in echter Breite (aus dem öffentlichen Straßenraum abgeleitet), Gehwege bis zur Hauskante, Granit-Bordsteine,
  Markierungen, Ampeln, Verkehrszeichen; Gehwegbeläge je Viertel; über 120 000 echte Bäume aus dem Dresdner
  Baumkataster (Art, Höhe, Standort) mit Baumscheiben; Grünstreifen und Allee-Mittelstreifen als Rasen; Plätze wie
  der Altmarkt als gepflasterte Freiflächen
- Brücken nach Recherche: Sandstein-Bogenbrücken (Augustus-, Albert-, Marienbrücke …) mit echten Bögen, Stirnring,
  Konsolgesims und Pfeilern, Geländer je Bauwerk (Stein, Stahl in Originalfarbe, Glaswände), Blaues Wunder als
  Stahlfachwerk, Waldschlößchenbrücke mit Stahlbogen und V-Streben, Eisenbahnüberführungen der Hochlegung als
  Blechträger auf Sandsteinwiderlagern mit Gussstützen, Fachwerkbrücken (Hafenbrücken); Deckhöhen per
  Oberflächenmodell (DOM1) korrigiert; auf den Brücken Fahrbahn in echter Breite und Spurzahl (Recherche bzw. Deckbreite),
  erhöhte Gehwege mit Bordstein, Schotterbett und Gleise auf Bahnbrücken, Fahrleitung über Straßenbahnbrücken;
  Pfeiler, Stützen und Widerlager stehen nie auf Straßen, Gleisen oder Wegen darunter, Unterführungen haben
  Lichtraumhöhe. Anstelle der 2024 eingestürzten Carolabrücke steht die Königin-Carola-Brücke von 1895 mit
  Steinbögen, Pavillons und Figurenschmuck
- Dichter Verkehr mit Vorfahrt, Ampeln, Spurwechseln und unterschiedlichen Fahrweisen, Fußgänger, Buslinien (OSM) mit
  Zielanzeigen
- Straßenbahnen der DVB (NGT D12DD und NGT DX DD, maßstäblich nachgebaut) auf ihren echten Linien mit Zielanzeigen,
  Haltestellen an allen 1 761 echten Steigen: Masten mit Linien und Zielen, Bahnsteige mit Bordhöhe,
  Blindenleitstreifen und Schutzgittern an Inseln, Wartehallen, Abfahrtstafeln im DVB-Format („3 Wilder Mann 2“, Takt
  nach Tageszeit, echte Bahnen live)
- Zu Fuß durch die Stadt: aussteigen, laufen, rennen, Treppen steigen und das Taxi von überall herbeirufen. Der Verkehr hält
  vor der Figur an, Schritte klingen nach Untergrund, sechs Figuren zur Wahl
- Fahrphysik mit Reifenmodell, Federung, ABS/ESP, Reifenspuren. Unfälle verformen das Blech an der getroffenen Stelle,
  Scheiben und Leuchten brechen, Teile lösen sich
- Autobahnen A 4, A 13 und A 17 in echter Streifenzahl mit Standstreifen, Markierung und Leitpfosten nach Regelwerk,
  Schutzplanken und Lärmschutzwänden, Autobahndreiecken und Anschlussstellen, wegweisender Beschilderung mit echten
  Zielen und Verkehrsbeeinflussung, die nach Uhrzeit und Nässe schaltet. Wo kein Limit gilt, fährt der Verkehr auch schnell
- Befahrbare Straßentunnel (Coschütz und Dölzschen auf der A 17, Bramschstraße, Wiener Platz, Waldschlößchen,
  Altfranken und weitere) mit Portalbauwerken, Notausgängen, Beleuchtung und Markierungen

Noch nicht drin: Fahrplan nach echtem DVB-Fahrplan (bisher Takt nach Tageszeit).

## Aus dem Quellcode starten (Entwickler)

1. [Godot 4.7.1](https://godotengine.org/download) installieren.
2. Kartendaten holen: entweder die Daten-Zips aus dem Release nach `data/` entpacken und `MAP44_DATA=<pfad>/data`
   setzen, oder selbst bauen (siehe unten).
3. `./start_dresden.sh` (bzw. `godot --path godot`).

Pipeline (Python 3 mit `.venv`, siehe `tools/`): `tools/run_tile.sh E,N` baut eine Kachel (Luftbild, Gelände, Stadt),
`tools/rebuild_city.sh E,N` nur Stadt + Vegetation; alle Kacheln: `xargs -P 6 -I{} bash tools/rebuild_city.sh {} <
data/raw/tile_order.txt`, danach einmal `tools/tunnels.py` (Tunnel über Kachelgrenzen). Nur Brückenbauwerke und
Deckaufbau neu: `bash tools/post_bridges.sh` (bridge_arches + bridge_decks für alle Kacheln, dann tunnels.py).
Brückenprüfung ohne Fahren (lädt je Kachel das 3×3-Umfeld, prüft auf und unter jeder Brücke ein Fahrzeug mittig in
jeder Spur): `godot --headless --path godot -- --cam=0,0,0,-30,80 --bridgeaudit [--auditout=<json>]`;
Durchfahrt mit Fahrphysik: `--drive=x,z --routetest=<kachel>:<weg-id>` bzw. `--routelist=<json>`. Release-Pakete:
`tools/package_release.sh <version> <datenversion> [vorherige]` – Kartendaten in 2×2-km-Paketen; Pakete mit
unverändertem Inhalt verweist das Manifest auf das ältere Release, hochzuladen ist nur `dist/UPLOAD_DATA`. Spielpakete über
1,9 GB teilt `tools/split_release.py`, die Installer setzen sie wieder zusammen. Erster
Vollbau (Vorversion ohne Manifest) mit `MAP44_FULL_DATA=1`. **Alte `data-v*`-Releases nie löschen** – neuere Manifeste
verweisen auf ihre Pakete. Installer-Test: `tools/test_installer.sh`.

## Daten und Lizenzen

Die Geodaten stammen aus offenen Quellen und dürfen mit Namensnennung weitergegeben werden. Vollständige Liste:
[THIRD_PARTY.md](THIRD_PARTY.md). Kurz:

- © GeoSN – Staatsbetrieb Geobasisinformation und Vermessung Sachsen (Luftbilder, DGM/DOM, LoD2, ALKIS), dl-de/by-2-0
- © OpenStreetMap-Mitwirkende, ODbL (Straßen, Linien, Haltestellen, POIs) – die abgeleiteten Kartendaten stehen
  unter der ODbL
- © Landeshauptstadt Dresden (Baumkataster, Haltestellen-Barrierefreiheit, Stadtstrukturtypen, Straßenflächen),
  dl-de/by-2-0
- © Statistische Ämter des Bundes und der Länder, Zensus 2022 (Gebäude nach Baujahr), dl-de/by-2-0
- Soll-Fahrplandaten des Nahverkehrs: gtfs.de, bereitgestellt von DELFI e.V., CC BY 4.0 (Fahrplan der Bahnen und Busse)
- Kulturdenkmale (Baujahr, Fassadenmerkmale, Standorte von Denkmälern und Brunnen): Denkmallisten der deutschsprachigen Wikipedia, CC BY-SA 4.0
- Wandfarben vieler Gebäude: aus Straßenfotos von Mapillary abgeleitet (Bilder der Mapillary-Mitwirkenden, CC BY-SA 4.0) und
  an der Reihe „Stadtbildfotografie Dresden“ auf Wikimedia Commons abgelesen (Albrecht Voß, CC BY-SA 4.0)
- Wandbilder der Bahnbögengalerie Könneritzstraße und am Bahnhof Mitte: Fotos von DynaMoToR und C.Suthorn / cc-by-sa-4.0 / commons.wikimedia.org,
  entzerrt, zugeschnitten, Masten entfernt, Helligkeit angeglichen, die bearbeiteten Bilder ebenfalls unter CC BY-SA 4.0 (jedes Foto einzeln in THIRD_PARTY.md)
- Texturen: ambientCG (CC0), Klänge: freesound.org (CC0), Schriften: Noto (SIL OFL 1.1)

Alle 3D-Modelle (Fahrzeuge, Straßenbahnen, Haltestellen, Möbel, Bäume, Wahrzeichen) sind eigens für dieses Projekt
prozedural erzeugt (Blender-Skripte unter `tools/blender/`).
