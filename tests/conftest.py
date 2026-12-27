"""Gemeinsame Fixtures."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import spk_evaluation as E  # noqa: E402
import spk_players  # noqa: E402
from spk_game import Spiel  # noqa: E402


@pytest.fixture(scope="session")
def spiel():
    return Spiel()


@pytest.fixture(scope="session")
def spieler(spiel):
    return spk_players.alle_spieler(spiel)


@pytest.fixture(scope="session")
def werte(spiel, spieler):
    zufall = spiel.gleichverteilt()
    return {n: (spiel.punktwert(pi, zufall), spiel.ausnutzbarkeit(pi)) for n, pi in spieler.items()}


@pytest.fixture(scope="session")
def daten():
    return E.lade_daten()
