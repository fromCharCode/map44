"""Dampflokomotive 19 017 im Eisenbahnmuseum, Maße in loklib.py"""
from loklib import LOK19, dampflok

INFO = {'file': 'lok_19.glb', 'teilhoehe': 99.0, 'zelle': 60.0, 'boden': -.1, 'ao_weite': 2.5, 'notes': 'Eigenes Modell nach Maßen und Fotos'}


def bau():
    return dampflok(LOK19)
