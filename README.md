# Printkost – hva koster en 3D-print?

**Adresse:** https://enurpriv.github.io/printkost/

## Hva programmet gjør
Regner ut hva en 3D-print koster. Virker best med **Bambu Studio og OrcaSlicer** (`.gcode.3mf`), og leser også
G-kode (`.gcode`) fra Creality Print, PrusaSlicer, SuperSlicer, Cura og andre: det som står i fila hentes, og det som mangler
vises med felt å fylle inn. Binær G-kode (`.bgcode`) kan ikke leses ennå. Du drar den slicede fila inn på siden, og får:
- Bilde av platen, navn, printtid og filamentvekt
- **Mine printere:** egen liste med navn du skriver selv; velges per beregning, og automatisk ut fra fila når navnet passer
- **Én linje per filament** (farge, type, gram, kr). Velg fra **Mine filamenter** (egne spolepriser) eller Bambu-prisene (median fra norske butikker), eller skriv pris
- Tre grupper: **Printeren** (strøm og slitasje), **Ekstra deler** (avkrysning, standard 25 kr), **Risiko** (prosent per printer)
- **Hvis den skal selges:** fortjeneste (50 %), frakt og emballasje og moms (25 %), alle av som standard
- **Flere plater:** én fil med alle platene («Export all sliced file») gir total for prosjektet og en linje per plate (bilde, tid, gram, kr)
- **Flere filer:** «Legg til en fil til» legger sammen flere slicede filer til én kostnad
- Fordeling av filamentet: modell, støtte og rensetårn, og gram per del
- Historikk over tidligere beregninger, og utskrift/PDF

- **Oppsett første gang:** tre korte steg (printer, strømpris, egne filamenter). Nye brukere ser ingen andres tall
- **⚙️ Innstillinger** øverst til høyre, i faner: Printere, Mine filamenter, Strøm/frakt/deler, Salg, Lagre og hente
- **Merking:** 💾 huskes, 🟡 forslag som bør sjekkes (til tallet endres eller «Stemmer» trykkes), «gjelder bare denne beregningen»
- **Ny beregning**, valg om printerslitasje skal tas med, «Lagre som mitt filament», eksport/import av innstillinger til fil
- **💬 Gi tilbakemelding** nederst i «?»-vinduet: feil, forslag, ros eller annet, med frivillig e-post. Sendes til en egen mottaker og blir en sak i et privat repo. Brukeren får takk i programmet

Laget for PC og for Norge (kroner, norske priser), bare for filamentprintere. Fila leses bare i nettleseren og sendes ikke noe sted. Det eneste som sendes, er en tilbakemelding brukeren selv skriver og sender.

## Standardverdier (kan endres under ⚙️)
| Verdi | Standard |
| --- | --- |
| Strømpris | 1 kr/kWh |
| Forslag for ny printer | 3 år, 500 kr/år vedlikehold, 500 printtimer/år, risiko 10 % (pris og watt fylles inn i oppsettet) |
| Frakt filament | 100 kr per 5 ruller |
| Ekstra deler | 25 kr |
| Fortjeneste / frakt ved salg / moms | 50 % / 99 kr / 25 % |

## Filamentpriser
`priser.json` har prisen for 1 kg med spole for hver Bambu Lab-type: medianen av Elefun, Polyalkemi og 3DJake
(de butikkene som har typen). GitHub henter nye priser den 1. hver måned. En butikk som ikke kan leses, hoppes over, og
`butikker` i fila viser hva hver butikk ga
(`hent_priser.py`, `.github/workflows/hent-priser.yml`). Filament fra andre merker får
prisen til tilsvarende Bambu-type, og prisen kan alltid endres på linja.

## Filer
| Fil | Hva den er |
| --- | --- |
| `index.html` | Nettsiden |
| `priser.json` | Filamentpriser (oppdateres automatisk) |
| `hent_priser.py` | Henter priser fra Elefun, Polyalkemi og 3DJake |
| `.github/workflows/hent-priser.yml` | Sier når prisene skal hentes |
| `.github/workflows/del-cloudflare.yml` | Lager delekopi (bare index.html og priser.json) og laster den opp til Cloudflare |

