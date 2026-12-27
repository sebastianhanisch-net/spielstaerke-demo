"""Gegenrechnung der gerechneten Spieler mit eigenem Brett, eigener Gewinnprüfung und Rekursion (ohne ueg/spk-Rechnungen)."""

from functools import lru_cache

import pytest

FELDER = frozenset((z, s) for z in range(4) for s in range(4))


def _gewonnen(steine, feld) -> bool:
    for dz, ds in ((0, 1), (1, 0), (1, 1), (1, -1)):
        n = 1
        for r in (1, -1):
            i = 1
            while (feld[0] + r * i * dz, feld[1] + r * i * ds) in steine:
                n, i = n + 1, i + 1
        if n >= 4:
            return True
    return False


def _zuege(rot, gelb):
    belegt = rot | gelb
    for s in range(4):
        z = sum((zz, s) in belegt for zz in range(4))
        if z < 4:
            yield (z, s)


def _folge(rot, gelb, feld):
    """(neu_rot, neu_gelb, Ergebnis aus Sicht von Rot oder None)."""
    am_zug_rot = len(rot) == len(gelb)
    neu_rot, neu_gelb = (rot | {feld}, gelb) if am_zug_rot else (rot, gelb | {feld})
    if _gewonnen(neu_rot if am_zug_rot else neu_gelb, feld):
        return neu_rot, neu_gelb, 1 if am_zug_rot else -1
    if len(neu_rot) + len(neu_gelb) == 16:
        return neu_rot, neu_gelb, 0
    return neu_rot, neu_gelb, None


@lru_cache(maxsize=None)
def _minimax(rot, gelb) -> int:
    werte = []
    for feld in _zuege(rot, gelb):
        nr, ng, e = _folge(rot, gelb, feld)
        werte.append(e if e is not None else _minimax(nr, ng))
    return max(werte) if len(rot) == len(gelb) else min(werte)


def _bester_gegen_zufall(nur_fehlerfrei: bool) -> float:
    """Höchster Punktwert gegen den Zufallsspieler, als erster und als zweiter Spieler gemittelt (aus Sicht des Lernenden)."""

    def fuer(ich_bin_rot: bool) -> float:
        vorzeichen = 1 if ich_bin_rot else -1

        @lru_cache(maxsize=None)
        def wert(rot, gelb):
            am_zug_rot = len(rot) == len(gelb)
            werte = []
            for feld in _zuege(rot, gelb):
                nr, ng, e = _folge(rot, gelb, feld)
                if am_zug_rot == ich_bin_rot and nur_fehlerfrei:
                    danach = e if e is not None else _minimax(nr, ng)
                    if danach != _minimax(rot, gelb):
                        continue
                werte.append(vorzeichen * e if e is not None else wert(nr, ng))
            return max(werte) if am_zug_rot == ich_bin_rot else sum(werte) / len(werte)

        leer = frozenset()
        return wert(leer, leer)

    return (fuer(True) + fuer(False)) / 2.0


@pytest.mark.parametrize("name, nur_fehlerfrei", [("jaeger", False), ("fehlerfrei_zufall", True)])
def test_punktwert_gegen_zufall_wie_unabhaengige_rekursion(werte, name, nur_fehlerfrei):
    assert werte[name][0] == pytest.approx(_bester_gegen_zufall(nur_fehlerfrei), abs=1e-9)


def test_eigenes_minimax_sagt_remis():
    assert _minimax(frozenset(), frozenset()) == 0
