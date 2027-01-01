# Refactor report

Baseline: `dfb8e06` (v3.1.1). The plan, the map of the repository and the items deliberately left
alone are in `REFACTOR_PLAN.md`.

The codebase was already lean: no dependencies, no orphaned files and no commented-out code. The
refactor removes 50 lines net. Another 178 lines of new tests pin behavior that nothing covered,
so the total line count goes up.

## 1. Metrics

| Metric | Before | After |
| --- | --- | --- |
| Non-test code lines | 3,143 | 3,136 |
| Test code lines, without the new pinning tests | 4,893 | 4,850 |
| Test code lines, all | 4,893 | 5,028 |
| Python tests / shell assertions | 262 / 118 | 276 / 118 |
| Third-party dependencies | 0 | 0 |
| `install.py` | 662 lines | 652 lines |
| `install_plugin` (lines / branches) | 66 / 23 | 45 / 14 |
| `run_evals.py` | 549 lines | 552 lines |
| `run_evals.py` `main` (lines / branches) | 97 / 28 | 82 / 21 |

The 38-line `scripts/prose_contract.py` counts as test code. The other large files and functions
in the plan's baseline are unchanged, apart from the test files that lost copied helpers.

## 2. What changed

**Tests first**

- `bddc446` pins the installer's exact failure and skip reasons, and the eval runner's summary,
  ablation and broken-assertion output. No production code changes.
- Two reviews afterwards found refactored branches that no test noticed breaking. `ed0c78a` adds
  tests for plugin scope, failed Claude updates, pass totals and broken mirrors. The commit after
  `74ff70b` adds tests for failed or unreadable plugin listings and for the shared prose helpers.
  The installer, eval-runner and mirror tests also pass against the original code.

**Dead code**

- `c07b090` drops a parameter of `discover_items` that no caller passed, a parameter of
  `summarize_case` that was never read, and a dead assignment in `run_case`.
- `e560bd0` drops a guard for a script that always exists, an unused return value and a repeated
  subprocess call from two test files.

**Duplication and indirection**

- `e39de08` parses each host's plugin listing in one place instead of three.
- `594e0b2` runs Claude Code, Codex and Antigravity through one install path. Antigravity had its own copy.
- `74ff70b` has each host's branch prepare its own install step, and tests that staging keeps symlinks.
- `e72bd6c` records host drift in one function instead of five repeated blocks.
- `04680ad` shares the prose-test helpers that were copied across five test files.

**Tangled responsibilities**

- `5e1e19e` moves the ablation comparison out of `run_evals.py` `main`.

**Stale text**

- `c50af36` corrects the README: `/file-issues` and `/manager` label the Herdr *workspace*, not a
  tab, and without the project name.

No skill, agent, template, manifest, workflow, mirror or shipped skill script changed.

## 3. Final state against the baseline

| Check | Baseline | Final |
| --- | --- | --- |
| `bash scripts/check.sh` | exit 0 | exit 0 |
| Lint in that gate (`bash -n`, JSON syntax, unused imports) | pass | pass |
| Python tests | 262 pass | 276 pass |
| Shell assertions | 118 pass | 118 pass |
| Build, type check | none in this repository | none |

No assertion was removed or loosened. Old and new code were also compared directly:

- `install_plugin`: 720 simulated runs over odd listings, exit codes and OS errors gave the same
  commands, output, status and exceptions.
- Prose tests: 50 mutations of the skill docs and README gave the same 590 failure lines.
- `check-host-sync.sh`: same output and exit code on 11 mirror states.
- `install.py` and `run_evals.py`: same output for `--help`, `--dry-run`, `install.py --list`
  and the usage errors tried.

**Not verified**

- Installs through the real `claude`, `codex` and `agy` CLIs. Only stubs were used.
- The evals with real agent runs. They cost money and are manual-only by policy.
- Running on Python 3.9, the documented minimum. The tests ran on 3.14; every file parses as 3.9 syntax.

## 4. Bugs found and left unchanged

1. **A malformed transcript can crash the eval runner.** `parse_transcript` is documented as
   tolerating untrusted input, but a `Skill` call whose `input` is null raises `AttributeError`,
   and a text block whose `text` is null raises `TypeError`. Reproduced.
2. **Mistyped eval names pass silently.** `run_evals.py --dry-run --skill nope` prints "all case
   files valid" and exits 0 (reproduced). From the code, an unknown `--case` runs nothing and
   still writes a report, and an unknown `--without-skill` loads every skill, so that arm is not
   an ablation.
3. **A host CLI that cannot start ends the installer with a traceback.** For example, a `claude`
   on `PATH` with a broken interpreter line raises `FileNotFoundError` instead of reporting
   `FAILED` (reproduced).
4. **Two arrowheads are missing in the `/review-ux-psychology` figure.** `render-diagrams.py`
   draws those lines in grey but defines no grey arrow marker.
5. **Resource warnings.** `test-manager-watcher.py` leaves file handles open, which prints
   `ResourceWarning` on Python 3.14. Harmless.

## 5. Needs a human decision

1. **The PR title decides whether this ships a release.** `refactor:` publishes a patch release;
   `chore:` publishes none. Recommendation: `chore:`, since users see no change.
2. **No workflow runs `scripts/check.sh`.** CI checks only the PR title, so a broken gate can
   merge and be released. Recommendation: run it on pull requests. It needs no credentials.
3. **Bugs 1 to 3.** Recommendation: fix them in a separate `fix:` PR. Each is a few lines, but
   changes what happens on bad input.
4. **`REFACTOR_PLAN.md` and `REFACTOR_REPORT.md`.** Recommendation: delete both before merging
   and keep the content in the PR description.
