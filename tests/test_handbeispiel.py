"""Von Hand nachrechenbares Spiel mit drei Ästen: gegen Zufall besser und trotzdem ganz ausnutzbar.

Rot wählt Ast L, M oder R, Gelb antwortet mit x (Spalte 0) oder y (Spalte 1). x gewinnt für Gelb auf L und M und verliert auf R; y ist
überall Remis. Gegen Zufall holt „immer x“ 1/3 und „immer y“ 0, doch die stärkste Antwort holt gegen „immer x“ einen Sieg."""

import numpy as np
import pytest

from spk_game import Spiel

ZUFALL_ROT = np.full((4, 3), 1 / 3)


def _dreiaeste() -> Spiel:
    g = Spiel.__new__(Spiel)
    g.spalten, g.anzahl, g.beginn = 3, 4, [0, 1, 4]
    g.nach = np.array([[1, 2, 3], [-1, -1, -2], [-1, -1, -2], [-1, -1, -2]])
    g.erg = np.array([[0.0, 0.0, 0.0], [-1.0, 0.0, 0.0], [-1.0, 0.0, 0.0], [1.0, 0.0, 0.0]])  # aus Sicht von Rot
    g.legal = g.nach != -2
    return g


@pytest.mark.parametrize("spalte, gegen_zufall, ausnutzbar", [(0, 1 / 3, 1.0), (1, 0.0, 0.0)])
def test_beide_masse_am_handbeispiel(spalte, gegen_zufall, ausnutzbar):
    gelb = np.zeros((4, 3))
    gelb[:, spalte] = 1.0
    g = _dreiaeste()
    assert -g.partiewert(ZUFALL_ROT, gelb) == pytest.approx(gegen_zufall)
    assert g.beste_antwort(0, gelb)[0] == pytest.approx(ausnutzbar)
