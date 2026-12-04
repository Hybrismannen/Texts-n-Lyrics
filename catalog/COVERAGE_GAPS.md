# Källinventering – dokumenterade luckor och status

**Status: ofullständig.** Detta är ett granskningsregister, inte en uppskattning av det totala antalet unika litterära verk.

**Aktuell förslagsrevision, 2026-12-04:** 242 kanoniska källtexter, 258 verkshem, två saknade fulltexter och två separat redaktionella transkriptioner. 117-siffrorna nedan är historisk baslinje, inte aktuell korpus. Se [WP01-kvitto](../analytics/wp01_integrity.json) och [WP02 statusanalys](../reports/WP02/STATUS-AUDIT-2026-12-04.md). Main och extern publicering kvarstår HOLD.

## Historisk inventering (117-baslinjen; före fulltextintaget)

| Samling | Observerat antal | Vad antalet betyder | Ingår i nuvarande 117? |
| --- | ---: | --- | --- |
| `originals/` i GitHub | 120 | Fysiska originalfiler och källnära textfiler | 117 efter deduplicering av 3 versioner |
| `readable/` i GitHub | 116 | Läsbara representationer, ofta av samma källfil | Nej, de räknas inte som nya verk |
| Apple Anteckningar, sökning `#poesi` | 72 sökträffar | Skärmbild visar 2 ”Bästa sökträffar” och 70 under ”Anteckningar” i iCloud | 72 titlar registrerade; fulltext ej inhämtad |
| Apple Anteckningar, sökning `#lyrics` | 22 synliga titlar | 20 träffar under Anteckningar och två överst i separat grupp | 22 titlar registrerade; fulltext ej inhämtad |
| Historiskt chattregister | 62 titlar/arbetsrubriker | Bibliografiska referenser, ibland varianter eller fragment | Enbart verifierade importerade original räknas |
| Identiferade delverk i samlingsfiler | Minst 11 textblock i 3 källfiler vid senaste segmenteringsgenomgång | Delavsnitt, ännu inte samtliga verifierade individuella verk | Ingår redan i respektive källfil |

**Viktigt:** Raderna är inte additiva. Samma text kan finnas i Apple Anteckningar, Google Drive, äldre chattar och i samlingsdokumenten. Man måste först jämföra originalfulltexter och versionsrelationer för att fastställa antal verkligt unika verk.

## Apple Anteckningar: konkret lucka

Tio skärmbilder från författaren dokumenterar sökningen `#poesi` i iCloud-Anteckningar. Alla 72 observerade titlar finns nu i [titelmanifestet](apple_notes_screenshots.json) och har kopplats till individuella [verkshem](../wiki/Verkshem.md). Åtta nya bilder gav 60 nya titelposter, 34 nya verkshem och uppdaterad metadata för 27 befintliga verkshem. Sex titelkopplingar är uttryckligen preliminära. Ingen fulltext har inhämtats genom dessa bilder; sökträffar och verkshem får inte likställas med verifierat unika verk.

Tre ytterligare skärmbilder för `#lyrics` gav 22 titelposter, varav 14 nya verkshem och åtta kopplingar till befintliga chattverk. Totalt 94 registrerade anteckningstitlar från 13 bilder. Artistnamn i två anteckningstitlar bevaras som källmetadata; kopplingen Daddy Ferma – Love Algebra är preliminär.

Exempel på titlar som syns i skärmbilden:

- Ingen blöt filt vid bästfronten
- Gemener
- Bygg en bro till vår mentala Ö
- Vårätt
- Nya tider är alltid här
- Natten
- Reder ut oreda…

En filnamnsavstämning mot `originals/` har inte hittat exakta originalfilnamn för dessa sju. **Detta är inte en fulltextsökning**, så det bevisar inte att innehållet saknas inuti en annan fil.

## Varför 117 inte är totalt antal verk

1. Google Drive har hittills inventerats genom utvalda mappar och sökfrågor, inte en fullständig traversering av alla relevanta platser och format.
2. Apple Anteckningar har inte ingått som fulltextkälla.
3. All ChatGPT-historik har inte exporterats och genomsökts som originaldialoger.
4. En del originalfiler är samlingsdokument som innehåller flera texter.
5. Verser, arbetsversioner, sammanskrivna verk och alternativa titlar behöver separat verkgränskontroll.

## Krävd process före ett definitivt verksantal

