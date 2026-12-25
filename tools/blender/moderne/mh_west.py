"""Westflügel des Militärhistorischen Museums"""
from mh_fluegel import *

INFO = info('mh_west.glb', mitte(-1), notes='Militärhistorisches Museum, Westflügel')


def strahler():
    return lampen_ort(LAMPEN, mitte(-1))


def bau():
    return bau_fluegel(-1)
