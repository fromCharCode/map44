class_name Neustadt
extends Altstadt
## Modellierte Bauten der Inneren Neustadt und die Annenkirche (tools/blender/neustadt/). Einbau, Sichtweiten und
## Fernstufe erbt das Modul von altstadt.gd, hier stehen nur Liste, eigene Werkstoffe und die flache Weitstufe.
##
## Aufruf: eine Zeile in tile.gd vor dem Gebäudebau, wie bei der Altstadt.

const MODELLE := "../neustadt/"     # von Altstadt.DIR aus
const WEIT_AB := 200.0              # Abstand vom Rand eines Bauwerks, ab dem die flache Weitstufe steht

# licht: Anteil der Räume, in denen abends noch Licht brennt. tausch: Werkstoffe des Modells, die an diesem Bauwerk anders aussehen (Name im Modell: Name hier)
const BAUTEN := [
	# Japanisches Palais: vier Modelle für ein Gebäude des Stadtmodells, nur zusammen einbauen. Museum, abends fast dunkel
	{"file": "palais_portikus.glb", "x": 538.96, "y": 0.0, "z": -1040.79, "yaw": -62.993, "name": "PalaisPortikus", "gids": ["DESNATPU1000C4jy"], "licht": 0.35, "tausch": {"Stone": "SteinFront"}},
	{"file": "palais_platz.glb", "x": 538.96, "y": 0.0, "z": -1040.79, "yaw": -62.993, "name": "PalaisPlatz", "gids": ["DESNATPU1000C4jy"], "licht": 0.35, "tausch": {"Stone": "SteinFront"}},
	{"file": "palais_garten.glb", "x": 538.96, "y": 0.0, "z": -1040.79, "yaw": -62.993, "name": "PalaisGarten", "gids": ["DESNATPU1000C4jy"], "licht": 0.35, "tausch": {"Stone": "SteinPalais"}},
	{"file": "palais_seiten.glb", "x": 538.96, "y": 0.0, "z": -1040.79, "yaw": -62.993, "name": "PalaisSeiten", "gids": ["DESNATPU1000C4jy"], "licht": 0.35, "tausch": {"Stone": "SteinPalais", "Platten": "PlattenHof"}},
	# Dreikönigskirche: Schiff, Stirnseiten und Turm sind im Stadtmodell ein Gebäude
	{"file": "dreikoenig_schiff.glb", "x": 934.515, "y": 0.0, "z": -1148.92, "yaw": -35.99, "name": "DreikoenigSchiff", "gids": ["DESNATPU1000G9q7"], "licht": 0.3, "tausch": {"Stone": "SteinKirche", "Biber": "NstBiber"}},
	{"file": "dreikoenig_fronten.glb", "x": 934.515, "y": 0.0, "z": -1148.92, "yaw": -35.99, "name": "DreikoenigFronten", "gids": ["DESNATPU1000G9q7"], "licht": 0.3, "tausch": {"Stone": "SteinKirche", "Biber": "NstBiber"}},
	{"file": "dreikoenig_turm.glb", "x": 912.19, "y": 0.0, "z": -1165.14, "yaw": -35.99, "name": "DreikoenigTurm", "gids": ["DESNATPU1000G9q7"], "licht": 0.0, "tausch": {"Stone": "SteinTurm"}},
	# Sächsische Staatskanzlei: sechs Modelle mit gemeinsamem Nullpunkt, der Westkopf fehlt im Stadtmodell. Behörde, abends wenig Licht
	{"file": "kanzlei_mitte.glb", "x": 1277.015, "y": 0.0, "z": -715.406, "yaw": 20.166, "name": "KanzleiMitte", "gids": ["DESNATP1Ak0000Ug", "DESNATP1iT0000MD"], "licht": 0.3, "tausch": {"Stone": "SteinKanzlei", "Platten": "PlattenKanzlei", "Biber": "BiberKanzlei"}},
	{"file": "kanzlei_turm.glb", "x": 1277.015, "y": 0.0, "z": -715.406, "yaw": 20.166, "name": "KanzleiTurm", "gids": ["DESNATP1Ak0000Ug", "DESNATP1iT0000MD"], "licht": 0.6, "tausch": {"Stone": "SteinKanzlei", "Platten": "PlattenKanzlei", "Biber": "BiberKanzlei"}},
	{"file": "kanzlei_fluegel.glb", "x": 1277.015, "y": 0.0, "z": -715.406, "yaw": 20.166, "name": "KanzleiFluegel", "gids": ["DESNATP1Ak0000Ug", "DESNATP1iT0000MD"], "licht": 0.3, "tausch": {"Stone": "SteinKanzlei", "Platten": "PlattenKanzlei", "Biber": "BiberKanzlei"}},
	{"file": "kanzlei_west.glb", "x": 1277.015, "y": 0.0, "z": -715.406, "yaw": 20.166, "name": "KanzleiWest", "gids": ["DESNATP1Ak0000Ug", "DESNATP1iT0000MD"], "licht": 0.3, "tausch": {"Stone": "SteinKanzlei", "Platten": "PlattenKanzlei", "Biber": "BiberKanzlei"}},
	{"file": "kanzlei_ost.glb", "x": 1277.015, "y": 0.0, "z": -715.406, "yaw": 20.166, "name": "KanzleiOst", "gids": ["DESNATP1Ak0000Ug", "DESNATP1iT0000MD"], "licht": 0.3, "tausch": {"Stone": "SteinKanzlei", "Platten": "PlattenKanzlei", "Biber": "BiberKanzlei"}},
	{"file": "kanzlei_nord.glb", "x": 1277.015, "y": 0.0, "z": -715.406, "yaw": 20.166, "name": "KanzleiNord", "gids": ["DESNATP1Ak0000Ug", "DESNATP1iT0000MD"], "licht": 0.35, "tausch": {"Stone": "SteinKanzlei", "Platten": "PlattenKanzlei", "Biber": "BiberKanzlei"}},
	# Sächsisches Finanzministerium: sechs Modelle mit gemeinsamem Nullpunkt, im Stadtmodell zwei Gebäude (Nord- und Südhälfte)
	{"file": "finanz_mitte.glb", "x": 1019.58, "y": 0.0, "z": -696.33, "yaw": -6.269, "name": "FinanzMitte", "gids": ["DESNATP1Ak0000UU", "DESNATP1Ak0000UW"], "licht": 0.3, "tausch": {"Stone": "SteinFinanz", "Bossen": "BossenFinanz", "KupferBraun": "BlechFinanz"}},
	{"file": "finanz_sued.glb", "x": 1019.58, "y": 0.0, "z": -696.33, "yaw": -6.269, "name": "FinanzSued", "gids": ["DESNATP1Ak0000UU", "DESNATP1Ak0000UW"], "licht": 0.3, "tausch": {"Stone": "SteinFinanz", "Bossen": "BossenFinanz", "KupferBraun": "BlechFinanz"}},
	{"file": "finanz_ost.glb", "x": 1019.58, "y": 0.0, "z": -696.33, "yaw": -6.269, "name": "FinanzOst", "gids": ["DESNATP1Ak0000UU", "DESNATP1Ak0000UW"], "licht": 0.3, "tausch": {"Stone": "SteinFinanz", "Bossen": "BossenFinanz", "KupferBraun": "BlechFinanz"}},
	{"file": "finanz_west.glb", "x": 1019.58, "y": 0.0, "z": -696.33, "yaw": -6.269, "name": "FinanzWest", "gids": ["DESNATP1Ak0000UU", "DESNATP1Ak0000UW"], "licht": 0.3, "tausch": {"Stone": "SteinFinanz", "Bossen": "BossenFinanz", "KupferBraun": "BlechFinanz"}},
	{"file": "finanz_nord.glb", "x": 1019.58, "y": 0.0, "z": -696.33, "yaw": -6.269, "name": "FinanzNord", "gids": ["DESNATP1Ak0000UU", "DESNATP1Ak0000UW"], "licht": 0.35, "tausch": {"Stone": "SteinFinanz", "Bossen": "BossenFinanz", "KupferBraun": "BlechFinanz"}},
	{"file": "finanz_hof.glb", "x": 1019.58, "y": 0.0, "z": -696.33, "yaw": -6.269, "name": "FinanzHof", "gids": ["DESNATP1Ak0000UU", "DESNATP1Ak0000UW"], "licht": 0.35, "tausch": {"Stone": "SteinFinanz", "Bossen": "BossenFinanz", "KupferBraun": "BlechFinanz"}},
	# Annenkirche am Freiberger Platz (Altstadtseite): Schiff, Chorwand und Turm mit gemeinsamem Nullpunkt
	{"file": "annen_schiff.glb", "x": -199.24, "y": 0.0, "z": 184.08, "yaw": 49.72, "name": "AnnenSchiff", "gids": ["DESNATPU1000IzLI"], "licht": 0.3, "tausch": {"Stone": "SteinAnnen"}},
	{"file": "annen_chor.glb", "x": -199.24, "y": 0.0, "z": 184.08, "yaw": 49.72, "name": "AnnenChor", "gids": ["DESNATPU1000IzLI"], "licht": 0.3, "tausch": {"Stone": "SteinAnnen"}},
	{"file": "annen_turm.glb", "x": -199.24, "y": 0.0, "z": 184.08, "yaw": 49.72, "name": "AnnenTurm", "gids": ["DESNATPU1000IzLI"], "licht": 0.0, "tausch": {"Stone": "SteinAnnen"}},
	{"file": "blockhaus_markt.glb", "x": 744.811, "y": 0.0, "z": -770.790, "yaw": -30.024, "name": "BlockhausMarkt", "gids": ["DESNATPU1000D6fB"], "licht": 0.3, "tausch": {"Stone": "SteinBlockhaus"}},
	{"file": "blockhaus_seiten.glb", "x": 744.811, "y": 0.0, "z": -770.790, "yaw": -30.024, "name": "BlockhausSeiten", "gids": ["DESNATPU1000D6fB"], "licht": 0.3, "tausch": {"Stone": "SteinBlockhaus", "SteinHell": "KellerBlockhaus"}},
	{"file": "blockhaus_dach.glb", "x": 744.811, "y": 0.0, "z": -770.790, "yaw": -30.024, "name": "BlockhausDach", "gids": ["DESNATPU1000D6fB"], "licht": 0.3, "tausch": {"Stone": "SteinBlockhaus", "Biber": "BiberBlockhaus"}},
	{"file": "jaegerhof_sued.glb", "x": 958.88, "y": 0.0, "z": -768.60, "yaw": -13.7931, "name": "JaegerhofSued", "gids": ["DESNATPU1000C5jo"], "licht": 0.0, "tausch": {"Biber": "BiberJaeger"}},
	{"file": "jaegerhof_ost.glb", "x": 958.88, "y": 0.0, "z": -768.60, "yaw": -13.7931, "name": "JaegerhofOst", "gids": ["DESNATPU1000C5jo"], "licht": 0.0},
	{"file": "jaegerhof_dach.glb", "x": 958.88, "y": 0.0, "z": -768.60, "yaw": -13.7931, "name": "JaegerhofDach", "gids": ["DESNATPU1000C5jo"], "licht": 0.0, "tausch": {"Biber": "BiberJaeger"}},
	# Festspielhaus Hellerau (Tessenow): vier Modelle mit gemeinsamem Nullpunkt, y ist die Höhe des Vorplatzes
	{"file": "hellerau_sued.glb", "x": 1723.0, "y": 99.22, "z": -7028.0, "yaw": -8.541, "name": "HellerauSued", "gids": ["DESNATPU1000IXgB"], "licht": 0.5},
	{"file": "hellerau_nord.glb", "x": 1723.0, "y": 99.22, "z": -7028.0, "yaw": -8.541, "name": "HellerauNord", "gids": ["DESNATPU1000IXgB"], "licht": 0.5},
	{"file": "hellerau_seiten.glb", "x": 1723.0, "y": 99.22, "z": -7028.0, "yaw": -8.541, "name": "HellerauSeiten", "gids": ["DESNATPU1000IXgB"], "licht": 0.5},
	{"file": "hellerau_dach.glb", "x": 1723.0, "y": 99.22, "z": -7028.0, "yaw": -8.541, "name": "HellerauDach", "gids": ["DESNATPU1000IXgB"], "licht": 0.5},
	# Brunnen am Albertplatz: kein Gebäude des Stadtmodells, sie ersetzen zwei Einträge der Denkmalliste (siehe BRUNNEN)
	{"file": "brunnen_wogen.glb", "x": 1117.75, "y": 0.62, "z": -1377.92, "yaw": 0.0, "name": "BrunnenWogen", "gids": [], "licht": 0.0},
	{"file": "brunnen_wasser.glb", "x": 1162.50, "y": 0.64, "z": -1347.54, "yaw": 0.0, "name": "BrunnenWasser", "gids": [], "licht": 0.0},
	{"file": "brunnen_palaisplatz.glb", "x": 623.0, "y": 0.14, "z": -1084.2, "yaw": 0.0, "name": "BrunnenPalaisplatz", "gids": [], "licht": 0.0},
	{"file": "nymphen_west.glb", "x": 789.75, "y": -0.56, "z": -868.75, "yaw": 10.2, "name": "NymphenWest", "gids": [], "licht": 0.0},
	{"file": "nymphen_ost.glb", "x": 815.25, "y": -0.63, "z": -851.55, "yaw": -80.7, "name": "NymphenOst", "gids": [], "licht": 0.0},
	{"file": "koenigsufer_stufen.glb", "x": 1010.0, "y": 0.0, "z": -606.0, "yaw": 0.0, "name": "KoenigsuferStufen", "gids": [], "licht": 0.0},
]

