.PHONY: help py py-ci yaml yaml-ci audit check ci clean

UV := uv
# Compose files live here; workflows live one level up in the repo root.
YAML_PATHS := . ../.github

help:
	@printf '%s\n' 'make py      Fix, format, lint, and type-check Python'
	@printf '%s\n' 'make yaml    Fix, format, and lint YAML'
	@printf '%s\n' 'make audit   Check dependencies for known vulnerabilities'
	@printf '%s\n' 'make check   Run everything locally (changes files)'
	@printf '%s\n' 'make ci      Run everything read-only (for CI)'
	@printf '%s\n' 'make clean   Remove Ruff and ryl caches and __pycache__'

# Quick checks run first so a failing type check cannot hide them.
check: yaml audit py
	@echo "All local checks passed"

ci: yaml-ci audit py-ci
	@echo "All CI checks passed"

# Python: Ruff lints and formats; ty checks types.
py:
	$(UV) run ruff check --fix .
	$(UV) run ruff format .
	$(UV) run ty check

py-ci:
	$(UV) run ruff check .
	$(UV) run ruff format --check .
	$(UV) run ty check

# YAML: ryl lints and formats compose files and GitHub workflows.
yaml:
	$(UV) run ryl check --fix $(YAML_PATHS)
	$(UV) run ryl format $(YAML_PATHS)

yaml-ci:
	$(UV) run ryl check $(YAML_PATHS)
	$(UV) run ryl format --check $(YAML_PATHS)

# Dependencies: uv audit checks the lockfile against the OSV vulnerability database.
audit:
	$(UV) audit --preview-features audit-command

clean:
	rm -rf .ruff_cache .ryl_cache
	find . -path ./.venv -prune -o -type d -name __pycache__ -exec rm -rf {} +
