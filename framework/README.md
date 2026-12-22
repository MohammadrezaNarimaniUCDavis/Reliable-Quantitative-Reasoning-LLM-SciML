# Verification Framework

Resources for describing, comparing, and auditing workflows in which a language model hands a quantitative task to another computational engine.

| File | Purpose |
|---|---|
| [`task_specification.schema.json`](task_specification.schema.json) | JSON Schema (draft 2020-12) for a typed quantitative task record |
| [`validate_task.py`](validate_task.py) | Validates records against the schema and against release rules the schema cannot express |
| [`reporting_checklist.md`](reporting_checklist.md) | Reporting checklist for studies and deployments of hybrid quantitative workflows |
| [`examples/`](examples) | Worked records for forecasting, PDE simulation, and arithmetic with an interpreter |

## The task record

A record follows one quantitative operation from request to decision:

1. **Request**: the question exactly as posed.
2. **Specification**: target quantity and unit, inputs with provenance, well-posedness conditions (horizon, boundary conditions, resolution, data cutoff), accuracy requirement, and executable form.
3. **Engine**: class, name, version, configuration, and the router that selected it.
4. **Result**: value, unit, and uncertainty representation.
5. **Acceptance checks**: each with kind, independence from the engine, threshold, observed value, and outcome.
6. **Baselines**: matched comparators on the same inputs and budget.
7. **Release**: release, revise, or abstain, with rationale and authority.

Separating these fields makes it possible to attribute a wrong answer to the specification, the engine, or the verifier.

## Release rules enforced by the validator

- At least one acceptance check is independent of the engine.
- A record marked `release` contains no failed or unrun checks.
- The result unit matches the target unit.
- Forecasts report an uncertainty representation.
- Reported uncertainty is accompanied by a calibration, coverage, or proper-score check.

## Usage

```bash
pip install jsonschema
python framework/validate_task.py                      # validates all examples
python framework/validate_task.py my_records/*.json    # validates your own records
```

Expected output for the examples:

```
OK    forecast-electricity-price-001
OK    math-dosage-interpreter-001
OK    pde-heat-surrogate-001
```

The PDE example illustrates a correct `revise` decision: the neural-operator surrogate fails residual and reference-solver checks under a boundary condition outside its training distribution, so its output is withheld.
