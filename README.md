# Wie stark ist er wirklich? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-spielstaerke-demo.streamlit.app/)**

Stück der Reihe **Adversarische Suche: Minimax bis Selbstspiel** in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“.

Fünf Spieler am selben Brett, **Mini-Vier-Gewinnt** (4 × 4, vier in einer Reihe). Die einfachste Messung ihrer Stärke ist der Punktwert gegen einen Zufallsspieler. Sagt er auch, ob man sie ausnutzen kann?

## Kernfrage

Passt „besser gegen Zufall“ zu „weniger ausnutzbar“? Gemessen wird beides exakt: der **Punktwert gegen Zufall** (+1 Sieg, 0 Remis, −1 Niederlage) und die **Ausnutzbarkeit** (was die stärkste Antwort gegen den Spieler mehr holt als bei bestem Spiel möglich wäre; 0 = nichts, 1 = sie gewinnt immer, egal wer beginnt).

## Befunde

| Spieler | gegen Zufall | ausnutzbar |
|---|---|---|
| Gelernt gegen Zufall | 0,86 | 1,00 |
| Fehlerfrei, gleichverteilt | 0,62 | 0,00 |
| Fehlerfrei, gegen Zufall gewählt | 0,95 | 0,00 |
| Zufallsjäger | 0,96 | 0,50 |
| Gelernt im Selbstspiel | 0,62 | 0,15 |

* **Ein gutes Ergebnis gegen Zufall sagt nicht, ob man einen Spieler ausnutzen kann.** Der gegen Zufall Gelernte schneidet gegen Zufall deutlich besser ab als der fehlerfreie gleichverteilte Spieler und verliert trotzdem jede Partie gegen die stärkste Antwort.
* **Fehlerfrei und stark gegen Zufall geht zusammen:** Unter den fehlerfreien Zügen den gegen Zufall besten zu wählen bringt 0,95, nur knapp unter dem Zufallsjäger (0,96), der dafür 0,50 ausnutzbar ist.
* **Über 10 Läufe mit dieser Einstellung** bleibt der gegen Zufall Gelernte immer bei 1,00 (Punktwert gegen Zufall 0,82 bis 0,90), der Selbstspieler liegt bei 0,14 bis 0,16.
* **Wertungszahl (Elo-Skala) über 100 gelernte Spieler:** Von 4950 Paaren liegt ein Spieler in 80 Fällen mehr als 20 Punkte vorn und ist trotzdem um mehr als 0,1 ausnutzbarer. Beim Punktwert gegen Zufall (Schwelle mit demselben Anteil an der Spanne) sind es 2105 Fälle.
* **An der Spitze irrt auch die Wertungszahl:** Über allen 38 Spielern mit einer Ausnutzbarkeit unter 0,2 stehen 2 Spieler mit 0,83 und 0,87, allerdings nur um wenige Punkte.

## Modell

* **Spiel:** 4 × 4, vier in einer Reihe, mit Schwerkraft; 134.289 offene Stellungen, bei bestem Spiel remis.
* **Gerechnete Spieler (ohne Zufall):** *fehlerfrei gleichverteilt* zieht unter allen Zügen, die nichts verschenken; *fehlerfrei gegen Zufall gewählt* nimmt davon den gegen Zufall besten; der *Zufallsjäger* holt gegen Zufall so viel wie möglich und achtet auf nichts sonst.
* **Gelernte Spieler:** tabellarisches Q-Learning mit Lernrate 0,5 und 1 von 10 Zügen zufällig; Selbstspiel über 1 Million Partien, gegen Zufall über 2 Millionen (etwa gleich viele Aktualisierungen). Gezeigt wird der Lauf mit Seed 0.
* **Brett:** Das Standardbrett der Reihe (4 Zeilen × 3 Spalten) lässt Vierer nur senkrecht zu, deshalb hier 4 × 4.

## Methodik

Beide Maße werden rückwärts über alle Stellungen gerechnet; die stärkste Antwort ist exakt, nicht angenähert. Die Wertungszahl passt an die exakten erwarteten Ergebnisse aller Paare an (Bradley-Terry auf der Elo-Skala, Mittel 0). `tools/train.py` rechnet einen Übungslauf, `tools/wertung.py` baut daraus `spk_daten.json` und `spk_politiken.npz`.

## Befunde und Korrekturen gegenüber dem Plan

* Mit mehr Läufen und Spielern als in den Vorversuchen haben sich die Zahlen verschoben; die Aussagen blieben.
* Neu gegenüber dem Plan: die zwei stark ausnutzbaren Spieler an der Spitze der Wertungsliste.
* Die gegen Zufall gelernte Fassung braucht hier die kleine Lernrate: Im Mittel über 10 Läufe mit 0,3 Zufallszügen kommt sie mit Lernrate 1,0 gegen Zufall nur auf 0,56, mit 0,5 auf 0,89.

## Ehrliche Grenzen

* Die stärkste Antwort lässt sich in der Regel nur bei kleinen Spielen ausrechnen. Bei großen muss man sie annähern, etwa durch einen eigens dagegen trainierten Spieler; das ergibt nur eine Untergrenze.
* Die Wertungszahl beschreibt die Ergebnisse gegen genau die Spieler im Feld, und das Feld besteht aus Läufen eines Lernverfahrens. Mit anderen Spielern ändern sich die Zahlen.
* Fünf ausgewählte Spieler sind Beispiele, keine Stichprobe.

## Verifikation

* **Umfang:** 92 Tests (`pytest tests/`).
* **Gegenrechnung:** `tests/test_oracle_spielstaerke.py` rechnet die Punktwerte gegen Zufall für zwei der gerechneten Spieler mit eigenem Brett und eigener Rekursion nach.
* **Handbeispiel:** `tests/test_handbeispiel.py` zeigt an einem Spiel mit drei Ästen einen Spieler, der gegen Zufall besser und trotzdem ganz ausnutzbar ist.
* **Nachrechnen:** `tests/test_players.py` trainiert die ersten 10.000 Partien neu und verlangt bitgleiche Zahlen; `tests/test_claims.py` prüft die Ergebniszahlen dieses Textes.
* **Oberfläche:** AppTest-Rauchtest, Presets, Layout, Footer.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `spk_game.py` | Spiel, exakte beste Antwort, Ausnutzbarkeit |
| `spk_players.py` | Die fünf Spieler |
| `spk_learn.py`, `spk_rng.py` | Q-Learning und SplitMix64 |
| `spk_match.py` | Die Partie der stärksten Antwort |
| `spk_evaluation.py` | Wertungszahlen, Zählungen, Verdikte |
| `spk_constants.py`, `spk_presets.py`, `spk_layout.py` | Einstellungen, Presets, Kopf |
| `spk_visualization.py` | Abbildungen |
| `modul_frisch.py` | Lädt Hilfsmodule nach einem Update neu |
| `spk_daten.json`, `spk_politiken.npz` | Läufe, Wertungsfeld und gierige Züge der zwei gelernten Spieler |
| `tools/` | Läufe rechnen und werten |
| `tests/` | siehe Verifikation |

## Bewusst nicht umgesetzt

Angenäherte stärkste Antworten durch trainierte Angreifer, weitere Wertungsverfahren (siehe die Elo- und Bradley-Terry-Demos), größere Bretter, ein Training in der App.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Adversarische Suche: Minimax bis Selbstspiel](https://sebastianhanisch.net/konzepte-adversarische-suche.html).
