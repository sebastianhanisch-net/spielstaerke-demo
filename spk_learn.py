"""Tabellarisches Q-Learning an Mini-Vier-Gewinnt; verglichen wird nur, gegen wen geübt wird.

Ein Wert je Stellung und Spalte, ohne Abzinsung; am Partieende +1 Sieg, 0 Remis, -1 Niederlage. Mit Anteil eps zieht der Lerner zufällig,
sonst gierig (gleich gute Züge ausgelost). Übungsgegner:

* ``selbst``: beide Seiten aus derselben, gerade lernenden Tabelle; Zielwert ist der negierte beste Wert der Gegenseite (Negamax).
* ``eingefroren``: eine Kopie der eigenen gierigen Züge, alle ``K_EINGEFROREN`` Partien erneuert.
* ``alle``: je Partie eine zufällige frühere Kopie; alle ``K_ALLE`` Partien kommt eine dazu.
* ``zufall``: zieht gleichverteilt.

Außer bei ``selbst`` lernt nur eine Seite, abwechselnd als Rot und als Gelb. Nur Grundrechenarten und SplitMix64: auf jeder Plattform
dieselben Ergebnisse."""

import spk_rng

GEGNER = ("selbst", "eingefroren", "alle", "zufall")
K_EINGEFROREN = 10000
K_ALLE = 1000
STROM = 60


def uebe(spiel, gegner: str, seed: int, alpha: float, eps: float, marken):
    """Erzeuger: nach jeder Partienzahl in `marken` (aufsteigend) die Werte (Partien, gierige Züge als Bitmasken, Aktualisierungen)."""
    if gegner not in GEGNER:
        raise ValueError(f"unbekannter Übungsgegner: {gegner}")
    u = spk_rng.Wurf(seed + 1, STROM, 0).u
    nach, erg, zuege = spiel.nach_liste, spiel.erg_liste, spiel.zuege
    zug_liste = [tuple(a for a in range(spiel.spalten) if m >> a & 1) for m in range(1 << spiel.spalten)]
    q_werte = [[0.0] * spiel.spalten for _ in range(spiel.anzahl)]
    maske = bytearray(sum(1 << a for a in z) for z in zuege)  # gierige Züge je Stellung, mitgeführt
    fest = bytes(maske)
    bestand = [fest]
    anzahl = 0

    def lerne(s, a, ziel):
        nonlocal anzahl
        anzahl += 1
        q = q_werte[s]
        q[a] += alpha * (ziel - q[a])
        z = zuege[s]
        best = max([q[b] for b in z])
        m = 0
        for b in z:
            if q[b] == best:
                m |= 1 << b
        maske[s] = m

    def waehle(s, m):
        z = zug_liste[m]
        return z[0] if len(z) == 1 else z[int(u() * len(z))]

    partien = 0
    for marke in marken:
        while partien < marke:
            if partien:
                if gegner == "eingefroren" and partien % K_EINGEFROREN == 0:
                    fest = bytes(maske)
                elif gegner == "alle" and partien % K_ALLE == 0:
                    bestand.append(bytes(maske))
            s, n = 0, 0
            if gegner == "selbst":
                while s >= 0:
                    a = zuege[s][int(u() * len(zuege[s]))] if u() < eps else waehle(s, maske[s])
                    t = nach[s][a]
                    if t < 0:
                        ziel = erg[s][a] if n % 2 == 0 else -erg[s][a]
                    else:
                        q = q_werte[t]
                        ziel = -max([q[b] for b in zuege[t]])
                    lerne(s, a, ziel)
                    s, n = t, n + 1
            else:
                rolle = partien % 2
                feind = bestand[int(u() * len(bestand))] if gegner == "alle" else fest
                offen_s, offen_a = -1, -1
                while s >= 0:
                    if n % 2 == rolle:
                        if offen_s >= 0:
                            q = q_werte[s]
                            lerne(offen_s, offen_a, max([q[b] for b in zuege[s]]))
                        a = zuege[s][int(u() * len(zuege[s]))] if u() < eps else waehle(s, maske[s])
                        offen_s, offen_a = s, a
                    elif gegner == "zufall":
                        a = zuege[s][int(u() * len(zuege[s]))]
                    else:
                        a = waehle(s, feind[s])
                    t = nach[s][a]
                    if t < 0 and offen_s >= 0:
                        lerne(offen_s, offen_a, erg[s][a] if rolle == 0 else -erg[s][a])
                    s, n = t, n + 1
            partien += 1
        yield partien, bytes(maske), anzahl
