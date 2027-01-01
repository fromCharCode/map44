"""Regionalzug, siehe zuglib.py"""
import zuglib

INFO = {'file': 'zug_wagen.glb', 'teilhoehe': 99.0, 'zelle': 60.0, 'boden': -.2, 'notes': 'Regionalzug im Hauptbahnhof, eigenes Modell'}


def bau():
    return zuglib.wagen()
