> Historical report. See [the final QA audit](../QA-Report.md) for the broader measured results and unresolved bilingual medical limitations.

# LabMind 2.1: answer language, source precision and administration UI

Implemented on the second computer only, under D:\LabMind. Existing application/database architecture, branding, localhost:5103, accounts, documents and original model weights are retained.

## Reported problems and verified causes

1. Arabic questions returned English because version 2.0 deliberately displayed original-language excerpts. That design did not fulfill the requested answer-language behavior.
2. Roles, settings, monitoring and retrieval tools exposed raw data structures rather than a finished interface.
3. An older Overview request could complete after navigating to another administration page and append its cards there. This reproduced the mixed-page behavior shown in the screenshots.
4. The generic Arabic words هو/هي were treated as follow-up pronouns even inside a new definition question such as ما هو…, allowing the previous topic to contaminate a new question.

The supplied CBC content was checked against the [MedlinePlus CBC source](https://medlineplus.gov/lab-tests/complete-blood-count-cbc/). Its listed measurements and general uses are supported; the language, length/repetition and presentation were the problems in that example.

## Implemented behavior

- Source answers now follow the question language or explicit language selector. English questions stay English; Arabic questions return Arabic. Original source passages remain unchanged in expandable source cards.
- CBC-style measurement lists are extracted from the retrieved source's structure and localized using medical terminology labels. The answer does not duplicate another full paragraph from the same document.
- Other source answers use focused, relevant sentences. Definitions prefer a direct predicate about the requested concept rather than a related test definition. Function questions favor direct subject/function statements. Genuine follow-ups retain context while new Arabic definitions do not inherit the previous subject.
- Local Marian OPUS-MT en→ar and ar→en ONNX models provide cross-language translation. Existing Qwen3-1.7B and E5 models were not replaced. No runtime cloud or paid AI API is used.
- A bilingual glossary protects medical names. Sentences are translated separately; copied numbers, negation and supported units are checked. If a translation is incomplete or fails these checks, the system returns a localized clarification and keeps access to the original evidence instead of asserting an unchecked answer.
- Translation caches are user/document/content/model-version scoped. Shared corpus caching is restricted to SQL-authorized shared-KB requests; private corpora stay user-scoped. Startup warms models and the shared corpus without creating fake conversations/statistics.
- Administration now uses permission cards, grouped settings forms with descriptions and 0–100% weights, monitoring cards and source-score tables. Actual API/SQL values are used. Raw JSON is no longer the normal user interface.
- Navigation cancels obsolete requests, replaces the page container and prevents detached charts/results from appearing on the next page.
- Browser history/conversation-refresh naming no longer collides with the native History API. Localized passages keep appropriate paragraph direction and source-based answer labels.

## Actual tests

| Language / evidence test | Result | Client seconds |
|---|---|---:|
| Arabic CBC auto | Pass | 0.594 |
| Arabic CBC different wording | Pass | 0.551 |
| English CBC | Pass | 0.671 |
| Arabic hemoglobin oxygen | Pass | 0.665 |
| Arabic HbA1c average | Pass | 0.614 |
| Arabic platelets role | Pass | 2.484 |
| English hemoglobin | Pass | 0.593 |
| English file Arabic answer | Pass | 2.642 |
| Arabic file English answer | Pass | 4.911 |
| Native Arabic file | Pass | 0.124 |
| Numbers and negation in translation | Pass | 0.960 |
| Other owner scope denied | Pass | 0.093 |
| Unsupported entity Arabic fallback | Pass | 2.031 |

These 13 checks cover the reported CBC case, alternate Arabic wording, English answers, oxygen transport, HbA1c's average period, platelet function, both file-language directions, native Arabic files, numbers/negation, private ownership and an unsupported-entity fallback. Assertions check relevant facts/language/source linkage; they do not establish universal medical accuracy.

Conversation checks also passed: CBC → independent hemoglobin definition → hemoglobin follow-up → independent red-cell function. The final red-cell response explicitly states that red cells carry oxygen, rather than returning the CBC measurement list or an unrelated test definition.

All **18 browser checks passed**, with **zero JavaScript exceptions**. They include desktop/mobile overflow, sign-in, Arabic answer/citations, real charts, users/settings/knowledge/monitoring pages, two role cards without raw JSON, 50/50 weight presentation and rapid Overview→Roles navigation with an artificial 250ms network delay. There were no leftover Overview cards on Roles.

Release publish completed without reported warnings/errors. Existing Identity, authorization, database and hybrid retrieval features remain in place; this update reuses their existing tables and policies rather than rebuilding them.

## Measured speed and remaining limits

The final language batch ranged approximately **0.09–4.91 seconds after warm-up**, including translation cache misses on newly uploaded files. Some public passages were already cached from earlier tests; private QA users/files were newly created. A prior uncached platelet translation took about six seconds, and an early cold-corpus run exceeded ten seconds before shared-corpus warm-up. A five-second result is not guaranteed under every workload.

Earlier translation experiments produced a wrong rare medical term or were rejected by terminology/number checks. Those pilot results were not counted as correct; glossary protection, focused sentences and guards were added before the final passing run. Source-based machine translation may still have awkward style or semantic limitations. Original evidence remains available, and this educational system is not clinically validated. Optional free-form Qwen drafts still require source verification.

All **209 active KB documents are Ready**, and the vector store has **2,294 vectors** after QA upload cleanup. The two pre-existing private uploads remain. Test accounts were suspended, new QA documents removed from active indexing, and historical records preserved. No schema migration or unrelated database change was needed for this update.

## Models, licensing, privacy and delivery

The translation originals are [Helsinki-NLP opus-mt-en-ar](https://huggingface.co/Helsinki-NLP/opus-mt-en-ar) and [opus-mt-ar-en](https://huggingface.co/Helsinki-NLP/opus-mt-ar-en), with Apache-2.0 metadata; quantized ONNX conversions are from Xenova. Revisions, file sizes and actual/upstream weight hashes are in translation-provenance.json. Weights and the private translation cache remain on D and are excluded from Git. SentencePiece 0.2.1 was installed into the existing portable Python on D.

No project files were created in the local laboratory workspace. No existing source document, account password, branding or port was replaced. Credentials, private documents, models, SQL files, caches, logs and backups remain excluded from the repository. A focused tracked-file secret scan is performed before the final commit/push.

Use http://localhost:5103 on the second computer. Refresh with Ctrl+F5 and start a new conversation: historical English replies are deliberately preserved, so refreshing an old answer does not translate that stored record retroactively.

Screenshots: [Arabic CBC](docs/upgrade-screenshots/chat.png), [roles](docs/upgrade-screenshots/roles.png), [settings](docs/upgrade-screenshots/settings.png). See LANGUAGE-UI-MEASUREMENTS.json for sanitized results and the earlier PERFORMANCE-UPGRADE-REPORT.md for the previous baseline, Identity implementation and retrieval benchmarks.
