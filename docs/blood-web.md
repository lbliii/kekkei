# Trace a Blood Web docs build

Ask where a published listing came from, then check whether the rendered example or another part of the page changed. The adapter works with the [Blood Web docs example at this revision](https://github.com/anomalyco/blood-web/tree/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs). It targets the root deployment of that site.

## What a real build revealed

An agent reading line 1129 of `llms.txt` sees a function. Kekkei follows it to the [cheat sheet inclusion at line 154](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs/content/cheatsheet.md#L154) and [server.blood lines 48–79](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs/tutorial/step6/server.blood#L48-L79). That same region feeds the tutorial and sync guide.

| Independent edit | Changed published listings | Changed files | Build manifest |
| --- | --- | --- | --- |
| Add a comment inside the region | Three | Two HTML files, two Markdown files, `llms.txt` and the manifest | Changed |
| Move that comment just outside the region, starting from the original | None | None | Identical |
| Replace the first HTTP status `409` with `410` in the region | Three | Two HTML files, two Markdown files and `llms.txt` | Identical |

The last edit preserved size. The manifest tracks sizes and assets. Comparing exact output bytes exposed the change. Comparing each emitted listing identified the specific copies that changed, even when a page contained other examples. These are controlled documentation edits. No HTTP behavior was tested.

The baseline produced 61 files. The instrumented site was byte-for-byte identical to a separate build without the observer. We resolved 225 references into 333 text listings because one API fence can include several declarations. The source ranges matched the independent [earlier fixture](../examples/docsmap/README.md). Including the corresponding HTML page dependencies yielded 511 direct links.

## Build a snapshot

Use Blood 0.0.30, Git and `wasm-ld` on your PATH, or set `BLOOD_WASM_LD` to the absolute linker path. Run these commands from Kekkei. Only build trusted checkouts. The driver compiles and executes the checkout's site builder.

```sh
git clone https://github.com/anomalyco/blood-web.git target/web
git -C target/web checkout --detach 8c85c3e72a82c64792a0ede1a312526b9948f596
(cd target/web && blood pkg fetch)
blood run bloodweb.main -- capture target/web target/base
```

Each destination must be new and outside the Blood Web checkout. The driver includes the working contents of Git-tracked files, including local edits. Stage new files with Git if you want them included. It excludes untracked files, refuses symlinks, and never edits the original checkout. Use a POSIX host with UTF-8 paths. The snapshot records a digest over paths and contents as well as the Git HEAD for context.

- `site/` is the published directory. Keep the other files private unless their source paths and metadata have been reviewed.
- `trace.json` holds the text ranges, per-listing and file digests, snapshot, toolchain and label.
- `bundle.json` contains the source links and search dependencies. A single build contains no comparisons.

## Find the owner

```sh
blood run bloodweb.main -- review target/base/trace.json llms.txt 1136 --check-file target/base/site/llms.txt
blood run bloodweb.main -- locate target/base/trace.json text:llms.txt 1129
blood run inspect.main -- target/base/bundle.json impact 'source:examples/docs/tutorial/step6/server.blood#handlers'
```

Line numbers are one-based and inclusive. The line lookup covers example bodies in generated Markdown and `llms.txt`. Prose, fence delimiters and HTML line numbers have no listing mapping. A region lookup returns its raw source extent. An API lookup identifies the declaration line. Neither claims an exact token-level source map.

## Review an edit

Edit the checkout, then build to a different destination. Each candidate needs its own label, which defaults to the destination name. Override it with `--label short-name` after the destination.

```sh
blood run bloodweb.main -- capture target/web target/revised
blood run bloodweb.main -- review target/base/trace.json llms.txt 1136 target/revised/trace.json --json
blood run bloodweb.main -- diff target/base/trace.json target/revised/trace.json
blood run bloodweb.main -- compare target/base/trace.json target/revised/trace.json > target/review.json
blood run inspect.main -- target/review.json impact 'source:examples/docs/tutorial/step6/server.blood#handlers' --json
```

**Use `review` for a specific line.** Pass the baseline trace, the published filename, a one-based baseline line number, then an optional candidate trace. Append `--check-file PATH` to verify a local copy of the baseline output by its exact bytes. Append `--json` last. Without a file check, the line is assumed to refer to the recorded build. A path in a report never triggers a file read.

The source and inclusion that started the query belong to the baseline. Each copy names its own side. A lone trace reports `linked`. With two matching toolchains in the same repository, listings can be `changed`, `unchanged`, `added`, `removed` or `ambiguous`. A removed listing means the identity was absent in the second inventory. A renamed source needs a fresh lookup. A missing HTML comparison is `unknown`. An empty page field means the listing has no HTML association. Only use complete captures from trusted builds.

Exit 0 means a report was produced, even with changes or ambiguity. Exit 1 covers invalid evidence, unmatched or overlapping lines, stale local files and read errors. Exit 2 indicates usage errors. JSON consumers can inspect `source`, `copies[].listing`, `copies[].page`, `file_checked` and the snapshot identifiers. An empty candidate means no comparison was requested.

**Use `diff` for the observed changes.** It reports added, removed and changed files separately, plus listing edits. Listings match on source identity, relation and text output. Shifting lines alone is harmless. Repeated copies under the same key are ambiguous. The coordinates of a changed or added listing refer to the candidate. Removed and ambiguous entries use the baseline.

**Use `compare` for the review queue.** It joins one or more candidates to the baseline map. Each finding describes an entire output. A changed HTML file does not prove that every listing on it changed. Missing outputs have no finding and resolve to unknown. Use the candidate's own bundle for newly introduced links. The command records the supplied trace paths as evidence. Prefer relative paths when sharing.

## Follow the search index

[Replay the three snapshots offline](../examples/search). In beta 2, `demo` and `demo search` select the capital N edit. Use `demo control` for the local edit or `demo status` for the original beta 1 example. Append `--json` to any of these for the normal review report. Only the compact demo groups pages by count. The regular `review` command lists their paths.

Use a fresh capture of the pinned site. Start at a generated line or traverse the map from an input identity.

```sh
blood run bloodweb.main -- scope target/base/trace.json text:llms.txt 1121
blood run inspect.main -- target/base/bundle.json downstream 'source:examples/docs/tutorial/step6/store.blood#push'
blood run bloodweb.main -- diff target/base/trace.json target/edited/trace.json
```

- `scope` returns direct copies, other regions whose recorded ranges overlap the source, and conditional consumers of the index. At this line, the tutorial embeds a larger region around the same function. Check the precise edit against both ranges. API origins identify declaration starts only. An overlap is a lead, never proof.
- `downstream` follows the graph, keeping separate edges when a page both displays a listing and embeds the index. The adapter infers `docs.indexes` from each Markdown projection of a page used by the pinned builder's `Index.build`. The separately generated cheat sheet is excluded. The stable logical ID `asset:search.bin` survives filename changes. Each `docs.embeds` link is backed by the actual manifest URL in a published search island.
- `diff` reports the index byte status, both URLs and two sets of shared HTML pages when the URL changes. For `reference_only`, replacing only the encoded URL suffix in the verified island props makes the page bytes match. For `reference_and_other_changes`, some other bytes differ too. The original page digests stay intact. `review` includes this site-wide comparison separately from the selected listing. Neither command attributes a multi-edit build to a single input.

The fixture site indexes code names selectively and deduplicates terms by section. A new name can change every page's embedded address. Reusing an existing name can leave the index unchanged. The rule in `scope` describes the pinned builder. For a definitive verdict compare two captures. Older traces without search evidence report unknown coverage. A new capture fails if the adapter cannot verify the expected index or a page's search reference. Other assets and arbitrary build steps remain outside this adapter's coverage.

[Harder agent pilot and verification cases](agent-pilot.md)

## How collection works

1. [The Blood driver](../cmd/bloodweb/stage.blood) stages an isolated source tree and builds the search island and four demos with the upstream WebAssembly flags. It inserts a call before `web.docs.expand` and appends the [Blood observer](../adapters/blood-web/capture.blood) to the temporary builder. It restores the original source before running the builder.
2. The observer uses the site's own source reader, aliases, fence parser, snippet extractor, signature renderer and expander. The temporary records retain each original reference and rendered body. Missing or ambiguous regions fail at the authoring location.
3. [The collector](../cmd/bloodweb/collect.blood) joins the emitted page manifest to the captured documents. It matches complete expanded fences in publication order and locates each declaration within its fence. It fingerprints the observed text lines and every published file, then discards the transient body records.
4. [Blood commands](../cmd/bloodweb/main.blood) produce the typed Kekkei bundle and perform lookups and comparisons. The driver moves the result into place only after successful collection and validation.

This is an integration with a particular builder. An upstream change to its expansion call or site layout can require an adapter update. The driver checks for a unique hook. HTML dependencies come from the page manifest, while only text outputs have per-listing measurements. Other assets are inventoried without attributing them to individual snippets. Compare builds with the same toolchain and settings. A difference alone does not establish causation.

## Repeat the experiment

```sh
blood run bloodweb.main -- verify target/web
```

Start from a pristine pinned checkout. This [opt-in test](../cmd/bloodweb/verify.blood) compiles the site builder once, then exercises the real builder in temporary storage. It covers the edits above, individual declarations within a grouped API listing, a repeated inclusion after Unicode prose, and missing or duplicate source markers. The normal `blood run checks.main` remains offline and independent of a Blood Web checkout.

### Cross-check the review list

Before each edit, `verify` asks the baseline for consumers of a specific line. It then changes one source in the temporary tree, runs the real publisher and checks every changed path against that list. The manifest is counted separately because it describes the build. Each case starts from the original source. These examples test reference coverage on this site. They do not measure reviewer time or general performance.

| Baseline lookup | Probe | Affected documentation |
| --- | --- | --- |
| index.md 16 | Rename the minus button | Index HTML and Markdown |
| llms.txt 874 | Add a space beside a highlighted callback | RPC HTML and Markdown, llms.txt |
| llms.txt 290 | Change the default maxlength | Views HTML and Markdown, llms.txt |
| sync.md 47 | Add a space when assigning an ID | Tutorial and sync HTML and Markdown |
| deploy.md 26 | Change the sample site origin | Deploy HTML and Markdown, llms.txt |
| Outside the deploy sample | Edit a neighboring test title | None |
