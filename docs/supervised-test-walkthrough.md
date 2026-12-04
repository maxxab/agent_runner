# Verify the Agent Runner workflow

Follow the [owner guide](project-owner.md) to install a reviewed release or
local wheel. For `0.1.0rc8` or later, start with [setup](#standalone-setup). Use the
[chat-started checklist](#chat-started-work) for the normal workflow or the
[terminal-supervised checklist](#terminal-supervised-compatibility) for the
optional workflow with a checks file and separate approvals. Use disposable
issues and a clean, opted-in checkout for live tests. The [User Admin trial](releases/2026-12-01-owner-selected-stateless-source.md#live-chat-workflow-and-issue-closure)
records what was verified on the earlier candidate.

## Standalone setup

1. Create a disposable Git checkout and use the owner guide's setup command.
   For the local `0.1.0rc8` candidate, use the reviewed-wheel command.
2. Verify that setup reports `.agent-runner/venv/bin/agent-runner` in the
   checkout and `~/.agents/skills/agent-runner/SKILL.md` for the current user.
   Repeat setup with the same candidate and confirm both paths still work.
3. Open a fresh Codex session and confirm `$agent-runner` is available. Then
   review and commit the disposable project's configuration before trying issue work.

## Chat-started work

1. In an opted-in disposable checkout, ask the chat to read the skill and resume
   work. Verify the installed version and select a small test issue
   with a trusted local check described in its plan.
2. Verify that `issues --from-chat` lists open issues without a terminal prompt.
   Verify that `work --from-chat` requires either `--issue NUMBER` or `--priority`,
   and that each choice selects the intended current issue.
   Verify that `--chat-model` reaches Codex, an explicit owner `--model` takes
   precedence, and missing model information stops before launch. Verify that the shared
   GitHub credential or an owner-provided file supports issue listing and
   that both inherited GitHub token variables stay out of the Codex capability
   probes and task environment.
3. Verify that the child assesses the latest local history, derives checks
   from current project evidence and runs them without terminal input.
4. Review the final changes and the agent's check results. A critical ambiguity
   should be surfaced to the chat, with no fabricated check result. Verify that
   no runner workflow records or resumable local session are created.
5. Verify that a changed HEAD, origin or checkout identity is reported as an
   unknown outcome. Inspect the checkout before a new invocation.
6. After the runner exits, verify that the parent commits only the issue's
   accepted changes with passing required checks. Inspect the commit and
   confirm that it is local. Repeat with a failed or unavailable required
   check, an uncertain outcome, and an owner request to keep edits uncommitted.
   In each case, verify that affected edits are preserved and the parent
   explains why it skipped the commit. With no changes, expect no commit.
   For independent work, verify that a passing change can be committed on
   its own when its checks cover the content being committed.
7. On a disposable issue with no chat reference, verify the first parent adds
   one `Codex chat ID` line under **References**, preserving the existing body.
   Resume in the same chat and verify that the ID is not added again. Rename
   the chat and confirm the ID still prevents a duplicate.
8. Resume from another parent chat and verify it adds a start comment with
   its own ID while preserving the earlier reference. Repeat with a third
   chat and verify it can locate both earlier chats when it has access. For
   priority selection, verify the reference goes on the issue actually selected
   by the runner and the write waits for child startup or the end of the attempt.
9. Verify the parent posts one evidence-based outcome comment on completion
   or stop, including a new reference if it could not be recorded earlier and
   can now be verified. For a stopped run, include the blocker or uncertainty
   and only observed results. Simulate an uncertain write and confirm that the
   chat checks for delivery before retrying. Verify that listing alone and
   read-only requests produce no writes, and that the issue stays open unless
   the owner separately authorized closure. With no verified chat ID, expect a
   notice in chat and an outcome comment without a chat reference when writing
   that comment is permitted. Confirm the comment reports the commit hash
   and publication status, or explains why edits remain uncommitted.

## Terminal-supervised compatibility

1. Set `PROJECT` to the absolute path of a trusted opted-in checkout and
   `CHECKS` to the owner-controlled checks file. Set
   `RUNNER="$PROJECT/.agent-runner/venv/bin/agent-runner"`. Verify the candidate
   version, wheel digest and committed configuration. Preserve existing changes
   and historical records.
2. Run `"$RUNNER" issues --project "$PROJECT"` in a foreground terminal.
   Review the trust/read opt-in and type APPROVE. Verify the refreshed list
   includes every open issue within complete bounded pagination, with priority
   labels or unknown/ambiguous priority, readiness blockers and a dependency status of `not_checked`. It must not
   select an issue or launch a task. An empty list means no work to select.
3. For a separately authorized test task, run
   `"$RUNNER" work --project "$PROJECT" --checks "$CHECKS"`.
   Approve the inspection and verify the list is refreshed again. Select a real
   open issue number yourself. Prefer a small issue with clear acceptance.
   For the priority route, type `priority` instead. Verify the runner displays
   the highest configured eligible priority (lower issue number on a tie), and
   still requires separate execution approval.
4. Review current issue/comments/dependencies, instruction links, HEAD, index,
   tracked changes, untracked/ignored paths and the latest five first-parent commits starting at local HEAD, or fewer for a short history.
   Add explicit `--related-path` options for source context. Verify that a GitHub link to a different ref is surfaced as unresolved. Missing required instructions,
   unaccepted prerequisites, unknown/open dependencies or dirty execution inputs
   need resolution; do not erase changes or bypass state to make a test pass.
5. Verify issue selection alone starts no Codex. To test refusal, decline the
   responsibility statement or final execution approval and verify no task runs.
   On another invocation, verify no old issue choice is reused.
6. Only after authorization for an actual run, confirm current prerequisite
   acceptance/instruction completeness and prior-run responsibility. Approve the
   displayed task, checks, limits, executable and model settings separately.
   Verify current inputs again; changed evidence must refuse launch.
7. Observe one fresh ephemeral Codex session, then required checks in order.
   Review terminal output and final checkout changes. Completion means commands
   passed, not accepted edits. UNKNOWN/missing output requires manual process,
   checkout and external-effect inspection before a new approval.
8. Compare the runner workflow paths and the selected Codex profile’s session,
   archived-session and memory directories before and after the run. Record any
   unexpected changes and verify the task result and local diff by hand. Record
   owner acceptance separately from the observed command exit codes.

The runner cannot remember an interrupted task across invocations. This limit
was explicitly accepted by the owner. Do not look for a saved stateless run in
legacy supervised-status, and do not claim external programs/providers retain
no data. Existing historical records stay preserved.

## Repeatable local checks

Run the checks for the boundary you changed from the runner source checkout.
Keep `-s tests` when filtering by filename so discovery resolves the shared
fixtures the same way as the full suite.

```sh
# Standalone setup and its user skill
python3 -B -m unittest discover -s tests -p 'test_setup.py' -v
# Fresh issue selection and work
python3 -B -m unittest discover -s tests -p 'test_automation_fresh*.py' -v
# Duplicate unittest discovery
python3 -B -m unittest discover -s tests -p 'test_discovery.py' -v
# Native Python drivers and their C fixtures
python3 -B -m unittest discover -s tests -p 'test_automation_native*.py' -v
```

Run the fresh CLI cases on a host that permits abstract Unix sockets for the
live lock. The native drivers require a C compiler and enforce their own host
prerequisites.

Keep reusable Python fixtures in `tests/` as helpers or fixture-only classes.
Store and journal setup live in `tests/dispatch_store_fixture.py` and
`tests/sqlite_journal_fixture.py`. Keep C fixture sources and shared headers in
`tests/native/`, with their Python drivers in `tests/`. The drivers share
`tests/native_fixture.py` for common compiler invocation and cleanup. The C
fixtures exercise substituted or abort-only paths.

For the installed-package check, build a fresh local wheel and pass it to the
verification script:

```sh
uv build
python3 -B scripts/check_installation.py dist/maxxab_agent_runner-0.1.0rc8-py3-none-any.whl
```

The installation check inspects wheel contents, exercises installed CLI and
standalone setup in disposable Git projects, verifies that the user skill
survives removal of a project environment and the setup cache, and builds the
packaged native artifacts without executing them. Its consumer helpers live in
`scripts/check_installation.py`. The full [package workflow](../.github/workflows/package.yml)
runs unittest discovery and strict distribution metadata checks, compares the
release wheel with one rebuilt from the source archive using
`scripts/check_release.py`, and runs the installation check on both wheels.

Use the [historical release record](releases/2026-11-25-supervised-first-release.md)
for the earlier stateful trial and recovery evidence.
