# The two builds behind the status demo

These are full version 1 traces of the [Blood Web documentation example](https://github.com/anomalyco/blood-web/tree/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs), collected with Blood 0.0.30. They contain relative paths, ranges and fingerprints. Neither source code nor built pages are required for replay.

- `base.json` records the pinned checkout.
- `equal.json` records the same checkout with [the first response in the handlers region](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs/tutorial/step6/server.blood#L55) edited from 409 to 410. The working tree digest changes even though the Git HEAD stays the same.

Run `blood run bloodweb.main -- demo status` from the root, or use the following to get the demo report and then check every output, including the manifest.

```sh
blood run bloodweb.main -- review examples/review/base.json llms.txt 1136 examples/review/equal.json
blood run bloodweb.main -- diff examples/review/base.json examples/review/equal.json
```

The demo replays measurements. [Repeat the experiment](../../docs/blood-web.md#repeat-the-experiment) to produce new evidence. Compare the changed paths and listing identities. The exact fingerprints can vary across toolchains.
