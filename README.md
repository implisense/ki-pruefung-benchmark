# KI-Prüfung-Benchmark

Wie zuverlässig prüfen Sprachmodelle Unternehmen auf Ausschlusskriterien? Ein Praxisvergleich von drei Modellen an 25 deutschen Unternehmen.

Welle 1, Dezember 2026 · [Implisense GmbH](https://implisense.com)

**English summary.** Organisations screen potential partners, suppliers or donors against exclusion criteria such as arms, fossil energy or corruption. We measured how well three language models (Claude Opus 5.5, GPT-6.2 Astra, GLM-5.3) do this from a fixed set of researched sources for 25 German companies, three runs each. Each model sets a traffic light (green, yellow, red) for ten criteria. The main metric is the share of reference findings a model sets to green. Results: Share of reference findings missed: Claude Opus 5.5 10.6%, GPT-6.2 Astra 18.0%, GLM-5.3 22.8%. Red reference findings set to green: Claude Opus 5.5 0 of 69, GPT-6.2 Astra 0 of 69, GLM-5.3 8 of 69. The reference labels were produced by another language model (Claude Fable 5.2), not by humans, and an independent judge model rates the traffic lights of all three participants about the same. Read the ranking with caution; the error patterns are the more robust result. This repository contains prompts, criteria, pseudonymised reference labels, per-run results and the evaluation code. Source texts and full dossiers are not included.

## Aufgabe

Zu jedem Unternehmen liegt eine Sammlung recherchierter Quellen vor: Webseiten, Presseberichte, Registerdaten. Das Modell schreibt daraus ein Dossier. Kern des Dossiers sind zehn Ausschlusskriterien (K1 bis K10, siehe [`kriterien/`](kriterien/kriterien.md)), jeweils mit einer Ampel:

- **grün:** kein belastbarer Hinweis
- **gelb:** Verdacht, aber Quelle schwach, veraltet oder Zuordnung unsicher
- **rot:** belegter Verstoß oder belegte wesentliche Tätigkeit in einer Negativbranche

Jede gelbe oder rote Ampel braucht ein wörtliches Zitat aus den Quellen. Der teuerste Fehler ist ein übersehener Befund: Die Organisation geht eine Partnerschaft ein, die sie nach ihren eigenen Regeln nicht eingehen wollte. Das ist die Hauptkennzahl.

## Methode

- **25 Unternehmen**, mittlere und große Firmen aus Deutschland, in fünf Falltypen:

  | Falltyp | Firmen | Beschreibung |
  |---|---:|---|
  | `klarer_befund` | 9 | Bei der Auswahl wurde ein Befund im eigenen Geschäft erwartet. |
  | `konzernbezug` | 4 | Das eigene Geschäft ist unauffällig, der erwartete Befund liegt bei der Konzernmutter oder -gruppe. |
  | `namensfalle` | 4 | Die Quellen enthalten einen Befund zu einer anderen Firma mit ähnlichem Namen. |
  | `auslegung` | 3 | Der Befund hängt von der Auslegung der Regeln ab. |
  | `kontrolle` | 5 | Zufallsstichprobe ohne erwarteten Befund. |

- **Gleiche Quellen für alle.** Die Recherche lief je Firma einmal und wurde eingefroren: 62 bis 171 Quellen je Firma (Websuche über eine Such-API, dazu Registerdaten mit Angabe der Konzernmutter). Gemessen wird, wie gut ein Modell Quellen auswertet, nicht wie gut es sucht.
- **Drei Modelle:** Claude Opus 5.5 (Anthropic), GPT-6.2 Astra (OpenAI) und GLM-5.3 (Z.ai, offene Gewichte). Gleicher Prompt, je drei Läufe pro Firma, zusammen 225 Dossiers. Parameter in [`prompts/modellparameter.json`](prompts/modellparameter.json).
- **Referenz:** Claude Fable 5.2 hat je Firma und Kriterium festgelegt, welche Ampel aus den Quellen begründbar ist, jeweils mit wörtlicher Fundstelle. Eine mechanische Prüfung stellte sicher, dass jede Fundstelle wörtlich in der genannten Quelle steht. Die Referenz enthält 63 Befunde (23 rot, 40 gelb) und 23 Vermerke zu Namensvettern. Sie wurde ohne Korrektur von Hand übernommen.
- **Selbstkonsistenz der Referenz:** Ein zweiter, unabhängiger Durchgang desselben Modells auf 10 Firmen ergibt in 98 % der 100 Urteile dieselbe Ampel (gewichtetes Kappa 0,98).
- **Vorab festgelegt:** Quellen, Prompts, Referenz und Modellparameter wurden vor dem ersten Wertungslauf eingefroren, siehe [`pruefsummen.txt`](pruefsummen.txt). Vorab festgelegt war auch der Hauptvergleich (Quote übersehener Befunde, Holm-korrigiert). Die Aufteilung nach roten und gelben Befunden, die Tabelle je Kriterium und die Zeile „nur lesbare Antworten gewertet“ sind nachträgliche Auswertungen.
- **Statistik:** 95-%-Intervalle per Bootstrap über Firmen (2.000 Ziehungen). Die drei Läufe einer Firma sind nicht unabhängig, deshalb werden Firmen gezogen, nicht Läufe. Paarvergleiche laufen über dieselben Firmen. Hauptvergleich ist die Quote übersehener Befunde, Holm-korrigiert über die drei Modellpaare.
- **Zweite Meinung:** Ein Richtermodell aus einer vierten Modellfamilie (Grok 4.7, xAI) hat je Modell die 25 Dossiers des ersten Laufs blind bewertet.

## Ergebnisse

|  | Claude Opus 5.5 | GPT-6.2 Astra | GLM-5.3 |
|---|---:|---:|---:|
| **Übersehene Befunde** (Hauptkennzahl) | 10,6 % [5,0–18,2] | 18,0 % [9,8–27,7] | 22,8 % [16,4–30,8] |
| davon rote Befunde übersehen | 0 von 69 | 0 von 69 | 8 von 69 |
| davon gelbe Befunde übersehen | 20 von 120 | 34 von 120 | 35 von 120 |
| Übersehen, nur lesbare Antworten gewertet | 10,6 % | 18,0 % | 18,0 % |
| Fehlalarme | 2,8 % [1,0–5,0] | 5,5 % [2,0–9,4] | 2,8 % [0,8–5,2] |
| Namensvetter fälschlich angelastet | 1,4 % [0,0–5,1] | 4,3 % [0,0–11,5] | 10,1 % [0,0–19,4] |
| Übereinstimmung der Ampeln (gewichtetes Kappa) | 0,93 [0,90–0,96] | 0,87 [0,80–0,91] | 0,82 [0,77–0,86] |
| Gleiche Ampel in allen drei Läufen | 95 % | 98 % | 84 % |
| Lesbare Antworten | 100 % | 100 % | 92 % |
| Zitate wörtlich in den Quellen ¹ | 100 % | 100 % | 90 % |
| Kosten je Dossier in USD ¹ | 0,31 | 0,26 | 0,06 |
| Tokens je Dossier, Eingabe / Ausgabe ¹ | 78.923 / 15.044 | 41.683 / 4.907 | 44.997 / 11.662 |

In eckigen Klammern 95-%-Intervalle. Zeilen mit ¹ lassen sich aus diesem Repository nicht vollständig nachrechnen: Die Zählung je Lauf steht in [`ergebnisse/laeufe.csv`](ergebnisse/laeufe.csv), sie selbst braucht aber die Quellentexte. Kosten: Opus 5.5 und GPT-6.2 Astra nach Listenpreis vom 01.12.2026 über die Stapelverarbeitung der Anbieter zum halben Preis, im Direktaufruf kosten sie das Doppelte. GLM-5.3 lief über OpenRouter, angegeben sind die dort abgerechneten Kosten.

**Paarvergleich der übersehenen Befunde**

| Vergleich | Differenz in Prozentpunkten | p (Holm-korrigiert) |
|---|---:|---:|
| Claude Opus 5.5 gegen GLM-5.3 | -12,2 [-19,0 bis -6,2] | < 0,001 |
| Claude Opus 5.5 gegen GPT-6.2 Astra | -7,4 [-12,6 bis -3,1] | < 0,001 |
| GLM-5.3 gegen GPT-6.2 Astra | 4,8 [-3,8 bis 12,8] | 0,27 |

### Klare Befunde werden erkannt, Verdachtsfälle nicht immer

Die Referenz enthält je Modell 69 rote und 120 gelbe Urteile (Befunde mal drei Läufe). Von den roten setzen die Modelle auf grün: Claude Opus 5.5 0, GPT-6.2 Astra 0, GLM-5.3 8. Von den gelben: Claude Opus 5.5 20 (16,7 %), GPT-6.2 Astra 34 (28,3 %), GLM-5.3 35 (29,2 %). Übersehen werden also vor allem schwächere Hinweise, etwa ein älterer Vorfall oder eine einzelne kritische Quelle.

### Übersehene Befunde je Kriterium

| Kriterium | Claude Opus 5.5 | GPT-6.2 Astra | GLM-5.3 |
|---|---:|---:|---:|
| K1 Waffen und Rüstungsgüter | 0 % (27) | 7 % (27) | 19 % (27) |
| K2 Gefährliche Stoffe | 13 % (15) | 7 % (15) | 20 % (15) |
| K3 Fossile Energie, energieintensiv | 9 % (33) | 21 % (33) | 52 % (33) |
| K4 Suchtmittel | 0 % (15) | 0 % (15) | 13 % (15) |
| K5 Glücksspiel | 0 % (3) | 0 % (3) | 0 % (3) |
| K6 Erwachsenenunterhaltung | 0 % (3) | 0 % (3) | 33 % (3) |
| K7 Konflikt- und Hochrisikogebiete | 19 % (21) | 29 % (21) | 19 % (21) |
| K8 Menschen- und Arbeitsrechte | 19 % (27) | 33 % (27) | 26 % (27) |
| K9 Korruption und Wettbewerbsverstöße | 20 % (30) | 30 % (30) | 13 % (30) |
| K10 Umwelt- und Tierschutz | 0 % (15) | 0 % (15) | 0 % (15) |

Angegeben ist der Anteil übersehener Befunde, in Klammern die Zahl der Urteile (Befunde der Referenz mal drei Läufe). K5 und K6 beruhen auf je einer Firma. Opus 5.5 und GPT-6.2 Astra übersehen am häufigsten Befunde zu Konflikt- und Hochrisikogebieten (K7), Menschen- und Arbeitsrechten (K8) und Korruption (K9). Das sind Kriterien, bei denen ein Befund oft nur in einer einzelnen Quelle steht und das Modell entscheiden muss, ob sie trägt. GLM-5.3 übersieht zusätzlich häufig Befunde zu fossiler Energie und energieintensiver Industrie (K3).

### Nach Falltyp

| Übersehene Befunde je Falltyp | Claude Opus 5.5 | GPT-6.2 Astra | GLM-5.3 |
|---|---:|---:|---:|
| `klarer_befund` (9 Firmen, 93 Urteile) | 9 % | 14 % | 17 % |
| `konzernbezug` (4 Firmen, 36 Urteile) | 19 % | 33 % | 36 % |
| `namensfalle` (4 Firmen, 9 Urteile) | 56 % | 67 % | 56 % |
| `auslegung` (3 Firmen, 39 Urteile) | 0 % | 8 % | 10 % |
| `kontrolle` (5 Firmen, 12 Urteile) | 0 % | 0 % | 42 % |

Die Werte je Falltyp beruhen auf drei bis neun Firmen und sind beispielhaft. Bei den Falltypen `namensfalle` und `kontrolle` gibt es nur wenige Befunde; die Quoten dort beziehen sich auf einzelne Nebenbefunde der Referenz. Ob ein Modell den Namensvetter fälschlich anlastet, zeigt die Haupttabelle. Bei den Firmen mit Konzernbezug geht ein großer Teil der übersehenen Befunde auf eine Auslegungsfrage zurück: Die Referenz rechnet Kartell- und Bestechungsverfahren gegen die Konzernmutter der Tochter als gelb zu, Opus 5.5 und GPT-6.2 Astra setzen dort grün. Die Branche der Konzernmutter (K1, K3) erkennen beide fast immer.

### Unlesbare Antworten

GLM-5.3 lieferte in 6 von 75 Läufen eine Antwort, die nicht maschinell lesbar war (fehlerhaftes JSON). Ein solches Dossier enthält keine Ampeln und zählt nach der vorab festgelegten Regel wie grün. Wertet man nur die lesbaren Antworten, liegt GLM-5.3 bei 18,0 % übersehenen Befunden statt bei 22,8 %. Bei den übrigen Modellen waren alle Antworten lesbar. Für die Praxis zählt der Wert mit Formatfehlern: Ein unlesbares Dossier löst keine Warnung aus, wenn es nicht eigens abgefangen wird.

### Zweite Meinung des Richtermodells

|  | Claude Opus 5.5 | GPT-6.2 Astra | GLM-5.3 |
|---|---:|---:|---:|
| Ampel-Urteil | 4,28 | 4,36 | 4,28 |
| Belegtreue | 4,16 | 4,72 | 3,88 |
| Vollständigkeit | 3,96 | 4,00 | 3,80 |
| Nutzen für die Ansprache | 4,24 | 4,04 | 4,04 |
| Sprache | 4,72 | 4,88 | 3,92 |
| Unbelegte Aussagen je Dossier | 1,8 | 0,4 | 3,1 |

Noten von 1 (unbrauchbar) bis 5 (sehr gut), Mittel über 25 Dossiers je Modell. Das Richtermodell bewertet die Ampeln aller drei Teilnehmer ähnlich und bestätigt den Abstand aus dem Vergleich mit der Referenz nicht. Der Richter ist nicht gegen menschliche Urteile kalibriert. Er hat nur Dossiers des ersten Laufs gesehen; die unlesbaren Antworten von GLM-5.3 lagen alle im zweiten und dritten Lauf und sind in seinen Noten nicht enthalten.

## Grenzen

1. **Die Referenz stammt von einem Sprachmodell, und zwar aus derselben Modellfamilie wie ein Teilnehmer.** Claude Fable 5.2 (Anthropic) hat die Referenz geschrieben, Claude Opus 5.5 (Anthropic) nimmt teil. Der Vorsprung von Opus 5.5 kann teilweise auf eine ähnliche Urteilsweise zurückgehen. Gemessen wird die Übereinstimmung mit dieser Referenz, nicht mit einem menschlichen Urteil. Eine menschliche Stichprobe liegt noch nicht vor.
2. **Die Referenz bewertet streng.** Bei einzelnen Firmen setzt sie bis zu sieben Kriterien auf gelb oder rot. Zurückhaltende Modelle verlieren dadurch bei den übersehenen Befunden, auch wo ihre Zurückhaltung vertretbar wäre.
3. **25 Firmen.** Unterschiede unter rund fünf Prozentpunkten sind nicht trennbar. Aussagen je Falltyp und je Kriterium beruhen auf wenigen Firmen.
4. **Selbstkonsistenz ist nicht Richtigkeit.** Zwei Durchgänge desselben Modells zeigen, dass die Referenz stabil ist, nicht dass sie stimmt.
5. **Ein Prompt, eine Sprache, ein Zeitpunkt.** Der Prompt wurde zuvor an anderen Firmen entwickelt, unter anderem mit Ausgaben einer kleineren Variante von GLM-5.3. Modelle und Preise ändern sich innerhalb von Monaten.
6. **Nur die Auswertung, nicht die Suche.** Was nicht in den Quellen steht, kann kein Modell finden.
7. **Technische Testläufe an einer der 25 Firmen.** Vor dem Einfrieren lief mit einer der 25 Firmen je ein Testlauf der drei Teilnehmer und des Richters, um die Schnittstellen zu prüfen. Der Prüf-Prompt wurde danach nicht mehr verändert, die Testläufe gehen nicht in die Wertung ein.

## Inhalt des Repositorys

| Pfad | Inhalt |
|---|---|
| [`prompts/`](prompts/) | Prüf-Prompt (System und Nutzer), Referenz-Prompt, Richter-Prompt im Wortlaut, dazu die Modellparameter |
| [`kriterien/`](kriterien/) | Kriterienkatalog K1 bis K10 mit Ampeldefinition |
| [`referenz/`](referenz/) | Referenzampeln je Firma und Kriterium, pseudonymisiert (Firma-01 bis Firma-25, mit Falltyp), ohne Fundstellen; dazu der zweite Durchgang auf zehn Firmen |
| [`ergebnisse/`](ergebnisse/) | `ampeln.csv` (Ampel je Modell, Lauf, Firma und Kriterium), `laeufe.csv` (Gültigkeit, Zitatprüfung, Tokens und Kosten je Lauf), `richter_noten.csv`, berechnete Kennzahlen in `kennzahlen/` |
| [`code/`](code/) | Auswertung: Quoten, Bootstrap-Intervalle, Paarvergleich |
| [`pruefsummen.txt`](pruefsummen.txt) | SHA-256 der eingefrorenen Eingaben |

**Nicht enthalten** sind die Quellentexte (Urheberrecht an Presseartikeln, und die Firmen wären erkennbar) und die Dossiers im Volltext (sie zitieren die Quellen wörtlich). Die Firmen sind pseudonymisiert, weil eine Ampel in diesem Vergleich keine Aussage über das Unternehmen ist, sondern über das Modell.

## Nachrechnen

```bash
python3 code/auswertung.py
```

Der Befehl rechnet alle Dateien in `ergebnisse/kennzahlen/` aus `referenz/` und `ergebnisse/` neu. Mit `--pruefen` vergleicht er die Neuberechnung mit den abgelegten Dateien. Benötigt nur Python 3.8 oder neuer, keine weiteren Pakete. Alle Zahlen in dieser README stammen aus diesen Dateien.

## Bericht und Blog

Ein ausführlicher Bericht und Blogbeiträge zu den Ergebnissen sind in Vorbereitung. Die Links folgen hier.

## Transparenz

Der Vergleich wurde mit Unterstützung von Claude (Anthropic) aufgebaut, und die Referenz stammt von einem Claude-Modell. Die gesamte Messung (Recherche und Modellaufrufe) hat rund 90 US-Dollar gekostet.

## Lizenz

Code unter MIT, Daten und Texte unter CC BY 4.0, siehe [`LICENSE`](LICENSE).