# Denkmalmodelle, die ein eigenes Bauwerk ersetzt; street_life.gd stellt sonst beide auf, samt eigenem Wasserstrahl
const BRUNNEN := {"mon_stuermische_wogen": "brunnen_wogen.glb", "mon_stille_wasser": "brunnen_wasser.glb"}
# Der Rundbrunnen am Palaisplatz ist in den Kartendaten nur ein „Rundbrunnen“, 10 m neben seiner Mitte. Das Standardmodell dafür hat zwei Schalen
const RUNDBRUNNEN := Vector2(632.4, -1086.9)
const RUNDBECKEN := Vector2(623.0, -1084.2)
# Neustädter Markt: Die Karte führt die niedrigen Sitzstufen beiderseits der Nymphenbrunnen als Mauern. Anfangspunkt der Mauer und Modell an ihrer Stelle
const STUFENMAUERN := {Vector2(782.85, -866.41): "nymphen_west.glb", Vector2(816.48, -844.62): "nymphen_ost.glb"}
# Königsufer: Aus dem Zuschauerfeld der Karte entstünde eine überdachte Stadiontribüne vor der Elbfront des Finanzministeriums. Dort liegen offene
# Sitzstufen im Hang. Mitte des Feldes und Anfangspunkte der vier Treppen
const TRIBUENE := Vector2(1011.9, -607.7)
const UFERTREPPEN := [Vector2(972.51, -614.68), Vector2(994.2, -620.77), Vector2(1031.13, -618.87), Vector2(1051.38, -610.68)]
# Umriss der Sitzstufen, auf dem kein Gras wächst
const UFERSTUFEN := [[974.3, -594.9], [984.5, -597.8], [995, -599.7], [1005.5, -600.3], [1016.1, -599.8], [1026.6, -598.1], [1036.8, -595.2], [1046.6, -591.2], [1054.8, -608.6], [1043, -613.4], [1030.7, -616.8], [1018.1, -618.9], [1005.4, -619.5], [992.7, -618.7], [980.2, -616.6], [968, -613]]
# Der Rebekka-Brunnen steht laut Orthofoto mitten auf seinem runden Pflaster, 7,6 m südwestlich des Punkts in den Kartendaten. Dort liegt auch die
# Erhebung im Höhenmodell, die terrain.gd einebnet (BUMPS)
const VERSETZT := {"mon_rebekkabrunnen": Vector2(884.1, -1185.9)}

