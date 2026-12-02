# Kvalitetsdashboard – redaktionell granskningsstatus

**Datagrund:** [kanoniskt originalregister](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/main/analytics/unique_text_index.json) · [sidtäckning](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/main/analytics/deep_analysis_coverage.json).

| Kontrollerbar status | Antal | Innebörd |
| --- | --- | --- |
| Unika kanoniska källtexter | 117 | Primär analysenhet; original+läskopia räknas en gång |
| Textenheter med source-checked AI-närläsning | 117 | Belagd mot källtext men inte godkänd av författaren |
| Textenheter som väntar på textspecifik närläsning | 0 | Enbart regelbaserad analys finns |
| Källfiler med segmenteringsregler | 3 | Textblock undersökta, inte säkra individuella verk |
| Preliminära deltextblock | 11 | Har egna sidor och räknas inte som nya källor |
| Källor med endast osäkra artistnamnsomnämnanden | 20 | Inkluderas inte i säkra artisttotaler |
| Chattreferenser utan verifierad fulltext | 62 | Metadata finns, men inget källunderlag för djupanalys |
| Mänskligt godkända litterära tolkningar | 0 | Författarens godkännande har inte dokumenterats |

## Valideringsnivåer

1. **Maskinkontrollerad fulltext:** för 117 källor; frekvens och struktur kan räknas om.
2. **Källankrad AI-närläsning:** 12 specifika texter, med kontrollerade belägg.
3. **Provisorisk verksegmentering:** elva textblock ur tre källor; en angiven återanvändning av text.
4. **Författarens godkännande:** ännu inte registrerat, får aldrig antas.

## Granskningsvägar

- [0 textenheter att närläsa](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/main/wiki/Review-Queue.md)
- [Artistattribuering – belägg och osäkerhet](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/main/wiki/Attribution-Review.md)
- [Verkgränser och textåteranvändning](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/main/wiki/Segmentation-Review.md)
- [Möjliga textvarianter och återbruk](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/main/wiki/Version-Candidates.md)
- [Alla individuella Markdown-sidor](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/main/wiki/Texts-Index.md)
- [Analysramverk](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/main/wiki/Deep-Method.md)

**Kvalitetsprincip:** artistnämning ≠ artistkredit, fil ≠ litterärt verk, dokumentversion ≠ nytt verk, ordträff ≠ bevisad tolkning.
