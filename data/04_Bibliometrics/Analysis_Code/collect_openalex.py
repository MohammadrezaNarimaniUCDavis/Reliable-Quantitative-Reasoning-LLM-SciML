"""Collect dated OpenAlex discovery/count snapshots and independent reference metrics."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
import argparse
import csv
import json
import os

import requests

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "04_Bibliometrics/Raw_Data"
API = "https://api.openalex.org/works"
CUTOFF = "2026-12-02"
REF_DOI = "10.1016/j.inffus.2025.103599"
PHRASES = {
    "lqm": "large quantitative models",
    "quantitative_ai": "quantitative AI",
    "llm": "large language models",
    "ai_for_science": "AI for science",
    "scientific_fm": "scientific foundation models",
    "scientific_ml": "scientific machine learning",
    "agentic_ai": "agentic AI",
    "world_models": "world models",
    "physics_informed": "physics-informed machine learning",
    "math_reasoning": "mathematical reasoning",
    "physical_ai": "physical AI",
    "time_series_fm": "time series foundation models",
    "digital_twins": "digital twins",
}
SCOPES = {
    "numerical_reasoning": '("large language model" OR "language models") AND ("numerical reasoning" OR "mathematical reasoning")',
    "tool_integration": '("language model" OR "language models") AND ("program-aided" OR "tool-augmented" OR "tool use" OR "symbolic solver")',
    "scientific_workflows": '("language model" OR "language models") AND ("scientific discovery" OR "scientific workflows" OR "scientific reasoning")',
    "quantitative_forecasting": '("foundation model" OR "foundation models") AND ("time series forecasting" OR "probabilistic forecasting" OR "weather forecasting")',
    "operators_and_simulation": '"neural operator" OR "neural operators" OR "PDE foundation model" OR "physics-informed neural networks"',
    "world_models_control": '("world models" OR "digital twins") AND ("model-based control" OR "foundation models" OR "scientific machine learning")',
    "verification_calibration": '("language models" OR "scientific machine learning" OR "neural operators") AND ("uncertainty quantification" OR "formal verification" OR "numerical verification" OR "physical consistency")',
    "domain_applications": '("foundation models" OR "neural operators") AND ("Earth system" OR "remote sensing" OR "water resources" OR "agriculture")',
    "competing_reviews": '("scientific foundation models" OR "language models in scientific discovery" OR "AI for science") AND ("survey" OR "review")',
    "lqm_specificity": '"large quantitative models" OR "quantitative AI"',
}
SELECT = "id,doi,title,display_name,publication_date,publication_year,type,authorships,primary_location,open_access,best_oa_location,cited_by_count,primary_topic"
def collect(label, url, params):
    started = datetime.now().astimezone().isoformat(timespec="seconds")
    key = os.environ.get("OPENALEX_API_KEY")
    if key and url.startswith(API):
        params = dict(params, api_key=key)
    response = requests.get(url, params=params, timeout=30)
    target = RAW / f"{label}.json"
    payload = {k: v for k, v in params.items() if k != "api_key"}
    stamp = dict(label=label, time=started, http_status=response.status_code, url=url, params=payload)
    if response.ok:
        response.json()
        target.write_bytes(response.content)
        stamp["raw_file"] = target.name
    (RAW / f"{label}.request.json").write_text(json.dumps(stamp, indent=2), encoding="utf-8")
    print(label, response.status_code, response.json().get("meta",{}).get("count","") if response.ok else "", flush=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["pilot", "discovery", "counts"])
    args = parser.parse_args()
    RAW.mkdir(parents=True, exist_ok=True)
    through = f"to_publication_date:{CUTOFF}"
    if args.phase == "counts":
        jobs = [(f"counts_{k}", API, {"filter":f'title_and_abstract.search:"{v}",from_publication_date:2019-01-01,{through},type:article|preprint|review',"group_by":"publication_year","per_page":200}) for k,v in PHRASES.items()]
    elif args.phase == "discovery":
        jobs = []
        for k, value in SCOPES.items():
            for era, since, until, rank, size in [
                ("foundation","2000-01-01","2024-12-31","cited_by_count:desc",29),
                ("recent","2025-01-01",CUTOFF,"relevance_score:desc",34),
            ]:
                jobs.append((f"discover_{k}_{era}",API,{"search":value,"filter":f"from_publication_date:{since},to_publication_date:{until},type:article|preprint|review","sort":rank,"per_page":size,"select":SELECT}))
    else:
        jobs = [
            ("reference_openalex", f"{API}/https://doi.org/{REF_DOI}",{}),
            ("reference_crossref",f"https://api.crossref.org/works/{REF_DOI}",{}),
            ("reference_semantic_scholar",f"https://api.semanticscholar.org/graph/v1/paper/DOI:{REF_DOI}",{"fields":"title,citationCount,year,publicationDate,externalIds"}),
            ("lqm_pilot", API, {"filter":f'title_and_abstract.search:"large quantitative models",{through}',"per_page":25,"select":SELECT}),
            ("scoping_review_pilot",API,{"search":SCOPES["competing_reviews"],"filter":f"from_publication_date:2023-01-01,{through}","per_page":18,"select":SELECT}),
            ("reference_citing_pilot",API,{"filter":f"cites:W4413427262,{through},type:article|review","sort":"cited_by_count:desc","per_page":18,"select":SELECT}),
        ]
    with ThreadPoolExecutor(max_workers=3) as pool:
        for future in [pool.submit(collect, *job) for job in jobs]:
            try:
                future.result()
            except (requests.RequestException, ValueError) as error:
                print(type(error).__name__, str(error).split("?")[0], flush=True)
if __name__ == "__main__":
    main()