# Verwitternde Oberflächen wie Altstadt.WETTER: Farben linear als [hell, mittel, dunkel], dazu abweichende Parameter
const FLAECHEN := {
	# Japanisches Palais, Helligkeiten im Verhältnis zum besonnten Stein aus Fotos gemessen: Die Platzfront ist hell überarbeitet, Garten- und
	# Seitenfronten sind ockerfarben mit schwarzer Kruste an Gesimsen und Gewänden
	"SteinFront": [[0.680, 0.580, 0.435], [0.510, 0.422, 0.305], [0.100, 0.090, 0.078], {"jung": 0.28}],
	"SteinPalais": [[0.600, 0.485, 0.325], [0.420, 0.325, 0.205], [0.068, 0.060, 0.050], {"jung": 0.10}],
	# Hof des Palais: ausgetretene, meist feuchte Sandsteinplatten
	"PlattenHof": [[0.270, 0.248, 0.208], [0.172, 0.158, 0.134], [0.075, 0.070, 0.060], {"fuge": 0.008, "quader": [1.05, 0.7], "rau": 0.9, "neu": 0.0, "jung": 0.12}],
	# Kaminköpfe und Aufsatz der Platzkuppel: Kupfer mit fast schwarzgrüner Haut
	"KupferDunkel": [[0.140, 0.185, 0.155], [0.070, 0.092, 0.078], [0.030, 0.036, 0.032], {"fuge": 0.0, "falz": 0.0, "korn": 0.12, "rau": 0.6, "metall": 0.2, "neu": 0.0}],
	# Dreikönigskirche: gereinigter gelblicher Sandstein am Schiff, der Turm von 1857 trägt überall die braunschwarze Kruste, dazu gedeckte Ziegel
	"SteinKirche": [[0.690, 0.580, 0.405], [0.550, 0.450, 0.300], [0.130, 0.112, 0.088], {"jung": 0.30}],
	"SteinTurm": [[0.270, 0.212, 0.148], [0.108, 0.090, 0.070], [0.032, 0.029, 0.026], {"jung": 0.0, "neu": 0.04, "flut_kraft": 0.040}],
	# Staatskanzlei: ungereinigter, braun gedunkelter Sandstein, jeder Quader anders. Finanzministerium: ockerbraune Quader zwischen grauweißen
	# Gewänden und Gebälken. Nachts kaltweiß und neutralweiß statt warm angestrahlt (Nachtfotos 2013)
	"SteinKanzlei": [[0.400, 0.315, 0.190], [0.185, 0.145, 0.088], [0.050, 0.042, 0.029], {"jung": -0.10, "ton": 0.34, "streu": 0.28, "neu": 0.06, "flut_farbe": Color(0.91, 0.95, 1.0), "flut_kraft": 0.019}],
	"PlattenKanzlei": [[0.42, 0.37, 0.295], [0.285, 0.25, 0.205], [0.135, 0.122, 0.105], {"fuge": 0.008, "quader": [1.05, 0.7], "rau": 0.92, "neu": 0.0, "flut_farbe": Color(0.91, 0.95, 1.0)}],
	"BiberKanzlei": [[0.170, 0.053, 0.028], [0.115, 0.037, 0.021], [0.055, 0.027, 0.019], {"fuge": 0.006, "bosse": 0.010, "quader": [0.18, 0.155], "ton": 0.36, "rau": 0.9, "neu": 0.0}],
	"BiberBlockhaus": [[0.118, 0.042, 0.026], [0.080, 0.030, 0.020], [0.040, 0.022, 0.017], {"fuge": 0.006, "bosse": 0.010, "quader": [0.18, 0.155], "ton": 0.36, "rau": 0.9, "neu": 0.0}],
	"BiberJaeger": [[0.225, 0.075, 0.042], [0.155, 0.052, 0.029], [0.072, 0.035, 0.026], {"fuge": 0.006, "bosse": 0.010, "quader": [0.18, 0.155], "ton": 0.36, "rau": 0.9, "neu": 0.0}],
	"SteinFinanz": [[0.600, 0.555, 0.465], [0.385, 0.350, 0.285], [0.080, 0.074, 0.065], {"flut_farbe": Color(1.0, 0.87, 0.66), "flut_kraft": 0.019}],
	"NstQuader": [[0.340, 0.270, 0.175], [0.195, 0.152, 0.098], [0.055, 0.046, 0.035], {"ton": 0.26, "streu": 0.16, "neu": 0.0, "flut_farbe": Color(1.0, 0.87, 0.66), "flut_kraft": 0.019}],
	"BossenFinanz": [[0.300, 0.240, 0.160], [0.170, 0.135, 0.092], [0.050, 0.043, 0.034], {"bosse": 0.055, "fuge": 0.012, "quader": [0.98, 0.46], "ton": 0.26, "rau": 0.94, "flut_farbe": Color(1.0, 0.87, 0.66), "flut_kraft": 0.019}],
	# Mitteldach des Finanzministeriums: neutralgrau verwittertes Blech in Stehfalzbahnen
	"BlechFinanz": [[0.104, 0.106, 0.102], [0.068, 0.070, 0.068], [0.036, 0.038, 0.037], {"fuge": 0.0, "falz": 0.0, "korn": 0.12, "rau": 0.55, "metall": 0.2, "neu": 0.0}],
	"NstBiber": [[0.370, 0.130, 0.068], [0.255, 0.086, 0.047], [0.115, 0.054, 0.039], {"fuge": 0.006, "bosse": 0.010, "quader": [0.18, 0.155], "ton": 0.36, "rau": 0.9, "neu": 0.0, "jung": 0.10}],
	# Blockhaus: schwarzbraune Altquader zwischen hellen Austauschsteinen, die Gewände und Bögen sind fast durchweg hell erneuert.
	# Nachts neutralweiß und kräftig angestrahlt (Nachtfoto 2024)
	"SteinBlockhaus": [[0.640, 0.540, 0.365], [0.330, 0.265, 0.165], [0.062, 0.051, 0.037], {"jung": -0.03, "ton": 0.36, "streu": 0.22, "neu": 0.17, "alt": 0.32, "flut_farbe": Color(1.0, 0.90, 0.74), "flut_kraft": 0.024}],
	"KellerBlockhaus": [[0.460, 0.390, 0.275], [0.340, 0.285, 0.200], [0.140, 0.120, 0.090], {"fuge": 0.008, "quader": [1.10, 0.50], "ton": 0.16, "neu": 0.05, "jung": 0.12, "flut_farbe": Color(1.0, 0.90, 0.74), "flut_kraft": 0.024}],
	# Annenkirche: Werkstücke aus graubraun gedunkeltem Sandstein, deutlich dunkler als der Putz
	"SteinAnnen": [[0.460, 0.370, 0.250], [0.235, 0.188, 0.128], [0.055, 0.048, 0.038], {"jung": 0.06, "ton": 0.26, "streu": 0.12, "neu": 0.05}],
	# Kupferdeckung der Palaiskuppel am Platz: schmale Bahnen, blaugrün, an vielen Stellen bis auf die braunschwarze Oxidhaut abgewittert
	"KuppelGruen": [[0.200, 0.300, 0.262], [0.118, 0.180, 0.156], [0.034, 0.042, 0.038], {"fuge": 0.0, "falz": 0.55, "korn": 0.15, "rau": 0.6, "metall": 0.15, "neu": 0.0}],
	# Kuppelturm der Staatskanzlei: Wände braunschwarz oxidiertes Kupferblech, Dachflächen graugrün überlaufen
	"KupferBraun": [[0.112, 0.094, 0.084], [0.070, 0.058, 0.052], [0.034, 0.030, 0.028], {"fuge": 0.0, "falz": 0.0, "korn": 0.12, "rau": 0.68, "metall": 0.25, "neu": 0.0}],
	"KupferGrau": [[0.185, 0.215, 0.185], [0.112, 0.128, 0.112], [0.050, 0.054, 0.049], {"fuge": 0.0, "falz": 0.62, "korn": 0.14, "rau": 0.6, "metall": 0.15, "neu": 0.0}],
	# Höfe des Finanzministeriums: roter Verblender im Reichsformat und glatte Formsteine derselben Farbe
	"KlinkerRot": [[0.400, 0.128, 0.066], [0.300, 0.088, 0.048], [0.120, 0.052, 0.036], {"fuge": 0.005, "quader": [0.26, 0.077], "schar": 0.0, "korn": 0.35, "rau": 0.82, "neu": 0.0, "ton": 0.30, "streu": 0.12}],
	"Terrakotta": [[0.370, 0.108, 0.056], [0.265, 0.074, 0.041], [0.105, 0.045, 0.032], {"fuge": 0.0, "korn": 0.25, "rau": 0.72, "neu": 0.0, "ton": 0.0}],
	# Annenkirche: warm sandfarbener Putz mit eingeritztem Quadernetz
	"PutzSand": [[0.620, 0.450, 0.270], [0.560, 0.400, 0.235], [0.420, 0.290, 0.165], {"quader": [1.30, 0.553], "fuge": 0.010, "korn": 0.35, "rau": 0.9, "neu": 0.0, "ton": 0.05, "streu": 0.0}],
	# Türen der Annenkirche: dunkelbraun lasiertes Eichenholz
	"NstTuerBraun": [[0.115, 0.050, 0.026], [0.075, 0.032, 0.017], [0.034, 0.016, 0.010], {"fuge": 0.0, "korn": 0.3, "rau": 0.5, "neu": 0.0, "ton": 0.0}],
	# Brunnen am Albertplatz: Bronze fast schwarzgrün, an beregneten Rücken und Köpfen grünlich grau ausgeblüht
	"BronzeDiez": [[0.118, 0.158, 0.132], [0.050, 0.060, 0.052], [0.021, 0.024, 0.022], {"fuge": 0.0, "korn": 0.12, "rau": 0.46, "metall": 0.25, "neu": 0.0, "ton": 0.0, "flut_farbe": Color(1.0, 0.87, 0.68), "flut_kraft": 0.20}],
	"GranitGelb": [[0.470, 0.340, 0.180], [0.370, 0.250, 0.120], [0.170, 0.120, 0.070], {"quader": [0.90, 9.0], "fuge": 0.005, "korn": 0.5, "rau": 0.75, "neu": 0.0, "ton": 0.12, "schar": 0.0, "flut_farbe": Color(1.0, 0.87, 0.68)}],
	"GranitGrau": [[0.450, 0.420, 0.370], [0.350, 0.325, 0.285], [0.170, 0.160, 0.145], {"quader": [1.60, 9.0], "fuge": 0.005, "korn": 0.5, "rau": 0.78, "neu": 0.0, "ton": 0.10, "schar": 0.0, "flut_farbe": Color(1.0, 0.87, 0.68)}],
	# Bildhauerarbeiten aus Elbsandstein, die seit Jahrzehnten im Regenschatten schwärzen: Waffenreliefs des Blockhauses, Giebel des Jägerhofs
	"SteinRuss": [[0.400, 0.332, 0.240], [0.230, 0.192, 0.142], [0.048, 0.044, 0.039], {"fuge": 0.0, "neu": 0.0, "rau": 0.9}],
	# Jägerhof: grober grauer Kellenputz am Langbau und an den Türmen, graugelber Putz an der Straßenseite, vergraute Vordachbretter
	"PutzKelle": [[0.580, 0.555, 0.500], [0.475, 0.455, 0.410], [0.240, 0.230, 0.205], {"fuge": 0.0, "korn": 0.95, "rau": 0.94, "neu": 0.0, "ton": 0.0}],
	"PutzOcker": [[0.500, 0.465, 0.385], [0.410, 0.380, 0.312], [0.210, 0.192, 0.158], {"fuge": 0.0, "korn": 0.75, "rau": 0.93, "neu": 0.0, "ton": 0.0}],
	"HolzGrau": [[0.185, 0.150, 0.118], [0.112, 0.090, 0.071], [0.045, 0.037, 0.031], {"fuge": 0.0, "korn": 0.4, "rau": 0.85, "neu": 0.0, "ton": 0.0}],
	# Festspielhaus Hellerau: gelblicher Kalkputz, in den Pfeilerhallen honigfarben, davor heller, unregelmäßig verwitterter Plattenbelag
	"PutzHellerau": [[0.660, 0.580, 0.455], [0.570, 0.495, 0.380], [0.300, 0.255, 0.190], {"fuge": 0.0, "korn": 0.8, "rau": 0.93, "neu": 0.0, "ton": 0.0}],
	"PutzHonig": [[0.660, 0.500, 0.300], [0.570, 0.420, 0.245], [0.300, 0.220, 0.135], {"fuge": 0.0, "korn": 0.7, "rau": 0.93, "neu": 0.0, "ton": 0.0}],
	"PlattenHell": [[0.580, 0.540, 0.470], [0.460, 0.425, 0.365], [0.240, 0.220, 0.190], {"quader": [1.20, 0.60], "fuge": 0.008, "korn": 0.5, "rau": 0.88, "neu": 0.0, "ton": 0.12}],
	# Nymphenbrunnen: Becken aus gelbbraun verwittertem Sandstein mit hellen Stoßfugen, Plattenstufe dunkel, Sitzstufen aus hellem Granit
	"NstBrunnen": [[0.310, 0.238, 0.155], [0.220, 0.166, 0.108], [0.072, 0.060, 0.046], {"quader": [1.20, 9.0], "fuge": 0.007, "korn": 0.45, "rau": 0.88, "neu": 0.0, "ton": 0.10, "schar": 0.0}],
	"NstPlatteDunkel": [[0.265, 0.225, 0.172], [0.190, 0.160, 0.124], [0.080, 0.070, 0.058], {"quader": [1.35, 9.0], "fuge": 0.008, "korn": 0.45, "rau": 0.88, "neu": 0.0, "ton": 0.14, "schar": 0.0}],
	"NstGranitHell": [[0.560, 0.530, 0.475], [0.460, 0.435, 0.390], [0.250, 0.235, 0.210], {"quader": [1.90, 9.0], "fuge": 0.006, "korn": 0.65, "rau": 0.85, "neu": 0.0, "ton": 0.08, "schar": 0.0}],
	"NstKupfergruen": [[0.200, 0.420, 0.330], [0.140, 0.310, 0.245], [0.055, 0.110, 0.090], {"fuge": 0.0, "korn": 0.15, "rau": 0.65, "neu": 0.0, "ton": 0.0}],
	# Schallläden der Dreikönigskirche: weinbraun gestrichen, stark vergraut
	"LadenWein": [[0.155, 0.088, 0.080], [0.108, 0.058, 0.054], [0.050, 0.030, 0.029], {"fuge": 0.0, "korn": 0.25, "rau": 0.65, "neu": 0.0, "ton": 0.0}],
}

