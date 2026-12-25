"""Bronzefigur im Garten von Schloss Eckberg: Jüngling mit Lendentuch, beide Arme erhoben."""
from figuren import V3
from figuren_alt import Akt

FIG = {
    'eck_bronze': Akt(151, 1, armr=(V3(.215, .92, -.02), V3(.13, 1.10, -.05)), arml=(V3(-.205, .91, -.03), V3(-.14, 1.12, -.04)), neig=-.12, dreh=.1, tuch=0, haar='locken', schurz=True),
}
