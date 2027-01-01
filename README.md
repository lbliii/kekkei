# Kekkei 血継

**Trace a generated artifact to its source. Find what depends on that source. Check what actually changed.**

Kekkei is a small, dependency-free provenance library for [Blood](https://github.com/anomalyco/blood). A producer records relationships while it still knows them. A reviewer or agent can query that record later, even after the output has lost the original references.

Consider one example in a documentation site. Its source appears in a tutorial, a sync guide and an agent cheat sheet. Editing a comment one line inside the example affects all three. Move the same edit one line outside the example and the result changes.

| Output | Inside the marker | Outside the marker |
| --- | --- | --- |
| `tutorial.md` | Changed | Unchanged |
| `sync.md` | Changed | Unchanged |
| `llms.txt` | Changed | Unchanged |

These observations come from [live Blood Web builds](docs/blood-web.md). Changing a response status from `409` to `410` left the build manifest identical. Kekkei found the edit in exactly three published examples and detected changes to five files.

## Trace a live site

With a [supported Blood Web checkout and linker](docs/blood-web.md#build-a-snapshot), capture the actual build, then follow a line of the agent cheat sheet to its source.

```sh
blood run bloodweb.main -- capture /path/to/blood-web target/base
blood run bloodweb.main -- locate target/base/trace.json text:llms.txt 1129
```

The result points to the handlers region of `server.blood` and the fence in `cheatsheet.md` that included it. [Compare two builds](docs/blood-web.md#review-an-edit) to separate a changed example from an unrelated page edit.

## Try it offline

Use Blood 0.0.30 from the root of this checkout. The workspace has no third-party packages. The first command replays a checked-in fixture, so you can try the example offline.

```sh
blood run docsmap.main > docs.json
blood run inspect.main -- docs.json impact 'source:examples/docs/tutorial/step6/server.blood#handlers'
```

Start at the other end. A model is reading `llms.txt` and needs the original code. Ask for JSON to get its source ranges, the declarations that included the examples and the evidence for each comparison.

```sh
blood run inspect.main -- docs.json origins text:llms.txt --json
```

### Same library, different producer

[The contracts example](examples/contracts/main.blood) changes a search option from `q` to `query`. It renders the flag and tool field in memory. There is also a declared form dependency. Nobody compared the form.

```sh
blood run contracts.main > contract.json
blood run inspect.main -- contract.json impact option:search.term
```

| Output | Finding | Reason |
| --- | --- | --- |
| `cli:search` | Changed | The flag became `--query`. |
| `tool:search` | Changed | The JSON field name changed. |
| `form:search` | Unknown | No measurement covered the form. |

**Unknown is a useful result.** It tells a reviewer what still needs checking. A run from the wrong baseline also yields unknown. Contradictory findings produce a conflict.

## Use the library

The reusable package is [`pkg/kekkei`](pkg/kekkei). It requests no host capabilities. Producers own their parsers, renderers and application models. They exchange the links and observations needed by other tools.

```blood
let bundle = kekkei.decode(raw)?
for i in bundle.map.origins("text:llms.txt") {
    let link = bundle.map.links[i]
    for run in bundle.runs {
        let outcome = run.outcome(bundle.map.snapshot, link.output)
        // link.origin identifies the source. The outcome describes the output.
    }
}
```

Copy the [example manifest pattern](examples/contracts/package.blood) in this workspace. The [model](pkg/kekkei/model.blood), [codec](pkg/kekkei/codec.blood) and [inspector](cmd/inspect/main.blood) show the complete path from a Blood value to an agent-readable response.

## Project status

Early prototype. Queries cover direct links within a single repository snapshot. The inspector reads a supplied bundle. It does not scan a checkout or infer the cause of a change. The contract example is illustrative. The offline docs example replays a fixed corpus. Live collection targets the Blood Web example site.

Run `blood run checks.main` from the repository root to check, lint and test the workspace and exercise both examples offline. Run `blood run bloodweb.main -- verify target/web` for the live integration exercise. All Kekkei tooling is written in Blood. The live build also uses Git and `wasm-ld`.

[Design and wire format](docs/design.md) · [Development plan](docs/plan.md) · [Fixture and evidence](examples/docsmap/README.md)
