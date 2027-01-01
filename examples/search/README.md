# Why a capital N changes 16 HTML pages

These three traces come from independent builds of the [pinned Blood Web docs](https://github.com/anomalyco/blood-web/tree/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs) using Blood 0.0.30. The only source edit was the placeholder on [line 47 of step 5](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs/tutorial/step5/tasks.blood#L47). The label on that line stayed `New task`. The tutorial [includes the draw region](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs/content/tutorial.md#L158).

| Trace | Placeholder | Comparison with the preceding row |
| --- | --- | --- |
| base.json | New task | Original checkout |
| lower.json | Plannow | Tutorial Markdown and HTML changed. The index stayed identical. |
| camel.json | PlanNow | The same tutorial outputs changed. Another 15 HTML pages acquired a different search URL. |

The table counts documentation. Both edits also changed the build manifest. Only the second replaced the search asset. The file labels in the traces are the original capture names (`base`, `control`, `plan`).

## Replay offline

From the repository root run

```sh
blood run bloodweb.main -- demo control
blood run bloodweb.main -- demo
blood run bloodweb.main -- demo --json
```

The default demo reviews the second edit. The first edit rules out the assumption that every placeholder edit changes search. The [indexer](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/pkg/web/docs/index.blood#L107-L136) filters words from examples before adding their lowercase forms. The lowercase-to-uppercase transition makes `PlanNow` eligible. A repeated term can still leave the index unchanged.

## Inspect the evidence

```sh
blood run bloodweb.main -- scope examples/search/lower.json text:tutorial.md 523
blood run bloodweb.main -- review examples/search/lower.json tutorial.md 523 examples/search/camel.json
blood run bloodweb.main -- diff examples/search/lower.json examples/search/camel.json
```

The first command lists possible consumers. The second compares the actual listing and each shared HTML page. It masks only the encoded index URL inside the verified search component and compares the remaining bytes. The last command also accounts for assets and the manifest. A page in `reference_only` still needs publishing. The comparison does not imply that a particular edit caused every difference in a build with several edits.

[Repeat the experiment](../../docs/blood-web.md#repeat-the-experiment) with the real builder. To regenerate the traces yourself, capture the unedited checkout, then edit only the placeholder and capture each variant to a new directory. Compare the results by path and category, since fingerprints can depend on the build environment.
