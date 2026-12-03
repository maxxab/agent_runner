# Owner-selected stateless source verification

Date: 1 December 2026. Assignment `UA-RNR-OWNER-ISSUES-20261201-01`.
This is the evidence record for the stateless source change and its successive
release candidates. The initial terminal-supervised design appears first. The
[rc7 section](#credential-isolation-re-review-in-010rc7) records the latest
candidate checks here. See the [owner guide](../project-owner.md) for today's
workflow and the scope of the parent chat's local commits and issue follow-up.

## Owner-approved change

The owner approved the [design](../superpowers/specs/2026-12-01-owner-selected-issues-design.md)
and [implementation plan](../superpowers/plans/2026-12-01-owner-selected-issues.md).
They explicitly rejected even minimal persistent safety records, then accepted
stateless execution with responsibility each time for checking prior interrupted
effects. New `issues`/`work` refresh current issues, obtain explicit selection,
review current evidence and separately approve one ephemeral task. No saved
selection/progress/approval/attempt/log/result records are created by this flow.

The old RNR-SUP-02 persistent replay gate does not apply to this new mode and
must not be claimed. Existing protected records remain preserved; legacy
status/reconcile remain explicit recovery. Public stateful init/run are retired.
No protected registration, enrollment, consumer trial or runtime evidence was
changed. The original verification used the approved working tree on main.

## Source trace and review

Public CLI opt-in -> current committed config/origin -> abstract live lock ->
fresh GET list -> owner selection -> one in-memory Review -> acceptance/prior-run/
memory-rule attestation -> separate execution approval -> refreshed remote and
final local revalidation -> one anonymous-input ephemeral Codex -> ordered checks
-> terminal-only final observation. This is source review, not runtime proof.

Independent design review closed four clarifications before owner approval.
Independent source review and QA found a local-refresh launch race, incomplete
comment evidence, missing common Markdown link forms, signalling after child
reaping and incorrect exit status after lost final delivery. Regression fixtures
reproduced failures and passed after the corresponding fixes. The reviewer independently reran four targeted regressions and closed all
remaining findings. The earlier local-refresh race was separately rechecked.

Independent QA also verified cross-process repository lock exclusion/release,
no legacy enrollment/state access during a fake run, no runner record files,
and UNKNOWN with no checks after child signal termination. All QA operations
used disposable fixtures; no provider or live consumer operation occurred.

## Verification evidence

Development test outputs and coordinator checkpoint are retained outside tracked
artifacts at `.superpowers/sdd/2026-12-01-owner-selected-issues/` (ignored local
development scratch) and
`/home/faris/.local/state/agent-runner/coordination/20261201-owner-selected-issues/owner-checkpoint.md`.
They contain fixture/test evidence, not production runtime logs.

- Legacy supervised/recovery group: 123 tests passed.
- New fixture groups cover bounded real fake-gh subprocesses, list/priority/
  selection, complete comments/dependencies, current HEAD/documents/diffs/history,
  mutation refusal, one fake ephemeral invocation, ordered checks, no new runner
  state, timeout/UNKNOWN and delivery failures. Full source suite passed:
  **1,594 tests in 446.146 seconds, OK with seven skips**. This includes the new
  fixture groups and preserved legacy tests; skips do not prove capabilities.
- The follow-up stateless audit found that Git status and diff could persist
  index stat-cache updates. The new regression failed before optional Git
  writes and diff index refresh were disabled. All **33 fresh-work fixture
  tests** passed after the fix. The full-suite result above predates this
  targeted fix. The wheel and installation results below are for the rebuilt
  artifact containing the fix.
- `uv build` passed. Isolated installed-wheel checks passed in two disposable
  consumers, including fresh module imports/help/parser/nonterminal refusal,
  retired-init refusal, repeat installation, advisory/recovery compatibility,
  independent native compilation and uninstall preservation. Three native
  artifacts were compiled and **none executed**.

The priority-selection follow-up passed 35 focused fixtures. The subsequent
project review added a regression for a final Git timeout after launch and
updated the CLI help expectations. All 36 fresh-work tests and eight advisory
CLI tests passed on the final source. The broad run ran 1,598 tests with seven
skips. Its only failure was the previous help-text expectation, corrected and
verified in the focused CLI rerun. A second full run was not performed. The two-consumer installed-wheel check passed on the latest
artifact, which shares the existing development version.

```text
dist/agent_runner-0.1.0.dev0-py3-none-any.whl
SHA256 35d167705ccf2f41ae49ca91a936dc991c7b4706a1f1b42fe507cd30058b32ca
```

This digest identifies this offline-checked build; it does not replace or
inherit qualification of the earlier protected reviewed wheels.

## Live checks and remaining limits

The first read-only probe against `maxxab/agent_runner` returned `gh` exit 4
because the process environment had no GitHub credential. A follow-up verified
that the shared standards environment supplies `GH_TOKEN`. With that setting
loaded only into the temporary verification process, the runner's adapter
returned HTTP 200 and a complete listing of zero open issues. The probe
displayed only the status and count. No credential was saved or added to runner
configuration. Live selected-issue, comments, and dependency reads remain
unverified because the repository had no open issue. Fixtures cover those paths.

No provider run was performed. Local help exposes `--ephemeral` and the memory
feature controls, and fixtures verify their requested argv. Actual selected-CLI
session/memory behavior remains an explicit release qualification gate. The
runner cannot guarantee no external program, cache, OS or provider persistence,
descendant containment or spending cap. It has no durable crash/replay block.
No automatic retry, PR, push, merge, deployment, service or native activation
was added. All five original autonomous operational gates remain open.

## Minimum operational release candidate 0.1.0rc1

This candidate is built from the reviewed working tree based on
`65d5f7813a415168e580d4e53f3f220aa3e16c8c`. All 99 packaged source and
resource files matched the checkout byte for byte. The candidate is unpublished.

| Artifact | SHA-256 |
| --- | --- |
| `dist/agent_runner-0.1.0rc1-py3-none-any.whl` | `97a552a11549cff3a765cda1ea64e205a9b231c495bc5d64c0ca9b66f24d6973` |

Branch-qualified GitHub document links now require explicit review. Automatic
link expansion is bounded to issue text, comments and configured documents.
History starts at the reviewed local HEAD and follows up to five first-parent
commits. Issue listing defers dependency reads. Priority selection checks
candidates in order, and selected-issue evidence has a separate request budget.
Pagination accepts GitHub's numeric repository links and reuses the opaque cursor
on the selected named repository route.

The owner selected [User Admin issue #4](https://github.com/maxxab/user_admin/issues/4)
and approved a disposable Ubuntu checkout for this documentation-only trial.
The candidate installed in that checkout and verified the real GitHub list,
configured priority, selected issue, zero comments, zero dependencies, clean
local HEAD `d28fc200dfd8e20e18835103268de74a035642f4`, and the five-commit history.
The owner confirmed responsibility and separately approved one run. Codex CLI
0.162.1 authenticated with the restricted environment and started with
`gpt-6.1-sol` at medium effort. The runner reported `failed` and exited 2.
The checkout remained clean and the documentation check did not establish
acceptance. Terminal output was clipped before the causal detail could be
verified. No new files appeared in the observed local Codex session,
archived-session or memory directories. The session ID was absent from the
local session index and history files. No runner or direct Codex child remained
at follow-up.

The final wheel passed the installation check in two disposable consumers.
Focused verification passed 39 fresh-work tests, 18 GitHub tests and eight CLI
tests. A live read of GitHub's public `cli/cli` repository followed a cursor on
the named route and returned two disjoint HTTP 200 pages of 100 rows each.

The standalone installed `issues` command also listed issue #4 and exited
successfully without selection. The owner authorized a separate diagnostic
attempt. The runner refreshed the review and waited for a new execution approval.
Using the same wheel, checkout and configuration, Codex exited 0 and the
`trial_note` check exited 0. The terminal reported `completed`.
The disposable checkout retained exactly the expected note and backlog edit.
The original User Admin checkout remained clean. The diagnostic run created
no files in the observed local Codex sessions, archived sessions or memories
directories. No runner workflow records appeared in the trial checkout.
Provider retention was outside the local observation. No changes from the
trial were published. On 1 December 2026 the owner reviewed and accepted the
two local changes as evidence that the minimum workflow completed.

The broader sweep ran 1,601 tests with seven skips and four errors in older
control, native held-input, protected-client and runtime-configuration tests.
All four passed when rerun together in isolation. The broader sweep did
not produce an all-green result.

## Chat-started candidate 0.1.0rc2

The owner requests work in chat, then names an issue or selects priority order.
The chat workflow removes routine terminal prompts and the operator checks
file. The ephemeral agent chooses tests from project evidence and reports the
results. It surfaces consequential uncertainty to the owner.

The wheel installed in two disposable consumers. SHA-256
`8f7a859a4a058102056f85ec6db7ba89dc9b7f3f8217be0ded754643eb7dbf72`.
The 43 focused fresh-work tests cover prompt-free listing, both selection
paths, refusal when selection is missing and delegation of verification to one
ephemeral child. Eight advisory CLI tests cover the existing commands and help.
The revised chat path has fixture and installation evidence. The earlier
accepted User Admin trial covered the 0.1.0rc1 terminal-supervised workflow.
This candidate was superseded before a live run of its chat workflow.

## Chat workflow re-review and candidate 0.1.0rc3

| Step | Verified behavior |
| --- | --- |
| Install and discover | The project-local wheel lists issues from chat without terminal input or a child launch. |
| Select | Work requires an explicit current issue number or an explicit priority choice. Fixtures cover both choices and refusal without a selection. |
| Review | The runner reads the issue and current Git evidence. It compares a SHA-256 of staged Git entries and preserves filenames that contain non-UTF-8 bytes. |
| Execute and verify | The installed test double received the issue, ephemeral flags and verification instructions, created the expected note and reported its check result without a checks file. |
| Finish or stop | Post-run HEAD, origin or checkout identity drift returns an unknown outcome. The installed test created no runner workflow files. |
| Compatibility | The installer verified terminal refusal, historical recovery boundaries, repeat installation and uninstall in disposable checkouts. |

Wheel SHA-256
`d7cbe13efcd810a0dbae628e4fcc35f4cf7cf1db5153684a5f118e19439b408d`.
The wheel installed in two disposable checkouts and the chat fixture passed
through the installed CLI. All 106 relevant source tests passed, covering chat,
GitHub, configuration, CLI and terminal recovery. Ten Markdown files passed
link and fence validation. This candidate was superseded before a live GitHub/Codex run.

## Final source review and candidate 0.1.0rc4

| Step | Final review |
| --- | --- |
| Install | The packaged CLI, Python imports and project-local venv were verified in two disposable checkouts. |
| Start in chat | The canonical skill resolves to the shared source. The installed fixture lists open issues without starting the child. The obsolete owner-review message was removed from the issue rows. |
| Select and review | Issue number or priority is explicit. The runner refreshes GitHub and local evidence before launch. A malformed comment author now produces a bounded review error. |
| Work and test | The installed fixture verified one ephemeral child, agent-selected checks and a check result with no owner checks file. |
| Report and recover | The chat reads the result and inspects the checkout. An unknown outcome requires inspection before another attempt. No runner workflow files were created. |
| Compatibility | Terminal-supervised noninteractive refusal, legacy compatibility, reinstall and uninstall were checked in the disposable environments. |

Wheel SHA-256
`554ebb16a40ba6417773b6be22671cc6fd69158429076f2e7be07ab834978abc`.
The installed chat workflow uses GitHub and Codex test doubles. A disposable
in-place upgrade from 0.1.0rc3 to 0.1.0rc4 preserved the project configuration
byte for byte. This candidate also passed the live disposable trial below.

The full local suite ran 1,608 tests in 458.562 seconds and passed with seven
skips. Ten active Markdown documents passed link and fence checks. The wheel’s
99 packaged source and resource files matched the reviewed checkout.

### Live chat workflow and issue closure

On 1 December 2026 the same 0.1.0rc4 wheel was installed in a new disposable
User Admin checkout at local HEAD `9c50a2f4fbe9ba36d868bc58be6e0e2045f9feeb`.
The installed `issues --from-chat` listed open issues including
[User Admin #5](https://github.com/maxxab/user_admin/issues/5) and exited
without selection or a child launch. The chat selected that qualification issue
with `work --from-chat --issue 5`. One ephemeral Codex CLI 0.162.1 invocation
used GPT-6.1 Sol with medium reasoning and exited 0. The runner reported
`agent_finished`. No terminal approval or operator checks file was used.

The child derived the required `trial_note` check from the committed plan and
reported passing checks. Its first UV attempt encountered a read-only cache.
The retry succeeded and the child removed the empty virtual environment it
had created. Independent review repeated the content, local-link, whitespace,
HEAD and diff-scope checks. Only the result note and backlog entry remained
changed in the disposable checkout. The original User Admin checkout remained
clean at its original HEAD.

Observed local Codex session, archive and memory directories had no new files.
The trial session ID was absent from the local index and history. The trial
created no observed runner workflow records or legacy state files. These are
local observations of this specific run. After verifying acceptance, the chat
closed issue #5 and read back GitHub state `CLOSED` with reason `COMPLETED`.
The disposable edits were retained locally.

All 46 focused fresh-work tests also passed after issue closure.

## Chat model selection in 0.1.0rc5

Chat work passes the invoking chat's effective model identifier to Codex. A
different model explicitly requested by the owner takes precedence. The runner
validates the identifier before GitHub inspection, reports the requested model,
and stops on rejection without trying a fallback. Terminal supervision retains
the existing model and effort settings from its checks file.

All 92 relevant source tests passed. Installation checks passed in two
disposable checkouts. The installed simulated child verified that the chat
model reached Codex as an explicit argument. No live provider call was made
for this version.

Wheel SHA-256
`2c8886db1a9409e7a5d9537a265c330410e7f809a276577948d5744dbcce830c`.

## Default GitHub credentials in 0.1.0rc6

The runner uses an explicit owner-provided environment file first, then an
inherited GitHub token, then `~/development-standards/.env.local`. If no token
is found, GitHub CLI can use an existing host sign-in. Missing or rejected
authentication explains the owner-file and Ubuntu sign-in options. Environment
files are parsed for one literal `GH_TOKEN` assignment. The value is passed to
GitHub CLI without being added to the runner's environment or the Codex child.

With inherited tokens removed, the live issue-list command successfully read
User Admin and showed open issue #6 using the default shared file. The command
ended without launching a child. All 52 fresh-work tests and eight advisory CLI
tests passed. The wheel built using the offline cache and installed in two
disposable consumers. The installed simulation verified the explicit-file
override and confirmed that the Codex child received no GitHub token.

Wheel SHA-256
`bcb6129f5704c09cbec9853f2de2b3abfc914a4f9798540696ef8f80263df2eb`.

## Credential isolation re-review in 0.1.0rc7

| Step | Verified result |
| --- | --- |
| Select credentials | The explicit owner file overrides inherited tokens. The shared file supplies the default token when neither is inherited. A missing shared file permits an existing GitHub CLI login. |
| Handle failure | Missing authentication and HTTP 401 show the owner-file and Ubuntu sign-in options. The rejected response body is omitted. |
| Isolate processes | Both Codex capability probes use the same environment allowlist as task execution. The regression reproduced token inheritance in the previous probes and passed after the fix. |
| Install and exercise | The wheel installed in two disposable consumers. Its installed simulation checked that neither GitHub token variable reached the probes or task process. |
| Verify live reads | The installed candidate listed User Admin issues #4 and #6 with both token variables absent from its launch environment. It selected no issue and did not start work. |

All 55 fresh-work tests and eight advisory CLI tests passed. A live Codex
work run was outside this review. Wheel SHA-256
`ef9b2af21264731f4a519248b91f4c3443d7b34141fd726e5d56edd2cbded753`.

## Public PyPI release of 0.1.0rc7

On 3 December 2026 the renamed distribution
[`maxxab-agent-runner==0.1.0rc7`](https://pypi.org/project/maxxab-agent-runner/0.1.0rc7/)
was published from [tag v0.1.0rc7](https://github.com/maxxab/agent_runner/tree/v0.1.0rc7)
at commit `980188c3cf6dc374d19cae08ec67f7c84c232662`. The
[tagged GitHub run](https://github.com/maxxab/agent_runner/actions/runs/46998566245)
passed source and installed-package checks and verified both artifacts before
PyPI rejected the Trusted Publisher exchange. A one-time authenticated Twine
upload published the same files. This upload carries no Trusted Publishing
attestations. Future tag-triggered uploads need the PyPI Trusted Publisher
registration for `maxxab/agent_runner`, workflow `release.yml`, environment `pypi`.

| PyPI file | SHA-256 |
| --- | --- |
| `maxxab_agent_runner-0.1.0rc7-py3-none-any.whl` | `19a120fa5599be5a79357ea33242d8ddb8197ff98302df67f2bd2770f2556372` |
| `maxxab_agent_runner-0.1.0rc7.tar.gz` | `15efcb8dac1f9a5ba207f533c9db17fbdb8af9f6ec0a4c436707f30606c6979f` |

Both hashes matched PyPI's release metadata. A fresh project-local Python
environment installed the pinned wheel from public PyPI. Distribution metadata,
the isolated import path, `agent-runner --help`, and
`agent-runner issues --help` passed.
