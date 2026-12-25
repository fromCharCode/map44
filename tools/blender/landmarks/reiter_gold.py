"""Goldener Reiter auf dem Neustädter Markt: August der Starke in Blattgold, Postament von Constantin Lipsius. Formen in reiter.py."""
import reiter

INFO = {"file": "reiter_gold.glb", "zelle": 60.0, "teilhoehe": 60.0, "ao_weite": 1.6,
        "notes": "Goldener Reiter: Haltung und Postament nach Fotos vermessen (84 Bildpunkte je Meter), Inschriften beider Langseiten."}


def strahler():
    return reiter.spots(7.5, .5, 900.0) + reiter.spots(11.0, 7.0, 700.0)


def bau():
    return reiter.sockel_gold()
