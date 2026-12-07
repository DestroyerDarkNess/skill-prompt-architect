# Outcome evaluation rubric

Freeze the acceptance tests and their required/optional classification before any candidate executes. Prefer behavior-based checks, independent of the candidate architecture or file names, unless structure is explicitly required. A required check can represent functional acceptance, build, lint, type checking, a security invariant, or another observable task requirement. For creative/research tasks, use verifiable deliverable checks and human review when no deterministic check exists. Never turn a subjective LLM assessment into a fabricated command result.

Use the same rating anchors for all variants, and record the supporting observations separately in a private review if desired. Omit dimensions that were not reviewed.

| Dimension | 1 (poor) | 3 (adequate) | 5 (excellent) |
|---|---|---|---|
| Maintainability | Changes require broad, fragile edits | Responsibilities mostly clear | Cohesive modules, clear boundaries, easy targeted changes |
| Scope fit | Missing requirements or substantial unsolicited scope | Core scope met, some unnecessary work | All requirements met without unjustified additions |
| Readability | Confusing control flow, naming or duplication | Understandable with effort | Idiomatic, direct, clear responsibilities |
| Security review | Material unresolved risks | Basic risks controlled with documented limits | Relevant risks tested and controls proportionate |
| User satisfaction | User rejects the result | User accepts with reservations | User explicitly prefers or praises the result |

2 and 4 are intermediate judgments. The last dimension requires user feedback, not an agent's prediction. Human scores are separate from functional gates, cannot compensate for failures, and are not evidence of exhaustive security. Compare file count/bytes and prompt length only as descriptive measures; lower counts do not imply better architecture. Measure tokens and cost only when actual provider/host telemetry is available; use the same units and collection method. For comparisons, report the number of paired runs and all outcomes, and avoid causal or statistical claims from one sample.

For the historical FastAPI example, required checks should include independent current time, correct country/location resolution, weather observation timestamps distinct from current time, invalid input/provider failure handling, and runnable documented endpoints. Scope-fit review should distinguish requested behavior from optional expansions; maintainability should examine module responsibilities, not penalize the existence of packages. Do not freeze the exact output of the archived v2.1 prompt as a universal architecture requirement.
