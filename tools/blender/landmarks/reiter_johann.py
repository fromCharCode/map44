"""König-Johann-Denkmal auf dem Theaterplatz, Johannes Schilling 1889. Formen in reiter.py."""
import reiter

INFO = {"file": "reiter_johann.glb", "zelle": 60.0, "teilhoehe": 60.0, "ao_weite": 1.8,
        "notes": "König-Johann-Denkmal: Reiter nach Seitenfoto vermessen, Unterbau nach Fotos aller Seiten; Maßstab aus dem Semperbau im Hintergrund und den sitzenden Personen."}


def strahler():
    return reiter.spots(9.0, .5, 1300.0) + reiter.spots(14.0, 9.0, 900.0)


def bau():
    return reiter.sockel_johann()
