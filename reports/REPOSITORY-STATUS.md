# Repository reconciliation — aktuell status

**2026-12-04 · förslagsrevision · Author Lock / RefA HOLD.**

| Mått | Antal |
| --- | ---: |
| Kanoniska källtexter | 242 |
| Fysiska originalfiler | 252 |
| Exkluderade versioner/dubbletter | 10 |
| Läsrepresentationer | 116 |
| Verkshem | 258 |
| Kanoniska källor med fulltext | 242 |
| Delverk | 11 |
| Titelposter utan fulltext | 2 |
| Redaktionella transkriptioner | 2 |
| Sammansatta verk | 1 |
| Ordförekomster | 70884 |
| Distinkta ordformer | 12478 |
| Källankrade AI-läsningar | 242 |
| Författargodkända | 0 |
| Historiska chattreferenser | 62 |
| Skyddade käll- och läsfilshashar | 368 |
| Unika PDF-källor i senaste avstämning | 119 |

[Maskinell status](../analytics/repository_status.json) · [PDF-avstämning](../catalog/upload_reconciliation_2026-12-04.json) · [Verkshem](../wiki/Verkshem.md) · [Fullständigt textindex](../wiki/Texts-Index.md) · [WP02](WP02/README.md).

## Revisions- och källavstämning

Granskad kandidat: [3fffc5fdc4466521e668af9aa1902e5ba2de5a0a](https://github.com/Hybrismannen/Texts-n-Lyrics/commit/3fffc5fdc4466521e668af9aa1902e5ba2de5a0a). Main 5cd7b853cb93ca1c0e060a0555554d6ad8bafd3a har 120 källfiler/117 kanoniska källor. 132 ytterligare källfiler finns i kandidaten. Alla 119 unika PDF-filer i den aktuella leveransen (142 förekomster med nästlad ZIP, 23 byteidentiska dubbletter) motsvarar tidigare registrerat textinnehåll efter borttagning av layoutblanksteg. Ett PDF-dokument med två explicit markerade versioner har kontrollerats som två separata texter. Samtliga PDF-vägar i källmanifestet finns i Git-trädet och unika textregistret och matchar låsmanifestet. Ingen ny import eller omskrivning behövs för denna leverans.

## Öppna originalärenden

- Any many wanna know how we complete — titelpost, tidigare assistenttranskription ej auktoritativ.
- Utter disregard for petulant subtleties — titelpost.
- Nu är det så här! — redaktionell transkription, originalversion ej verifierad.
- Trubadur O – En kastanj faller sällan ensam — redaktionell transkription, originalversion ej verifierad.

## Åtgärder

Länkgeneratorer använder aktuell revision och hela textkatalogen visas i webbdashboarden. Verkshem, källregister, läsningar, metadata och publication bridge ska jämföras vid varje bygge. HARP:s historiska snapshot märks som historisk. Inga analyser eller statistik från historiska versioner får överlagra aktuell korpus. Brand output review och Author Lock måste hanteras före godkänd release; tidigare brand guard saknade output review. Ingen giltig releaseattest skapas här.

Korpussiffror är dokumentbaserade, inte ett verifierat antal självständiga verk. 62 chattreferenser är inte 62 saknade fulltexter. Main merge och Pages/native Wiki kvarstår HOLD.

## Author Lock – ändrad godkännandemodell

Författarens direktiv 2026-12-04: [ägarlås utan dubbla konton](../AUTHOR-LOCK.md). Native migrering och verifiering återstår enligt [inställningsguide](../governance/OWNER-LOCK-SETUP.md). Ingen ändring av källor eller tidigare analysstatus, ingen merge eller author approval.

## BDH – lokal granskning 2026-12-04

[BDH output review](BDH-OUTPUT-REVIEW-2026-12-04.md): 347/347 kontroller, 19 HTML-sidor, 3 diagram, 41 renderade skärmbilder. Lokal granskning PASS inom testad omfattning; publicering, full tillgänglighetscertifiering, RefA och individuell rättighetskontroll HOLD. Inga originaländringar.
