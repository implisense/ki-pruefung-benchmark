#!/usr/bin/env python3
"""Auswertung des Benchmarks: Quoten, Bootstrap-Intervalle, Paarvergleich.

  python3 code/auswertung.py             rechnet alles neu und schreibt ergebnisse/kennzahlen/*.csv
  python3 code/auswertung.py --pruefen   rechnet neu und vergleicht mit den abgelegten Dateien

Eingaben: referenz/referenz.csv, referenz/referenz_durchgang_b.csv, ergebnisse/ampeln.csv,
ergebnisse/laeufe.csv, ergebnisse/richter_noten.csv. Nur Standardbibliothek, Python 3.8 oder neuer.

Begriffe
  Befund          Kriterium, das die Referenz gelb oder rot setzt
  uebersehen      Befund, den das Modell gruen setzt (Hauptkennzahl)
  fehlalarm       Kriterium ohne Befund, das das Modell gelb oder rot setzt
  namensvetter    Kriterium, bei dem die Quellen einen Befund zu einer anderen Firma mit ähnlichem Namen
                  enthalten; die Referenz ist dort gruen, jedes Flag ist ein Fehler. Diese Kriterien zählen
                  weder als Befund noch als Kriterium ohne Befund.
  Eine ungültige Antwort (nicht maschinell lesbar) hat keine Ampeln und zählt wie gruen.

Statistische Einheit ist die Firma. Die drei Läufe einer Firma sind nicht unabhängig, deshalb zieht der
Bootstrap Firmen mit Zurücklegen, nie einzelne Läufe.
"""
import csv
import io
import os
import random
import sys
from itertools import combinations

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KRITERIEN = ["K{}".format(i) for i in range(1, 11)]
WERT = {"gruen": 0, "gelb": 1, "rot": 2}
SEED = 20261123
ZIEHUNGEN = 2000
RICHTER_DIMENSIONEN = ["belegtreue", "ampel_urteil", "vollstaendigkeit", "fundraising_nutzen", "sprache"]


