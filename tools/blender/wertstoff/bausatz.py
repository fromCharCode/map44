"""Bausatz der Dresdner Wertstoffhöfe: schreibt godot/assets/models/wertstoff/bausatz.glb, je Teil ein Netz nah und ein Netz fern.

Aufruf: venv/bin/python tools/blender/wertstoff/bausatz.py   (reines Python mit numpy, ohne Blender)
"""
import os

import behaelter as be
import fahrzeuge as fa
import fuellung as fu
from satz import schreibe

ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "godot", "assets", "models", "wertstoff", "bausatz.glb")
TEILE = {"mulde": be.mulde, "mulde_deckel": be.mulde_deckel, "mulde_kunst": be.mulde_kunst, "abroll": be.abroll, "presse": be.presse, "rollbehaelter": be.rollbehaelter,
         "rollbehaelter_gelb": be.rollbehaelter_gelb, "tonne": be.tonne, "kleider": be.kleider, "gitterbox": be.gitterbox, "ibc": be.ibc,
         "f_gruen": fu.gruen, "f_holz": fu.holz, "f_schrott": fu.schrott, "f_pappe": fu.pappe, "f_schutt": fu.schutt, "f_sperr": fu.sperr,
         "absetzkipper": fa.absetzkipper, "radlader": fa.radlader, "sammelwagen": fa.sammelwagen, "bagger": fa.bagger, "anhaenger": fa.anhaenger, "buero": fa.buero, "tafel": fa.tafel, "hoftafel": fa.hoftafel, "hoftafel2": fa.hoftafel2,
         "weissgeraete": fa.weissgeraete, "silo": fa.silo}

if __name__ == "__main__":
    knoten = {}
    for nm, bau in TEILE.items():
        knoten[nm + "_nah"] = bau(True)
        knoten[nm + "_fern"] = bau(False)
    schreibe(ZIEL, knoten)
