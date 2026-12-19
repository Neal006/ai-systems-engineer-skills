.PHONY: validate test check stamp site dev-link dev-unlink

LINTER ?= skill-linter

# Static checks on skills, commands, workflow files and the shipped plugin tree
validate:
	$(LINTER) check
	$(LINTER) release
	$(LINTER) stamp --check
	bash scripts/test-plugin-tree.sh
	bash scripts/test-command-docs.sh
	bash scripts/test-doc-links.sh

# Unit tests for the checking script
test:
	PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests -q

# Run the plugin's own checks over the shipped tree (tests/ holds fake secrets on purpose)
check:
	python3 plugin/runtime/aisecheck.py check --path plugin --fail-on error

# Refresh the counts in version.json after adding skills, commands or references
stamp:
	$(LINTER) stamp

# Build the docs site once (needs Node 22 or newer)
site:
	cd site && npm ci && npm run build

PLUGIN_NAME := ai-systems-engineer
MARKETPLACE := ai-systems-skills
VERSION := $(shell python3 -c "import json; print(json.load(open('version.json'))['version'])")
CACHE_DIR := $(HOME)/.claude/plugins/cache/$(MARKETPLACE)/$(PLUGIN_NAME)/$(VERSION)

# Link the working copy into the plugin cache (restart Claude Code afterwards)
dev-link:
	@if [ -L "$(CACHE_DIR)" ]; then echo "Error: $(CACHE_DIR) is already a symlink."; exit 1; fi
	@if [ -d "$(CACHE_DIR).bak" ]; then echo "Error: backup exists at $(CACHE_DIR).bak. Run 'make dev-unlink' first."; exit 1; fi
	@if [ ! -d "$(CACHE_DIR)" ]; then echo "Error: $(CACHE_DIR) not found. Install the plugin once first."; exit 1; fi
	mv "$(CACHE_DIR)" "$(CACHE_DIR).bak"
	ln -s "$(CURDIR)/plugin" "$(CACHE_DIR)"
	@echo "Linked: $(CACHE_DIR) -> $(CURDIR)/plugin"
	@echo "Restart Claude Code to load changes from your working copy."

# Restore the released copy
dev-unlink:
	@if [ ! -L "$(CACHE_DIR)" ]; then echo "Error: $(CACHE_DIR) is not a symlink."; exit 1; fi
	@if [ ! -d "$(CACHE_DIR).bak" ]; then echo "Error: no backup at $(CACHE_DIR).bak."; exit 1; fi
	rm "$(CACHE_DIR)"
	mv "$(CACHE_DIR).bak" "$(CACHE_DIR)"
	@echo "Restored: $(CACHE_DIR)"
	@echo "Restart Claude Code to load the released version."