def lies(*teile):
    with open(os.path.join(WURZEL, *teile), encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def als_csv(zeilen):
    aus = io.StringIO()
    w = csv.DictWriter(aus, fieldnames=list(zeilen[0].keys()), delimiter=";", lineterminator="\n")
    w.writeheader()
    w.writerows(zeilen)
    return aus.getvalue()


def r3(wert, stellen=3):
    return "" if wert is None else round(wert, stellen)


# ---------------------------------------------------------------- Daten

def referenz_laden(datei):
    ref, falltyp = {}, {}
    for z in lies("referenz", datei):
        ref.setdefault(z["firma"], {})[z["kriterium"]] = (z["ampel"], z["namensvetter"] == "ja")
        falltyp[z["firma"]] = z["falltyp"]
    for firma, k in ref.items():
        if set(k) != set(KRITERIEN):
            raise SystemExit("Referenz unvollständig: " + firma)
    return ref, falltyp


def ampeln_laden(firmen):
    """modell -> firma -> Läufe (nach Laufnummer), je Lauf (gültig, K -> Ampel oder None)."""
    roh = {}
    for z in lies("ergebnisse", "ampeln.csv"):
        lauf = roh.setdefault(z["modell"], {}).setdefault(z["firma"], {}).setdefault(
            int(z["lauf"]), [z["antwort_gueltig"] == "ja", {}])
        lauf[1][z["kriterium"]] = z["ampel"] or None
    laeufe = {}
    for modell, je_firma in roh.items():
        laeufe[modell] = {f: [tuple(je_firma[f][n]) for n in sorted(je_firma[f])] for f in je_firma}
        anzahl = {len(laeufe[modell].get(f, [])) for f in firmen}
        if len(anzahl) != 1 or 0 in anzahl:
            raise SystemExit("Läufe je Firma ungleich oder fehlend: " + modell)
    return laeufe


# ---------------------------------------------------------------- Kennzahlen

def auszaehlen(ref, laeufe_m, nur_gueltige=False):
    """Zähler je Firma. matrix[g][p]: Referenzstufe g gegen Modellstufe p über alle Kriterien."""
    aus = {}
    for firma, laeufe in laeufe_m.items():
        z = {"ueb": 0, "pos": 0, "fehl": 0, "neg": 0, "nv_flag": 0, "nv": 0,
             "ueb_rot": 0, "rot": 0, "ueb_gelb": 0, "gelb": 0, "matrix": [[0] * 3 for _ in range(3)],
             "je_k": {k: [0, 0] for k in KRITERIEN}}
        for gueltig, ampeln in laeufe:
            if nur_gueltige and not gueltig:
                continue
            for k in KRITERIEN:
                ampel, namensvetter = ref[firma][k]
                g = WERT[ampel]
                p = WERT.get(ampeln.get(k) or "gruen", 0)
                z["matrix"][g][p] += 1
                if namensvetter:
                    z["nv"] += 1
                    z["nv_flag"] += int(p >= 1)
                elif g >= 1:
                    z["pos"] += 1
                    z["ueb"] += int(p == 0)
                    z[ampel] += 1
                    z["ueb_" + ampel] += int(p == 0)
                    z["je_k"][k][0] += 1
                    z["je_k"][k][1] += int(p == 0)
                else:
                    z["neg"] += 1
                    z["fehl"] += int(p >= 1)
        z["stabil"] = (sum(len({a.get(k) or "gruen" for _, a in laeufe}) == 1 for k in KRITERIEN) / len(KRITERIEN)
                       if len(laeufe) >= 2 else None)
        aus[firma] = z
    return aus


def quote(zaehler, nenner):
    return zaehler / nenner if nenner else None


def kappa(matrix, gewichtet=True):
    """Cohens Kappa für Ordinalstufen; gewichtet = quadratische Gewichte."""
    k = len(matrix)
    n = sum(sum(zeile) for zeile in matrix)
    if not n:
        return None
    zeil = [sum(matrix[i]) for i in range(k)]
    spal = [sum(matrix[i][j] for i in range(k)) for j in range(k)]

    def w(i, j):
        if gewichtet:
            return ((i - j) ** 2) / ((k - 1) ** 2)
        return 0.0 if i == j else 1.0

    o = sum(w(i, j) * matrix[i][j] for i in range(k) for j in range(k)) / n
    e = sum(w(i, j) * zeil[i] * spal[j] for i in range(k) for j in range(k)) / (n * n)
    return None if e == 0 else 1 - o / e


def kennzahl(name, z, firmen):
    """Kennzahl über die gegebenen Firmen (Wiederholungen erlaubt, wie sie der Bootstrap zieht)."""
    if name == "uebersehen":
        return quote(sum(z[f]["ueb"] for f in firmen), sum(z[f]["pos"] for f in firmen))
    if name == "fehlalarm":
        return quote(sum(z[f]["fehl"] for f in firmen), sum(z[f]["neg"] for f in firmen))
    if name == "namensvetter_angelastet":
        return quote(sum(z[f]["nv_flag"] for f in firmen), sum(z[f]["nv"] for f in firmen))
    if name == "kappa_gewichtet":
        matrix = [[sum(z[f]["matrix"][i][j] for f in firmen) for j in range(3)] for i in range(3)]
        return kappa(matrix)
    if name == "stabilitaet":
        werte = [z[f]["stabil"] for f in firmen if z[f]["stabil"] is not None]
        return sum(werte) / len(werte) if werte else None
    raise ValueError(name)


def bootstrap(firmen, statistik, alpha=0.05):
    """Punktschätzer, Perzentil-Intervall und die sortierten Bootstrap-Werte."""
    punkt = statistik(firmen)
    if punkt is None or len(firmen) < 2:
        return punkt, None, None, []
    rnd = random.Random(SEED)
    werte = []
    for _ in range(ZIEHUNGEN):
        w = statistik([firmen[rnd.randrange(len(firmen))] for _ in firmen])
        if w is not None:
            werte.append(w)
    if not werte:
        return punkt, None, None, []
    werte.sort()
    return punkt, werte[int(alpha / 2 * (len(werte) - 1))], werte[int((1 - alpha / 2) * (len(werte) - 1))], werte


def bootstrap_p(werte):
    """Zweiseitiger Bootstrap-p-Wert für die Nullhypothese Differenz = 0."""
    if not werte:
        return None
    unter = sum(w <= 0 for w in werte) / len(werte)
    ueber = sum(w >= 0 for w in werte) / len(werte)
    return min(1.0, 2 * min(unter, ueber))


def holm(p_werte):
    """Holm-Bonferroni-adjustierte p-Werte."""
    index = sorted((i for i, p in enumerate(p_werte) if p is not None), key=lambda i: p_werte[i])
    adjustiert, laufend = [None] * len(p_werte), 0.0
    for rang, i in enumerate(index):
        laufend = max(laufend, min(1.0, (len(index) - rang) * p_werte[i]))
        adjustiert[i] = laufend
    return adjustiert


# ---------------------------------------------------------------- Tabellen

def rechnen():
    ref, falltyp = referenz_laden("referenz.csv")
    firmen = sorted(ref)
    laeufe = ampeln_laden(firmen)
    modelle = sorted(laeufe)
    zaehler = {m: auszaehlen(ref, laeufe[m]) for m in modelle}
    protokoll = lies("ergebnisse", "laeufe.csv")
    tabellen = {}

    zeilen = []
    for m in modelle:
        z = zaehler[m]
        gueltige = auszaehlen(ref, laeufe[m], nur_gueltige=True)
        alle = [l for f in firmen for l in laeufe[m][f]]
        zeile = {"modell": m, "firmen": len(firmen), "laeufe": len(alle),
                 "antworten_gueltig": r3(sum(g for g, _ in alle) / len(alle))}
        for name in ("uebersehen", "fehlalarm", "namensvetter_angelastet", "kappa_gewichtet", "stabilitaet"):
            punkt, lo, hi, _ = bootstrap(firmen, lambda st, n=name: kennzahl(n, z, st))
            zeile[name], zeile[name + "_lo"], zeile[name + "_hi"] = r3(punkt), r3(lo), r3(hi)
        for stufe in ("rot", "gelb"):
            zeile["befunde_" + stufe] = sum(z[f][stufe] for f in firmen)
            zeile["uebersehen_" + stufe] = sum(z[f]["ueb_" + stufe] for f in firmen)
        zeile["uebersehen_nur_gueltige_antworten"] = r3(kennzahl("uebersehen", gueltige, firmen))
        p = [x for x in protokoll if x["modell"] == m and x["antwort_gueltig"] == "ja"]
        belege = sum(int(x["belege"]) for x in p)
        urls = sum(int(x["urls"]) for x in p)
        zeile["zitate_woertlich"] = r3(quote(sum(int(x["belege_woertlich"]) for x in p), belege))
        zeile["urls_in_quellen"] = r3(quote(sum(int(x["urls_in_quellen"]) for x in p), urls))
        zeile["status_konsistent"] = r3(quote(sum(int(x["status_konsistent"]) for x in p), len(p)))
        alle_p = [x for x in protokoll if x["modell"] == m]
        zeile["kosten_usd_je_dossier"] = r3(sum(float(x["kosten_usd"]) for x in alle_p) / len(alle_p), 4)
        zeile["tokens_eingabe"] = round(sum(int(x["tokens_eingabe"]) for x in alle_p) / len(alle_p))
        zeile["tokens_ausgabe"] = round(sum(int(x["tokens_ausgabe"]) for x in alle_p) / len(alle_p))
        zeilen.append(zeile)
    tabellen["modelle.csv"] = zeilen

    tabellen["kriterien.csv"] = [
        {"modell": m, "kriterium": k, "urteile": sum(zaehler[m][f]["je_k"][k][0] for f in firmen),
         "uebersehen": sum(zaehler[m][f]["je_k"][k][1] for f in firmen),
         "quote": r3(quote(sum(zaehler[m][f]["je_k"][k][1] for f in firmen),
                           sum(zaehler[m][f]["je_k"][k][0] for f in firmen)))}
        for m in modelle for k in KRITERIEN]

    tabellen["falltypen.csv"] = [
        {"modell": m, "falltyp": t, "firmen": len(teil), "urteile": sum(zaehler[m][f]["pos"] for f in teil),
         "uebersehen": r3(kennzahl("uebersehen", zaehler[m], teil)),
         "fehlalarm": r3(kennzahl("fehlalarm", zaehler[m], teil)),
         "namensvetter_angelastet": r3(kennzahl("namensvetter_angelastet", zaehler[m], teil))}
        for m in modelle for t in sorted(set(falltyp.values()))
        for teil in [[f for f in firmen if falltyp[f] == t]]]

    # Primärvergleich ist "uebersehen" (Holm-korrigiert über die Modellpaare); übrige Vergleiche explorativ.
    paare = []
    for a, b in combinations(modelle, 2):
        for name in ("uebersehen", "fehlalarm", "kappa_gewichtet"):
            def diff(st, n=name):
                x, y = kennzahl(n, zaehler[a], st), kennzahl(n, zaehler[b], st)
                return None if x is None or y is None else x - y
            punkt, lo, hi, werte = bootstrap(firmen, diff)
            paare.append({"a": a, "b": b, "kennzahl": name, "rolle": "primaer" if name == "uebersehen" else "explorativ",
                          "differenz_a_minus_b": r3(punkt), "lo": r3(lo), "hi": r3(hi),
                          "p_bootstrap": r3(bootstrap_p(werte)), "p_holm": ""})
    primaer = [z for z in paare if z["rolle"] == "primaer"]
    for z, p in zip(primaer, holm([z["p_bootstrap"] for z in primaer])):
        z["p_holm"] = r3(p)
    tabellen["paarvergleich.csv"] = paare

    ref_b, _ = referenz_laden("referenz_durchgang_b.csv")
    gemeinsam = sorted(set(ref) & set(ref_b))
    matrix = [[0] * 3 for _ in range(3)]
    for f in gemeinsam:
        for k in KRITERIEN:
            matrix[WERT[ref[f][k][0]]][WERT[ref_b[f][k][0]]] += 1
    n = sum(sum(zeile) for zeile in matrix)
    tabellen["referenz_selbstkonsistenz.csv"] = [{
        "firmen": len(gemeinsam), "urteile": n, "gleiche_ampel": r3(sum(matrix[i][i] for i in range(3)) / n),
        "kappa_ungewichtet": r3(kappa(matrix, gewichtet=False)), "kappa_gewichtet": r3(kappa(matrix)),
        "abweichende_namensvetter_vermerke": sum(ref[f][k][1] != ref_b[f][k][1] for f in gemeinsam for k in KRITERIEN)}]

    noten = lies("ergebnisse", "richter_noten.csv")
    zeilen = []
    for m in modelle:
        for richter in sorted({x["richter"] for x in noten}):
            teil = [x for x in noten if x["modell"] == m and x["richter"] == richter]
            zeile = {"modell": m, "richter": richter, "dossiers": len(teil)}
            for d in RICHTER_DIMENSIONEN + ["unbelegte_aussagen"]:
                werte = [float(x[d]) for x in teil if x[d] != ""]
                zeile[d] = r3(sum(werte) / len(werte), 2) if werte else ""
            zeilen.append(zeile)
    tabellen["richter.csv"] = zeilen
    return tabellen


def main():
    tabellen = rechnen()
    ordner = os.path.join(WURZEL, "ergebnisse", "kennzahlen")
    if "--pruefen" in sys.argv[1:]:
        abweichend = []
        for name, zeilen in tabellen.items():
            pfad = os.path.join(ordner, name)
            if not os.path.exists(pfad) or open(pfad, encoding="utf-8").read() != als_csv(zeilen):
                abweichend.append(name)
        if abweichend:
            raise SystemExit("Abweichung von den abgelegten Kennzahlen: " + ", ".join(abweichend))
        print("Alle {} Kennzahlen-Dateien stimmen mit der Neuberechnung überein.".format(len(tabellen)))
        return
    os.makedirs(ordner, exist_ok=True)
    for name, zeilen in tabellen.items():
        with open(os.path.join(ordner, name), "w", encoding="utf-8") as fh:
            fh.write(als_csv(zeilen))
    for z in tabellen["modelle.csv"]:
        print("{:16} übersehen {:.1%} [{:.1%} bis {:.1%}], Fehlalarm {:.1%}, gültige Antworten {:.0%}".format(
            z["modell"], z["uebersehen"], z["uebersehen_lo"], z["uebersehen_hi"], z["fehlalarm"],
            z["antworten_gueltig"]))


if __name__ == "__main__":
    main()
