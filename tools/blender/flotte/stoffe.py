"""Werkstoffnummern der Flotte. Reihenfolge und Zahl müssen zur Tabelle in godot/shaders/ship.gdshader passen."""
RUMPF, WASSERPASS, LINIE, DECK, PLANKEN, WEISS, MAHAGONI, LATTEN, BLECHDACH, PLANE, SCHWARZ, MESSING, KUPFER, ORANGE, CREME, BODEN, \
    POLSTER, TUCH, LAMPE, RADROT, TUNNEL, GUMMI, STAHL, KISTE, WAPPENGOLD, SCHRIFT, SCHATTEN, WAPPENROT, BLAU, LATERNE, DUNKEL, NETZ = range(32)
# Vorschaufarben (linear), nur für die schnelle Ansicht
FARBE = {RUMPF: (.72, .73, .72), WASSERPASS: (.02, .16, .07), LINIE: (.02, .22, .09), DECK: (.03, .25, .11), PLANKEN: (.36, .24, .13), WEISS: (.74, .74, .72), MAHAGONI: (.17, .055, .02),
         LATTEN: (.16, .065, .03), BLECHDACH: (.17, .19, .21), PLANE: (.72, .72, .69), SCHWARZ: (.015, .015, .017), MESSING: (.55, .36, .12), KUPFER: (.45, .08, .04), ORANGE: (.75, .17, .02),
         CREME: (.62, .54, .38), BODEN: (.16, .06, .05), POLSTER: (.12, .03, .03), TUCH: (.72, .71, .68), LAMPE: (1, .75, .4), RADROT: (.30, .025, .02), TUNNEL: (.015, .09, .045), GUMMI: (.02, .02, .02),
         STAHL: (.45, .45, .46), KISTE: (.58, .48, .26), WAPPENGOLD: (.72, .42, .05), SCHRIFT: (.015, .015, .02), SCHATTEN: (.28, .36, .44), WAPPENROT: (.5, .03, .03), BLAU: (.02, .07, .35), LATERNE: (.2, .2, .2), DUNKEL: (.01, .01, .01), NETZ: (.7, .7, .7)}
