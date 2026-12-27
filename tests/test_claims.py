"""Jede Zahl der README, aus den gerechneten Spielern und gespeicherten Läufen nachgerechnet."""

from pathlib import Path

import pytest

import spk_constants as C
import spk_evaluation as E

README = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("name", C.SPIELER)
def test_tabelle_der_spieler(werte, name):
    z, a = werte[name]
    assert f"| {C.NAMEN[name]} | {E.komma(z)} | {E.komma(a)} |" in README


def test_fehlerfrei_gegen_zufall_knapp_unter_dem_zufallsjaeger(werte):
    bester, jaeger = werte["fehlerfrei_zufall"], werte["jaeger"]
    assert f"bringt {E.komma(bester[0])}, nur knapp unter dem Zufallsjäger ({E.komma(jaeger[0])}), der dafür {E.komma(jaeger[1])} ausnutzbar" in README
    assert bester[0] < jaeger[0]


def test_der_gegen_zufall_gelernte_verliert_jede_partie_gegen_die_antwort(spiel, spieler):
    pi = spieler["gegen_zufall"]
    assert spiel.beste_antwort(0, pi)[0] == 1.0 and spiel.beste_antwort(1, pi)[0] == 1.0


def test_spannen_ueber_zehn_laeufe(daten):
    z = E.spanne(daten["laeufe"], "zufall", "gegen_zufall")
    a = E.spanne(daten["laeufe"], "zufall", "ausnutzbar")
    s = E.spanne(daten["laeufe"], "selbst", "ausnutzbar")
    assert z[2] == a[2] == s[2] == 10
    assert f"immer bei {E.komma(a[0])} (Punktwert gegen Zufall {E.komma(z[0])} bis {E.komma(z[1])})" in README
    assert E.komma(a[0]) == E.komma(a[1])
    assert f"liegt bei {E.komma(s[0])} bis {E.komma(s[1])}" in README


def test_wertungszahl_zaehlung(daten):
    z = E.zaehle(daten["feld"])
    assert f"über {z['spieler']} gelernte Spieler" in README
    assert f"Von {z['paare']} Paaren liegt ein Spieler in {z['wertung']} Fällen" in README
    assert f"sind es {z['zufall']} Fälle" in README


def test_spitze_der_wertungsliste(daten):
    vorn, gute = E.spitze(daten["feld"])
    text = " und ".join(E.komma(x) for x in vorn)
    assert f"Über allen {gute} Spielern mit einer Ausnutzbarkeit unter 0,2 stehen {len(vorn)} Spieler mit {text}" in README
    beste = max(f["wertung"] for f in daten["feld"])
    beste_gute = max(f["wertung"] for f in daten["feld"] if f["ausnutzbar"] < 0.2)
    assert beste - beste_gute < 5  # „nur um wenige Punkte“


def test_kleine_lernrate_noetig(daten):
    klein = E.mittel_feld(daten["feld"], "zufall", "a0.5_e0.3", "gegen_zufall")
    gross = E.mittel_feld(daten["feld"], "zufall", "a1.0_e0.3", "gegen_zufall")
    assert f"gegen Zufall nur auf {E.komma(gross)}, mit 0,5 auf {E.komma(klein)}" in README


def test_brett_stellungen_und_remis(spiel):
    assert f"{spiel.anzahl:,}".replace(",", ".") + " offene Stellungen" in README
    assert spiel.minimax()[0] == 0
