# Owner-selected stateless work implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans
> task by task. Main is the sole writer; independent agents are read-only.

**Goal:** Refresh GitHub issues, let the owner select and review one, then run
one separately approved task without retaining workflow memory.

**Architecture:** Reuse bounded GitHub parsing, committed configuration,
input validation and the single-invocation process helper. Add a foreground
stateless coordinator with an in-memory review and Linux abstract socket.
Keep legacy state readers/reconciliation separate; never migrate state.

**Tech stack:** Python >=3.12 standard library, Git, installed authenticated
GitHub CLI and selected Codex CLI on the qualified Linux/WSL2 host.

**Spec:** [owner-approved design](../specs/2026-12-01-owner-selected-issues-design.md).
**Assignment:** UA-RNR-OWNER-ISSUES-20261201-01, direct owner instruction.
**Execution:** Main writes on existing main; fresh independent review at the
end. No implementation delegation, new branch/worktree, commit or push.

## Global constraints

- No new workflow files, logs, snapshots, approvals, attempts, results or memory.
- Preserve all existing protected state; new work never reads it as assignment.
- Zero cross-restart replay/uncertainty guarantee, explicitly accepted by owner.
- No new Python runtime dependencies, automatic retry, scheduler or migration.
- No provider run, live-state change, enrollment, activation or publication.
- Preserve disabled native/advisory production paths and original release gates.
- Source/fixture coverage cannot establish live GitHub or provider acceptance.

## Review focus

1. Partial GitHub data must never appear complete or ready (Task 1).
2. Priority applies only on explicit owner request. Issue text and priority labels confer no launch approval (Tasks 1–3).
3. Changed comments/dependencies/local inputs after approval fence launch (Task 2).
4. Old-mode state and concurrent binaries cannot silently establish safety (Tasks 2–3).
5. Session flags are requested behavior, not proof of external zero retention
   (Tasks 2–3; actual selected-CLI qualification remains a release gate).

## Task 1: Real bounded GitHub GET and current evidence

**Files:** create automation/fresh_github.py and
tests/test_automation_fresh_github.py; reuse automation/github.py.
**Interfaces:** `GitHub(repository).get(path) -> Response`,
`list_issues(repository, get, priorities, readiness_labels) -> list[dict]`,
`issue_context(repository, number, get) -> dict`.

- [x] Write fixtures for open issue pagination, PR exclusion, number/title,
  unknown and ambiguous label priority, readiness/blocker unknowns, selected
  issue/comments/native dependencies, closed issue refusal and scope validation.
- [x] Add a fake executable gh transport fixture proving fixed GET/hostname,
  bounded headers/body/time, no shell, no credential extraction, pagination cap,
  denied/partial/malformed response refusal and sanitized errors. Assert no disk
  logs or persistent caches are requested. Run the module and record RED.
- [x] Implement fixed allowlisted gh GET routes, response normalization and
  existing `_pages` reuse. Bound each response at 1 MiB, each collection at ten
  100-item pages and each command at ten seconds. Show unavailable evidence
  explicitly; never treat access denial as an empty dependency list.
- [x] Run `python3 -B -m unittest discover -s tests -p test_automation_fresh_github.py -v`
  and record the actual result. No real GitHub request is needed for this fixture.

## Task 2: Stateless owner review and one execution

**Files:** modify automation/config.py to reuse parsing without a pinned
enrollment; create automation/fresh_work.py and tests/test_automation_fresh_work.py.
**Interfaces:** `load_current_context(project, host_id=...) -> Context` validates
current HEAD/config/documents with empty historical approvals/dependencies;
`review(project, checks, issue, get, related_paths=...) -> Review` captures only
memory; `recheck(review, get)` refuses changed semantic remote/local inputs;
`work(args) -> (report, exit_code)` coordinates terminal interaction and launch.
Use existing check/origin/executable validators and `_invoke` for children.

- [x] Write and run failing disposable-repository fixtures for current HEAD
  replacing pinned enrollment, evidence gathering from issue/comments/docs and
  current index/tracked/untracked/ignored changes, safe selected source paths,
  linked local/GitHub documents and explicit unresolved-link decisions.