# Gestrichenes und blankes Metall ohne Verwitterung: Farbe linear, Rauheit, Metallanteil
const FARBEN := {
	"GitterBlau": [Color(0.16, 0.24, 0.27), 0.5, 0.0],          # Ziergitter der Annenkirche
	"KupferBuchstabe": [Color(0.45, 0.17, 0.07), 0.45, 0.5],    # Kennbuchstaben neben ihren Eingängen
	"Rotguss": [Color(0.300, 0.170, 0.080), 0.5, 0.4],          # Inschrift am Jägerhof
	"FensterRotbraun": [Color(0.200, 0.062, 0.030), 0.5, 0.0],  # Fenster des Blockhauses
}

# Wasser der Brunnen am Albertplatz: Shader und Parameter
const WASSER := {
	"Becken": ["neustadt_becken", {}],
	"Strahl": ["neustadt_strahl", {"fall": 0.0, "dichte": 0.95}],
	"Schleier": ["neustadt_strahl", {"fall": 1.0, "dichte": 0.55}],
}

static var _stand := -1.0


static func einbauen(tile: Tile, noise: Texture2D) -> void:
	var weg := {}
	for e in BAUTEN:
		if ResourceLoader.exists(DIR + MODELLE + String(e["file"])):
			for g in e["gids"]:
				weg[g] = true
	if weg.is_empty():
		return
	tile.city["buildings"] = (tile.city["buildings"] as Array).filter(func(b) -> bool: return not weg.has(str(b.get("gid", ""))))
	var leben: Dictionary = tile.city.get("life", {})
	if leben.has("monuments"):
		leben["monuments"] = (leben["monuments"] as Array).filter(func(m) -> bool:
			if str(m[0]) == "mon_fountain" and RUNDBRUNNEN.distance_to(Vector2(m[1], m[2])) < 2.0:
				return not ResourceLoader.exists(DIR + MODELLE + "brunnen_palaisplatz.glb")
			return not (BRUNNEN.has(str(m[0])) and ResourceLoader.exists(DIR + MODELLE + String(BRUNNEN[str(m[0])]))))
		for m in leben["monuments"]:
			if VERSETZT.has(str(m[0])):
				m[1] = VERSETZT[str(m[0])].x
				m[2] = VERSETZT[str(m[0])].y
	# Der Wasserspiegel der Karte liegt am Palaisplatz tiefer als der des Modells und ragt auf einer Seite über den Beckenrand
	if ResourceLoader.exists(DIR + MODELLE + "brunnen_palaisplatz.glb"):
		tile.city["water"] = (tile.city.get("water", []) as Array).filter(func(w) -> bool:
			var p: Array = w["rings"][0][0]
			return (w["rings"][0] as Array).size() > 60 or Vector2(p[0], p[1]).distance_to(RUNDBECKEN) > 12.0)
	tile.city["barriers"] = (tile.city.get("barriers", []) as Array).filter(func(b) -> bool:
		var p: Array = b["pts"][0]
		for m: Vector2 in STUFENMAUERN:
			if m.distance_to(Vector2(p[0], p[1])) < 0.5:
				return not ResourceLoader.exists(DIR + MODELLE + String(STUFENMAUERN[m]))
		return true)
	var sport: Dictionary = tile.city.get("sports", {})
	if sport.has("bleachers"):
		sport["bleachers"] = (sport["bleachers"] as Array).filter(func(b) -> bool: return TRIBUENE.distance_to(Vector2(b[0], b[1])) > 3.0)
	if ResourceLoader.exists(DIR + MODELLE + "koenigsufer_stufen.glb"):
		tile.city["steps"] = (tile.city.get("steps", []) as Array).filter(func(s) -> bool:
			var p: Array = s["pts"][0]
			return not UFERTREPPEN.any(func(q: Vector2) -> bool: return q.distance_to(Vector2(p[0], p[1])) < 0.5))
		tile.city["boden_frei"] = (tile.city.get("boden_frei", []) as Array) + [[UFERSTUFEN]]
	# Ladenschilder und Markisen der ersetzten Häuser säßen quer über Gewänden und Schmuck der Modelle
	for s in (tile.city.get("life", {}) as Dictionary).get("shops", []):
		if weg.has(str(s[0])):
			s[8] = ""
			s[9] = "other"
			s[10] = 0
	var me := Neustadt.new()
	me.name = "Neustadt"
	tile._mods.append(me)
	var mitte := Tile.center_of(tile.e_km, tile.n_km)
	for e in BAUTEN:
		var innen: bool = absf(float(e["x"]) - mitte.x) <= Tile.SIZE * 0.5 and absf(float(e["z"]) - mitte.y) <= Tile.SIZE * 0.5
		if not innen or World.quitting or not ResourceLoader.exists(DIR + MODELLE + String(e["file"])):
			continue
		_materialien(noise)
		_eigene(noise)
		var d: Dictionary = e.duplicate()
		d["file"] = MODELLE + String(e["file"])
		me._setzen(d)
		var root := me.get_node(NodePath(String(e["name"]))) as Node3D
		me._weitstufe(root)
		_tauschen(root, e.get("tausch", {}))


