# Stromrechnungen prüfen mit Python und SQL

**Welche Belege kann der Kundenservice direkt nachrechnen und welche muss die Stammdatenpflege zuerst klären?**

[Interaktive Prüfliste herunterladen](https://raw.githubusercontent.com/Ahmad-chuqeir/Ahmad-chuqeir/main/energy-billing-audit/dashboard.html) · [SQL-Prüfregeln](audit.sql) · [Tests](test_audit.py)

Die HTML-Datei lokal speichern und im Browser öffnen. Sie funktioniert offline. Die Suche findet Beleg- und Vertragsnummern. Der CSV-Export enthält alle gefilterten Zeilen in Cent, auch die auf weiteren Seiten.

![Von 4843 Belegen sind 4450 rechnerisch korrekt, 160 weisen eine Preisdifferenz auf, 233 benötigen Klärung.](overview.svg)

## Einen Fall nachvollziehen

Suche nach **R02888**. Vertrag V0239 sieht im September 2025 einen Grundpreis von 9,00 € und 34 ct/kWh vor. Bei 149 kWh ergeben sich 9,00 € + 50,66 € = **59,66 €**. Auf dem Beleg stehen 114,59 €. Der Kundenservice sollte die Differenz von **54,93 €** prüfen.

Wähle anschließend **Doppelbeleg**. Bei zwei Rechnungen für denselben Vertragsmonat ist unklar, ob eine die andere ersetzt. Die Ansicht zeigt die zweite Belegnummer. Bis zur Prüfung bleiben beide Differenzen leer.

## Ergebnisse des simulierten Jahres

| Prüfgrund | Belege | Vorgehen |
|---|---:|---|
| Zu hoch | 105 | 3.016,09 € mögliche Überberechnung prüfen |
| Zu niedrig | 55 | 1.568,66 € mögliche Unterberechnung prüfen |
| Doppelbeleg | 86 | 43 Paare im Journal abgleichen |
| Messwert fehlt | 57 | Ablesung anfordern |
| Vertrag fehlt | 54 | Vertragsnummer abgleichen |
| Messwert negativ | 36 | Zählerwechsel oder Eingabefehler klären |

Die beiden Beträge bleiben getrennt. Eine Verrechnung würde verdecken, wie viele Kunden von einer möglichen Überberechnung betroffen sind. Die Werte sind simuliert und belegen keine realen Einsparungen.

## Reproduzieren

Python 3.10+ mit SQLite ab 3.25 genügt. Im Projektordner ausführen.

```bash
python -m unittest -v
python audit.py
```

[audit.py](audit.py) simuliert 400 Verträge über zwölf Monate mit festem Seed 73. SQLite verknüpft Rechnungen, Vertragsstamm und Messwerte per LEFT JOIN. Ein Fenster zählt Belege je Vertragsmonat. Die erste zutreffende Regel in [audit.sql](audit.sql) bestimmt den Prüfgrund. Beträge werden in ganzen Cent berechnet.

Das Skript erzeugt cases.csv und dashboard.html aus der Vorlage dashboard.template. Die Grafik und die Kennzahlen in diesem Text dokumentieren den Standardlauf. Die Tests prüfen unter anderem Cent-Grenzen, fehlende Daten, Nullverbrauch, Monatswechsel und die vollständige Zuordnung aller Belege.

## Grenzen

KI-gestütztes Portfolio-Projekt mit ausschließlich synthetischen Daten. Das Modell nimmt einen konstanten Tarif und eine Rechnung pro Vertrag und Monat an. Abschläge, Einspeisung, Stornos, Steuern und untermonatige Tarifwechsel sind nicht separat modelliert. Ein produktiver Abgleich müsste zuerst Rechnungstypen und Gültigkeitszeiträume berücksichtigen.
