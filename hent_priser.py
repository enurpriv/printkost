"""Henter filamentpriser for Printkost.

Kjøres av GitHub den 1. i hver måned, og når skriptet endres (se .github/workflows/hent-priser.yml).
Bambu Lab-prisene hentes fra flere norske nettbutikker (Elefun, Polyalkemi og 3DJake).
For hver filamenttype brukes medianen av butikkene som har typen, for 1 kg med spole.
En butikk som ikke kan leses, hoppes over. Typer som ikke blir funnet beholder den gamle prisen."""
import collections, datetime, html, json, pathlib, re, statistics, sys, time, urllib.parse, urllib.request
from zoneinfo import ZoneInfo

MAPPE = pathlib.Path(__file__).parent
PRISFIL = MAPPE / "priser.json"
DAGER = 25          # henter på nytt hvis prisene er eldre enn dette (kjøres månedlig)
NETTLESER = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
             "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")

BUTIKKER = {
    "elefun": {"navn": "Elefun", "url": "https://www.elefun.no/aspx/produsent.aspx?ProdusentID=672"},
    "polyalkemi": {"navn": "Polyalkemi", "url": "https://polyalkemi.no/filament"},
    "3djake": {"navn": "3DJake", "url": "https://www.3djake.no/bambu-lab/bambu-lab-filaments"},
}
# Typer som skal finnes selv om ingen butikk har dem nå (gamle priser beholdes)
FASTE_TYPER = ["PLA Basic", "PLA Basic Gradient", "PLA Matte", "PLA Silk", "PLA Silk Multi", "PLA Tough+", "PLA Translucent",
               "PLA Aero", "PLA Galaxy", "PLA Glow", "PLA Marble", "PLA Metal", "PLA Pure", "PLA Sparkle", "PLA Wood", "PLA-CF",
               "PETG Basic", "PETG HF", "PETG Matte", "PETG Translucent", "PETG-CF", "ABS", "ABS-GF", "ASA", "ASA Aero",
               "PC", "PC FR", "PA6-CF", "PA6-GF", "PAHT-CF", "PET-CF", "PPA-CF", "PPS-CF", "TPU 95A HF", "TPU for AMS",
               "TPU for AMS 68D", "PVA", "Support for PLA", "Support for PLA/PETG", "Support for ABS", "Support for PA/PET"]


def hent_side(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": NETTLESER, "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "nb-NO,nb;q=0.9,en;q=0.5"})
    with urllib.request.urlopen(req, timeout=60) as svar:
        return svar.read().decode("utf-8", errors="replace")


def som_tekstlinjer(side):
    """Gjør nettsiden om til en liste med tekstbiter, i samme rekkefølge som på siden."""
    side = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", side)
    biter = re.split(r"<[^>]+>", side)
    linjer = [re.sub(r"\s+", " ", html.unescape(b).replace("\u200b", "").replace("\xad", "")).strip() for b in biter]
    return [l for l in linjer if l]


def kroner(tekst):
    """«kr 198,-», «219,00 kr», «1 095,-» eller «229.00» blir til hele kroner."""
    t = tekst.replace("\xa0", " ")
    m = re.search(r"(\d[\d .]*?)(?:,(\d{2})|,-|\.(\d{2}))?(?:\s*kr|\s*NOK|$)", t.strip()) if "kr" in t.lower() or re.fullmatch(r"[\d .,\-]+", t.strip()) else None
    if not m:
        return None
    hel = re.sub(r"\D", "", m.group(1))
    if not hel:
        return None
    verdi = int(hel) + (int(m.group(2) or m.group(3) or 0) / 100)
    return round(verdi) if 20 <= verdi <= 5000 else None


TYPER = []   # fylles i main(): kjente typenavn, lengste først
FEILSOK = collections.defaultdict(list)   # hva leserne så, skrives ut i loggen ved feil


def notat(bid, tekst):
    if len(FEILSOK[bid]) < 60:
        FEILSOK[bid].append(str(tekst)[:160])


def type_fra_navn(navn):
    """«Bambu Lab PLA Basic Black, Spool (1.000 g)» -> «PLA Basic». Refill (uten spole) og andre vekter gir None."""
    n = re.sub(r"\s+", " ", navn).strip()
    if not re.match(r"(?i)^bambu(\s+lab)?\b", n) or re.search(r"(?i)refill|uten spole|sample|prøve|bundle|pakke", n):
        return None
    if re.search(r"(?i)\b(0[.,]5|0[.,]75|2|3|4|5)\s?kg\b|\b(250|500|750|2000|4000)\s?g\b|\(\s*(2|4)\.000 g\)", n):
        return None
    rest = re.sub(r"(?i)^bambu(\s+lab)?\s+", "", n)
    for t in TYPER:
        if rest.lower().startswith(t.lower()) and (len(rest) == len(t) or not rest[len(t)].isalnum()):
            return t
    return None


