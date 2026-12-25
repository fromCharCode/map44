"""Ostflügel des Militärhistorischen Museums"""
from mh_fluegel import *

INFO = info('mh_ost.glb', mitte(1), notes='Militärhistorisches Museum, Ostflügel')


def strahler():
    return lampen_ort(LAMPEN, mitte(1))


def bau():
    return bau_fluegel(1)
