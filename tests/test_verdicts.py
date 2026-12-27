"""Verdikte, Wertungszahlen und Zählung an handgesetzten Werten."""

import numpy as np
import pytest

import spk_constants as C
import spk_evaluation as E

A, B = "gegen_zufall", "fehlerfrei"


@pytest.mark.parametrize("wa, wb, art", [
    ((0.9, 1.0), (0.6, 0.0), "error"),    # besser gegen Zufall, aber ausnutzbarer
    ((0.9, 0.0), (0.6, 0.4), "success"),  # besser gegen Zufall und weniger ausnutzbar
    ((0.9, 0.2), (0.6, 0.2), "info"),     # besser gegen Zufall, gleich ausnutzbar
    ((0.6, 0.5), (0.6, 0.0), "warning"),  # gegen Zufall gleich, ausnutzbar verschieden
    ((0.6, 0.1), (0.61, 0.11), "info"),
])
def test_verdikt_nach_den_zwei_massen(wa, wb, art):
    assert E.verdikt(A, B, {A: wa, B: wb})[0] == art
    assert E.verdikt(B, A, {A: wa, B: wb})[0] == art  # die Reihenfolge der Auswahl ändert nichts


def test_verdikt_zweimal_derselbe_spieler():
    assert E.verdikt(A, A, {A: (0.5, 0.5)})[0] == "info"


def test_verdikt_nennt_beide_spieler_und_alle_zahlen():
    _, text = E.verdikt(A, B, {A: (0.84, 1.0), B: (0.62, 0.0)})
    for teil in (C.NAMEN[A], C.NAMEN[B], "0,84", "0,62", "1,00", "0,00"):
        assert teil in text


def test_wertungszahlen_treffen_ein_bekanntes_elo_gefaelle():
    punkte = np.array([[0.5, 10 / 11], [1 / 11, 0.5]])  # 400 Punkte Abstand heißt Erwartung 10/11
    elo = E.wertungszahlen(punkte)
    assert elo[0] - elo[1] == pytest.approx(400, abs=0.5)
    assert elo.sum() == pytest.approx(0, abs=1e-9)


def test_zaehlung_an_drei_spielern():
    feld = [dict(wertung=100.0, gegen_zufall=0.9, ausnutzbar=0.5), dict(wertung=0.0, gegen_zufall=0.5, ausnutzbar=0.0),
            dict(wertung=-100.0, gegen_zufall=0.1, ausnutzbar=0.9)]
    z = E.zaehle(feld)
    assert z["paare"] == 3
    assert z["wertung"] == 1 and z["zufall"] == 1  # nur Spieler 0 liegt vor 1 und ist deutlich ausnutzbarer
