# Die richtige Positionsgröße

<p class="lead">Die Frage ist nie „Wie viel will ich kaufen?“. Die Frage ist „Wie viel darf ich kaufen, damit ein Fehler mich genau so viel kostet, wie ich vorher entschieden habe?“</p>

Max kaufte früher nach Gefühl. Mal 50 Aktien, mal 200, je nachdem, wie überzeugt er war. Das Ergebnis: Seine größten Positionen waren die, bei denen er am aufgeregtesten war. Und Aufregung ist ein schlechter Ratgeber.

Mit einer einzigen Formel hört dieses Raten auf.

## Die Formel

<div class="formel">
Stückzahl = Risiko in Euro ÷ Risiko pro Stück<br><br>
Risiko in Euro = Kontostand × Risiko-Prozent<br>
Risiko pro Stück = Abstand zwischen Einstieg und Stop-Loss
</div>

Das ist alles. Drei Zahlen, eine Division. Und trotzdem machen das die wenigsten Anfänger.

## Beispiel 1: Aktie

- Kontostand: **10.000 €**
- Risiko pro Trade: **1 %** → 100 €
- Geplanter Einstieg: **50,00 €**
- Stop-Loss (dort, wo die Idee falsch wäre): **47,50 €**
- Risiko pro Aktie: 50,00 € − 47,50 € = **2,50 €**

<div class="formel">
Stückzahl = 100 € ÷ 2,50 € = <b>40 Aktien</b><br>
Positionswert = 40 × 50 € = 2.000 €
</div>

Du kaufst also 40 Aktien für 2.000 €. Wird der Stop ausgelöst, verlierst du 100 €, also genau 1 % deines Kontos, plus Gebühren.

Beachte, was hier passiert ist: **Der Stop bestimmt die Positionsgröße, nicht umgekehrt.** Du legst zuerst fest, wo deine Idee falsch wäre. Daraus ergibt sich, wie viel du kaufen darfst.

## Beispiel 2: Gleiche Aktie, weiterer Stop

Angenommen, die Aktie schwankt stark, und ein sinnvoller Stop liegt erst bei 45,00 €.

<div class="formel">
Risiko pro Aktie = 50,00 € − 45,00 € = 5,00 €<br>
Stückzahl = 100 € ÷ 5,00 € = <b>20 Aktien</b>
</div>

Der Stop ist doppelt so weit weg, also halbiert sich die Position. Dein Risiko bleibt gleich: 100 €. So passt sich deine Positionsgröße automatisch an unruhige und ruhige Märkte an.

<div class="merke" markdown="1">
Weiter Stop → kleinere Position. Enger Stop → größere Position. **Das Risiko in Euro bleibt immer gleich.**
</div>

## Beispiel 3: Hebelprodukte und Devisen

Bei Hebelprodukten wie CFDs, Futures oder Devisen rechnest du nicht in „Euro pro Aktie“, sondern in „Wert pro Punkt“ (oder pro Pip). Das Prinzip bleibt identisch:

<div class="formel">
Positionsgröße = Risiko in Euro ÷ (Stop-Abstand in Punkten × Wert pro Punkt)
</div>

Ein vereinfachtes Beispiel: Dein Risiko sind 100 €. Dein Stop liegt 40 Punkte vom Einstieg entfernt. Bei deinem Produkt ist ein Punkt pro Kontrakt 1 € wert.

<div class="formel">
Positionsgröße = 100 € ÷ (40 × 1 €) = <b>2,5 Kontrakte</b> → abgerundet: 2 Kontrakte
</div>

Den genauen „Wert pro Punkt“ findest du in den Produktinformationen deines Anbieters. Prüfe ihn einmal sorgfältig, bevor du das erste Mal mit echtem Geld handelst. Bei Devisen hängt er zusätzlich von der Kontowährung ab.

<div class="warnung" markdown="1">
**Immer abrunden, nie aufrunden.** Wenn die Formel 2,5 ergibt, handelst du 2. Aufrunden heißt, dass du mehr riskierst, als du beschlossen hast. Wenn die Formel weniger als die kleinste handelbare Einheit ergibt, ist der Trade für dein Konto zu groß. Dann lässt du ihn aus.
</div>

## Die Kosten mitrechnen

Gebühren, Spread und mögliche Slippage gehören in dein Risiko. Ein sauberer Weg: Du ziehst die geschätzten Kosten vorher vom Risikobudget ab.

<div class="beispiel" markdown="1">
Risiko 100 €, geschätzte Kosten für Kauf und Verkauf 8 €. Für die Formel bleiben 92 €. Bei 2,50 € Risiko pro Aktie sind das 36,8, also **36 Aktien** statt 40.
</div>

Das sieht kleinlich aus. Aber wer jeden Trade 8 % mehr riskiert als geplant, riskiert in Wahrheit 1,08 % statt 1 %. Über Hunderte Trades summiert sich das.

## Mehrere Positionen gleichzeitig

Wenn du drei Trades gleichzeitig offen hast, die alle von derselben Bewegung abhängen, zum Beispiel drei Technologieaktien oder drei Devisenpaare mit US-Dollar, dann hast du nicht dreimal 1 % Risiko. Du hast eher einmal 3 %, denn wenn es schiefgeht, geht es oft gemeinsam schief.

Eine einfache Faustregel für den Anfang:

- **Gesamtrisiko aller offenen Positionen: höchstens 3 %.**
- Ähnliche Positionen zählen zusammen. Bei Zweifeln riskierst du pro Position weniger.

## Der Rechner, den du immer dabeihast

Am Ende des Buches findest du eine Tabelle, aus der du die Positionsgröße für gängige Kontostände und Stop-Abstände direkt ablesen kannst. Noch besser: Lege dir eine einfache Tabellenkalkulation an mit drei Eingabefeldern (Konto, Einstieg, Stop) und einem Ergebnisfeld. Das dauert zehn Minuten und schützt dich für immer vor „Bauchgefühl-Größen“.

<div class="uebung" markdown="1">
**Übung: Drei Trockenübungen.** Nimm drei beliebige Kurse aus einem Chart. Lege für jeden einen Einstieg und einen Stop fest, ohne zu handeln. Berechne die Stückzahl für dein Konto bei 1 % Risiko, inklusive Kosten. Wenn du für alle drei unter zwei Minuten brauchst, bist du bereit für das nächste Kapitel.
</div>
