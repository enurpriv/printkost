"""Henter filamentpriser for Printkost.

Kjøres av GitHub én gang i måneden, og når skriptet endres (se .github/workflows/hent-priser.yml).
Hvis prisene i priser.json er eldre enn 100 dager, leses Bambu Lab-siden hos
Elefun, og prisen for 1 kg med spole lagres for hver filamenttype.
Typer som ikke blir funnet beholder den gamle prisen."""
import collections, datetime, html, json, pathlib, re, sys, urllib.request
from zoneinfo import ZoneInfo

MAPPE = pathlib.Path(__file__).parent
PRISFIL = MAPPE / "priser.json"
KILDE = "https://www.elefun.no/aspx/produsent.aspx?ProdusentID=672"
DAGER = 100
NETTLESER = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
             "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")


def hent_side(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": NETTLESER, "Accept": "text/html",
        "Accept-Language": "nb-NO,nb;q=0.9"})
    with urllib.request.urlopen(req, timeout=60) as svar:
        return svar.read().decode("utf-8", errors="replace")


def som_tekstlinjer(side):
    """Gjør nettsiden om til en liste med tekstbiter, i samme rekkefølge som på siden."""
    side = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", side)
    biter = re.split(r"<[^>]+>", side)
    return [html.unescape(b).strip() for b in biter if b.strip()]


NAVN = re.compile(r"^Bambu Lab (.+?)\s+(REFILL\s+|Refill\s+)?1\s?kg\b", re.I)
PRIS = re.compile(r"^(?:kr\s*)?([\d\s.]+),-$")


def les_priser(side):
    """Finner «Bambu Lab <type> 1kg – farge» fulgt av «kr 198,-». Gir {type: pris}."""
    funn = collections.defaultdict(list)
    linjer = som_tekstlinjer(side)
    for i, linje in enumerate(linjer):
        m = NAVN.match(linje)
        if not m or m.group(2):          # hopper over refill (uten spole)
            continue
        type_ = re.sub(r"\s+", " ", m.group(1)).split(" - ")[0].strip(" -")
        if len(type_) > 25 or " er " in type_:     # en beskrivelse, ikke et produktnavn
            continue
        for neste in linjer[i + 1:i + 15]:
            if NAVN.match(neste):
                break
            p = PRIS.match(neste.replace("\xa0", " "))
            if p:
                funn[type_].append(int(re.sub(r"\D", "", p.group(1))))
                break
    # samme produkt står ofte flere ganger; bruk vanligste pris per type
    return {t: collections.Counter(p).most_common(1)[0][0] for t, p in funn.items()}


def main():
    data = json.loads(PRISFIL.read_text(encoding="utf-8"))
    tving = "--tving" in sys.argv
    alder = (datetime.datetime.now(ZoneInfo("Europe/Oslo")).date() - datetime.date.fromisoformat(data["hentet"])).days
    if alder < DAGER and not tving:
        print(f"Prisene er {alder} dager gamle. Neste henting om {DAGER - alder} dager.")
        return
    nye = les_priser(hent_side(KILDE))
    print(f"Fant {len(nye)} typer: {nye}")
    if len(nye) < 3:
        sys.exit("Fant for få priser – siden har kanskje endret seg. Beholder gamle priser.")
    for type_, pris in sorted(nye.items()):
        gammel = data["priser"].get(type_)
        if gammel != pris:
            print(f"  {type_}: {gammel} -> {pris}")
        data["priser"][type_] = pris
    naa = datetime.datetime.now(ZoneInfo("Europe/Oslo"))
    data["hentet"] = naa.date().isoformat()
    data["hentetKl"] = naa.strftime("%H:%M")  # norsk tid, vises i programmet
    PRISFIL.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
