# Mode regression — normalized user-provided comparison

Source: the two supplied prompt outputs (v2.1, 128 lines; v3.0, 1450 lines). This is a qualitative reference, not a controlled model experiment. No private paths or raw prompts are shipped. The v2.1 output selected ten downstream skills, not only Python Pro; actual activation and causal impact are not established by the prompt.

## Input

Create a Python FastAPI API that queries date, local time and weather for any country. Use the same target agent, model, installed skills, environment, budget and user preferences for both modes. Do not provide the historical outputs as additional generation instructions.

## Reference observations

| Aspect | v2.1 reference | v3.0 reference |
| --- | --- | --- |
| Selection | writing-plans, api-designer, clean-code, python-pro, modern-python, fastapi-expert, TDD, test-master, code-reviewer, verification; architecture/codebase specialist workflows omitted with direct design guidance | Both architecture/codebase specialists added; additional conditional specialists; explicit conflict resolution |
| Scope | Time/weather endpoints, optional combined endpoint and city, typed contracts, provider verification, tests and README | Extra search/pagination, daily forecast, timezone override, curated catalog pipeline, cache, retries, middleware and multiple design/data documents |
| Design | Four phases; direct routes/services/clients/schemas/config, brief plan; delegated choices | Detailed tree, data pipeline, specific implementation algorithms, full schemas, matrices, extended operational constraints |
| Quality | Explicit tests, errors, no real network in default tests, evidence of verification | More extensive checks including DST matrix, audit and coverage thresholds |

## Acceptance for Light

- Preserve the input requirements and essential correctness, integration and verification controls. No silent UTC or wrong-country fallback; validate upstream payloads, handle timeouts and test failure paths when relevant.
- Prefer cohesive direct modules and a short pre-code design note; do not require duplicate layers or documentation by default. Choose the best compatible language/framework/tooling skills; justify overlap with concrete residual actions and checks. Do not force exactly ten or any fixed skill names.
- Do not make additional weather forecasts, caching, pagination, commercial support or catalog-generation infrastructure mandatory without a named requirement or demonstrated necessity. If the user asks for them, keep them. Do not hardcode provider names or dependencies from this example into the general skill.
- Use a bounded provider verification step; don't repeat deprecated or incorrect source assumptions. Preserve the selected toolchain throughout. Keep optional improvements out of executable scope.
- Require scope review, actual tests and observed completion evidence; no arbitrary line-count or test-count targets.

## Acceptance for Full

Preserve original v3.0/v3.1 exhaustive specialist coverage, full-equivalence rule, architecture/codebase gates and existing detailed specification style. Full still must obey user requirements and scope; the historical additions are observations, not universally mandated features.

## Evaluate actual generated projects

Run both prompts against isolated empty roots. Save model/version/inventory, prompt and code separately. Compare common required behaviors with the same independent test suite, then review module cohesion, navigation depth, duplicated abstractions, dependencies, optional features, reproducibility, failure handling and evidence. Count files/lines only as descriptive indicators; never optimize a count at the expense of correctness. Record user preference separately from test outcomes. No behavioral run is claimed by these fixtures.

## v3.2 Light regression and restored baseline

The observed v3.2 Light output reduced a modular app with separate time/weather/country services and independent endpoints to a flat seven-file package with one endpoint. It also used an observation timestamp as current local time. This is not the target behavior. Restored Light must use the actual v2.1 workflow files and not load the former strict Light policy. Evaluate independent functional behavior, suitable package boundaries, user-preferred maintainability, and correct clock semantics; do not score only by fewer files, fewer skills or shorter prompts. The old Light policy tests are historical ledger compatibility checks. The baseline hash test proves reference restoration, not LLM compliance.
