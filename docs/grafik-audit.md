# Grafik-Audit und Umbauplan

Stand: 23.12.2026, Ausgangsversion 0.4.20, Godot 4.7.1 (Forward+), gemessen auf Apple M5 Pro in 1080p.
Grundlage: 11 Vergleichsbilder an festen Kamerapunkten, dazu Nahaufnahmen rund um Schlossplatz und Elbufer sowie
eine Auswertung aller 117 Kartenkacheln (237 532 Gebäudeteile).

## Kurzfassung

Die Datenbasis ist gut: echte Gebäudeumrisse, Straßenbreiten, Baumstandorte und Fahrpläne. Der Eindruck „2010“ entsteht
durch die Darstellung. Die drei stärksten Ursachen waren eine Farbkorrektur, die alle Schatten blaugrün färbte, fehlendes
indirektes Licht und Oberflächen ohne Struktur und Verschleiß. Dazu kommen echte Fehler wie schwebende Wände.

## Befunde

Kosten: Bildzeit in 1080p auf der Testmaschine, soweit gemessen. „offen“ heißt noch nicht gemessen.

### Licht, Himmel, Farbe

| Befund | Warum es stört | Lösung | Kosten | Verträglichkeit |
|---|---|---|---|---|
| Farb-LUT färbt Schatten blaugrün und Lichter beige | Grauer Stein und Asphalt wirken künstlich, alle Materialien sehen gleich aus | LUT ab, neutrale AgX-Abstimmung | keine | alter Zustand per `DRESDEN_GFX="lut=1"` abrufbar |
| Kein indirektes Licht | Schattenseiten flach, Durchgänge so hell wie die Straße | SDFGI mit 6 Kaskaden auf Stufe „Hoch“ | rund 2,3 ms, rund 510 MB Grafikspeicher | Stufen „Mittel“ und „Niedrig“ unverändert ohne SDFGI |
| Himmel und Sonne nicht im richtigen Verhältnis | Umgebungslicht musste künstlich verstärkt werden | gemeinsames Streuungsmodell für Himmel und Sonnenfarbe | offen | gleiche Schnittstelle (`set_time`, `set_weather`) |
| Flache, bräunliche Wolken | Himmel füllt oft das halbe Bild | Wolkenkarte per Compute-Shader, kachelweise über mehrere Bilder gerechnet, mit Federwolken und strukturierter Regendecke | 10,9 ms statt 19,1 ms je Bild (doppelte Auflösung, ohne Himmel 8,6 ms) | `cloud_map.gd`, `cloud_map.glsl`, `sky.gdshader` |
| Schatten hoher Häuser fehlen nah an der Kamera und bei tiefer Sonne | Abendsonne scheint durch ganze Häuserzeilen, helle Flecken im Schatten | Schattenwerfer bis 300 m zur Sonne hin statt 20 m, Stufen fest in Metern (9, 36, 135 m) für scharfe Kanten in der Nähe | noch zu messen | `env_manager.gd` |
| Nachts schwarzer Vordergrund abseits der Laternen | Elbufer und Wiesen nicht zu erkennen | helleres Mondlicht, nachts mehr indirektes Licht vom Himmel der Stadt | keine | `env_manager.gd` |
| Große Kreuzungen ohne Laternen | Pirnaischer Platz nachts dunkel | 257 zusätzliche Laternen (nicht unter niedrigen Brücken) aus `tools/lamp_fill.py`, Kartendaten unverändert | noch zu messen | `lamp_fill.json` löschen genügt zum Zurücknehmen |
| Wetter springt um | Schnitt statt Übergang | alle Wetterwerte gleiten 14 s, Regen setzt nach den Wolken ein | keine | `snap_weather()` für Werkzeuge |
| Belichtung zieht dunkle Bilder zu weit hoch | unter Bäumen und in schattigen Gassen brennen Himmel und besonnte Flächen aus | feste Untergrenze der Belichtungsautomatik je nach Sonnenstand, Wetter und Nacht | keine | `env_manager.gd` (`set_time`), geprüft an der Frauenkirche, auf der Wiese und am Pirnaischen Platz bei Sonne, Regen, Abend und Nacht |
| Regen und Abend zu dunkel im Schatten | Fassaden und Wiesen verlieren die Zeichnung | mehr indirektes Licht bei Regen und tiefer Sonne (1,6-fach) und nachts (2,4-fach), mittags unverändert | keine | `env_manager.gd` (`sdfgi_energy`) |
| Starke Vignette und Schärfung | heller Saum an Kanten, Videolook | zurückgenommen, Schärfung begrenzt | keine | nur `post_fx.gdshader` |

