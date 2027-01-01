# Design · Preserve what you inherit

A docs generator resolves a fence to a source region. A command generator knows which parameter became a flag. A web framework decides which returned block owns an update. Each knows something that becomes expensive to reconstruct once the final output is all that remains.

Kekkei carries those relationships across the boundary. Each producer keeps its native intermediate representation. A consumer can follow the shared links without loading an AST, web server or compiler.

## A small shared vocabulary

```mermaid
flowchart LR
    X[Source identity] -->|declared or inferred link| Y[Output identity]
    D[Declaration and origin] -. evidence .-> X
    B[Repository and revision] --> M[Map of links]
    M --> X
    B --> R[Comparison run]
    R --> F[Finding about an output]
    F -. observed .-> Y
```

- **Identity.** A producer assigns names within a repository, such as `option:search.term` or `text:sync.md`. These strings are opaque and case-sensitive. Put source offsets in the evidence. If an identity changes, supply a mapping separately. Equal spelling across repositories carries no implication.
- **Link.** Input to output, with a producer-owned relation, basis and two evidence locators. The origin identifies the owning source. The declaration identifies where the relationship arose. Retain multiple uses even when the endpoints coincide.
- **Basis.** `Declared` means the producer has an explicit reference under its projection rules. `Inferred` means it reconstructed a possible relationship. Consumers must retain this distinction.
- **Observation.** A run compares a candidate to a baseline snapshot. A finding covers one output. It carries a boolean because changed and unchanged are both positive observations. Missing and disagreeing evidence are evaluated at query time.
- **Snapshot.** A repository and revision scope the map. A run whose baseline differs in either field is historical evidence only. Candidate names are scoped to the run. A caller comparing live builds needs to pin toolchain, configuration and other relevant inputs in its evidence.

## Exchange format v1

A minimal valid producer bundle looks like this. Values are illustrative.

```json
{
  "version": 1,
  "producer": "guide",
  "map": {
    "snapshot": { "repo": "example/app", "revision": "base" },
    "links": [{
      "input": "source:search#run",
      "output": "text:guide.md",
      "relation": "docs.sample",
      "basis": "Declared",
      "origin": "src/search.blood#run",
      "declaration": "guide.md#example"
    }]
  },
  "runs": [{
    "id": "edit",
    "baseline": { "repo": "example/app", "revision": "base" },
    "candidate": "edit-1",
    "evidence": "results/edit.json",
    "findings": [{ "output": "text:guide.md", "changed": true }]
  }]
}
```

Use `kekkei.encode` and `kekkei.decode` at the exchange boundary. Both validate the version, nonblank identifiers and evidence, and unique run IDs. Repeated findings are intentional. Validation checks structure, not the truth of a producer's claims. Keep the bundle format experimental until the [release criteria](plan.md) are met.

### Query semantics

`Map.dependents(input)` and `Map.origins(output)` return indices into the map in producer order. Each direct match preserves its own evidence. Empty results mean no recorded link in this map. The inspector returns a report with a snapshot, direction, key and matches. Each match includes its original link and checks for that link's **output**. A report is a projection of a bundle.

| Evidence for this output within one run | Outcome |
| --- | --- |
| Different baseline, or no measurement | `Unknown` |
| One or more measurements, all true | `Changed` |
| One or more measurements, all false | `Unchanged` |
| Both true and false | `Conflict` |

`compare_text` uses exact string equality. An output can change for many reasons. When ten snippets appear in a page, the page-level verdict alone cannot identify which snippet changed. Keep runs separate. Never collapse observed, missing or conflicting evidence into a single flag for an entire dependency tree.

### Following indirect inputs

`Map.downstream(root)` walks a single snapshot breadth first. Each step retains the link index and the distance to its input plus one. Expand each distinct node once. Every outgoing edge of a reachable node appears, including parallel links, a cycle back to the root, and a second path to a directly linked page. For instance, an HTML page can both display an example and reference an index compiled from that example. Check each link's output independently. A changed input never certifies a changed output.

### CLI

```text
inspect BUNDLE impact INPUT [--json]
inspect BUNDLE downstream INPUT [--json]
inspect BUNDLE origins OUTPUT [--json]
```

Exit 0 means the query ran, including empty matches. Exit 1 reports a read or decode failure. Exit 2 indicates invalid usage. Automation reads the JSON outcome values. Empty matches and unknown outcomes both require judgment.

## Boundaries and tradeoffs

The core has no I/O, external dependencies, background index, or authority to fetch an evidence locator. Producers choose what can leave their process. A link can reveal a private path, so review identifiers and locators before sharing. Use trusted, bounded inputs in this prototype. A reported locator never authorizes an agent to open, execute or mutate anything.

Direct queries scan the links. Each outcome scans a run's findings. This keeps producer order and avoids storage machinery for small bundles. Add an index only after measuring realistic corpora. The walk scans the link vector once per reachable node. Domain-specific conditions belong to the producer. A transitive path alone can overstate impact.

The next important test is an independent producer. If a second tool has to translate unrelated concepts into fictional file paths or silently flatten a complex observation, keep those facts in its own model and revise the shared API only for a demonstrated need.

## Compatibility

The core bundle, adapter trace and review report each carry an independent version. Readers accept version 1 of their format. Treat a future incompatible version as a new format. Keep the original source revision, toolchain and build inputs so that traces can be collected again. Rebuild both sides of a comparison with the same adapter when migrating. Pin the package revision while the Blood API and other CLI formats are experimental.
