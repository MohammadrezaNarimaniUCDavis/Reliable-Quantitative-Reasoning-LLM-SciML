# Bibliography

The complete reference library of the review: 256 works on language models, scientific machine learning, forecasting, neural operators, scientific agents, and embodied control.

| File | Format | Use |
|---|---|---|
| [`LITERATURE_MAP.md`](LITERATURE_MAP.md) | Markdown | Browse the works by theme with direct links |
| [`references.bib`](references.bib) | BibTeX | Import into LaTeX, Overleaf, JabRef, or Zotero |
| [`references.csl.json`](references.csl.json) | CSL-JSON | Import into Zotero, Mendeley, Pandoc, or any CSL processor |
| [`bibliography.csv`](bibliography.csv) | CSV | Filter and analyze in Python, R, or a spreadsheet |

## Columns of `bibliography.csv`

| Column | Description |
|---|---|
| `citation` | Author–date citation label (for example, *Gao et al., 2023*) |
| `reference_id` | Stable key shared with the BibTeX, CSL-JSON, and evidence files |
| `title`, `authors`, `year`, `venue` | Bibliographic description of the cited edition |
| `publication_status` | `Original publication`, `Published version` (a confirmed published edition replaces an earlier preprint), or `Preprint retained` |
| `doi`, `url` | Persistent identifier and landing page |
| `theme` | One of thirteen themes used in the literature map |
| `topic` | Finer topic label assigned during screening |
| `reference` | Full formatted reference (Frontiers author–date style) |

## Edition policy

Every work located as a preprint was checked against arXiv journal references, Crossref, and Google Scholar. When a published edition was confirmed by title and author comparison, the published edition is cited; otherwise the preprint is cited and labeled as such. The full audit trail is in [`../evidence`](../evidence).

Author names, venues, volumes, issues, and pages were normalized against Crossref records where a registered DOI exists, and against arXiv, OpenReview, or proceedings pages otherwise. Organization authors (for example, *OpenAI*, *DeepSeek-AI*, *Gemini Team*) are preserved as published.
