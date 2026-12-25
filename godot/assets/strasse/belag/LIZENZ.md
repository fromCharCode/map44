# Belag der Wege, Plätze und Grünflächen

`<kachel>.json` enthält ein PNG (Base64), 1 m je Pixel, Grünkanal = 128 + 4 * Kennzahl des Belags. Kennzahlen und Erzeugung
stehen in `tools/wegebelag.py`, gelesen werden die Dateien in `scripts/terrain.gd` (`_path_image`).

Abgeleitet aus OpenStreetMap (`surface`, `landuse`, `leisure`, `natural`), Abruf 24.12.2026.
© OpenStreetMap-Mitwirkende, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Die Dateien stehen ebenfalls unter der ODbL.
