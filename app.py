"""Wie stark ist er wirklich? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)

import streamlit as st

import spk_constants as C
import spk_evaluation as E
from spk_game import Spiel
from spk_layout import dunkles_design, kopf_css
from spk_match import brett_nach, staerkste_partie
from spk_players import alle_spieler
from spk_presets import init_session_state_defaults, load_permalink_settings, sidebar_presets, sync_query_params
from spk_visualization import build_brett, build_feld, build_punkte

modul_frisch.aktualisieren(__file__)

st.set_page_config(page_title="Wie stark ist er wirklich? – Sebastian Hanisch", layout="wide")


@st.cache_resource(show_spinner="Stellungen aufbauen und Spieler berechnen ...")
def _welt():
    spiel = Spiel()
    spiel.minimax()
    spieler = alle_spieler(spiel)
    zufall = spiel.gleichverteilt()
    werte = {name: (spiel.punktwert(pi, zufall), spiel.ausnutzbarkeit(pi)) for name, pi in spieler.items()}
    return spiel, spieler, werte


@st.cache_data(show_spinner=False)
def _daten():
    return E.lade_daten()


@st.cache_data(show_spinner="Stärkste Antwort rechnen ...")
def _partie(name: str):
    spiel, spieler, _ = _welt()
    return staerkste_partie(spiel, spieler[name])


st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("📏 Wie stark ist er wirklich?")
st.markdown(
    """
Fünf Spieler am selben Brett, **Mini-Vier-Gewinnt** (4 × 4, vier in einer Reihe). Wie gut ist jeder? Die einfachste Messung ist der
**Punktwert gegen Zufall**. Sagt er auch, wie **ausnutzbar** ein Spieler ist, also was die stärkste Antwort gegen ihn holt (0 = nichts,
1 = sie gewinnt immer, egal wer beginnt)? Weiter unten: die Wertungszahl, die stärkste Antwort Zug für Zug und die Grenzen.
"""
)

with st.expander("So wird gemessen", expanded=True):
    st.markdown(
        """
1. **Gegen Zufall:** das erwartete Ergebnis gegen einen Gegner, der immer zufällig zieht (+1 Sieg, 0 Remis, -1 Niederlage), einmal
   als erster und einmal als zweiter Spieler gemittelt.
2. **Ausnutzbar:** Für den Spieler wird die **stärkste Antwort** ausgerechnet, über alle Stellungen. Sie zeigt seine Schwächen.
3. Beides wird **exakt gerechnet**, nicht ausgewürfelt.
        """
    )

st.caption("🔗 Die Adresszeile spiegelt die Einstellungen wider: kopieren, um einen Fall zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()
    st.header("⚙️ Einstellungen")
    a = st.selectbox("Spieler A", C.SPIELER, format_func=C.NAMEN.get, key="spieler_a")
    st.caption(C.ERKLAERUNG[a])
    b = st.selectbox("Spieler B", C.SPIELER, format_func=C.NAMEN.get, key="spieler_b")
    st.caption(C.ERKLAERUNG[b])

sync_query_params({"spieler_a": a, "spieler_b": b})

spiel, spieler, werte = _welt()
daten = _daten()

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis")
for name, spalte in zip((a, b), st.columns(2)):
    with spalte:
        st.markdown(f"**{C.NAMEN[name]}**")
        m1, m2 = st.columns(2)
        m1.metric("Gegen Zufall", E.komma(werte[name][0]))
        m2.metric("Ausnutzbar", E.komma(werte[name][1]))

reiter_zufall, reiter_wertung = st.tabs(["Gegen Zufall", "Und eine Wertungszahl?"])
with reiter_zufall:
    st.plotly_chart(build_punkte(werte, (a, b)), width="stretch", key="punkte")
    lauf = {n: E.spanne(daten["laeufe"], g, "gegen_zufall") + E.spanne(daten["laeufe"], g, "ausnutzbar")[:2]
            for n, g in (("selbstspiel", "selbst"), ("gegen_zufall", "zufall"))}
    st.caption(
        "Drei Spieler sind gerechnet, zwei gelernt (je ein Lauf). Ausnutzbarkeit über "
        f"{lauf['selbstspiel'][2]} Läufe: Selbstspiel {E.spanne_text(*lauf['selbstspiel'][3:])}, gegen Zufall gelernt "
        f"{E.spanne_text(*lauf['gegen_zufall'][3:])} (Punktwert gegen Zufall {E.spanne_text(*lauf['gegen_zufall'][:2])})."
    )
with reiter_wertung:
    zaehlung = E.zaehle(daten["feld"])
    vorn, gute = E.spitze(daten["feld"])
    st.markdown(
        f"""
Eine **Wertungszahl** wie im Schach wird hier an die Ergebnisse **aller gegen alle** angepasst. Im Feld stehen **{zaehlung['spieler']} gelernte Spieler**
(verschiedene Übungsgegner, Lernraten, Anteile an Zufallszügen und Zufalls-Seeds), für jedes der {zaehlung['paare']} Paare ist das erwartete Ergebnis exakt gerechnet.
In **{zaehlung['wertung']}** Fällen liegt ein Spieler mehr als 20 Punkte vorn und ist trotzdem um mehr als 0,1 ausnutzbarer; beim
Punktwert gegen Zufall (gleich strenge Schwelle) sind es **{zaehlung['zufall']}**. Die Wertungszahl ordnet also seltener falsch, sagt aber
nicht, **wie groß** die Schwäche ist, und gilt nur für dieses Feld.

