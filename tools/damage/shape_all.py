"""Mehrere Formprüfbilder in einem Lauf: python shape_all.py <schadensnetz.glb> <ordner/name ansicht ziel.png> …
(je Bild drei Angaben), sonst wie shape.py."""
import runpy
import sys

av = sys.argv[1:]
for i in range(1, len(av), 3):
    sys.argv = ["shape.py", av[i], av[0], av[i + 2]] + av[i + 1].split(",")
    runpy.run_path(__file__.replace("shape_all.py", "shape.py"), run_name="__main__")
