#!/usr/bin/env python3
"""Build a trusted Blood Web checkout in isolation. Nothing is written to it."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = ROOT / "adapters/blood-web/capture.blood"
SITE = Path("examples/docs/site/main.blood")
HOOK = "    let full = web.docs.expand(slug, raw,"
REPO = "https://github.com/anomalyco/blood-web"
ISLANDS = ["web.docs.search", "demo.app", "demo.slots", "demo.tasks", "demo.kit"]


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def git(repo, *args):
    return subprocess.check_output(["git", *args], cwd=repo)


def stage(repo, tree):
    require(git(repo, "rev-parse", "--show-prefix").strip() == b"", "Pass the checkout root")
    head = git(repo, "rev-parse", "HEAD").decode().strip()
    digest = hashlib.sha256()
    files = git(repo, "ls-files", "--cached", "-z").split(b"\0")
    for name in sorted(set(files) - {b""}):
        rel = Path(os.fsdecode(name))
        src = repo / rel
        require(src.resolve() == src, f"Refusing symlink in checkout: {rel}")
        if not src.exists():
            continue
        require(src.is_file(), f"Expected a regular file: {rel}")
        data = src.read_bytes()
        dst = tree / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
        digest.update(name + b"\0" + hashlib.sha256(data).digest())
    # Identify the actual tracked working contents, even for uncommitted edits.
    return head, "sha256:" + digest.hexdigest()


def build(tree):
    site = tree / SITE
    original = site.read_bytes()
    source = original.decode()
    require(source.count(HOOK) == 1, "Unsupported docs.site expansion hook")
    # Restore the source immediately after compilation. A listing of the builder
    # itself must refer to the author's bytes, never the instrumentation.
    instrumented = source.replace(HOOK, "    kekkei_capture(slug, raw)?\n" + HOOK)
    (tree / "target/kekkei").mkdir(parents=True)
    for island in ISLANDS:
        name = island.replace("web.", "").replace(".", "-")
        subprocess.run(["blood", "build", island + ".bw_call", "-o", f"target/{name}.wasm",
                        "--emit", "cdylib", "--target", "wasm32-unknown-unknown",
                        "--opt", "z", "--lto", "full"], cwd=tree, check=True)
    try:
        site.write_text(instrumented + "\n" + ADAPTER.read_text())
        subprocess.run(["blood", "build", "docs.site.main", "-o", "target/docs-site-build"],
                       cwd=tree, check=True)
    finally:
        site.write_bytes(original)
    subprocess.run(["./target/docs-site-build", "target/site"], cwd=tree, check=True)


def digest_files(site):
    return {p.relative_to(site).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(site.rglob("*")) if p.is_file()}


def listings(records, slug, text, html):
    """Match complete expanded fences in document order, then locate each target."""
    doc = f"examples/docs/content/{slug}.md"
    cursor = 0
    for record in records:
        declaration = f"{doc}#L{record['line']}"
        fence = record["rendered"].rstrip("\n")
        start = text.find(fence, cursor)
        require(start >= 0, f"{declaration}: expanded fence missing from published text")
        cursor = start + len(fence)
        offset = fence.index("\n") + 1
        for target in record["targets"]:
            path, name = record["path"], target["name"]
            body = target["body"].rstrip("\n")
            pos = fence.find(body, offset)
            require(body and pos >= 0, f"{declaration}: no published body for {path}#{name}")
            offset = pos + len(body)
            first = text.count("\n", 0, start + pos) + 1
            source = f"{path}#L{target['first']}"
            if target["last"] != target["first"]:
                source += f"-L{target['last']}"
            yield dict(input="source:" + path + ("#" + name if name else ""),
                       origin=source, declaration=declaration, relation="docs." + record["kind"],
                       text="text:" + ("llms.txt" if not html else slug + ".md"),
                       first=first, last=first + body.count("\n"), html=html)


def fingerprint_listings(site, items):
    lines = {}
    for item in items:
        filename = item["text"][5:]
        if filename not in lines:
            lines[filename] = (site / filename).read_bytes().split(b"\n")
        segment = lines[filename][item["first"] - 1:item["last"]]
        item["digest"] = hashlib.sha256(b"\n".join(segment)).hexdigest()


def collect(tree, head, revision, label, toolchain):
    site = tree / "target/site"
    inventory = digest_files(site)
    manifest = json.loads((site / "build-manifest.json").read_bytes())
    pages = {"cheatsheet": ""}
    ids = {path: "file:" + path for path in inventory}
    for page in manifest["pages"]:
        slug = page["route"].strip("/") or "index"
        require(re.fullmatch("[a-z0-9-]+", slug) and slug not in pages, f"Unexpected route {slug}")
        html = page["file"]
        require(html in inventory, f"Missing HTML output {html}")
        pages[slug] = ids[html] = "html:" + html
    captures = tree / "target/kekkei"
    require({p.stem for p in captures.glob("*.json")} == set(pages),
            "Captured inputs disagree with the emitted route manifest")
    items = []
    for slug, html in pages.items():
        output = slug + ".md" if html else "llms.txt"
        require(output in inventory, f"Missing text output {output}")
        ids[output] = "text:" + output
        records = json.loads((captures / (slug + ".json")).read_bytes())
        items.extend(listings(records, slug, (site / output).read_text(), html))
    fingerprint_listings(site, items)
    return dict(version=1, label=label, head=head, toolchain=toolchain,
                snapshot=dict(repo=REPO, revision=revision),
                outputs=[dict(id=ids[k], digest=v) for k, v in inventory.items()],
                listings=items)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("destination", type=Path, help="new directory outside the checkout")
    parser.add_argument("--label", help="unique comparison label, defaults to destination name")
    args = parser.parse_args()
    repo = args.checkout.resolve()
    dest = args.destination.absolute()
    require(not dest.exists() and not dest.is_symlink(), f"Destination already exists: {dest}")
    require(repo not in dest.resolve().parents, "Choose a destination outside the checkout")
    label = args.label or dest.name
    require(re.fullmatch(r"[A-Za-z0-9_.-]+", label), "Use a short label without spaces")
    toolchain = subprocess.check_output(["blood", "--version"], cwd=ROOT, text=True).strip()
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".kekkei-") as tmp:
        tree, result = Path(tmp) / "src", Path(tmp) / "result"
        head, revision = stage(repo, tree)
        build(tree)
        trace = collect(tree, head, revision, label, toolchain)
        result.mkdir()
        path = result / "trace.json"
        path.write_text(json.dumps(trace, indent=2, ensure_ascii=False) + "\n")
        with (result / "bundle.json").open("wb") as out:
            subprocess.run(["blood", "run", "bloodweb.main", "--", "compare", str(path)],
                           check=True, cwd=ROOT, stdout=out)
        (tree / "target/site").rename(result / "site")
        result.rename(dest)
        print(f"{label}: {len(trace['listings'])} source links, {len(trace['outputs'])} published files")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(f"Capture failed: {error}")
