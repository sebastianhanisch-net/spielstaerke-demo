"""Rechnet einen Übungslauf und schreibt je Marke eine Zeile (Ausnutzbarkeit, Punktwert gegen Zufall, Aktualisierungen) sowie die
gierigen Züge der letzten Marke (und, wenn angegeben, weiterer Marken) in einen Ordner.

    python tools/train.py <gegner> <seed> <alpha> <eps> <marke,marke,...> <ordner> [masken-marken]

Die Läufe einer Messreihe sind unabhängig und lassen sich nebeneinander starten; tools/wertung.py fasst sie zusammen."""

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import spk_game  # noqa: E402
import spk_learn  # noqa: E402


def main():
    gegner, seed, alpha, eps = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
    marken = [int(m) for m in sys.argv[5].split(",")]
    ordner = Path(sys.argv[6])
    behalten = {int(m) for m in sys.argv[7].split(",")} if len(sys.argv) > 7 else {marken[-1]}
    ordner.mkdir(parents=True, exist_ok=True)
    spiel = spk_game.Spiel()
    zufall = spiel.gleichverteilt()
    name = f"{gegner}_s{seed}_a{alpha}_e{eps}"
    with open(ordner / f"{name}.jsonl", "w", encoding="utf-8") as f:
        for partien, maske, anzahl in spk_learn.uebe(spiel, gegner, seed, alpha, eps, marken):
            feld = np.frombuffer(maske, dtype=np.uint8)
            pi = spiel.aus_masken(feld)
            f.write(json.dumps(dict(gegner=gegner, seed=seed, alpha=alpha, eps=eps, partien=partien, aktualisierungen=anzahl,
                                    ausnutzbar=spiel.ausnutzbarkeit(pi), gegen_zufall=spiel.punktwert(pi, zufall))) + "\n")
            f.flush()
            if partien in behalten:
                np.savez_compressed(ordner / f"{name}_{partien}.npz", maske=feld)


if __name__ == "__main__":
    main()
