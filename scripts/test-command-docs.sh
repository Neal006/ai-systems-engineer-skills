#!/usr/bin/env bash
# Checks that every command has a docs page, and every docs page belongs to a command or a phase.
set -euo pipefail
cd "$(dirname "$0")/.."

python3 - <<'PY'
import pathlib, re, sys

errors = []
pages = set()
for yaml in sorted(pathlib.Path("plugin/commands").rglob("*.yaml")):
    if yaml.name == "workflow-manifest.yaml":
        continue
    text = yaml.read_text()
    m = re.search(r"^description:\s*(\S+)", text, re.M)
    if not m:
        errors.append(f"{yaml}: no description field")
        continue
    page = pathlib.Path(m.group(1))
    pages.add(page.name)
    if not page.is_file():
        errors.append(f"{yaml}: docs page {page} does not exist")
        continue
    first = page.read_text().lstrip().splitlines()[0]
    if not first.startswith("# "):
        errors.append(f"{page}: must open with an H1")

phases = set(re.findall(r"docs/workflow/(\S+-phase\.md)", pathlib.Path("plugin/commands/workflow-manifest.yaml").read_text()))
for page in sorted(pathlib.Path("docs/workflow").glob("*.md")):
    if page.name not in pages and page.name not in phases:
        errors.append(f"{page}: not used by any command or phase")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"{len(pages)} command pages and {len(phases)} phase pages ok")
PY
