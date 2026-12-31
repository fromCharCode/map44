class_name Altstadt
extends Node3D
## Modellierte weltliche Bauten der Altstadt (tools/blender/altstadt/). Jeder Eintrag ersetzt ganze LoD2-Gebäude über deren
## Kennung; Höhen in den Modellen zählen ab BASE_HEIGHT, deshalb steht y fast immer auf 0.
##
## Aufruf: eine Zeile in tile.gd vor dem Gebäudebau. Dort muss es sein, weil Gebäude, Fassadendetails und Bewuchs dieselbe
## Liste lesen und das Original sonst durch das Modell sticht.

const WERKSTOFF_VORRAT := preload("res://scripts/werkstoff_vorrat.gd")
const DIR := "res://assets/models/altstadt/"

# licht: Anteil der Räume, in denen abends noch Licht brennt (Behörde wenig, Hotel viel)
const LIST := [
	{"file": "freitreppe.glb", "x": 636.0, "y": 0.0, "z": -340.0, "yaw": 0.0, "name": "Freitreppe", "gids": []},
	{"file": "terrasse_west.glb", "x": 712.0, "y": 0.0, "z": -334.0, "yaw": 0.0, "name": "TerrasseWest", "gids": ["DESNATPU1000BeZ4"]},
	{"file": "terrasse_mitte.glb", "x": 836.0, "y": 0.0, "z": -310.0, "yaw": 0.0, "name": "TerrasseMitte", "gids": []},
	{"file": "terrasse_hain.glb", "x": 662.0, "y": 0.0, "z": -336.0, "yaw": 0.0, "name": "TerrasseHain", "gids": []},
	{"file": "sekundogenitur.glb", "x": 731.0, "y": 0.0, "z": -310.0, "yaw": 0.0, "name": "Sekundogenitur", "gids": ["DESNATPU1000IDS7", "DESNATP1gB0001DJ"], "licht": 1.0},
	{"file": "staendehaus.glb", "x": 640.0, "y": 0.0, "z": -280.0, "yaw": 0.0, "name": "Ständehaus", "gids": ["DESNATPU1000Fyji"], "licht": 0.7},
	{"file": "denkmal_fag.glb", "x": 585.13, "y": -0.28, "z": -311.57, "yaw": 65.1, "name": "DenkmalFriedrichAugust", "gids": []},
	{"file": "denkmal_fa2.glb", "x": 760.1, "y": 1.28, "z": -50.2, "yaw": -27.4, "name": "DenkmalFriedrichAugustII", "gids": []},
	{"file": "jungfernbastei.glb", "x": 1040.0, "y": 0.0, "z": -250.0, "yaw": 0.0, "name": "Jungfernbastei", "gids": []},
	{"file": "bruehlgarten.glb", "x": 1020.0, "y": 0.0, "z": -262.0, "yaw": 0.0, "name": "Bruehlgarten", "gids": []},
	# Albertinum: drei Modelle für ein Gebäude des Stadtmodells, nur zusammen einbauen. 35 cm höher als das Bezugsmaß der Fotovermessung
	{"file": "albertinum_elbe.glb", "x": 992.0, "y": 0.35, "z": -161.0, "yaw": 0.0, "name": "AlbertinumElbe", "gids": ["DESNATPU1000G2Rs"], "licht": 0.6},
	{"file": "albertinum_treu.glb", "x": 992.0, "y": 0.35, "z": -161.0, "yaw": 0.0, "name": "AlbertinumTreu", "gids": ["DESNATPU1000G2Rs"], "licht": 0.6},
	{"file": "albertinum_stadt.glb", "x": 992.0, "y": 0.35, "z": -161.0, "yaw": 0.0, "name": "AlbertinumStadt", "gids": ["DESNATPU1000G2Rs"], "licht": 0.6},
	{"file": "johanneum.glb", "x": 645.0, "y": 0.0, "z": -175.0, "yaw": 0.0, "name": "Johanneum", "gids": ["DESNATPU1000FNxP"], "licht": 0.35},
	{"file": "friedensbrunnen.glb", "x": 663.8, "y": 0.5, "z": -120.5, "yaw": 197.0, "name": "Friedensbrunnen", "gids": []},
	{"file": "langer_gang.glb", "x": 614.0, "y": 0.0, "z": -247.0, "yaw": 0.0, "name": "LangerGang", "gids": ["DESNATPU1000CcR0"], "licht": 0.3},
	{"file": "kanzleihaus.glb", "x": 570.0, "y": 0.3, "z": -235.0, "yaw": 0.0, "name": "Kanzleihaus", "gids": ["DESNATPU1000IBRa"], "licht": 0.3},
	{"file": "pferderampe.glb", "x": 602.0, "y": 0.3, "z": -207.0, "yaw": 0.0, "name": "Pferderampe", "gids": ["DESNATPU1000BVkl", "DESNATPU1000Ghhs"], "licht": 0.4},
	{"file": "coselpalais.glb", "x": 869.0, "y": 0.0, "z": -175.0, "yaw": 0.0, "name": "Coselpalais", "gids": ["DESNATPU1000HKVL"], "licht": 0.35},
	{"file": "cosel_ehrenhof.glb", "x": 869.0, "y": 0.0, "z": -175.0, "yaw": 0.0, "name": "CoselEhrenhof", "gids": ["DESNATPU1000GeE0", "DESNATPU1000EphR"], "licht": 0.45},
	{"file": "kurlaender.glb", "x": 1036.0, "y": 0.0, "z": -74.0, "yaw": 0.0, "name": "KurlaenderPalais", "gids": ["DESNATPU1000HsXU", "DESNATPU1000Dk4N", "DESNATPU1000Dk4N_0", "DESNATPU1000Dk4N_1", "DESNATPU1000Dk4N_2", "DESNATPU1000Dk4N_3"], "licht": 0.4},
	{"file": "kurlaender_hof.glb", "x": 1036.0, "y": 0.0, "z": -74.0, "yaw": 0.0, "name": "KurlaenderHof", "gids": ["DESNATPU1000HsXU", "DESNATPU1000Dk4N", "DESNATPU1000Dk4N_0", "DESNATPU1000Dk4N_1", "DESNATPU1000Dk4N_2", "DESNATPU1000Dk4N_3"], "licht": 0.4},
	{"file": "landhaus.glb", "x": 889.0, "y": 0.0, "z": 60.0, "yaw": 0.0, "name": "Landhaus", "gids": ["DESNATPU1000GhuU", "DESNATPU1000GmMN", "DESNATPU1000GmMN_0", "DESNATPU1000GmMN_1", "DESNATPU1000GmMN_2", "DESNATPU1000GmMN_3"], "licht": 0.35},
	{"file": "landhaus_garten.glb", "x": 889.0, "y": 0.0, "z": 60.0, "yaw": 0.0, "name": "LandhausGarten", "gids": ["DESNATPU1000GhuU", "DESNATPU1000GmMN", "DESNATPU1000GmMN_0", "DESNATPU1000GmMN_1", "DESNATPU1000GmMN_2", "DESNATPU1000GmMN_3"], "licht": 0.35},
	{"file": "rampische_a.glb", "x": 868.0, "y": 0.0, "z": -132.0, "yaw": 0.0, "name": "RampischeWest", "gids": ["DESNATPU1000IJGR", "DESNATPU1000C6m4", "DESNATP19o0005XS", "DESNATP19o0005XV", "DESNATP19o0005XX", "DESNATP19o0005XT"], "licht": 0.4, "gruppe": "rampische"},
	{"file": "rampische_b.glb", "x": 907.0, "y": 0.0, "z": -130.0, "yaw": 0.0, "name": "RampischeMitte", "gids": ["DESNATPU1000IJGR", "DESNATPU1000C6m4", "DESNATP19o0005XS", "DESNATP19o0005XV", "DESNATP19o0005XX", "DESNATP19o0005XT"], "licht": 0.4, "gruppe": "rampische"},
	{"file": "rampische_c.glb", "x": 948.0, "y": 0.0, "z": -112.0, "yaw": 0.0, "name": "RampischeOst", "gids": ["DESNATPU1000IJGR", "DESNATPU1000C6m4", "DESNATP19o0005XS", "DESNATP19o0005XV", "DESNATP19o0005XX", "DESNATP19o0005XT"], "licht": 0.4, "gruppe": "rampische"},
	{"file": "tiefgarage.glb", "x": 957.5, "y": 0.0, "z": -129.0, "yaw": 0.0, "name": "TiefgarageSalzgasse", "gids": ["DESNATPU1000J0yY", "DESNATPU1000GvD3"], "licht": 1.0},
	{"file": "quartier3_a.glb", "x": 827.0, "y": 0.0, "z": -99.0, "yaw": 0.0, "name": "QuartierDreiNord", "gids": ["DESNATP19o0005Xe", "DESNATP19o0005Xc", "DESNATP19o0005Xa", "DESNATPU1000EDBU", "DESNATPU1000B3eA", "DESNATP19o0005XY"], "licht": 0.4, "gruppe": "quartier3"},
	{"file": "quartier3_b.glb", "x": 795.0, "y": 0.0, "z": -94.0, "yaw": 0.0, "name": "QuartierDreiWest", "gids": ["DESNATP19o0005Xe", "DESNATP19o0005Xc", "DESNATP19o0005Xa", "DESNATPU1000EDBU", "DESNATPU1000B3eA", "DESNATP19o0005XY"], "licht": 0.4, "gruppe": "quartier3"},
	{"file": "quartier3_c.glb", "x": 778.0, "y": 0.0, "z": -76.0, "yaw": 0.0, "name": "QuartierDreiEcke", "gids": ["DESNATP19o0005Xe", "DESNATP19o0005Xc", "DESNATP19o0005Xa", "DESNATPU1000EDBU", "DESNATPU1000B3eA", "DESNATP19o0005XY"], "licht": 0.4, "gruppe": "quartier3"},
	{"file": "quartier3_d.glb", "x": 800.0, "y": 0.0, "z": -66.0, "yaw": 0.0, "name": "QuartierDreiSued", "gids": ["DESNATP19o0005Xe", "DESNATP19o0005Xc", "DESNATP19o0005Xa", "DESNATPU1000EDBU", "DESNATPU1000B3eA", "DESNATP19o0005XY"], "licht": 0.4, "gruppe": "quartier3"},
	{"file": "neumarkt_a.glb", "x": 735.0, "y": 0.0, "z": -150.0, "yaw": 0.0, "name": "NeumarktZweiDrei", "gids": ["DESNATPU1000Ceql", "DESNATP19o0005Y6"], "licht": 0.4, "gruppe": "quartier1"},
	{"file": "neumarkt_b.glb", "x": 755.0, "y": 0.0, "z": -174.0, "yaw": 0.0, "name": "AnDerFrauenkircheEins", "gids": ["DESNATPU1000Ceql", "DESNATP19o0005Y6"], "licht": 0.4, "gruppe": "quartier1"},
	{"file": "neumarkt_c.glb", "x": 703.0, "y": 0.0, "z": -168.0, "yaw": 0.0, "name": "NeumarktEins", "gids": ["DESNATPU1000Ceql", "DESNATP19o0005Y6"], "licht": 0.4, "gruppe": "quartier1"},
	{"file": "neumarkt_d.glb", "x": 716.0, "y": 0.0, "z": -190.0, "yaw": 0.0, "name": "Toepferstrasse", "gids": ["DESNATPU1000Ceql", "DESNATP19o0005Y6"], "licht": 0.4, "gruppe": "quartier1"},
	{"file": "saxe_a.glb", "x": 772.0, "y": 0.0, "z": -10.0, "yaw": 0.0, "name": "HotelDeSaxe", "gids": ["DESNATPU1000EpCj", "DESNATP19o0005Xs"], "licht": 0.4, "gruppe": "quartier4"},
	{"file": "saxe_b.glb", "x": 799.0, "y": 0.0, "z": -28.0, "yaw": 0.0, "name": "NeumarktAcht", "gids": ["DESNATPU1000EpCj", "DESNATP19o0005Xs"], "licht": 0.4, "gruppe": "quartier4"},
	{"file": "saxe_c.glb", "x": 813.0, "y": 0.0, "z": -4.0, "yaw": 0.0, "name": "LandhausstrasseVierSechs", "gids": ["DESNATPU1000EpCj", "DESNATP19o0005Xs"], "licht": 0.4, "gruppe": "quartier4"},
	{"file": "schuetz_a.glb", "x": 706.0, "y": 0.0, "z": -30.0, "yaw": 0.0, "name": "HeinrichSchuetzHaus", "gids": ["DESNATPU1000CItv"], "licht": 0.4, "gruppe": "quartier5"},
	{"file": "schuetz_b.glb", "x": 688.0, "y": 0.0, "z": -24.0, "yaw": 0.0, "name": "KoehlerschesHaus", "gids": ["DESNATPU1000CItv"], "licht": 0.4, "gruppe": "quartier5"},
	{"file": "schuetz_c.glb", "x": 704.0, "y": 0.0, "z": -10.0, "yaw": 0.0, "name": "NeumarktElf", "gids": ["DESNATPU1000CItv"], "licht": 0.4, "gruppe": "quartier5"},
	{"file": "quartier6_a.glb", "x": 650.0, "y": 0.0, "z": -60.0, "yaw": 0.0, "name": "ChiapponischesHaus", "gids": ["DESNATP1gB0001JN", "DESNATP1gB0001JR"], "licht": 0.4, "gruppe": "quartier6"},
	{"file": "quartier6_b.glb", "x": 647.0, "y": 0.0, "z": -95.0, "yaw": 0.0, "name": "Regimentshaus", "gids": ["DESNATP1gB0001JN", "DESNATP1gB0001JR"], "licht": 0.4, "gruppe": "quartier6"},
	{"file": "quartier6_c.glb", "x": 674.0, "y": 0.0, "z": -86.0, "yaw": 0.0, "name": "NeumarktVierzehn", "gids": ["DESNATP1gB0001JN", "DESNATP1gB0001JR"], "licht": 0.4, "gruppe": "quartier6"},
	{"file": "quartier6_d.glb", "x": 687.0, "y": 0.0, "z": -56.0, "yaw": 0.0, "name": "NeumarktDreizehn", "gids": ["DESNATP1gB0001JN", "DESNATP1gB0001JR"], "licht": 0.4, "gruppe": "quartier6"},
	{"file": "quartier6_e.glb", "x": 669.0, "y": 0.0, "z": -55.0, "yaw": 0.0, "name": "DinglingerhausFrauenstrasse", "gids": ["DESNATP1gB0001JN", "DESNATP1gB0001JR"], "licht": 0.4, "gruppe": "quartier6"},
	{"file": "quartier6_f.glb", "x": 645.0, "y": 0.0, "z": -85.0, "yaw": 0.0, "name": "Rosmaringasse", "gids": ["DESNATP1gB0001JN", "DESNATP1gB0001JR"], "licht": 0.4, "gruppe": "quartier6"},
	{"file": "moritz.glb", "x": 655.0, "y": 0.0, "z": -25.0, "yaw": 0.0, "name": "Moritzhaus", "gids": ["DESNATP1gB0001JJ"], "licht": 0.4},
	# Quartier VII/2 am Jüdenhof: vier Teile ersetzen ein Kartengebäude, nur zusammen einbauen
	{"file": "juedenhof_a.glb", "x": 614.0, "y": 0.0, "z": -125.0, "yaw": 0.0, "name": "DinglingerhausJuedenhof", "gids": ["DESNATP19o0005XQ"], "licht": 0.4, "gruppe": "juedenhof"},
	{"file": "juedenhof_b.glb", "x": 612.0, "y": 0.0, "z": -107.0, "yaw": 0.0, "name": "JuedenhofOst", "gids": ["DESNATP19o0005XQ"], "licht": 0.4, "gruppe": "juedenhof"},
	{"file": "juedenhof_c.glb", "x": 583.0, "y": 0.0, "z": -128.0, "yaw": 0.0, "name": "SchoessergasseVierzehn", "gids": ["DESNATP19o0005XQ"], "licht": 0.4, "gruppe": "juedenhof"},
	{"file": "juedenhof_d.glb", "x": 594.0, "y": 0.0, "z": -108.0, "yaw": 0.0, "name": "JuedenhofNeubau", "gids": ["DESNATP19o0005XQ"], "licht": 0.4, "gruppe": "juedenhof"},
	{"file": "bose_a.glb", "x": 588.0, "y": 0.0, "z": -150.0, "yaw": 0.0, "name": "BoseschesHaus", "gids": ["DESNATP19o0005Xq"], "licht": 0.4, "gruppe": "bose"},
	{"file": "bose_b.glb", "x": 613.0, "y": 0.0, "z": -148.0, "yaw": 0.0, "name": "SporergasseNeun", "gids": ["DESNATP19o0005Xq"], "licht": 0.4, "gruppe": "bose"},
	{"file": "loewen_a.glb", "x": 597.0, "y": 0.0, "z": -188.0, "yaw": 0.0, "name": "LoewenhofNord", "gids": ["DESNATP19o0005Xp", "DESNATP19o0005Xr"], "licht": 0.4, "gruppe": "loewenhof"},
	{"file": "loewen_b.glb", "x": 603.0, "y": 0.0, "z": -173.0, "yaw": 0.0, "name": "LoewenhofOst", "gids": ["DESNATP19o0005Xp", "DESNATP19o0005Xr"], "licht": 0.4, "gruppe": "loewenhof"},
	# Deutsches Hygiene-Museum am Lingnerplatz mit Ausstellungsflügeln und dem Ballwerfer auf der Wiese davor
	{"file": "hygiene_a.glb", "x": 1150.0, "y": 0.0, "z": 710.0, "yaw": 0.0, "name": "HygieneMuseum", "gids": ["DESNATPU1000JctQ", "DESNATP1aL00003K"], "licht": 0.4, "gruppe": "hygiene"},
	{"file": "hygiene_b.glb", "x": 1080.0, "y": 0.0, "z": 665.0, "yaw": 0.0, "name": "HygieneMuseumFluegel", "gids": [], "licht": 0.4, "gruppe": "hygiene"},
	{"file": "ballwerfer.glb", "x": 1207.95, "y": 0.05, "z": 748.2, "yaw": 0.0, "name": "Ballwerfer", "gids": [], "licht": 0.4},
	# Palais im Großen Garten: ein Flügel und ein halber Mittelbau, je ein zweites Mal um die Baumitte gedreht. Dazu die fünf Kavaliershäuser
	{"file": "pgg_fluegel.glb", "x": 2252.24, "y": 0.0, "z": 1453.35, "yaw": 0.0, "name": "PalaisSuedwest", "gids": ["DESNATPU1000EG1R"], "licht": 0.0, "gruppe": "palais"},
	{"file": "pgg_fluegel.glb", "x": 2271.744, "y": 0.0, "z": 1423.404, "yaw": 180.0, "name": "PalaisNordost", "gids": ["DESNATPU1000EG1R"], "licht": 0.0, "gruppe": "palais"},
	{"file": "pgg_mitte.glb", "x": 2261.992, "y": 0.0, "z": 1438.377, "yaw": 0.0, "name": "PalaisSuedost", "gids": ["DESNATPU1000EG1R"], "licht": 0.0, "gruppe": "palais"},
	{"file": "pgg_mitte.glb", "x": 2261.992, "y": 0.0, "z": 1438.377, "yaw": 180.0, "name": "PalaisNordwest", "gids": ["DESNATPU1000EG1R"], "licht": 0.0, "gruppe": "palais"},
	{"file": "pgg_kav.glb", "x": 2415.86, "y": 1.42, "z": 1612.35, "yaw": 0.0, "name": "Kavaliershaus12", "gids": ["DESNATPU1000Idco"], "licht": 0.4},
	{"file": "pgg_kav.glb", "x": 2279.98, "y": 1.5, "z": 1523.35, "yaw": 0.0, "name": "Kavaliershaus10", "gids": ["DESNATPU1000EHIy"], "licht": 0.4},
	{"file": "pgg_kav.glb", "x": 2347.79, "y": 1.3, "z": 1420.14, "yaw": 180.0, "name": "Kavaliershaus7", "gids": ["DESNATPU1000Ay93"], "licht": 0.4},
	{"file": "pgg_kav.glb", "x": 2244.12, "y": 1.12, "z": 1352.29, "yaw": 180.0, "name": "Kavaliershaus5", "gids": ["DESNATPU1000C0eF"], "licht": 0.4},
	{"file": "pgg_kav_b.glb", "x": 2176.45, "y": 1.4, "z": 1455.91, "yaw": 0.0, "name": "Kavaliershaus6", "gids": ["DESNATPU1000BfHR_2"], "licht": 0.4},
	# Internationales Congress Center am Ostra-Ufer
	{"file": "kongress_unten.glb", "x": 96.0, "y": 0.0, "z": -905.0, "yaw": 0.0, "name": "KongresszentrumTerrasse", "gids": ["DESNATPU1000BARN"], "licht": 0.55, "gruppe": "kongress"},
	{"file": "kongress_oben.glb", "x": 96.0, "y": 0.0, "z": -905.0, "yaw": 0.0, "name": "KongresszentrumSaal", "gids": [], "licht": 0.55, "gruppe": "kongress"},
	{"file": "landhaus_treppe.glb", "x": 889.0, "y": 0.0, "z": 60.0, "yaw": 0.0, "name": "LandhausTreppe", "gids": ["DESNATPU1000GhuU", "DESNATPU1000GmMN", "DESNATPU1000GmMN_0", "DESNATPU1000GmMN_1", "DESNATPU1000GmMN_2", "DESNATPU1000GmMN_3"], "licht": 0.0},
	{"file": "landhaus_nachbar.glb", "x": 843.0, "y": 0.0, "z": 50.0, "yaw": 0.0, "name": "LandhausNachbar", "gids": ["DESNATPU1000GhuU", "DESNATPU1000GmMN", "DESNATPU1000GmMN_0", "DESNATPU1000GmMN_1", "DESNATPU1000GmMN_2", "DESNATPU1000GmMN_3"], "licht": 0.3},
	{"file": "wache.glb", "x": 391.0, "y": 0.0, "z": -295.6, "yaw": 0.0, "name": "AltstaedterWache", "gids": ["DESNATPU1000JFPg", "DESNATPU1000JFPg_0", "DESNATPU1000JFPg_1", "DESNATPU1000JFPg_2", "DESNATPU1000JFPg_3", "DESNATPU1000JFPg_4"], "licht": 0.4},
	# Taschenbergpalais: Mittelbau, Westflügel mit Westhof, Ostflügel mit Osthof und Risalit, Einfriedungen. Nur zusammen einbauen
	{"file": "taschen.glb", "x": 397.28, "y": 0.0, "z": -182.62, "yaw": 0.0, "name": "Taschenbergpalais", "gids": ["DESNATPU1000DPKm", "DESNATPU1000DPKm_0", "DESNATPU1000DPKm_1", "DESNATPU1000DPKm_2", "DESNATPU1000DPKm_3", "DESNATPU1000DPKm_4", "DESNATPU1000DPKm_5", "DESNATPU1000DPKm_6", "DESNATPU1000DPKm_7", "DESNATPU1000DPKm_8", "DESNATPU1000DPKm_9", "DESNATPU1000DPKm_10", "DESNATPU1000DPKm_11", "DESNATPU1000DPKm_12", "DESNATPU1000DPKm_13", "DESNATPU1000DPKm_14", "DESNATPU1000DPKm_15", "DESNATPU1000DPKm_16", "DESNATPU1000DPKm_17"], "licht": 0.5},
	{"file": "taschen_west.glb", "x": 397.28, "y": 0.0, "z": -182.62, "yaw": 0.0, "name": "TaschenbergWest", "gids": ["DESNATPU1000DPKm", "DESNATPU1000DPKm_0", "DESNATPU1000DPKm_1", "DESNATPU1000DPKm_2", "DESNATPU1000DPKm_3", "DESNATPU1000DPKm_4", "DESNATPU1000DPKm_5", "DESNATPU1000DPKm_6", "DESNATPU1000DPKm_7", "DESNATPU1000DPKm_8", "DESNATPU1000DPKm_9", "DESNATPU1000DPKm_10", "DESNATPU1000DPKm_11", "DESNATPU1000DPKm_12", "DESNATPU1000DPKm_13", "DESNATPU1000DPKm_14", "DESNATPU1000DPKm_15", "DESNATPU1000DPKm_16", "DESNATPU1000DPKm_17"], "licht": 0.5},
	{"file": "taschen_ost.glb", "x": 397.28, "y": 0.0, "z": -182.62, "yaw": 0.0, "name": "TaschenbergOst", "gids": ["DESNATPU1000DPKm", "DESNATPU1000DPKm_0", "DESNATPU1000DPKm_1", "DESNATPU1000DPKm_2", "DESNATPU1000DPKm_3", "DESNATPU1000DPKm_4", "DESNATPU1000DPKm_5", "DESNATPU1000DPKm_6", "DESNATPU1000DPKm_7", "DESNATPU1000DPKm_8", "DESNATPU1000DPKm_9", "DESNATPU1000DPKm_10", "DESNATPU1000DPKm_11", "DESNATPU1000DPKm_12", "DESNATPU1000DPKm_13", "DESNATPU1000DPKm_14", "DESNATPU1000DPKm_15", "DESNATPU1000DPKm_16", "DESNATPU1000DPKm_17"], "licht": 0.45},
	{"file": "taschen_hof.glb", "x": 397.28, "y": 0.0, "z": -182.62, "yaw": 0.0, "name": "TaschenbergHoefe", "gids": ["DESNATPU1000DPKm", "DESNATPU1000DPKm_0", "DESNATPU1000DPKm_1", "DESNATPU1000DPKm_2", "DESNATPU1000DPKm_3", "DESNATPU1000DPKm_4", "DESNATPU1000DPKm_5", "DESNATPU1000DPKm_6", "DESNATPU1000DPKm_7", "DESNATPU1000DPKm_8", "DESNATPU1000DPKm_9", "DESNATPU1000DPKm_10", "DESNATPU1000DPKm_11", "DESNATPU1000DPKm_12", "DESNATPU1000DPKm_13", "DESNATPU1000DPKm_14", "DESNATPU1000DPKm_15", "DESNATPU1000DPKm_16", "DESNATPU1000DPKm_17"], "licht": 0.5},
	{"file": "schau_front.glb", "x": 118.80, "y": 0.0, "z": -199.45, "yaw": 0.0, "name": "SchauspielhausVorderhaus", "gids": ["DESNATPU1000HrZM"]},
	{"file": "schau_sued.glb", "x": 118.80, "y": 0.0, "z": -199.45, "yaw": 0.0, "name": "SchauspielhausRotunde", "gids": ["DESNATPU1000HrZM"]},
	{"file": "schau_hinten.glb", "x": 118.80, "y": 0.0, "z": -199.45, "yaw": 0.0, "name": "SchauspielhausBuehne", "gids": ["DESNATPU1000HrZM"]},
	{"file": "cholerabrunnen.glb", "x": 318.3, "y": -0.93, "z": -148.8, "yaw": -13.0, "name": "Cholerabrunnen", "gids": []},
	# Italienisches Dörfchen: Hauptbau, Pavillon mit Gang und die Terrassen gehören zusammen
	{"file": "doerfchen.glb", "x": 489.435, "y": 0.0, "z": -431.355, "yaw": 0.0, "name": "ItalienischesDoerfchen", "gids": ["DESNATPU1000D9ai_0", "DESNATPU1000D9ai_1", "DESNATPU1000D9ai_2", "DESNATPU1000D9ai_3"], "licht": 0.5},
	{"file": "doerfchen_klein.glb", "x": 445.34, "y": 0.0, "z": -464.22, "yaw": 0.0, "name": "DoerfchenPavillon", "gids": ["DESNATPU1000D9ai_0", "DESNATPU1000D9ai_1", "DESNATPU1000D9ai_2", "DESNATPU1000D9ai_3"], "licht": 0.35},
	{"file": "doerfchen_terrasse.glb", "x": 489.435, "y": 0.0, "z": -431.355, "yaw": 0.0, "name": "DoerfchenTerrassen", "gids": ["DESNATPU1000D9ai_0", "DESNATPU1000D9ai_1", "DESNATPU1000D9ai_2", "DESNATPU1000D9ai_3"], "licht": 0.5},
	{"file": "treu_treppe.glb", "x": 960.0, "y": 0.0, "z": -236.0, "yaw": 0.0, "name": "TreuTreppe", "gids": []},
	# Kunstakademie und Lipsiusbau bestehen im Stadtmodell aus zwei Gebäuden, die über alle drei Modelle greifen: nur zusammen einbauen
	{"file": "akademie_nord.glb", "x": 862.0, "y": 0.0, "z": -285.0, "yaw": 0.0, "name": "AkademieNord", "gids": ["DESNATPU1000C0vU", "DESNATPU1000DbF4"], "licht": 1.0},
	{"file": "akademie_sued.glb", "x": 905.0, "y": 0.0, "z": -236.0, "yaw": 0.0, "name": "AkademieSued", "gids": ["DESNATPU1000C0vU", "DESNATPU1000DbF4"], "licht": 1.0},
	{"file": "lipsiusbau.glb", "x": 905.0, "y": 0.0, "z": -236.0, "yaw": 0.0, "name": "Lipsiusbau", "gids": ["DESNATPU1000C0vU", "DESNATPU1000DbF4"], "licht": 1.0},
	# Neues Rathaus ohne Turm: die Dächer greifen ineinander, die vier Flügel nur zusammen einbauen
	{"file": "rathaus_ost.glb", "x": 740.0, "y": 0.0, "z": 270.0, "yaw": 0.0, "name": "RathausOst", "gids": ["DESNATPU1000D5Rr_22", "DESNATPU1000D5Rr_15", "DESNATPU1000D5Rr_28", "DESNATPU1000D5Rr_13", "DESNATPU1000D5Rr_14", "DESNATPU1000D5Rr_4"], "gruppe": "rathaus", "licht": 0.35},
	{"file": "rathaus_sued.glb", "x": 740.0, "y": 0.0, "z": 270.0, "yaw": 0.0, "name": "RathausSued", "gids": ["DESNATPU1000D5Rr_1", "DESNATPU1000D5Rr_2", "DESNATPU1000D5Rr_21", "DESNATPU1000D5Rr_19"], "gruppe": "rathaus", "licht": 0.35},
	{"file": "rathaus_nord.glb", "x": 740.0, "y": 0.0, "z": 270.0, "yaw": 0.0, "name": "RathausNord", "gids": ["DESNATPU1000D5Rr_17", "DESNATPU1000D5Rr_0", "DESNATPU1000D5Rr_16"], "gruppe": "rathaus", "licht": 0.35},
	{"file": "rathaus_west.glb", "x": 740.0, "y": 0.0, "z": 270.0, "yaw": 0.0, "name": "RathausWest", "gids": ["DESNATPU1000D5Rr_6", "DESNATPU1000D5Rr_20", "DESNATPU1000D5Rr_3", "DESNATPU1000D5Rr_24", "DESNATPU1000D5Rr_18", "DESNATPU1000D5Rr_12", "DESNATPU1000D5Rr_26", "DESNATPU1000D5Rr_10", "DESNATPU1000D5Rr_9", "DESNATPU1000D5Rr_8", "DESNATPU1000D5Rr_29", "DESNATPU1000D5Rr_23", "DESNATPU1000DdDk"], "gruppe": "rathaus", "licht": 0.3},
	{"file": "gewandhaus.glb", "x": 810.0, "y": 0.0, "z": 224.0, "yaw": 0.0, "name": "Gewandhaus", "gids": ["DESNATPU1000CoK9_0", "DESNATPU1000CoK9_1", "DESNATPU1000CoK9_2", "DESNATPU1000CoK9_3", "DESNATPU1000CoK9_4"], "licht": 0.35},
	{"file": "lingner.glb", "x": 4748.9, "y": 43.95, "z": -1433.72, "yaw": -26.45, "name": "Lingnerschloss", "gids": ["DESNATPU1000Awxq"], "licht": 0.8, "gruppe": "lingner"},
	{"file": "lingner_fluegel.glb", "x": 4748.9, "y": 43.95, "z": -1433.72, "yaw": -26.45, "name": "LingnerschlossFlügel", "gids": [], "licht": 1.0, "gruppe": "lingner"},
	{"file": "lingner_terrasse.glb", "x": 4748.9, "y": 43.95, "z": -1433.72, "yaw": -26.45, "name": "LingnerschlossTerrassen", "gids": [], "gruppe": "lingner"},
	{"file": "lingner_wein.glb", "x": 4748.9, "y": 43.95, "z": -1433.72, "yaw": -26.45, "name": "LingnerschlossWeinberg", "gids": [], "gruppe": "lingner"},
	{"file": "albr_haus.glb", "x": 4509.99, "y": 36.0, "z": -1523.97, "yaw": -5.7, "name": "Albrechtsberg", "gids": ["DESNATPU1000IVDI"], "licht": 0.5, "gruppe": "albrechtsberg"},
	{"file": "albr_tuerme.glb", "x": 4509.99, "y": 36.0, "z": -1523.97, "yaw": -5.7, "name": "AlbrechtsbergTürme", "gids": [], "licht": 0.5, "gruppe": "albrechtsberg"},
	{"file": "albr_terrasse.glb", "x": 4509.99, "y": 36.0, "z": -1523.97, "yaw": -5.7, "name": "AlbrechtsbergTerrasse", "gids": [], "gruppe": "albrechtsberg"},
	{"file": "albr_nord.glb", "x": 4509.99, "y": 36.0, "z": -1523.97, "yaw": -5.7, "name": "AlbrechtsbergGarten", "gids": [], "gruppe": "albrechtsberg"},
	{"file": "albr_bad.glb", "x": 4509.99, "y": 36.0, "z": -1523.97, "yaw": -5.7, "name": "AlbrechtsbergBad", "gids": [], "gruppe": "albrechtsberg"},
	{"file": "albr_hang.glb", "x": 4509.99, "y": 36.0, "z": -1523.97, "yaw": -5.7, "name": "AlbrechtsbergHang", "gids": [], "gruppe": "albrechtsberg"},
	{"file": "albr_viadukt.glb", "x": 4509.99, "y": 36.0, "z": -1523.97, "yaw": -5.7, "name": "AlbrechtsbergViadukt", "gids": [], "gruppe": "albrechtsberg"},
	{"file": "eck_haus.glb", "x": 4878.0, "y": 41.1, "z": -1376.0, "yaw": -24.3, "name": "Eckberg", "gids": ["DESNATPU1000Eieb"], "licht": 0.9, "gruppe": "eckberg"},
	{"file": "eck_turm.glb", "x": 4878.0, "y": 41.1, "z": -1376.0, "yaw": -24.3, "name": "EckbergTürme", "gids": [], "licht": 0.6, "gruppe": "eckberg"},
	{"file": "eck_nord.glb", "x": 4878.0, "y": 41.1, "z": -1376.0, "yaw": -24.3, "name": "EckbergNordflügel", "gids": [], "licht": 0.9, "gruppe": "eckberg"},
	{"file": "eck_garten.glb", "x": 4878.0, "y": 41.1, "z": -1376.0, "yaw": -24.3, "name": "EckbergGarten", "gids": [], "gruppe": "eckberg"},
]

