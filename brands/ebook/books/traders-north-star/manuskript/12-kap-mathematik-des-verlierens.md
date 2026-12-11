# Die Mathematik des Verlierens

<p class="lead">Ein Verlust von 50 % braucht danach einen Gewinn von 100 %, nur um wieder bei null zu sein. Wer diesen einen Satz wirklich verstanden hat, tradet anders.</p>

Max ist 34, Elektriker und hat sich mit 8.000 Euro ein Tradingkonto eröffnet. Im ersten Monat macht er 20 % Plus. Er fühlt sich wie ein Naturtalent. Im zweiten Monat verliert er 20 %. „Kein Problem“, denkt er, „dann bin ich wieder bei null.“

Ist er aber nicht.

## Verluste und Gewinne sind nicht symmetrisch

Rechnen wir nach: 8.000 € plus 20 % sind 9.600 €. Davon 20 % Verlust sind 1.920 €. Übrig bleiben **7.680 €**. Max hat 320 Euro weniger als am Anfang, obwohl er „gleich viel“ gewonnen wie verloren hat.

Der Grund ist simpel und gnadenlos: Ein Verlust verkleinert die Basis, von der aus du wieder aufholen musst. Je größer der Verlust, desto steiler wird der Weg zurück.

<div class="tabelle-titel">Der Weg zurück</div>

| Verlust | Nötiger Gewinn, um wieder bei null zu sein |
|---|---|
| −10 % | +11,1 % |
| −20 % | +25,0 % |
| −30 % | +42,9 % |
| −40 % | +66,7 % |
| −50 % | **+100,0 %** |
| −75 % | **+300,0 %** |
| −90 % | **+900,0 %** |

Schau dir die Tabelle eine Minute lang an. Bis etwa 20 % Verlust ist der Weg zurück unangenehm, aber machbar. Ab 40 % wird es schwer. Ab 50 % brauchst du eine Verdopplung, also genau die Art von Ergebnis, die selbst sehr gute Profis nicht planbar erreichen.

<div class="merke" markdown="1">
Deine erste Aufgabe als Trader ist nicht, Geld zu verdienen. Deine erste Aufgabe ist, **keine großen Verluste zuzulassen**. Kleine Verluste sind Betriebskosten. Große Verluste sind Lebensgefahr für dein Konto.
</div>

## Verlustserien sind normal, nicht die Ausnahme

Jetzt kommt der Teil, der fast alle Anfänger überrascht. Selbst wenn deine Regeln gut sind, wirst du Serien von Verlusten erleben, die sich länger anfühlen, als „eigentlich möglich“ sein dürfte.

Nehmen wir an, deine Trefferquote liegt bei 50 %, wie bei einem Münzwurf. Wie wahrscheinlich ist es, dass du innerhalb von 100 Trades irgendwann eine Serie von Verlusten hintereinander erlebst? Wir haben es 100.000-mal am Computer simuliert:

<div class="tabelle-titel">Verlustserien innerhalb von 100 Trades (Trefferquote 50 %)</div>

| Mindestens … Verluste am Stück | Wahrscheinlichkeit |
|---|---|
| 5 | ca. 81 % |
| 6 | ca. 55 % |
| 7 | ca. 32 % |
| 8 | ca. 17 % |
| 10 | ca. 5 % |

<p class="quelle">Eigene Monte-Carlo-Simulation, 100.000 Durchläufe. Bei 40 % Trefferquote liegt die Wahrscheinlichkeit für mindestens 8 Verluste am Stück schon bei rund 50 %.</p>

Lies das noch einmal: Mit einer Strategie, die so oft gewinnt wie verliert, erlebst du innerhalb von 100 Trades mit hoher Wahrscheinlichkeit **fünf oder mehr Verluste hintereinander**. Das ist kein Pech. Das ist Statistik.

Und bei vielen sinnvollen Strategien liegt die Trefferquote eher bei 35 bis 45 %, weil die Gewinner dafür größer sind als die Verlierer. Dann werden lange Serien noch wahrscheinlicher.

## Was eine Serie mit deinem Konto macht

Jetzt verbinden wir beides: Verlustserien und die Asymmetrie aus der Tabelle oben. Entscheidend ist dabei, wie viel deines Kontos du pro Trade riskierst.

<div class="tabelle-titel">Kontostand nach 10 Verlusten in Folge</div>

