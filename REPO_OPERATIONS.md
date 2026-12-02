# Texts-n-Lyrics – drift, release och källtäckning

**Källprincip (författarbeslut 2026-12-02):** En text som författaren själv skriver i en chatt är en primärkälla på samma nivå som Apple Anteckningar, Word, RTF, TXT eller en text i en samlingsfil. Ett separat originaldokument krävs inte. Varje identifierad text får ett eget verkshem, oberoende av källbärare. Källstatus beskriver åtkomst till texten, inte dess litterära status. AI-bearbetningar märks separat.

## Status per 2026-12-02

| Kontrollenhet | Verifierat mått | Källa |
| --- | ---: | --- |
| Fysiska originalfiler i GitHub-importen | 120 | `analytics/unique_text_index.json` |
| Kanoniskt unika källtexter | 117 | `analytics/unique_text_index.json` |
| Sammanförda dubbletter/versioner | 3 | `analytics/unique_text_index.csv` |
| Individuella källanalyssidor | 117 | `analytics/deep_analysis_coverage.json` |
| Segmenterade deltextblock i tre källor | 11 | `docs/data/atlas.json` |
| AI-källkontrollerade litterära närläsningar | 117 | `analytics/editorial_quality_audit.json` |
| Mänskligt godkända litterära tolkningar | 0 | `analytics/editorial_quality_audit.json` |
| Katalogposter med individuella verkshem | 252 | `docs/data/work_homes.json` |
| Verkshem med original/fulltext | 117 | `docs/data/work_homes.json` |
| Verkshem med provisoriska deltexter | 11 | `docs/data/work_homes.json` |
| Verkshem med enbart redaktionell transkription | 2 | `docs/data/work_homes.json` |
| Verkshem med extern läst fulltext (ej återpublicerad) | 5 | `docs/data/work_homes.json` |
| Sammansatta verk | 1 | `docs/data/work_homes.json` |
| Verkshem som väntar på inhämtning av fulltext | 116 | `docs/data/work_homes.json` |
| Historiska chattitlar i register | 62 | `docs/data/atlas.json` |
| Titelobservationer från Apple Anteckningar | 94 | `catalog/apple_notes_screenshots.json` |
| Observerade träffar i appens sökning #poesi | 72 | Skärmbildsmetadata; EJ antal unika verk |
| Synliga titlar i appens sökning #lyrics | 22 | 20 under Anteckningar och två överst; EJ antal unika verk |

**OBS:** 117, 252, 94, 72, 22 och 62 betyder olika saker och får inte adderas eller likställas med ett verifierat antal litterära verk. Detta är en baslinje vid angivet datum. Dynamiskt kanoniskt antal ska alltid läsas ur de senaste genererade JSON-filerna.

## Kanonisk arkitektur

1. `originals/` – källbevarade original; dessa ändras aldrig av analysprogrammen.
2. `readable/` – extraktioner för läsning och mätning; inte nya källor.
3. `catalog/` – bibliografiska belägg, granskningsankare, skärmbildsobservationer och olösta luckor.
4. `analytics/` – primärstatistik och kontrollrapporter, baserade på en unik källa per text.
5. `docs/data/` – data till webbdashboarden, inklusive 252 verkshem.
6. `wiki/verk/` – källbaserad textanalys per kanonisk källa.
7. `wiki/delverk/` – preliminära segment ur samlingsdokument; aldrig dubbelräknade.
8. `wiki/referenser/`, `wiki/redaktionella/` – källkontroll för osäkrade original.
9. `wiki/hem/` – textens centrala sida (fulltext där den finns, metadata, om verket, analys och taggar).

10. `catalog/public_works.json` och `wiki/Publika-verk.md` – publika medverkanden, utgåvor, källbelägg och länkar till berörda verk. Externa privata fulltexter läses utan att automatiskt publiceras i öppet repo.

11. `production/` – separata produktionshem för pågående litterära projekt: utvecklingsplanering, forskningsfrågor, redaktionella förslag och beslut; inte originaltext eller korpusunderlag. [An aboundance of love – Production Home](production/an-aboundance-of-love/README.md).

