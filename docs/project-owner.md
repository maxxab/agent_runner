# Project-owner installation, fresh work and recovery

The `maxxab-agent-runner` release `0.1.0` includes the
chat-started workflow, standalone setup, and the bundled Codex skill.
The [release evidence](releases/2026-12-01-owner-selected-stateless-source.md)
records the live `0.1.0rc4` chat trial and the model-selection changes in
`0.1.0rc5`.

## Start work from chat

In an opted-in project, tell the chat to read the agent-runner skill and resume
work. If the runner has not been installed, follow [Install and configure the
selected project](#install-and-configure-the-selected-project) first.
See the [workflow sequence](architecture.md#sequence-from-issue-selection-to-handoff)
for the handoffs between the parent chat, runner, Codex child and GitHub.

```sh
RUNNER="$PROJECT/.agent-runner/venv/bin/agent-runner"
"$RUNNER" issues --project "$PROJECT" --from-chat
"$RUNNER" work --project "$PROJECT" --from-chat --issue "$ISSUE" --chat-model "$CHAT_MODEL"
```

The chat uses the absolute Git root as `PROJECT` and supplies the selected
issue number and effective model. It lists current issues and waits for your
choice. Name an issue number
or say “as per priority.” If you give the choice up front, the chat can
continue directly.

Priority mode uses the repository's configured GitHub issue labels. It picks
the highest-priority eligible issue with exactly one matching priority label.
If priority mode finds no eligible issue, tell the chat which issue number to
use. For future automatic ordering, review the
[committed selection configuration](#committed-configuration-and-optional-supervised-checks).

The agent reviews the issue, the plan and the latest five first-parent commits
starting at local HEAD. It chooses and runs the applicable project checks.
It may show a short list before testing and reports the checks and their
results with its final summary. Routine work requires no terminal inputs or
checks file. Work requires a clean checkout. If edits remain from an earlier
run, review and resolve them before starting another run. The chat asks for
your decision if consequential requirements,
scope or earlier effects cannot be resolved from current evidence. If HEAD,
origin or checkout identity changes during execution, the runner reports an
unknown outcome for inspection.

The chat reads its effective model identifier from trusted runtime metadata and
passes it as `--chat-model`. A different model explicitly requested by the
owner is passed as `--model` and takes precedence. The runner stops if neither
identifier is supplied. If the chat cannot determine its model, it asks for the
exact model instead of using a local default. The selected model is included
in the runner output. An unsupported model fails without a fallback.

`agent_finished` means the ephemeral process exited successfully. Read its
test results and any blocker before treating the work as complete.

### Local commits after verification

After the runner exits, the parent chat reviews the changes against the issue
and commits completed work locally when its required checks pass. Selecting an
issue authorizes this routine commit within project rules. The parent stages
only verified changes for the issue and may commit independent, verified changes
separately. Dependent changes are verified and committed together. If checks
fail or cannot run, the outcome is still uncertain, or you asked to keep the
edits uncommitted, the parent preserves the affected edits and reports their
status. With no changes, it skips the commit. Pushing requires your authorization.

### GitHub chat references and follow-up

The parent chat records its verified `Codex chat ID` on the selected issue.
The first reference goes under **References** in the issue body when editable.
A different parent chat adds a short start comment with its own ID when it
takes over. The same chat can resume without duplicating its reference.
For priority work, the chat uses the runner's actual selection. For both
named and priority work, it waits for confirmed child startup before writing.
If the attempt stops first, the outcome comment can carry the new reference.
Later chats can use the IDs to read relevant prior turns where access permits.

The parent posts progress comments as significant work, decisions, blockers,
or test results occur. It posts one outcome comment when an attempt finishes
or stops. The comment records the outcome, main changes,
checks that passed, failed or were skipped, and any remaining blocker or next
step. It includes the commit hash and whether it is local or confirmed pushed,
or explains any edits left uncommitted. If the outcome is uncertain, the
comment says so. If the chat cannot post or verify delivery, it reports that
in chat. Before closing an issue, the parent must post and verify a final
summary covering acceptance criteria, test results, documentation, related
pull requests and outstanding work. Closure requires separate authorization.
GitHub writes come from the parent chat. The runner's GitHub adapter uses
read-only requests. See the bundled
[progress-update rules](../automation/skills/agent-runner/SKILL.md#github-issue-progress-updates).

## Install and configure the selected project

Use an opted-in trusted Git project on Linux or WSL2 with Python 3.12 or newer,
Git and uv. Live work also needs `gh` and a `codex` CLI that supports ephemeral
mode and the required memory controls. Setup leaves the runner idle. Fresh
work uses the committed configuration directly.

Review and commit `.agent-runner/automation.json` with the existing schema and
its declared instruction documents. Repository and host must match this project;
required_checks identifies project verification by name. A checks JSON is needed only for terminal-supervised work.
The current HEAD is reviewed anew each time. The old enrollment's revision,
issue approvals and accepted_dependencies are not loaded by issues/work.

### GitHub authentication

Use an existing `GH_TOKEN` or `GITHUB_TOKEN`, or sign in to GitHub CLI:

```sh
gh auth login --hostname github.com --web --skip-ssh-key
```

To supply a file containing a literal `GH_TOKEN` assignment, add
`--github-env-file PATH` to both `issues` and `work`. This overrides inherited
tokens. Codex capability checks and task execution receive neither token.
Existing hosts may also have the legacy shared environment-file fallback.

Keep token values out of chat, command arguments and project files. GitHub
failures and incomplete evidence have no cached fallback.

### Install in the project environment

Set `PROJECT` to the absolute Git root and `RELEASE` to a reviewed published
version with setup support, such as `0.1.0`.
See the [PyPI release](https://pypi.org/project/maxxab-agent-runner/0.1.0/).
Add `.agent-runner/venv/`, `.agent-runner/logs/` and `.agent-runner/state/`
to the project's Git ignore rules before staging runner configuration.

```sh
uvx --from "maxxab-agent-runner==$RELEASE" agent-runner setup --project "$PROJECT"
```

Setup creates or reuses `$PROJECT/.agent-runner/venv`, verifies the installed
release and registers the bundled skill at `~/.agents/skills/agent-runner/SKILL.md`.
It preserves an identical copy and reports a conflict if it finds different
content or a symlink. The user copy survives removal of a project venv or the uvx
cache. Open a fresh Codex session to discover the skill.

For offline verification, set `WHEEL` to the absolute path of a reviewed local
wheel and use it for both the bootstrap and the project install:

```sh
uvx --offline --from "$WHEEL" agent-runner setup --project "$PROJECT" --wheel "$WHEEL"
```

Plain pip installation remains available. Create the project venv if absent,
then install the selected release with `uv pip install --python
"$PROJECT/.agent-runner/venv/bin/python" "maxxab-agent-runner==$RELEASE"`.
This installs the CLI. Use setup to register the user skill.

### Committed configuration and optional supervised checks

Review the project's committed `.agent-runner/automation.json`. The configuration
names the repository, host, instruction documents, required check names, readiness
labels and priority labels in descending order. The schema retains the advisory
fields `approvers` and `max_candidates` for compatibility.

```json
{"schema_version":1,"repository":"owner/project","target_branch":"main",
 "runner_host":"actual-hostname","approvers":["maintainer"],
 "documents":["docs/prd.md"],"required_checks":["unit"],
 "selection":{"labels":["ready"],"priorities":["high","normal"],"max_candidates":1}}
```

The checkout's single `origin` must match the GitHub repository in the
configuration. The separate checks file contains argv arrays in the existing
schema. For a project with a single check named `unit`:

```json
{"schema_version":1,"codex_timeout_seconds":900,"check_timeout_seconds":300,
 "checks":{"unit":["python3","-m","unittest","discover","-s","tests"]}}
```

Each timeout must be an integer from 1 to 86400 seconds. The checks file is limited to 131072 bytes and must be an operator-owned
regular file without group or other write permissions. A final-component symlink
is rejected.
When a project requires a particular model and reasoning level, add both
`"codex_model":"gpt-6.1-sol"` and `"codex_reasoning_effort":"medium"` to the
top level of the checks JSON, replacing those example values with the project's selection.
The two fields must be supplied together. Supported effort names are `low`,
`medium`, `high`, `xhigh`, `max` and `ultra`; the actual selected model/client
may support fewer. The approval summary and final report identify these as
requested settings. The runner passes them explicitly to the CLI, without
selecting a provider, retrying or supplying a fallback. Availability and actual
effective settings still require checking the selected CLI's output. Omit both
fields to retain the CLI's existing configuration defaults.
The runner uses the selected `codex` executable and an explicit environment
allowlist: `PATH`, `HOME`, `CODEX_HOME`, `LANG`, `LC_ALL`, `TERM`,
`XDG_CONFIG_HOME`, `XDG_CACHE_HOME` and `TMPDIR` when present. It does not copy
other variables such as `OPENAI_API_KEY`, parse account credentials, or guarantee
that the selected CLI's sign-in works with this environment. Verify the chosen
CLI version, configuration and sandbox behavior during qualification.

## Optional terminal-supervised workflow

Use actual absolute paths for these placeholders:

```sh
RUNNER="$PROJECT/.agent-runner/venv/bin/agent-runner"
"$RUNNER" issues --project "$PROJECT"
"$RUNNER" work --project "$PROJECT" --checks "$CHECKS"
# Optional explicit source paths for review:
"$RUNNER" work --project "$PROJECT" --checks "$CHECKS" --related-path docs/prd.md
```

These terminal-supervised forms require a foreground terminal and exact
`APPROVE` for trusted Git
inspection and authenticated read opt-in. Git inspection may run project filters.
`issues` lists and stops; `work` refreshes the list and prompts for one issue
number or the word `priority`. Priority selection uses the order of the
configured labels, highest first, skips blocked, unknown and ambiguous rows, and
checks native dependencies in priority order, using the lowest issue number first when priorities tie. If the bounded priority scan cannot finish, select an issue number manually. The runner shows its choice
before review. Blank or invalid input cancels. No default is selected. An issue
label never approves execution.

After reviewing the displayed issue/comments/dependencies, linked documents,
source/history, current commit and changes, identify any required unavailable
instruction or unresolved acceptance decision. Enter `NONE` only when none is
unresolved, including human acceptance of completed prerequisites. Unavailable
native dependencies, open/non-completed/out-of-scope blockers, missing required
readiness labels and a dirty checkout refuse execution. Current changes are
shown for review and preserved; the runner creates no checkout and resets none.
Explicit --related-path selects bounded text for inspection, including untracked
text, with no symlink following. Other untracked paths are listed, not read.

GitHub blob links resolve automatically only when pinned to the reviewed local HEAD. Review any branch, tag or other revision link separately. Automatic link review covers direct links in the issue, its comments and configured documents. Use explicit source paths for additional required material.

Next approve the responsibility statement: you have checked earlier interrupted
work and excluded older/concurrent runners; required acceptance/instructions are
established; project rules requiring workflow memory/checkpoints are overridden
only for this invocation. Higher-priority conflicts still stop the task. Finally,
review the concrete task, current commit, check argv/order, timeouts, executable
and optional requested model/effort, then separately type `APPROVE` to execute.
Any decline starts no task. Changed reviewed inputs require fresh review.

One fresh Codex invocation uses `--ephemeral` and disables its memories and
external_agent_memory_import features. Unsupported controls refuse the task.
The existing checks-file format, optional model/effort pair and explicit child
environment allowlist remain applicable. The runner then runs required fixed
argv checks in declared order only after Codex exit 0 and stops on first failure.
It streams child output and final checkout observations to the terminal. Exit 0
means commands passed, 2 means refusal/failure, 3 means observed uncertainty.
You still inspect and accept the actual changes yourself.

## No workflow persistence: important operating limit

The owner explicitly requires **zero new runner workflow persistence** and has
accepted the loss of a durable crash/replay guard. The new flow writes no issue
selection, task progress, approval, attempt, logs, snapshot, diff report or resume
packet. It does not read old runner state to choose work or approve an attempt.
The Linux abstract socket prevents another new-mode runner for this account and
repository in the same host/network namespace while held; it creates no file.
It does not exclude older binaries, other hosts or surviving descendants.

After a timeout, interruption, missing report or crash, inspect the checkout,
processes and possible external effects before attempting the task again. There
is no saved unresolved-attempt block, consumed-approval history or status command
for new stateless work. A new invocation cannot know what the old one did.
No automatic retry occurs. The old supervised-status is not the new run's status.

The contract is no **runner workflow** records and no Codex session resume/memory
use. Project edits, committed configuration and existing authentication remain.
Trusted Codex/project programs, tools, caches, the OS and providers may write or
retain data; --ephemeral does not prove their absence or provider-side zero
retention. No containment, spending cap or complete descendant-stop guarantee
is added. Selected-CLI qualification remains necessary before release claims.

## Recover historical state

The updated CLI retains `supervised-status` and `supervised-reconcile` for
attempt records created by the [historical stateful release](releases/2026-11-25-supervised-first-release.md).
Use the original project and private enrollment. Inspect the historical checkout,
processes and possible external effects before recording a decision.

```sh
RUNNER="$PROJECT/.agent-runner/venv/bin/agent-runner"
"$RUNNER" supervised-status --project "$PROJECT" --enrollment "$ENROLLMENT"
"$RUNNER" supervised-reconcile --project "$PROJECT" --enrollment "$ENROLLMENT" --attempt "$ATTEMPT" --note "$NOTE"
```

Status is read-only. Reconciliation requires foreground approval and records
the owner's decision. Keep registrations, logs, consumed records and unresolved
evidence in their original protected locations. The updated CLI refuses
`supervised-init` and `supervised-run`.

`doctor` and offline `preview` remain pinned-enrollment diagnostics. See
[automation contracts](automation.md) for their schema. Consult
[troubleshooting](../TROUBLESHOOTING.md) for historical incidents.

## Update or uninstall

For an update, pin the reviewed replacement version in the install command.
For a same-version replacement use `--reinstall-package maxxab-agent-runner`.
Verify the isolated import and installed `issues --help` and `work --help`.

If setup reports a conflict with an existing skill, compare that file with the
bundled skill in the reviewed replacement. When ready to use the replacement,
move the existing file to a backup location outside skill discovery and rerun
setup. A conflict stops setup before the project environment is updated.

An existing local runner wheel used the distribution name `agent-runner`.
Before migration, identify that exact owner-installed wheel in the project
venv, verify its digest against the release evidence, and keep it for recovery.
Download the new wheel from PyPI and verify its release digest before removing
the verified legacy installation. In the same idle project venv, uninstall
`agent-runner` and then install the downloaded wheel. The two distributions
share CLI and Python files. If installation fails, remove any partial
`maxxab-agent-runner` installation and reinstall the reviewed legacy wheel.
Use `maxxab-agent-runner` for PyPI installs. PyPI's `agent-runner` belongs to
another project.

Use `uv pip uninstall --python "$PROJECT/.agent-runner/venv/bin/python" maxxab-agent-runner`
to remove the distribution while retaining the project's configuration and
historical recovery evidence.
