# Reporting Checklist for Hybrid Quantitative Workflows

This checklist accompanies the typed task record in [`task_specification.schema.json`](task_specification.schema.json). It is designed for studies and deployments in which a language model plans, translates, or routes a scientific request, and another component (an interpreter, numerical solver, statistical or learned forecaster, neural operator, world model, robot policy, or laboratory instrument) computes the result.

Each item names the evidence a reader needs to decide whether an error arose in **specification** (the request was formalized incorrectly), **execution** (the engine computed incorrectly), or **verification** (the checks were missing, weak, or not independent).

## 1. Request and specification

- [ ] The original natural-language request is reported verbatim.
- [ ] The target quantity, unit, physical dimension, and reference population are stated.
- [ ] Every input is listed with its source and provenance (identifier, version, or retrieval time).
- [ ] Conditions that make the task well posed are stated: forecast horizon and conditioning information; or domain, initial and boundary conditions, and resolution.
- [ ] The data cutoff available to each component is stated, so that leakage can be ruled out.
- [ ] The executable form (program, equation, model call, or query) is archived.
- [ ] The accuracy requirement is fixed before results are inspected.

## 2. Engine and routing

- [ ] The engine class, name, and exact version or checkpoint are reported.
- [ ] Configuration needed for reproduction is reported (decoding parameters, solver tolerances, seeds).
- [ ] When a router or planner selected the engine, the routing rule and its alternatives are reported.
- [ ] Compute budget (tokens, wall time, hardware) is reported for every compared condition.

## 3. Verification

- [ ] At least one acceptance check is independent of the engine and of the data used to produce the result.
- [ ] Checks match the operation: unit consistency and executable tests for calculation; residuals, conservation, boundary conditions, and reference solutions for simulation; backtests, calibration, coverage, and proper scores for forecasting; rollout consistency and closed-loop outcomes for control.
- [ ] Thresholds and observed values are reported for each check, including failed checks.
- [ ] Checks that could not be run are reported as such rather than omitted.

## 4. Uncertainty

- [ ] The uncertainty representation is stated (interval, quantiles, distribution, ensemble, or conformal set).
- [ ] Nominal coverage is compared with empirical coverage in the regime of use.
- [ ] Calibration is reported by regime, horizon, or subgroup where performance is expected to differ.

## 5. Matched comparison

- [ ] Language-only, conventional-engine, learned-engine, and hybrid conditions are compared on identical inputs and budgets where applicable.
- [ ] Interventions on the specification, router, engine, and verifier are evaluated separately.
- [ ] Baselines include the established operational or numerical method for the domain.
- [ ] Benchmark contamination is addressed through dated splits, held-out generators, or perturbation tests.

## 6. Release decision

- [ ] Each output carries an explicit decision: release, revise, or abstain.
- [ ] The rule or person that authorized the decision is recorded.
- [ ] Coverage (fraction of tasks answered) and risk (loss on answered tasks) are both reported.
- [ ] Code, data, and task records are archived with persistent identifiers.
