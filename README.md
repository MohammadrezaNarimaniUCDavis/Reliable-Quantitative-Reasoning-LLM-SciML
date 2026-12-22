<div align="center">

# Reliable Quantitative Reasoning with Large Language Models and Scientific Machine Learning

### A verified literature map, evidence base, and verification framework for hybrid AI workflows in science

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25539534.svg)](https://doi.org/10.5281/zenodo.25539534)
[![Data license: CC BY 4.0](https://img.shields.io/badge/data%20license-CC%20BY%204.0-1f6feb.svg)](LICENSE-DATA.md)
[![Code license: MIT](https://img.shields.io/badge/code%20license-MIT-2ea44f.svg)](LICENSE)
![Works reviewed](https://img.shields.io/badge/works%20reviewed-256-orange.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-3776ab.svg)

</div>

---

Scientists increasingly pair **large language models (LLMs)** with **interpreters, numerical solvers, statistical and learned forecasters, neural operators, world models, and robotic controllers** to answer quantitative questions. Such systems can fail in three distinct places:

| Error | Where it arises | Example |
|---|---|---|
| **Specification** | A linguistic request is formalized incorrectly | The wrong unit, horizon, boundary condition, or reference population |
| **Execution** | The engine computes incorrectly | A surrogate evaluated outside its training distribution |
| **Verification** | Checks are missing, weak, or not independent | A score that improves without capturing the scientific claim |

This repository is the open companion resource of the review *Reliable Quantitative Reasoning with Large Language Models and Scientific Machine Learning* by **Mohammadreza Narimani** and **Parastoo Farajpoor** (University of California, Davis). It provides everything needed to reuse, extend, and audit the evidence behind the review:

- 📚 **A curated bibliography of 256 works** in BibTeX, CSL-JSON, and CSV, organized into a browsable [literature map](bibliography/LITERATURE_MAP.md) of thirteen themes.
- 🔎 **A claim-level evidence base**: what each work contributes, where in the source, and with which limitations.
- ✅ **A publication-version audit** that resolves 123 preprints to their published editions.
- 🧩 **A verification framework**: a typed task-record JSON Schema, a validator, worked examples, and a reporting checklist.
- 📈 **Dated Google Trends and OpenAlex data** with request records, hashes, and analysis code that reproduces every processed table.
- 🖼️ **All eight figures** in high resolution, with code that regenerates the data figures.

---

## Contents

- [At a glance](#at-a-glance)
- [Repository structure](#repository-structure)
- [Literature map](#literature-map)
- [Verification framework](#verification-framework)
- [Evidence base](#evidence-base)
- [Search-interest and bibliometric data](#search-interest-and-bibliometric-data)
- [Figures](#figures)
- [Quick start](#quick-start)
- [How to cite](#how-to-cite)
- [License](#license)
- [Authors and contact](#authors-and-contact)

## At a glance

| | |
|---|---|
| Works synthesized | **256** (2016–2027 editions) |
| Themes in the literature map | **13** |
| Original publications cited as reviewed | **31** |
| Preprints replaced by confirmed published editions | **123** |
| Preprints retained after arXiv, Crossref, and Scholar checks | **102** |
| Evidence records | **256** claim-level entries and **256** structured extractions |
| Google Trends raw exports | **36** files (31 weekly timelines, 1 regional comparison, 4 related-query tables), worldwide and United States, retrieved December 2, 2026 |
| OpenAlex phrase queries | **13** annual-count series plus discovery queries, with request records |
| Figures | **8** (3 data figures reproducible from this repository, 5 conceptual schematics) |

## Repository structure

```
Reliable-Quantitative-Reasoning-LLM-SciML/
├── bibliography/          256 references: BibTeX, CSL-JSON, CSV, and the thematic literature map
├── evidence/              Evidence workbook and CSV tables: evidence, extraction, version audit, verification records
├── framework/             Task-record JSON Schema, validator, worked examples, reporting checklist
├── data/
│   ├── 03_Google_Trends/  Raw exports, processed tables, analysis code
│   ├── 04_Bibliometrics/  OpenAlex responses and request records, processed tables, collection code
│   └── review/            Version audit and citation reconciliation used by the figures
├── figures/               Figures 1–8 (PNG, 180 mm at 379–488 dpi)
├── scripts/               plot_figures.py regenerates Figures 1–3
├── CITATION.cff           Citation metadata
├── LICENSE                MIT (code)
└── LICENSE-DATA.md        CC BY 4.0 (data, documentation, figures)
```

Each folder has its own README with column definitions and usage notes.

## Literature map

The review spans communities that rarely cite one another. The [literature map](bibliography/LITERATURE_MAP.md) places them side by side:

| Theme | Works |
|---|---:|
| Physics-informed learning and neural operators | 34 |
| Time-series forecasting and foundation models | 32 |
| Mathematical and numerical reasoning | 28 |
| Tool use, code execution, and scientific agents | 25 |
| World models, robotics, and embodied control | 24 |
| Evaluation design and benchmarking | 21 |
| Model scale, adaptation, and alignment | 17 |
| Reviews, surveys, and terminology | 16 |
| Search, self-verification, and test-time reasoning | 16 |
| Retrieval, long context, and multimodal evidence | 16 |
| Predictive uncertainty and calibration | 13 |
| Scientific discovery and autonomous laboratories | 11 |
| Earth system and geospatial foundation models | 3 |

Import the full library into your reference manager from [`bibliography/references.bib`](bibliography/references.bib) or [`bibliography/references.csl.json`](bibliography/references.csl.json).

## Verification framework

The framework treats a hybrid system as a pipeline with explicit interfaces and asks two questions of every quantitative operation: **which component performs the computation**, and **which guarantee can be checked for its output**.

<p align="center">
  <img src="figures/Figure_6.png" width="85%" alt="Routing a quantitative task to an engine with matching acceptance checks">
</p>

A **typed task record** ([schema](framework/task_specification.schema.json)) follows one operation from the original request to a release decision:

```json
{
  "task_id": "forecast-electricity-price-001",
  "request": {"text": "What will the day-ahead electricity price be tomorrow afternoon, and how confident should we be?"},
  "specification": {
    "operation": "forecast",
    "target": {"quantity": "hourly day-ahead clearing price", "unit": "EUR/MWh"},
    "inputs": [{"name": "price_history", "source": "market operator hourly archive"}],
    "conditions": {"horizon": "next day, hours 12-18", "data_cutoff": "2026-11-30"}
  },
  "engine": {"class": "learned_forecaster", "name": "pretrained time-series foundation model"},
  "acceptance_checks": [
    {"name": "rolling-origin backtest", "kind": "backtest", "independent": true, "outcome": "pass"},
    {"name": "empirical coverage of 90% interval", "kind": "coverage", "independent": true, "outcome": "pass"}
  ],
  "release": {"decision": "release", "rationale": "All checks passed and the forecast improves on matched baselines."}
}
```

The [validator](framework/validate_task.py) enforces the schema and rules that a schema cannot express: at least one independent check, no release with failed checks, unit agreement, and calibration evidence whenever uncertainty is reported. The [reporting checklist](framework/reporting_checklist.md) translates the framework into items for papers, benchmarks, and deployment reviews.

## Evidence base

The [evidence folder](evidence) documents how each of the 256 works informs the review:

- **`evidence.csv`**: the review topic, pages or sections consulted, extracted passage, interpretation, and limitations.
- **`extraction.csv`**: research objective, methodology, architecture, training data, main findings, numerical results, strengths, limitations, and scientific relevance.
- **`version_audit.csv`**: the edition reviewed versus the edition cited, with DOIs.
- **`arxiv_verification.csv`, `scholar_screening.csv`, `crossref_checks.csv`**: the audit trail behind every retained-preprint decision.

Everything is also provided as a single Excel workbook, [`Evidence_Workbook.xlsx`](evidence/Evidence_Workbook.xlsx).

## Search-interest and bibliometric data

The [data folder](data) contains the dated evidence used to choose terminology and scope:

- **Google Trends** (retrieved December 2, 2026): weekly interest from November 2022 to December 2026 for language-model, scientific-AI, quantitative-model, Physical AI, world-model, robotics, agent, evaluation, and inference terms, worldwide and in the United States, together with a regional comparison and related-query tables. Censored `<1` values are preserved and summarized at a midpoint of 0.5. Manifests record the SHA-256 hash and source URL of every export.
- **OpenAlex** (retrieved December 2, 2026): annual counts of title-and-abstract phrase matches, 2019–2026, with the exact filters and parameters of every request.

The analysis scripts regenerate the processed tables byte-for-byte from the raw exports.

## Figures

| | |
|:---:|:---:|
| <img src="figures/Figure_1.png" width="100%"><br>**Figure 1.** Worldwide search interest by quarter | <img src="figures/Figure_2.png" width="100%"><br>**Figure 2.** OpenAlex records by search phrase |
| <img src="figures/Figure_3.png" width="100%"><br>**Figure 3.** Publication status of the 256 cited works | <img src="figures/Figure_4.png" width="100%"><br>**Figure 4.** Milestones in language modeling, scientific computing, and tool use |
| <img src="figures/Figure_5.png" width="100%"><br>**Figure 5.** Shared components, different verification | <img src="figures/Figure_6.png" width="100%"><br>**Figure 6.** Routing a quantitative task |
| <img src="figures/Figure_7.png" width="100%"><br>**Figure 7.** Experimental design and the coverage–risk trade-off | <img src="figures/Figure_8.png" width="100%"><br>**Figure 8.** Closed-loop robotic control with constraint checks |

Figures 4–8 are conceptual schematics illustrated with generative AI assistance and reviewed by the authors; their curves and example values are illustrative. See [`figures/README.md`](figures/README.md).

## Quick start

```bash
git clone https://github.com/MohammadrezaNarimaniUCDavis/Reliable-Quantitative-Reasoning-LLM-SciML.git
cd Reliable-Quantitative-Reasoning-LLM-SciML
pip install -r requirements.txt

python framework/validate_task.py                               # validate the example task records
python scripts/plot_figures.py                                  # regenerate Figures 1-3 into figures/generated/
python data/03_Google_Trends/Analysis_Code/analyze_trends.py    # rebuild the Google Trends tables
```

Load the bibliography and evidence in Python:

```python
import pandas as pd

refs = pd.read_csv("bibliography/bibliography.csv")
evidence = pd.read_csv("evidence/extraction.csv")

table = refs.merge(evidence, left_on="reference_id", right_on="Reference ID")
print(table.groupby("theme").size().sort_values(ascending=False))
```

## How to cite

If you use the bibliography, evidence tables, data, figures, or framework, please cite this resource:

> Narimani, M., and Farajpoor, P. (2026). *Reliable Quantitative Reasoning with Large Language Models and Scientific Machine Learning: Literature Map, Evidence Workbook, Verification Framework, and Bibliometric Data* (Version 1.0.1) [Data set and software]. Zenodo. https://doi.org/10.5281/zenodo.25539534

```bibtex
@misc{narimani2026reliable_resource,
  author    = {Narimani, Mohammadreza and Farajpoor, Parastoo},
  title     = {Reliable Quantitative Reasoning with Large Language Models and Scientific Machine Learning:
               Literature Map, Evidence Workbook, Verification Framework, and Bibliometric Data},
  year      = {2026},
  version   = {1.0.1},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25539534},
  url       = {https://doi.org/10.5281/zenodo.25539534}
}
```

GitHub also offers a ready-made citation through **Cite this repository**, generated from [`CITATION.cff`](CITATION.cff).

## License

- **Data, documentation, and figures** are released under the [Creative Commons Attribution 4.0 International License (CC BY 4.0)](LICENSE-DATA.md).
- **Code** (the Python files in `scripts/`, `framework/`, and the `Analysis_Code/` folders) is released under the [MIT License](LICENSE).

Third-party sources: Google Trends data are provided by Google LLC and should be attributed to Google Trends. OpenAlex data are released by OurResearch under CC0. Bibliographic metadata were verified against Crossref and arXiv records. The cited works remain the property of their respective authors and publishers; no full texts are redistributed here.

## Authors and contact

| | |
|---|---|
| **Mohammadreza Narimani** | Department of Biological and Agricultural Engineering, University of California, Davis · [mnarimani@ucdavis.edu](mailto:mnarimani@ucdavis.edu) |
| **Parastoo Farajpoor** | Department of Biological and Agricultural Engineering, University of California, Davis |

Questions, corrections, and suggestions for additional works are welcome through [GitHub Issues](https://github.com/MohammadrezaNarimaniUCDavis/Reliable-Quantitative-Reasoning-LLM-SciML/issues).

## Acknowledgments

The authors thank the teams that maintain OpenAlex, Crossref, arXiv, OpenReview, and Google Trends, whose openly accessible services made the bibliographic verification, bibliometric counts, and search-interest comparisons possible.
