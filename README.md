# Printkost – hva koster en 3D-print?

**Adresse:** https://enurpriv.github.io/printkost/

## Hva programmet gjør
Regner ut hva en 3D-print koster. Du drar en slicet fil fra Bambu Studio
(`.gcode.3mf`, laget med «Export plate sliced file») inn på siden, og får:
- Bilde av platen, navn, printtid og filamentvekt
- **Én linje per filament** (farge, type, gram, kr) med Elefuns pris for Bambu-filament + frakt
- **Strøm** (timer × watt × strømpris)
- **Slitasje på printeren** (innkjøp fordelt på levetid, pluss vedlikehold, per printtime)
- **Ekstra deler** (avkrysning, standard 25 kr, kan endres)
- **Risiko for feilprint** (10 % påslag)
- **Hvis den skal selges:** fortjeneste (50 %), frakt og emballasje og moms (25 %), alle av som standard
- Fordeling av filamentet: modell, støtte og rensetårn, og gram per del
- Historikk over tidligere beregninger, og utskrift/PDF

Fila leses bare i nettleseren og sendes ikke noe sted.

## Standardverdier (kan endres under «Innstillinger»)
| Verdi | Standard |
| --- | --- |
| Strømpris | 1 kr/kWh |
| Printerens forbruk | 210 W (Bambu Lab P3C med PLA) |
| Printer | 13 000 kr, 3 år, 800 kr/år i vedlikehold, 600 printtimer/år |
| Frakt filament | 100 kr per 5 ruller |
| Ekstra deler | 25 kr |
| Risiko | 10 % |
| Fortjeneste / frakt ved salg / moms | 50 % / 99 kr / 25 % |

## Filamentpriser
`priser.json` har prisen for 1 kg med spole for hver Bambu Lab-type hos Elefun.
GitHub sjekker den 1. hver måned og henter nye priser hvis de er eldre enn 100 dager
(`hent_priser.py`, `.github/workflows/hent-priser.yml`). Filament fra andre merker får
prisen til tilsvarende Bambu-type, og prisen kan alltid endres på linja.

## Filer
| Fil | Hva den er |
| --- | --- |
| `index.html` | Nettsiden |
| `priser.json` | Filamentpriser (oppdateres automatisk) |
| `hent_priser.py` | Henter priser fra Elefun |
| `.github/workflows/hent-priser.yml` | Sier når GitHub skal kjøre |

## Status
Versjon 1, desember 2026. Testet med en slicet fil for Bambu Lab P3C (Bambu Studio 2.9).

Del av Runes programsamling – se startsiden https://enurpriv.github.io