**An der Spitze irrt sie hier:** Über allen {gute} Spielern mit einer Ausnutzbarkeit unter 0,2 stehen {len(vorn)} Spieler mit
{" und ".join(E.komma(x) for x in vorn)}, allerdings nur um wenige Punkte.
"""
    )
    st.plotly_chart(build_feld(daten["feld"]), width="stretch", key="feld")

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage: Passt „besser gegen Zufall“ zu „weniger ausnutzbar“?")
art, text = E.verdikt(a, b, werte)
getattr(st, art)(text)
st.caption(f"Unterschiede unter {E.komma(C.GLEICH_ZUFALL)} heißen „etwa gleich“.")

st.markdown("---")

# --- Die stärkste Antwort ------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Die stärkste Antwort, Zug für Zug")
ziel = st.radio("Gegen wen?", (a, b) if a != b else (a,), format_func=C.NAMEN.get, horizontal=True, key="ziel")
partie = _partie(ziel)
farbe = ("Rot (beginnt)", "Gelb")[partie.antwort_rolle]
st.markdown(
    f"Gegen **{C.NAMEN[ziel]}** holt die stärkste Antwort im Mittel **{E.komma(partie.erwartet[0])}**, wenn sie beginnt, und "
    f"**{E.komma(partie.erwartet[1])}**, wenn der Spieler beginnt. In der Partie unten spielt sie **{farbe}** und **{E.ERGEBNIS_WORT[partie.ergebnis]}**. "
    "Hat der Spieler mehrere Züge zur Wahl, ist der für ihn ungünstigste gezeigt; im Mittel kann die Antwort also weniger holen."
)
if st.session_state.get("partie_von") != ziel:
    st.session_state["partie_von"] = ziel
    st.session_state["zug"] = 0
schritt = st.slider("Zug", 0, len(partie.zuege), key="zug")
feld, letztes = brett_nach(spiel, partie, schritt)
links, rechts = st.columns(2)
with links:
    st.plotly_chart(build_brett(feld, letztes), width="content", key=f"brett_{schritt}")
with rechts:
    if schritt == 0:
        st.info("Leeres Brett. Schieben Sie den Regler, um die Partie abzuspielen.")
    else:
        zug = partie.zuege[schritt - 1]
        wer = f"„{C.NAMEN[ziel]}“" if zug.vom_lerner else "Die stärkste Antwort"
        gute = ", ".join(str(c + 1) for c in zug.gute_spalten)
        satz = f"**Zug {schritt}:** {wer} setzt in Spalte **{zug.spalte + 1}**."
        if zug.spalte in zug.gute_spalten:
            st.success(f"{satz} Der Zug ist fehlerfrei (fehlerfreie Spalten: {gute}).")
        else:
            st.error(f"{satz} Das ist ein **Fehler**: fehlerfrei wären die Spalten {gute}.")
    st.caption("Fehlerfrei heißt: Der Zug verschenkt bei bestem Spiel beider Seiten nichts. Rot beginnt.")

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was das heißt |
|---|---|
| **Die stärkste Antwort lässt sich ausrechnen** | In der Regel nur bei kleinen Spielen. Bei Go oder StarCraft muss man sie annähern, etwa durch einen eigens dagegen trainierten Spieler; das zeigt dann nur eine Untergrenze. |
| **Gegen Zufall** | Ein bequemer Maßstab, aus dem man nicht verlässlich ablesen kann, wie jemand gegen gute Gegner steht. |
| **Wertungszahl** | Sie beschreibt die Ergebnisse gegen genau die Spieler im Feld. Mit anderen Spielern ändern sich die Zahlen. |
| **Zwei gelernte Spieler** | Je ein Lauf mit Lernrate 0,5 und 0,1 Zufallszügen; die Spannen über zehn Läufe stehen unter dem ersten Diagramm. |
| **Lernrate** | Im Mittel über zehn Läufe mit 0,3 Zufallszügen kommt der gegen Zufall Geübte mit Lernrate 1,0 nur auf 0,56 gegen Zufall, mit 0,5 auf 0,89. |
| **Brett** | Das Standardbrett der Reihe (4 Zeilen × 3 Spalten) lässt Vierer nur senkrecht zu, deshalb hier 4 × 4. |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
| Symbol | Bedeutung |
|---|---|
| $\pi$ | der untersuchte Spieler (Zugwahrscheinlichkeiten je Stellung) |
| $\beta$ | ein beliebiger Gegenspieler |
| $\rho$ | der Zufallsspieler |
| $u_1, u_2$ | erwartetes Ergebnis für den Anziehenden bzw. Nachziehenden |
| $v^*$ | Spielwert bei bestem Spiel (hier 0) |

**Gegen Zufall:** $\tfrac12 \big( u_1(\pi, \rho) + u_2(\rho, \pi) \big)$

**Ausnutzbarkeit:** $\tfrac12 \Big( \big(\max_\beta u_1(\beta, \pi) - v^*\big) + \big(\max_\beta u_2(\pi, \beta) + v^*\big) \Big)$

**Wertungszahl:** Die Zahlen $R_i$ werden so gewählt, dass die Erwartung $E_{ij} = 1 / (1 + 10^{(R_j - R_i)/400})$ zu den gerechneten Ergebnissen
passt (Summe je Spieler stimmt), mit $\sum_i R_i = 0$. Dafür zählt ein Sieg 1, ein Remis ½ und eine Niederlage 0.
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Adversarische Suche: Minimax bis Selbstspiel](https://sebastianhanisch.net/konzepte-adversarische-suche.html)."
)
