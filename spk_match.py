"""Eine Partie der stärksten Antwort gegen eine gelernte Politik, Zug für Zug."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Zug:
    stellung: int          # vor dem Zug
    spalte: int
    vom_lerner: bool
    gute_spalten: tuple    # Spalten, die den Wert bei bestem Spiel halten


@dataclass(frozen=True)
class Partie:
    antwort_rolle: int     # 0 = die stärkste Antwort ist Rot
    erwartet: tuple        # ihr Wert im Mittel, als Rot und als Gelb (+1 Sieg, 0 Remis, -1 Niederlage)
    zuege: tuple
    ergebnis: int          # der gezeigten Partie, aus Sicht der Antwort


def staerkste_partie(spiel, pi: np.ndarray) -> Partie:
    """Die Rolle, in der die stärkste Antwort mehr holt (bei Gleichstand Rot). Hat der Lerner mehrere gleich gute Züge, zeigt die
    Partie den für ihn schlechtesten."""
    antworten = [spiel.beste_antwort(rolle, pi) for rolle in (0, 1)]
    erwartet = (antworten[0][0], antworten[1][0])
    rolle = 0 if erwartet[0] >= erwartet[1] else 1
    _, werte, _ = antworten[rolle]
    vorzeichen = 1.0 if rolle == 0 else -1.0
    gut = spiel.fehlerfreie_zuege()
    s, n, zuege, ergebnis = 0, 0, [], 0
    while s >= 0:
        lerner = n % 2 != rolle
        kandidaten = [a for a in spiel.zuege[s] if not lerner or pi[s, a] > 0]
        nach = [werte[spiel.nach_liste[s][a]] if spiel.nach_liste[s][a] >= 0 else vorzeichen * spiel.erg_liste[s][a] for a in kandidaten]
        gleich_stark = [a for a, w in zip(kandidaten, nach) if w >= max(nach) - 1e-12]
        # Die Antwort nimmt unter gleich starken Zügen einen fehlerfreien; beim Lerner zählt der für ihn schlechteste.
        a = gleich_stark[0] if lerner else next((a for a in gleich_stark if gut[s, a]), gleich_stark[0])
        zuege.append(Zug(s, a, lerner, tuple(int(c) for c in np.flatnonzero(gut[s]))))
        t = spiel.nach_liste[s][a]
        if t < 0:
            ergebnis = int(vorzeichen * spiel.erg_liste[s][a])
        s, n = t, n + 1
    return Partie(rolle, erwartet, tuple(zuege), ergebnis)


def brett_nach(spiel, partie: Partie, schritt: int):
    """Brett nach `schritt` Zügen (0 = leer) und das zuletzt belegte Feld (Zeile von oben, Spalte) oder None."""
    feld = [[0] * spiel.spalten for _ in range(spiel.zeilen)]
    letztes = None
    for i, zug in enumerate(partie.zuege[:schritt]):
        zeile = max(z for z in range(spiel.zeilen) if feld[z][zug.spalte] == 0)
        feld[zeile][zug.spalte] = 1 + i % 2
        letztes = (zeile, zug.spalte)
    return feld, letztes