- [x] Test the latest five first-parent commits starting at the reviewed HEAD, bounded
  diffs, and no fabricated completion assessment.
- [x] Test fresh listing every invocation, explicit issue number, separate
  acceptance/prior-run/memory-rule attestation and final APPROVE, decline/EOF/
  nonterminal refusal, dirty checkout inspection with execution refusal.
- [x] Test changes to issue/comments/dependencies/docs/config/checks/HEAD/index/
  worktree/executable after review, including immediately before launch, cause
  no child launch. Unknown dependencies and open blockers refuse execution.
- [x] Implement the fresh context/review and comparisons with bounded text,
  safe committed blobs and terminal evidence. No saved accepted dependencies.
  Owner assesses current evidence before approval; Codex reassesses before edits.
- [x] Test and implement abstract socket exclusion by UID/repository across
  checkout paths, clean release, no filesystem entry, and explicit limitation
  to new-mode runners in the same host/network namespace.
- [x] Test one fake Codex invocation with --ephemeral and disabled memory
  features, selected model/effort, anonymous prompt input and terminal output;
  required checks run once in declared order only after exit 0. Test unsupported
  CLI flags, failures, timeout/UNKNOWN, interruption and changed final checkout.
- [x] Assert no new workflow state/log/snapshot/result files and no legacy
  state access, including across successive selections and uncertain outcomes.
  Inspect source flow before running focused tests; record results and limits.

## Task 3: CLI integration, owner instructions and verification

**Files:** automation/cli.py, tests/test_automation_fresh_cli.py,
tests/test_automation_supervised_cli.py, tests/test_automation_cli.py as needed,
README.md, docs/requirements.md, docs/automation.md, docs/project-owner.md,
docs/supervised-test-walkthrough.md, docs/architecture.md, maintainer handoff
and this plan. Preserve all unrelated preexisting content.

- [x] Add/run failing parser/integration fixtures for issues/work and optional
  repeated --related-path, no remembered issue/task/approval/state options,
  complete selection-to-review-to-fake-execution flow, and report delivery.
- [x] Implement CLI routing. Refuse legacy supervised-init/run with an accurate
  replacement message; preserve legacy status/reconcile for explicit recovery
  and leave underlying historical state contracts/tests intact. Update changed
  CLI tests to exercise the intentional retirement rather than expect a new run.
- [x] Replace proposed notices with actual command instructions only after
  the matching source exists. Explain current evidence, priority source/unknowns,
  operator decisions, no stored records, manual interrupted-run responsibility,
  cross-version exclusion and external-program retention limits.
- [x] Run new focused modules and affected config/GitHub/CLI/supervised tests.
  Obtain independent source review and recheck findings. Run broader source
  verification when justified by shared config/CLI integration.
- [x] Build with `uv build`; run scripts/check_installation.py on the built
  wheel. Verify installed help and record digest separately from the older
  reviewed artifact. Use the versioned candidate for the separately approved trial.
- [x] Check documentation links/fences and `git diff --check`. Save actual
  evidence and remaining qualification gates in the coordinator checkpoint.
  Do not claim production, live GitHub or provider/no-persistence acceptance.

## Follow-up priority selection

At the owner's request, the foreground selection prompt also accepts
`priority`. It ranks only eligible rows with a single configured priority,
shows the chosen issue and uses the same review and approval gates. The shared
agent-runner skill now documents both ways to select work. Related history and
current local HEAD remain the evidence and starting point.

## Project-wide review and cleanup

| Stage | Review boundary and evidence |
| --- | --- |
| Install | Verify the package and CLI in two disposable project environments. Installation leaves work idle. |
| List and select | Refresh GitHub data. Check empty lists, issue-number selection, priority ordering, ties and unresolved blockers. |
| Review | Capture current HEAD, issue, comments, dependencies, linked instructions, source changes and the latest five first-parent commits. Verify that Git inspection preserves the index. |
| Approve and launch | Require a separate owner approval. Refuse changed evidence and dirty work for execution. Exercise the launch with fake Codex and check processes. |
| Report | Stop on the first failing check. Report `unknown` when final Git observation times out or terminal delivery is lost after launch. Keep no run record. |
| Compatibility | Keep advisory diagnostics and historical recovery distinct from `work`. Verify retired commands refuse at the public CLI boundary. Preserve deferred native source and historical evidence. |

