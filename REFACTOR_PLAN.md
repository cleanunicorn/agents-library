# Refactor plan

Goal: less code and less indirection, with identical behavior. Baseline commit: `dfb8e06` (v3.1.1).

## Map

- **Product (Markdown):** `skills/*/SKILL.md` with `references/` and `domains/`, `agents/*.md`,
  `templates/AGENTS.md`. The wording is the behavior, and tests pin it, so it is out of scope.
- **Shipped scripts:** `skills/*/scripts/*`. Agents run them and parse their output lines.
- **Entry points:** `install.py` (flags, status lines, exit codes, `selection.json`),
  `run_evals.py` (flags, `cases.json` schema, results JSON), `scripts/check.sh` (the local gate),
  `scripts/release-version.sh` (called by `auto-release.yml`).
- **Public surface, kept as is:** all of the above, the four plugin manifests, and the
  `.opencode/` and `.kilo/` symlink mirrors.

## Baseline

`bash scripts/check.sh` exits 0: 262 Python tests and 118 shell assertions pass, no existing
failures. The repository has no build step, and its lint is `bash -n`, a JSON syntax check and
`check-unused-imports.py`. It has no type checker and no dependencies (stdlib only).

| Metric | Value |
| --- | --- |
| Code lines (`.py`, `.sh`, `.mjs`) | 8,036 (3,061 non-test, 4,893 in `scripts/test-*`, 82 in the shipped `test-commands.sh`) |
| Third-party dependencies | 0 |

Largest text files: `test-manager-watcher.py` 837, `manager/evals/cases.json` 814,
`test-manager-approval.py` 795, `test-install.py` 760, `README.md` 712, `install.py` 662,
`verify/evals/cases.json` 642, `run_evals.py` 549, `watch-workers.py` 510, `templates/AGENTS.md` 453.

Largest functions (lines / branch count):

| Function | Lines | Branches |
| --- | --- | --- |
| `run_evals.py` `main` | 97 | 28 |
| `render-diagrams.py` `manager` | 85 | 8 |
| `test-manager-approval.py` `test_pi_extension_enforces_each_role` | 82 | 12 |
| `install.py` `install_plugin` | 66 | 23 |
| `test-plugin-layout.py` `test_manager_stays_a_console_over_coordinators` | 60 | 14 |
| `test-readme-toc.py` `toc_problems` | 56 | 26 |
| `run_evals.py` `validate_suite` | 47 | 22 |
| `run_evals.py` `run_case` | 46 | 10 |
| `watch-workers.py` `record` | 40 | 9 |
| `run_evals.py` `parse_delegation_trace` | 38 | 15 |

## Findings, by value over risk

| # | Where | Problem | Fix | Risk |
| --- | --- | --- | --- | --- |
| 1 | `scripts/test-manager-approval.py`, `test-manager-console.py`, `test-manager-watcher.py`, `test-batch-merge-approval.py`, `test-herdr-prompt-delivery.py` | `flat`, `section`, `rule`, `read` and `expect` are copied between the tests that check skill prose: the same concept, two to four copies each | One helper module, `scripts/prose_contract.py` | Low: test-only; compare failures under mutation before and after |
| 2 | `install.py` `install_plugin` | Antigravity has its own copy of the dry-run, run and failure-report path | One path that runs a command list for every host | Medium: messages must stay identical; pin them first |
| 3 | `install.py` `claude_installed`, `codex_installed`, `antigravity_installed` | Three copies of "run the listing, parse it, distrust its shape" | One `plugin_entries` helper | Low: odd listing shapes are already tested |
| 4 | `run_evals.py` `main`, `run_suite` | `main` holds the ablation comparison inline, with a nested `rate()` that repeats `run_suite`'s totals | `pass_counts` and `run_ablation` | Low once pinned; no test covers it today |
| 5 | `run_evals.py` `summarize_case`, `run_case` | Unused `case` parameter; a dead `ok, e_note` assignment before `continue` | Delete | Low |
| 6 | `install.py` `discover_items`, `stage_antigravity_plugin` | `repo` parameters that no caller varies; a file branch for a list that holds only directories | Delete | Low |
| 7 | `scripts/check-host-sync.sh` | The same two status assignments follow every message, five times | One `drift` function | Low: 17 tests |
| 8 | `scripts/test-release-version.py`, `scripts/test-check-host-sync.py` | An `if helper.exists()` guard for a script that always exists, an unused return value, a repeated subprocess call | Delete | Low: test-only, same assertions |
| 9 | `README.md` | Says `/file-issues` labels its *tab* `issues <project>`; since #94 it labels the *workspace* `issues`. Also a stray "It." | Correct the text | Low |

Findings 2, 4 and 5 get characterization tests first, in their own commit.

## Looked at and left alone

- `skills/manager/scripts/rename-herdr-workspace.sh` and its `file-issues` copy: deliberate, since
  a skill can be installed alone. A test keeps them identical.
- The host list in `install.py`, `check-host-sync.sh` and `test-check-host-sync.py`: a test
  keeps the three in agreement.
- The two Markdown fence parsers (`test-readme-toc.py`, `test-paste-blocks.py`): they look alike but
  deliberately differ on indentation, blockquotes and unclosed fences.
- `pi-permissions.mjs` (permission enforcement) and `release-version.sh` (publishes releases):
  sensitive, and no dead code found.
- `render-diagrams.py`: has a repeated "panel with header" shape, but no tests, and a snapshot test
  would break on every intended figure edit.
- `watch-workers.py` and the batch-merge scripts: already direct; no finding worth the churn.
