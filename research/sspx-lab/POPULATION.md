# Test population, sampling frame and contamination control

**Target population:** contextual lexical occurrences in Swedish and English literary and ordinary texts; separate Patwa/code-switching and spoken prosody extensions. Not all world languages, not every literary author. The 242 canonical sources are development material; WP02 readings, Codex examples and previous chat are already exposed, never true blind gold. No new corpus text has been ingested.

## Planned panels (targets, not acquisitions)
| Panel | Target units | Composition / function | Split |
|---|---|---|---|
| P0 Own corpus | 242 canonical sources | All for inventory; stratified development sample 30 works, including prior examples and randomly sampled non-favourites | DEV only; work-family groups; internal holdout cannot be called unseen |
| P1 Controlled | 400 minimal pairs / 800 occurrences initially | 40 pairs per D; positive, negative, boundary and perturbation, balanced sv/en when feasible; separate natural prevalence sample | DEV pilot, then fresh independently authored LOCKED_TEST pairs |
| P2 External historical literary | 400 passages from ≥40 authors (20 sv, 20 en, 10 passages/author) | poetry, song/ballad, drama/prose with literal and figurative strata, long/short, era/style; 10 authors per language held out where feasible | DEV/CAL/LOCKED_TEST split by author; no work family overlap |
| P3 External contemporary | 80 texts/passages from ≥20 consenting authors | contemporary poetry/spoken word/lyrics/prose, balance sv/en; no familiar or public LLM-training dependence where feasible | LOCKED_TEST; custodian-held, rights gate |
| P4 Natural nonliterary | 200 documents/passages initially | 100 sv/100 en, news, information, conversation, narrative; probability sample, not handpicked metaphors | author/source group holdout |
| P5 Benchmarks | Exact released test sets or prespecified eligible slices | WiC, SweWiC, WSD, MIPVU, iSarcasmEval, UD; benchmark labels auxiliary only | official splits preserved, overlap audit; no training on test |
| P6 Speech | 200 paired target occurrences from ≥20 speakers initially | real audio, Swedish and English, same transcript/different contour, speaker/dialect held out; separate noisy challenge | rights/consent + aligned annotation; locked speakers |
| P7 Patwa/code-switch | 100 occurrences across ≥10 independent authors/speakers initially | natural Patwa and mixed-language material, community/expert review; Jamaican English separate comparison | rights and language expertise gate; no claims before evidence |

Sizes are planning targets, not statistical power claims; occurrence counts are not independent if within documents, speakers or authors. D-specific external gold requires at least 100 applicable positives and 100 negatives per D as planning floor; power and cluster-adjusted precision calculations before freezing. Use targeted enrichment for rare D and independent probability sample for prevalence. Panels may overlap only in explicitly designated multi-task evaluations, never across dev/test. No global pooling masks failing groups.

## Literary author frame — candidates, not fixed selection
Swedish starting strata from Litteraturbanken/Project Runeberg: Bellman (song/ballad), Anna Maria Lenngren (satire), Gustaf Fröding (lyric/narrative), Edith Södergran (modernist lyric), Karin Boye (lyric), Erik Johan Stagnelius, Esaias Tegnér, Viktor Rydberg, Verner von Heidenstam, Vilhelm Ekelund, Dan Andersson, August Strindberg (drama/prose), Selma Lagerlöf, Hjalmar Söderberg, Victoria Benedictsson, Fredrika Bremer, Pär Lagerkvist (rights check especially), Ola Hansson, Harriet Löwenhjelm, Elsa Beskow (rights check). Candidate roster expanded/replaced by prespecified eligibility, not resemblance to Linus Fast.
English starting frame: William Blake, William Wordsworth, Samuel Taylor Coleridge, John Keats, Percy Bysshe Shelley, Lord Byron, Emily Dickinson, Walt Whitman, Christina Rossetti, Elizabeth Barrett Browning, Robert Browning, Gerard Manley Hopkins, Thomas Hardy, Oscar Wilde, William Shakespeare, John Donne, Edgar Allan Poe, Charlotte Brontë, Jane Austen, Mary Shelley. Each is a candidate; use genre quotas and verified edition list before drawing. Historical bias explicitly retained; contemporary independent panel addresses it. No assumption of exact stylistic equivalence or rights clearance.

