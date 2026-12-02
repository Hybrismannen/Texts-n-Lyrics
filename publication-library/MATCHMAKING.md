# Matchmaking v1.0

Verksmatchning är redaktionell, inte en uppskattad antagningssannolikhet. Publikationsbiblioteket är separat från original och analyser.

## Workflow
1. Välj stabilt work_id från verkshem, inte filnamn som identifierare för flera verk i samma källa.
2. Bekräfta form, språk, längd, genre, tematik, stil, översättningsbehov, tidigare publicering och AI-proveniens. Behåll språkvarianter (svenska, engelska, patois) utan att anta att patois är felaktig engelska.
3. Första upptäckt: filtrera genre och fokus. Kandidatlistan är inte en shortlist för inskick. Kör `python tools/match_publications.py --genre poetry --query "experimental"` från repo-roten. Eller `--genre essay --query "politics"`. Verktyget läser inga manus.
4. Fördjupa: redaktionell passform 0–3 vardera för form, tema, stil och publik; max 12. För okända dimensioner anges unknown, inte noll. Rangordna endast jämförbara kompletta profiler. Dokumentera 3–5 faktiskt lästa exempeltexter.
5. Behörighetsgrind: godtagbart språk/form/längd, författarvillkor, tidigare publicering, AI, rättigheter, live call, avgift, samtidiga inskick. Om okänt: HOLD. Om känd konflikt: INELIGIBLE. Endast verifierad och godkänd grind: READY. Användarens preferens för betalning utan avgift får inte förväxlas med behörighet.
6. Om ett verk är offentligt i detta GitHub-repo: märk potentiellt tidigare publicerat. Kontrollera direkt med tidskriften vid tvekan. För en outgiven översättning: kontrollera om tidigare originalpublicering är tillåten. En utgiven låt, ljudfil eller framförande kan kräva särskilda regler. Låttext blir inte automatiskt godtagbar poesi.
7. Manus lämnas inte ut utan separat beslut.

## Taxonomibrygga
Befintliga dokumenttaggar i analytics/document_tags.csv är lexikala indikatorer, inte fastställd genre eller avsikt. Dikt/prosalyrik -> poetry/hybrid; musiklyrik/grime/dubplate -> performance/poetry endast efter redaktionell bedömning; fristående text -> essay/fiction/creative_nonfiction efter närläsning. Befintliga teman (existens, identitet, politik, natur, musik, relationer) jämförs med fokusbeskrivningen, inte med uppdiktade redaktionskrav.

## Exempel på strategiska spår
- Poesi och prosalyrik: Lyrikvännen, Rattle, Poetry Magazine, Poetry Ireland Review.
- Samhälls-/idéessä: Boston Review, The Drift, Aeon, Guernica, Glänta.
- Experiment och spekulativ form: Haven Speculative, Okay Donkey, SAND, AGNI.
- Språk och översättning: The Scandinavian Quarterly, Asymptote.
- Patois, diaspora och performance: Moko, sx salon, Caribbean Poetry Magazine, Going Down Swinging (behörighet, kulturkontext och uttrycksform måste kontrolleras). Ingen av dessa är automatiskt ett passande reggae-/dancehall-lyrikforum.

Inga faktiska verk har matchats eller bedömts som READY i denna version.