static func _tauschen(root: Node3D, tausch: Dictionary) -> void:
	## Derselbe Sandstein ist am einen Bau gereinigt, am anderen schwarz. Der Tausch beim Einbau erspart eigene Werkstoffnamen in jedem Bauskript
	for alt: String in tausch:
		var von: Material = _mats[alt]
		var nach: Material = _mats[tausch[alt]]
		for n in root.find_children("*", "GeometryInstance3D", true, false):
			var gi := n as GeometryInstance3D
			if gi.material_override == von:
				gi.material_override = nach
			var mi := gi as MeshInstance3D
			if mi != null and mi.mesh != null:
				for i in mi.mesh.get_surface_count():
					if mi.get_surface_override_material(i) == von:
						mi.set_surface_override_material(i, nach)


func _weitstufe(root: Node3D) -> void:
	## Aus der Fernstufe wird ab WEIT_AB ein noch flacheres Netz. Setzt altstadt.gd die Stufe eines Tages selbst, bleibt es dabei
	var grob: MeshInstance3D = null
	var weit: MeshInstance3D = null
	for n in root.find_children("*", "MeshInstance3D", true, false):
		if String(n.name).begins_with("grob"):
			grob = n as MeshInstance3D
		elif String(n.name).begins_with("weit"):
			weit = n as MeshInstance3D
	if weit == null or grob == null or weit.visibility_range_begin > 0.0:
		return
	var hb := weit.get_aabb()
	weit.visibility_parent = NodePath("")
	weit.visibility_range_begin = WEIT_AB + Vector2(hb.size.x, hb.size.z).length() * 0.5
	weit.visibility_range_begin_margin = 10.0
	weit.visibility_range_end = WEITE
	weit.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	weit.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	grob.visibility_parent = NodePath("../" + String(weit.name))