## Deling
Delekopien ligger på https://printkost.enurr.workers.dev og oppdateres automatisk når programmet endres og etter hver prishenting.
Kopien sjekkes for spor av GitHub og navn før opplasting. Krever hemmelighetene
`CLOUDFLARE_API_TOKEN` og `CLOUDFLARE_ACCOUNT_ID` i repoet.

## Status
Versjon 2.14 (2.1.2027): hjelpevinduet er bredere på PC, og fanene går over flere linjer, så alle er synlige på både PC og mobil.

Versjon 2.13 (30.12.2026): ny hjelpefane «Hvem står bak?», med lenke til Enurs verksted.

Versjon 2.12 (30.12.2026): «Hvem har laget dette?» nederst i hjelpefanen «Personvern».

Versjon 2.11 (29.12.2026): 👍 tommel opp ved siden av tilbakemeldingsknappen under «?». Bare programnavnet sendes, og nettleseren husker at den er gitt.

**Versjon 2.10** (27. desember 2026): tilbakemeldingsknappen er flyttet fra toppen til nederst i «?»-vinduet, og hjelpefanen «Personvern» erstatter «Tilbakemelding».

**Versjon 2.9** (27. desember 2026): besøkstelling i delekopien.

**Versjon 2.8** (27. desember 2026): knappen 💬 Tilbakemelding med skjema (feil, forslag, ros, annet), takk i programmet og ny hjelpefane «Tilbakemelding».

**Versjon 2.7** (27. desember 2026): Bambu-priser fra flere norske butikker (median), hentet hver måned, med oversikt over butikkene under ⚙️ → Mine filamenter.
Versjon 2.6: «Kjøpt år» per printer (valgfritt, tomt = fra dagen den ble lagt inn), «igjen: X år» ved levetiden, og automatisk «✓ nedbetalt» når levetiden er over (da regnes bare vedlikehold). Ryddigere Salg-fane.
Versjon 2.5: andre slicere (OrcaSlicer, Creality Print, PrusaSlicer/SuperSlicer, Cura m.fl.) med visning av hva som ble funnet og mangler, hjelpefane «Slicere», og salgsvalgene huskes («Ta med» i ⚙️ → Salg, av for nye brukere).
Versjon 2.4: det du skriver i oppsettet første gang blir ikke lenger borte hvis du trykker Esc.
Versjon 2.3: «enkel for alle» – oppsett første gang, ⚙️-innstillinger i eget vindu, Ny beregning, 🟡-merking av forslag, slitasje kan tas bort, «Slik får du fila», eksport/import av innstillinger, PC/Norge-merking.
Versjon 2.2: «Skriv ut / lagre som PDF» også øverst, ved printervalget.
Versjon 2.1: linje per plate, «Legg til en fil til», riktig fordeling på plater med én del, farger på utskrift/PDF.
Versjon 2.0: printerliste, Mine filamenter, ❓-hjelp («Et Enur-program»), automatisk deling.
Versjonen og når prisene sist ble hentet (dato og klokkeslett) står ved signaturen i hjelpevinduet og nederst på siden.
Versjonen økes ved hver endring som legges ut (`VERSJON` øverst i skriptet i `index.html`).
Testet med slicede filer for Bambu Lab P3C (Bambu Studio 2.9), også et prosjekt med 5 plater.
Senere: støtte for andre slicere (OrcaSlicer, PrusaSlicer, Cura).

## Besøkstelling (fra versjon 2.9)
Bare delekopien teller besøk, med Cloudflare Web Analytics (sidevisninger, land og type enhet, ikke hvem).
Jobben `.github/workflows/del-cloudflare.yml` setter inn kodelinjen og et avsnitt under «Personvern» i hjelpen der `index.html` har merkene `telling-hjelp` og `telling-kode`.
Adressen på GitHub teller ingenting. Tom `TELLEKODE` i jobben slår tellingen av.
