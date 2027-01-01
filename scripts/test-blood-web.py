#!/usr/bin/env python3
"""Exercise the pinned Blood Web docs builder against controlled source edits."""

import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile

adapter = runpy.run_path(str(Path(__file__).with_name("blood-web.py")))
ROOT = adapter["ROOT"]
KEY = "source:examples/docs/tutorial/step6/server.blood#handlers"
EXPECTED = {"text:tutorial.md", "text:sync.md", "text:llms.txt",
            "html:tutorial/index.html", "html:sync/index.html"}


def exercise(repo, tmp):
    tree = tmp / "src"
    head, revision = adapter["stage"](repo, tree)
    version = subprocess.check_output(["blood", "--version"], cwd=ROOT, text=True).strip()
    adapter["build"](tree)
    base = adapter["collect"](tree, head, revision, "base", version)
    assert len(base["listings"]) == 333
    trace = tmp / "base.json"
    trace.write_text(json.dumps(base))
    program = tmp / "bloodweb"
    subprocess.run(["blood", "build", "bloodweb.main", "-o", str(program)], cwd=ROOT, check=True)

    def query(*args):
        return json.loads(subprocess.check_output([str(program), *args]))

    def render():
        shutil.rmtree(tree / "target/kekkei")
        (tree / "target/kekkei").mkdir()
        return subprocess.run(["./target/docs-site-build", "target/site", "--clean"],
                              cwd=tree, capture_output=True, text=True)

    def compare(label):
        run = render()
        assert run.returncode == 0, run.stderr
        # Test-only revision labels. Production snapshots use the full source digest.
        candidate = adapter["collect"](tree, head, "test:" + label, label, version)
        path = tmp / (label + ".json")
        path.write_text(json.dumps(candidate))
        return query("diff", trace, path)

    located = query("locate", trace, "text:llms.txt", "1129")["matches"]
    assert len(located) == 1 and located[0]["input"] == KEY
    for listing in base["listings"]:
        if listing["input"].endswith("#TestApp.submit"):
            found = query("locate", trace, listing["text"], str(listing["first"]))["matches"]
            assert len(found) == 1 and found[0]["input"] == listing["input"]
            break
    else:
        raise AssertionError("Missing multi-declaration API example")

    server = tree / "examples/docs/tutorial/step6/server.blood"
    original = server.read_text()
    marker = "// docs:start handlers"
    part, rest = original.split(marker)
    for label, source in [
        ("inside", part + marker + "\n// Kekkei tracks this edit." + rest),
        ("outside", part + "// Kekkei tracks this edit.\n" + marker + rest),
        ("equal", part + marker + rest.replace("http.Response.status(409)",
                                               "http.Response.status(410)", 1)),
    ]:
        server.write_text(source)
        delta = compare(label)
        expected = set() if label == "outside" else set(EXPECTED)
        if label == "inside":
            expected.add("file:build-manifest.json")
        assert set(delta["changed"]) == expected, delta
        assert not delta["added"] and not delta["removed"]
        assert len(delta["listings"]) == (0 if label == "outside" else 3)
        assert all(row["input"] == KEY for row in delta["listings"])
        print(label, sorted(expected))

    server.write_text(original)
    page = tree / "examples/docs/content/index.md"
    text = page.read_text()
    page.write_text(text + '\nRésumé 血継\n\n```blood sample=samples/ui/intro.blood#counter\n```\n')
    delta = compare("repeated")
    assert any(row["status"] == "ambiguous" for row in delta["listings"])
    page.write_text(text)
    for replacement in ["// docs:start unknown", marker + "\n" + marker]:
        server.write_text(original.replace(marker, replacement))
        failed = render()
        assert failed.returncode and "tutorial.md:188" in failed.stderr, failed.stderr
    print("Broken and duplicate source markers rejected at the authoring fence.")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        sys.exit("Usage: python3 scripts/test-blood-web.py BLOOD_WEB_CHECKOUT")
    with tempfile.TemporaryDirectory() as temp:
        exercise(Path(sys.argv[1]).resolve(), Path(temp))
