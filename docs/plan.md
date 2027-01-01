# Development plan

**First user:** a maintainer who needs to update a shared code example without missing its agent-facing copy.

**First decision:** can a reviewer find the right edit, identify all consumers and check the result more reliably than with ordinary search?

## Working today

The pure Blood package represents source links and independent output observations. The inspector queries either direction, in text or JSON. The [live integration](blood-web.md) captures actual Blood Web builds. Blood handles staging, compilation, collection and verification. A separate fixture supports offline use. An independent example renders a flag and a tool field from one search option. These establish feasibility. Demand for a standalone package remains untested.

## 1 · Live docs adapter — implemented for the pinned site

- Accept a local Blood Web checkout, a pinned revision and a destination for the bundle. Start with the [current fixture](../examples/docsmap/README.md).
- Record inclusion sites using the native fence parser before expansion. Retain raw source regions and the original reference through aliases, dedenting and generated API signatures. Collect emitted output identities from the actual build.
- Compare generated Markdown and agent text at two revisions. Keep missing files, failed builds and incomplete coverage explicit. A partial build cannot certify an unchanged file.
- Reproduce the inside and outside control edits, then add moved markers, multiple declarations, missing names, non-ASCII text and repeated uses. A broken reference must point to the authoring location.
- Keep the adapter independent of upstream changes. If integration forces a fork, document the missing extension point first.

**Demonstrated:** start from a published snippet, locate the right owning source, then list both human-facing pages and the agent copy. A nearby unrelated edit causes no false alert. Results include revision and evidence.

## 2 · Prove value against search

Give a maintainer or agent the same pinned checkout in two fresh sessions. Keep the tasks and model fixed. Alternate which condition goes first. In one session allow normal repository tools. In the other add the Kekkei report. Use held-out examples, including edits with no downstream change.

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

- Decide license and visibility with the owner before public distribution. MIT matches the existing Python projects.
- Verify installation from a separate workspace at a pinned revision. Document toolchain support and a migration policy for the wire format.
- Keep golden JSON examples for both producers, verify private inputs stay private, and measure representative lookup costs.
- Add a read-only MCP interface once CLI and JSON results agree on unseen cases. Keep evidence references useful in plain text as well as structured content.

Defer a general graph database, automatic tool publication and full ports of the Python stack. The useful unit to preserve is a relationship another tool would otherwise have to guess.