# Geländekorrekturen in Weltkoordinaten. Das 1-m-Höhenraster verschleift Mauern, Treppen und Baumkronen; die Modelle brauchen
# saubere Flächen. tools/blender/altstadt/gelaende.py liest denselben Abschnitt (zum Backen), deshalb hier nur schlichte
# Listen ohne Rechnungen.
#   flaechen: Vieleck, Höhe läuft gerade von y[0] am Anfang der Achse bis y[1] an deren Ende
#   mauern:   Linie, tiefe Seite links in Laufrichtung gesehen von oben (x nach rechts, z nach unten: Normale (-tz, tx));
#             davor wird auf Fußhöhe gekappt, dahinter bis zur Mauer aufgefüllt
#   kappen:   einzelne Zellen (x, z der Nordwestecke, Höhe in Zentimetern), dort höchstens diese Höhe
# GELAENDE ANFANG
const GELAENDE := {
	"flaechen": [
		# Palais im Großen Garten: Höfe eben, unter Treppen und Hofbelag tiefer; im Raster steht dort ein flacher Buckel vom Baukörper
		{"poly": [[2277.08, 1433.34], [2284.04, 1437.87], [2270.46, 1458.74], [2263.5, 1454.21]], "achse": [[2270.29, 1443.78], [2277.25, 1448.3]], "y": [0.85, 0.87]},
		{"poly": [[2268.49, 1446.54], [2273.94, 1450.09], [2268.95, 1457.76], [2263.5, 1454.21]], "achse": [[2270.29, 1443.78], [2275.74, 1447.32]], "y": [0.76, 0.76]},
		{"poly": [[2277.08, 1433.34], [2282.53, 1436.89], [2277.54, 1444.56], [2272.09, 1441.01]], "achse": [[2270.29, 1443.78], [2275.74, 1447.32]], "y": [0.76, 0.76]},
		{"poly": [[2246.9, 1443.41], [2239.95, 1438.88], [2253.53, 1418.01], [2260.49, 1422.54]], "achse": [[2253.69, 1432.98], [2246.74, 1428.45]], "y": [0.85, 0.87]},
		{"poly": [[2255.49, 1430.21], [2250.05, 1426.67], [2255.04, 1419.0], [2260.49, 1422.54]], "achse": [[2253.69, 1432.98], [2248.25, 1429.43]], "y": [0.76, 0.76]},
		{"poly": [[2246.9, 1443.41], [2241.46, 1439.87], [2246.45, 1432.2], [2251.89, 1435.74]], "achse": [[2253.69, 1432.98], [2248.25, 1429.43]], "y": [0.76, 0.76]},
		# Freitreppe am Lingnerplatz: Das Raster läuft auf Straßenhöhe bis über die unteren Stufen hinaus
		{"poly": [[1196.1, 719.1], [1200.8, 722.2], [1181.5, 751.7], [1176.8, 748.6]], "achse": [[1186.3, 734.1], [1191.0, 737.2]], "y": [0.42, 0.02]},
		{"poly": [[1176.8, 748.6], [1181.5, 751.7], [1178.7, 756.0], [1174.0, 752.9]], "achse": [[1186.3, 734.1], [1191.0, 737.2]], "y": [0.78, 0.08]},
		{"poly": [[1200.8, 722.2], [1203.2, 723.8], [1181.1, 757.6], [1178.7, 756.0]], "achse": [[1191.0, 737.2], [1193.4, 738.7]], "y": [0.08, 0.15]},
		{"poly": [[629.2, -333.0], [629.0, -325.0], [632.6, -324.6], [633.2, -322.6], [641.9, -320.5], [642.0, -322.4], [643.2, -325.3], [646.7, -326.2], [662.0, -322.6], [662.0, -349.1], [634.8, -355.9], [632.6, -347.5]], "achse": [[632.1, -339.9], [662.0, -334.0]], "y": [5.22, 5.7]},
		{"poly": [[662.0, -322.6], [679.3, -318.1], [680.6, -317.1], [680.6, -314.0], [688.2, -312.2], [698.9, -310.3], [700.5, -317.0], [704.5, -316.3], [704.5, -344.3], [694.4, -346.0], [686.1, -347.3], [685.1, -343.2], [662.0, -349.1]], "achse": [[662.0, -334.0], [704.5, -330.0]], "y": [5.7, 5.75]},
		{"poly": [[704.5, -315.5], [711.0, -314.0], [711.0, -343.0], [704.5, -344.6]], "achse": [[704.5, -330.0], [710.5, -330.0]], "y": [5.75, 4.72]},
		# Die Rohdaten haben vor den Mauern einen Graben von bis zu drei Metern: Mauerfüße auf Straßenhöhe auffüllen
		{"poly": [[633.0, -355.6], [634.0, -359.0], [664.0, -353.6], [666.4, -352.6], [665.6, -347.6], [634.8, -355.4]], "achse": [[637.0, -357.0], [664.0, -352.0]], "y": [-1.10, -2.42]},
		{"poly": [[703.9, -351.6], [703.9, -343.6], [709.3, -342.4], [709.3, -351.2]], "achse": [[703.9, -347.0], [709.3, -347.0]], "y": [-3.88, -4.22]},
		{"poly": [[709.3, -351.2], [709.3, -342.8], [731.0, -337.8], [735.5, -337.9], [739.4, -335.3], [740.7, -333.0], [741.8, -335.0], [739.6, -340.0], [733.0, -344.6], [720.0, -347.6]], "achse": [[709.3, -347.0], [741.0, -336.0]], "y": [-4.22, -4.34]},
		{"poly": [[678.8, -317.4], [680.0, -316.6], [680.2, -314.6], [680.0, -312.0], [677.0, -312.0], [677.0, -317.0]], "achse": [[677.0, -314.0], [680.0, -314.0]], "y": [-2.20, -2.23]},
		{"poly": [[640.3, -321.0], [642.3, -320.9], [642.3, -315.8], [640.3, -316.2]], "achse": [[641.0, -321.0], [641.0, -316.0]], "y": [-0.98, -0.97]},
		{"poly": [[619.0, -321.3], [628.5, -319.1], [628.5, -318.4], [619.0, -320.1]], "achse": [[620.0, -320.5], [628.0, -319.0]], "y": [-0.33, -0.30]},
		{"poly": [[646.0, -314.0], [660.0, -310.7], [660.0, -312.4], [646.0, -315.7]], "achse": [[648.0, -315.0], [657.0, -313.0]], "y": [-1.24, -1.54]},
		{"poly": [[808.0, -322.6], [813.6, -321.6], [813.6, -314.4], [808.0, -315.1]], "achse": [[808.0, -318.0], [813.0, -318.0]], "y": [-4.24, -4.26]},
		{"poly": [[848.6, -318.4], [854.8, -317.4], [854.8, -307.9], [848.6, -309.0]], "achse": [[849.0, -314.0], [854.0, -314.0]], "y": [-4.31, -4.33]},
		# Gruben und Höcker der Rohdaten auf der Osthälfte der Terrasse und davor
		{"poly": [[1054.6, -190.9], [1058.8, -192.6], [1060.0, -190.5], [1056.0, -188.8]], "achse": [[1055.0, -190.0], [1060.0, -191.0]], "y": [-3.1, -3.11]},
		{"poly": [[1080.4, -164.5], [1093.4, -151.7], [1096.4, -154.8], [1088.5, -164.5], [1084.6, -168.0]], "achse": [[1086.0, -168.5], [1092.0, -151.2]], "y": [-1.9, 0.05]},
		{"poly": [[1078.2, -166.7], [1080.4, -164.5], [1084.6, -168.0], [1081.5, -169.0]], "achse": [[1080.4, -168.4], [1082.1, -165.5]], "y": [-3.06, -1.64]},
		{"poly": [[850.0, -299.5], [876.0, -296.2], [876.0, -291.5], [850.0, -295.0]], "achse": [[850.0, -297.0], [876.0, -294.0]], "y": [4.64, 4.64]},
		{"poly": [[829.0, -301.5], [836.0, -301.0], [836.0, -296.0], [829.0, -296.5]], "achse": [[829.0, -299.0], [836.0, -299.0]], "y": [4.66, 4.66]},
		{"poly": [[936.0, -299.0], [940.0, -299.0], [940.0, -294.0], [936.0, -294.0]], "achse": [[936.0, -297.0], [940.0, -297.0]], "y": [4.72, 4.74]},
		{"poly": [[928.0, -283.5], [935.5, -283.0], [935.5, -274.5], [929.0, -275.0]], "achse": [[929.0, -275.0], [931.0, -283.0]], "y": [4.63, 4.76]},
		{"poly": [[900.0, -319.2], [928.2, -318.4], [928.2, -311.8], [925.4, -312.4], [922.4, -300.0], [921.5, -298.0], [912.0, -299.5], [900.0, -301.0]], "achse": [[900.0, -310.0], [928.0, -310.0]], "y": [-4.33, -4.29]},
		{"poly": [[1004.2, -303.0], [1006.6, -303.0], [1006.6, -298.9], [1004.2, -298.9]], "achse": [[1004.2, -303.2], [1004.2, -299.4]], "y": [4.7, 5.40]},
		{"poly": [[1006.6, -303.0], [1009.0, -303.0], [1009.0, -298.9], [1006.6, -298.9]], "achse": [[1006.6, -303.2], [1006.6, -299.4]], "y": [4.7, 5.67]},
		{"poly": [[1009.0, -303.0], [1011.4, -303.0], [1011.4, -298.9], [1009.0, -298.9]], "achse": [[1009.0, -303.2], [1009.0, -299.4]], "y": [4.7, 5.95]},
		{"poly": [[1011.4, -303.0], [1013.8, -303.0], [1013.8, -298.9], [1011.4, -298.9]], "achse": [[1011.4, -303.2], [1011.4, -299.4]], "y": [4.7, 6.22]},
		{"poly": [[1013.8, -303.0], [1016.2, -303.0], [1016.2, -298.9], [1013.8, -298.9]], "achse": [[1013.8, -303.2], [1013.8, -299.4]], "y": [4.7, 6.50]},
		{"poly": [[1016.2, -303.0], [1018.6, -303.0], [1018.6, -298.9], [1016.2, -298.9]], "achse": [[1016.2, -303.2], [1016.2, -299.4]], "y": [4.7, 6.77]},
		{"poly": [[1018.6, -303.0], [1021.0, -303.0], [1021.0, -298.9], [1018.6, -298.9]], "achse": [[1018.6, -303.2], [1018.6, -299.4]], "y": [4.7, 7.04]},
		{"poly": [[1021.0, -303.0], [1023.4, -303.0], [1023.4, -298.9], [1021.0, -298.9]], "achse": [[1021.0, -303.2], [1021.0, -299.4]], "y": [4.7, 7.32]},
		{"poly": [[1023.4, -303.0], [1025.8, -303.0], [1025.8, -298.9], [1023.4, -298.9]], "achse": [[1023.4, -303.2], [1023.4, -299.4]], "y": [4.7, 7.59]},
		{"poly": [[1025.8, -303.0], [1028.2, -303.0], [1028.2, -298.9], [1025.8, -298.9]], "achse": [[1025.8, -303.2], [1025.8, -299.4]], "y": [4.7, 7.87]},
		{"poly": [[1112.9, -302.2], [1115.1, -302.2], [1115.1, -290.9], [1112.9, -290.9]], "achse": [[1114.0, -302.0], [1114.0, -291.0]], "y": [-3.86, -3.68]},
		{"poly": [[1110.9, -291.0], [1114.2, -291.0], [1112.4, -279.4], [1110.7, -279.4]], "achse": [[1113.0, -291.0], [1111.0, -280.0]], "y": [-3.64, -3.33]},
		{"poly": [[1053.8, -199.9], [1060.4, -199.9], [1060.5, -194.0], [1054.2, -191.6]], "achse": [[1054.0, -199.0], [1060.0, -199.0]], "y": [4.62, 4.6]},
		{"poly": [[1085.9, -161.2], [1090.5, -158.7], [1095.5, -153.5], [1092.0, -151.4], [1087.8, -153.0], [1084.6, -157.0]], "achse": [[1086.0, -160.0], [1094.0, -153.0]], "y": [-0.05, -0.12]},
		{"poly": [[729.0, -303.4], [734.0, -302.3], [734.0, -297.4], [729.0, -299.6]], "achse": [[729.5, -300.0], [734.0, -299.0]], "y": [-2.24, -2.38]},
		{"poly": [[610.0, -353.4], [606.4, -339.4], [613.1, -331.8], [617.6, -341.1], [617.8, -345.3], [618.0, -352.6]], "achse": [[610.0, -344.0], [614.0, -344.0]], "y": [-0.62, -0.3]},
		{"poly": [[614.41, -349.85], [632.5, -345.51], [634.29, -347.86], [634.3, -348.4], [636.2, -355.7], [640.0, -360.0], [626.0, -362.0], [608.0, -359.0], [615.34, -353.74]], "achse": [[617.0, -355.0], [636.0, -357.0]], "y": [-0.45, -0.95]},
		{"poly": [[611.84, -339.15], [629.93, -334.82], [630.47, -331.91], [630.6, -331.6], [630.6, -319.0], [612.0, -322.4], [610.91, -335.26]], "achse": [[612.0, -330.0], [629.0, -326.0]], "y": [-0.42, -0.3]},
		# Freitreppe: Rampe überall gut handbreit unter den Stufen, sonst sticht das Gelände hinten durch die Auftritte
		{"poly": [[611.54, -350.54], [617.43, -349.13], [614.86, -338.43], [608.98, -339.84]], "achse": [[610.26, -345.19], [616.14, -343.78]], "y": [-0.52, 0.0]},
		{"poly": [[617.43, -349.13], [632.35, -345.55], [629.79, -334.85], [614.86, -338.43]], "achse": [[616.14, -343.78], [631.07, -340.2]], "y": [0.91, 5.12]},
		{"poly": [[713.8, -324.6], [763.4, -313.5], [760.8, -301.6], [711.1, -312.7]], "achse": [[711.5, -314.4], [760.3, -303.4]], "y": [4.72, 4.72]},
		{"poly": [[699.7, -321.1], [712.4, -318.3], [711.1, -312.7], [701.7, -314.8], [700.8, -310.8], [697.5, -311.6]], "achse": [[704.7, -315.9], [711.5, -314.4]], "y": [5.6, 4.72]},
		{"poly": [[733.3, -299.7], [761.6, -293.4], [762.3, -296.3], [768.7, -295.4], [767.0, -287.6], [732.3, -295.4]], "achse": [[733.7, -299.1], [767.8, -291.5]], "y": [-2.4, -2.42]},
		{"poly": [[761.3, -321.8], [775.5, -319.6], [776.3, -320.5], [791.2, -318.4], [791.8, -317.3], [800.0, -316.5], [800.0, -303.5], [791.3, -300.2], [779.3, -302.0], [764.6, -304.4], [764.0, -303.9], [761.3, -302.9]], "achse": [[762.0, -310.0], [800.0, -310.0]], "y": [4.72, 4.72]},
		{"poly": [[770.5, -303.2], [792.1, -300.3], [790.2, -286.2], [768.6, -289.1]], "achse": [[781.3, -301.7], [779.8, -290.9]], "y": [-2.44, -2.42]},
		{"poly": [[774.5, -320.9], [793.5, -318.3], [795.0, -335.0], [777.0, -337.0]], "achse": [[784.0, -320.0], [786.0, -334.0]], "y": [-4.42, -4.46]},
		{"poly": [[1053.1, -189.4], [1074.0, -168.9], [1080.0, -174.5], [1073.0, -187.0], [1069.5, -194.0], [1068.5, -196.6], [1053.7, -191.2]], "achse": [[1053, -189], [1075, -180]], "y": [-3.1, -3.12]},
		{"poly": [[1068.5, -196.6], [1082.5, -202.3], [1090.5, -198.0], [1086.0, -190.0], [1073.0, -187.0]], "achse": [[1070, -194], [1084, -199]], "y": [-3.1, -2.45]},
		{"poly": [[1082.5, -202.3], [1095.7, -253.7], [1104.0, -251.6], [1090.8, -199.0]], "achse": [[1084, -202], [1097, -253]], "y": [-2.45, -2.8]},
		{"poly": [[1095.7, -253.7], [1106.1, -295.1], [1114.4, -293.6], [1104.0, -251.6]], "achse": [[1097, -253], [1107, -295]], "y": [-2.8, -3.6]},
		{"poly": [[1106.1, -295.1], [1105.0, -300.0], [1101.4, -303.8], [1098.7, -304.8], [1099.0, -310.5], [1106.0, -310.0], [1113.0, -303.0], [1114.4, -293.6]], "achse": [[1107, -295], [1101, -306]], "y": [-3.6, -4.1]},
		{"poly": [[1098.0, -304.6], [1000.0, -309.4], [960.0, -311.2], [960.0, -305.0], [1000.0, -303.0], [1035.4, -302.6], [1065.4, -302.6], [1065.4, -293.6], [1070.0, -294.4], [1097.0, -297.6]], "achse": [[960, -308], [1098, -301]], "y": [4.7, 4.7]},
		{"poly": [[960.6, -311.4], [959.5, -312.4], [928.0, -314.3], [928.2, -311.5], [924.0, -303.0], [930.0, -298.5], [966.0, -298.5], [966.0, -311.2]], "achse": [[926, -306], [966, -306]], "y": [4.7, 4.7]},
		# Cholerabrunnen: das Höhenmodell trägt hier noch den Buckel des Brunnens
		{"poly": [[318.3, -155.0], [322.68, -153.18], [324.5, -148.8], [322.68, -144.42], [318.3, -142.6], [313.92, -144.42], [312.1, -148.8], [313.92, -153.18]], "achse": [[318.3, -155.0], [318.3, -142.6]], "y": [-0.95, -0.95]},
		# Brühlscher Garten: Vorplatz, Becken und Treppen des Delphinbrunnens
		{"poly": [[989.34, -290.8], [986.15, -264.99], [979.6, -265.81], [982.79, -291.61]], "achse": [[987.65, -277.91], [981.69, -278.65]], "y": [4.7, 4.72]},
		{"poly": [[994.83, -285.48], [994.3, -281.21], [995.08, -280.16], [995.74, -278.6], [995.83, -276.89], [995.33, -275.26], [994.3, -273.9], [993.29, -273.08], [992.77, -268.81], [987.01, -269.52], [985.87, -270.87], [985.67, -271.7], [987.24, -284.41], [987.64, -285.16], [989.08, -286.19]], "achse": [[993.6, -277.17], [987.65, -277.91]], "y": [4.45, 4.45]},
		{"poly": [[995.63, -285.38], [996.04, -288.76], [993.4, -289.08], [992.99, -285.71]], "achse": [[995.7, -285.98], [993.06, -286.31]], "y": [6.98, 5.86]},
		{"poly": [[992.99, -285.71], [993.4, -289.08], [992.01, -289.26], [991.6, -285.88]], "achse": [[993.06, -286.31], [991.67, -286.48]], "y": [5.86, 5.8]},
		{"poly": [[991.6, -285.88], [992.01, -289.26], [988.8, -289.66], [988.38, -286.28]], "achse": [[991.67, -286.48], [988.45, -286.88]], "y": [5.8, 4.5]},
		{"poly": [[993.56, -268.71], [993.14, -265.34], [990.5, -265.66], [990.92, -269.04]], "achse": [[993.49, -268.12], [990.85, -268.44]], "y": [6.98, 5.86]},
		{"poly": [[990.92, -269.04], [990.5, -265.66], [989.11, -265.84], [989.53, -269.21]], "achse": [[990.85, -268.44], [989.46, -268.61]], "y": [5.86, 5.8]},
		{"poly": [[989.53, -269.21], [989.11, -265.84], [985.9, -266.23], [986.31, -269.61]], "achse": [[989.46, -268.61], [986.24, -269.01]], "y": [5.8, 4.5]},
		# Ende Delphinbrunnen
		{"poly": [[951.68, -249.82], [974.24, -224.05], [985.0, -233.47], [966.26, -254.88], [957.17, -254.63]], "achse": [[963.4, -236.43], [974.16, -245.85]], "y": [4.66, 4.68]},
		{"poly": [[951.81, -249.67], [942.9, -241.33], [946.04, -233.19], [957.9, -219.64], [965.81, -216.67], [974.24, -224.05]], "achse": [[962.12, -235.31], [952.34, -226.74]], "y": [-0.25, -0.3]},
		{"poly": [[950.99, -249.45], [959.15, -256.83], [940.3, -277.67], [932.14, -270.29]], "achse": [[941.87, -259.54], [950.02, -266.92]], "y": [4.62, 4.66]},
		{"poly": [[791.19, -304.25], [790.09, -296.53], [914.85, -278.88], [915.94, -286.6]], "achse": [[790.65, -300.49], [915.41, -282.84]], "y": [4.62, 4.62]},
		{"poly": [[914.73, -286.53], [921.8, -286.48], [927.79, -282.55], [935.78, -271.75], [929.4, -266.2], [924.6, -270.2], [915.2, -273.8], [913.4, -277.63]], "achse": [[914.64, -282.5], [932.94, -269.65]], "y": [4.62, 4.64]},
		{"poly": [[679.6, -313.4], [692.4, -311.4], [692.6, -296.0], [686.0, -296.0], [684.5, -303.0], [679.6, -306.5]], "achse": [[688.0, -311.0], [688.0, -297.0]], "y": [-2.24, -2.12]},
		# Neumarkt: Freitreppe des Johanneums, Friedensbrunnen, Durchfahrt zum Stallhof, Halle im Westflügel
		{"poly": [[644.66, -141.46], [667.99, -148.59], [670.89, -139.12], [647.55, -131.99]], "achse": [[646.19, -137.12], [669.15, -144.13]], "y": [0.31, 0.31]},
		{"poly": [[668.19, -119.14], [665.95, -116.43], [662.44, -116.11], [659.73, -118.35], [659.41, -121.86], [661.65, -124.57], [665.16, -124.89], [667.87, -122.65]], "achse": [[660.0, -120.5], [667.0, -120.5]], "y": [0.5, 0.5]},
		{"poly": [[660.66, -216.41], [652.52, -213.89], [653.82, -209.69], [661.96, -212.21]], "achse": [[660.17, -213.95], [654.13, -212.08]], "y": [-0.56, -0.23]},
		{"poly": [[652.91, -215.24], [654.83, -209.24], [658.16, -210.3], [655.73, -217.92]], "achse": [[653.1, -215.3], [654.93, -209.58]], "y": [-0.27, -0.27]},
		{"poly": [[618.26, -204.39], [613.95, -203.08], [615.18, -199.06], [619.49, -200.38]], "achse": [[618.34, -204.11], [614.52, -202.93]], "y": [-0.1, -0.1]},
		# Pferdeschwemme mit Zufahrt, Durchgang unter der Pferderampe
		{"poly": [[611.22, -208.87], [604.22, -205.07], [596.09, -207.52], [592.36, -214.29], [594.33, -220.42], [601.57, -224.32], [608.65, -222.41], [613.25, -215.71]], "achse": [[596.0, -214.0], [610.0, -214.0]], "y": [-1.75, -1.75]},
		{"poly": [[616.7, -208.4], [616.41, -207.39], [611.22, -208.87], [613.25, -215.71], [618.19, -214.31], [617.9, -213.3]], "achse": [[617.3, -210.85], [612.24, -212.29]], "y": [-0.20, -1.22]},
		{"poly": [[593.6, -202.6], [592.4, -197.9], [585.6, -196.4], [584.6, -201.2]], "achse": [[592.6, -200.3], [585.8, -198.8]], "y": [-0.24, -0.62]},
		# Ende Pferdeschwemme
		# Stallhof: Boden des Langen Gangs
		{"poly": [[569.79, -271.87], [653.31, -215.7], [657.56, -219.88], [573.05, -276.72]], "achse": [[571.62, -274.4], [654.59, -218.6]], "y": [-0.17, -0.17]},
		# Taschenbergpalais: Westhof, Osthof, Innenhof
		{"poly": [[374.43, -190.01], [356.05, -195.2], [352.02, -180.95], [353.86, -179.71], [354.89, -177.13], [355.08, -175.21], [364.8, -172.46], [365.96, -174.01], [368.19, -175.66], [370.41, -175.76]], "achse": [[374.43, -190.01], [356.05, -195.2]], "y": [-1.5, -1.5]},
		{"poly": [[439.87, -171.53], [420.62, -176.97], [416.74, -163.2], [418.57, -161.96], [419.78, -159.64], [420.12, -157.88], [430.03, -155.09], [431.33, -156.38], [433.58, -157.72], [435.98, -157.77]], "achse": [[439.87, -171.53], [420.62, -176.97]], "y": [-1.52, -1.52]},
		{"poly": [[376.48, -170.41], [409.39, -161.12], [406.49, -145.31], [404.83, -138.72], [401.17, -136.42], [372.63, -144.27], [370.18, -148.09], [370.87, -154.23]], "achse": [[376.48, -170.41], [409.39, -161.12]], "y": [-1.58, -1.58]},
		# Italienisches Dörfchen: Uferweg, Weg am Altan, Terrassen am Gang und vor dem Pavillon, Treppe zum Terrassenufer
		{"poly": [[466.72, -467.92], [519.4, -431.38], [522.99, -436.56], [470.43, -473.26]], "achse": [[499.69, -446.15], [502.55, -450.25]], "y": [-0.68, -0.68]},
		{"poly": [[503.21, -421.56], [509.95, -416.88], [519.86, -431.18], [513.13, -435.86]], "achse": [[505.87, -419.96], [515.56, -433.92]], "y": [-0.66, -0.68]},
		{"poly": [[520.17, -432.67], [535.95, -421.73], [537.54, -424.03], [521.71, -434.89]], "achse": [[521.38, -433.54], [536.17, -423.28]], "y": [-0.68, -0.68]},
		{"poly": [[459.9, -469.13], [483.56, -452.71], [485.21, -455.1], [461.55, -471.51]], "achse": [[461.01, -469.33], [483.19, -453.94]], "y": [-0.25, -0.25]},
		{"poly": [[461.16, -471.66], [466.75, -467.78], [470.51, -473.21], [464.92, -477.08]], "achse": [[463.04, -474.01], [468.46, -470.25]], "y": [-0.25, -0.68]},
		{"poly": [[459.86, -468.91], [465.34, -476.8], [461.95, -478.41], [457.95, -479.48], [455.07, -479.54], [452.42, -479.06], [450.27, -478.24], [447.2, -475.74], [444.67, -472.63], [448.57, -470.17], [450.32, -473.58]], "achse": [[460.19, -469.9], [448.68, -477.88]], "y": [-0.26, -0.26]},
		{"poly": [[530.97, -407.9], [546.75, -396.95], [553.31, -406.4], [537.86, -417.12]], "achse": [[537.96, -403.05], [544.23, -412.09]], "y": [-0.85, -4.85]},
		{"poly": [[531.66, -416.43], [534.95, -414.15], [536.43, -416.28], [533.14, -418.56]], "achse": [[532.43, -416.14], [533.57, -417.78]], "y": [-0.2, -0.2]},
		# Neues Rathaus: Boden unter Arkade, Halle, Podesten, Freitreppen und Rampe
		{"poly": [[745.49, 311.86], [773.95, 262.82], [792.29, 273.46], [763.83, 322.50]], "achse": [[760.13, 287.63], [777.43, 297.67]], "y": [1.45, 1.45]},
		{"poly": [[760.93, 327.29], [794.56, 269.34], [802.34, 273.86], [768.72, 331.81]], "achse": [[778.29, 298.17], [785.21, 302.19]], "y": [1.35, 1.35]},
		{"poly": [[774.24, 322.30], [802.54, 273.51], [805.14, 275.02], [776.83, 323.80]], "achse": [[775.40, 323.09], [803.50, 274.65]], "y": [1.68, 1.42]},
		{"poly": [[774.24, 322.30], [776.05, 323.35], [768.53, 336.33], [764.98, 334.27], [766.99, 330.81], [768.72, 331.81]], "achse": [[775.40, 323.09], [767.87, 336.06]], "y": [1.45, 1.45]},
		# Nordende: Stufen und Sockel des Esels, Kellertreppe zum Ratskeller
		{"poly": [[797.49, 271.27], [798.64, 269.28], [803.66, 272.20], [802.50, 274.18]], "achse": [[800.04, 272.64], [801.15, 270.74]], "y": [1.3, 1.36]},
		{"poly": [[791.28, 273.80], [792.68, 271.38], [796.49, 273.59], [795.09, 276.01]], "achse": [[793.21, 274.46], [794.21, 272.73]], "y": [-2.3, -2.3]},
		{"poly": [[792.68, 271.38], [795.34, 266.79], [799.15, 269.00], [796.49, 273.59]], "achse": [[794.41, 272.38], [797.07, 267.80]], "y": [-2.3, 1.0]},
		# Südeingang: Podest und Stufen, Durchfahrt im Flügel zum Turm
		{"poly": [[686.46, 325.37], [704.40, 326.73], [703.93, 333.01], [685.98, 331.65]], "achse": [[695.40, 326.45], [694.96, 332.33]], "y": [1.85, 1.85]},
		{"poly": [[685.98, 331.65], [703.93, 333.01], [703.74, 335.50], [685.79, 334.15]], "achse": [[694.96, 332.33], [694.77, 334.83]], "y": [1.8, 1.33]},
		{"poly": [[685.79, 334.15], [703.74, 335.50], [703.59, 337.50], [685.64, 336.14]], "achse": [[694.77, 334.83], [694.62, 336.82]], "y": [1.38, 1.34]},
		{"poly": [[724.57, 262.62], [726.40, 258.62], [737.86, 263.87], [736.02, 267.87]], "achse": [[736.94, 265.87], [725.48, 260.62]], "y": [1.38, 1.27]},
		# Ende Rathaus
		# Lingnerschloss: Terrassenplatten, Treppenschächte, untere Terrasse und der Weg vor dem Weinberg
		# Hang vor der Gartenmauer: Buschwerk stand dort im Geländemodell als Hügel bis zwei Meter über den Terrassen
		{"poly": [[4730.7, -1421.7], [4719.0, -1427.5], [4716.7, -1422.8], [4728.4, -1417.0]], "achse": [[4740.4, -1416.7], [4738.2, -1412.2]], "y": [37.65, 37.35]},
		{"poly": [[4728.5, -1417.1], [4716.7, -1422.9], [4712.7, -1414.9], [4724.4, -1409.0]], "achse": [[4738.2, -1412.2], [4734.2, -1404.2]], "y": [37.35, 33.15]},
		{"poly": [[4750.2, -1411.9], [4762.0, -1406.1], [4759.7, -1401.5], [4747.9, -1407.3]], "achse": [[4740.4, -1416.7], [4738.2, -1412.2]], "y": [37.65, 37.35]},
		{"poly": [[4748.0, -1407.4], [4759.7, -1401.5], [4755.7, -1393.5], [4744.0, -1399.3]], "achse": [[4738.2, -1412.2], [4734.2, -1404.2]], "y": [37.35, 33.15]},
		{"poly": [[4728.1, -1416.6], [4747.8, -1406.8], [4744.0, -1399.3], [4724.4, -1409.1]], "achse": [[4737.9, -1411.7], [4734.2, -1404.2]], "y": [36.40, 33.15]},
		{"poly": [[4734.7, -1443.4], [4765.1, -1428.2], [4760.1, -1418.0], [4729.6, -1433.1]], "achse": [[4749.8, -1435.5], [4744.9, -1425.7]], "y": [42.65, 42.65]},
		{"poly": [[4765.2, -1428.5], [4780.6, -1420.9], [4779.1, -1417.8], [4763.7, -1425.5]], "achse": [[4764.1, -1426.1], [4779.3, -1418.6]], "y": [42.70, 42.70]},
		{"poly": [[4713.8, -1458.9], [4716.0, -1459.7], [4716.6, -1460.9], [4720.4, -1459.1], [4719.8, -1457.8], [4720.5, -1455.6], [4718.6, -1451.9], [4716.4, -1451.1], [4715.8, -1449.8], [4712.1, -1451.7], [4712.7, -1453.0], [4712.0, -1455.2]], "achse": [[4713.5, -1456.9], [4719.8, -1453.8]], "y": [42.90, 42.90]},
		{"poly": [[4728.1, -1430.9], [4759.2, -1415.4], [4757.6, -1412.2], [4726.5, -1427.7]], "achse": [[4743.1, -1422.1], [4741.8, -1419.4]], "y": [42.92, 42.92]},
		{"poly": [[4733.4, -1422.1], [4725.6, -1426.0], [4723.1, -1420.9], [4730.9, -1417.0]], "achse": [[4740.4, -1416.7], [4738.7, -1413.1]], "y": [37.55, 37.25]},
		{"poly": [[4732.8, -1420.9], [4730.6, -1421.9], [4728.8, -1418.2], [4730.9, -1417.1]], "achse": [[4739.7, -1415.2], [4738.7, -1413.2]], "y": [37.45, 36.25]},
		{"poly": [[4735.5, -1423.3], [4726.5, -1427.8], [4725.6, -1425.9], [4734.5, -1421.4]], "achse": [[4725.9, -1426.2], [4734.6, -1421.8]], "y": [42.05, 37.20]},
		{"poly": [[4749.0, -1414.4], [4756.8, -1410.5], [4754.2, -1405.4], [4746.4, -1409.3]], "achse": [[4740.4, -1416.7], [4738.7, -1413.1]], "y": [37.55, 37.25]},
		{"poly": [[4748.4, -1413.1], [4750.5, -1412.0], [4748.6, -1408.3], [4746.5, -1409.3]], "achse": [[4739.7, -1415.2], [4738.7, -1413.2]], "y": [37.45, 36.25]},
		{"poly": [[4748.7, -1416.7], [4757.7, -1412.3], [4756.7, -1410.4], [4747.8, -1414.8]], "achse": [[4756.7, -1410.8], [4748.0, -1415.2]], "y": [42.05, 37.20]},
		{"poly": [[4734.6, -1423.8], [4749.6, -1416.3], [4746.7, -1410.4], [4731.6, -1417.9]], "achse": [[4741.8, -1419.4], [4738.7, -1413.1]], "y": [37.50, 37.50]},
		{"poly": [[4731.4, -1418.1], [4747.0, -1410.3], [4745.7, -1407.7], [4730.1, -1415.5]], "achse": [[4728.4, -1417.1], [4748.1, -1407.3]], "y": [36.30, 36.30]},
		{"poly": [[4729.0, -1418.6], [4748.9, -1408.7], [4747.8, -1406.7], [4728.0, -1416.5]], "achse": [[4728.4, -1417.1], [4748.1, -1407.3]], "y": [36.25, 36.25]},
		# Schloss Albrechtsberg, Gartenseite: Vorfahrt, Freitreppe, Parterre, Rasen, Becken und Auffahrten
		{"poly": [[4505.79, -1618.86], [4532.26, -1616.21], [4528.19, -1575.42], [4501.72, -1578.06]], "achse": [[4505.79, -1618.86], [4532.26, -1616.21]], "y": [30.27, 30.27]},
		{"poly": [[4501.66, -1577.41], [4509.36, -1576.94], [4509.77, -1578.28], [4510.49, -1579.47], [4511.49, -1580.45], [4512.70, -1581.15], [4514.04, -1581.53], [4515.44, -1581.56], [4516.80, -1581.25], [4518.04, -1580.61], [4519.09, -1579.69], [4519.87, -1578.53], [4520.34, -1577.22], [4520.48, -1575.83], [4528.13, -1574.77], [4525.91, -1552.53], [4499.44, -1555.17]], "achse": [[4501.66, -1577.41], [4509.36, -1576.94]], "y": [33.00, 33.00]},
		{"poly": [[4515.34, -1580.62], [4517.47, -1579.97], [4519.19, -1578.56], [4520.23, -1576.59], [4520.45, -1574.38], [4519.80, -1572.25], [4518.39, -1570.54], [4516.42, -1569.49], [4514.21, -1569.27], [4512.08, -1569.92], [4510.37, -1571.34], [4509.32, -1573.30], [4509.10, -1575.51], [4509.75, -1577.64], [4511.17, -1579.36], [4513.13, -1580.40]], "achse": [[4515.34, -1580.62], [4517.47, -1579.97]], "y": [31.40, 31.40]},
		{"poly": [[4523.88, -1578.06], [4526.26, -1601.94], [4523.28, -1602.24], [4523.49, -1604.33], [4523.38, -1606.12], [4522.73, -1607.80], [4521.59, -1609.19], [4520.08, -1610.16], [4518.34, -1610.62], [4516.54, -1610.52], [4514.87, -1609.86], [4513.47, -1608.72], [4512.50, -1607.21], [4512.04, -1605.47], [4511.84, -1603.38], [4508.85, -1603.68], [4506.47, -1579.80], [4508.73, -1579.12], [4509.93, -1580.80], [4511.57, -1582.05], [4513.51, -1582.75], [4515.57, -1582.86], [4517.56, -1582.35], [4519.32, -1581.27], [4520.69, -1579.72], [4521.53, -1577.84]], "achse": [[4523.88, -1578.06], [4526.26, -1601.94]], "y": [29.00, 29.00]},
		{"poly": [[4491.82, -1546.29], [4531.62, -1542.31], [4530.87, -1534.85], [4491.07, -1538.82]], "achse": [[4491.82, -1546.29], [4531.62, -1542.31]], "y": [35.55, 35.55]},
		{"poly": [[4499.44, -1555.17], [4525.91, -1552.53], [4524.93, -1542.78], [4498.46, -1545.42]], "achse": [[4499.44, -1555.17], [4525.91, -1552.53]], "y": [35.55, 35.55]},
		{"poly": [[4506.89, -1556.34], [4519.53, -1555.08], [4518.86, -1548.41], [4506.22, -1549.67]], "achse": [[4512.51, -1549.19], [4513.11, -1555.26]], "y": [34.95, 32.35]},
		{"poly": [[4499.03, -1619.53], [4505.79, -1618.86], [4504.40, -1604.93], [4497.64, -1605.60]], "achse": [[4499.03, -1619.53], [4497.64, -1605.60]], "y": [29.73, 30.02]},
		{"poly": [[4497.64, -1605.60], [4504.40, -1604.93], [4504.01, -1600.94], [4497.24, -1601.62]], "achse": [[4497.64, -1605.60], [4497.24, -1601.62]], "y": [30.02, 30.28]},
		{"poly": [[4497.24, -1601.62], [4504.01, -1600.94], [4501.82, -1579.05], [4495.05, -1579.73]], "achse": [[4497.24, -1601.62], [4495.05, -1579.73]], "y": [30.28, 32.58]},
		{"poly": [[4495.05, -1579.73], [4501.82, -1579.05], [4501.42, -1575.07], [4494.66, -1575.75]], "achse": [[4495.05, -1579.73], [4494.66, -1575.75]], "y": [32.58, 32.78]},
		{"poly": [[4494.66, -1575.75], [4501.42, -1575.07], [4501.03, -1571.09], [4494.26, -1571.77]], "achse": [[4494.66, -1575.75], [4494.26, -1571.77]], "y": [32.78, 33.08]},
		{"poly": [[4494.26, -1571.77], [4501.03, -1571.09], [4499.24, -1553.18], [4492.47, -1553.86]], "achse": [[4494.26, -1571.77], [4492.47, -1553.86]], "y": [33.08, 34.93]},
		{"poly": [[4492.47, -1553.86], [4499.24, -1553.18], [4498.64, -1547.21], [4491.88, -1547.89]], "achse": [[4492.47, -1553.86], [4491.88, -1547.89]], "y": [34.93, 35.40]},
		{"poly": [[4491.88, -1547.89], [4498.64, -1547.21], [4498.44, -1545.22], [4491.68, -1545.90]], "achse": [[4491.88, -1547.89], [4491.68, -1545.90]], "y": [35.40, 35.48]},
		{"poly": [[4532.26, -1616.21], [4539.03, -1615.54], [4537.64, -1601.61], [4530.87, -1602.28]], "achse": [[4532.26, -1616.21], [4530.87, -1602.28]], "y": [29.73, 30.02]},
		{"poly": [[4530.87, -1602.28], [4537.64, -1601.61], [4537.24, -1597.63], [4530.47, -1598.30]], "achse": [[4530.87, -1602.28], [4530.47, -1598.30]], "y": [30.02, 30.28]},
		{"poly": [[4530.47, -1598.30], [4537.24, -1597.63], [4535.06, -1575.74], [4528.29, -1576.41]], "achse": [[4530.47, -1598.30], [4528.29, -1576.41]], "y": [30.28, 32.58]},
		{"poly": [[4528.29, -1576.41], [4535.06, -1575.74], [4534.66, -1571.76], [4527.89, -1572.43]], "achse": [[4528.29, -1576.41], [4527.89, -1572.43]], "y": [32.58, 32.78]},
		{"poly": [[4527.89, -1572.43], [4534.66, -1571.76], [4534.26, -1567.78], [4527.49, -1568.45]], "achse": [[4527.89, -1572.43], [4527.49, -1568.45]], "y": [32.78, 33.08]},
		{"poly": [[4527.49, -1568.45], [4534.26, -1567.78], [4532.47, -1549.87], [4525.71, -1550.54]], "achse": [[4527.49, -1568.45], [4525.71, -1550.54]], "y": [33.08, 34.93]},
		{"poly": [[4525.71, -1550.54], [4532.47, -1549.87], [4531.88, -1543.89], [4525.11, -1544.57]], "achse": [[4525.71, -1550.54], [4525.11, -1544.57]], "y": [34.93, 35.40]},
		{"poly": [[4525.11, -1544.57], [4531.88, -1543.89], [4531.68, -1541.90], [4524.91, -1542.58]], "achse": [[4525.11, -1544.57], [4524.91, -1542.58]], "y": [35.40, 35.48]},
		# Schlossterrasse: Podest und Belag bis zur Hangkante
		{"poly": [[4483.46, -1513.96], [4533.42, -1508.97], [4531.98, -1494.54], [4482.02, -1499.53]], "achse": [[4508.00, -1504.07], [4507.19, -1495.91]], "y": [35.83, 35.53]},
		{"poly": [[4483.66, -1517.96], [4483.27, -1514.02], [4499.44, -1512.41], [4504.37, -1506.39], [4512.03, -1505.63], [4518.05, -1510.55], [4530.24, -1509.34], [4530.59, -1512.87]], "achse": [[4483.66, -1517.96], [4483.27, -1514.02]], "y": [36.15, 36.15]},
		{"poly": [[4530.43, -1513.29], [4533.81, -1512.95], [4533.41, -1508.87], [4530.02, -1509.21]], "achse": [[4530.43, -1513.29], [4533.81, -1512.95]], "y": [35.80, 35.80]},
		{"poly": [[4531.84, -1511.34], [4533.83, -1511.14], [4533.56, -1508.35], [4531.57, -1508.55]], "achse": [[4531.78, -1510.74], [4533.77, -1510.54]], "y": [35.78, 35.78]},
		{"poly": [[4533.83, -1511.14], [4535.82, -1510.94], [4535.55, -1508.15], [4533.56, -1508.35]], "achse": [[4533.77, -1510.54], [4535.76, -1510.34]], "y": [35.78, 36.39]},
		{"poly": [[4535.82, -1510.94], [4537.32, -1510.79], [4537.04, -1508.00], [4535.55, -1508.15]], "achse": [[4535.76, -1510.34], [4537.26, -1510.19]], "y": [36.39, 37.23]},
		{"poly": [[4537.32, -1510.79], [4538.81, -1510.64], [4538.53, -1507.86], [4537.04, -1508.00]], "achse": [[4537.26, -1510.19], [4538.75, -1510.04]], "y": [37.23, 38.07]},
		{"poly": [[4538.81, -1510.64], [4540.30, -1510.49], [4540.02, -1507.71], [4538.53, -1507.86]], "achse": [[4538.75, -1510.04], [4540.24, -1509.90]], "y": [38.07, 38.18]},
		{"poly": [[4540.30, -1510.49], [4541.79, -1510.34], [4541.52, -1507.56], [4540.02, -1507.71]], "achse": [[4540.24, -1509.90], [4541.73, -1509.75]], "y": [38.18, 38.45]},
		{"poly": [[4541.79, -1510.34], [4543.29, -1510.19], [4543.01, -1507.41], [4541.52, -1507.56]], "achse": [[4541.73, -1509.75], [4543.23, -1509.60]], "y": [38.45, 39.02]},
		{"poly": [[4543.29, -1510.19], [4544.78, -1510.05], [4544.50, -1507.26], [4543.01, -1507.41]], "achse": [[4543.23, -1509.60], [4544.72, -1509.45]], "y": [39.02, 39.59]},
		{"poly": [[4544.78, -1510.05], [4546.27, -1509.90], [4545.99, -1507.11], [4544.50, -1507.26]], "achse": [[4544.72, -1509.45], [4546.21, -1509.30]], "y": [39.59, 40.16]},
		{"poly": [[4546.27, -1509.90], [4547.76, -1509.75], [4547.49, -1506.96], [4545.99, -1507.11]], "achse": [[4546.21, -1509.30], [4547.70, -1509.15]], "y": [40.16, 40.58]},
		# Römisches Bad: obere Ebene, Umgang und Becken, Treppen und Tempel
		{"poly": [[4458.00, -1464.24], [4548.35, -1455.22], [4548.04, -1452.14], [4457.69, -1461.15]], "achse": [[4458.00, -1464.24], [4548.35, -1455.22]], "y": [24.20, 24.20]},
		{"poly": [[4445.63, -1457.13], [4559.07, -1445.81], [4557.86, -1433.67], [4444.42, -1444.99]], "achse": [[4445.63, -1457.13], [4559.07, -1445.81]], "y": [16.57, 16.57]},
		{"poly": [[4487.39, -1454.57], [4487.97, -1457.49], [4489.11, -1460.25], [4490.77, -1462.72], [4492.88, -1464.82], [4495.36, -1466.48], [4498.12, -1467.61], [4501.04, -1468.19], [4504.02, -1468.19], [4506.94, -1467.60], [4509.69, -1466.46], [4512.17, -1464.80], [4514.27, -1462.69], [4515.93, -1460.21], [4517.06, -1457.46], [4517.64, -1454.53], [4517.64, -1451.55]], "achse": [[4487.39, -1454.57], [4487.97, -1457.49]], "y": [24.20, 24.20]},
		{"poly": [[4457.49, -1461.17], [4548.24, -1452.12], [4547.72, -1446.89], [4456.97, -1455.95]], "achse": [[4457.49, -1461.17], [4548.24, -1452.12]], "y": [16.35, 16.35]},
		{"poly": [[4442.72, -1463.15], [4457.64, -1461.66], [4457.07, -1455.94], [4442.15, -1457.43]], "achse": [[4442.72, -1463.15], [4457.64, -1461.66]], "y": [16.45, 16.45]},
		{"poly": [[4453.74, -1457.83], [4457.13, -1457.49], [4456.97, -1455.95], [4453.59, -1456.29]], "achse": [[4453.74, -1457.83], [4457.13, -1457.49]], "y": [16.40, 16.40]},
		{"poly": [[4547.88, -1448.43], [4551.26, -1448.10], [4551.10, -1446.55], [4547.72, -1446.89]], "achse": [[4547.88, -1448.43], [4551.26, -1448.10]], "y": [16.40, 16.40]},
		# Terrassenmauern zur Elbe: Fuß der Bastion, untere Terrassen mit Treppen, Bastion, Bad, Austritt
		{"poly": [[4442.94, -1435.19], [4557.37, -1423.77], [4556.63, -1416.31], [4442.20, -1427.73]], "achse": [[4500.26, -1426.45], [4499.81, -1421.98]], "y": [5.45, 4.70]},
		{"poly": [[4476.76, -1441.76], [4525.52, -1436.90], [4524.24, -1424.06], [4475.48, -1428.93]], "achse": [[4476.76, -1441.76], [4525.52, -1436.90]], "y": [5.45, 5.45]},
		{"poly": [[4444.42, -1444.99], [4480.84, -1441.36], [4480.16, -1434.49], [4443.74, -1438.13]], "achse": [[4444.42, -1444.99], [4480.84, -1441.36]], "y": [10.17, 10.17]},
		{"poly": [[4443.55, -1438.25], [4462.75, -1436.33], [4462.51, -1433.94], [4443.31, -1435.86]], "achse": [[4443.55, -1438.25], [4462.75, -1436.33]], "y": [10.17, 10.17]},
		{"poly": [[4462.74, -1436.23], [4477.57, -1434.75], [4477.34, -1432.46], [4462.51, -1433.94]], "achse": [[4485.91, -1526.37], [4472.77, -1527.68]], "y": [5.05, 9.75]},
		{"poly": [[4481.37, -1432.06], [4443.16, -1435.87], [4442.35, -1427.71], [4480.56, -1423.90]], "achse": [[4500.26, -1426.45], [4499.81, -1421.98]], "y": [5.45, 4.70]},
		{"poly": [[4521.44, -1437.30], [4557.86, -1433.67], [4557.17, -1426.80], [4520.75, -1430.44]], "achse": [[4521.44, -1437.30], [4557.86, -1433.67]], "y": [10.17, 10.17]},
		{"poly": [[4538.18, -1428.80], [4557.38, -1426.88], [4557.14, -1424.49], [4537.94, -1426.41]], "achse": [[4538.18, -1428.80], [4557.38, -1426.88]], "y": [10.17, 10.17]},
		{"poly": [[4523.34, -1430.18], [4538.17, -1428.70], [4537.94, -1426.41], [4523.11, -1427.89]], "achse": [[4533.27, -1521.65], [4546.41, -1520.33]], "y": [5.05, 9.75]},
		{"poly": [[4519.18, -1428.28], [4557.39, -1424.47], [4556.58, -1416.31], [4518.37, -1420.12]], "achse": [[4500.26, -1426.45], [4499.81, -1421.98]], "y": [5.45, 4.70]},
		{"poly": [[4438.03, -1441.41], [4444.10, -1440.80], [4443.50, -1434.73], [4437.43, -1435.34]], "achse": [[4446.90, -1530.27], [4452.28, -1529.73]], "y": [12.60, 10.17]},
		{"poly": [[4558.17, -1436.75], [4573.09, -1435.26], [4571.80, -1422.33], [4556.87, -1423.82]], "achse": [[4567.31, -1518.25], [4581.24, -1516.86]], "y": [10.17, 11.00]},
		{"poly": [[4483.69, -1442.18], [4482.92, -1434.49], [4488.58, -1434.01], [4490.41, -1431.90], [4492.04, -1430.43], [4493.62, -1429.33], [4495.10, -1428.45], [4505.01, -1427.46], [4506.63, -1428.03], [4508.40, -1428.80], [4510.28, -1429.91], [4512.50, -1431.62], [4518.14, -1430.97], [4518.91, -1438.66]], "achse": [[4483.69, -1442.18], [4482.92, -1434.49]], "y": [16.57, 16.57]},
		{"poly": [[4490.54, -1452.95], [4489.30, -1440.51], [4491.96, -1440.62], [4492.50, -1438.58], [4493.46, -1436.72], [4494.82, -1435.11], [4496.49, -1433.83], [4498.40, -1432.95], [4500.46, -1432.51], [4502.56, -1432.54], [4504.61, -1433.02], [4506.50, -1433.94], [4508.15, -1435.25], [4509.46, -1436.89], [4510.39, -1438.78], [4512.98, -1438.15], [4514.22, -1450.59], [4516.34, -1451.68], [4516.35, -1454.41], [4515.82, -1457.08], [4514.78, -1459.60], [4513.27, -1461.87], [4511.34, -1463.80], [4509.08, -1465.31], [4506.56, -1466.36], [4503.89, -1466.89], [4501.17, -1466.90], [4498.49, -1466.37], [4495.97, -1465.33], [4493.71, -1463.82], [4491.78, -1461.89], [4490.26, -1459.63], [4489.21, -1457.11], [4488.68, -1454.44]], "achse": [[4490.54, -1452.95], [4489.30, -1440.51]], "y": [15.35, 15.35]},
		{"poly": [[4485.11, -1412.59], [4511.56, -1406.79], [4511.14, -1402.61], [4484.69, -1408.41]], "achse": [[4485.11, -1412.59], [4511.56, -1406.79]], "y": [-4.12, -4.12]},
		{"poly": [[4488.72, -1414.54], [4508.49, -1410.32], [4508.22, -1407.52], [4488.45, -1411.86]], "achse": [[4488.72, -1414.54], [4508.49, -1410.32]], "y": [1.95, 1.95]},
		# Ende Albrechtsberg
		# Schloss Eckberg: Garten, unterer Weg vor der Stützmauer, Treppenschacht
		{"poly": [[4803.56, -1397.76], [4818.91, -1390.94], [4832.25, -1384.04], [4837.25, -1381.01], [4844.32, -1394.72], [4848.29, -1398.41], [4862.42, -1392.03], [4859.04, -1384.56], [4897.69, -1367.11], [4900.69, -1365.75], [4894.18, -1349.38], [4892.15, -1347.56], [4889.24, -1347.44], [4887.10, -1348.52], [4885.30, -1351.09], [4856.22, -1364.22], [4857.11, -1366.67], [4801.67, -1393.57]], "achse": [[4802.24, -1394.84], [4895.94, -1352.54]], "y": [40.96, 40.96]},
		{"poly": [[4801.46, -1393.11], [4847.93, -1370.63], [4844.91, -1363.95], [4842.52, -1365.47], [4832.20, -1371.77], [4798.70, -1387.01]], "achse": [[4799.77, -1389.38], [4846.98, -1368.06]], "y": [36.86, 36.86]},
		{"poly": [[4847.95, -1370.69], [4848.68, -1370.36], [4847.45, -1367.63], [4855.10, -1364.17], [4885.09, -1350.64], [4886.85, -1347.97], [4889.32, -1346.64], [4890.84, -1346.61], [4891.99, -1346.97], [4893.53, -1344.30], [4892.17, -1341.29], [4852.92, -1359.34], [4844.95, -1364.04]], "achse": [[4854.36, -1362.53], [4887.17, -1347.72]], "y": [36.86, 37.96]},
		{"poly": [[4848.01, -1370.34], [4856.03, -1366.72], [4854.63, -1363.62], [4846.61, -1367.24]], "achse": [[4847.55, -1368.35], [4854.76, -1365.10]], "y": [36.65, 36.65]},
		# Ende Eckberg
		# Garagenzufahrt an der Salzgasse: Die Karte hat den Graben der Rampe im Gelände, das Modell bringt ihn selbst mit
		{"poly": [[974.6, -98.14], [951.14, -124.11], [958.41, -130.68], [981.87, -104.7]], "achse": [[978.02, -101.23], [954.56, -127.2]], "y": [0.92, 0.49]},
	],
	"mauern": [
		# Weinberg am Lingnerschloss: drei Trockenmauern beiderseits der Mitteltreppe
		{"hinten": 2.1, "vorn": 1.9, "linie": [[4680.76, -1426.96], [4730.63, -1402.15]]},
		{"hinten": 2.1, "vorn": 1.9, "linie": [[4733.94, -1400.51], [4784.44, -1375.39]]},
		{"hinten": 2.1, "vorn": 1.9, "linie": [[4673.63, -1412.64], [4723.50, -1387.83]]},
		{"hinten": 2.1, "vorn": 1.9, "linie": [[4726.81, -1386.18], [4779.10, -1360.17]]},
		{"hinten": 2.1, "vorn": 1.9, "linie": [[4667.18, -1397.42], [4716.15, -1373.06]]},
		{"hinten": 2.1, "vorn": 1.9, "linie": [[4719.46, -1371.41], [4762.08, -1350.21]]},
		# Viadukt am Schloss Albrechtsberg: Fuß der Kehre
		{"hinten": 2.5, "vorn": 3.0, "linie": [[4555.15, -1467.91], [4555.75, -1464.93], [4556.90, -1462.31], [4558.66, -1459.82], [4560.87, -1457.79], [4563.44, -1456.33], [4566.25, -1455.34], [4571.09, -1454.46]]},
		{"linie": [[4691.6, -1441.1], [4724.5, -1424.8]]},
		{"linie": [[4756.5, -1408.8], [4788.8, -1392.7]]},
		{"linie": [[530.27, -407.41], [536.31, -416.12], [536.89, -415.72], [539.99, -420.2], [536.54, -422.59], [537.86, -424.23], [522.08, -435.0], [523.45, -436.97], [465.41, -477.6], [462.11, -479.16], [458.02, -480.29], [454.97, -480.46], [452.13, -479.87], [449.84, -479.02], [446.6, -476.28], [443.59, -472.65]]},
		{"linie": [[994.52, -284.61], [994.11, -281.26], [994.94, -280.37], [995.68, -278.83], [995.83, -276.89], [995.21, -275.05], [994.12, -273.74], [993.09, -273.08], [992.68, -269.73]]},
		{"linie": [[1105.3, -138.2], [1052.5, -189.98]]},
		{"hinten": 3.2, "linie": [[1052.5, -189.98], [1068.5, -196.6], [1082.5, -202.3], [1095.7, -253.7], [1106.1, -295.1], [1105.0, -300.0], [1101.4, -303.8], [1098.7, -304.8], [1000.0, -309.6], [960.6, -311.4], [959.5, -312.4], [925.8, -314.7]]},
		{"linie": [[925.0, -313.0], [928.1, -311.5], [922.0, -299.0]]},
		{"linie": [[683.5, -357.0], [663.5, -363.6], [643.6, -371.1], [619.0, -381.8]]},
		{"linie": [[665.3, -348.2], [634.8, -355.9], [632.8, -348.3]]},
		{"linie": [[629.2, -332.0], [629.0, -325.0], [632.8, -324.6]]},
		{"linie": [[641.6, -322.4], [643.2, -325.3], [646.7, -326.2], [679.3, -318.1], [680.7, -316.8], [680.6, -314.0], [688.2, -312.2], [698.9, -310.2]]},
		{"linie": [[922.0, -299.0], [861.0, -307.2], [848.7, -309.6], [840.0, -310.9], [822.0, -314.0], [813.0, -314.9], [791.8, -317.3], [791.2, -318.4], [776.3, -320.5], [775.5, -319.6], [743.8, -324.4], [741.6, -328.6], [740.8, -332.0], [739.7, -335.8], [735.6, -338.3], [731.0, -338.2], [706.6, -344.0], [686.1, -347.3], [685.1, -343.3], [665.3, -348.2]]},
		{"linie": [[761.3, -302.9], [764.0, -303.9], [764.6, -304.4], [779.3, -302.0], [791.3, -300.2]]},
	],
	# Rasterpunkte (Zelle x, Zelle z, Zentimeter), an denen das Gelände sonst durch Stufen und Beläge der Modelle sticht: nur absenken
	"kappen": [[74, -835, -162], [74, -834, -162], [75, -835, -162], [75, -834, -162], [76, -832, -162], [76, -831, -162], [77, -832, -162], [77, -831, -162], [77, -830, -162], [77, -829, -162], [77, -828, -161], [78, -830, -162], [78, -829, -162], [78, -828, -162], [79, -834, -151], [79, -833, -151], [79, -830, -160], [79, -829, -162], [79, -828, -162], [80, -834, -151], [80, -833, -151], [80, -831, -151], [80, -830, -151], [81, -831, -152], [81, -830, -152], [82, -831, -152], [82, -830, -152], [112, -847, -78], [112, -846, -78], [113, -847, -78], [113, -846, -78], [114, -847, -78], [114, -846, -78], [124, -844, -73], [124, -843, -73], [124, -842, -73], [125, -844, -73], [125, -843, -73], [125, -842, -73], [127, -228, -162], [127, -226, -158], [128, -229, -161], [128, -228, -162], [129, -228, -157], [129, -227, -157], [131, -848, -89], [131, -847, -89], [131, -846, -89], [131, -223, -155], [132, -848, -89], [132, -847, -89], [132, -846, -89], [132, -222, -155], [133, -848, -89], [133, -847, -89], [133, -212, -151], [133, -211, -152], [134, -848, -89], [134, -212, -145], [134, -211, -145], [138, -852, -105], [138, -851, -105], [139, -852, -105], [139, -851, -105], [140, -851, -105], [140, -207, -144], [140, -206, -144], [141, -205, -137], [142, -194, -133], [144, -200, -141], [144, -199, -141], [144, -195, -138], [144, -194, -136], [145, -893, -165], [145, -892, -165], [145, -891, -165], [145, -198, -137], [145, -197, -132], [146, -893, -165], [146, -892, -165], [146, -891, -165], [146, -890, -165], [146, -188, -129], [146, -187, -130], [147, -893, -165], [147, -892, -165], [147, -891, -165], [147, -890, -165], [147, -889, -165], [147, -888, -165], [147, -188, -126], [147, -187, -127], [147, -186, -127], [148, -891, -165], [148, -890, -165], [148, -889, -165], [148, -888, -165], [149, -890, -165], [149, -889, -165], [149, -888, -165], [149, -887, -165], [149, -886, -165], [149, -885, -165], [150, -888, -165], [150, -887, -165], [150, -886, -165], [150, -885, -165], [150, -884, -165], [151, -887, -165], [151, -886, -165], [151, -885, -165], [151, -884, -165], [151, -883, -165], [152, -885, -165], [152, -884, -165], [152, -883, -165], [152, -882, -165], [152, -881, -165], [153, -883, -165], [153, -882, -165], [153, -881, -165], [153, -880, -165], [153, -879, -165], [154, -882, -165], [154, -881, -165], [154, -880, -165], [154, -879, -165], [154, -878, -165], [155, -881, -165], [155, -880, -165], [155, -879, -165], [155, -878, -165], [155, -877, -165], [155, -876, -165], [156, -879, -165], [156, -878, -165], [156, -877, -165], [156, -876, -165], [156, -875, -165], [157, -878, -165], [157, -877, -165], [157, -876, -165], [157, -875, -165], [157, -874, -165], [158, -875, -165], [158, -874, -165], [163, -868, -153], [163, -867, -153], [164, -868, -153], [164, -867, -153], [165, -868, -153], [327, -150, -108], [327, -149, -108], [328, -152, -108], [328, -151, -156], [328, -150, -156], [328, -149, -108], [329, -156, -108], [329, -155, -108], [329, -154, -108], [329, -153, -108], [329, -152, -108], [329, -151, -156], [329, -150, -156], [330, -160, -156], [330, -159, -156], [330, -156, -108], [330, -155, -108], [330, -154, -108], [331, -161, -156], [331, -160, -156], [331, -159, -156], [332, -161, -156], [332, -160, -156], [332, -159, -156], [333, -171, -156], [333, -170, -156], [334, -174, -156], [334, -173, -156], [334, -171, -156], [334, -170, -156], [334, -169, -156], [335, -175, -156], [335, -174, -156], [335, -173, -156], [335, -171, -156], [335, -170, -156], [335, -169, -156], [336, -175, -156], [336, -174, -156], [336, -173, -156], [337, -183, -156], [337, -182, -156], [337, -181, -140], [338, -187, -156], [338, -186, -156], [338, -185, -156], [338, -183, -156], [338, -182, -156], [338, -181, -140], [339, -187, -156], [339, -186, -156], [339, -185, -156], [340, -195, -156], [340, -194, -156], [341, -195, -156], [341, -194, -156], [381, -279, -69], [381, -278, -69], [382, -280, -60], [382, -279, -69], [382, -278, -69], [382, -277, -69], [382, -143, -163], [382, -142, -163], [383, -280, -60], [383, -279, -69], [383, -278, -69], [383, -277, -69], [383, -143, -163], [383, -142, -163], [384, -280, -58], [384, -279, -64], [384, -278, -69], [384, -277, -69], [384, -143, -163], [384, -142, -163], [386, -142, -163], [386, -141, -163], [387, -142, -163], [387, -141, -163], [388, -142, -163], [388, -141, -163], [389, -141, -163], [390, -141, -163], [390, -140, -163], [391, -141, -163], [391, -140, -163], [400, -317, -63], [400, -316, -63], [401, -316, -63], [401, -315, -63], [401, -313, -63], [401, -312, -63], [402, -315, -63], [402, -314, -63], [402, -313, -63], [402, -312, -63], [403, -313, -63], [403, -312, -63], [418, -120, -155], [419, -120, -155], [430, -117, -155], [431, -118, -156], [431, -117, -156], [432, -118, -156], [432, -117, -156], [432, -116, -156], [443, -140, -155], [443, -139, -155], [444, -141, -156], [444, -140, -156], [444, -139, -156], [445, -146, -156], [445, -145, -156], [445, -144, -156], [445, -141, -156], [445, -140, -156], [445, -139, -156], [446, -146, -156], [446, -145, -156], [446, -144, -156], [448, -153, -108], [448, -152, -108], [451, -473, -19], [452, -473, -19], [453, -472, -19], [454, -472, -19], [455, -471, -15], [456, -471, -19], [456, -470, -19], [457, -470, -19], [458, -470, -15], [459, -469, -15], [459, -468, -10], [460, -469, -15], [460, -468, -15], [461, -468, -15], [462, -467, -15], [463, -467, -15], [465, -465, -15], [466, -465, -15], [466, -464, -15], [467, -464, -15], [470, -462, -15], [470, -461, -15], [471, -461, -15], [472, -460, -15], [473, -460, -15], [473, -459, -15], [474, -463, -59], [474, -459, -15], [476, -458, -15], [477, -457, -15], [478, -456, -15], [478, -455, -15], [479, -456, -15], [479, -455, -15], [480, -455, -15], [529, -408, -48], [529, -407, -48], [529, -406, -48], [530, -407, -48], [530, -406, -48], [531, -407, -48], [531, -406, -48], [531, -405, -48], [532, -406, -48], [532, -405, -48], [533, -405, -48], [533, -404, -48], [534, -405, -48], [534, -404, -48], [534, -403, -48], [535, -404, -48], [535, -403, -48], [535, -402, -48], [536, -404, -48], [536, -403, -48], [536, -402, -48], [536, -401, -48], [536, -244, -60], [536, -243, -60], [536, -242, -60], [537, -403, -48], [537, -402, -48], [537, -401, -48], [537, -245, -60], [537, -244, -60], [537, -243, -60], [537, -242, -60], [538, -403, -64], [538, -402, -64], [538, -401, -48], [538, -400, -48], [538, -245, -60], [538, -244, -60], [538, -243, -60], [539, -402, -64], [539, -401, -48], [539, -400, -48], [539, -399, -48], [539, -251, -48], [540, -401, -49], [540, -400, -48], [540, -399, -48], [540, -252, -48], [540, -251, -48], [541, -401, -64], [541, -400, -64], [541, -399, -48], [541, -398, -48], [541, -252, -48], [542, -400, -64], [542, -399, -48], [542, -398, -48], [542, -397, -48], [543, -399, -64], [543, -398, -49], [543, -397, -48], [543, -396, -48], [544, -399, -64], [544, -398, -64], [544, -397, -48], [544, -396, -48], [545, -398, -64], [545, -397, -48], [545, -396, -48], [546, -397, -79], [546, -396, -48], [547, -399, -155], [547, -398, -124], [547, -397, -79], [548, -401, -246], [548, -400, -200], [548, -399, -124], [548, -398, -124], [549, -402, -292], [550, -404, -368], [551, -405, -413], [552, -230, -69], [552, -229, -69], [553, -230, -69], [553, -229, -69], [566, -224, -78], [566, -223, -78], [567, -224, -78], [567, -223, -78], [567, -222, -78], [568, -224, -77], [568, -223, -78], [568, -222, -78], [569, -223, -78], [569, -222, -78], [575, -244, -53], [575, -131, -44], [575, -130, -44], [575, -129, -44], [576, -245, -53], [576, -244, -53], [576, -134, -44], [576, -133, -44], [576, -131, -44], [576, -130, -44], [576, -129, -44], [577, -245, -53], [577, -244, -53], [577, -243, -53], [577, -134, -44], [577, -133, -44], [577, -131, -44], [577, -130, -44], [580, -138, -44], [580, -137, -44], [581, -138, -44], [581, -137, -44], [582, -138, -44], [582, -137, -44], [583, -138, -44], [583, -137, -44], [584, -138, -44], [584, -137, -44], [585, -247, -20], [585, -138, -44], [585, -137, -44], [586, -247, -20], [586, -246, -20], [587, -251, -20], [587, -250, -20], [588, -250, -20], [589, -250, -20], [590, -234, -18], [590, -233, -18], [591, -234, -20], [591, -233, -20], [591, -232, -18], [592, -234, -20], [592, -233, -20], [592, -232, -19], [592, -231, -16], [593, -234, -20], [593, -233, -20], [593, -232, -20], [593, -231, -17], [593, -230, -11], [594, -234, -20], [594, -233, -20], [594, -232, -20], [594, -231, -19], [594, -230, -16], [595, -233, -20], [595, -232, -20], [595, -231, -20], [595, -230, -17], [596, -233, -20], [596, -232, -20], [596, -231, -20], [596, -230, -19], [596, -229, -9], [597, -232, -20], [597, -231, -20], [597, -230, -19], [598, -232, -20], [598, -231, -20], [600, -168, 3], [600, -167, 3], [600, -166, 3], [600, -165, 3], [601, -168, 3], [601, -167, 3], [601, -166, 3], [601, -165, 3], [603, -135, -8], [603, -134, -8], [604, -141, -3], [604, -140, -3], [604, -135, -8], [604, -134, -8], [605, -141, -3], [605, -140, -3], [605, -135, -8], [605, -134, -8], [606, -141, -3], [606, -140, -3], [607, -141, -3], [607, -140, -3], [608, -141, 7], [608, -140, 7], [609, -141, 7], [609, -140, 7], [610, -141, 7], [610, -140, 7], [611, -141, 9], [611, -140, 9], [613, -201, 2], [613, -200, 2], [613, -199, 2], [613, -198, 2], [614, -201, 2], [614, -200, 2], [614, -199, 2], [614, -198, 2], [614, -197, 2], [615, -199, 2], [615, -198, 2], [615, -197, 2], [616, -346, -4], [616, -345, -4], [616, -199, 2], [616, -198, 2], [616, -197, 2], [616, -93, 25], [616, -91, 27], [617, -200, 2], [617, -199, 2], [617, -198, 2], [617, -197, 2], [617, -97, 10], [617, -94, 25], [617, -93, 25], [617, -92, 25], [617, -91, 27], [618, -200, 2], [618, -199, 2], [618, -198, 2], [618, -110, 10], [618, -109, 10], [618, -99, 10], [618, -98, 10], [618, -97, 10], [619, -202, 2], [619, -201, 2], [619, -200, 2], [619, -199, 2], [619, -198, 2], [619, -141, 25], [619, -140, 25], [619, -110, 10], [619, -109, 10], [620, -202, 2], [620, -201, 2], [620, -200, 2], [620, -199, 2], [620, -198, 2], [620, -140, 23], [621, -201, 2], [621, -200, 2], [621, -199, 2], [621, -198, -2], [621, -197, -2], [621, -196, -2], [621, -140, 23], [622, -197, -2], [622, -196, -2], [624, -89, 37], [624, -88, 37], [624, -87, 37], [625, -89, 37], [625, -88, 37], [625, -87, 37], [631, -329, 500], [631, -328, 500], [631, -327, 501], [632, -329, 500], [632, -328, 500], [632, -327, 501], [636, -354, 511], [636, -353, 508], [636, -352, 508], [636, -100, 27], [636, -99, 27], [637, -354, 511], [637, -353, 508], [637, -352, 508], [637, -199, 17], [637, -198, 17], [637, -197, 17], [637, -100, 27], [637, -99, 27], [638, -199, 17], [638, -198, 17], [638, -197, 17], [639, -199, 17], [639, -198, 17], [639, -197, 17], [639, -141, 30], [639, -140, 30], [639, -139, 30], [640, -200, 17], [640, -199, 17], [640, -198, 17], [640, -197, 17], [640, -141, 30], [640, -140, 30], [640, -139, 30], [641, -200, 17], [641, -199, 17], [641, -198, 17], [641, -197, 17], [641, -142, 30], [641, -141, 30], [641, -140, 30], [641, -139, 30], [642, -199, 17], [642, -198, 17], [642, -142, 30], [642, -141, 30], [642, -140, 30], [643, -142, 30], [643, -141, 30], [643, -140, 30], [652, -203, 27], [652, -202, 27], [652, -201, 27], [653, -203, 27], [653, -202, 27], [653, -201, 27], [654, -204, 27], [654, -203, 27], [654, -202, 27], [655, -204, 27], [655, -203, 27], [655, -202, 27], [656, -202, 27], [669, -352, -301], [669, -351, -301], [669, -150, 30], [669, -149, 30], [669, -148, 30], [670, -352, -301], [670, -351, -301], [670, -150, 30], [670, -149, 30], [670, -148, 30], [671, -151, 30], [671, -150, 30], [671, -149, 30], [672, -151, 30], [672, -150, 30], [672, -149, 30], [673, -151, 30], [673, -150, 30], [673, -149, 30], [674, -351, -330], [674, -350, -330], [675, -351, -330], [675, -350, -330], [679, -14, 2], [679, -13, 2], [679, -12, 2], [680, -349, -351], [680, -348, -351], [680, -14, 2], [680, -13, 2], [680, -12, 2], [681, -349, -351], [681, -348, -351], [681, -204, -49], [681, -203, -49], [681, -202, -49], [681, -201, -49], [681, -200, -49], [681, -199, -49], [681, -30, 2], [681, -29, 2], [681, -28, 2], [681, -26, 2], [681, -25, 2], [681, -24, 2], [681, -14, 6], [681, -13, 6], [681, -12, 6], [682, -205, -49], [682, -204, -49], [682, -203, -49], [682, -202, -49], [682, -201, -49], [682, -200, -49], [682, -199, -49], [682, -30, 2], [682, -29, 2], [682, -28, 2], [682, -26, 2], [682, -25, 2], [682, -24, 2], [683, -204, -49], [683, -203, -49], [683, -200, -49], [683, -199, -49], [683, -40, 7], [683, -39, 7], [683, -38, 7], [683, -30, 6], [683, -29, 6], [684, -200, -49], [684, -199, -49], [684, -40, 7], [684, -39, 7], [684, -38, 7], [685, -197, -41], [685, -196, -41], [685, -40, 7], [685, -39, 7], [686, -197, -41], [686, -196, -41], [686, -195, -41], [686, -194, -41], [686, -193, -41], [686, -192, -41], [686, -191, -41], [687, -345, 564], [687, -344, 564], [687, -195, -41], [687, -194, -41], [687, -193, -41], [687, -192, -41], [687, -191, -41], [687, -67, 40], [688, -345, 564], [688, -344, 564], [688, -312, -241], [688, -311, -241], [688, -192, -34], [688, -191, -34], [688, -190, -8], [688, -189, -8], [688, -69, 40], [688, -68, 40], [688, -67, 40], [688, -41, 3], [688, -40, 3], [688, -39, 3], [689, -312, -246], [689, -311, -246], [689, -190, -8], [689, -189, -8], [689, -187, -26], [689, -186, -26], [689, -185, -26], [689, -68, 40], [689, -67, 40], [689, -41, 3], [689, -40, 3], [689, -39, 3], [690, -313, -223], [690, -312, -249], [690, -311, -249], [690, -187, -26], [690, -186, -26], [690, -185, -26], [690, -41, 3], [690, -40, 3], [690, -7, 6], [690, -6, 6], [691, -313, -223], [691, -312, -249], [691, -311, -249], [691, -41, 3], [691, -40, 3], [691, -7, -1], [691, -6, -1], [692, -312, -246], [692, -311, -246], [692, -310, -243], [692, -7, -1], [692, -6, -1], [692, -5, -1], [693, -313, -220], [693, -312, -241], [693, -311, -243], [693, -310, -243], [693, -6, -1], [693, -5, -1], [693, -4, -1], [694, -348, -404], [694, -347, -404], [694, -312, -220], [694, -311, -242], [694, -310, -242], [694, -211, -44], [694, -6, 6], [694, -5, -1], [694, -4, -1], [695, -348, -412], [695, -347, -412], [695, -312, -221], [695, -311, -247], [695, -310, -247], [695, -212, -44], [695, -211, -44], [695, -5, -1], [695, -4, -1], [696, -348, -412], [696, -347, -412], [696, -346, -409], [696, -314, 569], [696, -313, 569], [696, -312, -221], [696, -311, -247], [696, -310, -247], [696, -4, 6], [696, -3, -1], [696, -2, -1], [697, -347, -409], [697, -314, 569], [697, -313, 569], [697, -311, -241], [697, -310, -241], [697, -4, 6], [697, -3, -1], [697, -2, -1], [698, -347, -412], [698, -21, 37], [698, -20, 37], [698, -19, 37], [698, -3, -1], [698, -2, -1], [699, -347, -412], [699, -318, 530], [699, -317, 528], [699, -316, 528], [699, -315, 528], [699, -314, 528], [699, -22, 37], [699, -21, 37], [699, -20, 37], [699, -19, 37], [699, -18, 37], [699, -17, 37], [699, -3, -1], [699, -2, -1], [699, -1, -1], [700, -347, -412], [700, -346, -412], [700, -318, 530], [700, -317, 528], [700, -316, 528], [700, -315, 528], [700, -314, 528], [700, -22, 37], [700, -21, 37], [700, -20, 37], [700, -19, 37], [700, -18, 37], [700, -17, 37], [700, -2, -1], [700, -1, -1], [701, -347, -414], [701, -346, -414], [701, -318, 529], [701, -317, 529], [701, -22, 37], [701, -21, 37], [701, -20, 37], [701, -19, 37], [701, -18, 37], [701, -2, -1], [701, -1, -1], [701, 0, -1], [702, -347, -414], [702, -346, -414], [702, -345, -407], [702, -318, 529], [702, -317, 529], [702, -22, 37], [702, -21, 37], [702, -20, 37], [702, -19, 37], [702, -18, 37], [702, -2, -1], [702, -1, -1], [702, 0, -1], [703, -346, -407], [703, -345, -407], [703, -343, 565], [703, -342, 565], [703, -318, 529], [703, -317, 529], [703, -316, 530], [703, -209, -32], [703, -208, -32], [703, -22, 37], [703, -21, 37], [703, -20, 37], [703, -19, 37], [703, -18, 37], [703, -17, 37], [703, -2, 6], [703, -1, 6], [704, -343, 559], [704, -342, 559], [704, -341, 564], [704, -317, 528], [704, -316, 528], [704, -209, -32], [704, -208, -32], [704, -22, 37], [704, -21, 37], [704, -20, 37], [704, -19, 37], [704, -1, -1], [704, 0, -1], [705, -343, 554], [705, -342, 554], [705, -317, 528], [705, -316, 528], [705, -209, -32], [705, -208, -32], [705, -22, 37], [705, -21, 37], [705, -20, 37], [705, -19, 37], [705, -18, 37], [705, -1, -1], [705, 0, -1], [705, 1, -1], [706, -317, 528], [706, -316, 528], [706, -20, 37], [706, -19, 37], [706, -18, 37], [706, -1, 6], [706, 0, -1], [706, 1, -1], [707, 0, -1], [707, 1, -1], [708, -30, 3], [708, -29, 3], [708, -28, 3], [708, 0, -1], [708, 1, -1], [709, -30, 3], [709, -29, 3], [709, -28, 3], [709, -27, 3], [709, 0, -1], [709, 1, -1], [710, -207, -25], [710, -206, -25], [710, -152, -15], [710, -151, -15], [710, -150, -15], [710, -29, 3], [710, -28, 3], [710, -27, 3], [710, 0, -1], [710, 1, -1], [711, -206, -25], [711, -205, -25], [711, -152, -15], [711, -151, -15], [711, -150, -15], [711, 0, -1], [711, 1, -1], [711, 2, -1], [712, -205, -25], [712, -152, -15], [712, -151, -15], [712, -150, -15], [712, 0, 6], [712, 1, -1], [712, 2, -1], [713, -152, -15], [713, -151, -15], [713, -150, -15], [713, 0, 6], [713, 1, -1], [713, 2, -1], [714, -205, -22], [714, -151, -15], [714, -150, -15], [714, -18, -1], [714, -17, -1], [714, -16, -1], [714, -15, 6], [714, -4, -1], [714, -3, -1], [714, -2, -1], [714, -1, -1], [714, 0, 6], [714, 1, -1], [714, 2, -1], [715, -206, -22], [715, -205, -22], [715, -151, -15], [715, -150, -15], [715, -149, -15], [715, -18, -1], [715, -17, -1], [715, -16, -1], [715, -15, -1], [715, -14, -1], [715, -13, -1], [715, -12, -1], [715, -8, 6], [715, -7, -1], [715, -6, -1], [715, -5, -1], [715, -4, -1], [715, -3, -1], [715, -2, -1], [715, -1, -1], [715, 0, -1], [715, 1, 6], [716, -151, -15], [716, -150, -15], [716, -149, -15], [716, -17, -1], [716, -16, -1], [716, -15, -1], [716, -14, -1], [716, -13, -1], [716, -12, -1], [716, -10, -1], [716, -9, -1], [716, -8, -1], [716, -7, -1], [716, -6, -1], [716, -5, -1], [716, -4, -1], [716, -3, -1], [716, -2, -1], [716, -1, -1], [716, 0, -1], [717, -14, -1], [717, -13, -1], [717, -12, -1], [717, -10, -1], [717, -9, -1], [717, -8, -1], [717, -7, -1], [725, -149, 7], [725, -148, 7], [726, -202, -43], [726, -201, -43], [726, -200, -43], [726, -199, -43], [726, -149, 7], [726, -148, 7], [727, -202, -43], [727, -201, -43], [727, -200, -43], [727, -199, -43], [727, -149, 7], [727, -148, 7], [728, -202, -43], [728, -201, -43], [728, -200, -43], [728, -199, -43], [728, -198, -43], [728, -149, 7], [728, -148, 7], [729, -202, -15], [729, -201, -43], [729, -200, -43], [729, -199, -43], [729, -198, -43], [730, -201, -43], [730, -200, -43], [730, -199, -43], [730, -198, -43], [731, -201, -43], [731, -200, -43], [731, -199, -43], [731, -198, -43], [731, -197, -15], [732, -201, -43], [732, -200, -43], [732, -199, -43], [732, -198, -43], [732, -197, -15], [733, -200, -15], [733, -199, -15], [738, -148, 19], [738, -147, 19], [738, -146, 19], [739, -148, 19], [739, -147, 19], [739, -146, 19], [740, -148, 19], [740, -147, 19], [740, -146, 19], [744, -196, 5], [744, -195, 5], [744, 309, 87], [744, 310, 87], [745, -196, 5], [745, -195, 5], [745, 308, 87], [745, 309, 87], [745, 310, 87], [746, -196, 5], [746, -195, 5], [746, 305, 87], [746, 306, 87], [746, 307, 87], [746, 308, 87], [746, 309, 87], [746, 310, 94], [747, -196, 5], [747, -195, 5], [747, 304, 87], [747, 305, 87], [747, 306, 87], [747, 307, 87], [748, 304, 87], [748, 305, 87], [748, 306, 87], [748, 307, 87], [749, -159, 28], [749, -158, 28], [749, -157, 28], [749, -21, 19], [749, -20, 19], [749, 305, 87], [749, 306, 87], [750, -162, 28], [750, -161, 28], [750, -160, 28], [750, -159, 28], [750, -158, 28], [750, -157, 28], [750, -21, 19], [750, -20, 19], [750, -19, 19], [751, -165, 28], [751, -164, 28], [751, -163, 28], [751, -162, 28], [751, -161, 28], [751, -160, 28], [751, -21, 19], [751, -20, 19], [751, -19, 19], [752, -167, 28], [752, -166, 28], [752, -165, 28], [752, -164, 28], [752, -163, 28], [752, -20, 19], [752, -19, 19], [753, -174, 26], [753, -173, 26], [753, -170, 28], [753, -169, 28], [753, -168, 28], [753, -167, 28], [753, -166, 28], [753, -27, 19], [753, -26, 19], [753, -25, 19], [754, -175, 26], [754, -174, 26], [754, -173, 26], [754, -172, 26], [754, -170, 28], [754, -169, 28], [754, -168, 28], [754, -27, 19], [754, -26, 19], [754, -25, 19], [755, -178, 26], [755, -177, 26], [755, -176, 26], [755, -175, 26], [755, -174, 26], [755, -173, 26], [755, -172, 26], [755, -28, 19], [755, -27, 19], [755, -26, 19], [755, -25, 19], [756, -192, 18], [756, -178, 26], [756, -177, 26], [756, -176, 26], [756, -175, 26], [756, -174, 26], [756, -173, 26], [756, -172, 58], [756, -28, 19], [756, -27, 19], [756, -26, 19], [757, -192, 18], [757, -177, 26], [757, -176, 26], [758, -192, 18], [758, -191, 18], [758, -7, 19], [758, -6, 19], [758, -5, 19], [758, 274, 106], [758, 275, 106], [758, 276, 106], [759, -184, 43], [759, -183, 43], [759, -7, 19], [759, -6, 19], [759, -5, 19], [759, 272, 106], [759, 273, 102], [759, 274, 102], [759, 275, 106], [759, 276, 106], [760, -185, 43], [760, -184, 43], [760, -183, 43], [760, -31, 22], [760, -30, 22], [760, 272, 106], [760, 273, 102], [760, 274, 102], [760, 327, 188], [760, 328, 188], [761, -293, -263], [761, -32, 17], [761, -31, 17], [761, -30, 22], [761, 272, 106], [761, 273, 102], [761, 274, 102], [761, 328, 188], [762, -295, -263], [762, -294, -263], [762, -293, -263], [762, -33, 17], [762, -32, 17], [762, -31, 17], [762, 1, 19], [762, 2, 19], [762, 3, 19], [762, 272, 106], [762, 273, 102], [762, 274, 102], [762, 328, 188], [763, -295, -263], [763, -294, -263], [763, -33, 17], [763, -32, 17], [763, -31, 22], [763, 1, 19], [763, 3, 19], [763, 4, 19], [763, 273, 106], [763, 274, 102], [763, 275, 102], [763, 329, 188], [764, -297, -263], [764, -296, -263], [764, -295, -263], [764, -34, 17], [764, -33, 17], [764, -32, 17], [764, 274, 102], [764, 275, 102], [764, 329, 188], [764, 330, 188], [765, -297, -263], [765, -296, -263], [765, -295, -263], [765, -34, 17], [765, -33, 17], [765, 274, 102], [765, 275, 102], [765, 330, 188], [766, -34, 17], [766, -33, 17], [768, -36, 19], [768, -35, 19], [768, -34, 19], [769, -36, 19], [769, -35, 19], [769, -34, 19], [770, -36, 19], [770, -35, 19], [772, -78, 14], [772, -77, 14], [772, -76, 14], [773, -78, 14], [773, -77, 14], [773, -76, 14], [773, -75, 14], [774, -77, 14], [774, -76, 14], [774, -75, 14], [775, -304, -263], [775, -303, -259], [775, -302, -253], [775, -300, -267], [775, -299, -267], [775, -76, 14], [775, -75, 14], [776, -304, -263], [776, -303, -259], [776, -302, -253], [776, -300, -267], [776, -299, -267], [776, -88, 22], [776, -87, 22], [776, -86, 22], [777, -304, -264], [777, -303, -263], [777, -302, -259], [777, -301, -259], [777, -300, -265], [777, -299, -265], [777, -88, 22], [777, -87, 22], [777, -86, 22], [778, -322, -465], [778, -321, -465], [778, -304, -268], [778, -303, -268], [778, -302, -266], [778, -301, -259], [778, -300, -265], [778, -299, -265], [778, -298, -265], [778, -88, 22], [778, -87, 22], [778, -42, 14], [778, -41, 13], [778, -40, 13], [779, -322, -474], [779, -321, -474], [779, -303, -268], [779, -302, -266], [779, -301, -258], [779, -300, -258], [779, -299, -268], [779, -298, -268], [779, -42, 13], [779, -41, 13], [779, -40, 13], [780, -322, -474], [780, -321, -474], [780, -303, -268], [780, -302, -266], [780, -301, -258], [780, -300, -258], [780, -299, -268], [780, -298, -268], [780, -43, 13], [780, -42, 13], [780, -41, 13], [781, -322, -466], [781, -321, -466], [781, -303, -269], [781, -302, -268], [781, -301, -260], [781, -300, -252], [781, -299, -268], [781, -298, -268], [781, -43, 13], [781, -42, 13], [782, -322, -474], [782, -321, -474], [782, -320, -453], [782, -303, -272], [782, -302, -271], [782, -301, -263], [782, -300, -255], [782, -299, -268], [782, -298, -268], [782, -44, 13], [782, -43, 13], [782, -42, 13], [783, -322, -474], [783, -321, -474], [783, -320, -469], [783, -303, -272], [783, -302, -272], [783, -301, -263], [783, -300, -255], [783, -299, -264], [783, -298, -264], [783, -45, 14], [783, -44, 13], [783, -43, 13], [784, -321, -473], [784, -320, -473], [784, -303, -272], [784, -302, -272], [784, -301, -263], [784, -300, -255], [784, -299, -260], [784, -298, -260], [784, -46, 14], [784, -45, 14], [784, -44, 14], [784, -43, 14], [785, -321, -473], [785, -320, -473], [785, -303, -264], [785, -302, -263], [785, -301, -256], [785, -299, -265], [785, -298, -265], [785, -46, 13], [785, -45, 13], [786, -321, -470], [786, -320, -470], [786, -302, -262], [786, -301, -256], [786, -299, -265], [786, -298, -265], [786, -47, 13], [786, -46, 13], [786, -45, 13], [787, -321, -474], [787, -320, -474], [787, -47, 13], [787, -46, 13], [788, -321, -474], [788, -320, -474], [788, -47, 13], [788, -46, 13], [789, -321, -459], [789, -320, -459], [792, -4, 7], [793, -4, 7], [793, -3, 7], [794, -4, 7], [794, -3, 7], [795, -57, -12], [795, -56, -12], [795, -55, -12], [796, -57, -12], [796, -56, -12], [796, -55, -12], [797, -56, -12], [797, -55, -12], [798, 2, 7], [798, 3, 7], [798, 4, 7], [799, 2, 7], [799, 3, 7], [799, 4, 7], [800, -30, -33], [800, -29, -33], [800, -28, -33], [800, -27, -33], [800, 3, 7], [800, 4, 7], [801, -31, -33], [801, -30, -33], [801, -29, -33], [801, -28, -33], [801, -27, -33], [801, -26, -33], [802, -32, -33], [802, -31, -33], [802, -30, -33], [802, -29, -33], [802, -28, -33], [802, -27, -33], [802, -26, -33], [802, -3, 7], [802, -2, 7], [802, -1, 7], [803, -33, -33], [803, -32, -33], [803, -31, -33], [803, -30, -33], [803, -29, -33], [803, -28, -33], [803, -27, -33], [803, -26, -33], [803, -25, -33], [803, -24, -33], [803, -4, 7], [803, -3, 7], [803, -2, 7], [803, -1, 7], [803, 0, 7], [803, 9, 7], [804, -33, -33], [804, -32, -33], [804, -31, -33], [804, -30, -33], [804, -29, -33], [804, -28, -33], [804, -27, -33], [804, -26, -33], [804, -25, -33], [804, -24, -33], [804, -5, 7], [804, -4, 7], [804, -3, 7], [804, -2, 7], [804, -1, 7], [804, 0, 7], [804, 1, 7], [804, 9, 7], [804, 10, 7], [805, -32, -33], [805, -31, -33], [805, -30, -33], [805, -29, -33], [805, -28, -33], [805, -27, -33], [805, -26, -33], [805, -25, -33], [805, -24, -33], [805, -23, -33], [805, -6, 7], [805, -5, 7], [805, -4, 7], [805, -3, 7], [805, -2, 7], [805, -1, 7], [805, 0, 7], [805, 1, 7], [805, 2, 7], [805, 9, 7], [805, 10, 7], [806, -31, -33], [806, -30, -33], [806, -29, -33], [806, -28, -33], [806, -27, -33], [806, -26, -33], [806, -25, -33], [806, -24, -33], [806, -23, -33], [806, -8, 7], [806, -7, 7], [806, -6, 7], [806, -5, 7], [806, -4, 7], [806, -3, 7], [806, -2, 7], [806, -1, 7], [806, 0, 7], [806, 1, 7], [806, 2, 7], [806, 3, 7], [806, 12, 12], [807, -30, -33], [807, -29, -33], [807, -28, -33], [807, -27, -33], [807, -26, -33], [807, -25, -33], [807, -24, -33], [807, -23, -33], [807, -9, 7], [807, -8, 7], [807, -7, 7], [807, -6, 7], [807, -5, 7], [807, -4, 7], [807, -3, 7], [807, -2, 7], [807, -1, 7], [807, 0, 7], [807, 1, 7], [807, 2, 7], [807, 3, 7], [807, 11, 7], [807, 12, 7], [808, -29, -33], [808, -28, -33], [808, -27, -33], [808, -26, -33], [808, -25, -33], [808, -24, -33], [808, -10, 7], [808, -9, 7], [808, -8, 7], [808, -7, 7], [808, -6, 7], [808, -5, 7], [808, -4, 7], [808, -3, 7], [808, -2, 7], [808, -1, 7], [808, 0, 7], [808, 1, 7], [808, 2, 7], [808, 3, 7], [808, 11, 7], [809, -28, -33], [809, -27, -33], [809, -26, -33], [809, -10, 7], [809, -9, 7], [809, -8, 7], [809, -7, 7], [809, -6, 7], [809, -5, 7], [809, -4, 7], [809, -3, 7], [809, -2, 7], [809, -1, 7], [809, 0, 7], [809, 1, 7], [809, 2, 7], [809, 3, 7], [810, -27, -33], [810, -26, -33], [810, -10, 7], [810, -9, 7], [810, -8, 7], [810, -7, 7], [810, -6, 7], [810, -5, 7], [810, -4, 7], [810, -3, 7], [810, -2, 7], [810, -1, 7], [810, 0, 7], [810, 1, 7], [810, 2, 7], [811, -9, 7], [811, -8, 7], [811, -7, 7], [811, -6, 7], [811, -5, 7], [811, -4, 7], [811, -3, 7], [811, -2, 7], [811, -1, 7], [811, 0, 7], [811, 1, 7], [812, -7, 7], [812, -6, 7], [812, -5, 7], [812, -4, 7], [812, -3, 7], [812, -2, 7], [812, -1, 7], [812, 0, 7], [812, 7, 7], [812, 8, 7], [813, -6, 7], [813, -5, 7], [813, -4, 7], [813, -3, 7], [813, -2, 7], [813, -1, 7], [813, 6, 7], [813, 7, 7], [814, -4, 7], [814, -3, 7], [814, -2, 7], [814, 6, 7], [814, 7, 7], [814, 8, 7], [815, -3, 7], [815, -2, 7], [815, 6, 7], [815, 7, 7], [822, -16, -29], [822, -15, -29], [822, -14, -29], [823, -16, -29], [823, -15, -29], [823, -14, -29], [827, -108, 45], [827, -107, 45], [828, -108, 45], [828, -107, 45], [829, -108, 45], [829, -107, 45], [830, -108, 45], [830, -107, 45], [841, -107, 57], [841, -106, 57], [842, -107, 57], [842, -106, 57], [854, -180, 63], [854, -179, 63], [854, -178, 63], [854, -177, 52], [854, -176, 52], [854, -175, 52], [854, -174, 52], [854, -173, 63], [854, -172, 63], [855, -179, 63], [855, -178, 63], [855, -177, 52], [855, -176, 52], [855, -175, 52], [855, -174, 52], [855, -173, 63], [855, -172, 63], [855, -171, 63], [855, -170, 63], [856, -177, 52], [856, -176, 52], [856, -175, 52], [856, -174, 63], [856, -173, 63], [856, -171, 63], [856, -170, 63], [857, 41, 27], [858, 39, 2], [858, 40, 2], [858, 41, 27], [859, 39, 2], [859, 40, 2], [859, 41, 27], [860, 39, 2], [860, 40, 2], [862, -212, -43], [863, -213, -43], [863, -212, -43], [867, -212, -43], [868, -212, -43], [868, -211, -43], [869, -212, -43], [869, -211, -43], [870, -212, -43], [870, -211, -43], [871, -212, -43], [871, -211, -43], [881, 66, 2], [881, 67, 2], [882, 66, 2], [882, 67, 2], [882, 68, 2], [883, 66, 2], [883, 67, 2], [883, 68, 2], [884, -113, 107], [884, -112, 107], [884, -111, 107], [884, 67, 2], [884, 68, 2], [885, -113, 107], [885, -112, 107], [885, -111, 107], [886, -112, 107], [886, -111, 107], [887, -155, 4], [887, -154, 4], [888, -155, 4], [888, -154, 4], [889, -155, 4], [889, -154, 4], [890, -155, 4], [890, -154, 4], [891, -155, 0], [891, -154, 0], [892, -155, 0], [892, -154, 0], [893, -155, 0], [893, -154, 0], [894, -155, 0], [894, -154, 0], [895, -155, -3], [895, -154, -3], [895, -110, 107], [896, -156, -3], [896, -155, -3], [896, -154, -3], [896, -111, 107], [896, -110, 107], [897, -155, -3], [897, -154, -3], [897, -111, 107], [897, -110, 107], [898, -155, -3], [898, -133, 107], [898, -132, 107], [898, -111, 107], [898, -110, 107], [899, -156, -7], [899, -155, -7], [899, -136, 107], [899, -134, 107], [899, -133, 107], [899, -132, 107], [899, -111, 107], [899, -110, 107], [900, -156, -7], [900, -155, -7], [900, -136, 107], [900, -135, 107], [900, -134, 107], [900, -133, 107], [900, -132, 107], [900, -130, 107], [900, -129, 107], [900, -128, 107], [901, -156, -7], [901, -155, -7], [901, -137, 107], [901, -136, 107], [901, -134, 107], [901, -133, 107], [901, -132, 107], [901, -131, 107], [901, -130, 107], [901, -129, 107], [901, -128, 107], [902, -210, -32], [902, -209, -32], [902, -156, -12], [902, -155, -12], [902, -154, -12], [902, -137, 107], [902, -136, 107], [902, -135, 107], [902, -134, 107], [902, -133, 107], [902, -132, 107], [902, -131, 107], [902, -130, 107], [902, -129, 107], [902, -128, 107], [903, -210, -32], [903, -209, -32], [903, -156, -12], [903, -155, -12], [903, -154, -12], [903, -137, 107], [903, -136, 107], [903, -135, 107], [903, -134, 107], [903, -133, 107], [903, -132, 107], [903, -131, 107], [903, -130, 107], [903, -129, 107], [903, -128, 107], [903, -110, 107], [903, -109, 107], [904, -156, -12], [904, -155, -12], [904, -154, -12], [904, -137, 107], [904, -136, 107], [904, -135, 107], [904, -134, 107], [904, -133, 107], [904, -132, 107], [904, -131, 107], [904, -130, 107], [904, -129, 107], [904, -128, 107], [904, -110, 107], [904, -109, 107], [904, -108, 107], [905, -156, -12], [905, -155, -12], [905, -154, -12], [905, -137, 107], [905, -136, 107], [905, -135, 107], [905, -134, 107], [905, -133, 107], [905, -132, 107], [905, -131, 107], [905, -130, 107], [905, -129, 107], [905, -128, 107], [905, -109, 107], [905, -108, 107], [906, -156, -14], [906, -155, -12], [906, -154, -12], [906, -137, 107], [906, -136, 107], [906, -135, 107], [906, -134, 107], [906, -133, 107], [906, -132, 107], [906, -131, 107], [906, -130, 107], [906, -129, 107], [906, -128, 107], [906, -109, 107], [906, -108, 107], [907, -156, -14], [907, -137, 107], [907, -136, 107], [907, -135, 107], [907, -134, 107], [907, -133, 107], [907, -132, 107], [907, -131, 107], [907, -130, 107], [907, -129, 107], [907, -128, 107], [907, -109, 107], [907, -108, 107], [908, -156, -14], [908, -137, 107], [908, -136, 107], [908, -135, 107], [908, -134, 107], [908, -133, 107], [908, -132, 107], [908, -131, 107], [908, -130, 107], [908, -129, 107], [908, -128, 107], [909, -156, -14], [909, -136, 107], [909, -135, 107], [909, -134, 107], [909, -133, 107], [909, -132, 107], [909, -131, 107], [909, -130, 107], [909, -129, 107], [909, -128, 107], [910, -157, -17], [910, -156, -17], [910, -136, 107], [910, -135, 107], [910, -134, 107], [910, -133, 107], [910, -132, 107], [910, -131, 107], [910, -130, 107], [910, -129, 107], [910, -128, 107], [911, -157, -17], [911, -156, -17], [911, -135, 107], [911, -134, 107], [911, -133, 107], [911, -132, 107], [911, -131, 107], [911, -130, 107], [911, -129, 107], [911, -128, 107], [911, -127, 107], [912, -157, -17], [912, -156, -17], [912, -134, 107], [912, -133, 107], [912, -132, 107], [912, -131, 107], [912, -130, 107], [912, -129, 107], [912, -128, 107], [912, -127, 107], [912, -107, 107], [913, -157, -17], [913, -156, -17], [913, -133, 107], [913, -132, 107], [913, -131, 107], [913, -130, 107], [913, -129, 107], [913, -128, 107], [913, -127, 107], [913, -108, 107], [913, -107, 107], [914, -157, -21], [914, -156, -21], [914, -132, 107], [914, -131, 107], [914, -130, 107], [914, -129, 107], [914, -108, 107], [914, -107, 107], [914, -106, 107], [915, -157, -21], [915, -156, -21], [915, -108, 107], [915, -107, 107], [915, -106, 107], [916, -157, -21], [916, -156, -21], [916, -108, 107], [916, -107, 77], [916, -106, 77], [917, -107, 77], [917, -106, 77], [918, -154, -11], [918, -153, -11], [918, -107, 107], [918, -106, 107], [919, -298, 448], [919, -297, 449], [919, -296, 456], [919, -154, -11], [919, -153, -11], [919, -152, -11], [920, -298, 448], [920, -297, 449], [920, -296, 456], [920, -154, -11], [920, -153, -11], [920, -152, -11], [920, -151, -11], [921, -298, 449], [921, -297, 449], [921, -296, 456], [921, -153, -11], [921, -152, -11], [921, -151, -11], [921, -150, -6], [922, -297, 456], [922, -296, 457], [922, -152, -11], [922, -151, -11], [922, -150, -6], [922, -149, -6], [922, -148, -6], [922, -106, 108], [922, -105, 108], [922, 77, 29], [922, 78, 29], [922, 79, 29], [923, -297, 457], [923, -296, 457], [923, -150, -6], [923, -149, -6], [923, -148, -6], [923, -106, 108], [923, -105, 108], [923, -104, 108], [923, 77, 29], [923, 78, 29], [923, 79, 29], [924, -297, 462], [924, -296, 462], [924, -264, 103], [924, -150, -6], [924, -149, -6], [924, -148, -6], [924, -106, 108], [924, -105, 108], [924, -104, 108], [924, 73, 29], [924, 74, 29], [924, 75, 29], [925, -264, 103], [925, -263, 103], [925, -105, 108], [925, -104, 108], [925, 73, 29], [925, 74, 29], [925, 75, 29], [925, 82, 29], [925, 83, 29], [925, 84, 29], [926, -264, 103], [926, -263, 103], [926, -104, 108], [926, 74, 29], [926, 75, 29], [926, 76, 29], [926, 82, 29], [926, 83, 29], [926, 84, 29], [927, 74, 29], [927, 75, 29], [927, 76, 29], [927, 82, 29], [927, 83, 29], [927, 84, 29], [928, -104, 77], [928, -103, 77], [928, 76, 29], [928, 77, 29], [928, 80, 29], [928, 81, 29], [928, 82, 29], [928, 83, 29], [928, 84, 29], [929, -313, 444], [929, -312, 444], [929, -104, 77], [929, -103, 77], [929, 76, 29], [929, 77, 29], [929, 78, 29], [929, 79, 29], [929, 80, 29], [929, 81, 29], [929, 82, 29], [929, 83, 29], [930, -313, 444], [930, -312, 444], [930, -141, 9], [930, -104, 77], [930, -103, 77], [930, 76, 29], [930, 77, 29], [930, 78, 29], [930, 79, 29], [930, 80, 29], [931, -313, 460], [931, -312, 460], [931, -141, 9], [931, 77, 29], [931, 78, 29], [931, 79, 29], [931, 80, 29], [933, -103, 77], [933, -102, 77], [934, -103, 77], [934, -102, 77], [935, -103, 107], [935, -102, 107], [937, -102, 77], [937, -101, 77], [938, -102, 77], [938, -101, 77], [939, -101, 107], [941, -130, 26], [941, -129, 26], [941, -128, 26], [942, -130, 26], [942, -129, 26], [942, -128, 26], [942, -127, 26], [942, -119, 97], [942, -118, 97], [942, -117, 97], [943, -129, 26], [943, -128, 26], [943, -127, 26], [943, -118, 97], [943, -117, 97], [943, -116, 97], [944, -128, 26], [944, -127, 26], [944, -117, 97], [944, -116, 97], [944, -115, 97], [944, -114, 97], [945, -116, 97], [945, -115, 97], [945, -114, 97], [945, -113, 97], [946, -115, 97], [946, -114, 97], [946, -113, 97], [946, -99, 77], [946, -98, 77], [947, -123, 39], [947, -122, 39], [947, -99, 77], [947, -98, 77], [948, -122, 39], [948, -99, 77], [948, -98, 77], [953, -117, 26], [953, -116, 26], [953, -115, 56], [953, -97, 77], [953, -96, 77], [954, -117, 26], [954, -116, 26], [954, -115, 56], [954, -97, 77], [954, -96, 77], [955, -97, 107], [955, -96, 107], [957, -311, 438], [957, -310, 438], [957, -309, 449], [957, -308, 462], [958, -311, 438], [958, -310, 438], [958, -309, 448], [958, -308, 461], [958, -96, 77], [958, -95, 77], [959, -310, 448], [959, -309, 448], [959, -308, 461], [959, -96, 77], [959, -95, 77], [959, -94, 77], [960, -310, 452], [960, -309, 452], [960, -308, 461], [960, -109, 46], [960, -108, 46], [960, -107, 46], [960, -95, 77], [960, -94, 77], [961, -310, 461], [961, -309, 461], [961, -308, 462], [961, -109, 46], [961, -108, 46], [961, -107, 46], [973, -223, 229], [973, -222, 232], [974, -224, 469], [974, -223, 469], [975, -225, 469], [975, -224, 469], [975, -223, 469], [975, -222, 469], [976, -224, 469], [976, -223, 469], [977, -219, 433], [977, -218, 433], [978, -218, 433], [978, -217, 433], [981, -216, 472], [982, -216, 472], [982, -215, 472], [983, -214, 472], [984, -210, 433], [985, -210, 433], [985, -209, 433], [986, -265, 587], [986, -210, 433], [986, -209, 433], [986, -208, 433], [987, -266, 587], [987, -265, 587], [988, -265, 640], [989, -292, 518], [989, -291, 518], [989, -289, 477], [989, -288, 477], [989, -266, 651], [989, -265, 651], [990, -292, 518], [990, -291, 518], [990, -266, 675], [990, -265, 675], [991, -291, 566], [991, -290, 566], [991, -266, 690], [991, -265, 690], [991, -264, 699], [992, -290, 598], [992, -265, 699], [993, -291, 598], [993, -290, 598], [993, -268, 715], [994, -270, 715], [994, -269, 715], [994, -268, 715], [994, -267, 715], [994, -264, 715], [995, -273, 725], [995, -272, 722], [995, -271, 715], [995, -270, 715], [995, -269, 715], [995, -268, 715], [995, -267, 715], [995, -266, 715], [995, -265, 715], [995, -264, 715], [996, -286, 715], [996, -285, 715], [996, -284, 713], [996, -283, 713], [996, -282, 713], [996, -274, 727], [996, -273, 725], [996, -272, 722], [996, -271, 715], [996, -270, 715], [996, -269, 715], [996, -268, 715], [996, -267, 715], [996, -266, 715], [997, -287, 715], [997, -286, 715], [997, -285, 715], [997, -284, 713], [997, -283, 713], [997, -282, 711], [997, -281, 711], [997, -280, 715], [997, -276, 724], [997, -275, 720], [997, -274, 720], [997, -273, 725], [997, -272, 725], [998, -287, 715], [998, -286, 715], [998, -285, 715], [998, -284, 715], [998, -283, 713], [998, -281, 711], [998, -280, 715], [998, -279, 715], [998, -278, 715], [998, -277, 717], [998, -276, 719], [998, -275, 720], [998, -273, 725], [999, -275, 723], [1014, -52, 122], [1014, -51, 122], [1015, -52, 122], [1015, -51, 122], [1017, -51, 122], [1017, -50, 122], [1018, -51, 122], [1018, -50, 122], [1019, -50, 122], [1019, -49, 122], [1020, -50, 122], [1020, -49, 122], [1021, -49, 122], [1021, -48, 122], [1022, -49, 122], [1022, -48, 122], [1022, -47, 122], [1023, -49, 122], [1023, -48, 122], [1023, -47, 122], [1024, -48, 122], [1024, -47, 122], [1025, -121, 94], [1025, -120, 94], [1025, -119, 94], [1025, -47, 122], [1025, -46, 122], [1026, -123, 94], [1026, -122, 94], [1026, -121, 94], [1026, -120, 94], [1026, -119, 94], [1026, -47, 122], [1026, -46, 122], [1027, -123, 94], [1027, -122, 94], [1027, -121, 94], [1027, -120, 94], [1027, -119, 94], [1027, -118, 94], [1027, -47, 122], [1027, -46, 122], [1028, -123, 94], [1028, -122, 94], [1028, -121, 94], [1028, -120, 94], [1028, -119, 94], [1028, -118, 94], [1028, -46, 139], [1029, -122, 94], [1029, -121, 94], [1029, -120, 94], [1029, -119, 94], [1030, -122, 94], [1030, -121, 94], [1030, -45, 122], [1030, -44, 122], [1031, -45, 122], [1031, -44, 122], [1032, -45, 122], [1032, -44, 122], [1032, -43, 122], [1033, -129, 112], [1033, -128, 112], [1033, -44, 122], [1033, -43, 122], [1034, -131, 112], [1034, -130, 112], [1034, -129, 112], [1034, -128, 112], [1035, -301, 702], [1035, -131, 112], [1035, -130, 112], [1036, -301, 701], [1036, -133, 112], [1036, -132, 112], [1036, -131, 112], [1036, -130, 112], [1037, -134, 112], [1037, -133, 112], [1037, -132, 112], [1037, -62, 139], [1037, -61, 139], [1038, -135, 112], [1038, -134, 112], [1038, -133, 112], [1038, -62, 139], [1038, -61, 139], [1039, -137, 112], [1039, -136, 112], [1039, -135, 112], [1039, -134, 112], [1039, -62, 139], [1039, -61, 139], [1039, -60, 139], [1040, -137, 112], [1040, -136, 112], [1040, -135, 112], [1040, -61, 139], [1040, -60, 139], [1041, -61, 139], [1041, -60, 139], [1042, -61, 139], [1042, -60, 139], [1049, -193, 456], [1049, -192, 453], [1049, -191, 453], [1050, -193, 456], [1050, -192, 453], [1050, -191, 453], [1077, 690, 64], [1077, 691, 64], [1078, 690, 64], [1078, 691, 64], [1079, 689, 64], [1079, 690, 64], [1079, 691, 64], [1080, 688, 64], [1080, 689, 64], [1080, 690, 111], [1080, 691, 159], [1080, 692, 159], [1081, -159, 339], [1081, -158, 339], [1081, 689, 111], [1081, 690, 111], [1081, 691, 159], [1081, 692, 159], [1082, -159, 339], [1082, -158, 337], [1082, -157, 337], [1082, 685, 64], [1082, 686, 64], [1082, 688, 111], [1082, 689, 159], [1082, 690, 159], [1082, 691, 159], [1083, -158, 337], [1083, -157, 337], [1083, 683, 64], [1083, 684, 64], [1083, 688, 159], [1083, 689, 159], [1083, 690, 159], [1084, 682, 64], [1084, 684, 111], [1084, 685, 111], [1084, 687, 159], [1084, 688, 159], [1085, 680, 64], [1085, 681, 64], [1085, 682, 111], [1085, 683, 111], [1085, 684, 111], [1085, 685, 159], [1086, 677, 64], [1086, 679, 64], [1086, 680, 64], [1086, 682, 111], [1086, 683, 111], [1086, 684, 159], [1087, 675, 64], [1087, 676, 64], [1087, 677, 64], [1087, 678, 64], [1087, 679, 111], [1087, 682, 159], [1087, 683, 159], [1088, 674, 64], [1088, 675, 64], [1088, 676, 64], [1088, 677, 64], [1088, 678, 111], [1088, 679, 111], [1088, 681, 159], [1088, 684, 211], [1088, 685, 211], [1088, 686, 211], [1089, 672, 64], [1089, 673, 64], [1089, 674, 64], [1089, 675, 64], [1089, 676, 64], [1089, 677, 111], [1089, 678, 111], [1089, 679, 159], [1089, 680, 159], [1089, 684, 211], [1089, 685, 211], [1089, 686, 211], [1090, 671, 64], [1090, 672, 64], [1090, 673, 64], [1090, 674, 64], [1090, 675, 111], [1090, 676, 111], [1090, 677, 111], [1090, 678, 159], [1090, 684, 211], [1090, 685, 211], [1090, 686, 211], [1090, 687, 211], [1091, 669, 64], [1091, 670, 64], [1091, 671, 64], [1091, 672, 64], [1091, 673, 64], [1091, 674, 111], [1091, 675, 111], [1091, 676, 159], [1091, 677, 159], [1091, 683, 211], [1091, 684, 211], [1091, 685, 211], [1091, 686, 211], [1091, 687, 211], [1091, 688, 211], [1092, 668, 64], [1092, 669, 64], [1092, 670, 64], [1092, 671, 64], [1092, 672, 111], [1092, 673, 111], [1092, 674, 159], [1092, 675, 159], [1092, 683, 211], [1092, 684, 211], [1092, 685, 211], [1092, 687, 211], [1092, 688, 211], [1093, 666, 64], [1093, 667, 64], [1093, 668, 64], [1093, 669, 64], [1093, 670, 111], [1093, 671, 111], [1093, 672, 111], [1093, 673, 159], [1093, 674, 159], [1093, 683, 211], [1093, 684, 211], [1093, 688, 211], [1093, 689, 211], [1094, 664, 64], [1094, 665, 64], [1094, 666, 64], [1094, 667, 64], [1094, 668, 111], [1094, 669, 111], [1094, 670, 111], [1094, 671, 159], [1094, 672, 159], [1094, 689, 211], [1094, 690, 211], [1095, -149, 28], [1095, -148, 28], [1095, -147, 28], [1095, 665, 64], [1095, 666, 64], [1095, 667, 111], [1095, 668, 111], [1095, 669, 111], [1095, 670, 159], [1095, 671, 159], [1095, 688, 211], [1095, 689, 211], [1095, 690, 211], [1095, 691, 211], [1096, -149, 28], [1096, -148, 28], [1096, -147, 28], [1096, -146, 28], [1096, 661, 32], [1096, 664, 64], [1096, 665, 64], [1096, 666, 111], [1096, 667, 111], [1096, 668, 159], [1096, 669, 159], [1096, 670, 159], [1096, 674, 211], [1096, 675, 211], [1096, 676, 211], [1096, 677, 211], [1096, 687, 211], [1096, 688, 211], [1096, 689, 211], [1096, 690, 211], [1096, 691, 211], [1097, -148, 30], [1097, -147, 28], [1097, -146, 28], [1097, -145, 28], [1097, 660, 31], [1097, 661, 32], [1097, 665, 111], [1097, 666, 111], [1097, 667, 159], [1097, 668, 159], [1097, 673, 211], [1097, 674, 211], [1097, 675, 211], [1097, 676, 211], [1097, 677, 211], [1097, 686, 211], [1097, 687, 211], [1097, 688, 211], [1097, 689, 211], [1097, 690, 211], [1097, 691, 211], [1097, 692, 211], [1098, -147, 30], [1098, -146, 28], [1098, -145, 28], [1098, -144, 29], [1098, 661, 61], [1098, 662, 91], [1098, 673, 211], [1098, 674, 211], [1098, 675, 211], [1098, 676, 211], [1098, 685, 211], [1098, 686, 211], [1098, 687, 211], [1098, 688, 211], [1098, 689, 211], [1098, 690, 211], [1098, 691, 211], [1098, 692, 211], [1099, -145, 29], [1099, -144, 29], [1099, 661, 121], [1099, 662, 121], [1099, 670, 211], [1099, 671, 211], [1099, 672, 211], [1099, 674, 211], [1099, 675, 211], [1099, 684, 211], [1099, 685, 211], [1099, 686, 211], [1099, 687, 211], [1099, 692, 211], [1099, 693, 211], [1100, 661, 166], [1100, 662, 166], [1100, 663, 181], [1100, 669, 211], [1100, 670, 211], [1100, 671, 211], [1100, 672, 211], [1100, 684, 211], [1100, 685, 211], [1100, 693, 211], [1100, 694, 211], [1101, 662, 211], [1101, 663, 211], [1101, 664, 211], [1101, 665, 211], [1101, 669, 211], [1101, 670, 211], [1101, 671, 211], [1101, 692, 211], [1101, 693, 211], [1101, 694, 211], [1102, 662, 211], [1102, 663, 211], [1102, 664, 211], [1102, 665, 211], [1102, 666, 211], [1102, 679, 211], [1102, 680, 211], [1102, 691, 211], [1102, 692, 211], [1102, 693, 211], [1102, 694, 211], [1102, 695, 211], [1103, 663, 211], [1103, 664, 211], [1103, 665, 211], [1103, 666, 211], [1103, 676, 211], [1103, 677, 211], [1103, 678, 211], [1103, 679, 211], [1103, 680, 211], [1103, 690, 211], [1103, 691, 211], [1103, 692, 211], [1103, 693, 211], [1103, 694, 211], [1103, 695, 211], [1104, 664, 211], [1104, 665, 211], [1104, 666, 211], [1104, 675, 211], [1104, 676, 211], [1104, 677, 211], [1104, 678, 211], [1104, 679, 211], [1104, 680, 211], [1104, 688, 211], [1104, 689, 211], [1104, 690, 211], [1104, 691, 211], [1104, 692, 211], [1104, 693, 211], [1104, 694, 211], [1104, 695, 211], [1104, 696, 211], [1105, 665, 211], [1105, 666, 211], [1105, 667, 211], [1105, 673, 211], [1105, 674, 211], [1105, 675, 211], [1105, 676, 211], [1105, 677, 211], [1105, 678, 211], [1105, 687, 211], [1105, 688, 211], [1105, 689, 211], [1105, 690, 211], [1105, 691, 211], [1105, 692, 211], [1105, 694, 211], [1105, 696, 211], [1105, 697, 211], [1106, 665, 211], [1106, 666, 211], [1106, 671, 211], [1106, 672, 211], [1106, 673, 211], [1106, 674, 211], [1106, 675, 211], [1106, 685, 211], [1106, 686, 211], [1106, 687, 211], [1106, 688, 211], [1106, 689, 211], [1106, 690, 211], [1106, 691, 211], [1106, 697, 211], [1106, 702, 222], [1107, 666, 211], [1107, 667, 211], [1107, 670, 211], [1107, 671, 211], [1107, 672, 211], [1107, 673, 211], [1107, 674, 211], [1107, 675, 211], [1107, 684, 211], [1107, 685, 211], [1107, 686, 211], [1107, 687, 211], [1107, 688, 211], [1107, 689, 211], [1107, 690, 211], [1107, 696, 211], [1107, 697, 211], [1107, 698, 211], [1107, 702, 222], [1108, 661, 222], [1108, 667, 211], [1108, 668, 211], [1108, 669, 211], [1108, 670, 211], [1108, 671, 211], [1108, 672, 211], [1108, 673, 211], [1108, 674, 211], [1108, 682, 211], [1108, 683, 211], [1108, 684, 211], [1108, 685, 211], [1108, 686, 211], [1108, 687, 211], [1108, 688, 211], [1108, 695, 211], [1108, 696, 211], [1108, 697, 211], [1108, 698, 211], [1108, 699, 211], [1109, 656, 222], [1109, 657, 222], [1109, 658, 222], [1109, 660, 222], [1109, 667, 211], [1109, 668, 211], [1109, 669, 211], [1109, 670, 211], [1109, 671, 211], [1109, 672, 211], [1109, 673, 211], [1109, 681, 211], [1109, 682, 211], [1109, 683, 211], [1109, 684, 211], [1109, 685, 211], [1109, 686, 211], [1109, 693, 211], [1109, 694, 211], [1109, 695, 211], [1109, 696, 211], [1109, 697, 211], [1109, 698, 211], [1109, 699, 211], [1109, 700, 211], [1110, 656, 222], [1110, 657, 222], [1110, 658, 222], [1110, 659, 222], [1110, 660, 222], [1110, 668, 211], [1110, 669, 211], [1110, 670, 211], [1110, 678, 211], [1110, 679, 211], [1110, 680, 211], [1110, 681, 211], [1110, 682, 211], [1110, 683, 211], [1110, 684, 211], [1110, 685, 211], [1110, 691, 211], [1110, 692, 211], [1110, 693, 211], [1110, 694, 211], [1110, 695, 211], [1110, 696, 211], [1110, 697, 211], [1110, 698, 211], [1110, 699, 211], [1110, 700, 211], [1111, 657, 222], [1111, 658, 222], [1111, 669, 211], [1111, 670, 211], [1111, 678, 211], [1111, 679, 211], [1111, 680, 211], [1111, 681, 211], [1111, 682, 211], [1111, 683, 211], [1111, 689, 211], [1111, 690, 211], [1111, 691, 211], [1111, 692, 211], [1111, 693, 211], [1111, 694, 211], [1111, 695, 211], [1111, 696, 211], [1111, 697, 211], [1111, 698, 211], [1111, 699, 211], [1112, 669, 211], [1112, 670, 211], [1112, 671, 211], [1112, 676, 211], [1112, 677, 211], [1112, 678, 211], [1112, 679, 211], [1112, 680, 211], [1112, 681, 211], [1112, 682, 211], [1112, 688, 211], [1112, 689, 211], [1112, 690, 211], [1112, 691, 211], [1112, 692, 211], [1112, 693, 211], [1112, 694, 211], [1112, 695, 211], [1112, 696, 211], [1112, 697, 211], [1112, 698, 211], [1113, 670, 211], [1113, 671, 211], [1113, 672, 211], [1113, 674, 211], [1113, 675, 211], [1113, 676, 211], [1113, 677, 211], [1113, 678, 211], [1113, 679, 211], [1113, 680, 211], [1113, 686, 211], [1113, 687, 211], [1113, 688, 211], [1113, 689, 211], [1113, 690, 211], [1113, 691, 211], [1113, 692, 211], [1113, 693, 211], [1113, 694, 211], [1113, 695, 211], [1113, 696, 211], [1114, 671, 211], [1114, 672, 211], [1114, 673, 211], [1114, 674, 211], [1114, 675, 211], [1114, 676, 211], [1114, 677, 211], [1114, 678, 211], [1114, 686, 211], [1114, 687, 211], [1114, 688, 211], [1114, 689, 211], [1114, 690, 211], [1114, 691, 211], [1114, 692, 211], [1114, 693, 211], [1114, 694, 211], [1114, 695, 211], [1115, 671, 211], [1115, 672, 211], [1115, 673, 211], [1115, 674, 211], [1115, 675, 211], [1115, 676, 211], [1115, 677, 211], [1115, 684, 211], [1115, 685, 211], [1115, 686, 211], [1115, 687, 211], [1115, 688, 211], [1115, 689, 211], [1115, 690, 211], [1115, 691, 211], [1115, 692, 211], [1115, 693, 211], [1116, 662, 222], [1116, 663, 222], [1116, 672, 211], [1116, 673, 211], [1116, 674, 211], [1116, 675, 211], [1116, 676, 211], [1116, 682, 211], [1116, 683, 211], [1116, 684, 211], [1116, 685, 211], [1116, 686, 211], [1116, 687, 211], [1116, 688, 211], [1116, 689, 211], [1116, 690, 211], [1116, 691, 211], [1117, 662, 222], [1117, 663, 222], [1117, 664, 222], [1117, 672, 211], [1117, 673, 211], [1117, 674, 211], [1117, 675, 211], [1117, 681, 211], [1117, 682, 211], [1117, 683, 211], [1117, 684, 211], [1117, 685, 211], [1117, 686, 211], [1117, 687, 211], [1117, 688, 211], [1117, 689, 211], [1117, 690, 211], [1118, 662, 222], [1118, 663, 222], [1118, 664, 222], [1118, 673, 211], [1118, 674, 211], [1118, 679, 211], [1118, 680, 211], [1118, 681, 211], [1118, 682, 211], [1118, 683, 211], [1118, 684, 211], [1118, 685, 211], [1118, 686, 211], [1118, 687, 211], [1118, 688, 211], [1118, 689, 211], [1119, 673, 211], [1119, 674, 211], [1119, 676, 211], [1119, 679, 211], [1119, 680, 211], [1119, 681, 211], [1119, 682, 211], [1119, 685, 211], [1119, 686, 211], [1119, 687, 211], [1120, 664, 222], [1120, 665, 222], [1120, 675, 211], [1120, 676, 211], [1120, 677, 211], [1120, 678, 211], [1120, 679, 211], [1120, 680, 211], [1120, 681, 211], [1120, 684, 211], [1120, 685, 211], [1120, 686, 211], [1121, 664, 222], [1121, 665, 222], [1121, 666, 222], [1121, 674, 222], [1121, 675, 211], [1121, 676, 211], [1121, 677, 211], [1121, 678, 211], [1121, 679, 211], [1121, 680, 211], [1121, 681, 211], [1121, 683, 211], [1121, 684, 211], [1122, 664, 222], [1122, 665, 222], [1122, 666, 222], [1122, 676, 211], [1122, 677, 211], [1122, 678, 211], [1122, 679, 211], [1122, 680, 211], [1122, 681, 211], [1122, 682, 211], [1123, 665, 222], [1123, 666, 222], [1123, 667, 222], [1123, 677, 211], [1123, 678, 211], [1123, 679, 211], [1123, 680, 211], [1123, 681, 211], [1124, 665, 222], [1124, 666, 222], [1124, 667, 222], [1124, 668, 222], [1124, 677, 211], [1124, 678, 211], [1124, 679, 211], [1125, 666, 222], [1125, 667, 222], [1125, 668, 222], [1126, 667, 222], [1126, 668, 222], [1144, 719, 225], [1144, 720, 225], [1144, 721, 225], [1144, 725, 145], [1144, 726, 145], [1145, 711, 225], [1145, 712, 220], [1145, 713, 220], [1145, 717, 225], [1145, 718, 225], [1145, 719, 225], [1145, 720, 225], [1145, 721, 225], [1145, 725, 144], [1145, 726, 144], [1146, 709, 225], [1146, 710, 225], [1146, 711, 225], [1146, 712, 220], [1146, 713, 220], [1146, 716, 225], [1146, 717, 225], [1146, 718, 225], [1146, 719, 225], [1146, 720, 208], [1146, 721, 192], [1146, 725, 144], [1146, 726, 144], [1147, 708, 225], [1147, 709, 220], [1147, 710, 220], [1147, 711, 225], [1147, 712, 225], [1147, 713, 225], [1147, 714, 225], [1147, 715, 225], [1147, 716, 225], [1147, 717, 225], [1147, 718, 225], [1148, 706, 225], [1148, 707, 225], [1148, 708, 220], [1148, 709, 220], [1148, 710, 220], [1148, 711, 225], [1148, 712, 225], [1148, 713, 225], [1148, 714, 225], [1148, 715, 225], [1148, 716, 225], [1148, 717, 192], [1148, 718, 192], [1148, 721, 143], [1148, 722, 143], [1148, 723, 143], [1149, 705, 225], [1149, 706, 225], [1149, 707, 220], [1149, 708, 220], [1149, 709, 220], [1149, 710, 225], [1149, 711, 225], [1149, 712, 225], [1149, 713, 225], [1149, 714, 225], [1149, 715, 208], [1149, 716, 208], [1149, 719, 144], [1149, 720, 143], [1149, 721, 143], [1149, 722, 143], [1149, 723, 143], [1150, 703, 225], [1150, 704, 225], [1150, 705, 220], [1150, 706, 220], [1150, 707, 220], [1150, 708, 220], [1150, 709, 225], [1150, 710, 225], [1150, 711, 225], [1150, 712, 225], [1150, 713, 225], [1150, 714, 225], [1150, 715, 192], [1150, 718, 143], [1150, 719, 143], [1150, 720, 143], [1150, 721, 143], [1150, 722, 143], [1150, 723, 143], [1151, 703, 220], [1151, 704, 220], [1151, 705, 220], [1151, 706, 220], [1151, 707, 225], [1151, 708, 225], [1151, 709, 225], [1151, 710, 225], [1151, 711, 225], [1151, 712, 225], [1151, 713, 225], [1151, 716, 144], [1151, 717, 143], [1151, 718, 142], [1151, 719, 142], [1151, 720, 143], [1151, 721, 143], [1151, 733, 128], [1151, 734, 127], [1151, 735, 127], [1152, 703, 220], [1152, 704, 220], [1152, 705, 220], [1152, 706, 225], [1152, 707, 225], [1152, 708, 225], [1152, 709, 225], [1152, 710, 225], [1152, 711, 225], [1152, 715, 143], [1152, 716, 143], [1152, 717, 142], [1152, 718, 142], [1152, 719, 142], [1152, 720, 143], [1152, 734, 126], [1152, 735, 126], [1153, 704, 225], [1153, 705, 225], [1153, 706, 225], [1153, 707, 225], [1153, 708, 225], [1153, 709, 225], [1153, 710, 225], [1153, 715, 143], [1153, 716, 142], [1153, 717, 142], [1153, 718, 142], [1153, 719, 142], [1153, 734, 124], [1153, 735, 124], [1153, 736, 124], [1154, 703, 225], [1154, 704, 225], [1154, 705, 225], [1154, 706, 225], [1154, 707, 225], [1154, 715, 143], [1154, 716, 142], [1154, 717, 142], [1154, 734, 124], [1154, 735, 122], [1154, 736, 122], [1154, 737, 122], [1155, 702, 225], [1155, 703, 225], [1155, 704, 225], [1155, 705, 225], [1155, 706, 225], [1155, 707, 225], [1155, 708, 145], [1155, 709, 145], [1155, 735, 121], [1155, 736, 120], [1155, 737, 120], [1155, 738, 122], [1156, 700, 225], [1156, 701, 225], [1156, 702, 225], [1156, 703, 225], [1156, 704, 225], [1156, 705, 225], [1156, 708, 144], [1156, 709, 143], [1156, 710, 143], [1156, 736, 120], [1156, 737, 120], [1156, 738, 122], [1156, 739, 122], [1157, 699, 225], [1157, 700, 225], [1157, 701, 225], [1157, 702, 225], [1157, 703, 225], [1157, 704, 225], [1157, 705, 145], [1157, 706, 144], [1157, 707, 144], [1157, 708, 144], [1157, 709, 142], [1157, 710, 142], [1157, 737, 117], [1157, 738, 117], [1158, 699, 225], [1158, 700, 225], [1158, 701, 225], [1158, 702, 176], [1158, 703, 145], [1158, 704, 145], [1158, 705, 145], [1158, 706, 143], [1158, 707, 143], [1158, 708, 143], [1158, 709, 141], [1158, 710, 141], [1158, 737, 117], [1158, 738, 117], [1158, 739, 117], [1159, 699, 225], [1159, 700, 208], [1159, 701, 208], [1159, 702, 145], [1159, 703, 144], [1159, 704, 144], [1159, 705, 145], [1159, 706, 143], [1159, 707, 141], [1159, 708, 141], [1159, 709, 141], [1159, 710, 139], [1159, 738, 117], [1159, 739, 117], [1160, 698, 208], [1160, 699, 176], [1160, 700, 145], [1160, 701, 145], [1160, 702, 145], [1160, 703, 144], [1160, 704, 143], [1160, 705, 143], [1160, 707, 141], [1160, 708, 140], [1160, 709, 140], [1160, 710, 139], [1160, 711, 136], [1160, 739, 115], [1160, 740, 115], [1160, 741, 115], [1161, 698, 192], [1161, 699, 145], [1161, 700, 145], [1161, 701, 145], [1161, 703, 143], [1161, 704, 143], [1161, 705, 143], [1161, 707, 141], [1161, 708, 138], [1161, 709, 136], [1161, 710, 136], [1161, 711, 134], [1161, 712, 132], [1161, 713, 132], [1161, 740, 115], [1161, 741, 115], [1162, 699, 144], [1162, 700, 143], [1162, 701, 143], [1162, 702, 143], [1162, 703, 143], [1162, 704, 143], [1162, 708, 138], [1162, 709, 134], [1162, 710, 134], [1162, 711, 134], [1162, 712, 130], [1162, 713, 130], [1162, 714, 130], [1162, 741, 115], [1163, 699, 144], [1163, 700, 143], [1163, 701, 143], [1163, 702, 143], [1163, 709, 134], [1163, 710, 131], [1163, 711, 131], [1163, 712, 130], [1163, 713, 128], [1163, 714, 128], [1164, 700, 143], [1164, 701, 143], [1164, 702, 143], [1164, 710, 129], [1164, 711, 129], [1164, 712, 129], [1164, 713, 128], [1164, 714, 126], [1164, 715, 126], [1165, 710, 129], [1165, 711, 128], [1165, 712, 128], [1165, 713, 128], [1165, 714, 125], [1165, 715, 125], [1166, 711, 128], [1166, 712, 126], [1166, 713, 126], [1166, 714, 125], [1166, 715, 123], [1166, 716, 123], [1167, 712, 125], [1167, 713, 124], [1167, 714, 124], [1167, 715, 123], [1167, 716, 122], [1167, 717, 122], [1168, 712, 125], [1168, 713, 123], [1168, 714, 122], [1168, 715, 122], [1168, 716, 120], [1168, 717, 120], [1168, 718, 120], [1169, 713, 123], [1169, 714, 121], [1169, 715, 121], [1169, 716, 120], [1169, 717, 118], [1169, 718, 118], [1170, 714, 119], [1170, 715, 119], [1170, 716, 119], [1170, 717, 117], [1170, 718, 117], [1170, 719, 117], [1171, 714, 119], [1171, 715, 118], [1171, 716, 118], [1171, 717, 117], [1171, 718, 116], [1171, 719, 116], [1172, 702, 126], [1172, 703, 126], [1172, 715, 117], [1172, 716, 117], [1172, 717, 117], [1172, 718, 116], [1172, 719, 116], [1172, 720, 116], [1173, 702, 126], [1173, 703, 126], [1173, 715, 117], [1173, 716, 116], [1173, 717, 116], [1173, 718, 116], [1173, 719, 115], [1173, 720, 115], [1173, 721, 115], [1174, 716, 116], [1174, 717, 116], [1174, 718, 116], [1174, 719, 115], [1174, 720, 115], [1174, 721, 115], [1175, 704, 121], [1175, 705, 120], [1175, 706, 120], [1175, 717, 116], [1175, 718, 115], [1175, 719, 115], [1175, 720, 115], [1175, 721, 114], [1175, 722, 114], [1175, 747, 101], [1175, 748, 101], [1176, 704, 120], [1176, 705, 119], [1176, 706, 119], [1176, 707, 119], [1176, 718, 115], [1176, 719, 115], [1176, 720, 115], [1176, 721, 114], [1176, 722, 114], [1176, 746, 88], [1176, 747, 63], [1176, 748, 63], [1176, 749, 63], [1177, 704, 120], [1177, 705, 118], [1177, 706, 118], [1177, 707, 118], [1177, 718, 115], [1177, 719, 114], [1177, 720, 114], [1177, 721, 114], [1177, 722, 114], [1177, 723, 114], [1177, 744, 101], [1177, 745, 76], [1177, 746, 63], [1177, 747, 63], [1177, 748, 63], [1177, 749, 63], [1178, 705, 118], [1178, 706, 118], [1178, 707, 118], [1178, 719, 114], [1178, 720, 114], [1178, 721, 114], [1178, 722, 114], [1178, 723, 114], [1178, 742, 101], [1178, 743, 88], [1178, 744, 63], [1178, 745, 63], [1178, 746, 63], [1178, 747, 63], [1178, 748, 63], [1178, 749, 63], [1178, 750, 63], [1179, 720, 114], [1179, 721, 114], [1179, 722, 114], [1179, 741, 101], [1179, 742, 76], [1179, 743, 63], [1179, 744, 63], [1179, 745, 63], [1179, 746, 63], [1179, 747, 63], [1179, 748, 63], [1179, 749, 63], [1179, 750, 63], [1180, 739, 101], [1180, 740, 88], [1180, 741, 63], [1180, 742, 63], [1180, 743, 63], [1180, 744, 63], [1180, 745, 63], [1180, 746, 63], [1180, 747, 63], [1180, 748, 63], [1180, 749, 63], [1181, 738, 88], [1181, 739, 76], [1181, 740, 63], [1181, 741, 63], [1181, 742, 63], [1181, 743, 63], [1181, 744, 63], [1181, 745, 63], [1181, 746, 63], [1181, 747, 63], [1181, 748, 63], [1182, 736, 101], [1182, 737, 88], [1182, 738, 63], [1182, 739, 63], [1182, 740, 63], [1182, 741, 63], [1182, 742, 63], [1182, 743, 63], [1182, 744, 63], [1182, 745, 63], [1182, 746, 63], [1183, 735, 101], [1183, 736, 76], [1183, 737, 63], [1183, 738, 63], [1183, 739, 63], [1183, 740, 63], [1183, 741, 63], [1183, 742, 63], [1183, 743, 63], [1183, 744, 63], [1183, 745, 63], [1184, 733, 101], [1184, 734, 88], [1184, 735, 63], [1184, 736, 63], [1184, 737, 63], [1184, 738, 63], [1184, 739, 63], [1184, 740, 63], [1184, 741, 63], [1184, 742, 63], [1184, 743, 63], [1185, 731, 101], [1185, 732, 88], [1185, 733, 63], [1185, 734, 63], [1185, 735, 63], [1185, 736, 63], [1185, 737, 63], [1185, 738, 63], [1185, 739, 63], [1185, 740, 63], [1185, 741, 63], [1186, 730, 101], [1186, 731, 76], [1186, 732, 63], [1186, 733, 63], [1186, 734, 63], [1186, 735, 63], [1186, 736, 63], [1186, 737, 63], [1186, 738, 63], [1186, 739, 63], [1186, 740, 63], [1187, 729, 88], [1187, 730, 63], [1187, 731, 63], [1187, 732, 63], [1187, 733, 63], [1187, 734, 63], [1187, 735, 63], [1187, 736, 63], [1187, 737, 63], [1187, 738, 63], [1188, 726, 113], [1188, 727, 101], [1188, 728, 88], [1188, 729, 63], [1188, 730, 63], [1188, 731, 63], [1188, 732, 63], [1188, 733, 63], [1188, 734, 63], [1188, 735, 63], [1188, 736, 63], [1188, 737, 63], [1189, 725, 113], [1189, 726, 88], [1189, 727, 76], [1189, 728, 63], [1189, 729, 63], [1189, 730, 63], [1189, 731, 63], [1189, 732, 63], [1189, 733, 63], [1189, 734, 63], [1189, 735, 63], [1190, 724, 101], [1190, 725, 88], [1190, 726, 63], [1190, 727, 63], [1190, 728, 63], [1190, 729, 63], [1190, 730, 63], [1190, 731, 63], [1190, 732, 63], [1190, 733, 63], [1190, 734, 38], [1190, 735, 26], [1190, 736, 26], [1191, 721, 113], [1191, 722, 101], [1191, 723, 88], [1191, 724, 76], [1191, 725, 63], [1191, 726, 63], [1191, 727, 63], [1191, 728, 63], [1191, 729, 63], [1191, 730, 63], [1191, 731, 63], [1191, 732, 51], [1191, 733, 26], [1191, 734, 26], [1191, 735, 26], [1191, 736, 26], [1192, 720, 113], [1192, 721, 88], [1192, 722, 76], [1192, 723, 63], [1192, 724, 63], [1192, 725, 63], [1192, 726, 63], [1192, 727, 63], [1192, 728, 63], [1192, 729, 63], [1192, 730, 63], [1192, 731, 26], [1192, 732, 26], [1192, 733, 26], [1192, 734, 26], [1192, 735, 26], [1193, 719, 101], [1193, 720, 88], [1193, 721, 63], [1193, 722, 63], [1193, 723, 63], [1193, 724, 63], [1193, 725, 63], [1193, 726, 63], [1193, 727, 63], [1193, 728, 63], [1193, 730, 26], [1193, 731, 26], [1194, 719, 76], [1194, 720, 63], [1194, 721, 63], [1194, 722, 63], [1194, 723, 63], [1194, 724, 63], [1194, 725, 63], [1194, 726, 63], [1194, 727, 63], [1194, 729, 26], [1194, 730, 26], [1195, 718, 88], [1195, 719, 63], [1195, 720, 63], [1195, 721, 63], [1195, 727, 26], [1195, 728, 26], [1196, 726, 26], [1196, 727, 26], [1197, 725, 26], [2237, 1442, 89], [2237, 1443, 77], [2237, 1444, 77], [2237, 1445, 89], [2238, 1442, 89], [2238, 1443, 77], [2238, 1444, 77], [2238, 1445, 89], [2239, 1442, 89], [2239, 1443, 89], [2244, 1454, 95], [2244, 1455, 95], [2245, 1453, 95], [2245, 1454, 95], [2245, 1455, 95], [2245, 1456, 95], [2246, 1453, 95], [2246, 1454, 95], [2246, 1455, 95], [2246, 1456, 95], [2246, 1457, 95], [2247, 1454, 95], [2247, 1455, 95], [2247, 1456, 95], [2247, 1457, 95], [2248, 1455, 95], [2248, 1456, 95], [2248, 1457, 95], [2248, 1458, 95], [2249, 1439, 85], [2249, 1440, 85], [2249, 1456, 95], [2249, 1457, 95], [2249, 1458, 95], [2249, 1459, 95], [2250, 1438, 85], [2250, 1456, 95], [2250, 1457, 95], [2250, 1458, 95], [2250, 1459, 95], [2251, 1436, 85], [2251, 1437, 85], [2251, 1457, 95], [2251, 1458, 95], [2251, 1459, 95], [2251, 1460, 95], [2252, 1435, 85], [2252, 1436, 85], [2252, 1457, 95], [2252, 1458, 95], [2252, 1459, 95], [2252, 1460, 95], [2253, 1433, 89], [2253, 1434, 89], [2253, 1458, 95], [2253, 1459, 95], [2253, 1460, 95], [2254, 1432, 89], [2254, 1433, 89], [2254, 1434, 89], [2254, 1459, 95], [2254, 1460, 95], [2255, 1431, 89], [2255, 1432, 89], [2256, 1413, 89], [2256, 1414, 89], [2256, 1415, 89], [2257, 1413, 89], [2257, 1414, 89], [2257, 1415, 89], [2257, 1427, 85], [2258, 1413, 89], [2258, 1414, 89], [2265, 1449, 85], [2265, 1450, 85], [2265, 1462, 89], [2265, 1463, 89], [2266, 1448, 85], [2266, 1449, 85], [2266, 1461, 77], [2266, 1462, 77], [2266, 1463, 89], [2267, 1446, 85], [2267, 1447, 85], [2267, 1461, 77], [2267, 1462, 77], [2267, 1463, 89], [2268, 1443, 89], [2268, 1444, 89], [2268, 1445, 89], [2268, 1446, 85], [2269, 1415, 95], [2269, 1416, 95], [2269, 1417, 95], [2269, 1442, 90], [2269, 1443, 89], [2269, 1444, 89], [2269, 1446, 85], [2270, 1415, 95], [2270, 1416, 95], [2270, 1417, 95], [2270, 1418, 95], [2270, 1441, 89], [2270, 1442, 89], [2271, 1415, 95], [2271, 1416, 95], [2271, 1417, 95], [2271, 1418, 95], [2271, 1441, 89], [2272, 1416, 95], [2272, 1417, 95], [2272, 1418, 95], [2272, 1419, 95], [2273, 1417, 95], [2273, 1418, 95], [2273, 1419, 95], [2273, 1420, 95], [2274, 1417, 95], [2274, 1418, 95], [2274, 1419, 95], [2274, 1420, 95], [2275, 1418, 95], [2275, 1419, 95], [2275, 1420, 95], [2275, 1421, 95], [2276, 1418, 95], [2276, 1419, 95], [2276, 1420, 95], [2276, 1421, 95], [2276, 1422, 99], [2277, 1419, 95], [2277, 1420, 95], [2277, 1421, 95], [2277, 1422, 95], [2277, 1423, 95], [2278, 1420, 95], [2278, 1421, 95], [2278, 1422, 95], [2278, 1423, 95], [2279, 1420, 95], [2279, 1421, 95], [2279, 1422, 95], [2284, 1432, 77], [2284, 1433, 77], [2284, 1434, 89], [2285, 1431, 77], [2285, 1432, 77], [2285, 1433, 77], [2285, 1434, 89], [2286, 1431, 77], [2286, 1432, 77], [2286, 1433, 77], [2408, 1613, 197], [2409, 1613, 197], [2409, 1614, 197], [2410, 1613, 197], [2410, 1614, 197], [2411, 1614, 197], [2411, 1615, 174], [2411, 1616, 156], [2411, 1617, 156], [2412, 1615, 174], [2412, 1616, 156], [2412, 1617, 156], [2413, 1615, 174], [2413, 1616, 156], [2413, 1617, 156], [2413, 1618, 156], [2414, 1616, 174], [2414, 1617, 156], [2414, 1618, 156], [4481, -1507, 3591], [4481, -1506, 3587], [4481, -1505, 3587], [4481, -1504, 3587], [4482, -1514, 3594], [4482, -1513, 3594], [4482, -1512, 3594], [4482, -1511, 3594], [4482, -1510, 3594], [4482, -1509, 3594], [4482, -1508, 3594], [4482, -1507, 3591], [4482, -1506, 3587], [4482, -1505, 3585], [4488, -1514, 3594], [4489, -1514, 3594], [4490, -1441, 1567], [4491, -1441, 1567], [4496, -1607, 3013], [4496, -1606, 3013], [4496, -1605, 3017], [4496, -1604, 3021], [4497, -1607, 3012], [4497, -1606, 3012], [4497, -1605, 3015], [4498, -1554, 3489], [4498, -1513, 3617], [4499, -1555, 3489], [4499, -1554, 3489], [4499, -1553, 3502], [4499, -1552, 3510], [4501, -1576, 3286], [4503, -1607, 2995], [4503, -1606, 2995], [4504, -1607, 2995], [4504, -1606, 2995], [4505, -1607, 2995], [4505, -1606, 2995], [4506, -1516, 3636], [4507, -1553, 3458], [4507, -1552, 3458], [4507, -1551, 3487], [4507, -1550, 3517], [4507, -1516, 3636], [4508, -1516, 3636], [4509, -1516, 3636], [4510, -1516, 3636], [4510, -1439, 1567], [4511, -1618, 2995], [4511, -1617, 2995], [4511, -1439, 1567], [4512, -1618, 2995], [4512, -1617, 2995], [4513, -1618, 2995], [4514, -1584, 3002], [4515, -1584, 3002], [4516, -1584, 3002], [4516, -1515, 3636], [4517, -1515, 3636], [4517, -1511, 3594], [4518, -1511, 3594], [4519, -1511, 3594], [4524, -1617, 2995], [4524, -1616, 2995], [4524, -1615, 2995], [4525, -1617, 2995], [4525, -1616, 2995], [4525, -1615, 2995], [4525, -1553, 3492], [4525, -1552, 3492], [4525, -1551, 3496], [4525, -1550, 3506], [4525, -1549, 3511], [4526, -1617, 2995], [4526, -1616, 2995], [4528, -1510, 3594], [4529, -1510, 3594], [4529, -1495, 3565], [4529, -1494, 3565], [4530, -1605, 2995], [4530, -1604, 2995], [4530, -1603, 2995], [4530, -1495, 3565], [4530, -1494, 3565], [4531, -1605, 2995], [4531, -1604, 2995], [4531, -1603, 2995], [4531, -1495, 3565], [4531, -1494, 3565], [4532, -1559, 3403], [4532, -1558, 3412], [4532, -1500, 3584], [4532, -1499, 3580], [4532, -1498, 3576], [4532, -1497, 3573], [4532, -1496, 3569], [4532, -1495, 3565], [4532, -1494, 3565], [4533, -1560, 3403], [4533, -1559, 3403], [4533, -1558, 3412], [4533, -1508, 3594], [4533, -1507, 3594], [4533, -1506, 3594], [4533, -1505, 3594], [4533, -1500, 3584], [4533, -1499, 3584], [4534, -1570, 3308], [4534, -1569, 3308], [4534, -1568, 3316], [4534, -1513, 3594], [4534, -1512, 3594], [4535, -1512, 3612], [4535, -1511, 3612], [4537, -1600, 3026], [4537, -1599, 3027], [4537, -1598, 3034], [4537, -1597, 3042], [4540, -1511, 3836], [4541, -1531, 3594], [4541, -1511, 3836], [4541, -1510, 3836], [4542, -1531, 3594], [4542, -1511, 3869], [4542, -1510, 3869], [4543, -1511, 3901], [4543, -1510, 3901], [4544, -1511, 3949], [4544, -1510, 3949], [4545, -1511, 3981], [4545, -1510, 3981], [4546, -1511, 4012], [4546, -1510, 4012], [4558, -1439, 1657], [4558, -1438, 1657], [4559, -1476, 3146], [4559, -1475, 3146], [4560, -1476, 3145], [4560, -1475, 3145], [4561, -1476, 3144], [4561, -1475, 3144], [4561, -1474, 3145], [4562, -1476, 3144], [4562, -1475, 3144], [4563, -1476, 3144], [4563, -1475, 3144], [4564, -1476, 3144], [4564, -1475, 3144], [4676, -1415, 2459], [4683, -1429, 3305], [4684, -1429, 3305], [4686, -1410, 2444], [4688, -1390, 1576], [4689, -1390, 1575], [4690, -1390, 1575], [4690, -1389, 1574], [4691, -1425, 3307], [4691, -1389, 1574], [4692, -1425, 3307], [4692, -1407, 2439], [4693, -1424, 3309], [4693, -1407, 2439], [4694, -1424, 3309], [4695, -1387, 1572], [4697, -1386, 1566], [4698, -1386, 1566], [4699, -1385, 1563], [4705, -1382, 1553], [4706, -1418, 3295], [4706, -1382, 1553], [4707, -1418, 3295], [4707, -1417, 3295], [4707, -1381, 1550], [4708, -1417, 3295], [4709, -1416, 3295], [4710, -1416, 3295], [4710, -1398, 2436], [4710, -1363, 647], [4710, -1362, 594], [4710, -1361, 577], [4711, -1365, 769], [4711, -1364, 734], [4711, -1363, 647], [4711, -1362, 594], [4711, -1361, 577], [4712, -1397, 2433], [4712, -1378, 1517], [4712, -1377, 1517], [4712, -1366, 804], [4712, -1365, 769], [4712, -1364, 734], [4712, -1363, 664], [4712, -1362, 612], [4712, -1361, 612], [4713, -1378, 1517], [4713, -1377, 1517], [4713, -1369, 997], [4713, -1368, 944], [4713, -1366, 804], [4713, -1365, 769], [4713, -1364, 769], [4713, -1362, 647], [4713, -1361, 612], [4714, -1378, 1527], [4714, -1369, 997], [4714, -1368, 944], [4714, -1367, 944], [4714, -1365, 804], [4714, -1364, 787], [4715, -1372, 1154], [4715, -1371, 1119], [4715, -1369, 997], [4715, -1368, 944], [4715, -1367, 944], [4716, -1376, 1415], [4716, -1373, 1224], [4716, -1372, 1154], [4716, -1371, 1119], [4716, -1370, 1119], [4716, -1369, 1014], [4716, -1368, 979], [4716, -1367, 944], [4717, -1378, 1552], [4717, -1377, 1487], [4717, -1376, 1399], [4717, -1375, 1399], [4717, -1374, 1329], [4717, -1373, 1242], [4717, -1372, 1189], [4717, -1371, 1137], [4717, -1370, 1119], [4718, -1412, 3278], [4718, -1394, 2426], [4718, -1378, 1552], [4718, -1377, 1487], [4718, -1376, 1399], [4718, -1375, 1364], [4718, -1372, 1224], [4718, -1371, 1172], [4719, -1412, 3278], [4719, -1411, 3278], [4719, -1394, 2426], [4719, -1381, 1767], [4719, -1380, 1714], [4719, -1379, 1644], [4719, -1378, 1557], [4719, -1377, 1504], [4719, -1376, 1469], [4719, -1375, 1399], [4719, -1374, 1417], [4720, -1438, 4297], [4720, -1411, 3278], [4720, -1381, 1767], [4720, -1380, 1714], [4720, -1379, 1644], [4720, -1378, 1627], [4720, -1377, 1539], [4720, -1376, 1469], [4720, -1375, 1417], [4720, -1374, 1417], [4721, -1438, 4297], [4721, -1437, 4297], [4721, -1385, 1977], [4721, -1383, 1907], [4721, -1382, 1854], [4721, -1381, 1784], [4721, -1380, 1732], [4721, -1379, 1662], [4721, -1378, 1627], [4721, -1377, 1557], [4721, -1376, 1539], [4721, -1375, 1521], [4721, -1374, 1521], [4722, -1438, 4297], [4722, -1437, 4297], [4722, -1392, 2410], [4722, -1391, 2410], [4722, -1387, 2064], [4722, -1386, 2029], [4722, -1385, 1977], [4722, -1384, 1959], [4722, -1383, 1907], [4722, -1382, 1872], [4722, -1381, 1802], [4722, -1380, 1749], [4722, -1379, 1697], [4722, -1378, 1679], [4722, -1377, 1625], [4722, -1376, 1625], [4722, -1374, 1522], [4722, -1373, 1522], [4723, -1392, 2407], [4723, -1391, 2397], [4723, -1390, 2397], [4723, -1387, 2064], [4723, -1386, 2029], [4723, -1385, 1994], [4723, -1384, 1959], [4723, -1383, 1924], [4723, -1382, 1889], [4723, -1381, 1837], [4723, -1374, 1533], [4723, -1373, 1533], [4724, -1428, 4294], [4724, -1427, 4294], [4724, -1392, 2390], [4724, -1391, 2316], [4724, -1390, 2222], [4724, -1389, 2187], [4724, -1388, 2169], [4724, -1387, 2082], [4724, -1386, 2047], [4724, -1385, 2012], [4724, -1384, 1977], [4724, -1383, 1959], [4725, -1428, 4294], [4725, -1427, 4294], [4725, -1393, 2446], [4725, -1392, 2379], [4725, -1391, 2309], [4725, -1390, 2222], [4725, -1389, 2187], [4725, -1388, 2152], [4725, -1386, 2064], [4725, -1385, 2029], [4725, -1384, 2029], [4726, -1430, 4294], [4726, -1429, 4294], [4726, -1395, 2572], [4726, -1394, 2502], [4726, -1393, 2446], [4726, -1392, 2379], [4726, -1391, 2309], [4726, -1390, 2257], [4726, -1389, 2222], [4726, -1388, 2217], [4727, -1396, 2642], [4727, -1395, 2572], [4727, -1394, 2502], [4727, -1393, 2449], [4727, -1392, 2432], [4727, -1391, 2344], [4727, -1390, 2274], [4727, -1389, 2222], [4727, -1388, 2222], [4728, -1419, 3657], [4728, -1399, 2782], [4728, -1398, 2764], [4728, -1397, 2712], [4728, -1396, 2642], [4728, -1395, 2572], [4728, -1394, 2537], [4728, -1393, 2484], [4728, -1392, 2432], [4728, -1391, 2362], [4728, -1390, 2344], [4728, -1389, 2344], [4728, -1388, 2383], [4729, -1419, 3657], [4729, -1401, 2904], [4729, -1400, 2852], [4729, -1399, 2782], [4729, -1398, 2764], [4729, -1397, 2712], [4729, -1396, 2677], [4729, -1395, 2607], [4729, -1394, 2554], [4729, -1393, 2519], [4729, -1392, 2480], [4729, -1391, 2480], [4729, -1389, 2394], [4729, -1388, 2394], [4729, -1370, 1532], [4730, -1406, 3253], [4730, -1401, 2904], [4730, -1400, 2852], [4730, -1399, 2799], [4730, -1398, 2782], [4730, -1397, 2729], [4730, -1396, 2694], [4730, -1395, 2624], [4730, -1394, 2624], [4730, -1370, 1532], [4731, -1406, 3219], [4731, -1405, 3167], [4731, -1404, 3073], [4731, -1403, 3073], [4731, -1401, 2904], [4731, -1400, 2852], [4731, -1399, 2817], [4731, -1398, 2782], [4731, -1397, 2782], [4731, -1370, 1533], [4731, -1369, 1533], [4732, -1408, 3366], [4732, -1407, 3329], [4732, -1406, 3237], [4732, -1405, 3142], [4732, -1404, 3079], [4732, -1403, 3044], [4732, -1401, 2904], [4732, -1400, 2869], [4732, -1399, 2852], [4732, -1398, 2817], [4733, -1409, 3429], [4733, -1408, 3359], [4733, -1407, 3324], [4733, -1406, 3254], [4733, -1405, 3184], [4733, -1404, 3132], [4734, -1411, 3517], [4734, -1410, 3482], [4734, -1409, 3429], [4734, -1408, 3359], [4734, -1407, 3324], [4734, -1406, 3272], [4734, -1405, 3237], [4734, -1404, 3149], [4734, -1403, 3132], [4734, -1386, 2405], [4735, -1414, 3609], [4735, -1413, 3587], [4735, -1412, 3552], [4735, -1411, 3517], [4735, -1410, 3482], [4735, -1409, 3447], [4735, -1408, 3394], [4735, -1407, 3342], [4735, -1406, 3319], [4735, -1405, 3254], [4735, -1404, 3203], [4735, -1403, 3203], [4735, -1386, 2405], [4736, -1414, 3604], [4736, -1413, 3587], [4736, -1412, 3552], [4736, -1411, 3534], [4736, -1410, 3499], [4736, -1409, 3447], [4736, -1408, 3412], [4736, -1407, 3359], [4736, -1406, 3319], [4736, -1405, 3319], [4736, -1403, 3238], [4736, -1385, 2403], [4737, -1414, 3604], [4737, -1413, 3587], [4737, -1412, 3569], [4737, -1411, 3534], [4737, -1410, 3499], [4737, -1409, 3482], [4737, -1408, 3464], [4737, -1385, 2404], [4737, -1366, 1526], [4738, -1413, 3604], [4738, -1412, 3569], [4738, -1411, 3552], [4738, -1410, 3534], [4738, -1409, 3534], [4738, -1384, 2407], [4738, -1366, 1526], [4739, -1413, 3604], [4739, -1412, 3587], [4739, -1411, 3587], [4739, -1384, 2407], [4741, -1400, 3254], [4742, -1400, 3254], [4742, -1382, 2394], [4743, -1382, 2394], [4743, -1381, 2381], [4744, -1381, 2380], [4745, -1381, 2380], [4745, -1380, 2380], [4745, -1362, 1534], [4746, -1398, 3263], [4746, -1381, 2384], [4746, -1380, 2384], [4746, -1362, 1534], [4747, -1412, 3822], [4747, -1398, 3263], [4747, -1397, 3263], [4748, -1414, 3836], [4748, -1408, 3657], [4748, -1407, 3657], [4749, -1416, 3777], [4749, -1415, 3777], [4750, -1396, 3264], [4751, -1396, 3264], [4751, -1395, 3264], [4752, -1396, 3264], [4752, -1395, 3264], [4752, -1377, 2385], [4753, -1377, 2385], [4757, -1412, 4294], [4757, -1411, 4294], [4758, -1414, 4294], [4758, -1413, 4294], [4758, -1412, 4294], [4758, -1411, 4294], [4758, -1374, 2393], [4759, -1415, 4294], [4759, -1414, 4294], [4759, -1374, 2393], [4760, -1373, 2390], [4760, -1354, 1506], [4761, -1373, 2390], [4761, -1354, 1505], [4761, -1353, 1505], [4762, -1372, 2392], [4762, -1354, 1505], [4762, -1353, 1505], [4763, -1372, 2392], [4763, -1354, 1506], [4763, -1353, 1505], [4765, -1422, 4299], [4765, -1421, 4299], [4765, -1420, 4299], [4766, -1424, 4299], [4766, -1423, 4299], [4766, -1422, 4299], [4766, -1421, 4299], [4766, -1420, 4299], [4767, -1424, 4299], [4767, -1423, 4299], [4767, -1422, 4299], [4767, -1421, 4299], [4767, -1420, 4299], [4767, -1419, 4299], [4768, -1423, 4299], [4768, -1422, 4299], [4768, -1421, 4299], [4768, -1420, 4299], [4768, -1419, 4299], [4768, -1369, 2395], [4769, -1423, 4299], [4769, -1422, 4299], [4769, -1421, 4299], [4769, -1420, 4299], [4769, -1369, 2395], [4770, -1422, 4299], [4770, -1421, 4302], [4770, -1368, 2378], [4770, -1367, 2378], [4771, -1418, 4302], [4771, -1417, 4302], [4771, -1368, 2377], [4771, -1367, 2377], [4772, -1421, 4302], [4772, -1420, 4299], [4772, -1419, 4299], [4772, -1418, 4299], [4772, -1417, 4299], [4772, -1368, 2377], [4772, -1367, 2377], [4773, -1421, 4299], [4773, -1420, 4299], [4773, -1419, 4299], [4773, -1418, 4299], [4773, -1417, 4299], [4773, -1416, 4302], [4774, -1420, 4299], [4774, -1419, 4299], [4774, -1418, 4299], [4774, -1417, 4299], [4774, -1416, 4299], [4775, -1420, 4299], [4775, -1419, 4299], [4775, -1418, 4299], [4775, -1417, 4299], [4775, -1416, 4299], [4776, -1419, 4299], [4776, -1418, 4299], [4776, -1417, 4299], [4777, -1419, 4299], [4777, -1418, 4299], [4777, -1417, 4299], [4777, -1416, 4299], [4777, -1365, 2344], [4777, -1364, 2316], [4778, -1418, 4299], [4778, -1417, 4299], [4778, -1416, 4299], [4778, -1365, 2344], [4778, -1364, 2316], [4778, -1363, 2294], [4779, -1363, 2273], [4782, -1380, 3205], [4782, -1379, 3189], [4783, -1380, 3191], [4783, -1379, 3162], [4783, -1378, 3162], [4784, -1380, 3191], [4784, -1379, 3148], [4784, -1378, 3148], [4785, -1379, 3148], [4798, -1389, 3700], [4798, -1388, 3700], [4798, -1387, 3700], [4799, -1390, 3700], [4799, -1387, 3700], [4821, -1384, 3700], [4823, -1383, 3700], [4825, -1382, 3700], [4847, -1399, 4107], [4847, -1384, 4055], [4847, -1383, 4055], [4847, -1382, 4055], [4847, -1381, 4055], [4848, -1399, 4107], [4848, -1385, 4055], [4848, -1384, 4055], [4848, -1383, 4055], [4848, -1382, 4055], [4848, -1381, 4055], [4848, -1368, 3700], [4848, -1367, 3700], [4849, -1399, 4107], [4849, -1385, 4055], [4849, -1384, 4055], [4849, -1383, 4055], [4849, -1382, 4055], [4849, -1381, 4055], [4849, -1380, 4055], [4849, -1367, 3700], [4850, -1398, 4107], [4850, -1385, 4055], [4850, -1384, 4055], [4850, -1383, 4055], [4850, -1382, 4055], [4850, -1381, 4055], [4850, -1380, 4055], [4851, -1398, 4107], [4851, -1385, 4055], [4851, -1384, 4055], [4851, -1383, 4055], [4851, -1382, 4055], [4851, -1381, 4055], [4851, -1380, 4055], [4852, -1384, 4055], [4852, -1383, 4055], [4852, -1382, 4055], [4855, -1396, 4107], [4856, -1367, 4107], [4856, -1366, 4107], [4857, -1395, 4107], [4858, -1395, 4107], [4859, -1394, 4107], [4859, -1386, 4107], [4859, -1385, 4107], [4860, -1394, 4107], [4860, -1387, 4107], [4860, -1386, 4107], [4860, -1385, 4107], [4861, -1393, 4107], [4861, -1387, 4107], [4861, -1386, 4107], [4861, -1385, 4107], [4861, -1384, 4107], [4862, -1393, 4107], [4862, -1392, 4107], [4862, -1387, 4107], [4862, -1386, 4107], [4862, -1385, 4107], [4862, -1384, 4107], [4863, -1386, 4107], [4863, -1385, 4107], [4863, -1384, 4107], [4864, -1386, 4107], [4864, -1385, 4107], [4864, -1384, 4107], [4864, -1383, 4107], [4865, -1385, 4107], [4865, -1384, 4107], [4865, -1383, 4107], [4866, -1385, 4107], [4866, -1384, 4107], [4866, -1383, 4107], [4866, -1382, 4107], [4867, -1384, 4107], [4867, -1383, 4107], [4867, -1382, 4107], [4868, -1384, 4107], [4868, -1383, 4107], [4868, -1382, 4107], [4868, -1381, 4107], [4869, -1383, 4107], [4869, -1382, 4107], [4869, -1381, 4107], [4870, -1383, 4107], [4870, -1382, 4107], [4870, -1381, 4107], [4870, -1380, 4107], [4871, -1382, 4107], [4871, -1381, 4107], [4871, -1380, 4107], [4872, -1400, 4122], [4872, -1399, 4122], [4872, -1398, 4122], [4872, -1382, 4107], [4872, -1381, 4107], [4872, -1380, 4107], [4872, -1379, 4107], [4873, -1400, 4122], [4873, -1399, 4122], [4873, -1398, 4122], [4873, -1382, 4107], [4873, -1381, 4107], [4873, -1380, 4107], [4873, -1379, 4107], [4874, -1381, 4107], [4874, -1380, 4107], [4874, -1379, 4107], [4875, -1381, 4107], [4875, -1380, 4107], [4875, -1379, 4107], [4875, -1378, 4107], [4876, -1380, 4107], [4876, -1379, 4107], [4876, -1378, 4107], [4877, -1380, 4107], [4877, -1379, 4107], [4877, -1378, 4107], [4877, -1377, 4107], [4878, -1379, 4107], [4878, -1378, 4107], [4878, -1377, 4107], [4879, -1379, 4107], [4879, -1378, 4107], [4879, -1377, 4107], [4879, -1376, 4107], [4880, -1378, 4107], [4880, -1377, 4107], [4880, -1376, 4107], [4881, -1382, 4127], [4881, -1381, 4127], [4881, -1380, 4127], [4881, -1378, 4107], [4881, -1377, 4107], [4881, -1376, 4107], [4881, -1375, 4107], [4882, -1384, 4127], [4882, -1383, 4127], [4882, -1382, 4127], [4882, -1381, 4127], [4882, -1380, 4127], [4882, -1378, 4107], [4882, -1377, 4107], [4882, -1376, 4107], [4882, -1375, 4107], [4883, -1384, 4127], [4883, -1383, 4127], [4883, -1382, 4127], [4883, -1381, 4127], [4883, -1380, 4127], [4883, -1377, 4107], [4883, -1376, 4107], [4883, -1375, 4107], [4884, -1384, 4127], [4884, -1383, 4127], [4884, -1382, 4127], [4884, -1381, 4127], [4884, -1380, 4127], [4884, -1379, 4127], [4884, -1377, 4107], [4884, -1376, 4107], [4884, -1375, 4107], [4884, -1374, 4107], [4885, -1384, 4127], [4885, -1383, 4127], [4885, -1382, 4127], [4885, -1381, 4127], [4885, -1380, 4127], [4885, -1379, 4127], [4885, -1378, 4127], [4885, -1376, 4107], [4885, -1375, 4107], [4885, -1374, 4107], [4886, -1383, 4127], [4886, -1382, 4127], [4886, -1381, 4127], [4886, -1380, 4127], [4886, -1379, 4127], [4886, -1378, 4127], [4886, -1376, 4107], [4886, -1375, 4107], [4886, -1374, 4107], [4886, -1373, 4107], [4887, -1383, 4127], [4887, -1382, 4127], [4887, -1381, 4127], [4887, -1380, 4127], [4887, -1379, 4127], [4887, -1378, 4127], [4887, -1377, 4127], [4887, -1375, 4107], [4887, -1374, 4107], [4887, -1373, 4107], [4888, -1383, 4127], [4888, -1382, 4127], [4888, -1381, 4127], [4888, -1380, 4127], [4888, -1379, 4127], [4888, -1378, 4127], [4888, -1377, 4127], [4888, -1375, 4107], [4888, -1374, 4107], [4888, -1373, 4107], [4888, -1372, 4107], [4889, -1382, 4127], [4889, -1381, 4127], [4889, -1380, 4127], [4889, -1379, 4127], [4889, -1378, 4127], [4889, -1377, 4127], [4889, -1374, 4107], [4889, -1373, 4107], [4889, -1372, 4107], [4890, -1382, 4127], [4890, -1381, 4127], [4890, -1380, 4127], [4890, -1379, 4127], [4890, -1378, 4127], [4890, -1377, 4127], [4890, -1374, 4107], [4890, -1373, 4107], [4890, -1372, 4107], [4890, -1371, 4107], [4891, -1381, 4127], [4891, -1380, 4127], [4891, -1379, 4127], [4891, -1378, 4127], [4891, -1377, 4127], [4891, -1373, 4107], [4891, -1372, 4107], [4891, -1371, 4107], [4891, -1348, 4107], [4892, -1381, 4127], [4892, -1380, 4127], [4892, -1379, 4127], [4892, -1373, 4107], [4892, -1372, 4107], [4892, -1371, 4107], [4892, -1370, 4107], [4892, -1348, 4107], [4893, -1372, 4107], [4893, -1371, 4107], [4893, -1370, 4107], [4893, -1349, 4107], [4894, -1372, 4107], [4894, -1371, 4107], [4894, -1370, 4107], [4894, -1350, 4107], [4894, -1347, 3826], [4895, -1372, 4107], [4895, -1371, 4107], [4895, -1370, 4107], [4895, -1369, 4107], [4896, -1371, 4107], [4896, -1370, 4107], [4896, -1369, 4107], [4897, -1371, 4107], [4897, -1370, 4107], [4897, -1369, 4107], [4897, -1368, 4107], [4898, -1370, 4107], [4898, -1369, 4107], [4898, -1368, 4107]],
	"gaenge": [
		{"a": [699.1, -345.2, -3.80], "b": [693.6, -311.2, -2.17], "breite": 9.3, "decke": 4.6},
		{"a": [783.7, -319.5, -4.42], "b": [780.9, -299.3, -2.42], "breite": 9.9, "decke": 4.6},
		# Garagenrampe an der Salzgasse: unter freiem Himmel, den Ausschnitt im sichtbaren Boden liefert "loecher"
		{"a": [975.57, -103.94, 0.62], "b": [958.85, -122.45, -3.12], "breite": 5.9, "decke": 4.6, "offen": true},
	],
	# ausgeschnittenes Gelände: das Modell bringt Boden und Ränder selbst mit; y = Unterkante des Ausschnitts (7,9 m hoch)
	"loecher": [
		{"poly": [[973.28, -101.87], [956.39, -120.57], [960.96, -124.69], [977.85, -105.99]], "y": -3.4},
		{"poly": [[988.87, -285.31], [988.16, -285.34], [987.53, -285.08], [987.17, -284.52], [987.16, -283.91], [987.36, -283.57], [987.55, -283.46], [987.54, -283.06], [987.23, -280.58], [986.91, -278.0], [986.59, -275.42], [986.28, -272.94], [986.2, -272.55], [985.99, -272.49], [985.71, -272.2], [985.58, -271.61], [985.78, -270.98], [986.33, -270.57], [987.02, -270.43], [993.06, -269.58], [993.47, -272.83], [993.9, -273.11], [994.77, -273.82], [995.47, -274.71], [995.97, -275.73], [996.23, -276.84], [996.25, -277.99], [996.02, -279.1], [995.56, -280.13], [994.88, -281.03], [994.53, -281.41], [994.93, -284.66]], "y": 3.9},
	],
}
# GELAENDE ENDE

