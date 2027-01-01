# Development plan

**First user:** a maintainer who needs to update a shared code example without missing its agent-facing copy.

**First decision:** can a reviewer find the right edit, identify all consumers and check the result more reliably than with ordinary search?

## Working today

The pure Blood package represents source links and independent output observations. The inspector queries either direction, in text or JSON. The [live integration](blood-web.md) captures actual Blood Web builds. Blood handles staging, compilation, collection and verification. A separate fixture supports offline use. An independent example renders a flag and a tool field from one search option. These establish feasibility. Demand for a standalone package remains untested.

## 1 · Repeat the evidence

The [live check](blood-web.md#repeat-the-experiment) now compares predicted consumers with actual builds for edits to a counter, an RPC example, a generated API declaration, a sync handler and a deploy example. A nearby test title is the negative control. The offline demos cover the search edit, its control and the equal-size status change. Re-run both whenever the adapter or pinned checkout changes.

**Integration cost:** the adapter currently instruments a temporary builder and compiles five WebAssembly entry points. If repeat reviews are too slow, measure the cost of reusing the last clean trace and rebuilding only the candidate. Track the cost of maintaining the expansion hook separately.

## 2 · Prove value against search

Start with a maintainer who has an actual example to change. Ask where they would edit it and what they would review. Record whether the report changed their decision. For a controlled comparison, give a maintainer or agent the same pinned checkout in two fresh sessions. Keep the tasks and model fixed. Alternate which condition goes first. In one session allow normal repository tools. In the other add the Kekkei report. Use held-out examples, including edits with no downstream change.

| Task | Measure first |
| --- | --- |
| Locate source from transformed text | Wrong-file edits and unresolved sources |
| Review an API rename | Missed outputs and false alarms |
| Review incomplete or stale evidence | Incorrect claims of unchanged behavior |
| Explain a result to another agent | Can the second agent follow the evidence? |

Track reads, elapsed time and producer maintenance cost after correctness. Include an example where a single grep already works. Publish the failing cases. If the tool does not improve decisions or reduce lookup cost, simplify the adapter before expanding scope.

## 3 · Test reuse outside documentation

Start with a Milo-style command where the flag, MCP input schema and help text share a parameter. Compare omissions, required fields and defaults using real adapter outputs. Then try a Chirp-style form with a native submission, hydrated message and explicitly enabled tool. Keep runtime traces and authorization decisions with their owners.

**Acceptance:** another project can import the core, supply its own identities and use the same inspector without adding domain-specific fields to the core. Demonstrate one defect the adapter catches and one legitimate difference it leaves alone.

## 4 · Release only the useful surface

- The core imported successfully in a standalone Blood package at the [pinned revision](../README.md#use-the-library). Keep that check when cutting releases. See [MIT](../LICENSE) and [format compatibility](design.md#compatibility).
- Keep golden JSON examples for both producers, verify private inputs stay private, and measure representative lookup costs.
- Add a read-only MCP interface once CLI and JSON results agree on unseen cases. Keep evidence references useful in plain text as well as structured content.

Defer a general graph database, automatic tool publication and full ports of the Python stack. The useful unit to preserve is a relationship another tool would otherwise have to guess.