1. Hämta varje antecknings fulltext direkt från källbäraren (inklusive titel, datum, hela texten, ev. författarens egen `#poesi`-tagg och käll-URI).
2. Inventera samtliga relevanta Drive-mappar med mapplistor och kontrollerbar täckning; inventera även oklassificerade filer.
3. Bearbeta fullständig chatt-export så att användarens originaltext skiljs från assisterade revisioner och citerade tredjeparter.
4. Segmentera individuella verk ur samlingsdokument med explicit källposition och revisionsstatus.
5. Slå ihop identiska fulltexter och bekräftade versioner; osäkerhet ska visas i separata ärenden.
6. Räkna unika verk först efter steg 1–5. Bygg därefter om dashboard och analysdata från detta verksregister.

## Mätetal

Håll följande separata i UI och API:

- **Antal källobjekt**: fysiska filer, anteckningar eller chattmeddelanden.
- **Antal unika källtexter**: textinnehåll från de hittills importerade objekten efter fördefinierad deduplicering.
- **Antal identifierade verk**: självständiga, källbelagda texter efter segmentering.
- **Antal verifierat unika verk**: identifierade verk utan överlapp efter versionsgranskning.
- **Obearbetade källobjekt**: ännu inte hämtade, importerade eller genomgångna poster.
- **Täckning per källsystem**: vilka mappar, konton, tidsperioder och taggar som faktiskt har inventerats.

**Slutsats:** 117 är ett giltigt mått på det aktuella urvalet, men inte en nedre gräns för det slutliga antalet unika verk utan att samlingsfiler, överlapp och källpopulationer först avgränsas.

## Drive: BLÄCK 2024 (2026-12-02)

Fem individuella deltexter till [Pre-Sens] har lästs i Google Drive och har egna verkshem med extern källstatus. Det sammansatta verket samt den offentligt verifierade medverkan dokumenteras separat i [Publika verk och medverkanden](../wiki/Publika-verk.md). Ingen privat manusfulltext har återpublicerats eller räknats som importerad korpus. Den ursprungliga kompositionen omfattar fem deltexter. Hrämndeologi utgick av dramaturgiska skäl efter beslut av regissören och den konstnärliga ledaren och framfördes aldrig inom BLÄCK 2024 (författarens egen uppgift 2026-12-02). Cue-manuset omfattar fyra deltexter.

## Fulltextinhämtning 2026-12-04

Författarens beslut: om en text finns och kan läsas ska den införas i arkivet. 13 textrepresentationer och en patoisversion har säkrats från Drive och filbiblioteket, med [källspårning](fulltext_intake_2026-12-04.json). De fem BLÄCK-texterna ingår i importen. Chattretrieval gav belägg för ytterligare titlar men inte de kompletta ordagranna meddelandena; dessa får inte rekonstrueras. Innehållet i Apple Anteckningar är inte direkt åtkomligt via skärmbilderna. Author Lock kräver författarens exakta PR-godkännande innan förslaget får bli auktoriserat.

## Apple Anteckningar – ZIP 2026-12-04

95 PDF-exporter (172 sidor) har extraherats och avstämts. 94 befintliga verkshem får fulltextkälla eller separat version; Wealth inside är nytillkommen. Fem Notes-versioner har avstämts mot Productive Planet. En tidigare skärmbildstitel saknar export: Kärlekens plasticitet - i en tid av åderl... . [Importöversikt](APPLE-NOTES-INTAKE-2026-12-04.md) · [Källmanifest](fulltext_intake_2026-12-04.json). Inga äldre skyddade källfiler ändrade. Föreslagen import, inte auktoriserad main. Den kanoniska korpusen och analysregistret måste omgenereras och valideras.

## Kompletterande PDF-import 2026-12-04

20 av de 22 kvarvarande titelposterna har matchats mot nya källtexter. Två återstår; se [kompletterande import](PDF-INTAKE-2026-12-04.md). Två tidigare redaktionella transkriptioner kvarstår för separat kontroll. Totalt 132 föreslagna källfiler (inklusive versioner); två identiska nya PDF-textbelägg bevaras som metadata. Föreslagen korpus och verksidor ska omgenereras och valideras före författargodkännande.

## WP01 källkontroll — 2026-12-04

Riktad ny sökning efter återstående chattoriginal genomförd. Any many wanna know how we complete är belagd i tidigare samtal 21 maj 2026 och en redaktionell assistentversion finns, men den kompletta författarskrivna källan kunde inte återvinnas ordagrant. Utter disregard for petulant subtleties kvarstår som identifierande fragment/titel. De två redaktionella transkriptionerna är fortsatt separat märkta. Ingen rekonstruerad text har importerats. Författaren har inte levererat de saknade originalversionerna i de aktuella ZIP-filerna.
