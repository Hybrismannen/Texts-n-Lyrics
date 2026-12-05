# R01 — Complete Corpus Analysis

**WP02 · 2026-12-04 · Redaktionell analys, ej författargodkänd · RefA HOLD**

[Korpusgrund](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/6da64b6b7ad3d3a7a426eb5dd20367408e9eb85a/analytics/wp01_integrity.json) · [WP02-index](README.md)

## Räkneenhet och validering

| Mått | Resultat |
| --- | --- |
| Kanoniska källor | 243 |
| Fysiska originalfiler | 253 |
| Läskopior (ej dubbelräknade) | 116 |
| Exkluderade versioner | 10 |
| Ord i atlas | 71 057 |
| Distinkta ordformer i atlas | 12 553 |
| Analysord efter fristående formrubriker | 71 057 |
| Analysordformer | 12 553 |
| Engångsformer | 7 667 |
| MATTR50 median | 0.822 |
| MATTR50 giltiga texter | 235 |
| Frågetecken per 1 000 analysord | 1.31 |
| Skrivna ändelsepar | 1136 / 6310 |

## Mätning efter källfamilj

| Grupp | Källor | Atlasord | Median ord/källa | MATTR50 median | MATTR n | Ord/rad median | Ändelsepar % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Dikt i samtalsarkiv | 2 | 524 | 262.0 | 0.881 | 2 | 5.0 | 30.6 |
| Dikt och prosalyrik | 103 | 25 426 | 221 | 0.84 | 98 | 6 | 12.7 |
| Dubplate | 6 | 2 664 | 414.0 | 0.754 | 6 | 8 | 19.4 |
| Fristående låtprojekt | 5 | 2 624 | 545 | 0.784 | 5 | 8 | 29.9 |
| Fristående text | 13 | 5 329 | 362 | 0.817 | 12 | 7 | 13.2 |
| Grime / junglist | 2 | 415 | 207.5 | 0.853 | 2 | 6 | 36.6 |
| Inspelningslyrik (blandat) | 18 | 6 310 | 340.0 | 0.794 | 18 | 8 | 18.8 |
| Musiklyrik / dancehall-reggae (blandat) | 91 | 26 569 | 247 | 0.808 | 89 | 7.0 | 24.0 |
| Svensk rap / visa | 1 | 424 | 424 | 0.853 | 1 | 8 | 22.2 |
| Övrig sångtext | 2 | 772 | 386.0 | 0.762 | 2 | 7 | 20.0 |

## Metod

Tokenisering: repoets Unicode-regex för bokstavsord, intern apostrof och bindestreck, casefold; separata formrubriker filtreras i den djupanalytiska serien. Atlasens totalsiffra och djupanalysens filterbaserade mått är inte samma nämnare. MATTR50 är glidande 50-ordsfönster, medianen över behöriga källor; kortare texter exkluderas. Hapax är ordformer, inte lemma. Radmått påverkas av export, och tre teckens likhet i slutord är inte fonetiskt rim. Ingen automatisk ljudanalys, syntaxparsning, säker morfemsegmentering eller MTLD införs utan validerat instrument. Samtliga individuella tolvdimensionella mått och sammanhang finns i [källanalysregistret](../../analytics/wp02_source_analysis.json) och [textindex](../../wiki/Texts-Index.md).

Den utökade korpusen gör jämförelsen mellan musiklyrik och poesi möjlig utan att låtsas att arkivet är ett slumpmässigt eller komplett urval av författarskapet.

## Vanliga icke-stoppord (analysserie)

| Ordform | Förekomst |
| --- | --- |
| inte | 216 |
| man | 174 |
| men | 170 |
| life | 124 |
| love | 122 |
| tell | 122 |
| never | 119 |
| time | 113 |
| dis | 110 |
| neva | 102 |
| back | 100 |
| ting | 99 |
| good | 99 |
| bout | 89 |
| right | 86 |
| alla | 85 |
| need | 84 |
| sound | 83 |
| look | 82 |
| oss | 80 |

## References / Källor

- Texts-n-Lyrics (2026). [Tokeniserare](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/6da64b6b7ad3d3a7a426eb5dd20367408e9eb85a/tools/analyze_archive.py) och [djupanalytiskt instrument](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/6da64b6b7ad3d3a7a426eb5dd20367408e9eb85a/tools/deep_analyze.py), lästa 2026-12-04.

- Texts-n-Lyrics (2026). [fryst korpusatlas](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/6da64b6b7ad3d3a7a426eb5dd20367408e9eb85a/docs/data/atlas.json), WP01-revision 6da64b6b7ad3d3a7a426eb5dd20367408e9eb85a, läst 2026-12-04.
- Pius System Codex 5.0 (u.å.), Appendix O, s. 190–191 (projektets styrdokument; ingen publik käll-URL belagd).
