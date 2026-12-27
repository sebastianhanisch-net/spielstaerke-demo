"""Permalink (mit Prüfung der Werte) und Presets (Standardmuster aus dem Demo-Portfolio)."""

from dataclasses import dataclass

import streamlit as st

import spk_constants as C


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    default: str
    optionen: tuple


SETTING_SPECS = {
    "spieler_a": SettingSpec("a", "gegen_zufall", C.SPIELER),
    "spieler_b": SettingSpec("b", "fehlerfrei", C.SPIELER),
}
PRESET_KEYS = {"a": "spieler_a", "b": "spieler_b"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen, unbekannte Werte verwerfen."""
    if "permalink_loaded" in st.session_state:
        return
    for state_key, spec in SETTING_SPECS.items():
        wert = st.query_params.get(spec.url_param)
        if wert in spec.optionen:
            st.session_state[state_key] = wert
    st.session_state["permalink_loaded"] = True


def sync_query_params(werte):
    """`werte`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, wert in werte.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(wert)
    except Exception:
        pass


def apply_preset(name):
    """Setzt JEDEN Regler; ein Preset ohne Eintrag für einen Regler meint dessen Standardwert."""
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = C.PRESETS[name].get(key, SETTING_SPECS[state_key].default)


def aktives_preset():
    """Name des Presets, dessen Werte genau den aktuellen Einstellungen entsprechen, sonst None."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(
            st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
            for state_key, spec in SETTING_SPECS.items()
        ):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben."""
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispiel laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )
