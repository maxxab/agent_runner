# Agent runner: handoff for future maintainers

Updated: 4 December 2026. This is the starting point for an agent asked to change
or improve agent_runner. It summarizes the current implementation and links to
the detailed contracts and evidence. Recheck the working tree and current user
instructions before acting; this document does not grant operational permission.

## 1. Current state

**Owner-selected revision, 1 December:** direct assignment
`UA-RNR-OWNER-ISSUES-20261201-01` supersedes the next-work direction below.
The owner approved the [stateless design](superpowers/specs/2026-12-01-owner-selected-issues-design.md)
and [implementation plan](superpowers/plans/2026-12-01-owner-selected-issues.md),
explicitly rejected even minimal new safety persistence, and accepted stateless
execution without a cross-restart crash/replay guard. Current source adds fresh `issues` and `work`, owner selection and current evidence.
Terminal approvals apply to the optional supervised workflow.
Public stateful init/run are retired; old status/reconcile and protected evidence
remain preserved for explicit recovery. The 30 November enrollment-update
proposal is superseded and remains unimplemented. See the
[source verification record](releases/2026-12-01-owner-selected-stateless-source.md)
for the exact wheel, regression results and the User Admin trial outcome.
The current chat path requires an issue number or explicit priority selection
and lets the ephemeral agent derive and report its tests without terminal
prompts. The earlier candidate read the live issue and authenticated with Codex.
The first run failed with a clean checkout. A separately approved diagnostic
run completed and passed the required check. The owner accepted the trial
result on 1 December 2026. The 0.1.0rc4 chat workflow also passed
a live disposable User Admin trial. Issue #5 was closed as completed.

