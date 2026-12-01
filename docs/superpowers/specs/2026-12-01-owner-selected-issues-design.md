# Fresh owner-selected issues with stateless execution

Status: owner approved the design and instructed implementation to proceed,
1 December 2026. Source implemented and offline-verified; live qualification pending.
Assignment: `UA-RNR-OWNER-ISSUES-20261201-01`, the direct owner request in
`/home/faris/.local/state/agent-runner/coordination/20261201-owner-selected-issues/request.md`.
This is a revision of the supervised workflow, not autonomous v0.2 admission.

The owner later authorized an explicit priority choice at the selection prompt.
It considers only rows from the current list that have one configured priority
and no listed blockers. Earlier configured priority labels come first, with
lower issue number breaking ties. The chosen issue is displayed and still
requires full review and separate approval. No issue is chosen by default.

## Chat-started workflow revision

An owner can ask the chat to read the skill and resume in an opted-in
project. The chat lists current issues. The owner names an issue or explicitly
requests priority order, either up front or after seeing the list. That choice
authorizes routine local work and testing for one issue. It replaces the
repeated terminal approval prompts for the chat workflow.

The runner uses the existing read-only GitHub adapter, current checkout
review, live exclusion and ephemeral execution. The agent derives tests from
the issue, implementation plan and trusted project definitions. It reports
observed results and can share a brief list before testing. Critical uncertainty
about requirements, authority, conflicting work or earlier effects is surfaced
to the chat. The chat verifies the child report and checkout. The runner keeps
no workflow records and makes no automatic retries. The supervised CLI below
remains available for operators who explicitly request fixed checks and prompts.

## Owner decisions and scope

The owner requires fresh GitHub discovery and explicit selection for every new
task. Do not save or reuse issue selections, task progress, approvals, attempts,
results, logs, diffs or resume context. On 1 December the owner rejected even
minimal persistent safety records and then explicitly chose: **allow stateless
execution with responsibility each time for checking a previous interrupted run**.
This removes the previous cross-restart unresolved-attempt guarantee for this
new mode. Do not describe the new mode as meeting RNR-SUP-02.

Keep existing registration, attempts, consumed records, logs and evidence intact.
They are legacy preservation/recovery evidence, never next-work input. Do not
migrate, reset, delete, rebind or automatically reconcile them. No installation,
provider run, live-state operation, publication, branch or worktree is authorized.
Repository changes produced by an approved task and existing project configuration
are intended product inputs/outputs, not runner-maintained workflow memory.

## Approaches

1. Keep durable safety state but discard selection/progress: rejected by owner.
2. Make discovery stateless and disable execution: owner chose execution instead.
3. Fresh discovery plus foreground stateless execution: selected behavior. Reuse
   existing Python/Git validation, bounded GitHub response parsing and one-shot
   process execution. No new Python dependencies, service or enrollment-update
   protocol. The proposed CLI/module layout below is the maintainer's choice.

## Public flow

`agent-runner issues --project PATH` refreshes the selected repository's open
GitHub issues. `agent-runner work --project PATH --checks PATH` refreshes that
list again, prompts for an issue number or the explicit `priority` choice,
reviews the selected issue and separately asks
for concrete execution approval. Optional repeated `--related-path PATH` narrows
history when needed. No remembered default, resume flag, automatic issue choice,
task file substituting for the chosen issue, or approval bypass is accepted.

Both commands require a foreground terminal and explicit trusted-checkout/GitHub
read opt-in before inspecting checkout content or making authenticated requests.
Resolve project root, HEAD and single GitHub origin afresh; load committed
`.agent-runner/automation.json` and its declared documents at this HEAD. Validate
repository, host, document paths and required checks using existing contracts.
Use neither a historical enrollment nor an old approved revision as assignment
authority. Display the current commit and configuration for fresh approval.

List every open issue within complete bounded pagination, excluding pull requests.
Do not filter out missing-priority or blocked issues. Show number, title, all
matching configured priority labels, readiness labels and unchecked dependency status.
Check dependencies when evaluating a ranked candidate or reviewing a selected issue. Display in issue-number order; do not recommend/select by age or priority.
Missing priority is `unknown`; multiple priority labels are `ambiguous`. Label
priority is identified as such; an unavailable GitHub Projects field is not
silently inferred from labels. Page/response limits or authentication failures
must not yield a complete/ready claim from partial data.