The owner guide and walkthrough now describe the current workflow without
running examples for retired init/run commands. The historical release record
owns evidence for the older artifact. Live selected-issue and Codex session
qualification remain tracked in the source verification record.

## Review and status

Self-review: all design boundaries map to tasks above; Task 2's Review is the
single in-memory captured context consumed by recheck and execution. The new
flow does not call supervised_state, the exit observer or enrollment readers.
Owner approved this plan and directed implementation. All three tasks are
implemented and offline-verified on existing main, with no commits or publication.
Full suite: 1,594 tests, OK with seven skips. Legacy focused group: 123 tests passed.
Build and installed-wheel checks passed in two disposable consumers; three native
artifacts compiled, none executed. The 33 fresh-work fixture tests passed after the follow-up fix that prevents
Git status and diff from refreshing the index on disk. The full suite predates
that fix. The rebuilt wheel passed the isolated install checks. See the [source verification record](../../releases/2026-12-01-owner-selected-stateless-source.md).
The live adapter returned HTTP 200 and a complete empty issue list with temporary
shared standards authentication. Selected-issue reads and Codex session behavior
remain unverified live.

## Minimum operational release follow-up

- [x] Fix GitHub link revision handling, limit automatic link expansion and
  include the latest five first-parent commits starting at local HEAD.
- [x] Verify bounded list pagination across numeric GitHub links and cursors.
  Separate listing, priority evaluation and selected-issue read budgets.
- [x] Build a distinct stateless `0.1.0rc1` candidate and record its SHA-256.
- [x] Install that candidate in the approved disposable User Admin checkout.
  Use the owner-selected real issue and verify the current review.
- [x] Observe one separately approved real Codex invocation and local
  persistence behavior. The first trial reported failure with a clean checkout.
- [x] Complete a separately approved diagnostic invocation and verify the
  required check, expected edits and no new local session or memory files.
- [x] Record owner acceptance of the successful User Admin trial on 1 December 2026.

See the [candidate evidence](../../releases/2026-12-01-owner-selected-stateless-source.md).

## Chat-started workflow follow-up

- [x] Allow prompt-free issue listing from the opted-in owner chat.
- [x] Require the owner’s issue number or explicit priority choice in chat
  before starting work. Refresh the list and selected issue at invocation.
- [x] Reuse the current review, input checks and ephemeral execution. Ask the
  agent to select and run tests from the plan and report their outcomes.
- [x] Keep the terminal-supervised workflow available for explicit use.
- [x] Update the canonical skill, owner guide and test walkthrough.
- [x] Verify the revised workflow with one real issue and provider invocation.
  The live 0.1.0rc4 trial completed and User Admin issue #5 was closed.

### Step-by-step chat review

- [x] Verify wheel installation, issue listing, explicit selection, and no
  child launch before selection.
- [x] Compare staged Git entries by fingerprint and preserve non-UTF-8 paths
  in Git observations. Flag unexpected checkout changes after execution.
- [x] Exercise the installed chat workflow with disposable GitHub and Codex
  fixtures, including the check report and absence of runner state files.
- [x] Verify terminal-supervised compatibility and retain historical evidence.

- [x] Complete the final 0.1.0rc4 review from installation and upgrade through
  selection, execution, checks, reporting and recovery. The full local suite
  passed with seven skips. The same wheel passed the live User Admin issue #5 trial.

### Chat model selection

- [x] Use the invoking chat’s effective model unless the owner requests a
  different one. Pass the selected identifier explicitly to the child.
- [x] Stop before launch if the model is unavailable to the invoking chat.
  Surface client rejection without substituting a model or retrying.
- [x] Verify model precedence, argument validation, terminal checks compatibility
  and the project-local wheel.

### GitHub credential review

- [x] Verify default shared file, explicit file, inherited token and existing
  sign-in routes. Check the message for missing or rejected authentication.
- [x] Keep GitHub credentials out of both Codex capability probes and task
  execution. Exercise the boundaries from the installed CLI.
