# Evidence

Claim-level evidence and verification records for all 256 works in the review. The workbook and the CSV files contain the same data; the CSV files are convenient for scripted analysis.

| File | Rows | Contents |
|---|---:|---|
| [`Evidence_Workbook.xlsx`](Evidence_Workbook.xlsx) | — | All tables below in one workbook, with an *About* sheet |
| [`evidence.csv`](evidence.csv) | 256 | Review topic informed by each work, pages or sections consulted, extracted passage or note, interpretation, and limitations |
| [`extraction.csv`](extraction.csv) | 256 | Structured extraction: research objective, methodology, model architecture, training data, main findings, numerical results, strengths, limitations, scientific relevance, and pages |
| [`version_audit.csv`](version_audit.csv) | 256 | Edition decision for each work, with original and cited DOI, venue, and year |
| [`arxiv_verification.csv`](arxiv_verification.csv) | 110 | arXiv journal-reference and author-comment checks for works first located as preprints |
| [`scholar_screening.csv`](scholar_screening.csv) | 107 | Google Scholar title screening for published editions |
| [`crossref_checks.csv`](crossref_checks.csv) | 103 | Crossref title and author comparisons supporting retained-preprint decisions |

All tables share the `Reference ID` key used in [`../bibliography`](../bibliography), and the `Citation` column matches the author–date labels of the reference list.

## Edition outcomes

| Decision | Works |
|---|---:|
| Original publication (cited as reviewed) | 31 |
| Published version (replaces an earlier preprint) | 123 |
| Preprint retained (no published edition confirmed) | 102 |
| **Total** | **256** |

## Notes on use

- Passages in `evidence.csv` are short excerpts or paraphrases recorded to locate each claim in its source; consult the original work for full context.
- Page numbers refer to the copy reviewed. When a published edition replaced a preprint, section and figure references are the most reliable locators.
- No full-text copies of the cited works are distributed in this repository.
