#!/usr/bin/env bash
# Checks that relative Markdown links in the docs and root files resolve.
set -euo pipefail
cd "$(dirname "$0")/.."

python3 - <<'PY'
import pathlib, re, sys

files = [p for p in pathlib.Path(".").glob("*.md")]
files += list(pathlib.Path("docs").rglob("*.md")) + list(pathlib.Path("examples").rglob("*.md"))
files += list(pathlib.Path("evals").rglob("*.md")) + list(pathlib.Path(".github").rglob("*.md"))
bad = []
for f in files:
    for m in re.finditer(r"\[[^\]]*\]\(([^)\s]+)\)", f.read_text()):
        url = m.group(1)
        if url.startswith(("http", "#", "mailto:")):
            continue
        target = url.split("#")[0]
        if target and not (f.parent / target).exists():
            bad.append(f"{f}: {url}")
if bad:
    print("\n".join(bad))
    sys.exit(1)
print(f"{len(files)} files, all relative links resolve")
PY