# Aus den Kartendaten entfallen Mauern und Treppen, die ein Modell ersetzt (erkannt am ersten Punkt der Linie), und Denkmäler
const WEG_MAUERN := [[33.98, -955.9], [57.49, -926.61], [0.8, -1010.74], [1105.31, -138.23], [956.11, -120.68], [733.48, -297.84], [861.03, -307.16], [1000.0, -309.55], [686.13, -347.28], [634.78, -355.93], [761.25, -302.94], [783.13, -301.57], [773.67, -295.35], [769.52, -294.43], [612.95, -337.21], [641.63, -322.44],
	[678.4, -153.4], [613.6, -201.2], [634.8, -138.2], [640.3, -139.9], [645.0, -141.4], [650.8, -143.2], [659.9, -146.0], [664.6, -147.4], [669.9, -149.1], [674.6, -150.5],
	[654.2, -214.2], [657.5, -217.8], [636.6, -196.6], [618.2, -203.8], [581.12, -161.51], [629.3, -140.8], [610.67, -189.14], [657.7, -203.1], [642.2, -198.3], [616.7, -208.4], [617.9, -213.3], [842.69, -167.65],
	[531.04, -406.75], [531.54, -416.67], [440.53, -460.75], [443.49, -472.51],
	[356.0, -193.85], [373.94, -188.9], [421.08, -176.11], [438.76, -170.47],
	[4738.94, -1438.72], [4749.65, -1420.86], [4756.68, -1424.48], [4739.38, -1428.04], [4691.28, -1441.03], [4734.67, -1444.04], [4750.47, -1422.52], [4747.16, -1413.49],
	[4752.66, -1427.42], [4739.69, -1432.8], [4732.67, -1420.64], [4738.97, -1411.07], [4726.45, -1426.47],
	[4530.88, -1603.39], [4525.77, -1548.12], [4507.35, -1549.86], [4448.44, -1443.99], [4504.59, -1426.52], [4519.78, -1450.94], [4520.65, -1454.57], [4519.54, -1429.35], [4465.88, -1456.62], [4464.63, -1435.04],
	[4524.05, -1426.19], [4445.20, -1434.66], [4508.84, -1409.72], [4445.56, -1450.40], [4443.06, -1462.51], [4480.55, -1523.99], [4497.03, -1606.57], [4538.50, -1602.23], [4572.07, -1460.29], [4555.13, -1470.82],
	[4847.34, -1366.74], [4801.06, -1392.28], [4897.57, -1367.18],
	[4668.74, -1395.73], [4673.68, -1411.82], [4680.46, -1427.27], [4734.56, -1400.42], [4726.95, -1386.33], [4719.22, -1371.99],
	[789.78, -290.42], [696.78, -310.64], [1053.08, -189.41],
	[829.45, -215.09]]
