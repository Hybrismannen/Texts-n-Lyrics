# Kvalitetsdashboard – redaktionell granskningsstatus

**Datagrund:** [kanoniskt originalregister](../analytics/unique_text_index.json) · [sidtäckning](../analytics/deep_analysis_coverage.json).

| Kontrollerbar status | Antal | Innebörd |
| --- | --- | --- |
| Unika kanoniska källtexter | 243 | Primär analysenhet; original+läskopia räknas en gång |
| Textenheter med source-checked AI-närläsning | 243 | Belagd mot källtext men inte godkänd av författaren |
| Textenheter som väntar på textspecifik närläsning | 0 | Enbart regelbaserad analys finns |
| Källfiler med segmenteringsregler | 3 | Textblock undersökta, inte säkra individuella verk |
| Preliminära deltextblock | 11 | Har egna sidor och räknas inte som nya källor |
| Källor med endast osäkra artistnamnsomnämnanden | 20 | Inkluderas inte i säkra artisttotaler |
| Historiska chattreferenser | 62 | Referensregister, inte antal saknade fulltexter |
| Mänskligt godkända litterära tolkningar | 0 | Författarens godkännande har inte dokumenterats |

## Valideringsnivåer

1. **Maskinkontrollerad fulltext:** för 243 källor; frekvens och struktur kan räknas om.
2. **Källankrad AI-närläsning:** 243 specifika texter, med kontrollerade belägg.
3. **Provisorisk verksegmentering:** elva textblock ur tre källor; en angiven återanvändning av text.
4. **Författarens godkännande:** ännu inte registrerat, får aldrig antas.

## Granskningsvägar

- [0 textenheter att närläsa](Review-Queue.md)
- [Artistattribuering – belägg och osäkerhet](Attribution-Review.md)
- [Verkgränser och textåteranvändning](Segmentation-Review.md)
- [Möjliga textvarianter och återbruk](Version-Candidates.md)
- [Alla individuella Markdown-sidor](Texts-Index.md)
- [Analysramverk](Deep-Method.md)

**Kvalitetsprincip:** artistnämning ≠ artistkredit, fil ≠ litterärt verk, dokumentversion ≠ nytt verk, ordträff ≠ bevisad tolkning.