Verified discovery anchors (not a sampled corpus): Fröding *Stänk och flikar* (1896), Litteraturbanken entry [En morgondröm](https://litteraturbanken.se/skolan/poesi-forfattare-gustaf-froding-en-morgondrom/); [Bellman/Fredmans epistlar](https://litteraturbanken.se/skolan/poesi-forfattare-carl-michael-bellman/); [Boye overview](https://litteraturbanken.se/skolan/poesi-forfattare-karin-boye-om/); Gutenberg [poetry category](https://www.gutenberg.org/ebooks/bookshelf/637) includes Dickinson, Blake and Whitman. Do not select only famous metaphors or convenient excerpts. Full work lists and rights status remain required.

## Selection procedure
1. Freeze inclusion criteria: language/variety, author identity/group, original vs translation, genre, edition, rights, complete context, modality. Enumerate eligible works from licensed catalogues. Exclude duplicates and translations where parallel text leaks; log reasons. Record availability and sampling frame coverage.
2. Stratify by author/language/genre/era (where established), select authors then works using recorded seeded random selection; cap per author; sample complete short poems or coherent 80–250-word prose context windows, record length; preserve original stanzas. Include literal controls and ambiguous cases. Do not infer publication date as composition date.
3. Independently sample target occurrences (random plus enriched challenge pool; label pools). Keep all versions/near-duplicates, controlled pair and same document/speaker together. External final author holdout and disjoint lemma challenge subset; separate ordinary in-domain and OOD tests.
4. Custodian freezes manifest hashes, hides final texts/labels from builders, keeps contemporary data private, exposes only scores/error categories after one preregistered run. Any post-test tuning requires fresh holdout. Public benchmark training contamination cannot be ruled out; report it and compare with new consented cases.
5. Freeze prevalence weights, sampling seed, source and split revisions; audit duplicates using normalized hashes and near-duplicate screening across sources; no prompt or external model may receive restricted text without permission.
6. Source licence and rights checked item-by-item (including Swedish territorial terms); no ingest on unclear rights. HCC non-extraction for sacred/indigenous expressions. Store only manifest/links or permissible derived data in repo.

## Candidate sources
- S01 — Texts-n-Lyrics frozen WP02 (https://github.com/Hybrismannen/Texts-n-Lyrics/tree/6da64b6b7ad3d3a7a426eb5dd20367408e9eb85a): Internal development; not blind, author corpus permission and original lock. SOURCE_IDENTIFIED.
- S02 — Språkbanken Text, Swedish Literature Bank: Free Works (https://www.sprakbanken.se/en/resources/lb-open): Swedish literature sampling frame; verify individual edition/rights. CANDIDATE.
- S03 — Project Gutenberg, Poetry (https://www.gutenberg.org/ebooks/bookshelf/637): English poetry sampling frame; check edition, territory and terms; US copyright not Swedish clearance. CANDIDATE.
- S04 — SUC 3.0 (https://spraakbanken.gu.se/resurser/suc3): Swedish nonliterary controls; full ordered SUC requires signed licence, shuffled SUCX not suitable for discourse. ACCESS_GATE.
- S05 — Universal Dependencies Swedish Talbanken (https://github.com/UniversalDependencies/UD_Swedish-Talbanken): Morphosyntax control, CC BY-SA 4.0 indicated; not semantic gold. CANDIDATE.
- S06 — VU Amsterdam Metaphor Corpus (https://metaphorlab.org/metaphor-corpus/): D8 MIPVU annotation; https://www.vismet.org/metcor/license.html notes CC BY-SA 3.0 online with exceptions. CANDIDATE.
- S07 — Raganato et al. (2017), WSD unified framework (https://aclanthology.org/E17-1010/): English sense benchmark, dataset-specific access and licences. CANDIDATE.
- S08 — WiC (https://aclanthology.org/N19-1128/): English same/different sense task; not SSPx gold. CANDIDATE.
- S09 — SweWiC 2.0 (https://spraakbanken.gu.se/resurser/swewic): Swedish 1000 sentence pairs, independent sense challenge; confirm version/licence. CANDIDATE.
- S10 — SweDia 2000 (https://researchdata.se/en/catalogue/dataset/ext0020-1): Swedish dialect speech/stress/accent resource; access and aligned sense contrast to verify. ACCESS_GATE.
- S11 — Boston University Radio Speech Corpus (https://catalog.ldc.upenn.edu/LDC96S36): English audio/annotation, LDC licence gate; semantic contrast not guaranteed. ACCESS_GATE.
- S12 — Abu Farha et al. (2022), iSarcasmEval (https://aclanthology.org/2022.semeval-1.111/): Intended sarcasm benchmark, subset of D10; verify data rights/access. CANDIDATE.
- S13 — ICE-Jamaica (https://www.ice-corpora.uzh.ch/en/joinice/Teams/icejam.html): Jamaican English comparison, NOT proxy for Patwa; verify access and dialect classification. ACCESS_GATE.
- S14 — New consented texts and audio: Independent contemporary lyrics, poetry, Patwa and audio; permission and recruitment not yet obtained. BLOCKED.
See [source registry](registry/sources.json) and [manifest template](templates/corpus-manifest.json). No data acquisition or recruitment has occurred.
