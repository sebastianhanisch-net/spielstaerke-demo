"""Plotly-Figuren (feste Achsen, damit Touch-Scrollen nicht am Diagramm hängt)."""

import plotly.graph_objects as go

import spk_constants as C

_TEXTLAGE = {"gegen_zufall": "bottom center", "fehlerfrei": "bottom center", "fehlerfrei_zufall": "top center", "jaeger": "bottom left",
             "selbstspiel": "top center"}


def build_punkte(werte: dict, gewaehlt: tuple) -> go.Figure:
    """Die fünf Spieler: waagerecht der Punktwert gegen Zufall, senkrecht die Ausnutzbarkeit."""
    fig = go.Figure()
    for name in C.SPIELER:
        z, a = werte[name]
        gross = name in gewaehlt
        fig.add_trace(go.Scatter(
            x=[z], y=[a], mode="markers+text", text=[C.NAMEN[name]], textposition=_TEXTLAGE[name],
            marker=dict(size=18 if gross else 12, color=C.FARBEN[name], line=dict(color="#111111", width=2 if gross else 0)),
            hovertemplate=f"{C.NAMEN[name]}<br>gegen Zufall %{{x:.2f}}, ausnutzbar %{{y:.2f}}<extra></extra>", showlegend=False))
    fig.update_xaxes(title="Punktwert gegen Zufall (1 = gewinnt immer)", range=[0.4, 1.12], fixedrange=True)
    fig.update_yaxes(title="ausnutzbar (0 = gar nicht)", range=[-0.15, 1.2], fixedrange=True)
    fig.update_layout(height=430, margin=dict(l=10, r=10, t=10, b=10))
    return fig


def build_feld(feld: list[dict]) -> go.Figure:
    """Alle gelernten Politiken: waagerecht die Wertungszahl, senkrecht die Ausnutzbarkeit."""
    fig = go.Figure(go.Scatter(
        x=[f["wertung"] for f in feld], y=[f["ausnutzbar"] for f in feld], mode="markers",
        marker=dict(size=9, color=[f["gegen_zufall"] for f in feld], colorscale="Viridis", colorbar=dict(title="gegen<br>Zufall")),
        hovertemplate="Wertungszahl %{x:.0f}, ausnutzbar %{y:.2f}<extra></extra>"))
    fig.update_xaxes(title="Wertungszahl im Feld (Elo-Skala, Mittel 0)", fixedrange=True)
    fig.update_yaxes(title="ausnutzbar (0 = gar nicht)", range=[-0.05, 1.08], fixedrange=True)
    fig.update_layout(height=430, margin=dict(l=10, r=10, t=10, b=10))
    return fig


def build_brett(feld, letztes) -> go.Figure:
    """Brett als Kreise; `letztes` = (Zeile von oben, Spalte) des letzten Zugs."""
    zeilen, spalten = len(feld), len(feld[0])
    farben = {0: C.LEER, 1: C.ROT, 2: C.GELB}
    x, y, farbe, rand, breite = [], [], [], [], []
    for z in range(zeilen):
        for s in range(spalten):
            x.append(s + 1)
            y.append(zeilen - z)
            farbe.append(farben[feld[z][s]])
            neu = letztes == (z, s)
            rand.append("#3b82f6" if neu else "#999999")
            breite.append(5 if neu else 1)
    fig = go.Figure(go.Scatter(x=x, y=y, mode="markers", hoverinfo="skip",
                               marker=dict(size=40, color=farbe, line=dict(color=rand, width=breite))))
    fig.update_xaxes(range=[0.4, spalten + 0.6], tickvals=list(range(1, spalten + 1)), side="top", showgrid=False, zeroline=False,
                     fixedrange=True, title="Spalte")
    fig.update_yaxes(range=[0.4, zeilen + 0.6], visible=False, fixedrange=True)
    fig.update_layout(height=320, width=320, margin=dict(l=10, r=10, t=50, b=10), showlegend=False)
    return fig
