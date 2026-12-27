"""Die Spieler der Demo: drei werden gerechnet (ohne Zufall), zwei sind vorab gelernt (gierige Züge in spk_politiken.npz)."""

from pathlib import Path

import numpy as np

WURZEL = Path(__file__).resolve().parent
GERECHNET = ("fehlerfrei", "fehlerfrei_zufall", "jaeger")
GELERNT = ("selbstspiel", "gegen_zufall")


def _gleichverteilt_ueber(menge: np.ndarray) -> np.ndarray:
    return menge / menge.sum(axis=1, keepdims=True)


def fehlerfrei(spiel) -> np.ndarray:
    """Zieht gleichverteilt unter allen Zügen, die bei bestem Spiel nichts verschenken."""
    return _gleichverteilt_ueber(spiel.fehlerfreie_zuege())


def _beste_gegen_zufall(spiel, erlaubt: np.ndarray) -> np.ndarray:
    """Je Rolle die Züge aus `erlaubt`, die gegen den Zufallsspieler am meisten holen; gleich gute zu gleichen Teilen."""
    zufall = spiel.gleichverteilt()
    pi = np.zeros((spiel.anzahl, spiel.spalten))
    for rolle in (0, 1):
        vorzeichen = 1.0 if rolle == 0 else -1.0
        werte = np.zeros(spiel.anzahl)
        for n in range(len(spiel.beginn) - 2, -1, -1):
            a, b = spiel.beginn[n], spiel.beginn[n + 1]
            nach = spiel.nach[a:b]
            q = np.where(nach >= 0, werte[np.maximum(nach, 0)], vorzeichen * spiel.erg[a:b])
            if n % 2 == rolle:
                q = np.where(erlaubt[a:b], q, -np.inf)
                werte[a:b] = q.max(axis=1)
                pi[a:b] = _gleichverteilt_ueber(q >= werte[a:b, None] - 1e-12)
            else:
                werte[a:b] = (np.where(spiel.legal[a:b], q, 0.0) * zufall[a:b]).sum(axis=1)
    return pi


def fehlerfrei_gegen_zufall(spiel) -> np.ndarray:
    """Unter den fehlerfreien Zügen der, der gegen den Zufallsspieler am meisten holt."""
    return _beste_gegen_zufall(spiel, spiel.fehlerfreie_zuege())


def zufallsjaeger(spiel) -> np.ndarray:
    """Die stärkste Antwort auf den Zufallsspieler: holt gegen ihn so viel wie möglich, ohne sich um andere Gegner zu kümmern."""
    return _beste_gegen_zufall(spiel, spiel.legal)


def alle_spieler(spiel) -> dict:
    with np.load(WURZEL / "spk_politiken.npz") as daten:
        gelernt = {name: spiel.aus_masken(daten[name]) for name in GELERNT}
    return {"fehlerfrei": fehlerfrei(spiel), "fehlerfrei_zufall": fehlerfrei_gegen_zufall(spiel), "jaeger": zufallsjaeger(spiel), **gelernt}
