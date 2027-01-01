"""Dampflokomotive 62 015 im Eisenbahnmuseum, Maße in loklib.py"""
from loklib import LOK62, dampflok

INFO = {'file': 'lok_62.glb', 'teilhoehe': 99.0, 'zelle': 60.0, 'boden': -.1, 'ao_weite': 2.5, 'notes': 'Eigenes Modell nach Maßen und Fotos'}


def bau():
    return dampflok(LOK62)