### Geometriefehler

| Befund | Ursache | Lösung |
|---|---|---|
| Ständehaus am Schlossplatz schwebt teilweise | LoD2 zerlegt den Bau in über 20 Teile. Teile, die mindestens 1 m über dem tiefsten Teil liegen und unter denen kein anderes Teil liegt, galten als Überbau und blieben unten offen | Teile ohne Weg darunter bis zum Gelände führen. Stadtweit 145 Teile, unter anderem Semperoper, Zwinger, Kunstakademie |
| Fensterreihen passen nicht zum Boden | Geschosszahl aus LoD2 unplausibel (Ständehaus: 27,6 m mit 11 Geschossen, also 2,5 m je Geschoss) | Geschosshöhe nach Baustil und Nutzung herleiten |
| Hofkirche mit offener Stelle am Dach, schwarzen Portalsäulen | Modellfehler | Modell neu aufbauen |
| Hügel im Pflaster am Schlossplatz | Geländemodell enthält Rampen und Terrassenreste | Gelände in befestigten Flächen glätten |

### Oberflächen

| Befund | Lösung |
|---|---|
| Fassaden ohne Putzstruktur und Verwitterung, Zierteile einfarbig | Struktur, Regenläufer, Sockelschmutz, passende Materialien für Zierteile |
| Fenster als dunkle Flächen, Schaufenster als farbige Blöcke | Spiegelung nach Blickwinkel, Innenräume mit Tiefe, nachts unterschiedlich helle Räume |
| Asphalt fleckig, Ränder ohne Bordstein, Belagskanten gezackt | Körnung, Flicken, Risse, Bordsteine, geglättete Belagskanten |
| Plätze zu hell, Platten holzartig gestreift | richtige Helligkeit, Granit- und Sandsteinpflaster |
| Elbe wie graue Folie, helle Flächen am fernen Ufer | mehrskalige Wellen, Trübung nach Tiefe, weicher Ufersaum |

### Modelle

| Befund | Lösung |
|---|---|
| Bäume klumpig und übersättigt, Wiese fast leer | Laub mit Durchlicht, weiche LOD-Übergänge, dichtes Gras im Nahbereich |
| Fahrzeuge vereinfacht, sehr viele weiße Autos | Modelle mit Fugen, Felgen und Leuchten, Farbverteilung nach Zulassungen |
| Fußgänger grob | Proportionen, Kleidung, Variation |
| Wahrzeichen vereinfacht | neue Blender-Skripte für Hofkirche, Semperoper, Hausmannsturm, Zwinger |
| Brücken einfarbig, Unterseiten zu hell | Quaderlagen, Bogensteine, Patina, Wasserlinie |

## Reihenfolge

1. Licht, Himmel, Wetter, Farbe. Wirkt auf jedes Bild und bestimmt, wie Materialien abgestimmt werden.
2. Gemeldete Fehler in der Altstadt.
3. Parallel: Fassaden, Straßen, Vegetation, Wahrzeichen, Brücken und Wasser, Fahrzeuge und Fußgänger.
4. Zusammenführung, Prüfung an festen Kamerapunkten, Fahrtest, Leistung, Grafikstufen.

## Bewertete Verfahren

| Verfahren | Entscheidung | Grund |
|---|---|---|
| SDFGI | ja, nur „Hoch“ | passt zur großen, zur Laufzeit aufgebauten Stadt |
| VoxelGI, Lightmaps | nein | brauchen vorberechnete, feste Szenen; die Stadt entsteht beim Laden und die Sonne wandert |
| SSR | ja, ab „Mittel“ | nasse Straßen und Wasser |
| Reflection Probes | in Prüfung | mitwandernde Sonde könnte Fensterspiegelungen verbessern, kostet aber je Aktualisierung |
| SSAO, SSIL | ja | Kontaktschatten und kleiner Lichtrückwurf |

## Prüfwerkzeug

`godot --path godot -- --cam=x,z,yaw,pitch,h --live=<ordner>` hält das Spiel offen und führt Befehle aus einer Datei aus
(Shader neu laden, Kamera, Uhrzeit, Wetter, Bild, Messung). Beschreibung in `godot/scripts/dev/live_shot.gd`.
