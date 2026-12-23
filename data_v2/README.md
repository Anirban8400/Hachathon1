# NimbusDesk dataset v2

Synthetic test data for the Enterprise Documentation Q&A Assistant. NimbusDesk is an invented product. The documents, questions and labels were written with AI assistance.

**Index only `raw/`.** The other folders contain the answers.

| Path | Contents |
|---|---|
| `raw/` | 17 documents: 6 PDF (3 to 4 pages each), 4 HTML, 4 Markdown, 3 TXT |
| `source/` | The same text in Markdown. Edit here, then rebuild. |
| `eval/questions.jsonl` | 98 labelled questions for the evaluation code |
| `eval/questions.csv` | The same questions, easier to read |
| `eval/conflicts.json` | 14 conflicts and 9 look-alikes that are not conflicts |
| `eval/documents.csv` | Correct title, version, date and environment of each document |

## Rebuild and check

```powershell
pip install pymupdf reportlab markdown-it-py beautifulsoup4
python build_documents.py
python build_labels.py
python validate.py
```

`build_labels.py` looks up the section and page of every quote. `validate.py` then checks all labels against the finished files in `raw/`.

## Question types

| Type | `expected_status` | What it tests |
|---|---|---|
| `direct` | `answered` | Finding a fact |
| `paraphrased` | `answered` | Different words from the document |
| `multi_passage` | `answered` | Combining passages |
| `scoped` | `answered` | The question names the version, date or environment |
| `look_alike` | `answered` | Similar values that must not be reported as a conflict |
| `conflict` | `conflict` | Showing every value with its source |
| `ambiguous` | `needs_clarification` | Asking for the missing detail |
| `unanswerable` | `not_found` | Saying that the documents have no answer |

## Conflicts

| ID | Topic | Type |
|---|---|---|
| C01 | Failed sign-ins before lockout | Version |
| C02 | Refund window | Date |
| C03 | API rate limit | Environment |
| C04 | Idle session timeout | Direct contradiction, same version |
| C05 | Upload size | Version, three documents |
| C06 | Audit log retention | Three different values |
| C07 | MFA for Members | Yes or no |
| C08 | Reset link validity | One source has no date |
| C09 | API key lifetime | Version |
| C10 | Where to create an API key | Different procedure |
| C11 | Attachments per ticket | Within one document, table against text |
| C12 | Webhook attempts | Version |
| C13 | Invoice access for Admins | Yes or no |
| C14 | Calendar sync interval | Version |

An answer may say which source is newer, but it must still show every value.

## Labelling rules

- `relevance`: 2 means the passage contains all or part of the answer, 1 means background.
- `quote`: a chunk is correct when it contains the quote. First collapse whitespace and remove `**` and backticks.
- `page`: PDF page number, starting at 1. Other formats have no page.
- `key_facts`: what an answer must contain. Accept other wording with the same meaning.
- `split`: tune on `dev`, report final results on `test`. Questions about the same fact share a `group`, and a group is never in both splits.
- Missing metadata is `unknown`, not guessed.

## Limitations

- The documents and questions have the same author, so scores may be higher than on real data.
- The collection has about 11,000 words, far less than a real company.
- Some test categories are small. Report counts, not only percentages.
- The PDFs contain selectable text. Scans, images and multi-column pages are not covered.
- All documents are in English.
