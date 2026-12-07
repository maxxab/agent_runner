# Agent Runner architecture

- [Current stateless workflow](#current-stateless-owner-selected-flow)
- [Historical stateful release](#historical-stateful-release-architecture)
- [Original runtime and release gates](#original-runtime-and-release-scope)

## Current stateless owner-selected flow

An opted-in project starts work when its owner asks a parent chat to use the
Agent Runner skill and chooses an issue number or priority order. The runner
fetches current evidence and launches one ephemeral Codex child for admitted
work. The parent chat reviews the result, commits verified work locally, and
posts the GitHub follow-up. See the [owner guide](project-owner.md) for setup.

### Components and ownership

```mermaid
flowchart TB
    Owner[Project owner] -->|Chooses issue or priority| Chat[Parent Codex chat]
    Chat -->|Lists issues and starts work| CLI[Project-local runner CLI]
    CLI -->|Dispatches issues or work| Run[Stateless work coordinator]
    Run -->|Reads through the gh adapter| Hub[GitHub Issues]
    Run -->|Reads HEAD and checks local state| Git[Project Git checkout]
    Run -->|Supplies reviewed evidence and model| Child[Ephemeral Codex child]
    Child -->|Edits files and runs checks| Git
    Child -->|Streams output and reports checks| Run
    Run -->|Returns result and checkout observations| Chat
    Chat -->|Reviews and commits verified work| Git
    Chat -->|Records references, progress and outcome| Hub
```

The runner's GitHub adapter uses authenticated GET requests. GitHub tokens
used by the runner stay out of Codex capability probes and task execution.
The child receives issue and comment content as task evidence. Current owner
authorization and trusted project instructions govern what it can do.

### Sequence from issue selection to handoff

```mermaid
sequenceDiagram
    actor Owner as Project owner
    participant Chat as Parent chat
    participant Run as Agent Runner CLI
    participant Hub as GitHub Issues
    participant Git as Project checkout
    participant Child as Ephemeral Codex

    Owner->>Chat: Ask to resume with<br/>the Agent Runner skill
    Chat->>Run: issues --from-chat
    Run->>Git: Validate config and origin
    Run->>Hub: GET open issues
    Hub-->>Run: Issues and labels
    Run-->>Chat: List with priorities
    opt Owner has not already given a choice
        Chat-->>Owner: Show open issues and priorities
        Owner->>Chat: Choose issue number<br/>or priority order
    end
    opt Named issue
        Chat->>Hub: Read issue history
    end
    Chat->>Run: work --from-chat<br/>with selection and model
    Run->>Run: Validate inputs<br/>Acquire live exclusion
    Run->>Hub: Refresh issues<br/>Read selected issue, comments and dependencies
    Run->>Git: Read committed docs<br/>and latest five first-parent commits
    Run->>Run: Capture evidence<br/>Recheck twice before launch
    alt Startup checks pass
        Run->>Child: Launch once with reviewed evidence and selected model
        opt Confirmed child startup and GitHub writes permitted
            Chat->>Hub: Record new reference on selected issue<br/>when permitted
        end
        Child->>Git: Edit files and run applicable project checks
        Child-->>Run: Stream progress and check results
        Run-->>Chat: Forward child output
        opt Verified significant progress and GitHub writes permitted
            Chat->>Hub: Post progress on the selected issue
        end
        Child-->>Run: Return exit status
        Run->>Git: Observe changes and check HEAD, origin and checkout identity
        Run-->>Chat: Return result<br/>Release live exclusion
    else Startup declined or blocked
        Run-->>Chat: Report reason<br/>Exit before child launch
    end
    Chat->>Git: Inspect worktree and verify acceptance and check results
    alt Accepted edits with passing required checks and commit authorization
        Chat->>Git: Stage verified edits, commit locally and verify hash
    else No edits or commit criteria are unmet
        Note over Chat,Git: Preserve any edits and report their status
    end
    opt Selected issue verified and GitHub writes permitted
        Chat->>Hub: Post outcome, actual checks and commit status or blocker
    end
    Chat-->>Owner: Report result and any remaining work
```

Listing alone ends after the issue list. For priority work, the parent uses
the actual issue number reported by the runner and can read its history as
soon as it is known. For both named and priority work, the parent waits for
confirmed child startup before writing to the issue. The selection output
appears before the startup rechecks. If work stops first, the outcome comment
can carry the missing reference. A local commit happens after the runner
exits. Pushing and issue closure each require owner authorization. The parent
verifies that the completion summary is on GitHub before closing the issue.

### Execution boundaries and outcomes

The [approved design](superpowers/specs/2026-12-01-owner-selected-issues-design.md)
and [implementation plan](superpowers/plans/2026-12-01-owner-selected-issues.md)
record how this workflow was introduced. [cli.py](../automation/cli.py) dispatches
foreground `issues` and `work` to [fresh_work.py](../automation/fresh_work.py).
`config.load_current_context` validates committed configuration
and documents at the checkout's current HEAD without reading private enrollment.
[fresh_github.py](../automation/fresh_github.py) uses bounded authenticated GETs
and pagination for open issues, the selected issue, comments and native dependencies.

`work` holds a Linux abstract socket keyed by UID/repository, lists fresh issues,
gets explicit owner selection, and builds one in-memory Review containing current
remote/local evidence, linked documents pinned to the local HEAD, and the latest
five first-parent commits starting at HEAD. Branch-qualified links are unresolved.
Listing uses bounded issue pages and defers native dependency reads. Priority
selection checks ranked candidates in order. Separate request budgets keep
listing and ranking from consuming the selected issue review budget.
Chat-started work uses the owner’s issue number or priority directive and
the invoking chat’s effective model. An explicit owner model request takes
precedence. The runner passes the selected identifier to Codex and does not
retry with a different model. The child derives verification from the current plan and
trusted project definitions. The chat summarizes the observed checks and
surfaces consequential blockers. A cleanly observed zero child exit reports
`agent_finished`. The parent checks the actual diff and required check results
before accepting or committing the work.

For terminal-supervised work, the owner resolves instruction/acceptance context, attests responsibility for
prior uncertain effects and separately approves the concrete run. Revalidation
refreshes remote evidence and rechecks local state at the end of the refresh.
Changed inputs refuse launch. Remote sampling can race with subsequent server
edits. Fresh Git inspection disables optional writes so reporting status leaves
the on-disk index cache untouched. The review compares a fingerprint of staged
Git entries and displays changed paths and the tracked diff. A post-run change
to HEAD, origin or checkout identity returns an unknown outcome.

Execution reuses the existing anonymous-input and process helpers for one
`codex exec --ephemeral` with memory features disabled. In chat-driven work,
the child runs the checks. In optional terminal-supervised work, the runner
invokes approved fixed checks in order after a successful child exit. Output
and final observations go to the terminal. There is no state
registration, attempt, durable lock, exit observer, log or result file in this
path. The live socket excludes only participating new-mode processes in the same
host/network namespace; there is deliberately no cross-restart crash/replay gate.
The owner accepted this operating limit. Trusted child programs/providers may
retain data; actual selected-CLI no-session-persistence qualification is still
required. New public stateful init/run are retired; explicit legacy recovery and
advisory/native-disabled paths retain their established contracts.

## Historical stateful release architecture

The remaining diagrams describe the older qualified stateful artifact and its
preserved private recovery implementation. The [owner guide](project-owner.md)
owns current operating commands; the [historical release record](releases/2026-11-25-supervised-first-release.md)
identifies that artifact's evidence. These diagrams do not qualify new stateless
behavior or make its old state/observer part of a no-memory guarantee.

The installed Python package uses the standard library and host Git. The
foreground CLI delegates one approved task to the selected Codex executable,
then invokes owner-configured checks. It does not select issues, create a
worktree, retry an attempt, or itself publish, push, merge or deploy. Child
programs remain trusted and can cause those effects themselves.

```mermaid
flowchart TB
    Owner["Operator in foreground terminal"]
    subgraph Package["Installed package"]
        CLI["Foreground CLI"]
        Config["Config context"]
        Inputs["Input capture and recheck"]
        Run["Task runner"]
        State["State gate and history"]
        Observer["Independent exit observer"]
        Advisory["doctor and offline preview: advisory only"]
    end
    subgraph OwnerFiles["Owner inputs"]
        Enrollment["Private external enrollment"]
        TaskChecks["UTF-8 task and checks argv JSON"]
        Checkout["Trusted disposable Git checkout<br/>approved config and documents"]
    end
    subgraph ExternalState["Private state outside Git"]
        Records["Registration, identity, lock, guard<br/>attempt logs, results and clearance"]
    end
    subgraph TrustedChildren["Trusted child programs"]
        Codex["codex exec --sandbox workspace-write"]
        Checks["Required check argv, in configured order"]
    end
    Effects["Host files, credentials, network and possible external effects"]
    Owner --> CLI
    CLI --> Config
    CLI --> Inputs
    CLI --> Run
    CLI --> State
    CLI --> Advisory
    Config --> Enrollment
    Config --> Checkout
    Inputs --> TaskChecks
    Inputs --> Checkout
    Run --> State
    Run --> Observer
    State --> Records
    Observer --> Records
    Observer -. "ptrace actual foreground exit" .-> CLI
    Run --> Codex
    Run --> Checks
    Codex --> Checkout
    Checks --> Checkout
    Codex --> Effects
    Checks --> Effects
```

The boxes separate responsibilities and storage, not enforced containment.
Codex's requested sandbox is its own mechanism, not a runner guarantee. Project
Git inspection can run repository-configured filters; the CLI warns and asks for
approval before inspection for `supervised-init` and `supervised-run`. The
runner's Git helpers disable hooks, fsmonitor, global/system configuration and
remote transport, but that does not make hostile project code safe.

| Module / boundary | Responsibility and limit |
| --- | --- |
| [cli.py](../automation/cli.py) | Requires foreground stdin/stdout terminals for all supervised commands; displays approvals, writes the complete JSON report, flushes stdout, then notifies the observer only for `completed` or `failed`. Dedicated CLI process required; embedding is unsupported. |
| [config.py](../automation/config.py) | Reads private external enrollment and config/documents from its full approved Git commit. Checks repository, host, digest, document paths and approval/dependency schemas. It does not establish human authorship or grant execution authority. |
| [supervised_inputs.py](../automation/supervised_inputs.py) | Captures clean checkout/base/origin, task bytes, ordered check argv, limits, selected executable identity and allowed environment; repeats capture and compares after approval and immediately before launch. This is an observation/recheck, not immutable execution closure. |
| [supervised_run.py](../automation/supervised_run.py) | Opens state, starts the observer, publishes the attempt, runs Codex and checks, observes Git changes and records terminal results. Uncertain start/termination/observation retains the guard. |
| [supervised_state.py](../automation/supervised_state.py) | Validates registration and filesystem identity, takes a nonblocking exclusive lock, preserves attempts and validates clearance. Separate from the original native runtime Store. |
| [supervised_observer.py](../automation/supervised_observer.py) | Forks, attaches to the exact foreground PID, retains the lock and attempts clearance only after actual normal exit and matching delivery/result evidence. It never launches project work and does not contain descendants. |

### A to Z: owner journey

Use this route only after explicit authorization for the named project. The
release has live evidence from a synthetic fixture and one approved User Admin
task on Linux/WSL2. Other projects need their own opt-in and authorization.
Python >=3.12, Git, uv, the reviewed wheel, a foreground terminal, working local
filesystem primitives, Linux `/proc` and permitted ptrace are prerequisites.
Single-threaded execution and supported signal dispositions are required.

```mermaid
flowchart TD
    A["Select project, owner, environment and authorized operation"] --> B["Inspect existing venv, config, enrollment and state, preserve foreign files"]
    B --> C["Install reviewed wheel in owned project venv, verify isolated imports and help"]
    C --> D["Review and commit config plus required documents, supply private enrollment"]
    D --> E["doctor: validate advisory context, execution remains disabled"]
    E --> F["supervised-init: approve Git inspection, review opt-in, APPROVE, recheck"]
    F --> G["Create private registration and empty guard once"]
    G --> H["Authorize intended run, prepare task and ordered checks in clean disposable checkout"]
    H --> I["supervised-run: inspection approval, capture, execution APPROVE and rechecks"]
    I --> J["Lock, observer handshake and protected attempt before child launch"]
    J --> K["Codex once, checks on success, private logs and Git observations"]
    K --> L{"Observed terminal result?"}
    L -->|"completed or failed"| M["Persist result, write and flush report, delivery token, actual process exit"]
    M --> N{"Observer validates normal exit?"}
    N -->|"yes"| O["Publish matching clearance, release lock"]
    N -->|"no or uncertain"| P["Preserve unresolved state"]
    L -->|"unknown or abrupt loss"| P
    O --> Q["supervised-status, manually review all workspace changes and effects"]
    P --> R["Inspect original checkout, processes and effects, explicitly reconcile"]
    R --> Q
    Q --> S["Separate acceptance and authorization for any next run or publication"]
```

An attempt with a normal `failed` result can clear automatically just like a
`completed` one. That allows another authorized attempt; it does not accept the
changes. Abrupt runner loss remains UNKNOWN and requires explicit reconciliation.
The original autonomous runner, RNR-D00/G1–G6, its native exit-125 fence and five
open operational gates remain separate; see [scope below](#original-runtime-and-release-scope).

### Installation, enrollment and one-time opt-in

The owner installs a specific reviewed wheel into `.agent-runner/venv`, using
isolated imports rather than an editable checkout or `PYTHONPATH`. Preserve an
existing foreign venv. Config and required documents belong in the consumer's
Git history; venv, private logs and runtime state do not.

Enrollment is outside the project, owner-only, without symlink path components.
It binds repository, full approved revision, config SHA256 and host, plus the
validated approval/dependency data. `load_context` reads config and documents
from that commit, not from current working-tree files. The supervised task
approval is separate from the advisory issue-approval data. Initialization also
binds a digest of the complete validated context; an enrollment change is not
silently adopted by existing state.

```mermaid
sequenceDiagram
    actor O as Operator
    participant V as Project venv
    participant C as Foreground CLI
    participant G as Git and external enrollment
    participant S as Private supervised state
    O->>V: Install exact reviewed wheel, verify isolated import and help
    O->>G: Review committed config/documents and supply private enrollment
    O->>C: doctor(project, enrollment)
    C->>G: Validate approved-base context and host/digest binding
    C-->>O: Advisory valid / execution disabled, or error
    O->>C: supervised-init(project, enrollment), in terminal
    C-->>O: Git-inspection risk and selected checkout
    O->>C: APPROVE
    C->>G: load_context, clean HEAD at base, matching single origin URL
    C->>S: Compute proposed location without creating it
    C-->>O: Repository, checkout, base, remote, state location and trust risk
    O->>C: APPROVE explicit project opt-in
    C->>G: Reload context and checkout, require same observations
    C->>S: initialize, refuse existing registration or state directory
    S->>S: Create private attempts directory, lock, identity and empty guard
    S->>S: Publish external registration with state device/inode
    C-->>O: initialized and state location, CLI exits
    Note over O,S: Missing, moved or damaged state requires manual recovery, never<br/>re-init to bypass uncertainty
```

Declining either approval returns without initialization. Invalid context or a
changed checkout fails. Partial initialization is not automatically reset. Use
the [owner guide](project-owner.md) for exact commands, schemas and permissions.

### Run capture, approval and protected admission

`capture` reads nonempty regular task/checks files, each at most 131072 bytes,
without following a final symlink. The task must decode as UTF-8; checks must be
operator-owned and not group/other writable. Required names must match config
exactly, and execution order follows `required_checks`. Arguments are bounded
argv arrays. Each timeout is an integer from 1 to 86400 seconds.

The captured checkout must be clean including untracked files and at the enrolled
base. Ignored files are observed and displayed, not excluded as a risk. Exactly
one `origin` URL must name the enrolled repository in the accepted GitHub HTTPS
or SSH form. That local label does not verify the remote server's identity.
The selected `codex` path and file stat identity are captured, not an independently
verified executable-content hash or full dependency closure.

Only present values of `PATH`, `HOME`, `CODEX_HOME`, `LANG`, `LC_ALL`, `TERM`,
`XDG_CONFIG_HOME`, `XDG_CACHE_HOME` and `TMPDIR` pass to children. Other variables,
including `OPENAI_API_KEY`, are not copied. CLI configuration and account files
may still expose credentials and influence execution; sign-in is not guaranteed.

```mermaid
sequenceDiagram
    actor O as Operator
    participant C as cli.py
    participant I as Inputs and config
    participant R as supervised_run.py
    participant S as ProjectState
    participant X as Exit observer child
    O->>C: supervised-run(project, enrollment, task, checks)
    C-->>O: Foreground Git-inspection warning
    O->>C: APPROVE trusted checkout inspection
    C->>I: load_context, then capture all run inputs
    I-->>C: CapturedRun with bytes, identities, digests, argv and environment
    C->>R: _run_cli(captured)
    R-->>O: Display captured task, checks, limits, base, remote and<br/>executable
    O->>R: APPROVE intended execution
    R->>S: open_project, validate binding/identity and acquire exclusive<br/>lock
    R->>X: Fork observer, inheriting state and lock descriptors
    R->>X: PR_SET_PTRACER for exact child, then grant byte G
    X->>R: PTRACE_SEIZE with TRACEEXIT and EXITKILL
    X-->>R: Ready byte R, parent waits at most 5 seconds
    R->>I: recheck entire capture against approved snapshot
    R->>S: begin(captured), reject unresolved or interrupted preparation
    S->>S: Write and sync pending-ID.tmp, replace unresolved.json, sync<br/>directory
    S-->>R: Attempt ID with guard published
    R->>S: Create private Codex output log
    R->>I: Recheck entire capture immediately before launch
    Note over R,X: Observer retains project lock until foreground exit, startup<br/>failure prevents launch
```

Declined execution has no attempt. A failure before publishing an attempt does
not launch Codex. If preparation leaves `pending-ID.tmp`, it blocks later runs.
Once the guard is published, any unconfirmed path retains it. A known input
change at the last recheck is recorded as `failed` without launching Codex and
can follow normal report/exit clearance. Other state or observation errors after
an attempt ID exists return `unknown`.

The observer uses a separate session and closes unrelated inherited descriptors.
It watches the foreground process, not the Codex/check process tree. Its ptrace
`EXITKILL` option can kill the foreground process if the observer dies. It also
observes and reinjects delivered signals; it is an invasive Linux dependency.

### Task, ordered checks, report and actual exit

The runner invokes the selected executable as
`codex exec --sandbox workspace-write -C PROJECT -`, with captured task bytes on
an anonymous memory-backed stdin file. Each child has the selected checkout as
cwd, the explicit environment, a new session/process group and combined
stdout/stderr in its private log. Checks receive `/dev/null` stdin and use argv
without a shell wrapper; an owner-configured executable may itself be a shell.

```mermaid
sequenceDiagram
    actor O as Operator terminal
    participant C as cli.py
    participant R as supervised_run.py
    participant W as Codex and check children
    participant G as Git checkout
    participant S as Private state and logs
    participant X as Exit observer
    Note over R,X: Continues after lock, observer handshake, guard publication and<br/>final recheck
    R->>W: Launch Codex once with captured stdin, cwd, env and timeout
    W->>S: Combined Codex stdout/stderr
    W-->>R: Observed normal exit code
    alt Codex exits zero
        loop Required checks in config order, stopping at first nonzero exit
            R->>W: Launch check argv with its timeout and private numbered log
            W->>S: Combined check stdout/stderr
            W-->>R: Observed normal exit code
        end
    else Codex exits nonzero
        Note over R,W: Skip checks, terminal outcome is failed
    end
    R->>G: Observe final HEAD, staged names, worktree and ignored status
    R->>S: Write binary tracked diff against base, fsync diff log
    R->>S: finish: durably record completed or failed result
    Note over R,S: finish does not clear the guard
    R->>R: Close foreground state descriptors
    Note over S,X: Observer still holds inherited lock
    R-->>C: RunResult including log paths and Git observations
    C-->>O: Write complete JSON report and flush stdout
    C->>X: After successful flush: attempt ID and completed/failed delivery<br/>token
    C->>C: Return 0 for completed or 2 for failed
    Note over C,X: Console entry / module exits the actual foreground process
    X->>X: Observe normal process exit, not merely ptrace pre-exit event
    X->>S: Validate token, expected exit code, matching guard and terminal<br/>result
    X->>S: Publish result clearance certificate
    X->>X: Exit and release final lock descriptors
    O->>C: Later supervised-status
    C-->>O: ready, possibly with historical pending attempt
```

The loop assumes observed normal child exits. Uncertain starts, negative exit
codes (signals), timeout or interruption take the UNKNOWN path below instead.
On timeout/interruption the runner attempts process-group SIGTERM, then SIGKILL
if needed. This does not prove escaped descendants or external effects stopped.
There is no automatic runner retry and no enforced spending cap; Codex may make
multiple provider/MCP connection attempts within its single invocation.

Final observation records HEAD change, staged changes, porcelain worktree status
and ignored status, and stores a binary tracked diff against the base. It is not
a complete archive of untracked/ignored content. Inspect the whole workspace and
actual changes manually. Child logs are closed after invocation; do not infer
power-loss durability of all child output from a terminal result record.

Only `completed` and `failed` reports notify the observer. Successful full-length
write plus flush means the operating system accepted output, not that a person
received or read it. The observer checks unchanged captured harmless-signal
dispositions at delivery; an unexpected delivered signal prevents automatic
clearance. A matching delivery token alone is insufficient: it also requires
actual normal exit (0 for `completed`, 2 for `failed`) and the matching stored
result. The pre-exit ptrace event alone does not satisfy this condition.

Automatic clearance is asynchronous. Immediate status may encounter the still
held lock and return an error; retry read-only status after the observer finishes.
Persistent lock or missing output requires investigation. A normal failed task
can clear, but a known result without confirmed report/exit remains unresolved.

### UNKNOWN, interrupted preparation and explicit reconciliation

```mermaid
sequenceDiagram
    actor O as Operator
    participant C as Foreground CLI
    participant R as Runner and children
    participant X as Exit observer
    participant S as Private state
    alt Timeout, interruption, uncertain launch or workspace/state observation
        R->>R: Attempt group stop when applicable, preserve uncertainty
        R-->>C: unknown with available attempt and logs
        C-->>O: unknown report, exit 3, no delivery token
        X->>X: Exit without result clearance
    else Abrupt foreground loss or failed report delivery/exit validation
        Note over C,X: Token alone cannot authorize clearance after abnormal loss
        X->>X: Preserve unresolved guard, release lock on observer exit
    else Interrupted preparation before guard publication
        Note over R,S: pending-ID.tmp remains, no task launched for that preparation
    end
    O->>C: supervised-status(project, enrollment)
    C->>S: Lock, validate registration and inspect guard/preparation
    S-->>C: unresolved and attempt details, or state error requiring manual<br/>recovery
    C-->>O: Status report, valid unresolved report can exit zero
    O->>O: Inspect original checkout, processes, logs and possible external<br/>effects
    O->>C: supervised-reconcile(attempt, note), after investigation
    C->>S: Lock and describe specified pending attempt
    C-->>O: Pending details, note and warning that this performs no cleanup
    O->>C: APPROVE reconciliation decision
    C->>C: Reload context and require unchanged enrollment binding
    alt Published attempt guard
        C->>S: Write unique operator_reconciled terminal record with note
        S->>S: Publish matching reconciliation clearance certificate
    else Sole interrupted preparation with no other unresolved guard
        C->>S: Preserve raw preparation and reconciliation note in history
        S->>S: Recheck candidate hash/identity, remove matching pending<br/>temporary
    end
    C-->>O: recorded, exit normally and release lock
    O->>C: supervised-status to verify gate, separately authorize any next<br/>action
```

Reconciliation records an operator decision. It neither stops processes nor
cleans the checkout, rolls back changes, proves absence of external effects, or
retries work. The attempt ID must match. A note is required and bounded to 4096
characters. The CLI holds the lock through inspection, approval and recording.
A refusal leaves state intact.

A single validatable interrupted preparation is recoverable through this path,
even if its captured record is incomplete; its raw bytes and digest are retained.
If another unresolved guard exists, reconcile that first. Multiple preparations,
missing/malformed required state or registration/identity replacement require
manual recovery rather than deleting files or running initialization again.
Failures during result, certificate or reconciliation recording must remain
uncertain until inspected; never infer clearance from an attempted write.

### State and status semantics

The diagram is a logical gate model, not a stored enum or a process-status API.
A project lock can temporarily prevent any status query. `unknown` is a run
outcome; `unresolved` describes the gate that blocks a subsequent attempt.

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> Ready: explicit approved init succeeds
    Uninitialized --> ManualRecovery: partial init or invalid existing state
    Ready --> Preparing: approved run, lock and observer ready
    Preparing --> Guarded: publish pending record as unresolved guard
    Preparing --> InterruptedPreparation: preparation left before publication
    Guarded --> TerminalRecorded: observed completed or failed, finish
    Guarded --> Unresolved: unknown, abrupt loss or recording failure
    TerminalRecorded --> Ready: report flushed, matching token, normal exit and valid clearance
    TerminalRecorded --> Unresolved: missing delivery, abnormal exit or uncertain clearance
    InterruptedPreparation --> Ready: explicit reconcile preserves and removes candidate
    Unresolved --> Ready: explicit reconcile records decision and valid clearance
    Ready --> ManualRecovery: required state missing, replaced or malformed
    Unresolved --> ManualRecovery: required state cannot be validated
    note right of Ready
        Empty guard OR historical guard
        with validated clearance
        No acceptance of changes implied
    end note
    note right of Unresolved
        No automatic retry
        Retain evidence and inspect
    end note
```

| Observable result | Meaning / exit behavior |
| --- | --- |
| `supervised-status`: `ready` | Valid empty guard, or a historical guard with valid matching result/reconciliation clearance. Historical `pending` may still be present. Exit 0 reports a successful status query only. |
| `supervised-status`: `unresolved` | Pending preparation, guard without clearance, or uncertain clearance. A valid report still exits 0; inspect its fields, not just the process code. |
| State unavailable/unsafe/locked or malformed required records | Error, ordinarily exit 2. No authority to reset state or start another attempt follows from this error. |
| Run `completed` | Codex and required checks observed successful, workspace observed and terminal result recorded. Exit 0; automatic clearance still depends on delivery and actual exit. Human acceptance remains separate. |
| Run `failed` | Observed normal nonzero command result, or known last-recheck input change before launch. Exit 2; eligible for normal-exit clearance. |
| Run `unknown` | Start, termination, state or observation uncertain. Exit 3, no automatic result clearance. Abrupt loss may provide no report at all. |
| Declined / command error | Generally exit 2; notification failure after report flush returns 3. Partial preparation or already-published guard can still require recovery. |

### Private storage lifecycle

The account home is resolved from the local account database, not redirected by
`HOME` or `XDG_STATE_HOME`. The root is
`~/.local/state/agent-runner/supervised-v1` under that account home. A SHA256 of
the lowercase repository name selects `KEY.json` and `KEY.state/`. Different
checkouts of the same repository/account share this gate; each attempt records
its original checkout. This does not isolate different users on the host or
permit enrollment reuse across projects.

| Location relative to that root | Creation and retained meaning |
| --- | --- |
| `KEY.json` | External registration, published during init, binding repository/context/state ID and state directory device/inode. |
| `KEY.state/identity.json` | Matching state identity and complete context binding; checked on every open. |
| `KEY.state/project.lock` | Exclusive nonblocking `flock`; inherited by observer. Concurrent run/status/reconcile can fail while held. |
| `KEY.state/unresolved.json` | Initially exact empty guard. `begin` atomically replaces it with the new attempt after writing/syncing a preparation. Logical clearance does not erase it. |
| `KEY.state/pending-ID.tmp` | Interrupted prepublication attempt preparation; blocks another begin and is preserved during explicit recovery. |
| `KEY.state/attempts/ID.codex.log`, `ID.check-NNNN.log`, `ID.diff.log` | Exclusively created output logs and tracked diff. Sensitive content stays private and outside Git. |
| `KEY.state/attempts/ID.json` | Stored `completed`/`failed` result with matching attempt inputs; alone does not clear the guard. |
| `KEY.state/clearance-ID-result.json` | Observer-published certificate binding the terminal record hash after validated delivery and normal exit. |
| `KEY.state/attempts/ID.reconciliation-*.json` and `clearance-ID-reconciliation-*.json` | Unique operator decision/note and corresponding clearance. |
| `KEY.state/attempts/ID.preparation-*.record` and `ID.preparation-reconciliation-*.json` | Raw interrupted preparation and recovery decision/digest retained before removing its temporary block. |
| `KEY.state/clearance-prepared-*.tmp` | Certificate staging file; not itself clearance. Interrupted publication requires inspection. |

Private state directories require mode 0700; state files require owner, mode 0600,
regular-file type and validated link count. Reads/writes use directory descriptors
and no-follow flags. New records use exclusive creation, file and directory
`fsync`; the guard uses atomic replace. Clearance writes/syncs a prepared
certificate, hard-links it to the final name, then removes the temporary name.
These are the implemented local-filesystem primitives, not a physical power-loss
proof. A clearance must validate against its terminal record, not merely exist.
Uncertain certificates remain blocking. See the release record for qualification
limits rather than assuming these primitives work on every filesystem.

A new attempt replaces only a logically clear guard, leaving prior logs, result
records and certificates in place. There is no automatic garbage collection,
retry, enrollment migration or state reset. Updating/uninstalling the package
retains private enrollment, attempts, logs and unresolved resources; downgrading
a wheel does not undo effects. Do not commit private state or evidence to Git.

## Original runtime and release scope

The [advisory contracts](automation.md) describe `doctor`, normalized offline
`preview`, selection and the original autonomous design. Valid advisory
configuration reports execution disabled. Live preview remains unavailable.
Those commands do not opt a project into supervised execution. The supervised
path does not enter the native Store, consume native runtime grants or activate
a service. It reuses validated context, not proof that the autonomous gates pass.

The retained native wrapper's unconditional abandon/exit-125 fence remains.
All five original gates are open: complete actual Codex profile and original
membership; real private qualification entry/session/command; whole independent
keeper/containment/recovery; immutable startup closure; actual integrated
success/failure/recovery qualification. RNR-D00/G1–G6 and historical evidence
remain in the [handoff](handoffs/2026-11-24-windows-visible-progress.md).
Production validation has never run. No diagram here authorizes service
activation, another provider call or a new project's opt-in.

## Historical documentation verification

The historical section was traced against `cli.py`, `config.py`, `supervised_inputs.py`,
`supervised_run.py`, `supervised_state.py` and `supervised_observer.py` at the
implementation preserved in commit `a7c5077`, with checkpoint `a84b833` as the
documentation baseline. The trace covers setup, both approval boundaries,
rechecks, guard publication, observer handshake, child execution, result/report,
actual exit and recovery. No new implementation defect was established.

Rendering and link-check outcomes for this documentation change are recorded
in the [current handoff](handoffs/2026-11-24-windows-visible-progress.md). Prior
source/design review, tests and live fixture evidence remain in the release
record; documentation rendering is a separate check and does not repeat or
extend operational qualification.