## Webbgränssnitt

Källkod: [webbdashboard](docs/index.html) · [alla verkshem i webbgränssnittet](docs/homes.html) · [artistprofiler](docs/artists.html) · [kvalitetsdashboard](docs/quality.html).

**Publiceringsstatus vid baslinjen:** HTML, JavaScript och verkshemsdata kan byggas och valideras. GitHub Pages är **inte aktiverat**; en lyckad byggkörning utan körda `Setup Pages`, `Upload site artifact` och `Deploy GitHub Pages` är **inte** en publicerad webbplats.

**Engångsåtgärd för ägaren:** Öppna repository **Settings → Pages → Build and deployment → Source: GitHub Actions**. Spara. Öppna sedan [Publish Texts-n-Lyrics Dashboard](https://github.com/Hybrismannen/Texts-n-Lyrics/actions/workflows/deploy-dashboard.yml) och välj **Run workflow**. Verifiera att även **deploy**-jobbet har genomförts och att GitHub visar en riktig `page_url` innan någon publik webbplatsadress kommuniceras.

## Separat GitHub Wiki

Alla Markdown-sidor fungerar direkt i repoets `wiki/`-mapp. Den separata GitHub Wiki-fliken kräver ett initialt `Home` i Wiki-UI innan GitHub skapar `Texts-n-Lyrics.wiki.git`.

**Engångsåtgärd:** Öppna [Wiki](https://github.com/Hybrismannen/Texts-n-Lyrics/wiki) och skapa/initialisera startsidan `Home`, om detta ännu inte har gjorts. Kör sedan [Corpus statistics and literary wiki source](https://github.com/Hybrismannen/Texts-n-Lyrics/actions/workflows/corpus-statistics.yml). Granska loggen **Mirror generated pages to the native GitHub Wiki if initialized** för en verklig push och kontrollera att textenheterna syns. Grön CI-körning i sig kan betyda att Wiki-speglingen hoppades över.

## Omkörning av alla analyser

```bash
python3 tools/unique_texts.py
python3 tools/analyze_archive.py
python3 tools/build_library.py
python3 tools/deep_analyze.py
python3 tools/quality_report.py
python3 tools/test_editorial_quality.py
python3 tools/build_work_homes.py
python3 tools/test_work_homes.py
python3 tools/compare_versions.py
python3 tools/test_versions.py
python3 tools/test_deep_wiki.py
python3 tools/test_site.py
node --check docs/assets/app.js
```

GitHub Actions `corpus-statistics.yml` kör om motsvarande pipeline och skriver uppdaterade index och Markdown-sidor. Källfiler får aldrig raderas eller slås ihop automatiskt enbart på grund av lexikala likheter.

## Inhämtning som ännu återstår

- Apple Anteckningar: 72 observerade `#poesi`-träffar har inte exporterats till källfiler. Samtliga 72 observerade titlar finns dokumenterade från tio skärmbilder i katalogen och har individuella verkshem. Ytterligare 22 synliga #lyrics-titlar från tre skärmbilder är registrerade, med 14 nya verkshem och åtta tidigare registrerade. Fulltext är ännu inte inhämtad från Anteckningar.
- Tidigare ChatGPT-chattar: 62 bibliografiska titlar kräver originaltext och versionskontroll. De ska inte räknas in som 62 nya självständiga verk.
- Ytterligare Drive-källor: ingen fullständig traversering verifierad.
- Samlingsdokument: elva preliminära textblock har avgränsats; fullständig verifiering av individuella verk saknas.
- Mänsklig granskning och originaldatering: 117 källankrade AI-närläsningar har inte godkänts av författaren och datum måste verifieras från originalmetadata.
- Artistattribuering: skilj titelkreditering från omnämnande i låttext och från upphov.

### Auktoritetsprincip

**Arkivkälla → källtext → textdel → tolkning → dashboard**. Alla tolkningar måste vara märkta som mänskligt verifierade, AI-källkontrollerade eller enbart automatiska indikatorer. Statistik räknas på kanoniska källtexter; olika versioner, delverk, katalogposter och referenser får inte dubbelräknas.
