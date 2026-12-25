"""Teilt Release-Pakete, die für GitHub zu groß sind (höchstens 2 GB je Datei), in <name>.zip.001, .002 …

    python3 tools/split_release.py dist/map44-linux-x86_64.zip [weitere …]

Kleinere Dateien bleiben unverändert, geteilte werden durch ihre Teile ersetzt. Zusammensetzen: cat <name>.zip.* > <name>.zip,
unter Windows copy /b <name>.zip.001+<name>.zip.002 <name>.zip. Die Installer unter install/ machen das selbst.
"""
import os
import sys

TEIL = 1_900_000_000
BLOCK = 1 << 22


def teile(pfad):
    if os.path.getsize(pfad) <= TEIL:
        return [pfad]
    namen = []
    with open(pfad, "rb") as quelle:
        while quelle.tell() < os.path.getsize(pfad):
            namen.append(f"{pfad}.{len(namen) + 1:03d}")
            rest = TEIL
            with open(namen[-1], "wb") as ziel:
                while rest and (b := quelle.read(min(BLOCK, rest))):
                    ziel.write(b)
                    rest -= len(b)
    if sum(os.path.getsize(n) for n in namen) != os.path.getsize(pfad):
        sys.exit(f"Fehler: Teile von {pfad} unvollständig")
    os.remove(pfad)
    return namen


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(*teile(p), sep="\n")
