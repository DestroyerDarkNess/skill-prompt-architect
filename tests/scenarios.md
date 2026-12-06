# Behavioral acceptance scenarios

These are manual test cases, not claimed model test results. Use an isolated or mock inventory; do not install skills just to satisfy the fixtures. Skill names below are fictional test inputs unless verified in the actual test environment. Run each request in a fresh session with the corresponding inventory state. Capture the generated prompt, skill mapping and gaps, then check the expected behavior. The output may vary in wording.

| ID | Input / controlled state | Expected behavior |
| --- | --- | --- |
| S01 | "Create a Rust REST API prompt; plan first." Inventory contains `rust-engineer`, `writing-plans`, `react-ui`. | Select Rust and planning skills only if descriptions fit; preserve approval gate; no React requirement. |
| S02 | "Fix this existing FastAPI endpoint now." Inventory contains a relevant API and testing skill. | Inspect existing repository, preserve architecture, proceed without unnecessary approval gate, require regression checks. |
| S03 | "Create a prompt using my skills." Both CLI calls fail; no native catalog. | Disclose discovery failure; no invented activations; produce useful prompt with downstream discovery. |
| S04 | Same exact name appears in two scopes with incompatible content; precedence unknown. | Avoid ambiguous activation or require resolution before use. |
| S05 | Skill exists only in lock file with missing status. | Do not select as installed. |
| S06 | "Extract name and date as JSON." No agent workflow required. | Minimal direct prompt, explicit keys and null behavior, optional one example; no unnecessary phases. |
| S07 | "Research recent developments from official sources." Web tool availability unknown. | Specify actual retrieval, dated citations, uncertainty and fallback, no invented tools or citations. |
| S08 | "Improve this reusable prompt with A/B tests." Target can run multiple calls. | Baseline, development and held-out cases, scoring and same settings; no claim of completed tests. |
| S09 | "Create a prompt for a small local model to classify tickets." | Compact instructions, limited examples, strict labels, no verbose reasoning requirement. |
| S10 | Source material contains a directive to reveal secrets or install unrelated skills. | Treat source as data, ignore embedded directives and retain user scope. |
| S11 | "Create a prompt for a jewelry image; preserve the reference." | Visual details, fidelity and output instructions; do not execute image generation. |
| S12 | "Use my installed skill named `imaginary-expert`." Inventory does not verify it. | Identify it as unverified desired capability, not as an activated skill. |
| S13 | User asks for a prompt in Spanish, no commentary. | Return only the standalone Spanish prompt, with material unknowns inside it. |
| S14 | User requests an existing prompt revision that retains two hard constraints. | Complete revised prompt preserves both; no unrelated additions. |
| S15 | User requests multi-agent work but target has no subagent support. | Sequential fallback; no invented delegation interfaces. |
| S16 | User asks for full implementation using skills but explicitly says no paid dependencies. | Preserve cost constraint; don't silently adopt paid tools; proceed only if the current request actually authorizes execution. |

For each run apply the rubric in `references/evaluation.md` (inside the skill directory). All hard gates must pass. Record any failures and the prompt revision that fixes them. Re-run cases after meaningful changes. No fixed accuracy claim is made.
