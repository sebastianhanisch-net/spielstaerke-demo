"""Presets und Permalink."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

import spk_constants as C
import spk_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def test_jedes_preset_setzt_nur_bekannte_spieler():
    for name, preset in C.PRESETS.items():
        assert preset["a"] in C.SPIELER and preset["b"] in C.SPIELER and preset["a"] != preset["b"], name
        assert name in C.PRESET_HELP


def test_erstes_preset_entspricht_den_standardwerten():
    assert next(iter(C.PRESETS.values())) == {"a": P.SETTING_SPECS["spieler_a"].default, "b": P.SETTING_SPECS["spieler_b"].default}


def test_permalink_wird_uebernommen_und_unbekanntes_verworfen():
    at = AppTest.from_file(APP, default_timeout=300)
    at.query_params["a"] = "jaeger"
    at.query_params["b"] = "niemand"
    at.run()
    assert not at.exception
    assert at.sidebar.selectbox(key="spieler_a").value == "jaeger"
    assert at.sidebar.selectbox(key="spieler_b").value == "fehlerfrei"


def test_wechsel_der_spieler_setzt_zug_und_partie_zurueck():
    at = AppTest.from_file(APP, default_timeout=300)
    at.run()
    at.slider(key="zug").set_value(3).run()
    at.sidebar.selectbox(key="spieler_a").set_value("jaeger").run()
    assert not at.exception and at.slider(key="zug").value == 0
    at.sidebar.selectbox(key="spieler_a").set_value("fehlerfrei").run()  # beide gleich: nur noch ein Ziel wählbar
    assert not at.exception, [str(e) for e in at.exception]
