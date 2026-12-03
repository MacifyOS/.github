# Contributing to Macify OS

Thanks for helping. This guide applies to every repository in the organization unless a
repository has its own `CONTRIBUTING.md`.

## Workflow

1. **Start from an issue.** Every change is tracked by an issue (bug, feature or user story).
   Small typo fixes are the only exception.
2. **Branch from `main`.** `main` is protected: nobody pushes to it directly.

   | Prefix | Use |
   | --- | --- |
   | `feat/` | New user-facing behavior |
   | `fix/` | Bug fix |
   | `refactor/` | Code change with no behavior change |
   | `docs/` | Documentation only |
   | `test/` | Tests only |
   | `build/` | Packaging, ISO build, dependencies |
   | `ci/` | GitHub Actions |
   | `chore/` | Maintenance |

   Example: `feat/42-spotlight-search`, where `42` is the issue number.
3. **Commit with [Conventional Commits](https://www.conventionalcommits.org/).**

   ```
   feat(dock): magnify icons under the pointer

   Explain why the change is needed, not only what it does.

   Closes #42
   ```

   One logical change per commit. Keep the subject in the imperative, under 72 characters.
4. **Open a pull request** using the template. CI must pass and the PR needs a review before
   it is merged. We **squash-merge**, so the PR title becomes the commit on `main` and must
   follow Conventional Commits too.
5. **Delete the branch** after merging.

## Code standards

- **Python** — 3.12+, type hints everywhere, formatted and linted with `ruff`, type-checked with
  `mypy --strict`, tested with `pytest`. Keep GNOME/system calls behind small interfaces so the
  logic can be tested without a desktop.
- **GNOME Shell (GJS)** — ES modules, one responsibility per file, every signal and timeout
  disconnected in `disable()`, linted with ESLint.
- **Shell scripts** — `set -euo pipefail`, checked with `shellcheck`.
- **No secrets** in code, logs or history. No network access unless the feature needs it and the
  user is told.

## Versioning and releases

[Semantic Versioning](https://semver.org/). Releases are tagged `vX.Y.Z` from `main`, with notes
generated from merged PRs and kept in `CHANGELOG.md`
([Keep a Changelog](https://keepachangelog.com/) format).

## Artwork and trademarks

Contribute only work you made or that has a compatible open license, and state the license. Do not
add Apple or Canonical logos, fonts, sounds, icons or wallpapers.
