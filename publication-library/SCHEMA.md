# Datamodell v1.0

En rad per stabil publikation (inte per tillfällig call). ID är normaliserat namn; behåll ID vid namnbyte och lagra alias vid framtida migration. JSON är strukturerad spegling av CSV; null betyder okänt, aldrig nej eller 0.

| Fält | Betydelse |
|---|---|
| id/name/region | Stabil identifierare, namn, preliminär geografisk klass |
| genres | Normaliserade formtaggar: poetry, fiction, flash, essay, creative_nonfiction, criticism, journalism, opinion, hybrid, satire, speculative_fiction, translation, drama, performance, children |
| editorial_focus | Kort parafras, inte ordagrann redaktionell policy |
| source_ids | En eller flera länkar till sources.csv |
| guidelines_url | Primär länk när identifierad |
| evidence_level | discovered = kandidat; primary_profile = officiell profil/regelkälla identifierad och utvalda uppgifter lästa; ingen fullständig kontroll |
| evidence_date | Datum för denna sammanställning, inte utgivningsdatum |
| language | Accepterade språk, null = ej verifierat |
| submission_route/status/window | Kanal, status och period. Status unknown tills levande call verifierats |
| fee/payment | Villkor per tillfälle måste kontrolleras; null = okänt |
| rights/prior_publication/ai_policy | Avtals- och manusbehörighetsvillkor, ej juridisk rådgivning |
| eligibility/limits/notes | Begränsningar och avvikelser |

## Framtida call-register
Separat calls.csv med call_id, publication_id, genre, theme, opens_at, closes_at, timezone, status, fee_amount, fee_currency, payment_type, payment_amount, payment_currency, eligibility, max_words/lines/poems, rights, simultaneous_submissions, prior_publication, ai_policy, source_url, checked_at, expires_at. Flera calls per publikation; inga uppdiktade rader eller deadlines. Vid konflikt gäller senaste tillämpliga primärkälla.

## HARP
Källa och datum ska kunna spåras per uppgift. För v1.0 är källbindningen postnivå; inför starka rekommendationer krävs fältnivå och exakta sektioner. Tredjepartslistor stödjer upptäckt, inte slutlig behörighet. Tidigare publicering och AI-villkor är hårda grindar, inte poäng.
