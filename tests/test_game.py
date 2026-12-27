"""Spielkern: Stellungszahl, Brett, Werte und beste Antwort."""

import numpy as np
import pytest

from spk_game import Spiel


@pytest.fixture(scope="module")
def klein():
    return Spiel(3, 3, 3)


def _partiewert(g, rot, gelb, s=0, n=0):
    pi = rot if n % 2 == 0 else gelb
    summe = 0.0
    for a in g.zuege[s]:
        t = g.nach_liste[s][a]
        summe += pi[s, a] * (g.erg_liste[s][a] if t < 0 else _partiewert(g, rot, gelb, t, n + 1))
    return summe


def test_brett_vier_mal_vier_hat_134289_offene_stellungen(spiel):
    assert spiel.anzahl == 134289
    assert spiel.zuege[0] == (0, 1, 2, 3)


def test_bei_bestem_spiel_remis(spiel):
    assert spiel.minimax()[0] == 0


def test_partiewert_wie_aufzaehlen_aller_partien(klein):
    u = klein.gleichverteilt()
    assert klein.partiewert(u, u) == pytest.approx(_partiewert(klein, u, u), abs=1e-12)


def test_beste_antwort_bringt_beim_nachspielen_ihren_wert(klein):
    u = klein.gleichverteilt()
    wert, _, wahl = klein.beste_antwort(0, u)
    antwort = np.zeros_like(u)
    antwort[np.arange(klein.anzahl), wahl] = 1.0
    assert klein.partiewert(antwort, u) == pytest.approx(wert, abs=1e-12)


def test_fehlerfreies_spiel_ist_nicht_ausnutzbar(spiel):
    gut = spiel.fehlerfreie_zuege()
    assert spiel.ausnutzbarkeit(gut / gut.sum(axis=1, keepdims=True)) == pytest.approx(0.0, abs=1e-12)


def test_brett_zeigt_die_steine_von_oben_nach_unten(spiel):
    s = spiel.nach_liste[spiel.nach_liste[0][1]][1]  # Rot in Spalte 2, Gelb darauf
    feld = spiel.brett(s)
    assert feld[3][1] == 1 and feld[2][1] == 2
    assert sum(v != 0 for zeile in feld for v in zeile) == 2
