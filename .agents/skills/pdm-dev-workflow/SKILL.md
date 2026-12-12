---
name: pdm-dev-workflow
description: Choose the root or .dev PDM project for scripts, tests, dependencies and package versions when both manifests exist.
---

# PDM projects

- **Run a check.** Look up the command in `.dev/pyproject.toml`
  (`[tool.pdm.scripts]` or installed `[project.scripts]`). From the checkout
  use `pdm run -p .dev <command>` inside the required wrapper. Check
  `working_dir` when resolving relative paths. Use the existing environment.
- **Change dependencies.** The root manifest defines runtime requirements.
  Check the nested manifest for matching dependencies and editable sibling
  checkouts. Preserve those local paths. Dev tools belong in the nested
  dev group. Each project owns its lock and venv. Follow the resolver rule
  in `AGENTS.md` before locking. For requested setup use `pdm sync` at the
  root or `pdm install -p .dev` for development.
- **Bump a package.** Follow the root `pyproject.toml`. Edit a literal
  `[project].version` there. For dynamic versions follow the declared
  source, usually `path` under `[tool.pdm.version]`. Leave the nested
  project's own version alone. Check that the package reads the new value.
