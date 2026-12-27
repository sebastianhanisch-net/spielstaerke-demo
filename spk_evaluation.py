"""Kennzahlen, Wertungszahlen, Zählungen und Verdikte."""

import json
from pathlib import Path

import numpy as np

import spk_constants as C

WURZEL = Path(__file__).resolve().parent


def lade_daten() -> dict:
    return json.loads((WURZEL / "spk_daten.json").read_text(encoding="utf-8"))


def komma(x: float, stellen: int = 2) -> str:
    return f"{x:.{stellen}f}".replace(".", ",")


def spanne(laeufe: list[dict], gegner: str, feld: str) -> tuple[float, float, int]:
    werte = [z[feld] for z in laeufe if z["gegner"] == gegner]
    return min(werte), max(werte), len(werte)


def wertungszahlen(punkte: np.ndarray, schritte: int = 20000) -> np.ndarray:
    """Wertungszahlen auf der Elo-Skala aus erwarteten Punktwerten aller Paare (Bradley-Terry, Mittelwert 0)."""
    elo = np.zeros(len(punkte))
    for _ in range(schritte):
        erwartet = 1 / (1 + 10 ** ((elo[None, :] - elo[:, None]) / 400))
        np.fill_diagonal(erwartet, 0.5)
        abstand = punkte - erwartet
        np.fill_diagonal(abstand, 0.0)
        elo += 8 * abstand.sum(axis=1) * (100 / max(len(punkte), 100))
        elo -= elo.mean()
    return elo


def zaehle(feld: list[dict], schwelle_wertung: float = 20.0, schwelle_aus: float = 0.1) -> dict:
    """Geordnete Paare, bei denen ein Maß A klar vorn sieht (Schwelle), A aber klar ausnutzbarer ist. Die Schwelle für den Punktwert
    gegen Zufall ist derselbe Anteil an der Spanne aller Werte wie bei der Wertungszahl."""
    w = np.array([f["wertung"] for f in feld])
    z = np.array([f["gegen_zufall"] for f in feld])
    a = np.array([f["ausnutzbar"] for f in feld])
    schwelle_zufall = schwelle_wertung / float(np.ptp(w)) * float(np.ptp(z))
    ausnutzbarer = a[:, None] - a[None, :] > schwelle_aus
    return dict(spieler=len(feld), paare=len(feld) * (len(feld) - 1) // 2,
                wertung=int(((w[:, None] - w[None, :] > schwelle_wertung) & ausnutzbarer).sum()),
                zufall=int(((z[:, None] - z[None, :] > schwelle_zufall) & ausnutzbarer).sum()),
                schwelle_zufall=schwelle_zufall)


def spanne_text(von: float, bis: float) -> str:
    return f"immer {komma(von)}" if komma(von) == komma(bis) else f"{komma(von)} bis {komma(bis)}"


def mittel_feld(feld: list[dict], gegner: str, einstellung: str, merkmal: str) -> float:
    """Mittel über die Läufe eines Übungsgegners mit einer Einstellung wie a1.0_e0.3."""
    werte = [f[merkmal] for f in feld if f["name"].startswith(gegner + "_") and f["name"].endswith(einstellung)]
    return sum(werte) / len(werte)


def spitze(feld: list[dict], grenze_gut: float = 0.2, grenze_schwach: float = 0.5) -> tuple[list[float], int]:
    """Ausnutzbarkeit der stark ausnutzbaren Spieler, deren Wertungszahl über der aller wenig ausnutzbaren liegt, und deren Zahl."""
    gut = [f["wertung"] for f in feld if f["ausnutzbar"] < grenze_gut]
    vorn = sorted((f for f in feld if f["wertung"] > max(gut) and f["ausnutzbar"] > grenze_schwach), key=lambda f: -f["wertung"])
    return [f["ausnutzbar"] for f in vorn], len(gut)


def verdikt(a: str, b: str, werte: dict) -> tuple[str, str]:
    """(Art, Text): passt der Vorsprung gegen Zufall zur Ausnutzbarkeit? `werte[name]` = (gegen Zufall, ausnutzbar)."""
    za, aa = werte[a]
    zb, ab = werte[b]
    if a == b:
        return "info", "Wählen Sie zwei verschiedene Spieler."
    if abs(za - zb) < C.GLEICH_ZUFALL and abs(aa - ab) < C.GLEICH_AUS:
        return "info", "Beide Maße sehen die zwei etwa gleich."
    if abs(za - zb) < C.GLEICH_ZUFALL:
        besser = a if aa < ab else b
        return "warning", f"Gegen Zufall sehen beide etwa gleich aus, doch **{C.NAMEN[besser]}** ist deutlich weniger ausnutzbar."
    vorn, hinten = (a, b) if za > zb else (b, a)
    av, ah = werte[vorn][1], werte[hinten][1]
    zahlen = f"gegen Zufall {komma(werte[vorn][0])} gegen {komma(werte[hinten][0])}, ausnutzbar {komma(av)} gegen {komma(ah)}"
    if av > ah + C.GLEICH_AUS:
        return "error", f"**{C.NAMEN[vorn]}** ist gegen Zufall besser und trotzdem ausnutzbarer als **{C.NAMEN[hinten]}** ({zahlen})."
    if av < ah - C.GLEICH_AUS:
        return "success", f"**{C.NAMEN[vorn]}** ist gegen Zufall besser und auch weniger ausnutzbar als **{C.NAMEN[hinten]}** ({zahlen})."
    return "info", f"**{C.NAMEN[vorn]}** ist gegen Zufall besser, ausnutzbar sind beide etwa gleich ({zahlen})."


ERGEBNIS_WORT = {1: "gewinnt", 0: "kommt nur zum Remis", -1: "verliert"}