# Mauern, von denen das Modell nur den Anfang ersetzt: [Kartenpunkt, Zahl der entfallenden Punkte]
const MAUERN_KUERZEN := [[[4538.94, -1431.44], 2]]
# Mauern, von denen das Modell ein Stück ersetzt: [Kartenpunkt, Abschnitt, letzter Punkt davor, erster Punkt danach], leer heißt: Rest entfällt
const MAUERN_LUECKEN := [
	[[1206.03, 703.74], 0, [1195.82, 718.67], []], [[1167.04, 763.15], 0, [1176.28, 748.54], []],      # Freitreppe am Hygiene-Museum: Die Wangen bringt das Modell mit
	[[4137.2, -1506.53], 6, [4488.2, -1410.83], [4508.1, -1406.47]], [[683.48, -357.0], 30, [552.1, -406.46], []],
	[[4613.56, -1445.47], 0, [], [4625.2, -1443.18]], [[4633.39, -1446.51], 0, [4625.8, -1448.02], []],
	[[829.45, -215.09], 0, [], [837.0, -214.16]], [[610.67, -189.14], 0, [], [612.6, -189.72]]]
const WEG_TREPPEN := [[127.45, -843.09], [80.88, -877.44], [91.23, -860.83], [69.97, -894.95], [64.74, -903.34], [75.17, -886.61], [1186.31, 732.9], [1161.13, 705.15], [1151.39, 719.7], [968.0, -229.8], [957.1, -241.9], [958.7, -232.1], [610.6, -345.1], [779.1, -300.8], [785.9, -292.4],
	[668.3, -141.8], [665.1, -144.9], [646.8, -138.2], [650.5, -134.1], [654.3, -141.6], [661.2, -137.3], [870.55, -190.67], [861.21, -190.43], [546.55, -411.57],
	[4734.47, -1420.96], [4730.31, -1423.0], [4738.0, -1432.87], [4747.82, -1414.44], [4740.68, -1434.81], [4744.05, -1423.22], [4754.97, -1427.46], [4771.16, -1419.62],
	[4782.6, -1414.64], [4752.17, -1412.32], [4754.64, -1424.28],
	[4512.53, -1549.44], [4464.52, -1433.94], [4520.65, -1452.56], [4484.96, -1456.42], [4488.22, -1412.58], [4524.95, -1427.21], [4448.98, -1442.33], [4538.85, -1432.55], [4531.95, -1510.42],
	[4847.08, -1367.79], [4505.41, -1409.2], [4788.5, -1426.97], [985.62, -268.71], [995.39, -286.06],
	[893.13, -208.14], [899.45, -212.96], [900.06, -211.46], [900.82, -208.53], [901.29, -207.41], [905.67, -214.42]]
