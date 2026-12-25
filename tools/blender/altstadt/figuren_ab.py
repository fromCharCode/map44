"""Bauplastik von Schloss Albrechtsberg: vier antikische Gewandstatuen der Attika, jede in zwei Gegenrichtungen aufgestellt."""
from figuren import V3, Heiliger

FIG = {
    # erhobener Arm über dem Kopf, der Mantel hängt über den anderen
    'ab_a': Heiliger(141, 1, kopf='locken', mantel=-1, armr=(V3(.235, .90, -.03), V3(.08, 1.03, -.05)), arml=(V3(-.205, .62, .01), V3(-.17, .47, -.10)), schritt=.06, dreh=.15),
    # Arme gesenkt, eine Hand hält den Gewandsaum
    'ab_b': Heiliger(142, -1, kopf='locken', mantel=1, armr=(V3(.205, .61, .01), V3(.16, .45, -.09)), arml=(V3(-.20, .62, -.01), V3(-.03, .60, -.15)), schritt=.07, dreh=-.2),
    # Hand am Kinn, der andere Arm stützt den Ellbogen
    'ab_c': Heiliger(143, 1, kopf='bart', mantel=1, armr=(V3(.17, .61, -.08), V3(.06, .82, -.13)), arml=(V3(-.195, .60, -.02), V3(.05, .60, -.16)), schritt=.05, dreh=.1),
    # Blick zum Hang, ein Arm nach vorn angewinkelt
    'ab_d': Heiliger(144, -1, kopf='locken', mantel=-1, armr=(V3(.215, .63, .0), V3(.22, .52, -.16)), arml=(V3(-.235, .88, -.02), V3(-.10, 1.02, -.07)), schritt=.06, dreh=.2),
}
