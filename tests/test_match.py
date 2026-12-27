"""Die gezeigte Partie der stärksten Antwort."""

import pytest

import spk_constants as C
from spk_match import brett_nach, staerkste_partie


@pytest.mark.parametrize("name", C.SPIELER)
def test_partie_ist_regelgerecht_und_passt_zu_ihrem_wert(spiel, spieler, werte, name):
    pi = spieler[name]
    p = staerkste_partie(spiel, pi)
    assert p.erwartet[p.antwort_rolle] == max(p.erwartet)
    assert sum(p.erwartet) / 2 == pytest.approx(werte[name][1], abs=1e-12)  # Spielwert 0: Mittel beider Rollen = Ausnutzbarkeit
    s = 0
    for i, zug in enumerate(p.zuege):
        assert zug.stellung == s and zug.spalte in spiel.zuege[s]
        assert zug.vom_lerner == (i % 2 != p.antwort_rolle)
        if zug.vom_lerner:
            assert pi[s, zug.spalte] > 0
        s = spiel.nach_liste[s][zug.spalte]
    assert s == -1


@pytest.mark.parametrize("name", ["fehlerfrei", "fehlerfrei_zufall"])
def test_gegen_fehlerfreie_spieler_endet_die_partie_remis(spiel, spieler, name):
    p = staerkste_partie(spiel, spieler[name])
    assert p.ergebnis == 0
    assert all(z.spalte in z.gute_spalten for z in p.zuege if z.vom_lerner)


def test_brett_nach_zuegen(spiel, spieler):
    p = staerkste_partie(spiel, spieler["jaeger"])
    leer, letztes = brett_nach(spiel, p, 0)
    assert letztes is None and not any(v for zeile in leer for v in zeile)
    feld, _ = brett_nach(spiel, p, len(p.zuege))
    assert sum(v != 0 for zeile in feld for v in zeile) == len(p.zuege)


@pytest.mark.parametrize("name", C.SPIELER)
def test_antwort_zeigt_keinen_unnoetigen_fehler(spiel, spieler, name):
    """Zeigt die stärkste Antwort einen Fehler, so hält kein fehlerfreier Zug ihren Wert."""
    pi = spieler[name]
    p = staerkste_partie(spiel, pi)
    _, werte, _ = spiel.beste_antwort(p.antwort_rolle, pi)
    vorzeichen = 1.0 if p.antwort_rolle == 0 else -1.0
    for zug in p.zuege:
        if zug.vom_lerner or zug.spalte in zug.gute_spalten:
            continue
        def wert(a):
            t = spiel.nach_liste[zug.stellung][a]
            return werte[t] if t >= 0 else vorzeichen * spiel.erg_liste[zug.stellung][a]
        assert all(wert(a) < wert(zug.spalte) - 1e-12 for a in zug.gute_spalten)