| Item | Verified state at this handoff |
| --- | --- |
| Repository | `/home/faris/agent_runner`, [maxxab/agent_runner](https://github.com/maxxab/agent_runner) |
| Branch | Existing `main`; no branches, worktrees or force pushes under current project rules |
| Baseline before the stateless changes | Local HEAD and remote `main` both observed at `65d5f7813a415168e580d4e53f3f220aa3e16c8c` on 1 December |
| Package | `maxxab-agent-runner==0.1.0rc8`, published through Trusted Publishing with standalone setup |
| Historical release | Stateful supervised v0.1: one approved task, foreground operator, ordered checks, result report and manual review |
| Autonomous release | Deferred to v0.2; original G1–G6 work and five operational gates remain open |
| Current workflow | Fresh, stateless owner-selected work. See the source verification record above. |

## 2. Read these first

1. [Project rules](../AGENTS.md), canonical
   [POLICY.md](/home/faris/development-standards/POLICY.md), and the single canonical
   [agent-runner skill](../automation/skills/agent-runner/SKILL.md).
2. [Owner guide](project-owner.md): installation, configuration, opt-in, execution
   and recovery. [Test walkthrough](supervised-test-walkthrough.md): simple examples
   and how an operator decides whether a task succeeded.
3. [Architecture](architecture.md): current components and execution sequence,
   followed by historical stateful lifecycle and recovery diagrams.
4. [Candidate evidence](releases/2026-12-01-owner-selected-stateless-source.md) and
   [historical release evidence](releases/2026-11-25-supervised-first-release.md):
   artifact identities, verification results, live trials and their limits.
   See the [0.1.0rc8 release record](releases/2026-12-04-rc8.md) and
   [PyPI release runbook](releases/README.md) for the current package.
5. [Requirements index](requirements.md): supervised RNR-SUP-01–06 and retained
   original RNR-AC/RNR-D00 requirements.
6. [Detailed development history](handoffs/2026-11-24-windows-visible-progress.md):
   read the section relevant to the selected change, including later corrections.
   The [extraction handoff](handoffs/2026-11-19-extraction.md) explains provenance;
   its early status and next actions are historical.

The shared development policy lives in development-standards. The runner
package owns the agent-runner skill source and installs it for consumers
with `setup`. Issue #10 records the shared catalog and discovery migration,
host verification, and local candidate status. [Implementation and verification](https://github.com/maxxab/agent_runner/issues/10#issuecomment-7396967318).

## 3. Current command boundaries

The skill uses `issues --from-chat` to list issues. The owner names an issue
or instructs the chat to follow priority order. The chat supplies that choice
to `work --from-chat`. The runner reviews the latest five first-parent
commits at local HEAD. The child derives and reports checks. This path needs
no routine terminal approval and records no workflow state. The parent chat
reviews accepted work, makes any verified local commit, and posts the issue
follow-up as described in the [owner guide](project-owner.md). Operators can
still choose the terminal-supervised path with a fixed checks file.
See the [current walkthrough](supervised-test-walkthrough.md).

`doctor` and offline `preview` are pinned-enrollment diagnostics.
`supervised-status` and `supervised-reconcile` only handle legacy recovery.
The updated CLI refuses `supervised-init` and `supervised-run`, and
`preview --live` is disabled. The historical release record documents its
qualified stateful artifact and host prerequisites.

## 4. Implementation map

| Location | What to change here |
| --- | --- |
| [automation/cli.py](../automation/cli.py), [__main__.py](../automation/__main__.py) | CLI parsing, terminal/approval checks, reports and exit codes; console entry is `automation.cli:main` |
| [automation/fresh_github.py](../automation/fresh_github.py) | Bounded authenticated GitHub reads and current priority/dependency evidence |
| [automation/fresh_work.py](../automation/fresh_work.py) | Stateless selection, in-memory review, launch rechecks and terminal results |
| [automation/config.py](../automation/config.py) | Read committed config/documents and validate private enrollment against repository, host, revision and config digest |
| [automation/supervised_inputs.py](../automation/supervised_inputs.py) | Capture task/checks/checkout/executable/environment, validate exact required check names and recheck captured inputs |
| [automation/supervised_run.py](../automation/supervised_run.py) | One Codex invocation, ordered fixed argv checks, timeouts, workspace observations and result delivery notification |
| [automation/supervised_state.py](../automation/supervised_state.py) | Repository registration, enrollment binding, state identity, lock, attempt guard, durable records, clearance and reconciliation |
| [automation/supervised_observer.py](../automation/supervised_observer.py) | Linux ptrace observer, retained lock and clearance after actual foreground exit; no task execution or descendant containment |
| [automation/selection.py](../automation/selection.py), [contracts.py](../automation/contracts.py) | Advisory selection and validation contracts |
| `automation/control*.py`, `automation/live*.py`, `automation/native/` | Original stronger runtime and its contracts; partly implemented, not accepted for autonomous operation |
| [tests/](../tests), [scripts/check_installation.py](../scripts/check_installation.py) | Failure/regression tests, disposable installed-package checks and packaged native compilation |
| [pyproject.toml](../pyproject.toml) | Python requirement, pinned build backend, package version, CLI entry point and packaged native resources |

Keep existing `automation` and `tools` import names and flat native source paths:
they are covered by installation and frozen-source contracts. Deferred code is
not automatically dead code. Do not remove it just because supervised v0.1 does
not call it.

## 5. Historical stateful trace for recovery work

1. CLI requires a foreground terminal and obtains inspection approval where needed.
2. `load_context` validates the enrolled committed config, documents and host.
3. Input capture checks the clean enrolled checkout, origin, task, checks,
   selected executable and allowed environment. Model and effort, when supplied,
   must be supplied together; requested settings need confirmation in CLI logs.
4. Operator approves the captured run summary. State opens under the existing
   registration and exclusive repository lock; the observer starts.
5. Captured inputs are rechecked, a durable attempt is recorded, and the runner
   rechecks again before launch. Changed inputs refuse launch.
6. Codex runs once. On exit 0, required checks run in configured order; the first
   failure stops later checks. Uncertain execution retains the attempt block.
7. The runner observes HEAD/index/worktree/ignored output and saves the result.
   CLI writes and flushes the complete report before notifying the observer.
8. After normal foreground exit the observer attempts matching clearance.
   `unknown`/unresolved outcomes require manual inspection and explicit reconciliation.

`completed` means the commands passed. `review_required` remains true.
`ready` means the state gate permits an attempt; it does not accept changes,
approve another run or prove outside effects are absent. Historical `pending`
data may still name a cleared attempt. A brief post-exit lock can be normal;
persistent locks and malformed/missing state need investigation.

## 6. State and artifacts that must survive changes

- Consumer configuration is committed at `.agent-runner/automation.json`.
  Installation is project-local at `.agent-runner/venv`; never use editable
  installs or `PYTHONPATH` as evidence that an installed package works.
- Private enrollment is outside Git, owner-controlled, mode 0600. It pins a full
  approved revision, config digest, repository and host. Never borrow it from
  another project or automatically create approval grants.
- Fixed supervised registration/state is outside the checkout under
  `/home/faris/.local/state/agent-runner/supervised-v1` on this installation.
  Keep registration, state identity, locks, guards, attempts, logs and clearances.
  Never delete/reinitialize them to get past a failed or uncertain run.
- Protected release evidence is under
  `/home/faris/.local/state/agent-runner/release-admission-20261119/`.
  Earlier original-runtime evidence also remains under
  `/home/faris/.local/state/development-standards/runner-receiver-guard-20261117/`.
  Preserve stores, consumed records and resources there; do not put private
  runtime records, raw logs or credentials into Git.

The reviewed corrected wheel is:

```text
/home/faris/.local/state/agent-runner/release-admission-20261119/supervised-model-fix-20261125/wheel/agent_runner-0.1.0.dev0-py3-none-any.whl
SHA256: 1c2306d43d4d741539a942c00d97022fc1d2d804509d9db022e3b9c289362cb7
```

Different wheels have the same development version. Identify them by digest.
Old local `dist/` builds predating supervised implementation were removed; build
afresh for source packaging checks and retain the qualified artifact separately.

## 7. Historical stateful verification

The release record reports a final default suite of **1,562 tests, OK with seven
skips**, independent source review, offline wheel inspection and isolated installed
import/help/parser checks. These are historical results for the recorded source,
not tests rerun for this handoff. Skips do not prove the skipped capabilities.

Synthetic live qualification passed on the recorded Linux/WSL2 host. A later,
separately authorized User Admin task also passed: Codex exit 0, 67 project tests,
21 link targets and post-exit `ready`; CLI reported Sol/Medium/openai. Only two
approved documentation files changed. Account/cost/external effects were not
independently audited. Hosted CI status has not been checked for this handoff.

The final User Admin receipt is
`release-admission-20261119/user-admin-first-use-complete-stop-20261126.json`
under the protected state root. The accepted trial edits were left uncommitted
in `/home/faris/.local/share/agent-runner-trials/user-admin-20261125` at enrolled
base `7927a1777849e81d9b0e1a9c13cb03003054d633`. That receipt describes the state
then; recheck it before any new operation. Preserve the authoritative
`/home/faris/user_admin` checkout and its unrelated work. The one-run approval
was consumed, and accepting a trial did not authorize another run or publication.

## 8. Historical enrollment and deferred autonomous work

Legacy registration remains bound to its original enrolled revision for recovery.
Fresh work reviews the current HEAD without opening legacy enrollment or state.
The [archived enrollment-update proposal](superpowers/specs/2026-11-30-supervised-enrollment-update-design.md)
records why the former workflow could not advance to a new revision.

For original autonomous work, use the
[admission contract](superpowers/plans/2026-11-19-persistent-admission-contract.md)
and [requirements index](requirements.md). The five original gates cover complete
runtime profile/membership; real private entry/session/workload; independent
keeper/containment/recovery; immutable startup closure; and actual integrated
success/failure/recovery. All remain open. Preserve the unconditional native
abandon/exit-125 fence. Mock tests, compile-only checks and `STORE_READY_ONLY` are
not operational acceptance. Production validation has never run.

## 9. How to make the next change

1. Read the rules and verify HEAD, working/index changes, current writer ownership
   and the selected task. Preserve unrelated edits, especially the untracked proposal.
   Old chat/agent IDs in history are historical; use saved evidence. Keep RNR-D00
   identifiers and naming history; numeric Main ownership and next Issue Lead
   counter remain UNKNOWN unless independently established, never reset them.
2. Identify the actual requested outcome and choose the smallest reliable change.
   Do not reopen deferred work or add abstractions, protocols or dependencies
   without a demonstrated need. Apply the shared development-document workflow;
   reuse accepted requirements/designs and select the relevant implementation issue
   when one exists. Local RNR labels are not invented GitHub issue numbers.
3. Trace the affected flow and failure cases before choosing tests. For executable
   changes, reproduce the problem, add meaningful coverage and obtain the required
   review. State-format/observer changes need crash, lock, identity, report-delivery
   and recovery coverage, not just the happy path.
4. Run focused checks first; expand only as the changed boundary requires. Do not
   rerun an unchanged expensive qualification or real provider call by default.
5. Report what changed, verification results, skips and limits. Update the owner
   guide/architecture/release evidence when behavior or artifact identity changes.
   Follow authorized Conventional Commits and deterministic changelog checks.
   Commit/push/publish/deployment need the task's actual authorization.

From `/home/faris/agent_runner`, after reviewing the affected flow:

```sh
# Focused supervised regression group; uses disposable fixtures, not a provider run.
python3 -m unittest discover -s tests -p 'test_automation_supervised*.py' -v
# Broader source verification when warranted by the change.
python3 -m unittest discover -s tests -v
# Packaging boundary: Python >=3.12, uv and required compiler tools must exist.
uv build
python3 scripts/check_installation.py dist/maxxab_agent_runner-0.1.0rc8-py3-none-any.whl
# For documentation changes, check content, links/fences and whitespace.
git diff --check
```

The installation script creates disposable consumer environments and compiles
packaged native resources; this does not authorize actual native activation.
CI definitions are [package.yml](../.github/workflows/package.yml) and
[development-standards.yml](../.github/workflows/development-standards.yml).
For authorized commits, run staged checks, generate/review the changelog and
validate the explicit new range with `.development-standards/standards.py`.

Use [TROUBLESHOOTING.md](../TROUBLESHOOTING.md) for critical incident history.
No enrollment, provider call, state migration, native qualification, service
activation, publication or new project adoption is authorized merely by reading
this handoff. If a relevant retained rule blocks a requested change, apply the
policy's restriction-confirmation procedure to that specific action.
