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
- `bundle.json` contains the direct dependency map. A single build contains no comparisons.

## Find the owner

```sh
blood run bloodweb.main -- locate target/base/trace.json text:llms.txt 1129
blood run inspect.main -- target/base/bundle.json impact 'source:examples/docs/tutorial/step6/server.blood#handlers'
```

Line numbers are one-based and inclusive. The line lookup covers example bodies in generated Markdown and `llms.txt`. Prose, fence delimiters and HTML line numbers have no listing mapping. A region lookup returns its raw source extent. An API lookup identifies the declaration line. Neither claims an exact token-level source map.

## Review an edit

Edit the checkout, then build to a different destination. Each candidate needs its own label, which defaults to the destination name. Override it with `--label short-name` after the destination.

```sh
blood run bloodweb.main -- capture target/web target/revised
blood run bloodweb.main -- diff target/base/trace.json target/revised/trace.json
blood run bloodweb.main -- compare target/base/trace.json target/revised/trace.json > target/review.json
blood run inspect.main -- target/review.json impact 'source:examples/docs/tutorial/step6/server.blood#handlers' --json
```

**Use `diff` for the observed changes.** It reports added, removed and changed files separately, plus listing edits. Listings match on source identity, relation and text output. Shifting lines alone is harmless. Repeated copies under the same key are ambiguous. The coordinates of a changed or added listing refer to the candidate. Removed and ambiguous entries use the baseline.

**Use `compare` for the review queue.** It joins one or more candidates to the baseline map. Each finding describes an entire output. A changed HTML file does not prove that every listing on it changed. Missing outputs have no finding and resolve to unknown. Use the candidate's own bundle for newly introduced links. The command records the supplied trace paths as evidence. Prefer relative paths when sharing.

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
