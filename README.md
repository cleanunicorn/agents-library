# Agents Library

A set of stack-agnostic, single-purpose coding agents. Each agent picks one problem, **fixes every instance of it in the repository**, verifies the result, and opens a reviewable pull request — never committing directly to the main branch.

These are general-purpose definitions: they reference *roles* (linter, test suite, architecture, auth model) rather than any specific language, framework, or tooling. Point one at a codebase and it learns that project's conventions before acting.

Notable changes live in [GitHub Releases](https://github.com/cleanunicorn/agents-library/releases) (see [Releasing](#releasing)).

<!-- toc:start -->
**Contents**

- [Install](#install)
- [Choose a skill](#choose-a-skill)
- [Install in detail](#install-in-detail)
- [Update](#update)
- [Troubleshooting](#troubleshooting)
- [About the agents](#about-the-agents)
- [Architect](#architect)
- [DeadWood](#deadwood)
- [DocBot](#docbot)
- [Refactor](#refactor)
- [Sentinel](#sentinel)
- [TestForge](#testforge)
- [UIDesigner](#uidesigner)
- [UXPolish](#uxpolish)
- [Maintain the library](#maintain-the-library)
<!-- toc:end -->

## Install

```sh
git clone https://github.com/cleanunicorn/agents-library.git
cd agents-library
./install.py
```

Press enter to accept the defaults, restart your agent, then type `/define`
(in Claude Code, `/agents-library:define`; Claude Code prefixes a plugin's skills
with its name, and this README uses the short names).
Claude Code, Codex, or Antigravity without a clone, other hosts, flags, and project scope are
in [Install in detail](#install-in-detail).

## Choose a skill

Pick the skill that matches the job:

- **Deliver work, step by step:** [`/define`](#the-define-skill), [`/plan`](#the-plan-skill), [`/build`](#the-build-skill), [`/verify`](#the-verify-skill), [`/review`](#the-review-skill), then [`/ship`](#the-ship-skill).
- **Deliver work, hands off:** [`/manager`](#the-manager-skill) runs plan, build, review, and test through to one PR.
- **Review UX:** [`/review-ux-psychology`](#the-ux-psychology-review-skill).
- **Handle project queues:** [`/batch-merge-prs`](#the-batch-pr-merge-skill) or [`/file-issues`](#the-issue-filing-skill).

### The Manager Skill

![Manager workflow: a manager launches one coordinator per work item; each coordinator's planner, implementer, reviewers and tester take it through plan, review, build, review, test, then hand back one ready PR.](docs/assets/manager-workflow.png)

[`/manager`](skills/manager/SKILL.md) turns this session into a console. It
starts **one coordinator per work item** through Herdr (else native
subagents), tracks a status board, and never does the work itself. The
coordinator follows the software loop **plan → review → build → review → test** in the
item's GitHub issue: a plan with `## Progress` checkboxes, then findings and
decisions in the issue and PR. It picks its own roles by the item's
complexity: a small change needs few, risk (security, stored data, a public
contract, an ask-first boundary) gets more review. It delivers one draft PR,
then marks it ready.

The session stays a console until you end it: every later message — a new
request, a question, a skill you invoke, "start an agent" — goes to a worker
on the same transport, and a board header records the mode so it survives a
context summary. In Herdr it pre-grants each worker the access its role needs
at launch; as native subagents, which share its session's permissions, it
checks that session at intake and each read-only worker's worktree after
it. It answers routine permission prompts itself with the host's persistent
option, logging each on the board. Only these kinds go to you: actions the
skill forbids such as merging or force-pushing, destruction outside the item,
secrets or global settings, the project's ask-first list, and prompts it
cannot classify. Planners and reviewers stay read-only and write only to the
run directory. The manager never edits code, plans, reviews, or runs tests
itself, even when asked. It reads each coordinator's short status, not
transcripts. Items run concurrently while capacity allows and the rest queue,
each in its own worktree with one PR.

The PR stays a draft until the gate log, the PR head, and the CI log share
one SHA, the gate exits 0, every required check passes, and no finding is
open. A failing check is a finding. The PR body carries the evidence:
Progress, the gate result, CI status, and findings. Independent reviewers
never see the author's report. With no remote or `gh`, the manager asks
whether a branch is acceptable; unattended, the item ends `blocked: no
remote`.

With Herdr and its skill installed, each coordinator has a tab in your
current workspace; otherwise it uses native subagents. With neither, the
manager refuses. In Herdr, a background watcher polls every worker every five
seconds and records each permission prompt or question as an event in the
run directory, so a prompt raised between turns is not missed; the manager
learns of it through a host background command and still decides every
answer. Herdr 0.9.5 offers no safe way to message the manager's own
terminal, so the watcher never types into it. Native subagents get no
watcher. Transport instructions are local to each skill so either can be
installed alone. The manager never merges a PR.

### The Define Skill

![/define: a loose request becomes a problem statement, scope and done-criteria written to the issue.](docs/assets/skill-define.png)

[`/define`](skills/define/SKILL.md) turns the request into a problem statement, a scope (in and out), and done-criteria, and writes them to the issue. It asks only the questions whose answers change the plan, converses with you when there is no issue yet, and designs no solution.

### The Plan Skill

![/plan: a definition becomes vertical-slice tasks with acceptance criteria and a Progress checklist in the issue.](docs/assets/skill-plan.png)

[`/plan`](skills/plan/SKILL.md) reads the definition and slices the work vertically: each task is one complete, verifiable path, written as scope, acceptance criteria and verification steps, ordered by dependency. It adds the task list to the issue, opening with a `## Progress` checklist. It writes no code.

### The Build Skill

![/build: red, green, full-suite gate, one commit per task, then the next task.](docs/assets/skill-build.png)

[`/build`](skills/build/SKILL.md) works one task at a time: read its acceptance criteria and the code it touches, write a failing test (red), write the minimum code to pass (green), run targeted tests each cycle and the full suite per task, and make one conventional commit. When blocked, or when a criterion is wrong, it stops and updates the plan instead of widening scope.

### The Verify Skill

![/verify: each acceptance criterion exercised end to end, pass or fail recorded, gaps listed.](docs/assets/skill-verify.png)

[`/verify`](skills/verify/SKILL.md) exercises each acceptance criterion in the plan end to end, records pass or fail in the issue, confirms every task was done, and lists the gaps. It reports; it does not fix.

### The Review Skill

![/review: the diff checked through seven lenses, findings verified, trivial ones fixed, the rest reported by severity.](docs/assets/skill-review.png)

[`/review`](skills/review/SKILL.md) reviews the diff against the main branch for correctness, readability, architecture, security, performance, dead code, and docs currency. It outputs findings with severity, fixes the trivial ones, and reports the rest.

### The Ship Skill

![/ship: push, draft PR, follow CI until green, mark ready.](docs/assets/skill-ship.png)

[`/ship`](skills/ship/SKILL.md) delivers as you specified. By default it pushes the branch, opens a draft PR that summarizes the changes and links the issue, and marks it ready when the work is fully done.

### The UX Psychology Review Skill

![/review-ux-psychology: a flow reviewed against behavioral principles for a named metric.](docs/assets/skill-review-ux-psychology.png)

[`/review-ux-psychology`](skills/review-ux-psychology/SKILL.md) is the
behavior-and-conversion counterpart to `review`: it targets conversion rather than code quality. It. It reviews a screen,
flow, path, or branch diff against behavioral principles for a named product
metric, using rendered evidence when available and independently verifying each
finding. It can apply approved fixes or iterate behind the project's lint and
build gate; no `gh` or remote is required.

### The Batch PR Merge Skill

![/batch-merge-prs: named PRs merged onto one new local branch, then tested and reviewed.](docs/assets/skill-batch-merge-prs.png)

[`/batch-merge-prs`](skills/batch-merge-prs/SKILL.md) merges the pull requests
you name onto one new local branch (`batch/<YYYYMMDD-HHMM>` unless you name
it), skipping each PR main already contains and showing the evidence. When a
PR conflicts, it resolves the conflict on that branch, keeping both sides'
intent and recording each file's resolution, or skips the PR with a stated
reason when it can't resolve it with confidence; the rest still merge. It
then runs the tests the project's own docs and CI call for, skipping any suite
marked as touching live or shared resources unless you authorize it. It names
the PR behind each failure and reviews the merged branch with `review`.
Inside Herdr, agents get tabs and tests share a pane; otherwise it uses
native subagents and the shell. Its transport guide needs no manager install.
It answers its Herdr workers' routine permission prompts itself, logging each
answer, and relays to you only merges, pushes and other GitHub writes,
main-branch commits, destruction outside the run, secrets or global
settings, the project's ask-first list, and prompts it cannot classify.
Without a PR list it shows open PRs and waits for your selection. Nothing is
pushed or changed on GitHub. Requires the `gh` CLI.

### The Issue Filing Skill

![/file-issues: each description becomes a deduplicated, code-grounded issue.](docs/assets/skill-file-issues.png)

[`/file-issues`](skills/file-issues/SKILL.md) keeps a long-lived session that
turns each description you give into one well-formed GitHub issue, reports its
URL, and waits for the next. It searches open and closed issues first and
links the existing one instead of filing a duplicate, grounds the issue in
permalinks to the code, and follows the repository's title convention and
existing labels. It files issues only: no code edits, branches, commits, or
pull requests. Inside Herdr it labels its tab `issues <project>`, as the
manager labels its own `manager <project>`. Requires the `gh` CLI.

## Install in detail

Clone the library and run its installer. It finds the agent hosts on your
machine and shows two checklists, with everything checked by default:

```sh
git clone https://github.com/cleanunicorn/agents-library.git
cd agents-library
./install.py
```

1. **Hosts**: Claude Code, Codex, Antigravity, opencode, and Kilo Code. Hosts
   whose CLI is on your `PATH` start checked.
2. **Agents and skills**: the eight agents and ten skills. Uncheck any you
   don't want. This screen appears only when opencode or Kilo is checked,
   because Claude Code, Codex, and Antigravity install the plugin as a whole.

Arrows or `j`/`k` move, space toggles, `a` toggles all, enter confirms, and
`q` or Esc cancels without changing anything.

**Your choice is saved.** The installer saves your host choices and the items
you unchecked to `~/.config/agents-library/selection.json` (`$XDG_CONFIG_HOME` is respected),
and the next `./install.py` starts from it. Items the library adds later start
checked. Unchecking an item you already installed removes it, but only if it
is still the library's version. A file you changed is left in place and
reported as `KEPT`.

| Host | What the installer does | Item checklist applies |
| --- | --- | --- |
| Claude Code | `claude plugin install agents-library --marketplace cleanunicorn/agents-library`, which registers the marketplace and installs the plugin in one command | No: whole plugin |
| Codex | `codex plugin marketplace add cleanunicorn/agents-library`, then `codex plugin add agents-library@agents-library` | No: whole plugin |
| Antigravity | `agy plugin install <clone-path>`, which installs (or replaces) the plugin in `~/.gemini/config/plugins/agents-library` | No: whole plugin |
| opencode | Symlinks into `~/.config/opencode/{agents,skills}/` | Yes |
| Kilo Code | Symlinks into `~/.config/kilo/{agents,skills}/` | Yes |

**Restart the host afterwards** (a new Claude Code session, a new Codex thread,
or a new Antigravity session).
Until you do, the skills do not appear, even though the install reported
success. **You are done when `/define` shows up in the slash-command list** (in Claude
Code as `/agents-library:define`).
Try it on a change you have in mind: type `/define` and describe it. It asks
only what changes the plan, then writes a problem statement, scope and
done-criteria. Carry it on with `/plan` and `/build`, or hand the whole job to
`/manager`.

In Claude Code the agents become subagents (e.g. `architect`, `refactor`,
`testforge`) and the skills are available as `/agents-library:define`, `/agents-library:plan`, and so on
(this README writes the short names `/define`, `/plan`, `/build`, `/verify`, `/review`, `/ship`,
`/review-ux-psychology`, `/batch-merge-prs`, `/file-issues`, and `/manager`).
opencode and Kilo Code, which symlink the skills, use the short names.

**Without the checklist** (scripts, CI, a remote shell), pass `--yes`. The
installer then uses the saved selection, or everything on a first run. Flags
change the selection and are saved the same way:

```sh
./install.py --yes                                # saved selection
./install.py --yes --hosts opencode,kilo          # choose hosts
./install.py --yes --skip manager,file-issues   # uncheck (and remove) items
./install.py --yes --only review,architect     # keep these, remove the rest
./install.py --yes --all                          # re-check every item
./install.py --list                               # hosts, items, what is saved
./install.py --yes --dry-run                      # show, change nothing
```

**Into one project**, run the installer from that project. Files are copied
instead of symlinked, Claude Code installs at project scope, Codex and
Antigravity are `SKIPPED` because their CLIs have no project scope, and the
selection is saved in that project's `.agents-library.json`:

```sh
cd /path/to/your/project
/path/to/agents-library/install.py --project
```

`--copy`, `--symlink`, and `--force` (replace items that differ) work in
either scope; `./install.py --help` lists every flag and status line. The
installer needs Python 3.9+ and nothing else. The checklist uses `curses`,
which Windows' Python lacks, so pass `--yes` there.

Something failed? See [Troubleshooting](#troubleshooting).

### Install without cloning (Claude Code, Codex, Antigravity)

The plugin hosts don't need the clone. Claude Code and Codex each take two
steps — registering the marketplace and then installing the plugin from it
(registering the marketplace alone does not install the plugin). Antigravity
installs directly from the repository URL in one command.

**No GitHub SSH key?** Claude Code 2.1.286 fetches this plugin over SSH by
default, so without a key the install stops with `Permission denied
(publickey)` after the marketplace step has already succeeded, and the plugin
is not installed. This repository is public, so HTTPS needs no account or key:
run `export CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1` before starting `claude`. The
installer sets it for you, so only the in-session commands below need it. See
[Troubleshooting](#troubleshooting-claude-code) if it still fails.

In Claude Code, run these one at a time. Pasting both together fails: the
prompt reads them as one command, and the second line becomes part of the
first command's argument.

1. Register the marketplace:

   ```
   /plugin marketplace add cleanunicorn/agents-library
   ```

2. Install the plugin from it:

   ```
   /plugin install agents-library@agents-library
   ```

The same from the CLI is
`claude plugin marketplace add cleanunicorn/agents-library` then
`claude plugin install agents-library@agents-library`. The installer runs
`claude plugin install agents-library --marketplace cleanunicorn/agents-library`,
which does both in one command.

In Codex, the same two steps:

1. Register the marketplace:

   ```
   codex plugin marketplace add cleanunicorn/agents-library
   ```

2. Install the plugin from it:

   ```
   codex plugin add agents-library@agents-library
   ```

These are the commands the installer runs.

Codex's in-thread plugin UI takes this repository's URL,
`https://github.com/cleanunicorn/agents-library`, in place of the first command.
In Antigravity, one command installs directly from GitHub:

```sh
agy plugin install https://github.com/cleanunicorn/agents-library
```

Check installation with `claude plugin list --json` in Claude Code,
`codex plugin list -m agents-library --json` in Codex, and
`agy plugin list --json` in Antigravity. The manifests are
[`.claude-plugin/plugin.json`](.claude-plugin/plugin.json),
[`.agents/plugins/marketplace.json`](.agents/plugins/marketplace.json),
[`.codex-plugin/plugin.json`](.codex-plugin/plugin.json), and
[`.antigravity-plugin/plugin.json`](.antigravity-plugin/plugin.json).

### Work inside the clone (opencode, Kilo Code)

Running `opencode` or `kilo` in the clone's root needs no install. They
auto-discover `.opencode/` and `.kilo/`, whose `agents/*.md` (eight subagents,
each carrying `mode: subagent`) and `skills/<name>/SKILL.md` (ten skills,
loaded on demand via the `skill` tool) are symlinks to the canonical `agents/`
and `skills/` at the repo root, so there is a single source of truth.

## Update

Pull the clone and rerun the installer:

```sh
git pull
./install.py --yes
```

- **opencode and Kilo symlinks** already point at the clone, so `git pull`
  updates them. The rerun links any items the library added.
- **Copies** (`--project` or `--copy`) differ from the pulled clone and report
  `CONFLICT` until refreshed. Inspect customizations, then rerun with
  `--force`, for example `/path/to/agents-library/install.py --project --yes --force`
  from the project.
- **Claude Code, Codex, and Antigravity**: the installer updates an installed
  plugin itself and reports `UPDATED` (`claude plugin marketplace update` then
  `claude plugin update`; `codex plugin marketplace upgrade`; `agy plugin install`
  from the pulled clone). Restart Claude Code, start a new Codex thread, or
  start a new Antigravity session to load it. To update without the installer,
  run `claude plugin update agents-library@agents-library` (add `--scope project`
  from a project directory), `codex plugin marketplace upgrade agents-library`,
  or `agy plugin install https://github.com/cleanunicorn/agents-library`.

Something failed? See [Troubleshooting](#troubleshooting).

## Troubleshooting

Find your host: [Claude Code](#troubleshooting-claude-code),
[Codex](#troubleshooting-codex), [Antigravity](#troubleshooting-antigravity),
[opencode](#troubleshooting-opencode), [Kilo Code](#troubleshooting-kilo-code).

### Git access: HTTPS, SSH, and prerequisites

This repository is public: **HTTPS clone, fetch, and pull need no GitHub
account, token, or SSH key**. SSH URLs (`git@github.com:…`) require an
[SSH key recognized by GitHub](https://docs.github.com/en/get-started/git-basics/about-remote-repositories).
Claude Code's in-session plugin install/update uses SSH by default: provide a
GitHub SSH key or [opt into HTTPS](#troubleshooting-claude-code). `./install.py`
already requests HTTPS for its Claude Code commands.

**Install or update fails to reach GitHub.** Check Git and anonymous HTTPS
access before changing host settings:

```sh
git --version
git ls-remote https://github.com/cleanunicorn/agents-library.git HEAD
```

If this fails, inspect the reported network/proxy error and Git URL rewrites
(`git config --get-regexp '^url\..*\.insteadof$'`); no output means no matching
rewrite. If HTTPS works but the host reports `Permission denied (publickey)`,
it is using SSH. Choose HTTPS using the host remedy below, or fix your SSH
configuration if you intend to use keys. `ssh-add -l` checks keys loaded in an
agent; an agent is only one way to supply an SSH key.

The plugin commands require Git and the corresponding host CLI on PATH.
[`install.py`](install.py) needs Python 3.9+ and a complete local clone. Keep
the clone if you install symlinks; copy installs survive its removal.

**Installer errors (install or update).** Each status line names
`<host>/<item>`, and the reason is printed on stderr. A `FATAL:` line exits 1
before anything is installed or saved. When a run prints both `CONFLICT` and
`FAILED`, it exits 3.

| Symptom | Diagnosis and remedy |
| --- | --- |
| `FATAL: not a terminal; pass --yes` | The checklist needs an interactive terminal. Pass `--yes`, plus `--hosts`/`--skip`/`--only` to choose without it. |
| `FATAL: cannot run the checklist on this terminal` or `cannot run the checklist: this Python has no curses module` | curses cannot drive this terminal (the message names `TERM`), or this Python has no `curses` module, as on Windows. Pass `--yes`, or set `TERM` to your terminal's type (for example `xterm-256color`). |
| `FATAL: agents/ or skills/ not found at …` | `install.py` was copied out of the clone. Run it by its path inside the clone; running it by absolute path from another project is supported. |
| `FATAL: saved selection … is malformed` or `cannot read saved selection` | Fix or delete the named JSON file. The installer won't overwrite a file it can't read. |
| `FATAL: cannot save selection` | The selection's directory or file isn't writable (the message names it). Fix its permissions, then rerun. |
| `FATAL: cancelled` | You pressed `q` or Esc in a checklist. Nothing was installed or saved. |
| `FATAL: unknown host` or `unknown agent or skill` | A name passed to `--hosts`, `--only`, or `--skip` isn't one the installer knows. `./install.py --list` prints the valid names. |
| `FATAL: bad arguments` | A flag is unknown, is missing its value, or can't be combined (`--copy` with `--symlink`). See `./install.py --help`. |
| `FATAL: no host selected and none found on PATH` | Every host is unchecked or saved as off, and none has its CLI on PATH. Pass `--hosts`, for example `--hosts opencode`. |
| `CONFLICT <host>/<item>` (exit 2) | The destination differs. Inspect/back up customizations, then rerun with `--force`, which replaces every item that printed `CONFLICT`. Don't narrow it with `--only` or `--skip`: they uncheck the other items, and an unchecked item the library installed is removed. |
| `FAILED claude/agents-library` or `FAILED codex/agents-library` (exit 3), stderr says `` `claude` is not on PATH `` | The host is checked (or saved as checked) but its CLI isn't installed. Install the CLI, or drop the host: uncheck it in the checklist or pass `--hosts` without it. |
| `FAILED claude/agents-library` or `FAILED codex/agents-library` (exit 3), stderr says `` `…` exited <n> `` | The host CLI ran and failed; its output follows on stderr. See that host's section below. |
| `FAILED <host>/<item>` (exit 3) | Read the error on stderr and check the destination. Repair that failure (for example permissions or disk space), then retry. |
| `… is a symlink; refusing to write through it` | The guard covers the global/project root and its `agents/`/`skills/` directories. Inspect the named path with `ls -ld`. For global scope, inspect/back up dotfile-managed links and targets before deliberately converting the blocked directory to a real directory; alternatively use `--project` with real directories. `--copy` does not bypass this guard. |

### Troubleshooting Claude Code

**Install: marketplace missing or plugin not found.** Check
`claude plugin marketplace list` and `claude plugin list --json`. Marketplace
registration and plugin installation are
[separate steps](https://code.claude.com/docs/en/plugin-marketplaces): run the
two commands in [Install without cloning](#install-without-cloning-claude-code-codex-antigravity).

**Install/update: `Permission denied (publickey)`.** The failing clone uses
SSH, even if marketplace registration succeeded. For this public repository,
prefer HTTPS for the failing command:

```sh
CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1 claude plugin install agents-library@agents-library
CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1 claude plugin update agents-library@agents-library
```

Run the install or update command as needed; the same prefix can be used with
`claude plugin marketplace add`. This preference was confirmed by inspecting
Claude Code 2.1.286's GitHub URL selection; it is undocumented and
version-dependent. Adding an HTTPS marketplace URL alone does not change this
marketplace's separate GitHub plugin source.

**Update: `Plugin "agents-library" is not installed at scope <scope>`.** Check
`claude plugin list --json`; update with the matching `--scope` from the
project directory for project/local installs. If absent, install at the
intended scope instead. If commands succeed but skills remain old or missing,
restart the session.

### Troubleshooting Codex

**Install: `plugin … was not found in marketplace …`.** Check
`codex plugin marketplace list` for `agents-library`, then
`codex plugin list -m agents-library --json` for the plugin. If the marketplace
is absent, register it using an HTTPS URL:

```sh
codex plugin marketplace add https://github.com/cleanunicorn/agents-library.git
```

If registered but its snapshot lacks the plugin, refresh it, then install:

```sh
codex plugin marketplace upgrade agents-library
codex plugin add agents-library@agents-library
```

**Update: skills still absent or old.** Run the marketplace upgrade above,
check `codex plugin list -m agents-library --json`, and start a new thread.
If the plugin is not installed, run `codex plugin add` as above; registering
or refreshing a marketplace alone is not proof of installation. These CLI
commands were checked with Codex 0.159.2; see the
[official marketplace guidance](https://developers.openai.com/plugins/build/plugins).
For Git errors, use [Git access](#git-access-https-ssh-and-prerequisites).

### Troubleshooting Antigravity

**Install: plugin or components not discovered.** Run `agy plugin list --json`
and confirm `agents-library` is listed as `"enabled": true` with 10 skills and
8 agents, then start a new Antigravity session. If it is disabled, run
`agy plugin enable agents-library`. If `agy` is missing from `PATH`, install
the Antigravity CLI or place the repository at
`~/.gemini/config/plugins/agents-library/` (global) or
`.agents/plugins/agents-library/` (workspace).

**Update: skills still absent or old.** Pull the clone and rerun
`./install.py --yes`, or run
`agy plugin install https://github.com/cleanunicorn/agents-library` (reinstalling
replaces the existing copy in `~/.gemini/config/plugins/agents-library`). Start
a new session to load the updated skills and agents.

### Troubleshooting opencode

**Install: agents or skills not discovered.** Run `opencode debug skill` in the
intended project to list available skills. Check that the installer succeeded
and files exist in `~/.config/opencode/{agents,skills}/` for a
global install or `.opencode/{agents,skills}/` in the project. These are
[opencode's agent directories](https://opencode.ai/docs/agents/) and
[skill directories](https://opencode.ai/docs/skills/).
Resolve any [installer error](#git-access-https-ssh-and-prerequisites) above,
then restart opencode in the intended project.

**Update: old skills or broken links.** Run `git pull` in the source clone;
for copies, rerun the installer as in [Update](#update).
If you moved/deleted a symlinked clone, `ls -l ~/.config/opencode/skills/` shows
the old targets. Restore the clone or rerun the installer from its new location
with `--force` after inspecting destination customizations. For a fresh
destination, choose `--copy` to avoid dependence on the clone; refresh copies
on later updates.

### Troubleshooting Kilo Code

**Install: global skills not discovered.** This installer targets
`~/.config/kilo/{agents,skills}/`, but current
[Kilo skill documentation](https://kilo.ai/docs/customize/skills) lists
`~/.kilo/skills/` as its global skill directory. Run `kilo debug skill` in the
intended project to list available skills. If your global install is absent
from that listing, use the documented `.kilo/skills/` project path:

```sh
cd /path/to/your/project
/path/to/agents-library/install.py --project --hosts kilo
```

Resolve any [installer error](#git-access-https-ssh-and-prerequisites) above.
Restart the [Kilo CLI](https://kilo.ai/docs/code-with-ai/platforms/cli) in that
project; these instructions target the CLI, not the editor extension.

**Update: old skills or broken links.** Pull the source clone first and refresh
copies using [Update](#update). For a global symlink
install, inspect `ls -l ~/.config/kilo/skills/`: moving/deleting the clone breaks
its links. Restore the clone or rerun the installer from the new clone with
`--force` after inspecting customizations. A project copy avoids dependence on
the clone's location; restart Kilo after refreshing it.

## About the agents

Eight agents, one section each below — the linked file is the full
definition, and every host loads them as subagents.

### Shared Conventions

Each agent file defines only a personality and a purpose — what it cares about,
what it leaves alone, and that it fixes one kind of problem everywhere it
occurs. How to work (orienting, verifying, opening a PR) comes from the host
project's own guide, such as its `AGENTS.md`, and the model's judgement.

### Adapting to a Project

Each agent is written against generic roles. To use one on a specific codebase, give it (or its host project's docs) the concrete details:

- the lint, format, test, and build commands
- the architecture/layering conventions
- the auth and configuration model
- the test layout and naming conventions

The agents are designed to discover most of this themselves, but supplying it up front makes them sharper.

## Architect

🏗️ **[Architect](agents/architect.md)** — Aligns code with the project's established architecture without changing behavior. Use when a layer bypasses its boundary, business code reads the environment directly, a shared helper is duplicated across modules, or equivalent operations return different shapes.

## DeadWood

🌲 **[DeadWood](agents/deadwood.md)** — Removes dead code without changing live behavior. Use for unused imports or variables, commented-out blocks, unreachable branches, orphaned files, stale TODO/FIXME comments, or dead parameters, once nothing references them — dynamic dispatch included.

## DocBot

📝 **[DocBot](agents/docbot.md)** — Fills documentation gaps without changing code. Use when a public function, class, or contract has no doc comment, a module's purpose is not obvious from its name, or a README or architecture note went stale after a change.

## Refactor

🔧 **[Refactor](agents/refactor.md)** — Behavior-preserving micro-refactors. Use to extract duplicated logic into a helper, replace a magic value with a named constant, flatten deep nesting with early returns, rename a vague identifier, or simplify redundant boolean logic. Not for bug fixes.

## Sentinel

🛡️ **[Sentinel](agents/sentinel.md)** — Light security-hygiene fixes without changing business logic. Use for a missing auth guard on a protected endpoint, internal error details reaching clients, a hardcoded secret or config value, missing input validation, or sensitive data in logs. Hygiene only, not vulnerability research.

## TestForge

🧪 **[TestForge](agents/testforge.md)** — Fills test-suite gaps without changing production code. Use to cover an untested error path or edge case, replace a status-only or truthiness assertion with a specific one, share a copy-pasted fixture, or stabilize a flaky test.

## UIDesigner

🖌️ **[UIDesigner](agents/uidesigner.md)** — Visual-design fixes using the project's existing tokens and components. Use for competing primary actions, off-scale spacing or type, contrast below WCAG AA, dark-mode or shadow inconsistencies, or mismatched icons. Interaction states and friction belong to UXPolish.

## UXPolish

🎨 **[UXPolish](agents/uxpolish.md)** — Frontend UX friction fixes without touching backend behavior or API contracts. Use to add a loading, empty, or error state, a confirmation for a destructive action, keyboard handling, an accessibility label, or a clearer button label. Visual-system fixes belong to UIDesigner.

## Maintain the library

### Local checks

Run the repository's local validation before opening a PR:

```sh
bash scripts/check.sh
```

The same command covers all five supported hosts:

| Host | Local coverage |
| --- | --- |
| Claude Code | Plugin/marketplace identity, GitHub source, agent and skill discovery paths, and the intentionally versionless manifest. |
| Codex | Plugin/marketplace identity, local source path, release version, interface metadata, availability policy, and skill discovery. |
| Antigravity | Plugin identity, schema, release version synced with Codex, starter prompts, and installer tests. |
| opencode | Agent/skill symlink targets, stale or missing definitions, and installer tests. |
| Kilo Code | Agent/skill symlink targets, stale or missing definitions, and installer tests (shared with every host via `install.py`, tested by `scripts/test-install.py` against stub host CLIs). |

It also checks shell and manifest JSON syntax, unused Python imports
(`scripts/check-unused-imports.py`), plugin layout
(`scripts/test-plugin-layout.py`), host-sync of the shared definitions
(`scripts/check-host-sync.sh`, tested by `scripts/test-check-host-sync.py`), shared definition names and
required frontmatter fields, context ceilings (descriptions ≤ 60 words, per-file
word ceilings on agent and skill roots), the fix-everywhere contract
(`scripts/test-fix-everywhere.py`), batch-merge-prs' approval contract
(`scripts/test-batch-merge-approval.py`), its conflict pause and resume against
real temporary repositories (`scripts/test-batch-merge-prs.sh`), this README's
table of contents and the
in-page links in README.md and templates/AGENTS.md
(`scripts/test-readme-toc.py`), one slash command per fenced block in every
Markdown file (`scripts/test-paste-blocks.py`), the manager's approval contract
and its pi permission extension (`scripts/test-manager-approval.py`; the
extension cases need `node` and report a skip without it), the manager's
persistent console
(`scripts/test-manager-console.py`), the Herdr prompt-delivery gate
(`scripts/test-herdr-prompt-delivery.py`), the manager's worker watcher against a
stub `herdr` (`scripts/test-manager-watcher.py`), the shared Herdr workspace-rename step
against a stub `herdr` (`scripts/test-rename-herdr-workspace.sh`), the eval runner's
offline transcript parsing, delegation traces, and ablation verdicts
(`scripts/test-run-evals.py`),
and eval cases with `run_evals.py --dry-run`.
The command is local and manual: it starts no model runs, needs no credentials,
and changes no installed plugins. It requires `bash`, Python 3.9+, and the usual
Unix command-line tools.

These are repository packaging checks, not complete host schema validation or
behavioral evals in Claude/Codex. The frontmatter checks cover the library's
existing unquoted keys/names and block descriptions (`description: >-`), not
arbitrary YAML. Required fields must appear exactly once.
When Claude Code or Antigravity is installed, their manifest checks can also be run explicitly:

```sh
claude plugin validate .claude-plugin/plugin.json
claude plugin validate .claude-plugin/marketplace.json
agy plugin validate --strict .
```

The missing-version warning for Claude is intentional; Codex and Antigravity
share the release version (kept in sync by `scripts/release-version.sh`).
`claude plugin validate .` selects the marketplace in this repository,
so it must not be treated as validation of every skill and agent. The local gate
does not require any of these CLIs or depend on their user-specific plugin caches.

### Figures

The manager diagram and the per-skill figures in `docs/assets/` are drawn by
`scripts/render-diagrams.py` and rendered with headless Chrome. Edit the text
or layout there and run `python3 scripts/render-diagrams.py` (or pass a name,
such as `manager`, to redraw one); commit the regenerated PNGs.

### Skill Evals

Every skill ships an eval suite (`skills/<name>/evals/cases.json`) — at least
10 outcome-based cases each, including cross-triggering negatives that must
route to a *different* skill — executed by [`run_evals.py`](run_evals.py) at the repo
root. Each trial runs the prompt through a real agent in a fresh temporary
workspace (fixtures include fake `gh` shims, so no network is needed) and
grades outcomes, not whether the skill loaded. The runner also supports
ablation (`--ablation`) to flag retirement candidates: skills whose positive
cases the bare model passes at or above a 90% pass-rate floor without the skill
loaded. Incomplete, low-scoring, or error-ridden comparisons are reported as
inconclusive rather than recommending retirement. The temporary workspace does
not restrict filesystem access; see the eval guide for the limits of this
separation.

Evals are **manual-only** — never wired to CI or git hooks. Start with
`python3 run_evals.py --dry-run`; see [docs/evals.md](docs/evals.md) for the
full guide and cost notes.

### Releasing

Releases are cut **automatically when a PR merges to main**, sized by the
Conventional-Commit prefix of the PR title
([.github/workflows/auto-release.yml](.github/workflows/auto-release.yml)).
The title format is enforced by a CI check
([.github/workflows/pr-title.yml](.github/workflows/pr-title.yml)) because the
title drives the version bump:

| PR title | Release |
| --- | --- |
| `feat!: …` (any `type!:`) | major |
| `feat: …` | minor |
| `fix: …`, `perf: …`, `refactor: …` | patch |
| anything else (`chore:`, `docs:`, free-form, `[skip release]`) | none |

The workflow bumps the version in `.codex-plugin/plugin.json` and
`.antigravity-plugin/plugin.json`, commits
`release: vX.Y.Z` to main, tags it, and creates the GitHub release with
generated notes. `scripts/release-version.sh` records the triggering merge SHA
in the release commit; retries reuse that version, including after later
releases. Version commits and tags publish atomically; the workflow makes
three publication attempts before reporting failure if another release
advances main. Offline recovery tests run in the local gate (`python3 scripts/test-release-version.py`).
**Those release notes are the changelog** — there is no
`CHANGELOG.md` to update. The Claude Code plugin stays versioned by commit SHA
rather than by release tag, so both tools track `main` — see
[Update](#update) for how an installed
copy picks it up.

The skill evals are **not** part of any workflow — they spawn real agent runs
and stay manual-only (`python3 run_evals.py`, see [docs/evals.md](docs/evals.md)).
