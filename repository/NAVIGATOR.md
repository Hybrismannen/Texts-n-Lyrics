# Texts-n-Lyrics · Repository Navigator

> **GitHub-native läs- och arbetsyta.** Detta är inte en webbplats. Alla ingångar nedan öppnar Markdown, kataloger eller data direkt i repositoryt. Originaltext, AI-analys, källbelägg och publiceringsstatus hålls åtskilda. [Tillbaka till startsidan](../README.md).

## Börja här

| Jag vill … | Öppna | Vad jag får |
| --- | --- | --- |
| Läsa en särskild text | [Verkshem A–Ö](../wiki/Verkshem.md) | Textens centrala hem; metadata, status, tolkning och taggar |
| Söka efter titel eller ord | [Texts-Index](../wiki/Texts-Index.md) · [GitHub-sökning](https://github.com/Hybrismannen/Texts-n-Lyrics/search) | Titelindex eller sökning i repot |
| Bedriva litterär forskning | [Research Hub](../research/README.md) | 32 studier, metod, hypoteser och roadmap |
| Undersöka mitt författarskap | [WP02](../reports/WP02/README.md) | Tio tematiska analysrapporter och deras begränsningar |
| Utforska artister och former | [Artistidentiteter](../wiki/Deep-Artists.md) · [Genrer](../wiki/Deep-Genres.md) | Avgränsade kredit- och genreperspektiv |
| Undersöka språk och motiv | [Semantik](../wiki/Semantik.md) · [Teman](../wiki/Teman-och-motiv.md) | Korpusbaserade mönster, inte kvalitetsdomar |
| Följa publiceringsmöjligheter | [Publiceringsbibliotek](../publication-library/README.md) | Kandidater, underlag och arbetsstatus, inte godkända utskick |
| Kontrollera vad som är säkert | [Käll- och analysstatus](../wiki/Quality-Overview.md) · [Källluckor](../catalog/COVERAGE_GAPS.md) | Täckning, osäkerhet och kontrollpunkter |
| Arbeta med utvecklingsprojekt | [Produktionsmappar](../production/) | Separat kreativt utvecklingsarbete utan ändring av källoriginal |

## Hur textarkivet hänger ihop

```text
KÄLLA (originals/) ──→ LÄSKOPIA (readable/)
       │                       │
       └──→ KATALOG (catalog/) ├──→ VERKSHEM (wiki/hem/)
                               └──→ ANALYS (wiki/verk/ + analytics/)
                                        │
                                        └──→ WP02 / kvalitetsöversikt
```

- **Original** är den bevarade källan. Inget UI- eller statistikarbete får ändra originaltexten.
- **Verkshem** är en katalog- och läsingång, inte en garanti att varje post är ett unikt publicerat verk.
- **Analys** är källankrad men kan vara AI-genererad och sakna författargodkännande.
- **Publicering** är en separat process. `/approved` i en PR är inte publiceringstillstånd.

## Repositorydashboard · vad du ser

| Mått | Verifierat i källrevision 2026-12-04 | Tolkning |
| --- | ---: | --- |
| Kanoniska källtexter | 242 | Deduplicerade textkällor, inte slutligt antal verk |
| Verkshem | 258 | Inkluderar deltexter och särskilda statusposter |
| Ordförekomster | 70 884 | Källkorpusen med eventuella upprepade refränger |
| Distinkta ordformer | 12 478 | Ordformer, inte lemmatiserade ord |
| Saknade fulltexter | 2 | Titlar med källbelägg, ännu utan fulltext |
| Författargodkända AI-analyser | 0 | Godkännande får aldrig härledas ur att texten finns i repot |

**Datakälla:** [repositorystatus](../analytics/repository_status.json) · [WP02-status](../analytics/wp02_summary.json) · [full metod](../wiki/Korpus-och-metod.md). Måtten är en daterad revision; använd maskinregistren för den senaste versionen.

## Navigation och interaktion direkt i GitHub

1. Använd **README** som övergripande start och den här navigationssidan som handbok.
2. Öppna **Verkshem** för en litterär text och följ titelns Markdown-länk till dess egen post.
3. Använd **GitHubs inbyggda sökning** när du behöver hitta en fras eller fil. Sökningens index och åtkomst beror på GitHubs funktioner.
4. Använd webbläsarens **Sök på sidan** (`Ctrl+F` / `⌘F`) inom långa Markdown-index.
5. Gå från verkshem till analyssida eller källfil när respektive länk är tillgänglig. Backa till index med webbläsarens tillbaka-knapp.
6. För arbetsbeslut, följ [Review Queue](../wiki/Review-Queue.md), [Author Lock](../AUTHOR-LOCK.md) och [driftspecifikationen](../REPO_OPERATIONS.md).

## Gränser och läsregler

- [Fulltext och rättigheter](../COPYRIGHT.md) · [Author Lock](../AUTHOR-LOCK.md) · [Attribution Review](../wiki/Attribution-Review.md).
- Publicerad medverkan, manus, originalkälla, AI-tolkning och redaktionellt förslag ska aldrig likställas.
- `docs/` innehåller ett separat HTML-gränssnitt som **inte visas interaktivt inne i GitHubs Markdown-vy**. Det är inte den primära navigationsytan för detta uppdrag.
- En separat GitHub Pages-sajt eller native Wiki behövs **inte** för denna repositoryupplevelse. Ingen ny publicering initieras av denna navigationsförändring.

---

[Start](../README.md) · [Alla verkshem](../wiki/Verkshem.md) · [Fördjupad analys](../reports/WP02/README.md) · [Kvalitet](../wiki/Quality-Overview.md)