def vanligst(funn):
    """Samme produkt står ofte flere ganger; bruk vanligste pris per type."""
    return {t: collections.Counter(p).most_common(1)[0][0] for t, p in funn.items() if p}


# ---------- Én leser per butikk ----------

def les_elefun(url):
    navn_re = re.compile(r"^Bambu Lab (.+?)\s+(REFILL\s+|Refill\s+)?1\s?kg\b", re.I)
    pris_re = re.compile(r"^(?:kr\s*)?([\d\s.]+),-$")
    funn = collections.defaultdict(list)
    linjer = som_tekstlinjer(hent_side(url))
    for i, linje in enumerate(linjer):
        if not linje.lower().startswith("bambu lab") or len(linje) > 90:
            continue
        t = type_fra_navn(re.sub(r"(?i)\s+1\s?kg\b", "", linje.split(" - ")[0]))
        if not t:
            continue
        for neste in linjer[i + 1:i + 15]:
            if neste.lower().startswith("bambu lab"):
                break
            p = pris_re.match(neste.replace("\xa0", " "))
            if p:
                funn[t].append(int(re.sub(r"\D", "", p.group(1))))
                break
    return vanligst(funn)


def les_polyalkemi(url):
    """Kategorisidene viser ikke pris, så vi samler Bambu Lab-produktene og leser hver produktside."""
    lenker = set()
    for kart in ["https://polyalkemi.no/sitemap.xml", "https://polyalkemi.no/sitemap_index.xml"]:
        try:
            xml = hent_side(kart)
        except Exception as e:
            notat("polyalkemi", f"{kart}: {e}")
            continue
        under = re.findall(r"<loc>([^<]+)</loc>", xml)
        notat("polyalkemi", f"{kart}: {len(under)} adresser, eks: {under[:5]}")
        for u in under:
            if u.endswith(".xml"):
                try:
                    under2 = re.findall(r"<loc>([^<]+)</loc>", hent_side(u))
                except Exception:
                    continue
                notat("polyalkemi", f"{u}: {len(under2)} adresser")
                under = under + under2
        for u in under:
            m = re.match(r"https://polyalkemi\.no(/bambu-lab/[^/]+/bambu-lab-(?:pla|petg|abs|asa|pc|pa|pet|tpu|ppa|pps|pva|support)[^/]*)$", u)
            if m:
                lenker.add(m.group(1))
        if lenker:
            break
    notat("polyalkemi", f"fra kart: {len(lenker)} lenker")
    for kat in ["pla", "petg", "abs", "asa", "tpu", "pc", "nylon", "pa", "fiberforsterket", "stottemateriale", ""]:
        for side_nr in (1, 2, 3):
            adr = url + ("/" + kat if kat else "") + (f"?page={side_nr}" if side_nr > 1 else "")
            try:
                side = hent_side(adr)
            except Exception as e:
                notat("polyalkemi", f"{adr}: {e}")
                break
            nye = set(re.findall(r'href="(?:https://polyalkemi\.no)?(/bambu-lab/[^"/?#]+/[^"/?#]+)"', side)) - lenker
            if side_nr == 1:
                notat("polyalkemi", f"{adr}: {len(side)} tegn, {len(nye)} nye; sidelenker: {sorted(set(re.findall(r'href=\"([^\"]*(?:page|side|p=|offset|limit)[^\"]*)', side)))[:8]}; "
                      f"produktlenker eks: {re.findall(r'href=\"(https://polyalkemi\\.no/[^\"/]+/[^\"/]+/[^\"/]+)\"', side)[:4]}; antall-tekst: {re.findall(r'(\\d+)\\s*(?:produkter|varer|treff)', side)[:3]}")
            if not nye:
                break
            lenker |= nye
    funn = collections.defaultdict(list)
    for lenke in sorted(lenker)[:250]:
        if re.search(r"(?i)refill|splfree", lenke):
            continue
        try:
            side = hent_side("https://polyalkemi.no" + lenke)
        except Exception:
            continue
        tittel = re.search(r"<title>([^<]+)</title>", side)
        pris = re.search(r'data-priceincvat="([^"]+)"', side)
        if not tittel or not pris:
            continue
        t = type_fra_navn(html.unescape(tittel.group(1)).split(" - Polyalkemi")[0])
        p = kroner(pris.group(1) + " kr")
        if not t:
            notat("polyalkemi", "UKJENT: " + tittel.group(1))
        if t and p:
            funn[t].append(p)
        time.sleep(0.3)
    return vanligst(funn)


