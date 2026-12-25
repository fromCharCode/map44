"""Westhälfte der Hallen, siehe hbf_dach.py"""
from hbf_dach import bau_halb, info_halb, strahler_halb
from hbflib import teile

INFO = info_halb(False)


def bau():
    return bau_halb(False)


def strahler():
    return strahler_halb(False)
