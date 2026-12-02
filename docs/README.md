# Texts-n-Lyrics – webbdashboard

`docs/index.html` är startsidan. Hela registret med 252 verkshem och källstatus finns i `homes.html`. Underinstrumenten finns under `works.html`, `artists.html`, `genres.html`, `themes.html`, `words.html`, `figures.html` och `quality.html`, med underprofiler i `artists/`.

**Verkshem:** [252 katalogposter inklusive titlar utan inhämtad fulltext](../wiki/Verkshem.md). Varje hem visar textstatus, metadata, Om verket, analys och taggar. Verkshem är inte verifierat antal unika litterära verk.

Sidorna läser källbundna data från `docs/data/atlas.json` och delar källregister med `wiki/Texts-Index.md`. En webbläsare behöver JavaScript och en HTTP-server; dubbelklick i filsystemet fungerar inte nödvändigtvis eftersom `fetch` läser lokal JSON. Lokalt: `cd docs && python3 -m http.server 8000`; öppna `http://localhost:8000/`.

GitHub visar endast HTML som källkod på blob-sidor. För en publik dashboardsajt måste GitHub Pages vara påslaget för repo och dess deploy-flöde vara godkänt. Källfilerna finns oberoende av Pages.

**Kontrollregler:** 117 kanoniska källtexter; delverk och registerreferenser räknas inte en andra gång. Artistprofiler använder bara källa/titel/rubrik som kreditering, medan osäkra omnämnanden redovisas separat. Kvalitetsregistret finns i [wiki/Quality-Overview.md](../wiki/Quality-Overview.md).

**Drift och publicering:** [REPO_OPERATIONS.md](../REPO_OPERATIONS.md) ger verifierat basläge, CI-ordning, krav för att aktivera GitHub Pages och inbyggd GitHub Wiki samt kvarstående importluckor.

## Publication Intelligence

Se publications.html. Data byggs från det kanoniska registret med python3 tools/publication_intelligence.py build; inga live-statusar utan primärkällestyrkt kontroll.

**Publika verk och medverkanden:** [register](../wiki/Publika-verk.md), separat från publikationskandidater. Fem externa lästa fulltexter och ett sammansatt verk ingår i verkshemsregistret utan att räknas in i importerad korpus.