def les_3djake(url):
    """Listesidene viser «Bambu Lab PLA Basic Black, Spool (1.000 g)» fulgt av prisen."""
    sider = {url}
    try:
        forste = hent_side(url)
    except Exception as e:
        notat("3djake", f"{url}: {e}")
        forste = ""
    notat("3djake", f"forside {len(forste)} tegn, lenker: {sorted(set(re.findall(r'href=\"(?:https://www\\.3djake\\.no)?(/bambu-lab/[a-z0-9\-]+)', forste)))[:40]}")
    for l in re.findall(r'href="(?:https://www\.3djake\.no)?(/bambu-lab/[a-z0-9\-]+)"', forste):
        if re.search(r"pla|petg|abs|asa|tpu|pc|pa-|pet|fiber|support|pps|filament", l) and not re.search(r"spare|hardware|accessor|printer|scanner|laser", l):
            sider.add("https://www.3djake.no" + l)
    funn = collections.defaultdict(list)
    for adr in sorted(sider)[:40]:
        try:
            side = forste if adr == url and forste else hent_side(adr)
        except Exception:
            continue
        linjer = som_tekstlinjer(side)
        # Merket står på egen linje: «Bambu Lab» | «PLA Basic Black, Spole (1.000 g)» | … | «kr 229»
        linjer = [("Bambu Lab " + linjer[i + 1]) if l == "Bambu Lab" and i + 1 < len(linjer) else l for i, l in enumerate(linjer)]
        for i, linje in enumerate(linjer):
            if not linje.lower().startswith("bambu lab") or not re.search(r"1[.\s ]?000\s?g|1\s?kg", linje):
                continue
            t = type_fra_navn(linje)
            if not t:
                continue
            for neste in linjer[i + 2:i + 10]:
                if neste.lower().startswith("bambu lab"):
                    break
                p = kroner(neste)
                if p:
                    funn[t].append(p)
                    break
        time.sleep(0.3)
    return vanligst(funn)


LESERE = {"elefun": les_elefun, "polyalkemi": les_polyalkemi, "3djake": les_3djake}


def main():
    data = json.loads(PRISFIL.read_text(encoding="utf-8"))
    tving = "--tving" in sys.argv
    naa = datetime.datetime.now(ZoneInfo("Europe/Oslo"))
    alder = (naa.date() - datetime.date.fromisoformat(data["hentet"])).days
    if alder < DAGER and not tving:
        print(f"Prisene er {alder} dager gamle. Neste henting om {DAGER - alder} dager.")
        return
    TYPER.extend(sorted(set(data["priser"]) | set(FASTE_TYPER), key=len, reverse=True))

    resultat, butikkinfo = {}, {}
    for bid, b in BUTIKKER.items():
        try:
            priser = LESERE[bid](b["url"])
            feil = None if len(priser) >= 3 else "fant for få priser"
        except Exception as e:
            priser, feil = {}, f"{type(e).__name__}: {e}"[:200]
        print(f"{b['navn']}: {len(priser)} typer {priser}" + (f"  FEIL: {feil}" if feil else ""))
        if feil:
            print("  " + "\n  ".join(FEILSOK.get(bid, [])))
        butikkinfo[bid] = {"navn": b["navn"], "antall": len(priser), **({"feil": feil} if feil else {}), "priser": priser}
        if not feil:
            resultat[bid] = priser
    if not resultat:
        sys.exit("Ingen butikker kunne leses – siden har kanskje endret seg. Beholder gamle priser.")

    alle = collections.defaultdict(list)
    for priser in resultat.values():
        for t, p in priser.items():
            alle[t].append(p)
    antall = {}
    for t, liste in sorted(alle.items()):
        # En pris som er mer enn 1,8 ganger den laveste, er trolig en pakke eller feil vare: den tas ikke med
        liste = [p for p in liste if p <= 1.8 * min(liste)]
        ny = round(statistics.median(liste))
        if data["priser"].get(t) != ny:
            print(f"  {t}: {data['priser'].get(t)} -> {ny} ({len(liste)} butikker: {liste})")
        data["priser"][t] = ny
        antall[t] = len(liste)
    # Prisen for en hel type (fra andre slicere og merker) følger Bambus grunnvariant
    for t in list(data["typepris"]):
        for kandidat in (t + " Basic", t):
            if kandidat in alle:
                data["typepris"][t] = data["priser"][kandidat]
                break
    data["antallButikker"] = antall
    data["butikker"] = butikkinfo
    data["merknad"] = ("Bambu Lab-filament, pris for 1 kg med spole (kr): medianen av norske nettbutikker som har typen "
                       "(" + ", ".join(b["navn"] for b in BUTIKKER.values()) + "). Samme pris for alle farger innen en type.")
    data.pop("kilde", None)
    data.pop("feilsok", None)
    data["hentet"] = naa.date().isoformat()
    data["hentetKl"] = naa.strftime("%H:%M")  # norsk tid, vises i programmet
    PRISFIL.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
