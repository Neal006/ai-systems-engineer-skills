#!/usr/bin/env bash
# Checks that the shipped tree (plugin/) is complete and clean.
set -euo pipefail
cd "$(dirname "$0")/.."

python3 - <<'PY'
import json, pathlib, subprocess, sys

root = pathlib.Path("plugin")
errors = []

# In a git checkout, only tracked files ship, so a local __pycache__ is not an error
try:
    tracked = set(subprocess.run(["git", "ls-files", "plugin"], capture_output=True, text=True, check=True).stdout.split())
except (OSError, subprocess.CalledProcessError):
    tracked = None

manifest = json.loads((root / ".claude-plugin" / "plugin.json").read_text())
for name, spec in manifest.get("commands", {}).items():
    src = root / spec["source"]
    if not src.is_file():
        errors.append(f"plugin.json command {name}: missing {src}")

for skill in sorted((root / "skills").iterdir()):
    if skill.is_dir() and not (skill / "SKILL.md").is_file():
        errors.append(f"{skill}: no SKILL.md")

for path in root.rglob("*"):
    if tracked is not None and path.as_posix() not in tracked:
        continue
    if path.name in {"__pycache__", ".pytest_cache"} or path.suffix == ".pyc":
        errors.append(f"{path}: build artifact in the shipped tree")
    if "tests" in path.parts:
        errors.append(f"{path}: tests do not ship with the plugin")

for agent in sorted((root / "agents").glob("*.md")):
    head = agent.read_text().split("---")[1]
    if "name:" not in head or "description:" not in head:
        errors.append(f"{agent}: frontmatter needs name and description")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print("plugin tree ok")
PY
