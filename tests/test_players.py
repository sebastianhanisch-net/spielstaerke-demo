"""Die fünf Spieler und die gespeicherten Daten."""

import numpy as np
import pytest

import spk_constants as C
import spk_learn
import spk_rng


def test_alle_spieler_sind_vorhanden_und_ziehen_nur_erlaubtes(spiel, spieler):
    assert set(spieler) == set(C.SPIELER)
    for name, pi in spieler.items():
        assert np.allclose(pi.sum(axis=1), 1.0), name
        assert not pi[~spiel.legal].any(), name


@pytest.mark.parametrize("name", ["fehlerfrei", "fehlerfrei_zufall"])
def test_fehlerfreie_spieler_sind_nicht_ausnutzbar(werte, name):
    assert werte[name][1] == pytest.approx(0.0, abs=1e-12)


def test_niemand_holt_gegen_zufall_mehr_als_der_zufallsjaeger(werte, daten):
    bestes = werte["jaeger"][0]
    assert all(z <= bestes + 1e-12 for z, _ in werte.values())
    assert all(f["gegen_zufall"] <= bestes + 1e-12 for f in daten["feld"])


def test_splitmix_referenzwerte():
    assert [int(v) for v in spk_rng.splitmix_u64(0, np.arange(3))] == [0xE220A8397B1DCDAF, 0x6E789E6AA1B965F4, 0x06C45D188009454F]


@pytest.mark.parametrize("gegner", ["selbst", "zufall"])
def test_kurzer_lauf_ergibt_bitgleich_die_gespeicherte_zeile(spiel, daten, gegner):
    zeile = next(z for z in daten["kontrolle"] if z["gegner"] == gegner)
    partien, maske, anzahl = next(spk_learn.uebe(spiel, gegner, 0, zeile["alpha"], zeile["eps"], [zeile["partien"]]))
    pi = spiel.aus_masken(np.frombuffer(maske, dtype=np.uint8))
    assert partien == zeile["partien"] and anzahl == zeile["aktualisierungen"]
    assert spiel.ausnutzbarkeit(pi) == pytest.approx(zeile["ausnutzbar"], abs=1e-12)


@pytest.mark.parametrize("name, gegner", [("selbstspiel", "selbst"), ("gegen_zufall", "zufall")])
def test_gespeicherter_spieler_passt_zum_lauf_mit_seed_0(werte, daten, name, gegner):
    zeile = next(z for z in daten["laeufe"] if z["gegner"] == gegner and z["seed"] == 0)
    assert werte[name][0] == pytest.approx(zeile["gegen_zufall"], abs=1e-12)
    assert werte[name][1] == pytest.approx(zeile["ausnutzbar"], abs=1e-12)
