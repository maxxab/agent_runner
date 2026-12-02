# Runner requirements and release evidence

This is the navigation and traceability index for the existing product requirements.
The [maintainer handoff](maintainer-handoff.md) summarizes the current source.
[Detailed first-release and admission history](handoffs/2026-11-24-windows-visible-progress.md);
[bootstrap and permission checkpoint](handoffs/2026-11-24-bootstrap-progress.md) retains prior correction evidence;
[preceding release progress](handoffs/2026-11-24-release-progress.md) retains baseline evidence.
The current candidate uses the stateless workflow below. The stateful first
release and the original autonomous-runtime acceptance gates have separate evidence.

## Owner-selected workflow revision, 1 December 2026

Direct assignment `UA-RNR-OWNER-ISSUES-20261201-01` changes the current source
workflow to fresh GitHub issue discovery, explicit owner selection by number or
by configured priority, current
issue/comments/documents/checkout review, and the latest five first-parent
commits starting at local HEAD. No prior selection or task progress may choose the next assignment.
The owner rejected new persistent safety records and explicitly allowed
stateless execution while accepting responsibility for checking interrupted
prior runs. Consequently this new mode cannot claim RNR-SUP-02's durable replay
guard. Existing protected records must be preserved without automatic reuse.

The chat workflow requires the owner’s explicit issue number or priority
choice. That choice authorizes routine local work, verification and a local
commit of accepted changes whose required checks pass, within project rules. The
ephemeral agent derives checks from the issue, plan and project guidance and
reports actual results. It stops for consequential uncertainty that requires
the owner. The parent chat records the outcome on GitHub within its permissions.
The optional terminal workflow retains fixed checks and approvals.

The [revised design](superpowers/specs/2026-12-01-owner-selected-issues-design.md)
and [implementation plan](superpowers/plans/2026-12-01-owner-selected-issues.md)
describe this contract. The [release evidence](releases/2026-12-01-owner-selected-stateless-source.md)
tracks the accepted terminal-supervised trial and the chat candidate’s
verification separately.

## Authoritative sources

- [Product plan](superpowers/plans/2026-11-09-shared-ai-development-workflow.html):
  RNR-AC-01–08, TW-01–10, component contracts and RNR-D00–07 planning labels.
- [Current admission contract](superpowers/plans/2026-11-19-persistent-admission-contract.md):
  F1 durable consumption/recovery, F2 trusted inputs and protocol, F5 containment.
- [Selected admission direction](migration/prior-evidence/keeper-design119.md) and
  [interface review](superpowers/plans/2026-11-19-selected143-admission-review.md).
- [Protected provider route](superpowers/plans/2026-11-19-protected-provider-route.md):
  current proposal and remaining authentication, custody, retry and transport gates.
- [Project-owner guide](project-owner.md): separate opt-in, installation,
  configuration, enrollment, identity, state, update and recovery for each project.
- [Shared policy](/home/faris/development-standards/POLICY.md) and the single
  [runner skill](/home/faris/development-standards/skills/agent-runner/SKILL.md):
  canonical development and owner workflow. These shared instructions stay in
  development-standards; they are not Python runtime dependencies.

## Product acceptance map

| Requirement | Observable outcome | Existing implementation/evidence boundary |
| --- | --- | --- |
| RNR-AC-01 | Explain eligible, excluded and blocked work | `automation/cli.py`, `config.py`, `selection.py`; doctor and offline preview are advisory |
| RNR-AC-02 | Execute only under acknowledged current ownership and admitted limits | `control.py`, `control_store.py`, `control_bootstrap.py`, native admission; actual runtime integration open |
| RNR-AC-03 | Check and independently review the exact frozen candidate | workspace/check/review contracts; whole operational path open |
| RNR-AC-04 | Stop, preserve limits and reconcile unknown effects without replay | Store, accounting, journals, keeper and recovery contracts; integrated fault qualification open |
| RNR-AC-05 | Publish a verified delivery for human merge | controller-owned delivery/Git contracts; actual delivery acceptance open |
| RNR-AC-06 | Run independent work within capacity and resource ownership | allocation and session contracts; claimed runtime modes need actual evidence |
| RNR-AC-07 | Reconcile acceptance, closure, feedback and resource release | existing finalization contracts; integrated lifecycle acceptance open |
| RNR-AC-08 | Adopt the same package in another opted-in project | isolated advisory consumer checks exist; operational second-project demonstration open |

RNR-D00 proves required runtime capabilities; it is not the complete product.
RNR-D01–07 describe preview, local execution, recovery, publication, parallel work,
finalization and adoption. These remain local planning labels, not invented GitHub
issue numbers. Current scope and completion evidence belong to the maintained
plans and handoffs.