# lange Treppen, deren oberes Ende das Modell mitbringt: [Kartenpunkt, neuer Anfang]
const TREPPEN_ANFANG := [[[4738.99, -1413.18], [4710.69, -1357.91]]]
const WEG_DENKMAL := ["Abend", "Mittag", "Morgen", "Nacht"]
# weitere Denkmäler nach Standort: Ballwerfer, Semper, Delphinbrunnen, Sphingen, Böttger, Moritzmonument, Friedrich August der Gerechte, Friedensbrunnen
const WEG_DENKMAL_ORTE := [[1207.89, 748.03], [963.5, -239.2], [993.0, -277.2], [1056.8, -268.2], [1087.4, -270.5], [1105.1, -302.0], [585.13, -311.57], [654.93, -140.33], [594.37, -217.03], [318.3, -148.8],
	[798.82, 270.32], [780.43, 312.12], [788.57, 297.82],    # Bacchus auf dem Esel und die beiden Schildlöwen bringt das Rathaus mit
	[759.4, -52.1], [760.1, -50.2],                          # Friedrich August II. auf dem Neumarkt: Kartenpunkt und nachgemessener Standort
	[4891.19, -1349.93]]                                     # Bronzefigur im Garten von Schloss Eckberg
# Bäume aus dem Laserscan, die es nicht gibt: Der Höhensprung der Terrassenmauer wurde als 8 bis 10 m hoher Baum gelesen
const WEG_BAEUME := Rect2(600.0, -372.0, 325.0, 87.0)
# Bäume, Möbel, Laternen, Schilder und ein Stellplatz der Karte, die in einer Wand der Modelle steckten oder unter deren Stufen und
# Böden lagen (tools/blender/altstadt/kartenstoss.py findet sie)
const WEG_OBJEKTE := [
	[145.5, -839.5], [132.5, -827.5], [64.5, -992.5], [71.5, -997.5], [29.5, -968.5],      # Kongresszentrum: Dachkanten, die der Laserscan als Bäume führt
	[1182.09, 716.9], [1147.39, 727.55], [1183.96, 713.95], [1176.87, 725.17], [1162.1, 737.13], [1153.46, 731.85], [1169.22, 736.13], [1172.0, 731.49], [1150.07, 729.58], [1174.26, 728.53], [1165.17, 739.31],
	[1159.32, 703.27], [1160.74, 704.2], [1160.36, 701.68], [1161.78, 702.61], [1161.4, 700.09], [1162.82, 701.02],      # Bänke und Café-Tische im Ehrenhof des Hygiene-Museums
	[314.53, -145.99], [399.38, -316.29], [400.91, -315.16], [402.44, -314.03], [471.99, -473.26], [536.5, -417.5], [582.2, -137.6], [593.1, -141.2], [629.31, -342.35], [638.86, -249.91],
	[645.5, -283.5], [676.98, -161.57], [687.48, -346.14], [692.05, -345.55], [693.96, -344.51], [721.95, -338.23], [788.04, -292.53], [789.72, -292.28],
	[800.61, 276.08], [801.41, 276.08], [810.5, 199.5], [812.97, -312.6], [841.62, -308.52], [854.64, -306.67], [896.87, -300.67], [904.65, -299.56],
	[956.62, -243.99], [969.77, -228.95], [1000.5, -181.5], [1010.5, -171.5], [1038.5, -151.5], [1073.5, -299.5], [1075.19, -295.99], [1079.5, -212.5],
	[1081.5, -299.5], [1090.5, -298.5], [1095.5, -274.5], [1096.5, -278.5], [1098.5, -284.5], [4447.2, -1461.3], [4769.94, -1423.08], [4770.69, -1424.6],
	[4771.64, -1422.24], [4772.4, -1423.76], [4772.79, -1424.34], [4773.35, -1421.39], [4774.1, -1422.92]]