static func _eigene(noise: Texture2D) -> void:
	_lock.lock()
	if not _mats.has("KuppelGruen"):
		for nm: String in FLAECHEN:
			var w: Array = FLAECHEN[nm]
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/landmark_stone.gdshader")
			m.set_shader_parameter("noise_tex", noise)
			m.set_shader_parameter("fleck_tex", TexLib.texture("concrete", "albedo"))
			m.set_shader_parameter("korn_tex", TexLib.texture("plaster_a", "normal"))
			for i in 3:
				m.set_shader_parameter(["c_hell", "c_mittel", "c_dunkel"][i], Vector3(w[i][0], w[i][1], w[i][2]))
			for k: String in w[3]:
				var v = w[3][k]
				m.set_shader_parameter(k, Vector2(v[0], v[1]) if v is Array else v)
			_mats[nm] = m
		for nm: String in FARBEN:
			var f := StandardMaterial3D.new()
			f.albedo_color = (FARBEN[nm][0] as Color).linear_to_srgb()
			f.roughness = FARBEN[nm][1]
			f.metallic = FARBEN[nm][2]
			_mats[nm] = f
		for nm: String in WASSER:
			var h := ShaderMaterial.new()
			h.shader = load("res://shaders/%s.gdshader" % WASSER[nm][0])
			h.set_shader_parameter("noise_tex", noise)
			for k: String in WASSER[nm][1]:
				h.set_shader_parameter(k, WASSER[nm][1][k])
			_mats[nm] = h
		# Giebelbild des Finanzministeriums: gemalte und glasierte Fliesen, eigene Nachzeichnung (tools/blender/neustadt/majolika.py)
		var bild := StandardMaterial3D.new()
		bild.albedo_texture = load("res://assets/textures/neustadt/majolika.jpg")
		bild.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		bild.roughness = 0.42
		bild.emission_enabled = true
		bild.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
		bild.emission = Color(1.0, 0.90, 0.74)
		bild.emission_texture = bild.albedo_texture
		bild.emission_energy_multiplier = 0.0
		_mats["Majolika"] = bild
		_stand = -1.0
	_lock.unlock()


func _process(_d: float) -> void:
	# Die gemeinsamen Werkstoffe versorgt das Modul der Altstadt, das in jeder Kachel mitläuft; hier nur die eigenen
	var flut := maxf(Landmarks._night_last, 0.0)
	if is_equal_approx(flut, _stand):
		return
	if not _lock.try_lock():      # nie warten: Ein Kachelfaden hält die Sperre beim Laden und braucht dafür den Hauptfaden. Dann eben im nächsten Bild
		return
	_stand = flut
	for nm: String in FLAECHEN.keys() + WASSER.keys():
		if _mats.has(nm):
			(_mats[nm] as ShaderMaterial).set_shader_parameter("flut", flut)
	if _mats.has("Majolika"):                       # das Giebelbild leuchtet so hell wie der Stein daneben: flut_kraft mal 14, siehe landmark_stone.gdshader
		(_mats["Majolika"] as StandardMaterial3D).emission_energy_multiplier = 0.15 * flut
	_lock.unlock()