## Five operational release gates

All remain open until current evidence establishes:

1. The complete actual runtime profile, original process membership and isolation.
2. A real supervised private entry, bound session and `rnr_command` callback,
   including the protected authenticated provider route.
3. Whole keeper/observer containment, actual lifecycle and recovery behavior.
4. The immutable executable, configuration, catalog and dependency startup closure.
5. Integrated actual success, failure and recovery qualification for that closure.

Data decoders, mocked tests, package installation, compile-only native builds and
`STORE_READY_ONLY` do not close these gates. Preserve protected evidence, stores,
consumed attempts and account material outside Git.

## Implementation and verification rules

The product plan's `full-implementation-entry` section permits authorized work
that does not depend on a missing capability. The complete crash matrix, remote
lifecycle, cross-platform checks and adoption demonstration are acceptance work;
they are not prerequisites for every source edit. Independently challenge each
consequential interface before dependent source, and retain the complete coupled
F1/F2/F5 gate before any positive admission/GO or operational activation.

Two earlier investigation assumptions are corrected: `launch_live` checks launch
state, not clock samples, and arbitrary simultaneous loss of both negative actors
is not an explicit selected143 guarantee. Neither is established as a current
implementation defect. The documented keeper-loss/observer-survival, pre-READY
failure and original deadline requirements still apply.

## Environment and new-project requirements

The package requires Python >=3.12 and Git, has no ordinary Python runtime
dependencies, and uses a reviewed wheel with a project-local environment. Native
source verification targets Linux x86_64/GCC13. Actual Codex, Docker, systemd,
cgroup, immutable storage and provider behavior require separate runtime evidence.
No project-local `.env` is required by the current package. The shared standards
`.env.local` provides GitHub tooling authentication only; it does not supply runner
configuration, enrollment or a runtime grant. Do not copy it into consumer projects.
Installed versions alone are insufficient. [Experiment setup](experiment-setup.md)
retains historical SDK/profile pins and is not a current activation runbook.

Each project needs its own reviewed committed `.agent-runner/automation.json`
and host binding. New stateless work reviews current HEAD/config afresh without
private enrollment or runtime state. Historical recovery retains its original
full-revision enrollment and protected state.
Do not share enrollment, consumption, Store identity or account material between
projects. Supported current work commands are `issues`/`work`; `doctor`/`preview` remain
advisory and `supervised-status`/`supervised-reconcile` preserve explicit historical
recovery. Public `supervised-init`/`supervised-run` are retired; see the owner guide for behavior and
recovery.

## Approved narrower supervised first release

On 25 November 2026 the owner approved the
[supervised single-task design](superpowers/specs/2026-11-25-supervised-first-release-design.md).
This narrower release is implemented; its acceptance evidence and supported
scope are recorded in the [release record](releases/2026-11-25-supervised-first-release.md).
It does not close RNR-D00 or any of the five original gates. The existing native
wrapper remains unconditional abandon/exit 125 until its original whole boundary
is valid. Original acceptance IDs and the broader autonomous roadmap remain intact.

The supervised release has these independently verifiable outcomes:

| ID | Required outcome |
| --- | --- |
| RNR-SUP-01 | One explicitly opted-in project, operator-identified clean disposable checkout and selected task are captured, reviewed and explicitly approved in the foreground for that run. Wrong or changed context fences before launch. |
| RNR-SUP-02 | Stable protected per-project state, one live lock and a durable unresolved-attempt gate prevent automatic replay or a second run without reconciliation; other projects' state is never adopted. |
| RNR-SUP-03 | The runner invokes the selected supported Codex CLI once and then the approved fixed argv checks once each in order, recording only observed results and stopping on failure or uncertainty. |
| RNR-SUP-04 | The operator receives base, final HEAD, index, working-tree and check observations, and can inspect tracked and untracked changes; success does not imply independent review or acceptance. |
| RNR-SUP-05 | Documentation and actual selected-host verification explain the trusted-code, account/credential, network, process-stop, cost and manual-reconciliation limits without promising containment or retry behavior the wrapper cannot enforce. |
| RNR-SUP-06 | Focused failure tests, independent review and a separately authorized real end-to-end run on a disposable trusted project precede claiming this supervised release ready. |

For this release the runner does not initiate automatic issue selection, PR
creation, push, merge, deployment, concurrent execution, automatic retries or
resume. Codex and project commands may have side effects or retries of their own.
Future work retains those broader capabilities and the original stronger
guarantees. Design approval alone does not authorize a live provider operation,
Store, enrollment, activation, commit or push; preserve the separately scoped
authorizations and outcomes in the release record.
