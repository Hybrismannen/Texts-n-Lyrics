# Texts-n-Lyrics – webbdashboard

[Aktuella siffror](../reports/REPOSITORY-STATUS.md) · [Machine status](data/repository_status.json).

`docs/index.html` är startsidan. Verksregistret läses från `data/work_homes.json`; `homes.html` visar källstatus och artistkreditering. [Aktuella antal och integritetskontroll](../analytics/wp01_integrity.json) genereras från korpusen, inte från statiska dokumentationssiffror.

## Data och navigering

| Ingång | Funktion |
| --- | --- |
| `homes.html` | Samtliga verkshem, källstatus och kreditering |
| `works.html` | Kanoniska textkällor |
| `artists.html`, `artists/` | Artistprofiler enligt författarens genre- och Patwa-regel |
| `genres.html`, `themes.html`, `words.html`, `figures.html` | Korpusindikatorer, inte slutlig litterär tolkning |
| `quality.html` | Käll- och analysstatus |
| `wp02.html` | WP02 – författarskapsanalys och R01–R10 |
| `publications.html` | Publiceringsbibliotek; ingen automatiserad inskickning |

[Verksregister](../wiki/Verkshem.md) · [Metadataregister](data/work_metadata.json) · [Artistregel](../catalog/artist-routing-policy.json) · [Granskningskö](../wiki/Artist-Routing.md) · [Publika verk](../wiki/Publika-verk.md) · [WP01](../reports/WP01-CORPUS-INTEGRITY.md).

Delverk och alternativa versioner dubbelräknas inte. Historisk källkreditering, effektiv artistkreditering och övergripande författarskap är separata fält. Datum i Anteckningar är observerade datum, inte automatiskt skrivdatum. Saknade uppgifter lämnas null/okända. Fördjupad kvalitativ analys hör till WP02.

## Lokal körning och publiceringsgrind

Kör `cd docs && python3 -m http.server 8000` och öppna `http://localhost:8000/`. JavaScript hämtar lokala JSON-filer; direkt öppning från filsystemet kan därför misslyckas. GitHub visar HTML-källkod, inte en driftsatt webbplats. Källregister på förslagsbranch är avsedda att granskas där; navigeringen använder källrevisionen i `data/repository_status.json`; samma-revisionslänkar används i Markdown. Ingen automatisk övergång till main.

GitHub Pages är inte aktiverat vid kontroll 2026-12-04. Ingen påhittad webbplatsadress. Aktivering och eventuell separat Wiki-spegling är egna publiceringsbeslut, efter Author Lock och tillämplig RefA. [Driftinstruktion](../REPO_OPERATIONS.md) · [Author Lock](../AUTHOR-LOCK.md).

[BDH output review](../reports/BDH-OUTPUT-REVIEW-2026-12-04.md) · 347/347 lokala kontroller; separat publiceringsgrind HOLD.
