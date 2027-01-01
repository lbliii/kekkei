# Blood Web · where do I edit this example?

The [Blood Web docs site](https://github.com/anomalyco/blood-web/tree/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs) fills Markdown fences from compiled source files. [Expansion](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/pkg/web/docs/expand.blood#L218-L228) removes the source attribute once the listing is filled.

[This fixture](origins.json) contains measured relationships and comparison data from that pinned checkout. Each binding records a reference, its authoring location and the original source targets. Source links are one-based and inclusive. The API entries point at declaration lines. They do not claim full function ranges.

The [handlers region](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs/tutorial/step6/server.blood#L48-L79) appears in the [tutorial](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs/content/tutorial.md#L188), [sync guide](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs/content/sync.md#L27) and [cheat sheet](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs/content/cheatsheet.md#L154). The cheat sheet is [embedded in llms.txt](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs/site/main.blood#L320).

## Measurement

The original experiment used Blood 0.0.30. A probe recorded the native fence parser's references and called the site's expansion and parsing routines. An offline pass resolved the markers and declarations and checked source files against their Git blobs. In separate in-memory runs, a comment was inserted just inside and just outside the opening marker. The generated page Markdown and agent text were compared to the same baseline. HTML and browser behavior were outside the experiment.

The 225 fences produced 333 direct links because a single API listing can reference several declarations. The fixture includes an explicit inventory of the text files compared. Only that inventory permits this adapter to interpret absence from an exhaustive change list as unchanged. Never apply that rule to incomplete reports.

The adapter replays the fixture without network access. To rerun this projection from the repository root, use `blood run docsmap.main`. Use the [live adapter](../../docs/blood-web.md) to collect new builds and compare their published files.
