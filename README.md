# Kekkei 血継

**Find the source of a generated code example and review every recorded copy.**

You’re reading `llms.txt` and notice a wrong status code. Where do you edit it? Which other examples need review? Kekkei keeps the source location and the inclusion site while the docs builder still knows both. A second build tells you which copies actually changed.

## Try it offline

From this checkout with [Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30), run one command. No checkout of Blood Web, package fetch or WebAssembly linker is needed for the demo.

```sh
blood run bloodweb.main -- demo
```

The tutorial placeholder changes from `Plannow` to `PlanNow`. Blood Web recognizes the second spelling as a name in a code example. It adds a search term and publishes a new index URL. All 16 HTML pages embed that URL. Only the tutorial has other edits.

```text
Tutorial placeholder  Plannow -> PlanNow  (tutorial.md:523)
Source  examples/docs/tutorial/step5/tasks.blood#L44-L68 (base)

changed  text:tutorial.md:520-544 (candidate)
  via examples/docs/content/tutorial.md#L158
  page changed  html:tutorial/index.html

Site search index  changed (whole build)
  /assets/search.6829049c6878.bin -> /assets/search.b14316993e27.bin
  index URL and other edits  html:tutorial/index.html
  index URL only  15 HTML pages (use --json for paths)
```

Compare the control edit, list every affected path, or replay the [original status code example](examples/review).

```sh
blood run bloodweb.main -- demo control
blood run bloodweb.main -- demo --json
blood run bloodweb.main -- demo status
```

The [recorded builds](examples/search) include the original placeholder, the control and the capital N. The control changes the tutorial without changing search. The demo reads local traces and runs the same comparison as `review`.

## Review a real edit

[Build the pinned Blood Web example](docs/blood-web.md#build-a-snapshot) before and after your edit. Use a trusted checkout. Capture runs the site's builder in a temporary copy. Review reads only the trace files and any file you explicitly supply.

```sh
blood run bloodweb.main -- review target/base/trace.json llms.txt 1136 target/revised/trace.json --check-file target/base/site/llms.txt
```

`--check-file` rejects a stale copy before returning line numbers. [Review semantics](docs/blood-web.md#review-an-edit) cover ambiguous copies, removed listings and missing measurements.

## Query by source identity

The older offline example replays the inside and outside comment edits. Use the general inspector to start with a source region.

```sh
blood run docsmap.main > docs.json
blood run inspect.main -- docs.json impact 'source:examples/docs/tutorial/step6/server.blood#handlers'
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

To use the core from a separate Blood package, run this from its package directory. This pinned revision contains the same core as the demo. Commit the resulting lockfile.

```sh
blood pkg add https://github.com/lbliii/kekkei.git --name=kekkei --path=pkg/kekkei --rev=b610b787e571ffecfcdc873f5652e40fca1755b2
blood pkg fetch
blood check --offline
```

See the [in-workspace example](examples/contracts/package.blood). The [model](pkg/kekkei/model.blood), [codec](pkg/kekkei/codec.blood) and [inspector](cmd/inspect/main.blood) show the complete path from a Blood value to an agent-readable response.

## Which pages need republishing?

A button rename can change a single example and still touch every HTML page through the shared search index. [Track indirect dependencies](docs/blood-web.md#follow-the-search-index) to separate pages that only picked up the new index address from pages with other edits. In a [small agent pilot](docs/agent-pilot.md), both groups found every affected file. Agents with a ready trace retrieved less output.

## Project status

Experimental · [MIT](LICENSE) · Blood 0.0.30. Queries cover direct and indirect links within a single repository snapshot. The inspector reads a supplied bundle. It does not scan a checkout or infer the cause of a change. The contract example is illustrative. The offline docs example replays a fixed corpus. Live collection targets one pinned Blood Web example site. The adapter depends on its expansion call and layout. No upstream changes are required.

Run `blood run checks.main` from the repository root to check, lint and test the workspace and exercise both examples offline. Run `blood run bloodweb.main -- verify target/web` for the live integration exercise. All Kekkei tooling is written in Blood. The live build also uses Git and `wasm-ld`.

[Design and wire format](docs/design.md) · [Development plan](docs/plan.md) · [Fixture and evidence](examples/docsmap/README.md)
