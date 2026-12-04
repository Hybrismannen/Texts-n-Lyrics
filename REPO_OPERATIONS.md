# Texts-n-Lyrics – drift, release och källtäckning

[Aktuell repostatistik](reports/REPOSITORY-STATUS.md) · [PDF-källavstämning](catalog/upload_reconciliation_2026-12-04.json).

**Versionsprincip:** navigera inom samma revision; kandidatens länkning får inte växla till äldre main. `tools/reconcile_repo.py` körs sist efter WP02.

**Källprincip (författarbeslut 2026-12-02):** En text som författaren själv skriver i en chatt är en primärkälla på samma nivå som Apple Anteckningar, Word, RTF, TXT eller en text i en samlingsfil. Ett separat originaldokument krävs inte. Varje identifierad text får ett eget verkshem, oberoende av källbärare. Källstatus beskriver åtkomst till texten, inte dess litterära status. AI-bearbetningar märks separat.

## Author Lock – ägarlås

[Ägarstyrd merge](AUTHOR-LOCK.md) · [Engångsinställning](governance/OWNER-LOCK-SETUP.md). Författaren behöver inte ett andra konto. AI får föreslå; endast författaren får personligen acceptera exakt granskad PR-revision och sammanfoga. Native ruleset migrerad och verifierad aktiv 2026-12-04; anslutningens PR-bypass visar att exklusiv mänsklig behörighet ännu inte är säkerställd. Ingen automatisk merge.

## Aktuell datastatus

| Mätetal | Antal |
| --- | --- |
| Kanoniska källtexter | 242 |
| Verkshem | 258 |
| Fulltextluckor | 2 |
| Redaktionella transkriptioner | 2 |
| Källfiler och läskopior med verifierad hash | 368 |
| Källankrade AI-närläsningar | 242 |

[WP01-kontrollrapport](reports/WP01-CORPUS-INTEGRITY.md) · [Datakvitto](analytics/wp01_integrity.json).

## Kanonisk arkitektur

1. `originals/` – källbevarade original; dessa ändras aldrig av analysprogrammen.
2. `readable/` – extraktioner för läsning och mätning; inte nya källor.
3. `catalog/` – bibliografiska belägg, granskningsankare, skärmbildsobservationer och olösta luckor.
4. `analytics/` – primärstatistik och kontrollrapporter, baserade på en unik källa per text.
5. `docs/data/` – data till webbdashboarden, inklusive samtliga registrerade verkshem.
6. `wiki/verk/` – källbaserad textanalys per kanonisk källa.
7. `wiki/delverk/` – preliminära segment ur samlingsdokument; aldrig dubbelräknade.
8. `wiki/referenser/`, `wiki/redaktionella/` – källkontroll för osäkrade original.
9. `wiki/hem/` – textens centrala sida (fulltext där den finns, metadata, om verket, analys och taggar).

10. `catalog/public_works.json` och `wiki/Publika-verk.md` – publika medverkanden, utgåvor, källbelägg och länkar till berörda verk. Fem BLÄCK-deltexter har importerats i PR #11 enligt författarens källbeslut. Manus och publikt framförande är separata belägg; RefA och Author Lock kvarstår.

11. `production/` – separata produktionshem för pågående litterära projekt: utvecklingsplanering, forskningsfrågor, redaktionella förslag och beslut; inte originaltext eller korpusunderlag. [An aboundance of love – Production Home](production/an-aboundance-of-love/README.md).

## Webbgränssnitt

Källkod: [webbdashboard](docs/index.html) · [alla verkshem i webbgränssnittet](docs/homes.html) · [artistprofiler](docs/artists.html) · [kvalitetsdashboard](docs/quality.html).

**Publiceringsstatus vid baslinjen:** HTML, JavaScript och verkshemsdata kan byggas och valideras. GitHub Pages är **inte aktiverat**; en lyckad byggkörning utan körda `Setup Pages`, `Upload site artifact` och `Deploy GitHub Pages` är **inte** en publicerad webbplats.

**Publiceringsgrind:** [BDH output review](reports/BDH-OUTPUT-REVIEW-2026-12-04.md) är lokal granskning, inte publiceringsklarering. Pages körs endast manuellt från main efter separat Director-beslut, RefA PASS och BDH SEO-releasebevis. Ingen automatisk Pages-publicering vid merge. När dessa grindar är uppfyllda kan ägaren aktivera Settings → Pages → Source: GitHub Actions och köra [Publish Texts-n-Lyrics Dashboard](https://github.com/Hybrismannen/Texts-n-Lyrics/actions/workflows/deploy-dashboard.yml).

## Separat GitHub Wiki

Alla Markdown-sidor fungerar direkt i repoets `wiki/`-mapp. Den separata GitHub Wiki-fliken kräver ett initialt `Home` i Wiki-UI innan GitHub skapar `Texts-n-Lyrics.wiki.git`.

**Separat publiceringsbeslut:** Native Wiki initialiseras av ägaren och speglas endast genom manuellt godkänd [Wiki-workflow](https://github.com/Hybrismannen/Texts-n-Lyrics/actions/workflows/publish-native-wiki.yml) från main när RefA är PASS. Korpus-workflowen speglar inte till native Wiki. Markdown-wikin i repot är den kanoniska källan.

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
python3 tools/author_lock.py
python3 tools/wp01_integrity.py
python3 tools/wp02_reports.py
python3 tools/author_lock.py
python3 tools/validate_harp.py
python3 tools/reconcile_repo.py
python3 tools/rights_notice.py --check
python3 tools/author_lock.py
```

GitHub Actions `corpus-statistics.yml` bygger och validerar motsvarande pipeline; endast förslagsbranchen får automatiskt incheckade härledda data. Main uppdateras genom godkänd PR. Källfiler får aldrig raderas eller slås ihop automatiskt enbart på grund av lexikala likheter.

## Inhämtning som ännu återstår

- Any many wanna know how we complete
- Utter disregard for petulant subtleties
- Nu är det så här!
- Trubadur O – En kastanj faller sällan ensam

Övriga källversioner och samlingsgränser kan behöva ytterligare kontroll. Se källmanifest och WP01-rapport.

### Auktoritetsprincip

**Arkivkälla → källtext → textdel → tolkning → dashboard**. Alla tolkningar måste vara märkta som mänskligt verifierade, AI-källkontrollerade eller enbart automatiska indikatorer. Statistik räknas på kanoniska källtexter; olika versioner, delverk, katalogposter och referenser får inte dubbelräknas.
