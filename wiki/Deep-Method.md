# Analysramverket – version 2.0

## Datamodell och källintegritet

1. **Fil**: original som bevaras oförändrat i originals/.
2. **Kanonisk textkälla**: innehållsligt unik källa efter restriktiv dupliceringskontroll. Detta är den enda analysenhet som får räknas i totalsumman.
3. **Delverk**: en segmenterad text ur en samlingsfil. Ger egen sida men räknas inte utöver samlingsfilens ord.
4. **Referens utan fulltext**: får endast en metadata- och källkontrollsida.
5. **Redaktionell transkription**: markeras som icke-kanonisk om ursprunglig dialog saknas.

## De tolv analysdimensionerna

| Dimension | Observerbar indikator | Viktig begränsning |
| --- | --- | --- |
| 1. Lexikal profil | Ordfrekvens, MATTR 50, hapax, sällsynta former | Språkdräkt och längd påverkar måtten |
| 2. Flerspråkighet | Lexikala markörer för svenska, engelska och patois | Markörfrekvens är inte kvalitetssäkrad språkidentifiering |
| 3. Syntax och retorik | Negationsmarkörer, frågetecken, tilltalsformer | Ingen fullständig syntaktisk parser |
| 4. Textform | Radlängder, repetition, skiljetecken | Extraktion från RTF/Word kan ha ändrat radbrytningar |
| 5. Rim och fonetik | Sista tre skrivtecknen i slutord; textupprepning | Ortografisk likhet är inte hörbart rim eller flow |
| 6. Semantiska fält | Fördefinierade ordlistor och ämnesindikatorer | Inte fullständig semantisk eller bildspråksanalys |
| 7. Metaforer och symboler | Kandidatdomäner, t.ex. natur och kropp | Inga metaforer påstås verifierade utan närläsning |
| 8. Känslovokabulär | Ordfamiljer för hopp, sorg, rädsla, glädje | Inte sentimentdiagnos eller författarpsykologi |
| 9. Röst och perspektiv | Pronomenordformer och artistmarkörer | Grammatiska roller kräver manuell kontextvalidering |
| 10. Samhälls- och idéinnehåll | Befintliga temalistor i analyze_archive.py | Politisk allegori kan helt sakna politiska nyckelord |
| 11. Stilistiska samband | TF–IDF-kosinus över innehållsord | Lexikal närhet är inte säkert tematisk närhet |
| 12. Utveckling över tid | Originaldatering/versioner när belagda | Ej körd där datering saknas |


## Spårbarhet och status

- Enheternas titel och fil härstammar direkt från [originalarkivet](https://github.com/Hybrismannen/Texts-n-Lyrics/tree/main/originals).
- Ordförekomster analyseras från kanoniska lästexter, inte både Wordfil och export.
- _Ingen registrerad manuell närläsning_ är en tillåten slutsats. Den ersätts inte med ett genererat resonemang.
- Allt som märks 'indikator' är mätbart inom den angivna ordlistan, inte litterär sanning.
- Eventuella överlapp mellan verk och artistidentiteter måste kontrolleras av författaren.
- När delverk får eget kanoniskt original ska de ersätta sin gamla behållarstatistik, aldrig adderas en andra gång.
- För varje ny källfil regenereras samtliga relevanta sidor automatiskt och testas.

## Fördjupningsregister

- [Alla individuella textenheter](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/main/wiki/Texts-Index.md)
- [Genrer och arkivgrupper](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/main/wiki/Deep-Genres.md)
- [Artistprofiler](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/main/wiki/Deep-Artists.md)
- [Äldre register och källstatus](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/main/wiki/Unika-texter.md)

## Dokumenterad kontroll

- **242** kanoniska original → **242** analyssidor.
- **11** upptäckta delverk → **11** egna sidor.
- **62** registerreferenser → **62** metadata-only sidor.
- **2** redaktionella transkriptioner → **2** status-/källsidor.

Kvalitetskontrollerna ska kontrollera unik sid-ID, fysiskt existerande fil, status och full källbindning. [Källkoden](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/main/tools/deep_analyze.py) utför de reproducerbara beräkningarna.