# Bauzäune der Karte quer durch die Ufertreppe am Dörfchen und die Terrassen von Schloss Albrechtsberg: Die Modelle zeigen den fertigen Zustand
const WEG_BAUZAUN := [Rect2(544.0, -418.0, 58.0, 38.0), Rect2(4440.0, -1484.0, 120.0, 60.0)]
# einzelne Fehlbäume: Die Freitreppe des Johanneums eine Ringstechsäule und das Geländer der Pferdeschwemme wurden ebenso als Bewuchs gelesen
const WEG_BAEUME_ORTE := [[648.5, -137.5], [666.5, -142.5], [588.5, -250.5], [609.5, -208.5],
	[810.5, 217.5], [808.5, 220.5], [806.5, 223.5]]          # Lichthof des Gewandhauses: Glasdach statt Bäumen
# Kastenlinden der Westterrasse: Spalten und Reihen um einen Ursprung an der obersten Treppenstufe, Winkel in Grad
const LINDEN := {
	"ursprung": [630.87, -340.25], "winkel": [13.54],
	"laengs": [10.9, 15.1, 19.3, 23.5, 27.7, 47.6, 51.8, 56.0], "quer": [-11.0, -6.7, -2.4, 1.9],
}
const LINDEN_NETZE := ["kastenlinde_a", "kastenlinde_b"]
# Weinberg unter dem Lingnerschloss: Drehung in Grad, je Hangstreifen erste und letzte Zeile quer zum Hang und die Abschnitte längs
# [von, bis, Zuwachs von bis je Meter hangab]. Oben bleibt die Schlossterrasse frei, in der Mitte die Treppe
const REBEN := {
	"ursprung": [4748.9, -1433.72], "winkel": 26.45, "abstand": 1.35, "stueck": 2.4,
	"streifen": [
		{"quer": [20.9, 24.95], "laengs": [[-57.0, -12.4, 0.0], [12.4, 55.4, 0.115]]},
		{"quer": [26.3, 34.9], "laengs": [[-57.0, -2.3, 0.0], [1.4, 56.0, 0.115]]},
		{"quer": [37.8, 51.0], "laengs": [[-57.0, -2.3, 0.0], [1.4, 57.3, 0.115]]},
		{"quer": [53.8, 67.4], "laengs": [[-57.0, -2.3, 0.0], [1.4, 59.2, 0.115]]},
		{"quer": [70.3, 83.6], "laengs": [[-57.0, -2.3, 0.0], [1.4, 44.0, 0.0]]},
	],
}
# Wasserspiegel des Beckens auf der Terrasse: Die Karte setzt ihn 0,7 m über das Pflaster [erster Punkt, Höhe]
const BECKEN := [[663.71, -339.26, 5.98], [995.07, -280.96, 4.98, [[988.87, -285.31], [988.16, -285.34], [987.53, -285.08], [987.17, -284.52], [987.16, -283.91], [987.36, -283.57], [987.55, -283.46], [987.54, -283.06], [987.23, -280.58], [986.91, -278.0], [986.59, -275.42], [986.28, -272.94], [986.2, -272.55], [985.99, -272.49], [985.71, -272.2], [985.58, -271.61], [985.78, -270.98], [986.33, -270.57], [987.02, -270.43], [992.68, -269.73], [993.09, -273.08], [993.35, -273.22], [993.91, -273.57], [994.4, -274.0], [994.84, -274.49], [995.21, -275.04], [995.5, -275.63], [995.71, -276.25], [995.83, -276.89], [995.87, -277.55], [995.82, -278.2], [995.68, -278.85], [995.46, -279.46], [995.15, -280.05], [994.77, -280.58], [994.33, -281.06], [994.11, -281.26], [994.52, -284.61]]],
	# Schloss Albrechtsberg: Rundbecken des Parterres und Becken im Rasen
	[4510.17, -1577.11, 32.32, [[4515.28, -1579.97], [4516.06, -1579.83], [4516.81, -1579.57], [4517.50, -1579.20], [4518.14, -1578.72], [4518.68, -1578.15], [4519.14, -1577.49], [4519.48, -1576.78], [4519.71, -1576.02], [4519.82, -1575.24], [4519.80, -1574.45], [4519.66, -1573.67], [4519.40, -1572.92], [4519.03, -1572.22], [4518.55, -1571.59], [4517.98, -1571.04], [4517.32, -1570.59], [4516.61, -1570.24], [4515.85, -1570.01], [4515.07, -1569.91], [4514.28, -1569.92], [4513.50, -1570.06], [4512.75, -1570.32], [4512.05, -1570.70], [4511.42, -1571.18], [4510.87, -1571.75], [4510.42, -1572.40], [4510.07, -1573.11], [4509.84, -1573.87], [4509.74, -1574.66], [4509.75, -1575.45], [4509.89, -1576.23], [4510.15, -1576.98], [4510.53, -1577.67], [4511.01, -1578.31], [4511.58, -1578.85], [4512.23, -1579.31], [4512.94, -1579.65], [4513.70, -1579.88], [4514.49, -1579.99]]],
	[4522.84, -1601.38, 29.72, [[4523.25, -1577.82], [4525.61, -1601.40], [4522.62, -1601.70], [4522.89, -1604.39], [4522.91, -1605.19], [4522.80, -1605.99], [4522.56, -1606.77], [4522.21, -1607.50], [4521.75, -1608.16], [4521.19, -1608.74], [4520.55, -1609.23], [4519.84, -1609.61], [4519.07, -1609.88], [4518.28, -1610.02], [4517.47, -1610.04], [4516.67, -1609.93], [4515.90, -1609.70], [4515.17, -1609.34], [4514.50, -1608.88], [4513.92, -1608.32], [4513.43, -1607.68], [4513.05, -1606.97], [4512.78, -1606.20], [4512.64, -1605.41], [4512.37, -1602.72], [4509.39, -1603.02], [4507.03, -1579.44], [4508.21, -1580.04], [4508.71, -1580.76], [4509.28, -1581.42], [4509.93, -1582.02], [4510.64, -1582.53], [4511.40, -1582.97], [4512.20, -1583.32], [4513.04, -1583.57], [4513.90, -1583.73], [4514.78, -1583.79], [4515.66, -1583.75], [4516.52, -1583.62], [4517.37, -1583.38], [4518.18, -1583.06], [4518.95, -1582.64], [4519.68, -1582.14], [4520.34, -1581.57], [4520.93, -1580.92], [4521.44, -1580.21], [4521.87, -1579.45], [4522.22, -1578.64]]]]
# Fahrbahnhöhen, die am Fuß der Durchfahrten noch der alten Böschung folgen (Straßen-Kennung -> Höhen der Punkte)
const STRASSEN := {4621439: [-4.40, -4.42, -4.46]}
# Die gepflasterte Brühlsche Gasse hat keine Mittellinie, sie liefe sonst als senkrechter Strich die Böschung hinauf
const GASSE_OHNE_LINIE := 23400114
const WEG_STRASSEN := [246972366]                # Garagenrampe an der Salzgasse: Fahrbahn und Wände bringt das Modell mit
const GANG_LICHT := 4.9          # Fensterhöhe des Geländeausschnitts über dem Maskenwert (terrain.gd TUNNEL_CUT)

