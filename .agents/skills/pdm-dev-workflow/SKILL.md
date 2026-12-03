---
name: pdm-dev-workflow
description: >-
  Choose the root or nested .dev PDM project for dependency changes, dev
  scripts, tests or a version bump in a checkout with .dev/pyproject.toml.
---

# PDM and the `.dev` project

- The root owns runtime dependencies and the package version. Use
  `pdm install` or `pdm sync` there; bump the package version there only.
- `.dev/pyproject.toml` owns dev dependencies and `[tool.pdm.scripts]`,
  with its own lock and venv. Use `pdm install -p .dev` and
  `pdm run -p .dev <script>`.
- Follow `AGENTS.md` for the lock resolver and required run wrapper.