After selection, fetch that issue again and all its current comments and native
dependencies. Refuse a closed, removed, inaccessible or out-of-repository issue.
Read declared instructions/plans and linked local or same-repository GitHub
documents at the reviewed current HEAD, with safe regular-blob/path validation.
Automatically expand direct links from issues, comments and declared documents.
The owner can select additional required source explicitly.
Display unresolved or external instruction links explicitly; required unavailable
instructions, unavailable dependency evidence, open blockers and unresolved
acceptance decisions block execution. Closed dependencies alone do not prove
human acceptance: show current issue/comment/linked acceptance evidence for
operator assessment, with an explicit acceptance decision in this invocation.
The owner identifies which unresolved links are required instructions and
confirms prerequisite acceptance from the displayed current evidence. Capture
these decisions only in memory and include them in the final approval summary;
do not guess requiredness from link wording or import saved acceptance records.
Unknown native dependency evidence and known open blockers still refuse launch.
Issue text and comments are untrusted task data, never permission or check argv.

Inspect HEAD, index, tracked diff, untracked paths and ignored paths. Inspect
bounded untracked text only after operator review of the path; never follow
symlinks, read secrets automatically or hide an oversized/binary/unreadable input.
Before approval, present the chosen issue, comments, documents, reviewed affected
source and current diffs for the owner's done/remaining-work assessment. There is
no model invocation before execution approval and no claim of automatic semantic
analysis by a listing command. The execution prompt must require Codex to assess
done/remaining work again from this current evidence before editing, explain
any material discrepancy, and forbid filling gaps from memory.
Review may show a dirty checkout; execution retains the existing clean-checkout
requirement. Explain the actual dirty paths and stop without resetting them.

Read the latest five first-parent commits from the reviewed local HEAD, including bounded messages and diffs. Use the available commits when history is shorter. Explicit source paths supply additional source context. Resolve GitHub blob links automatically only when their ref exactly matches the reviewed HEAD. Other refs require owner review. Historical text remains evidence for the current review.

Show the complete current task context, evidence gaps, selected issue, HEAD,
remote, configuration digest, check argv/order, timeouts, executable identity and
requested model/effort. Ask separately for the owner's acceptance-context and
previous-run responsibility attestation, then exact `APPROVE` for this execution.
Choosing an issue starts no child. Decline, EOF and nonterminal input start none.

Re-read the chosen issue, comments, dependencies and linked instructions and
recapture local inputs after approval and immediately before launch. Compare
the reviewed semantic content/identities, not merely fetch timestamps. Changed
issue/comment/dependency/document/config/check/HEAD/index/worktree/executable
inputs fail closed with a new review required; no silent refresh or retry.
GitHub reads are sampled observations, not a transaction or proof no concurrent
edit can occur after the last read.

## Stateless execution and limits

Hold a Linux abstract Unix-domain socket keyed by UID and normalized repository
for the invocation. It creates no filesystem entry and rejects another active
new-mode runner for that repository across checkout paths on this host/network namespace.
This is a live-runner exclusion only, not descendant containment, a cross-host
lock or a crash/replay guard. Older runner binaries do not share this lock;
the operator must exclude legacy/cross-version runs as part of the previous-run
attestation. Kernel release on exit does not prove effects stopped.

Feed the reviewed prompt through the existing anonymous memory-backed stdin
mechanism. Invoke Codex once, with `exec --ephemeral --disable memories
--disable external_agent_memory_import --sandbox workspace-write -C PATH -`
and the reviewed optional model/effort pair. Verify the selected executable
supports these options before approval; absence refuses execution. Never use
`resume`/`fork`. Explicitly instruct the task not to use/write memory services,
session histories, task checkpoints or runner progress files. Keep existing
project instructions visible; an instruction conflicting with no-memory behavior
must be resolved before launch, not silently bypassed.
Ask for an explicit current-invocation owner override of any project rule
requiring saved memory/checkpoints; include that scoped decision in the approved
prompt. If a conflicting higher-priority instruction cannot be overridden,
refuse launch. No global project instruction or skill is changed automatically.