const NAH_WEITE := 130.0          # Gitterstäbe, Rankenreliefs, Rohrschellen
const WEITE := 3500.0
const GROB_AB := 70.0             # Abstand vom Rand eines Bauwerks, ab dem seine Fernstufe statt der Einzelteile steht
const WEITSTUFE_AB := 200.0       # ab hier, gemessen ab dem Gebäuderand, steht das flache Netz weit_0 (neustadt.gd und moderne.gd erben und haben ein eigenes WEIT_AB)
const BUND_FELD := 24.0           # Kantenlänge der Felder, in denen gleiche Figuren zusammengefasst werden

# Verwitternde Oberflächen (landmark_stone.gdshader): Farben linear als [hell, mittel, dunkel], dazu abweichende Parameter
const WETTER := {
	"Stone": [[0.63, 0.525, 0.375], [0.445, 0.362, 0.252], [0.088, 0.079, 0.069], {}],
	"SteinHell": [[0.72, 0.655, 0.54], [0.60, 0.535, 0.43], [0.22, 0.20, 0.172], {"fuge": 0.0, "korn": 0.5, "ton": 0.0}],
	# Schauspielhaus: ockerbrauner Sandstein des Mittelbaus und der Rotunde, fast weißer Kunststein der Gewände und Balustraden
	"SteinEck": [[0.60, 0.43, 0.235], [0.42, 0.295, 0.155], [0.115, 0.092, 0.070], {"alt": 0.08, "ton": 0.34, "flut_farbe": Color(1.0, 0.72, 0.38)}],      # Schloss Eckberg: gelber Sandstein, blockweise fleckig verwittert
	"SteinRat": [[0.62, 0.475, 0.295], [0.43, 0.325, 0.195], [0.092, 0.077, 0.061], {}],      # Neues Rathaus, West- und Nordflügel: bräunlicher Sandstein mit dunkler Patina
	"SteinOcker": [[0.60, 0.41, 0.20], [0.42, 0.277, 0.130], [0.105, 0.080, 0.057], {"flut_farbe": Color(1.0, 0.90, 0.74)}],
	"SteinWeiss": [[0.765, 0.735, 0.66], [0.665, 0.632, 0.56], [0.30, 0.285, 0.25], {"flut_farbe": Color(1.0, 0.93, 0.82), "fuge": 0.0, "korn": 0.45, "ton": 0.0}],
	"Bossen": [[0.59, 0.49, 0.345], [0.41, 0.332, 0.232], [0.085, 0.076, 0.067], {"bosse": 0.055, "fuge": 0.012, "quader": [0.98, 0.46], "ton": 0.26, "rau": 0.94}],
	# roh gespaltene Bossen: jeder Stein liegt allein in einer Rasterzelle von sechs Metern, Fugen gibt es dadurch nur zwischen den Netzen
	"Bruch": [[0.56, 0.455, 0.315], [0.385, 0.305, 0.208], [0.080, 0.071, 0.062], {"bosse": 0.030, "fuge": 0.004, "quader": [6.0, 6.0], "ton": 0.30, "rau": 0.95}],
	"Biber": [[0.47, 0.165, 0.080], [0.355, 0.115, 0.058], [0.165, 0.070, 0.046], {"fuge": 0.006, "bosse": 0.010, "quader": [0.18, 0.155], "ton": 0.32, "rau": 0.88, "neu": 0.0}],
	"BiberNeu": [[0.56, 0.158, 0.068], [0.44, 0.115, 0.050], [0.24, 0.078, 0.045], {"fuge": 0.006, "bosse": 0.010, "quader": [0.18, 0.155], "ton": 0.26, "rau": 0.86, "neu": 0.0}],
	"BronzeBlau": [[0.125, 0.165, 0.165], [0.058, 0.078, 0.082], [0.026, 0.032, 0.034], {"fuge": 0.0, "korn": 0.2, "rau": 0.48, "metall": 0.35, "neu": 0.0}],
	"Putz": [[0.62, 0.57, 0.47], [0.50, 0.455, 0.37], [0.26, 0.235, 0.20], {"fuge": 0.0, "korn": 0.35, "ton": 0.0}],
	"PutzCreme": [[0.76, 0.655, 0.515], [0.655, 0.560, 0.435], [0.33, 0.29, 0.235], {"fuge": 0.0, "korn": 0.35, "ton": 0.0}],
	"Kies": [[0.50, 0.445, 0.355], [0.395, 0.352, 0.285], [0.215, 0.195, 0.165], {"fuge": 0.0, "korn": 1.6, "ton": 0.0, "rau": 0.96, "neu": 0.0}],
	"PutzQuader": [[0.76, 0.655, 0.515], [0.655, 0.560, 0.435], [0.33, 0.29, 0.235], {"fuge": 0.012, "bosse": 0.02, "quader": [1.15, 0.39], "korn": 0.35, "ton": 0.04, "neu": 0.0}],
	"PutzWeiss": [[0.80, 0.785, 0.735], [0.72, 0.70, 0.645], [0.36, 0.345, 0.31], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	# Anthrazitputz der Stallhofterrasse: Ausblühungen hellen ihn mit dem Alter auf, deshalb ist der dritte Ton der hellste
	"PutzDunkel": [[0.066, 0.072, 0.080], [0.048, 0.053, 0.060], [0.120, 0.124, 0.130], {"fuge": 0.0, "korn": 0.45, "ton": 0.0}],
	"PutzGrau": [[0.215, 0.218, 0.226], [0.165, 0.168, 0.175], [0.090, 0.090, 0.092], {"fuge": 0.0, "korn": 0.4, "ton": 0.0}],
	"Kupfer": [[0.31, 0.50, 0.42], [0.205, 0.375, 0.315], [0.075, 0.115, 0.098], {"fuge": 0.0, "falz": 0.62, "korn": 0.12, "rau": 0.6, "metall": 0.15, "neu": 0.0}],
	"PutzGelb": [[0.70, 0.60, 0.42], [0.60, 0.505, 0.345], [0.30, 0.255, 0.185], {"fuge": 0.0, "korn": 0.35, "ton": 0.0}],
	# Ockergelb des Coselpalais; die genutete Fassung zeichnet nur Lagerfugen (Steinbreite größer als jede Wand)
	"PutzCosel": [[0.82, 0.62, 0.275], [0.72, 0.535, 0.23], [0.42, 0.315, 0.155], {"fuge": 0.0, "korn": 0.35, "ton": 0.0}],
	"PutzCoselNut": [[0.82, 0.62, 0.275], [0.72, 0.535, 0.23], [0.42, 0.315, 0.155], {"fuge": 0.016, "schar": 0.0, "quader": [90.0, 0.42], "korn": 0.35, "ton": 0.0, "neu": 0.0}],
	"PutzTaube": [[0.40, 0.365, 0.33], [0.335, 0.305, 0.275], [0.20, 0.18, 0.165], {"fuge": 0.0, "korn": 0.35, "ton": 0.0}],
	"PutzLachs": [[0.75, 0.375, 0.205], [0.655, 0.32, 0.17], [0.37, 0.195, 0.115], {"fuge": 0.0, "korn": 0.35, "ton": 0.0}],
	"PutzGruen": [[0.49, 0.56, 0.355], [0.415, 0.475, 0.30], [0.24, 0.27, 0.18], {"fuge": 0.0, "korn": 0.35, "ton": 0.0}],
	"PutzHell": [[0.64, 0.615, 0.57], [0.55, 0.53, 0.49], [0.31, 0.30, 0.275], {"fuge": 0.0, "korn": 0.35, "ton": 0.0}],
	"PutzHellNut": [[0.64, 0.62, 0.58], [0.55, 0.535, 0.50], [0.31, 0.30, 0.28], {"fuge": 0.007, "schar": 0.0, "quader": [90.0, 0.39], "korn": 0.3, "ton": 0.0, "neu": 0.0}],
	"PutzFlieder": [[0.475, 0.41, 0.395], [0.40, 0.345, 0.33], [0.24, 0.205, 0.195], {"fuge": 0.0, "korn": 0.35, "ton": 0.0}],
	"PutzSalbei": [[0.60, 0.645, 0.53], [0.515, 0.555, 0.45], [0.30, 0.32, 0.265], {"fuge": 0.0, "korn": 0.35, "ton": 0.0}],
	"PutzBlaugrau": [[0.475, 0.53, 0.565], [0.405, 0.45, 0.48], [0.235, 0.26, 0.275], {"fuge": 0.0, "korn": 0.35, "ton": 0.0}],
	"PutzHimmel": [[0.50, 0.61, 0.735], [0.43, 0.525, 0.635], [0.25, 0.305, 0.365], {"fuge": 0.0, "korn": 0.35, "ton": 0.0}],
	"GranitDunkel": [[0.062, 0.062, 0.067], [0.045, 0.045, 0.049], [0.027, 0.027, 0.030], {"fuge": 0.005, "schar": 0.0, "quader": [2.2, 1.0], "korn": 0.5, "ton": 0.12, "rau": 0.62, "neu": 0.0}],
	# Kongresszentrum: helle Fertigteilkanten, Untersichten, Terrassenplatten und Stufen, grauer Dachkies
	"BetonWeiss": [[0.66, 0.645, 0.61], [0.56, 0.545, 0.51], [0.27, 0.262, 0.245], {"fuge": 0.0, "korn": 0.35, "ton": 0.0, "neu": 0.0}],
	"SoffitHell": [[0.63, 0.625, 0.60], [0.56, 0.555, 0.53], [0.32, 0.315, 0.30], {"fuge": 0.0, "korn": 0.15, "ton": 0.0, "neu": 0.0}],
	"PlattenTerrasse": [[0.47, 0.455, 0.43], [0.385, 0.372, 0.35], [0.20, 0.193, 0.182], {"fuge": 0.005, "schar": 0.0, "quader": [1.265, 0.80], "korn": 0.3, "ton": 0.05, "neu": 0.0}],
	"StufeGrau": [[0.48, 0.465, 0.435], [0.395, 0.38, 0.355], [0.20, 0.193, 0.18], {"fuge": 0.0, "korn": 0.4, "ton": 0.0, "neu": 0.0}],
	"Dachkies": [[0.40, 0.375, 0.33], [0.315, 0.295, 0.26], [0.17, 0.16, 0.142], {"fuge": 0.0, "korn": 1.6, "ton": 0.0, "rau": 0.96, "neu": 0.0}],
	"BetonHell": [[0.40, 0.39, 0.37], [0.32, 0.31, 0.295], [0.18, 0.175, 0.165], {"fuge": 0.0, "korn": 0.5, "ton": 0.0, "neu": 0.0}],
	"Fahrbahn": [[0.090, 0.090, 0.092], [0.070, 0.070, 0.072], [0.045, 0.045, 0.046], {"fuge": 0.0, "korn": 1.0, "ton": 0.0, "rau": 0.93, "neu": 0.0}],
	"BiberBlau": [[0.060, 0.088, 0.170], [0.042, 0.062, 0.122], [0.026, 0.036, 0.066], {"fuge": 0.006, "bosse": 0.010, "quader": [0.24, 0.30], "ton": 0.30, "rau": 0.42, "neu": 0.0}],
	"SteinMuschel": [[0.445, 0.395, 0.335], [0.365, 0.322, 0.270], [0.185, 0.165, 0.140], {"fuge": 0.004, "schar": 0.0, "quader": [1.90, 1.12], "korn": 0.45, "ton": 0.10, "neu": 0.0}],      # Deutsches Hygiene-Museum: graubrauner Muschelkalk in großen Platten
	"PutzMuseum": [[0.80, 0.80, 0.785], [0.71, 0.71, 0.69], [0.36, 0.355, 0.34], {"fuge": 0.0, "korn": 0.22, "ton": 0.0}],      # neutralweißer Glattputz, seit der Sanierung kaum verwittert
	# Palais im Großen Garten: Erdgeschoss aus gelbem, fleckigem Sandstein, darüber heller Stein, Kleinteile vom Regen geschwärzt
	"SteinPalaisUnten": [[0.66, 0.50, 0.30], [0.47, 0.35, 0.205], [0.10, 0.085, 0.068], {"quader": [1.2, 0.48], "ton": 0.36}],
	"SteinPalais": [[0.70, 0.635, 0.515], [0.52, 0.465, 0.375], [0.115, 0.105, 0.092], {"quader": [1.2, 0.48]}],
	"SteinRuss": [[0.215, 0.195, 0.168], [0.125, 0.113, 0.098], [0.045, 0.041, 0.037], {"fuge": 0.0, "neu": 0.0, "rau": 0.9}],
	"BlechPalais": [[0.21, 0.22, 0.225], [0.155, 0.163, 0.168], [0.09, 0.095, 0.10], {"fuge": 0.0, "falz": 0.62, "korn": 0.15, "rau": 0.6, "metall": 0.25, "neu": 0.0}],
	"PutzKavalier": [[0.80, 0.625, 0.345], [0.70, 0.54, 0.29], [0.42, 0.325, 0.19], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PutzSchiefer": [[0.085, 0.105, 0.130], [0.072, 0.088, 0.108], [0.045, 0.053, 0.063], {"fuge": 0.0, "korn": 0.22, "ton": 0.0}],      # blaugraue Rückwand der Pfeilerhalle
	"SteinPlatte": [[0.62, 0.55, 0.41], [0.52, 0.455, 0.33], [0.27, 0.24, 0.185], {"fuge": 0.004, "schar": 0.0, "quader": [1.45, 0.58], "korn": 0.4, "ton": 0.16, "neu": 0.0}],
	"PutzGraugruen": [[0.455, 0.465, 0.405], [0.39, 0.40, 0.345], [0.24, 0.24, 0.21], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PutzGreige": [[0.575, 0.570, 0.500], [0.49, 0.485, 0.425], [0.27, 0.265, 0.235], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"BiberBraun": [[0.225, 0.112, 0.080], [0.165, 0.080, 0.058], [0.085, 0.048, 0.038], {"fuge": 0.006, "bosse": 0.010, "quader": [0.18, 0.155], "ton": 0.28, "rau": 0.84, "neu": 0.0}],
	"PutzRosa": [[0.66, 0.475, 0.355], [0.57, 0.405, 0.30], [0.32, 0.235, 0.18], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PutzRosaHell": [[0.70, 0.525, 0.415], [0.61, 0.455, 0.355], [0.35, 0.265, 0.21], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PutzRosaDunkel": [[0.59, 0.395, 0.275], [0.51, 0.335, 0.23], [0.29, 0.20, 0.145], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PutzEis": [[0.64, 0.655, 0.665], [0.555, 0.565, 0.575], [0.32, 0.325, 0.33], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PutzRosaGrau": [[0.56, 0.475, 0.42], [0.48, 0.405, 0.355], [0.28, 0.24, 0.21], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PutzRot": [[0.615, 0.115, 0.060], [0.53, 0.098, 0.052], [0.30, 0.06, 0.035], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PutzOckerHell": [[0.680, 0.415, 0.245], [0.585, 0.355, 0.205], [0.335, 0.21, 0.13], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PutzOliv": [[0.475, 0.475, 0.335], [0.405, 0.405, 0.285], [0.25, 0.25, 0.18], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PutzSand": [[0.66, 0.585, 0.465], [0.57, 0.505, 0.40], [0.31, 0.28, 0.225], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PlattenGrau": [[0.315, 0.300, 0.295], [0.265, 0.252, 0.248], [0.155, 0.148, 0.145], {"fuge": 0.004, "schar": 0.0, "quader": [1.60, 0.72], "korn": 0.3, "ton": 0.05, "neu": 0.0}],
	"Travertin": [[0.365, 0.330, 0.285], [0.275, 0.248, 0.212], [0.120, 0.108, 0.094], {"fuge": 0.005, "schar": 0.0, "quader": [0.95, 0.62], "korn": 0.7, "ton": 0.42}],
	"Quarzit": [[0.225, 0.265, 0.235], [0.18, 0.215, 0.19], [0.105, 0.12, 0.108], {"fuge": 0.004, "schar": 0.0, "quader": [1.10, 0.62], "korn": 0.5, "ton": 0.22}],
	"Muschelgrau": [[0.215, 0.200, 0.178], [0.175, 0.162, 0.144], [0.095, 0.088, 0.080], {"fuge": 0.0, "korn": 0.6, "ton": 0.12}],
	"BiberGrau": [[0.155, 0.118, 0.100], [0.110, 0.083, 0.071], [0.058, 0.046, 0.041], {"fuge": 0.006, "bosse": 0.010, "quader": [0.18, 0.155], "ton": 0.26, "rau": 0.86, "neu": 0.0}],
	# Kurländer Palais: gebrochenes Weiß, auch für Gewände und Gesimse
	"PutzKur": [[0.80, 0.765, 0.680], [0.715, 0.675, 0.590], [0.40, 0.372, 0.318], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	# Landhaus: helles Ockergelb der Obergeschosse
	"PutzLand": [[0.80, 0.655, 0.385], [0.70, 0.565, 0.33], [0.42, 0.34, 0.21], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	# Taschenbergpalais: helles Gelb der Wände, Orange der Felder in den Achsen; die genuteten Fassungen zeichnen nur Lagerfugen
	"PutzTasch": [[0.80, 0.655, 0.375], [0.70, 0.565, 0.32], [0.42, 0.335, 0.20], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PutzTaschNut": [[0.80, 0.655, 0.375], [0.70, 0.565, 0.32], [0.42, 0.335, 0.20], {"fuge": 0.016, "schar": 0.0, "quader": [90.0, 0.42], "korn": 0.35, "ton": 0.0, "neu": 0.0}],
	# Gewandhaus: hellgelbe Flächen, ockerfarbene Fensterfelder, genutetes Erdgeschoss
	"PutzGewand": [[0.83, 0.72, 0.44], [0.73, 0.625, 0.375], [0.44, 0.375, 0.235], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PutzGewandFeld": [[0.75, 0.475, 0.150], [0.65, 0.405, 0.125], [0.38, 0.25, 0.10], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PutzGewandNut": [[0.82, 0.675, 0.41], [0.72, 0.585, 0.35], [0.43, 0.35, 0.22], {"fuge": 0.018, "schar": 0.0, "quader": [90.0, 0.40], "korn": 0.35, "ton": 0.0, "neu": 0.0}],
	"PutzOrange": [[0.78, 0.505, 0.265], [0.68, 0.43, 0.215], [0.40, 0.26, 0.145], {"fuge": 0.0, "korn": 0.3, "ton": 0.0}],
	"PutzOrangeNut": [[0.78, 0.505, 0.265], [0.68, 0.43, 0.215], [0.40, 0.26, 0.145], {"fuge": 0.016, "schar": 0.0, "quader": [90.0, 0.42], "korn": 0.35, "ton": 0.0, "neu": 0.0}],
	"Platten": [[0.42, 0.37, 0.295], [0.285, 0.25, 0.205], [0.135, 0.122, 0.105], {"fuge": 0.008, "quader": [1.05, 0.7], "rau": 0.92, "neu": 0.0}],
	"Gehweg": [[0.34, 0.32, 0.29], [0.235, 0.222, 0.205], [0.13, 0.124, 0.115], {"fuge": 0.008, "quader": [0.8, 0.8], "rau": 0.9, "neu": 0.0}],
	"MosaikHell": [[0.60, 0.565, 0.485], [0.44, 0.415, 0.355], [0.23, 0.215, 0.185], {"fuge": 0.007, "bosse": 0.008, "quader": [0.068, 0.060], "ton": 0.35, "rau": 0.88, "neu": 0.0}],
	"MosaikDunkel": [[0.115, 0.122, 0.128], [0.080, 0.085, 0.090], [0.045, 0.048, 0.050], {"fuge": 0.007, "bosse": 0.008, "quader": [0.068, 0.060], "ton": 0.3, "rau": 0.84, "neu": 0.0}],
	"MosaikRot": [[0.285, 0.150, 0.115], [0.205, 0.110, 0.086], [0.110, 0.062, 0.050], {"fuge": 0.007, "bosse": 0.008, "quader": [0.068, 0.060], "ton": 0.35, "rau": 0.86, "neu": 0.0}],
	"Pflaster": [[0.27, 0.262, 0.25], [0.165, 0.16, 0.153], [0.075, 0.073, 0.070], {"fuge": 0.007, "bosse": 0.018, "quader": [0.19, 0.155], "ton": 0.3, "rau": 0.86, "neu": 0.0}],
	"RoofMetal": [[0.21, 0.21, 0.20], [0.125, 0.125, 0.122], [0.065, 0.066, 0.066], {"fuge": 0.0, "falz": 0.62, "korn": 0.12, "rau": 0.52, "metall": 0.3, "neu": 0.0}],
	"Kuppel": [[0.150, 0.128, 0.108], [0.090, 0.078, 0.069], [0.042, 0.039, 0.037], {"fuge": 0.0, "korn": 0.15, "rau": 0.55, "metall": 0.25, "neu": 0.0}],
	# Italienisches Dörfchen: graugrünes Stehfalzdach, fast schwarze Blechkanten und Gauben, kleinteiliges rötliches Wegepflaster
	"KupferGruen": [[0.20, 0.46, 0.37], [0.115, 0.31, 0.245], [0.035, 0.065, 0.055], {"fuge": 0.0, "korn": 0.20, "rau": 0.6, "metall": 0.15, "neu": 0.0}],
	"GaubenHolz": [[0.30, 0.185, 0.115], [0.205, 0.125, 0.080], [0.095, 0.070, 0.052], {"fuge": 0.0, "korn": 0.30, "rau": 0.66, "neu": 0.0, "ton": 0.0}],
	"BlechGruen": [[0.265, 0.275, 0.238], [0.168, 0.178, 0.153], [0.085, 0.098, 0.084], {"fuge": 0.0, "korn": 0.12, "rau": 0.56, "metall": 0.25, "neu": 0.0}],
	"BlechDunkel": [[0.070, 0.062, 0.054], [0.046, 0.041, 0.037], [0.026, 0.024, 0.023], {"fuge": 0.0, "korn": 0.15, "rau": 0.55, "metall": 0.25, "neu": 0.0}],
	"Klinker": [[0.300, 0.232, 0.190], [0.205, 0.156, 0.130], [0.092, 0.076, 0.067], {"fuge": 0.006, "bosse": 0.010, "quader": [0.20, 0.105], "ton": 0.34, "rau": 0.88, "neu": 0.0}],
	"Blechdeck": [[0.33, 0.33, 0.32], [0.225, 0.225, 0.22], [0.12, 0.12, 0.118], {"fuge": 0.0, "falz": 1.0, "korn": 0.2, "rau": 0.82, "neu": 0.0}],
	"Bronze": [[0.105, 0.135, 0.112], [0.052, 0.060, 0.050], [0.024, 0.025, 0.022], {"fuge": 0.0, "korn": 0.2, "rau": 0.5, "metall": 0.35, "neu": 0.0}],
	"GranitHell": [[0.52, 0.49, 0.44], [0.40, 0.375, 0.335], [0.20, 0.19, 0.17], {"fuge": 0.0, "korn": 0.9, "ton": 0.1}],
	"GranitRosa": [[0.43, 0.250, 0.180], [0.33, 0.180, 0.128], [0.135, 0.085, 0.066], {"fuge": 0.0, "korn": 0.75, "ton": 0.10, "rau": 0.72}],
	"PutzLingner": [[0.60, 0.435, 0.235], [0.46, 0.310, 0.150], [0.21, 0.150, 0.095], {"fuge": 0.0, "korn": 0.45, "ton": 0.0}],
	"PutzRotFeld": [[0.36, 0.045, 0.034], [0.27, 0.032, 0.026], [0.13, 0.030, 0.024], {"fuge": 0.0, "korn": 0.35, "ton": 0.0}],
	"BohlenGrau": [[0.30, 0.225, 0.160], [0.205, 0.155, 0.112], [0.085, 0.070, 0.055], {"fuge": 0.006, "quader": [2.4, 0.145], "korn": 0.3, "rau": 0.8}],
	"Patina": [[0.150, 0.136, 0.118], [0.070, 0.064, 0.057], [0.028, 0.026, 0.024], {"fuge": 0.0, "neu": 0.0, "rau": 0.9}],
	"TuerHolz": [[0.300, 0.158, 0.078], [0.215, 0.108, 0.052], [0.100, 0.050, 0.027], {"fuge": 0.0, "korn": 0.3, "rau": 0.5, "neu": 0.0, "ton": 0.0}],
	"TuerDunkel": [[0.062, 0.056, 0.052], [0.040, 0.036, 0.034], [0.022, 0.020, 0.019], {"fuge": 0.0, "korn": 0.25, "rau": 0.5, "neu": 0.0, "ton": 0.0}],
	"ZinkDach": [[0.37, 0.39, 0.405], [0.265, 0.283, 0.298], [0.135, 0.145, 0.155], {"fuge": 0.0, "falz": 0.62, "korn": 0.12, "rau": 0.5, "metall": 0.25, "neu": 0.0}],
	"Fels": [[0.330, 0.262, 0.165], [0.165, 0.132, 0.090], [0.048, 0.042, 0.036], {"fuge": 0.0, "korn": 0.5, "neu": 0.0, "rau": 0.72}],     # nasse Felsblöcke am Delphinbrunnen
	"Schiefer": [[0.088, 0.092, 0.100], [0.056, 0.059, 0.065], [0.030, 0.032, 0.035], {"fuge": 0.006, "bosse": 0.008, "quader": [0.26, 0.17], "ton": 0.3, "rau": 0.62, "neu": 0.0}],
	"Ziegel": [[0.52, 0.27, 0.145], [0.40, 0.195, 0.105], [0.17, 0.095, 0.060], {"fuge": 0.010, "quader": [0.25, 0.077], "ton": 0.32, "rau": 0.9, "neu": 0.0}],
	"Tuer": [[0.17, 0.095, 0.052], [0.115, 0.062, 0.034], [0.055, 0.032, 0.020], {"fuge": 0.0, "korn": 0.3, "rau": 0.55, "neu": 0.0, "ton": 0.0}],
}

# Einfache Werkstoffe: [Farbe linear, Rauheit, Metall]
const GLATT := {
	"BlechBraun": [Color(0.110, 0.066, 0.056), 0.45, 0.35],
	"Rahmen": [Color(0.145, 0.062, 0.036), 0.48, 0.0],
	"RahmenGruen": [Color(0.150, 0.245, 0.195), 0.5, 0.0],
	"LadenGruen": [Color(0.200, 0.355, 0.250), 0.6, 0.0],
	"RahmenGrau": [Color(0.072, 0.086, 0.092), 0.42, 0.2],
	"RahmenOliv": [Color(0.200, 0.170, 0.100), 0.5, 0.0],
	"TuerOliv": [Color(0.250, 0.215, 0.135), 0.55, 0.0],
	"Screen": [Color(0.115, 0.112, 0.118), 0.85, 0.0],
	"FensterRot": [Color(0.205, 0.046, 0.036), 0.5, 0.0],
	"FensterOliv": [Color(0.180, 0.172, 0.125), 0.5, 0.0],
	"TuerRot": [Color(0.082, 0.020, 0.015), 0.5, 0.0],
	"BannerRot": [Color(0.245, 0.012, 0.030), 0.82, 0.0],
	"RohrBraun": [Color(0.085, 0.050, 0.034), 0.5, 0.2],
	"FensterBraun": [Color(0.055, 0.042, 0.034), 0.55, 0.0],
	"TuerGrau": [Color(0.120, 0.094, 0.082), 0.6, 0.0],
	"TuerBlau": [Color(0.022, 0.030, 0.062), 0.5, 0.0],
	"Rost": [Color(0.150, 0.155, 0.155), 0.6, 0.5],
	"SchriftBlau": [Color(0.020, 0.085, 0.420), 0.4, 0.0],
	"Feldlinie": [Color(0.42, 0.19, 0.07), 0.8, 0.0],
	"FlaggeSchwarz": [Color(0.022, 0.022, 0.024), 0.82, 0.0],
	"BannerGelb": [Color(0.70, 0.62, 0.045), 0.80, 0.0],
	"FlaggeGelb": [Color(0.78, 0.50, 0.03), 0.82, 0.0],
	"FlaggeWeiss": [Color(0.74, 0.74, 0.73), 0.82, 0.0],
	"FlaggeGruen": [Color(0.022, 0.215, 0.065), 0.82, 0.0],
	"MastWeiss": [Color(0.70, 0.71, 0.71), 0.40, 0.0],
	"LamelleTuerkis": [Color(0.075, 0.215, 0.215), 0.45, 0.0],
	"SprosseWeiss": [Color(0.74, 0.74, 0.72), 0.55, 0.0],
	"BluetenRot": [Color(0.46, 0.020, 0.018), 0.7, 0.0],
	"BluetenRosa": [Color(0.62, 0.115, 0.25), 0.7, 0.0],
	"SprosseHell": [Color(0.55, 0.53, 0.47), 0.6, 0.0],
	"Eisen": [Color(0.020, 0.021, 0.023), 0.55, 0.3],
	"EisenHell": [Color(0.200, 0.205, 0.205), 0.55, 0.3],
	"RostEisen": [Color(0.150, 0.060, 0.036), 0.62, 0.2],
	"Messing": [Color(0.50, 0.36, 0.13), 0.35, 0.8],
	"Zink": [Color(0.30, 0.315, 0.32), 0.45, 0.4],
	"Gold": [Color(0.72, 0.45, 0.12), 0.34, 0.75],
	"Edelstahl": [Color(0.46, 0.47, 0.48), 0.38, 0.75],
	"Wasser": [Color(0.030, 0.036, 0.026), 0.06, 0.0],
	"Gischt": [Color(0.72, 0.77, 0.80), 0.20, 0.0],
	"GranitRot": [Color(0.120, 0.072, 0.056), 0.42, 0.0],
	"Granit": [Color(0.235, 0.230, 0.225), 0.80, 0.0],
	"Schirm": [Color(0.78, 0.47, 0.035), 0.85, 0.0],
	"Ton": [Color(0.40, 0.165, 0.095), 0.88, 0.0],
	"Erde": [Color(0.045, 0.034, 0.026), 0.96, 0.0],
	"Rinde": [Color(0.15, 0.125, 0.10), 0.92, 0.0],
	"Laub": [Color(0.085, 0.115, 0.062), 0.62, 0.0],
	"SchirmGrau": [Color(0.40, 0.41, 0.42), 0.88, 0.0],
	"SchirmHell": [Color(0.66, 0.56, 0.40), 0.88, 0.0],
	"Milchglas": [Color(0.62, 0.62, 0.58), 0.25, 0.0],
	"GlasDach": [Color(0.10, 0.125, 0.135), 0.12, 0.0],
	"FassBlau": [Color(0.118, 0.268, 0.432), 0.62, 0.0],
	"GlasfeldRot": [Color(0.330, 0.055, 0.032), 0.16, 0.0],
	"GlasTafel": [Color(0.250, 0.365, 0.325), 0.14, 0.0],
	"GlasProfil": [Color(0.135, 0.200, 0.200), 0.22, 0.0],      # Ausstellungsflügel des Hygiene-Museums: mattes, graugrünes Glas
	"GlasGruen": [Color(0.010, 0.034, 0.030), 0.10, 0.0],
	"GlasMatt": [Color(0.42, 0.47, 0.47, 0.38), 0.35, 0.0],
	"GlasBrust": [Color(0.52, 0.60, 0.60, 0.20), 0.08, 0.0],
	# Kongresszentrum
	"AluDunkel": [Color(0.085, 0.090, 0.094), 0.45, 0.4],
	"BlechHell": [Color(0.50, 0.515, 0.52), 0.42, 0.25],
	"BlechLoch": [Color(0.30, 0.31, 0.315), 0.55, 0.3],
	"PaneelDunkel": [Color(0.026, 0.033, 0.036), 0.16, 0.0],
	"PaneelGruen": [Color(0.24, 0.33, 0.27), 0.20, 0.0],
	"PaneelTor": [Color(0.075, 0.090, 0.094), 0.35, 0.1],
	"RolloHell": [Color(0.43, 0.44, 0.415), 0.30, 0.0],
	"RolloSand": [Color(0.330, 0.300, 0.235), 0.15, 0.0],
	"BlechGrau": [Color(0.150, 0.155, 0.165), 0.45, 0.3],
	"RolloBlau": [Color(0.155, 0.190, 0.195), 0.14, 0.0],
	"RolloGruen": [Color(0.185, 0.245, 0.205), 0.16, 0.0],
	"LamelleBraun": [Color(0.090, 0.080, 0.074), 0.50, 0.3],
	"StuetzeGrau": [Color(0.27, 0.28, 0.285), 0.45, 0.1],
	"Solarglas": [Color(0.013, 0.018, 0.034), 0.16, 0.0],
	"Fuge": [Color(0.12, 0.118, 0.112), 0.9, 0.0],
	"AluHell": [Color(0.42, 0.43, 0.435), 0.40, 0.45],
	"Dachbahn": [Color(0.135, 0.135, 0.132), 0.93, 0.0],
	"BlechWeiss": [Color(0.55, 0.555, 0.55), 0.5, 0.1],
	"HolzLaerche": [Color(0.235, 0.120, 0.058), 0.7, 0.0],
	"GlasKuppel": [Color(0.40, 0.41, 0.375), 0.22, 0.0],
	"TafelBlau": [Color(0.012, 0.016, 0.028), 0.18, 0.0],
	"TafelRot": [Color(0.165, 0.078, 0.064), 0.25, 0.0],
	"Kuebel": [Color(0.050, 0.044, 0.038), 0.75, 0.0],
	"Rasen": [Color(0.075, 0.118, 0.030), 0.9, 0.0],
	"Agave": [Color(0.105, 0.175, 0.050), 0.45, 0.0],
}

static var _mats := {}
static var _verwittert: Array[ShaderMaterial] = []      # eigene Oberflächen für die Anstrahlung: abgeleitete Klassen dürfen gleichnamige Einträge in _mats ersetzen
static var _lock := Mutex.new()
static var _flut := -1.0


static func einbauen(tile: Tile, noise: Texture2D) -> void:
	## Nimmt die ersetzten Gebäude aus der Kachel und hängt die Modelle als eigenes Modul ein.
	var me := Altstadt.new()
	me.name = "Altstadt"
	var mitte := Tile.center_of(tile.e_km, tile.n_km)
	if _betroffen(mitte):
		me._karte_bereinigen(tile.city)
		me._gelaende(tile.terrain)
		me._pflanzen(tile.terrain, LINDEN, LINDEN_NETZE, "Kastenlinden")
		me._reben(tile.terrain, REBEN, "Reben")
	einbauen_liste(tile, noise, LIST, DIR, me)


static func einbauen_liste(tile: Tile, noise: Texture2D, liste: Array, ordner: String, modul: Altstadt) -> void:
	## Gemeinsamer Einbau für alle Stadtteile. modul = eigene Instanz des erbenden Skripts, liste wie LIST: file, x, y, z, yaw (Grad), name,
	## gids (ersetzte Gebäude oder Gebäudeteile), licht (Anteil heller Räume); wahlweise gruppe: Teile einer Gruppe erscheinen nur zusammen.
	## Netznamen im Modell: haupt_, nah_, fern_, fig_, grob_0 (Fernstufe), weit_0 (ab WEITSTUFE_AB), kollision_
	var fehlt := {}
	for e in liste:
		if not ResourceLoader.exists(ordner + String(e["file"])):
			fehlt[e.get("gruppe", e["file"])] = true
	var weg := {}
	for e in liste:
		if not fehlt.has(e.get("gruppe", e["file"])):
			for g in e["gids"]:
				weg[g] = true
	# gids nennt ganze Häuser (gid) oder einzelne Gebäudeteile (id), etwa am Rathaus, dessen Turm stehen bleibt
	var entfallen := {}
	var steht := {}
	var rest := []
	for b in tile.city["buildings"]:
		var gid := str(b.get("gid", ""))
		if weg.has(gid) or weg.has(str(b.get("id", ""))):
			entfallen[gid] = true
			entfallen[str(b.get("id", ""))] = true       # manche Läden nennen den Gebäudeteil statt des Hauses
		else:
			steht[gid] = true
			rest.append(b)
	tile.city["buildings"] = rest
	# Ladenschilder und Markisen der ersetzten Häuser entfallen: Sie säßen quer über Gewänden und Schmuck der Modelle
	for s in (tile.city.get("life", {}) as Dictionary).get("shops", []):
		var haus := str(s[0])
		if weg.has(haus) or (entfallen.has(haus) and not steht.has(haus)):
			s[8] = ""
			s[9] = "other"
			s[10] = 0
	tile._mods.append(modul)
	var mitte := Tile.center_of(tile.e_km, tile.n_km)
	for e in liste:
		var innen: bool = absf(float(e["x"]) - mitte.x) <= Tile.SIZE * 0.5 and absf(float(e["z"]) - mitte.y) <= Tile.SIZE * 0.5
		if innen and not fehlt.has(e.get("gruppe", e["file"])) and not World.quitting:
			_materialien(noise)
			modul._setzen(e, ordner)


static func _betroffen(mitte: Vector2) -> bool:
	var r := Rect2(mitte - Vector2.ONE * Tile.SIZE * 0.5, Vector2.ONE * Tile.SIZE)
	for f in GELAENDE["flaechen"]:
		for q in f["poly"]:
			if r.has_point(Vector2(q[0], q[1])):
				return true
	for q in GELAENDE.get("kappen", []):
		if r.has_point(Vector2(q[0] + 0.5, q[1] + 0.5)):
			return true
	return false


func _karte_bereinigen(city: Dictionary) -> void:
	var passt := func(pts: Array, liste: Array) -> bool:
		for q in liste:
			if Vector2(pts[0][0], pts[0][1]).distance_to(Vector2(q[0], q[1])) < 0.4:
				return true
		return false
	city["barriers"] = (city.get("barriers", []) as Array).filter(func(b) -> bool: return not passt.call(b["pts"], WEG_MAUERN))
	for b in city["barriers"]:
		for q in MAUERN_KUERZEN:
			if passt.call(b["pts"], [q[0]]):
				b["pts"] = (b["pts"] as Array).slice(q[1])
	for q in MAUERN_LUECKEN:
		for b in (city["barriers"] as Array).duplicate():
			if not passt.call(b["pts"], [q[0]]):
				continue
			var vorn: Array = (b["pts"] as Array).slice(0, int(q[1]) + 1) + ([q[2]] if not (q[2] as Array).is_empty() else [])
			var hinten: Array = ([q[3]] if not (q[3] as Array).is_empty() else []) + (b["pts"] as Array).slice(int(q[1]) + 1)
			city["barriers"].erase(b)
			for teil: Array in ([] if (q[2] as Array).is_empty() else [vorn]) + ([] if (q[3] as Array).is_empty() else [hinten]):
				var n: Dictionary = (b as Dictionary).duplicate()
				n["pts"] = teil.duplicate(true)
				city["barriers"].append(n)
	city["steps"] = (city.get("steps", []) as Array).filter(func(b) -> bool: return not passt.call(b["pts"], WEG_TREPPEN))
	for b in city["steps"]:
		for q in TREPPEN_ANFANG:
			if passt.call(b["pts"], [q[0]]):
				b["pts"][0] = (q[1] as Array).duplicate()
	city["trees"] = (city.get("trees", []) as Array).filter(func(b) -> bool: return not WEG_BAEUME.has_point(Vector2(b[0], b[1])) and not passt.call([[b[0], b[1]]], WEG_BAEUME_ORTE))
	for k in ["trees", "lamps", "signals", "props", "parked"]:
		city[k] = (city.get(k, []) as Array).filter(func(b) -> bool: return not passt.call([[b[0], b[1]]], WEG_OBJEKTE))
	for w in city.get("water", []):
		for b in BECKEN:
			if Vector2(w["rings"][0][0][0], w["rings"][0][0][1]).distance_to(Vector2(b[0], b[1])) < 0.4:
				w["level"] = b[2]
				if b.size() > 3:             # Umriss des Beckens nach dem Modell statt nach der Karte
					w["rings"] = [b[3]]
					w["tris"] = _dreiecke(b[3])      # die Dreiecke der Karte gelten nur für deren Umriss
	city["roads"] = (city.get("roads", []) as Array).filter(func(r) -> bool: return not WEG_STRASSEN.has(int(r["id"])))
	for r in city.get("roads", []):
		if int(r["id"]) == GASSE_OHNE_LINIE:         # schmaleres Fahrband: roads.gd malt dann keine Mittellinie
			r["pl"] = 0.35
			r["pr"] = 0.35
		if STRASSEN.has(int(r["id"])):
			var y: Array = STRASSEN[int(r["id"])]
			for i in mini(y.size(), (r["pts"] as Array).size()):
				r["pts"][i][2] = y[i]
	# Bänke und Körbe, die in einer Durchfahrt stünden: Sie hingen auf halber Höhe in der Böschung
	city["props"] = (city.get("props", []) as Array).filter(func(b) -> bool: return not _im_gang(Vector2(b[0], b[1])))
	var life: Dictionary = city.get("life", {})
	if life.has("furniture"):
		life["furniture"] = (life["furniture"] as Array).filter(func(b) -> bool:
			var p := Vector2(b[1], b[2])
			var bauzaun := String(b[0]) in ["construction_fence", "traffic_cone"] and WEG_BAUZAUN.any(func(r: Rect2) -> bool: return r.has_point(p))
			return not (bauzaun or _im_gang(p) or passt.call([[p.x, p.y]], WEG_OBJEKTE)))
	if life.has("signs"):
		life["signs"] = (life["signs"] as Array).filter(func(b) -> bool: return not passt.call([[b[2], b[3]]], WEG_OBJEKTE))
	if life.has("litter"):
		life["litter"] = (life["litter"] as Array).filter(func(b) -> bool: return not _im_gang(Vector2(b[1], b[2])))
	if life.has("monuments"):
		life["monuments"] = (life["monuments"] as Array).filter(func(m) -> bool: return not (String(m[5]) in WEG_DENKMAL or passt.call([[m[1], m[2]]], WEG_DENKMAL_ORTE)))


static func _dreiecke(ring: Array) -> Array:
	## Dreiecke eines einfachen Umrisses im Umlaufsinn der Kartendaten (von oben gesehen im Uhrzeigersinn, x Ost, z Süd)
	var pts := PackedVector2Array()
	for q in ring:
		pts.append(Vector2(q[0], q[1]))
	var ix := Geometry2D.triangulate_polygon(pts)
	for i in range(0, ix.size(), 3):
		if (pts[ix[i + 1]] - pts[ix[i]]).cross(pts[ix[i + 2]] - pts[ix[i]]) < 0.0:
			var k := ix[i + 1]
			ix[i + 1] = ix[i + 2]
			ix[i + 2] = k
	return Array(ix)


static func _im_gang(p: Vector2) -> bool:
	for g in GELAENDE["gaenge"]:
		var a := Vector2(g["a"][0], g["a"][1])
		var b := Vector2(g["b"][0], g["b"][1])
		var t := (b - a).normalized()
		var s := (p - a).dot(t)
		if s > -0.8 and s < a.distance_to(b) + 0.8 and absf((p - a).cross(t)) < float(g["breite"]) * 0.5 + 1.0:
			return true
	return false


# --- Gelände ---------------------------------------------------------------------------------------------------
# Sichtbares Raster vor dem Straßenbau (Kachel-Thread), Kollisionsraster beim Einhängen: Dessen Datei liest terrain.gd erst
# in set_roads, die fertigen Felder hängen dann als TerrainBody_* unter dem Gelände.

var _terrain: Terrain


func _gelaende(t: Terrain) -> void:
	_terrain = t
	var h := t.heights
	t.heights = PackedFloat32Array()             # einzige Referenz, sonst kopiert jeder Schreibzugriff 16 MB
	h = _anpassen(h, t.grid_w, t.grid_w, t.center.x - t.world_size * 0.5, t.center.y - t.world_size * 0.5, 0.5)
	t.heights = h
	var feld := Rect2(t.center - Vector2.ONE * t.world_size * 0.5, Vector2.ONE * t.world_size)
	if (GELAENDE["gaenge"] as Array).any(func(g) -> bool: return feld.has_point(Vector2(g["a"][0], g["a"][1])) or feld.has_point(Vector2(g["b"][0], g["b"][1]))):
		t.set_tunnel_mask(_gangmaske(t))
	if BECKEN.any(func(b) -> bool: return feld.has_point(Vector2(b[0], b[1]))):
		_ohne_wassergraben(t)


static func _ohne_wassergraben(t: Terrain) -> void:
	## Der Geländeshader senkt den Boden unter Wasserflächen um 2,4 m ab. Seine Maske ist gröber als die Zierbecken: Rund um den
	## gemauerten Rand entstand ein Graben, über dem die Grasbüschel schwebten. Die Becken der Terrasse haben im Modell einen eigenen Boden.
	var alt := "float wmask = textureLod(splat1, huv, 0.0).a;"
	var code: String = t.material.shader.code
	if not code.contains(alt):
		push_warning("Altstadt: Wassermaske im Geländeshader nicht gefunden")
		return
	var neu := alt
	for b in BECKEN:
		var r := Rect2(Vector2(b[0], b[1]), Vector2.ZERO)
		for q in (b[3] if b.size() > 3 else []):
			r = r.expand(Vector2(q[0], q[1]))
		r = r.grow(5.0 if b.size() > 3 else 16.0)
		var m := r.get_center()
		var h := r.size * 0.5
		neu += "\n\t\tif (abs(wp.x - %.2f) < %.2f && abs(wp.z - %.2f) < %.2f) { wmask = 0.0; }" % [m.x, h.x, m.y, h.y]
	var sh := WERKSTOFF_VORRAT.eigener(code.replace(alt, neu))
	var werte := {}
	for u in RenderUtil.uniformnamen(code):         # nicht get_shader_uniform_list(): Die Abfrage wartet im Kachelfaden auf den Hauptfaden
		werte[u] = t.material.get_shader_parameter(u)
	t.material.shader = sh
	for k in werte:
		if werte[k] != null:
			t.material.set_shader_parameter(k, werte[k])


var _geformt := false


func boden_formen() -> void:
	## Kollisionsraster unter Terrassen und Durchfahrten anpassen. Ruft der Kachelfaden am Ende des Baus auf (tile.gd): Beim Einhängen
	## hielt die Rechnung das Bild bis 42 ms an
	if _terrain == null or _geformt:
		return
	_geformt = true
	# Umrisse je Ortsteil (250-m-Felder): Altstadt und Elbhang liegen vier Kilometer auseinander
	var orte := {}
	var merke := func(x: float, z: float) -> void:
		var k := Vector2i(floori(x / 250.0), floori(z / 250.0))
		orte[k] = (orte[k] as Rect2).expand(Vector2(x, z)) if orte.has(k) else Rect2(Vector2(x, z), Vector2.ZERO)
	for f in GELAENDE["flaechen"]:
		for q in f["poly"]:
			merke.call(q[0], q[1])
	for q in GELAENDE.get("kappen", []):
		merke.call(q[0], q[1])
	for m in GELAENDE["mauern"]:
		for i in (m["linie"] as Array).size() - 1:
			var a := Vector2(m["linie"][i][0], m["linie"][i][1])
			var b := Vector2(m["linie"][i + 1][0], m["linie"][i + 1][1])
			for j in 9:
				merke.call(a.lerp(b, j / 8.0).x, a.lerp(b, j / 8.0).y)
	for n in _terrain.get_children():
		var bd := n as StaticBody3D
		if bd == null or not String(bd.name).begins_with("TerrainBody_"):
			continue
		var sh := (bd.get_child(0) as CollisionShape3D).shape as HeightMapShape3D
		var w := sh.map_width
		var ecke := Vector2(bd.position.x, bd.position.z) - Vector2.ONE * float(w - 1) * 0.5
		var platz := Rect2(ecke, Vector2.ONE * float(w - 1)).grow(6.0)
		if orte.values().any(func(u: Rect2) -> bool: return platz.intersects(u, true)):
			sh.map_data = _gaenge_absenken(_anpassen(sh.map_data, w, sh.map_depth, ecke.x, ecke.y, 0.0), w, sh.map_depth, ecke)


func _enter_tree() -> void:
	if _terrain == null:
		return
	boden_formen()
	var reg := []
	for g in GELAENDE["gaenge"]:
		reg.append([Vector2(g["a"][0], g["a"][1]), Vector2(g["b"][0], g["b"][1]), float(g["breite"]) * 0.5, float(g["a"][2]), float(g["b"][2])])
	if not reg.is_empty():
		Tunnels._registry[get_instance_id()] = reg
		Tunnels._rebuild_grid()


func _exit_tree() -> void:
	if Tunnels._registry.erase(get_instance_id()):
		Tunnels._rebuild_grid()


func _reben(t: Terrain, w: Dictionary, titel: String) -> void:
	## Rebzeilen quer zum Hang aus gleichen Stücken, jedes folgt der Neigung des Geländes. Felder von rund 15 m Länge halten die
	## Sichtweiten der drei Stufen klein, aus der Ferne steht das Modell lingner_wein mit Laubbändern dafür.
	var o := Vector2(w["ursprung"][0], w["ursprung"][1])
	var pfad := DIR + "rebe.glb"
	if absf(o.x - t.center.x) > Tile.SIZE * 0.5 or absf(o.y - t.center.y) > Tile.SIZE * 0.5 or not ResourceLoader.exists(pfad):
		return
	var a := deg_to_rad(float(w["winkel"]))
	var e := Vector2(cos(a), sin(a))
	var f := Vector2(-sin(a), cos(a))
	var lang := float(w["stueck"])
	var felder := {}
	var nr := 0
	for s_nr in (w["streifen"] as Array).size():
		var s: Dictionary = w["streifen"][s_nr]
		var q0 := float(s["quer"][0])
		var reihen := roundi((float(s["quer"][1]) - q0) / float(w["abstand"]))
		for r in reihen + 1:
			var q := lerpf(q0, float(s["quer"][1]), float(r) / maxi(reihen, 1))
			for ab in s["laengs"]:
				var von := float(ab[0])
				var bis := float(ab[1]) + float(ab[2]) * (q - q0)
				var n := maxi(1, floori((bis - von) / lang))
				var teil := (bis - von) / n
				for i in n:
					nr += 1
					var m := von + (i + 0.5) * teil
					var p0 := o + e * (m - teil * 0.5) + f * q
					var p1 := o + e * (m + teil * 0.5) + f * q
					var y0 := t.height_at(p0.x, p0.y)
					var y1 := t.height_at(p1.x, p1.y)
					var bx := Vector3(p1.x - p0.x, y1 - y0, p1.y - p0.y) / lang
					var bz := Vector3(f.x, 0.0, f.y)
					# jedes zweite Stück steht andersherum, damit sich das Laub nicht sichtbar wiederholt
					if TreeModels.hash01(nr, 3.1) > 0.5:
						bx = -bx
						bz = -bz
					var hoch := 0.93 + 0.13 * TreeModels.hash01(nr, 7.7)
					var feld := Vector2i(s_nr, floori(m / 15.0))
					if not felder.has(feld):
						felder[feld] = []
					(felder[feld] as Array).append(Transform3D(Basis(bx, Vector3.UP * hoch, bz), Vector3((p0.x + p1.x) * 0.5, (y0 + y1) * 0.5, (p0.y + p1.y) * 0.5)))
	var wurzel := (load(pfad) as PackedScene).instantiate()
	for l in 3:
		var netz := (wurzel.get_node("L%d" % l) as MeshInstance3D).mesh
		for feld in felder:
			var orte: Array = felder[feld]
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = netz
			mm.instance_count = orte.size()
			for n in orte.size():
				mm.set_instance_transform(n, orte[n])
			var mi := MultiMeshInstance3D.new()
			mi.name = "%s_%d_%d_%d" % [titel, feld.x, feld.y + 20, l]
			mi.multimesh = mm
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			# Überblendung im Shader bei 16 und 42 m je Rebstück, dazu der halbe Durchmesser des Feldes
			mi.visibility_range_end = [30.0, 56.0, 250.0][l]
			mi.material_override = TreeModels.shrub_material(l)
			add_child(mi)
	wurzel.free()


func _pflanzen(t: Terrain, gitter: Dictionary, netze: Array, titel: String) -> void:
	## Geschnittene Bäume im Raster, mit dem Baumshader des Spiels. Die Strauch-Kette (drei Stufen, die gröbste ohne Ende) passt, weil der
	## Fernbaum-Atlas keine geschnittenen Kronen kennt.
	var o := Vector2(gitter["ursprung"][0], gitter["ursprung"][1])
	var a := deg_to_rad(float(gitter["winkel"][0]))
	var e := Vector2(cos(a), sin(a))
	var f := Vector2(-sin(a), cos(a))
	# beide Nachbarkacheln rufen hier an, gepflanzt wird nur in der eigenen
	if absf(o.x - t.center.x) > Tile.SIZE * 0.5 or absf(o.y - t.center.y) > Tile.SIZE * 0.5:
		return
	var orte: Array = [[], []]
	var platz := PackedVector2Array()
	for u in gitter["laengs"]:
		for v in gitter["quer"]:
			platz.append(o + e * float(u) + f * float(v))
	for q in gitter.get("orte", []):
		platz.append(Vector2(q[0], q[1]))
	for i in platz.size():
		var p := platz[i]
		# Vierteldrehungen: die Schnittflächen bleiben parallel zur Mauer
		var b := Basis(Vector3.UP, -a + PI * 0.5 * float((i * 7) % 4)).scaled(Vector3(1.0, 1.0 + 0.02 * float((i * 5) % 3 - 1), 1.0))
		(orte[(i * 3 + i / 4) % 2] as Array).append(Transform3D(b, Vector3(p.x, t.height_at(p.x, p.y) - 0.02, p.y)))
	for k in 2:
		var pfad: String = DIR + netze[k] + ".glb"
		if not ResourceLoader.exists(pfad):
			return
		var wurzel := (load(pfad) as PackedScene).instantiate()
		for l in 3:
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = (wurzel.get_node("L%d" % l) as MeshInstance3D).mesh
			mm.instance_count = (orte[k] as Array).size()
			for n in mm.instance_count:
				mm.set_instance_transform(n, orte[k][n])
			var mi := MultiMeshInstance3D.new()
			mi.name = "%s_%d_%d" % [titel, k, l]
			mi.multimesh = mm
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			mi.visibility_range_end = [60.0, 90.0, 1500.0][l]
			# schon hier und nicht erst in _enter_tree: Der World-Manager hängt die Kinder später und einzeln ein
			mi.material_override = TreeModels.shrub_material(l)
			add_child(mi)
		wurzel.free()


static func _lies(h: PackedFloat32Array, w: int, d: int, x: float, z: float) -> float:
	## bilinear in Rasterkoordinaten
	var c := clampf(x, 0.0, w - 1.001)
	var r := clampf(z, 0.0, d - 1.001)
	var i := int(r) * w + int(c)
	return lerpf(lerpf(h[i], h[i + 1], c - int(c)), lerpf(h[i + w], h[i + w + 1], c - int(c)), r - int(r))


static func _anpassen(h: PackedFloat32Array, w: int, d: int, ox: float, oz: float, o: float) -> PackedFloat32Array:
	## Flächen und Mauern aus GELAENDE in ein Raster mit w x d Punkten schreiben; o = Lage des Punkts in der Zelle
	for f in GELAENDE["flaechen"]:
		var poly := PackedVector2Array()
		var bb := Rect2(Vector2(f["poly"][0][0], f["poly"][0][1]), Vector2.ZERO)
		for q in f["poly"]:
			poly.append(Vector2(q[0], q[1]))
			bb = bb.expand(Vector2(q[0], q[1]))
		var a := Vector2(f["achse"][0][0], f["achse"][0][1])
		var ab := Vector2(f["achse"][1][0], f["achse"][1][1]) - a
		for z in range(maxi(0, floori(bb.position.y - oz)), mini(d, ceili(bb.end.y - oz) + 1)):
			for x in range(maxi(0, floori(bb.position.x - ox)), mini(w, ceili(bb.end.x - ox) + 1)):
				var p := Vector2(ox + x + o, oz + z + o)
				if Geometry2D.is_point_in_polygon(p, poly):
					h[z * w + x] = lerpf(float(f["y"][0]), float(f["y"][1]), clampf((p - a).dot(ab) / ab.length_squared(), 0.0, 1.0))
	for m in GELAENDE["mauern"]:
		var li: Array = m["linie"]
		var hinten := float(m.get("hinten", 4.5))    # so weit hinter der Mauer wird die obere Höhe abgelesen
		var vorn := float(m.get("vorn", 5.0))        # und so weit davor die untere
		var hoch := {}
		var tief := {}
		for k in li.size() - 1:
			var a := Vector2(li[k][0], li[k][1])
			var b := Vector2(li[k + 1][0], li[k + 1][1])
			var l := a.distance_to(b)
			var t := (b - a) / l
			var n := Vector2(-t.y, t.x)
			var bb := Rect2(a, Vector2.ZERO).expand(b).grow(4.5)
			for z in range(maxi(0, floori(bb.position.y - oz)), mini(d, ceili(bb.end.y - oz) + 1)):
				for x in range(maxi(0, floori(bb.position.x - ox)), mini(w, ceili(bb.end.x - ox) + 1)):
					var p := Vector2(ox + x + o, oz + z + o) - a
					var s := p.dot(t)
					var q := p.dot(n)
					if s < -0.5 or s > l + 0.5 or q <= -3.6 or q >= 4.0:
						continue
					var i := z * w + x
					var fuss := a + t * clampf(s, 0.0, l) + n * (vorn if q > -1.45 else -hinten) - Vector2(ox + o, oz + o)
					var y := _lies(h, w, d, fuss.x, fuss.y)
					if q > -1.45:
						tief[i] = minf(tief.get(i, h[i]), y)
					else:
						hoch[i] = maxf(hoch.get(i, h[i]), y)
		# Das Kappen gewinnt: an ausspringenden Ecken liegt eine Zelle hinter der einen und dicht an der anderen Mauer
		for i: int in hoch:
			h[i] = hoch[i]
		for i: int in tief:
			h[i] = tief[i]
	return _kappen(h, w, d, ox, oz, o)


static func _kappen(h: PackedFloat32Array, w: int, d: int, ox: float, oz: float, o: float) -> PackedFloat32Array:
	## Gelände unter Stufen und Belägen der Modelle halten, nur absenkend. Die Liste nennt Zellen des sichtbaren Rasters, dessen
	## Punkte in der Zellmitte liegen. Das Kollisionsraster hat seine Punkte auf den Zellecken, dort sinken alle vier.
	var n := 1 if o > 0.0 else 2
	for q in GELAENDE.get("kappen", []):
		var x := roundi(q[0] - ox)
		var z := roundi(q[1] - oz)
		for i in n:
			for j in n:
				if x + i >= 0 and x + i < w and z + j >= 0 and z + j < d:
					h[(z + j) * w + x + i] = minf(h[(z + j) * w + x + i], q[2] * 0.01)
	return h


static func nachkappen(t: Terrain) -> void:
	## Für Schritte, die das sichtbare Gelände erst nach einbauen() ändern (Wegkanten in Terrain.set_roads)
	if not _betroffen(t.center):
		return
	var h := t.heights
	t.heights = PackedFloat32Array()             # einzige Referenz, siehe _gelaende
	t.heights = _kappen(h, t.grid_w, t.grid_w, t.center.x - t.world_size * 0.5, t.center.y - t.world_size * 0.5, 0.5)


static func _gaenge_absenken(h: PackedFloat32Array, w: int, d: int, ecke: Vector2) -> PackedFloat32Array:
	## Fahrbahn der Durchfahrten: nur im Kollisionsraster. Sichtbar bleibt oben die Terrasse (Fußgänger lesen ihre Höhe
	## dort), der Geländeshader blendet den Hang im Lichtraum aus; den Deckel über dem Gang bringt das Modell mit.
	for g in GELAENDE["gaenge"]:
		var a := Vector2(g["a"][0], g["a"][1])
		var b := Vector2(g["b"][0], g["b"][1])
		var l := a.distance_to(b)
		var t := (b - a) / l
		var hb := float(g["breite"]) * 0.5 + 0.8
		var bb := Rect2(a, Vector2.ZERO).expand(b).grow(hb + 1.0)
		for z in range(maxi(0, floori(bb.position.y - ecke.y)), mini(d, ceili(bb.end.y - ecke.y) + 1)):
			for x in range(maxi(0, floori(bb.position.x - ecke.x)), mini(w, ceili(bb.end.x - ecke.x) + 1)):
				var p := ecke + Vector2(x, z) - a
				var s := p.dot(t)
				if s > -1.0 and s < l + 1.0 and absf(p.cross(t)) < hb:
					h[z * w + x] = minf(h[z * w + x], lerpf(float(g["a"][2]), float(g["b"][2]), clampf(s / l, 0.0, 1.0)))
	return h


static func _gangmaske(t: Terrain) -> Image:
	## 1 m je Bildpunkt: R = Unterkante des ausgeblendeten Fensters + 3 m, G = 1 im Gang. Das Fenster (GANG_LICHT hoch) reicht
	## vom Fahrbahnbelag bis knapp unter die Terrassenfläche.
	var w := t.grid_w
	var img := Image.create(w, w, false, Image.FORMAT_RGH)
	var ox := t.center.x - t.world_size * 0.5
	var oz := t.center.y - t.world_size * 0.5
	for g in GELAENDE["gaenge"]:
		if g.get("offen", false):
			continue
		var a := Vector2(g["a"][0], g["a"][1])
		var b := Vector2(g["b"][0], g["b"][1])
		var l := a.distance_to(b)
		var dir := (b - a) / l
		var hb := float(g["breite"]) * 0.5 + 0.6
		var bb := Rect2(a, Vector2.ZERO).expand(b).grow(hb + 4.0)
		for z in range(maxi(0, int(bb.position.y - oz)), mini(w, int(bb.end.y - oz) + 1)):
			for x in range(maxi(0, int(bb.position.x - ox)), mini(w, int(bb.end.x - ox) + 1)):
				var p := Vector2(ox + x + 0.5, oz + z + 0.5) - a
				var s := p.dot(dir)
				if s < -3.0 or s > l + 3.0 or absf(p.cross(dir)) > hb + 2.0:
					continue
				# Unterkante knapp unter der Sohle des Modells: Ein höheres Fenster ließe den Fuß der Böschung als Grat aus
				# dem Pflaster ragen. Vor den Portalen liegt nur ebenes Gelände, dort wird nichts ausgeblendet
				var y := lerpf(float(g["a"][2]), float(g["b"][2]), clampf(s / l, 0.0, 1.0))
				var drin := absf(p.cross(dir)) < hb and s > -float(g.get("vor", 0.0)) and s < l + float(g.get("nach", 0.0))
				img.set_pixel(x, z, Color(minf(y + 2.95, float(g["decke"]) - GANG_LICHT), 1.0 if drin else 0.0, 0.0))
	for f in GELAENDE["loecher"]:
		var poly := PackedVector2Array()
		var bb := Rect2(Vector2(f["poly"][0][0], f["poly"][0][1]), Vector2.ZERO)
		for q in f["poly"]:
			poly.append(Vector2(q[0], q[1]))
			bb = bb.expand(Vector2(q[0], q[1]))
		bb = bb.grow(3.0)
		var r := float(f["y"]) + 3.0
		for z in range(maxi(0, int(bb.position.y - oz)), mini(w, int(bb.end.y - oz) + 1)):
			for x in range(maxi(0, int(bb.position.x - ox)), mini(w, int(bb.end.x - ox) + 1)):
				if img.get_pixel(x, z).g > 0.0:
					continue
				# Abstand zum Rand statt ja/nein: Zwischen den Bildpunkten gemittelt ergibt das auch an schrägen Kanten eine gerade Linie
				var p := Vector2(ox + x + 0.5, oz + z + 0.5)
				var rand := INF
				for i in poly.size():
					rand = minf(rand, p.distance_to(Geometry2D.get_closest_point_to_segment(p, poly[i], poly[(i + 1) % poly.size()])))
				img.set_pixel(x, z, Color(r, clampf(0.5 + (rand if Geometry2D.is_point_in_polygon(p, poly) else -rand) * 0.5, 0.0, 1.0), 0.0))
	return img


func _setzen(e: Dictionary, ordner := DIR) -> void:
	## Knotennamen steuern Sichtweite und Rolle (siehe tools/blender/landmarks/build.py)
	var root := (load(ordner + String(e["file"])) as PackedScene).instantiate() as Node3D
	root.position = Vector3(float(e["x"]), float(e["y"]), float(e["z"]))
	root.rotation.y = deg_to_rad(float(e["yaw"]))
	root.name = String(e["name"])
	var grob: MeshInstance3D = null
	var weit: MeshInstance3D = null
	var teile: Array[GeometryInstance3D] = []
	var figuren: Array[MeshInstance3D] = []
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		var nm := String(mi.name)
		if nm.begins_with("grob"):
			grob = mi
		elif nm.begins_with("weit"):
			weit = mi
		elif nm.begins_with("fig"):
			figuren.append(mi)
		elif not nm.begins_with("kollision"):
			teile.append(mi)
		if nm.begins_with("kollision"):
			var body := StaticBody3D.new()
			body.collision_layer = 1
			body.transform = root.transform
			var cs := CollisionShape3D.new()
			var sh := ConcavePolygonShape3D.new()
			sh.backface_collision = true
			sh.set_faces(Ladetakt.flaechen(mi.mesh))
			cs.shape = sh
			body.add_child(cs)
			add_child(body)
			mi.get_parent().remove_child(mi)
			mi.free()
			continue
		mi.visibility_range_end = WEITE
		if nm.begins_with("nah"):
			mi.visibility_range_end = NAH_WEITE
		elif nm.begins_with("fern"):
			mi.visibility_range_begin = NAH_WEITE
		elif nm.begins_with("fig"):
			# Figuren verschwinden, wenn sie nur noch zwei, drei Bildpunkte hoch wären
			mi.visibility_range_end = clampf(mi.scale.y * 520.0, 260.0, 1800.0)
		if not nm.begins_with("haupt"):
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i)
			var mn := String(m.resource_name) if m != null else ""
			if mn == "GlasHaus":
				mi.set_surface_override_material(i, _glas(float(e.get("licht", 1.0))))
			elif _mats.has(mn):
				mi.set_surface_override_material(i, _mats[mn])
	teile.append_array(_buendeln(root, figuren))
	if grob != null:
		_fernstufe(root, grob, teile)
		if weit != null:
			_weit_einhaengen(grob, weit)
	add_child(root)


func _buendeln(root: Node3D, figuren: Array[MeshInstance3D]) -> Array[GeometryInstance3D]:
	## Gleiche Figuren eines Felds werden mit einem Aufruf gezeichnet, etwa die Genien über den Bogenfenstern des Dörfchens
	var gruppen := {}
	for mi in figuren:
		var k := "%d %d %d" % [mi.mesh.get_instance_id(), floori(mi.position.x / BUND_FELD), floori(mi.position.z / BUND_FELD)]
		if not gruppen.has(k):
			gruppen[k] = []
		gruppen[k].append(mi)
	var aus: Array[GeometryInstance3D] = []
	for k in gruppen:
		var g: Array = gruppen[k]
		var erste := g[0] as MeshInstance3D
		if g.size() < 2:
			aus.append(erste)
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = erste.mesh
		mm.instance_count = g.size()
		var bund := MultiMeshInstance3D.new()
		bund.name = "bund_" + String(erste.name)
		bund.material_override = erste.get_surface_override_material(0)
		bund.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		for i in g.size():
			var mi := g[i] as MeshInstance3D
			mm.set_instance_transform(i, mi.transform)
			bund.visibility_range_end = maxf(bund.visibility_range_end, mi.visibility_range_end)
		bund.multimesh = mm
		bund.set_meta(&"lagen", g.map(func(f: Node3D) -> Transform3D: return f.transform))       # für nahbau.gd
		root.add_child(bund)
		for mi in g:
			mi.get_parent().remove_child(mi)
			mi.free()
		aus.append(bund)
	return aus


func _fernstufe(root: Node3D, grob: MeshInstance3D, teile: Array[GeometryInstance3D]) -> void:
	## Aus der Ferne steht ein grobes Netz für das ganze Bauwerk. In der Nähe wirft es, selbst unsichtbar, den Schatten:
	## Gesimsprofile und Sprossen in jeder Schattenstufe neu zu zeichnen kostet viel und ist im Schatten nicht zu sehen
	var hb := grob.get_aabb()
	var ab := GROB_AB + Vector2(hb.size.x, hb.size.z).length() * 0.5
	grob.visibility_range_begin = ab
	grob.visibility_range_begin_margin = 6.0
	var schatten := MeshInstance3D.new()
	schatten.name = "schattenkoerper"
	schatten.mesh = grob.mesh
	schatten.transform = grob.transform
	for i in grob.mesh.get_surface_count():
		schatten.set_surface_override_material(i, grob.get_surface_override_material(i))
	schatten.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	schatten.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	schatten.visibility_range_end = ab
	root.add_child(schatten)
	# Die Einzelteile hängen an der Fernstufe: Sie erscheinen genau dann, wenn diese ausgeblendet ist, ohne Lücke und ohne Doppelbild
	var weg := NodePath("../" + String(grob.name))
	for g in teile:
		g.visibility_parent = weg
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _weit_einhaengen(grob: MeshInstance3D, weit: MeshInstance3D) -> void:
	## Drittes, flaches Netz für den Blick über die Stadt: Der Import vereinfacht die Fernstufe aus vielen Einzelteilen kaum.
	## Die Fernstufe hängt daran wie die Einzelteile an der Fernstufe und erscheint, sobald die Weitstufe wegen Nähe ausgeblendet ist
	var hb := weit.get_aabb()
	weit.visibility_range_begin = WEITSTUFE_AB + Vector2(hb.size.x, hb.size.z).length() * 0.5
	weit.visibility_range_begin_margin = 10.0
	grob.visibility_parent = NodePath("../" + String(weit.name))


static func _materialien(noise: Texture2D) -> void:
	_lock.lock()
	if _verwittert.is_empty():                       # nicht _mats prüfen: dort kann eine abgeleitete Klasse schon eingetragen haben
		var sh: Shader = load("res://shaders/landmark_stone.gdshader")
		for nm in WETTER:
			var w: Array = WETTER[nm]
			var m := ShaderMaterial.new()
			m.shader = sh
			m.set_shader_parameter("noise_tex", noise)
			m.set_shader_parameter("fleck_tex", TexLib.texture("concrete", "albedo"))
			m.set_shader_parameter("korn_tex", TexLib.texture("plaster_a", "normal"))
			for i in 3:
				m.set_shader_parameter(["c_hell", "c_mittel", "c_dunkel"][i], Vector3(w[i][0], w[i][1], w[i][2]))
			for k in w[3]:
				var v = w[3][k]
				m.set_shader_parameter(k, Vector2(v[0], v[1]) if v is Array else v)
			_mats[nm] = m
			_verwittert.append(m)
		for nm in GLATT:
			var g: Array = GLATT[nm]
			var s := StandardMaterial3D.new()
			s.albedo_color = (g[0] as Color).linear_to_srgb()
			s.roughness = g[1]
			s.metallic = g[2]
			if (g[0] as Color).a < 1.0:                                  # Glasbrüstungen
				s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			if nm in ["Laub", "Agave", "Rasen"]:                         # Blätter sind einzelne Flächen, von beiden Seiten sichtbar
				s.cull_mode = BaseMaterial3D.CULL_DISABLED
			if nm == "Milchglas":                    # Laternenscheiben, Helligkeit setzt _process
				s.emission_enabled = true
				s.emission = Color(1.0, 0.72, 0.42)
				s.emission_energy_multiplier = 0.0
			if nm == "SchriftBlau":                  # Leuchtschrift über dem Eingang des Verkehrsmuseums
				s.emission_enabled = true
				s.emission = Color(0.03, 0.16, 0.95)
				s.emission_energy_multiplier = 0.1
			if nm == "Rasen":                        # dieselbe Wiesentextur wie im Gelände, nach Weltlage gelegt, damit der Anschluss nicht auffällt
				s.albedo_color = Color(0.70, 0.68, 0.72)
				s.albedo_texture = TexLib.texture("grass_wild", "albedo")
				s.normal_enabled = true
				s.normal_texture = TexLib.texture("grass_wild", "normal")
				s.uv1_triplanar = true
				s.uv1_world_triplanar = true
				s.uv1_scale = Vector3.ONE * 0.6
				s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
				s.metallic_specular = 0.15
			_mats[nm] = s
		# Sgraffito des Stallhofs: selbst gezeichneter Bilderbogen (tools/blender/altstadt/sgraffito.py), die Modelle bringen die UV mit
		var sg := StandardMaterial3D.new()
		sg.albedo_texture = load("res://assets/textures/altstadt/sgraffito.jpg")
		sg.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		sg.roughness = 0.92
		sg.metallic_specular = 0.3
		_mats["Sgraffito"] = sg
	_lock.unlock()


static func _glas(licht: float) -> Material:
	var k := "Glas@%.2f" % licht
	_lock.lock()
	if not _mats.has(k):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/altstadt_glass.gdshader")
		m.set_shader_parameter("room_tex", load("res://assets/textures/facade/rooms.jpg"))
		m.set_shader_parameter("belegt", licht)
		_mats[k] = m
	var r: Material = _mats[k]
	_lock.unlock()
	return r


func _process(_d: float) -> void:
	# Anstrahlung folgt den Wahrzeichen (Dämmerung, Abschaltung um ein Uhr nachts), damit es nur einen Schalter gibt
	if is_equal_approx(_flut, Landmarks._night_last):
		return
	# Hauptfaden wartet nie: Hält ein Kachelfaden die Sperre, kommt der neue Wert im nächsten Bild
	if not _lock.try_lock():
		return
	_flut = Landmarks._night_last
	# alle verwitternden Oberflächen: wo es keine Strahler gibt, ist die gebackene Anstrahlung im Netz null
	for m in _verwittert:
		m.set_shader_parameter("flut", maxf(_flut, 0.0))
	if _mats.has("Milchglas"):
		(_mats["Milchglas"] as StandardMaterial3D).emission_energy_multiplier = 2.2 * clampf(_flut, 0.0, 1.0)
	if _mats.has("SchriftBlau"):
		(_mats["SchriftBlau"] as StandardMaterial3D).emission_energy_multiplier = 0.1 + 0.9 * clampf(_flut, 0.0, 1.0)
	_lock.unlock()


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and World.quitting:
		_mats.clear()
		_verwittert.clear()