| Risiko pro Trade | Verbleibendes Konto | Nötiger Gewinn zurück auf null |
|---|---|---|
| 1 % | 90,4 % | +10,6 % |
| 2 % | 81,7 % | +22,4 % |
| 5 % | 59,9 % | +67,0 % |
| 10 % | 34,9 % | **+186,8 %** |

Mit 1 % Risiko ist eine böse Serie ein schlechter Monat. Mit 10 % Risiko ist dieselbe Serie das Ende deines Kontos, zumindest praktisch. Es ist **dieselbe Serie**. Der Unterschied ist allein die Größe deiner Positionen.

## Das Experiment, das alles erklärt

Um das ganz deutlich zu machen, haben wir eine Strategie simuliert, die per Definition einen Vorteil hat: 40 % Trefferquote, und jeder Gewinner bringt doppelt so viel wie jeder Verlierer kostet. Der Erwartungswert ist also positiv. (In der Realität weißt du so etwas vorher nie sicher, aber nehmen wir es einmal an.)

Dann haben wir dieselbe Strategie 20.000-mal über je 200 Trades laufen lassen. Einziger Unterschied: das Risiko pro Trade.

<div class="tabelle-titel">Dieselbe Strategie, unterschiedliches Risiko pro Trade</div>

| Risiko pro Trade | Wahrscheinlichkeit, unterwegs die Hälfte des Kontos zu verlieren | Wahrscheinlichkeit, nach 200 Trades im Minus zu sein |
|---|---|---|
| 1 % | praktisch 0 % | ca. 3 % |
| 2 % | ca. 0,1 % | ca. 3 % |
| 5 % | ca. 10 % | ca. 7 % |
| 10 % | ca. 43 % | ca. 17 % |
| 20 % | **ca. 83 %** | **ca. 48 %** |

<p class="quelle">Eigene Monte-Carlo-Simulation, 20.000 Durchläufe, ohne Kosten. Hypothetisches Rechenbeispiel, keine Aussage über reale Strategien oder zukünftige Ergebnisse.</p>

Das ist die vielleicht wichtigste Tabelle in diesem Buch. Mit 20 % Risiko pro Trade verliert man in über acht von zehn Fällen unterwegs die Hälfte des Kontos, und fast jeder Zweite liegt am Ende im Minus, **obwohl die Strategie gut ist**.

Max hatte keine schlechte Strategie. Max hatte zu große Positionen.

<div class="merke" markdown="1">
Eine gute Strategie mit zu viel Risiko ist eine schlechte Strategie. Die Positionsgröße entscheidet darüber, ob du die normalen Schwankungen überlebst, lange bevor deine Strategie zeigen kann, ob sie etwas taugt.
</div>

## Warum sich das trotzdem falsch anfühlt

Wenn die Mathematik so klar ist, warum riskieren dann so viele zu viel? Weil 1 % Risiko sich *langweilig* anfühlt. Bei einem Konto von 5.000 Euro sind das 50 Euro pro Trade. Wer gerade ein Video gesehen hat, in dem jemand an einem Tag 3.000 Euro „gemacht“ hat, empfindet 50 Euro als lächerlich.

Aber genau diese Langeweile ist der Schutz. Sie hält dich lange genug im Spiel, um zu lernen, ob du einen Vorteil hast. Wer gleich zu Beginn groß setzt, findet das nie heraus, weil sein Konto vorher verschwindet.

<div class="zitat">Schnell reich werden ist das Versprechen. Lange genug überleben ist die Strategie.</div>

<div class="uebung" markdown="1">
**Übung: Deine persönliche Schmerzgrenze.** Nimm dein Tradingkonto (oder den Betrag, den du einsetzen möchtest). Rechne aus, wie viel Euro 1 %, 2 % und 5 % davon sind. Dann stell dir vor, du verlierst diesen Betrag zehnmal hintereinander. Bei welcher Zeile würdest du nachts nicht mehr schlafen? Die Zeile darüber ist dein Maximum. Für den Anfang empfehlen wir dir trotzdem die erste: 1 %.
</div>

Im nächsten Teil machen wir aus dieser Erkenntnis ein Werkzeug: Du lernst, wie du für jeden einzelnen Trade auf den Euro genau berechnest, wie groß deine Position sein darf.
