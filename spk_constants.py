"""Konstanten: Spieler, Schwellen, Farben und Presets."""

SPIELER = ("gegen_zufall", "fehlerfrei", "fehlerfrei_zufall", "jaeger", "selbstspiel")
NAMEN = {
    "gegen_zufall": "Gelernt gegen Zufall",
    "fehlerfrei": "Fehlerfrei, gleichverteilt",
    "fehlerfrei_zufall": "Fehlerfrei, gegen Zufall gewählt",
    "jaeger": "Zufallsjäger",
    "selbstspiel": "Gelernt im Selbstspiel",
}
ERKLAERUNG = {
    "gegen_zufall": "Hat nur gegen einen zufällig ziehenden Gegner geübt (ein Lauf).",
    "fehlerfrei": "Gerechnet: zieht gleichverteilt unter allen Zügen, die bei bestem Spiel nichts verschenken.",
    "fehlerfrei_zufall": "Gerechnet: unter diesen fehlerfreien Zügen der, der gegen Zufall am meisten holt.",
    "jaeger": "Gerechnet: holt gegen den Zufallsspieler so viel wie möglich und achtet auf nichts sonst.",
    "selbstspiel": "Hat gegen sich selbst geübt (ein Lauf).",
}
GERECHNET = ("fehlerfrei", "fehlerfrei_zufall", "jaeger")
FARBEN = {"gegen_zufall": "#d62728", "fehlerfrei": "#2ca02c", "fehlerfrei_zufall": "#1f77b4", "jaeger": "#ff7f0e", "selbstspiel": "#9467bd"}
ROT, GELB, LEER = "#d62728", "#f2c744", "#e5e5e5"
GLEICH_ZUFALL = 0.05  # kleinere Unterschiede im Punktwert gegen Zufall heißen „etwa gleich“
GLEICH_AUS = 0.05     # ebenso bei der Ausnutzbarkeit

PRESETS = {
    "Gegen Zufall stark, immer schlagbar": {"a": "gegen_zufall", "b": "fehlerfrei"},
    "Fehlerfrei und bescheiden": {"a": "fehlerfrei", "b": "fehlerfrei_zufall"},
    "Bester gegen Zufall": {"a": "jaeger", "b": "fehlerfrei_zufall"},
}
PRESET_HELP = {
    "Gegen Zufall stark, immer schlagbar": "Ein gegen Zufall gelernter Spieler gegen einen fehlerfreien.",
    "Fehlerfrei und bescheiden": "Zwei Spieler ohne Schwäche, die gegen Zufall sehr verschieden abschneiden.",
    "Bester gegen Zufall": "Der Zufallsjäger gegen den gegen Zufall besten fehlerfreien Spieler.",
}
