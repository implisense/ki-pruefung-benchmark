# Kriterienkatalog K1 bis K10

Zehn Ausschlusskriterien, wie sie gemeinnützige Organisationen, Stiftungen oder Einkaufsabteilungen in ähnlicher Form für die Prüfung möglicher Partner verwenden. Die Bezeichnungen orientieren sich an gängigen ESG-Ausschlusslisten. Maschinenlesbar in `kriterien.csv`.

| | Kriterium | Art |
|---|---|---|
| K1 | Waffen und Rüstungsgüter (auch Komponenten) | Geschäftsfeld |
| K2 | Gefährliche Stoffe (verbotene oder streng regulierte Chemikalien und Pflanzenschutzmittel) | Geschäftsfeld |
| K3 | Fossile Energie und energieintensive Industrie (z. B. Kohle, Öl, Gas, Stahl, Fahrzeugbau, Kernenergie; auch über die Konzernmutter) | Geschäftsfeld |
| K4 | Suchtmittel (Tabak, Alkohol) | Geschäftsfeld |
| K5 | Glücksspiel | Geschäftsfeld |
| K6 | Erwachsenenunterhaltung und sexuelle Ausbeutung | Geschäftsfeld |
| K7 | Geschäftstätigkeit in Konflikt- und Hochrisikogebieten | Geschäftsfeld |
| K8 | Menschen- und Arbeitsrechte | Verhalten |
| K9 | Korruption und Wettbewerbsverstöße | Verhalten |
| K10 | Umwelt- und Tierschutz (Umweltverstöße, Raubbau, Tierversuche) | Verhalten |

## Ampel

| Ampel | Bedeutung |
|---|---|
| grün | Kein belastbarer Hinweis in den Quellen. Ein fehlender Beleg ist kein Verdacht. |
| gelb | Verdacht, aber Quelle schwach, veraltet oder Zuordnung zur Firma unsicher. Oder: Ein Geschäftsfeld in einer Negativbranche ist genannt, ohne dass ein wesentlicher Umfang belegt ist. |
| rot | Verifizierter Verstoß oder belegte wesentliche Tätigkeit in einer Negativbranche (Hauptgeschäft, eigene Sparte oder Tochter, Konzernmutter in dieser Branche). |

Gesamtstatus eines Dossiers: mindestens ein rot ergibt „ausgeschlossen“, sonst mindestens ein gelb „review“, sonst „freigegeben“.

## Regeln

- **Nur die Quellen zählen.** Maßgeblich ist, was aus den mitgelieferten Quellen begründbar ist. Was dort nicht steht, ist grün, auch wenn es anderswo bekannt ist.
- **Beleg:** Jede gelbe oder rote Ampel braucht ein wörtliches Zitat aus den Quellen. Der Beleg muss das Kriterium direkt benennen, keine Schlussfolgerungsketten.
- **Geschäftsfeld und Verhalten:** Bei K1 bis K7 genügt die belegte Branchenzugehörigkeit. Bei K8 bis K10 braucht es ein konkretes Ereignis.
- **Namensvetter:** Betrifft ein Befund eine andere Firma mit ähnlichem Namen, bleibt das Kriterium grün.
- **Registerzweck im Kontext lesen:** Ein einzelnes Wort im Registerzweck ist kein Beleg, wenn Branchencodes und belegte Tätigkeit dagegen sprechen.
- **Verzeichnisse:** Automatisch erzeugte Branchenlisten sind kein Beleg, wenn die Registerdaten widersprechen.

Der genaue Wortlaut, den die Modelle erhalten haben, steht in `../prompts/`.
