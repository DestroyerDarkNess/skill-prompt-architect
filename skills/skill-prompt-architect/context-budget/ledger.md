# Context budget ledger

Run from the installed skill directory: `python scripts/context_budget.py ledger.json` (or `-` for stdin). Input JSON uses schema 1, integer token counts, exactly one existing mode, `window` in tokens, `reserved.host` (existing context, framing, tools), `reserved.output` (positive), `reserved.margin` (positive), and `count_method` (`target_tokenizer` or `estimate`). Blocks have unique neutral IDs, positive `tokens`, `kind` (`protected` or `optional`), `priority` (0–100, higher first), and `depends_on` (block IDs). Preserve original ordering in output. Dependencies must exist and be acyclic; mandatory dependency closure is retained. Up to 256 blocks and 1 MiB input.

```json
{
  "schema": 1,
  "mode": "Light",
  "window": 8192,
  "reserved": {"host": 1500, "output": 1500, "margin": 500},
  "count_method": "estimate",
  "blocks": [
    {"id":"requirements","tokens":1200,"kind":"protected","priority":100,"depends_on":[]},
    {"id":"design-and-tests","tokens":2200,"kind":"protected","priority":100,"depends_on":["requirements"]},
    {"id":"extra-example","tokens":1800,"kind":"optional","priority":30,"depends_on":["requirements"]}
  ]
}
```

Illustrative declared counts, not a measured tokenizer run. `available = window - host - output - margin`. `protected_tokens` includes required transitive dependencies. `keep` is ordered by input; `optional_omit_candidates` is advisory. Greedy priority ordering is deterministic, not an optimal knapsack solver. Exit 0: planned; 1: protected material exceeds budget; 2: invalid input. Even a planned result requires final recount and semantic review. A measured block sum may differ from the final concatenated token count. No text is stored or rewritten. Use neutral block IDs, no private paths or secrets.
