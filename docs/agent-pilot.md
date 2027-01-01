# Do indirect links improve agent accuracy?

**Accuracy tied again.** Ordinary search and search plus Kekkei each solved all six harder cases. The assisted agents retrieved 33% fewer raw bytes. The small round difference came entirely from one paired assignment.

| Paired assignment | Ordinary exact | Assisted exact | Rounds ordinary / assisted | Bytes ordinary / assisted |
| --- | ---: | ---: | ---: | ---: |
| A · Repeated tutorial code and a duplicate search term | 2/2 | 2/2 | 5 / 5 | 25,141 / 20,707 |
| B · Agent-only API and nested inclusion | 2/2 | 2/2 | 5 / 5 | 16,763 / 10,625 |
| C · Two edits in one build | 2/2 | 2/2 | 5 / 3 | 16,625 / 8,060 |
| **All** | **6/6** | **6/6** | **15 / 13** | **58,529 / 39,392** |

The first pilot also tied on correctness and took 14 ordinary rounds versus 8 assisted. The tasks changed between pilots, so this is not a before-and-after measure of the new feature. The second comparison tests the full assisted workflow against ordinary tools. It does not isolate the value of the new graph from the tool's explanation of the indexing rules.

## What made these cases hard

| Case | Independent source edit | Changed publications | Of those, search URL only |
| --- | --- | ---: | ---: |
| A1 | At tutorial.md 523, change just the placeholder to `PlanNow` | 17 | 15 |
| A2 | At llms.txt 193, replace `Book a table` with `typed_form` | 3 | 0 |
| B1 | At llms.txt 319, change the label default to `cta_text` | 1 | 0 |
| B2 | At llms.txt 1121, replace `a title` with `short_title` | 19 | 14 |
| C1 | Change the second `Groceries` in the server test to `WeeklyList` | 18 | 15 |
| C2 | Change the child filter button label from `Clear` to `Empty` | 3 | 0 |

A1 occurs in near-identical tutorial steps. In A2, the section already contains the new term. B1 appears only in the agent copy. B2 also appears in a larger source region under a different name. Its direct copies alone miss the tutorial. In the combined C build, the RPC and state pages both changed beyond the index reference. The other 14 HTML files changed only because of the new index URL. Separate rebuilds assigned that propagation to C1. A combined build alone cannot establish which edit caused it.

## Method and limits

Six fresh read-only investigator sessions at medium effort formed three matched pairs. Each session got two tasks and up to ten batched shell requests. Launch order alternated between conditions. Agents knew their tools and had separate folders and contexts. They did not receive the key, prior discussion or other answers. Both groups had the same pinned source export and published site, plus normal inspection tools such as ripgrep, sed, jq and diff. C included the two-edit patch and the combined after site. The assisted group could use `bloodweb scope`, `inspect downstream` and, in C, `bloodweb diff` on precomputed traces. All assisted sessions used Kekkei.

Before the run, each change was rendered independently with the unmodified Blood Web docs builder and fixed WebAssembly assets. Baseline and combined sites matched the instrumented builds byte for byte. Exact credit required the original path, one-based line and complete unordered set of byte-changed Markdown, HTML and llms.txt files. Assets, manifests and explanatory prose were unscored. These are rendering probes, some intentionally inconsistent with application behavior. No agent implemented a repair.

Bytes count raw stdout and stderr before clipping. A failed shell request in C counted in the ordinary totals. Neither the byte count nor the rounds measure latency, billed tokens or end-to-end cost. Capture was already complete. Three paired sessions on a single site leave accuracy at the ceiling. The evidence supports less retrieval on these tasks. It cannot establish general accuracy or speed gains.

**Next experiment.** Use unseen maintenance patches from another site, score the actual repair with a clean rebuild, and give both groups the same fixed time and output budgets. Include stale snapshots and an edit that leaves every published file unchanged. Compare cold capture with repeated use separately.

The six fixture edits are exercised in `verify_indirect` in [the Blood verification command](../cmd/bloodweb/verify.blood). Run [the live checks](blood-web.md) to test the dependency sets and actual propagation. That command does not rerun agents.
