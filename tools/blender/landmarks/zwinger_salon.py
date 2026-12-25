"""Teilmodell des Zwingers, gleiche Lage wie zwinger.glb: Mathematisch-Physikalischer Salon, Bogengalerie am Wallpavillon, nordwestliche Langgalerie mit Wandbrunnen."""
from zwinger import Zwinger, strahler  # noqa: F401  (build.py liest die Strahler aus dem Modul)

INFO = {"file": "zwinger_salon.glb", "x": 280.0, "z": -240.0, "yaw": -150.4, "teilhoehe": 99.0, "zelle": 26.0,
        "notes": "Zwinger: Mathematisch-Physikalischer Salon, Bogengalerie am Wallpavillon, nordwestliche Langgalerie mit Wandbrunnen."}


def bau():
    return Zwinger().bau('salon')
