"""Teilmodell des Zwingers, gleiche Lage wie zwinger.glb: Französischer Pavillon mit Bogengalerie."""
from zwinger import Zwinger, strahler  # noqa: F401  (build.py liest die Strahler aus dem Modul)

INFO = {"file": "zwinger_franz.glb", "x": 280.0, "z": -240.0, "yaw": -150.4, "teilhoehe": 99.0, "zelle": 26.0,
        "notes": "Zwinger: Französischer Pavillon mit Bogengalerie."}


def bau():
    return Zwinger().bau('franz')
