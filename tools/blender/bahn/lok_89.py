"""Dampflokomotive 89 6009 im Eisenbahnmuseum, Maße in loklib.py"""
from bahnlib import aussen
from loklib import LOK89, dampflok

INFO = {'file': 'lok_89.glb', 'teilhoehe': 99.0, 'zelle': 60.0, 'boden': -.1, 'ao_weite': 2.5, 'notes': 'Eigenes Modell nach Maßen und Fotos'}


def bau():
    return aussen(dampflok(LOK89))         # steht auf der Drehscheibe im Freien