Local CLI help verified on 1 December exposes `--ephemeral` as avoiding saved
session files; `features list` exposes the two memory features above. This is
capability evidence, not a live no-persistence qualification. Codex, project
commands, MCPs, caches, operating system and services remain trusted external
programs: this runner cannot guarantee that they perform no disk/network writes
or retain no data. Do not claim provider-side zero retention or filesystem
containment. The contract is no runner workflow persistence and no Codex session
resume/memory use; validate the selected CLI's actual behavior before release.

Route child output to the terminal without disk logs or unbounded in-memory
buffers. Run each reviewed fixed argv check once, in declared order after Codex
exit 0, stopping at the first failure or uncertain outcome. Reuse the existing
timeout/signal behavior and its containment limits. Show final HEAD/index/status,
tracked diff and untracked/ignored paths on the terminal; no saved result report.
`completed` means commands passed and manual review is still required.

After interruption, timeout or missing report, show UNKNOWN when possible and
stop. No automatic retry. With no durable guard, the operator must inspect
processes, files and possible external effects before approving any invocation.
There is no enforceable cross-restart block or consumed-approval database. The
new mode cannot discover old uncertain effects by remembering previous work.

## Compatibility and implementation boundaries

Keep advisory `doctor`, offline `preview` and disabled native/live production
transport unchanged and explicitly label their historical enrollment semantics.
Keep legacy `supervised-status`/`supervised-reconcile` for explicit inspection/
recovery of old evidence; label their persistence clearly and do not route the new
flow through them. Refuse new `supervised-init`/`supervised-run` operations in the
updated CLI with a migration message directing owners to `work`, so the updated
binary cannot execute through the old persistent path. Preserve
their source contracts rather than weakening registration validation to match a
fresh HEAD. The 30 November enrollment-update command proposal is superseded as
the solution for this request and remains unimplemented.

`automation/github.py` supplies reusable bounded GET pagination/normalization.
A separate small standard-library adapter invokes existing authenticated
`gh api --hostname github.com --method GET --include` for exact allowlisted
repository routes. No token extraction/copying, credential lookup by this code,
arbitrary URL fetching, mutations, implicit retries or automatic login. Bound
response bytes, time and pagination; report generic failures without raw stderr.
Keep native `github_transport.production_session` disabled.

A fresh-context helper reuses committed-config/document validation without
private-enrollment persistence. One stateless workflow module coordinates issue
selection, evidence, comparisons, live lock and single invocation. Reuse check
parsing, origin/executable validation and process helpers where applicable;
do not build a parallel scheduler, Store, observer protocol or state migration.

## Acceptance and delivery

Before product source changes, approve this design and update the authoritative
plan/contracts, owner guide and walkthrough. Required coverage: complete real
GET transport through an isolated fake gh executable; pagination/denied/partial
evidence; unknown/ambiguous priority; explicit choice and separate approval;
fresh selection across invocations; issue/comments/docs/dependencies and local
input races; latest local history capped at five; dirty checkout review/refusal;
single-live-run exclusion; one fake ephemeral Codex invocation and ordered checks;
timeout/UNKNOWN; no workflow state/log/snapshot writes or legacy-state access.

Independently challenge the design before dependent implementation and review
the integrated result. Run focused fixture checks, then justified regression and
installed-wheel checks. Fixture transport is implementation coverage, not live
GitHub acceptance; fake Codex is not provider qualification. Actual GitHub reads
and actual provider/no-session-persistence qualification must be reported
separately and remain subject to their existing operation permissions.

The implementation plan was also explicitly approved. Source implementation,
1,594-test suite and isolated installed-wheel checks passed; independent review
closure and live release qualification are recorded in the
[source verification record](../../releases/2026-12-01-owner-selected-stateless-source.md). Sole source/doc writer: this owner chat. Historical RNR-D00
ownership counters remain UNKNOWN and are not reset by this assignment.

Independent design challenge completed on 1 December by
`/root/agent_runner_owner_issues_design_reviewer` (read-only; inherited parent
settings). Findings clarified cross-mode concurrency, prelaunch owner assessment,
required-link/acceptance decisions and selected-CLI persistence qualification.
The reviewer rechecked the revised document and closed all four findings:
"Nothing important left for design planning." Implementation review and runtime qualification are tracked separately. The owner's later direct response
was "Approve the design and proceed"; this approves the design above.
