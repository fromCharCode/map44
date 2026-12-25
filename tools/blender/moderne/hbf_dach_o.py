"""Osthälfte der Hallen, siehe hbf_dach.py"""
from hbf_dach import bau_halb, info_halb, strahler_halb
from hbflib import teile

INFO = info_halb(True)


def bau():
    return bau_halb(True)


def strahler():
    return strahler_halb(True)
