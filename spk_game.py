"""Mini-Vier-Gewinnt (vier in einer Reihe, mit Schwerkraft) als vollständiger Stellungsgraph.

Stellungen sind Nummern, nach Steinzahl geschichtet; Nummer 0 ist das leere Brett. Eine **Politik** ist ein Feld (Stellungen, Spalten) mit
Zugwahrscheinlichkeiten. Beste Antwort, Spielwert und Partiewert werden rückwärts über die Stellungen exakt berechnet.
Werte sind, wo nichts anderes steht, aus Sicht von Rot (beginnt): +1 Sieg, 0 Remis, -1 Niederlage."""

import numpy as np

ZEILEN, SPALTEN, REIHE = 4, 4, 4


class Spiel:
    def __init__(self, zeilen: int = ZEILEN, spalten: int = SPALTEN, reihe: int = REIHE):
        self.zeilen, self.spalten = zeilen, spalten
        linien = []
        for z in range(zeilen):
            for s in range(spalten):
                for dz, ds in ((0, 1), (1, 0), (1, 1), (1, -1)):
                    feld = [(z + i * dz, s + i * ds) for i in range(reihe)]
                    if all(0 <= a < zeilen and 0 <= b < spalten for a, b in feld):
                        linien.append(sum(1 << (b * zeilen + a) for a, b in feld))
        bei = [[m for m in linien if m >> bit & 1] for bit in range(zeilen * spalten)]
        # Stellung = (Steine des Spielers am Zug, alle Steine); je Schicht eine Steinzahl
        stufe = [(0, 0)]
        nummer = {(0, 0): 0}
        stellungen, nach, ergebnis, beginn = [(0, 0)], [], [], [0]
        n = 0
        while stufe:
            naechste = []
            vorzeichen = 1 if n % 2 == 0 else -1
            for am_zug, alle in stufe:
                zeile_nach, zeile_erg = [-2] * spalten, [0] * spalten
                for s in range(spalten):
                    hoehe = bin(alle >> (s * zeilen) & ((1 << zeilen) - 1)).count("1")
                    if hoehe == zeilen:
                        continue
                    bit = s * zeilen + hoehe
                    neu = am_zug | 1 << bit
                    voll = alle | 1 << bit
                    if any(neu & m == m for m in bei[bit]):
                        zeile_nach[s], zeile_erg[s] = -1, vorzeichen
                    elif n + 1 == zeilen * spalten:
                        zeile_nach[s] = -1
                    else:
                        schluessel = (voll ^ neu, voll)
                        t = nummer.get(schluessel)
                        if t is None:
                            t = nummer[schluessel] = len(nummer)
                            naechste.append(schluessel)
                            stellungen.append(schluessel)
                        zeile_nach[s] = t
                nach.append(zeile_nach)
                ergebnis.append(zeile_erg)
            beginn.append(len(nach))
            stufe = naechste
            n += 1
        self.anzahl = len(nach)
        self.stellungen = stellungen
        # Listen für die schnelle Partie-Schleife: nach[s][a] = Folgestellung, -1 = Partie zu Ende, -2 = Spalte voll
        self.nach_liste, self.erg_liste = nach, ergebnis
        self.zuege = [tuple(a for a, t in enumerate(z) if t != -2) for z in nach]
        self.nach = np.array(nach)
        self.erg = np.array(ergebnis, dtype=np.float64)
        self.legal = self.nach != -2
        self.beginn = beginn
        self._minimax = None

    # --- Brett ------------------------------------------------------------------------------------------------------------------------

    def brett(self, s: int) -> list[list[int]]:
        """Brett der Stellung als Zeilen von oben nach unten: 0 leer, 1 Rot, 2 Gelb."""
        am_zug, alle = self.stellungen[s]
        steine = bin(alle).count("1")
        ich, er = (1, 2) if steine % 2 == 0 else (2, 1)
        feld = []
        for z in range(self.zeilen - 1, -1, -1):
            zeile = []
            for sp in range(self.spalten):
                bit = 1 << (sp * self.zeilen + z)
                zeile.append(0 if not alle & bit else (ich if am_zug & bit else er))
            feld.append(zeile)
        return feld

    # --- Politiken ------------------------------------------------------------------------------------------------------------------

    def gleichverteilt(self) -> np.ndarray:
        return self.legal / self.legal.sum(axis=1, keepdims=True)

    def aus_masken(self, masken) -> np.ndarray:
        """Politik aus Bitmasken je Stellung; gleich gute Züge zu gleichen Teilen."""
        pi = ((np.asarray(masken)[:, None] >> np.arange(self.spalten)) & 1).astype(np.float64)
        return pi / pi.sum(axis=1, keepdims=True)

    # --- Exakte Rechnungen -----------------------------------------------------------------------------------------------------------

    def rueckwaerts(self, politik, beste_rolle: int | None = None, vorzeichen: float = 1.0):
        """Wert jeder Stellung (mal `vorzeichen`). `politik[r]` bestimmt die Züge von Rolle r (0 = Rot); die Rolle `beste_rolle`
        wählt stattdessen den für das Vorzeichen besten Zug. Rückgabe: Werte und die gewählten Züge dieser Rolle."""
        werte = np.zeros(self.anzahl)
        wahl = np.zeros(self.anzahl, dtype=np.int64)
        for n in range(len(self.beginn) - 2, -1, -1):
            a, b = self.beginn[n], self.beginn[n + 1]
            nach = self.nach[a:b]
            q = np.where(nach >= 0, werte[np.maximum(nach, 0)], vorzeichen * self.erg[a:b])
            rolle = n % 2
            if rolle == beste_rolle:
                q = np.where(self.legal[a:b], q, -np.inf)
                wahl[a:b] = np.argmax(q, axis=1)
                werte[a:b] = q.max(axis=1)
            else:
                werte[a:b] = (np.where(self.legal[a:b], q, 0.0) * politik[rolle][a:b]).sum(axis=1)
        return werte, wahl

    def beste_antwort(self, rolle: int, gegner: np.ndarray):
        """Stärkste Antwort der Rolle gegen die Politik `gegner`: ihr Wert (aus Sicht der Rolle), die Werte je Stellung (ebenso) und
        ihre Züge. Bei gleich guten Zügen die kleinste Spaltennummer."""
        werte, wahl = self.rueckwaerts({1 - rolle: gegner}, beste_rolle=rolle, vorzeichen=1.0 if rolle == 0 else -1.0)
        return float(werte[0]), werte, wahl

    def partiewert(self, rot: np.ndarray, gelb: np.ndarray) -> float:
        return float(self.rueckwaerts({0: rot, 1: gelb})[0][0])

    def punktwert(self, a: np.ndarray, b: np.ndarray) -> float:
        """Erwartetes Ergebnis von a gegen b in [-1, 1], je einmal als Rot und als Gelb."""
        return (self.partiewert(a, b) - self.partiewert(b, a)) / 2.0

    def minimax(self) -> np.ndarray:
        """Wert jeder Stellung bei beiderseits bestem Spiel, aus Sicht von Rot."""
        if self._minimax is None:
            werte = np.zeros(self.anzahl)
            for n in range(len(self.beginn) - 2, -1, -1):
                a, b = self.beginn[n], self.beginn[n + 1]
                nach = self.nach[a:b]
                q = np.where(nach >= 0, werte[np.maximum(nach, 0)], self.erg[a:b])
                if n % 2 == 0:
                    werte[a:b] = np.where(self.legal[a:b], q, -np.inf).max(axis=1)
                else:
                    werte[a:b] = np.where(self.legal[a:b], q, np.inf).min(axis=1)
            self._minimax = werte
        return self._minimax

    def fehlerfreie_zuege(self) -> np.ndarray:
        """(Stellungen, Spalten) wahr, wo der Zug den Minimax-Wert hält."""
        werte = self.minimax()
        q = np.where(self.nach >= 0, werte[np.maximum(self.nach, 0)], self.erg)
        gut = np.zeros((self.anzahl, self.spalten), dtype=bool)
        for n in range(len(self.beginn) - 1):
            a, b = self.beginn[n], self.beginn[n + 1]
            s = 1.0 if n % 2 == 0 else -1.0
            w = np.where(self.legal[a:b], s * q[a:b], -np.inf)
            gut[a:b] = w >= w.max(axis=1, keepdims=True) - 1e-12
        return gut

    def ausnutzbarkeit(self, pi: np.ndarray) -> float:
        """Gewinn der stärksten Antwort über den Spielwert hinaus, als Rot und als Gelb gemittelt; 0 = nicht ausnutzbar."""
        wert = float(self.minimax()[0])
        als_rot = self.beste_antwort(0, pi)[0]
        als_gelb = self.beste_antwort(1, pi)[0]
        return ((als_rot - wert) + (als_gelb + wert)) / 2.0
