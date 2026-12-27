"""Wertungszahlen (Bradley-Terry auf der Elo-Skala) für ein Feld gelernter Politiken und die zwei Datendateien der App.

    python tools/wertung.py <ordner mit den Läufen aus tools/train.py>

Feld: die gierigen Züge aller Läufe nach etwa gleich vielen Aktualisierungen (beim Üben gegen sich selbst 1 Million Partien, sonst 2 Millionen).
Die Läufe mit eps = 0,1 (selbst, zufall) liefern die zwei gelernten Spieler der App. Die Wertungszahl passt an die exakten erwarteten
Punktwerte aller Paare an (Sieg 1, Remis 0,5), Mittelwert 0. Schreibt spk_daten.json und spk_politiken.npz."""

import itertools
import json
import sys
from pathlib import Path

import numpy as np

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))
import spk_evaluation as E  # noqa: E402
import spk_game  # noqa: E402

GELERNT_EPS = "e0.1"
ZIEL = {"selbst": 1_000_000, "eingefroren": 2_000_000, "alle": 2_000_000, "zufall": 2_000_000}
KONTROLLE_PARTIEN = 10_000


def lies(ordner: Path, name: str) -> list[dict]:
    return [json.loads(z) for z in (ordner / f"{name}.jsonl").read_text(encoding="utf-8").splitlines() if z]


def main():
    ordner = Path(sys.argv[1])
    spiel = spk_game.Spiel()
    zufall = spiel.gleichverteilt()
    namen = []
    for f in sorted(ordner.glob("*.jsonl")):
        gegner, seed, alpha, eps = f.stem.split("_")
        if (ordner / f"{f.stem}_{ZIEL[gegner]}.npz").exists():
            namen.append((gegner, seed, alpha, eps))
    pis = [spiel.aus_masken(np.load(ordner / f"{'_'.join(n)}_{ZIEL[n[0]]}.npz")["maske"]) for n in namen]
    anzahl = len(pis)
    punkte = np.full((anzahl, anzahl), 0.5)
    for i, j in itertools.combinations(range(anzahl), 2):
        punkte[i, j] = (spiel.punktwert(pis[i], pis[j]) + 1) / 2
        punkte[j, i] = 1 - punkte[i, j]
    elo = E.wertungszahlen(punkte)
    feld = [dict(name="_".join(n), wertung=round(float(elo[i]), 3), gegen_zufall=spiel.punktwert(pis[i], zufall),
                 ausnutzbar=spiel.ausnutzbarkeit(pis[i])) for i, n in enumerate(namen)]
    laeufe, kontrolle = [], []
    for gegner, seed, alpha, eps in namen:
        if eps != GELERNT_EPS:
            continue
        for zeile in lies(ordner, f"{gegner}_{seed}_{alpha}_{eps}"):
            if zeile["partien"] == ZIEL[gegner]:
                laeufe.append(zeile)
            if zeile["partien"] == KONTROLLE_PARTIEN and zeile["seed"] == 0:
                kontrolle.append(zeile)
    laeufe.sort(key=lambda z: (z["gegner"], z["seed"]))
    (WURZEL / "spk_daten.json").write_text(json.dumps(dict(laeufe=laeufe, kontrolle=kontrolle, feld=feld), indent=0) + "\n",
                                           encoding="utf-8", newline="\n")
    np.savez_compressed(WURZEL / "spk_politiken.npz",
                        selbstspiel=np.load(ordner / f"selbst_s0_a0.5_{GELERNT_EPS}_{ZIEL['selbst']}.npz")["maske"],
                        gegen_zufall=np.load(ordner / f"zufall_s0_a0.5_{GELERNT_EPS}_{ZIEL['zufall']}.npz")["maske"])
    print(f"Feld: {anzahl} Politiken, {len(laeufe)} Läufe der gelernten Spieler")
    print(E.zaehle(feld))


if __name__ == "__main__":
    main()
