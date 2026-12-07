---
name: agent-runner
description: Use when a project owner asks to install, configure, inspect, update, uninstall or recover the dedicated agent_runner package, create a GitHub issue or resume issue work in an opted-in project, or continue its runner implementation. Excludes unrelated agent tools and automatic adoption into other projects.
---

# Project-owned agent runner

Read the [owner guide](https://github.com/maxxab/agent_runner/blob/main/docs/project-owner.md)
for configuration, work and recovery. Use an absolute path to the owner's selected Git project.

## Install and prepare a project

1. Confirm the owner's chosen project and opt-in. With Git, Python 3.12 or newer
   and uv available on Linux or WSL2, set `RELEASE` to the reviewed published
   release that provides setup and run:

   ```sh
   uvx --from "maxxab-agent-runner==$RELEASE" agent-runner setup --project "$PROJECT"
   ```

   Setup installs the pinned release in `$PROJECT/.agent-runner/venv` and
   registers this skill in `~/.agents/skills/agent-runner/`. It leaves the
   runner idle. The owner guide also covers reviewed offline wheels and plain
   pip installation. Preserve any conflicting skill at the reported path.
2. Review the committed runner configuration and instruction documents at
   the project's current HEAD. Use an existing `GH_TOKEN`, `GITHUB_TOKEN`,
   or GitHub CLI sign-in. An owner-provided file containing a literal
   `GH_TOKEN` can be passed to `issues` and `work` with `--github-env-file`.
   Keep token values out of chat and output.
3. Use the selected project's absolute paths and its installed runner.
   Fresh work requires no private enrollment. Preserve historical enrollment
   and state for explicit recovery.

## When the owner asks the chat to create a GitHub issue

1. Confirm the opted-in repository from the project's committed runner
   configuration and matching Git origin. Create an issue only on an explicit
   request. Check for an issue with a matching title and scope in that
   repository before creating one to avoid duplicates.
2. Use the chat's existing GitHub CLI access with permission to create issues
   in that repository. When this access is available, create the issue directly
   without opening a submission form. Supply the exact repository, title, and
   full body so the command runs without prompting:

   ```sh
   GH_PROMPT_DISABLED=1 gh issue create --repo "$REPOSITORY" --title "$TITLE" --body-file "$BODY_FILE"
   ```

   Use an existing GitHub CLI sign-in or an owner-approved credential. Keep
   tokens out of commands, issue content, and output. If access is unavailable
   or the permitted route requires human confirmation, report the specific
   blocker. After an uncertain write, retry only after confirming that the
   first write did not create the issue.
3. Read back the result to verify the repository, issue number, and title, then
   share its GitHub link. Issue creation belongs to the parent chat. The runner's
   GitHub access is read-only. If the owner also asked to work on the new issue,
   use its confirmed number as the selected issue and follow the workflow below.
   A creation-only request ends after reporting the issue.

## When the owner asks the chat to resume work

1. The owner's request to read this skill and resume in an opted-in project
   starts the issue review. Identify the Git root and use the installed
   `agent-runner issues --project "$PROJECT" --from-chat` to list current
   issues and priorities. Ask the owner to name an issue number or say to
   work in priority order. Use a choice already given in the chat. If priority
   selection finds no eligible issue, ask the owner for an issue number.
2. For a named issue, read the issue history and verify chat references before
   launch. For priority selection, read that history once the runner reports
   its selected issue number. Wait until the child has started before writing
   a chat reference to GitHub so startup rechecks see stable issue inputs. If
   child startup cannot be observed, record the reference when work stops.
3. Check the current checkout and process evidence for uncertain previous
   effects. Resolve the invoking chat's effective model identifier from trusted
   runtime metadata. Pass it as `--chat-model MODEL`. If the owner explicitly
   requested a different model, pass it as `--model MODEL` instead. Those
   options apply only to work. If neither identifier is known, explain the gap
   and ask for the exact model. A local Codex default or a model guessed from
   a display label cannot establish the chat model.
   Start `agent-runner work --project "$PROJECT" --from-chat --issue NUMBER --chat-model MODEL`
   for a named issue, or use `--priority` when the owner requested priority
   order. The runner refreshes the issue list and reviews the latest five
   first-parent commits at local HEAD. Routine work needs no terminal approval.
4. Let the ephemeral agent derive and run suitable checks from the issue, plan
   and trusted project definitions. Routine tests need no owner approval. A
   short preview is optional. If the runner cannot start, or the agent reports
   a consequential unresolved requirement, authority conflict or prior effect,
   explain the specific decision needed. Resolve routine problems yourself.
5. Read the agent's final report and inspect the resulting checkout. Summarize
   the changes and actual check results in simple bullets, including any checks
   that could not run. An `agent_finished` result means the child exited
   successfully. Check the agent's report before declaring the task complete.
   Inspect an unknown outcome before another invocation. Keep no runner task
   state or test plan between invocations.
6. After the runner exits, the parent chat commits verified work locally.
   The owner's issue selection authorizes this routine commit in the chat
   workflow, subject to project rules and any owner instruction to leave edits
   uncommitted. Confirm the intended checkout and review the actual changes
   against the issue's acceptance criteria. Commit only completed changes
   whose required checks passed on the content being committed. Independent
   changes may be committed separately when each meets its own acceptance
   criteria and has passing checks. Verify and commit dependent changes together.
   Inspect the working tree and index, stage only the issue's verified paths
   or hunks, and review the staged diff. Follow project commit conventions and
   hooks. Verify the resulting commit before reporting its hash. Skip the
   commit if there are no changes. Preserve unverified edits
   when required checks fail or cannot run, the scope is unclear, or the outcome
   is still uncertain. Report any commit failure with the remaining local edits.
   Pushing requires separate owner authorization.
7. Follow [GitHub Issue Progress Updates](#github-issue-progress-updates)
   during the work, when the attempt ends, and before any authorized closure.

## GitHub Issue Progress Updates

The parent chat must maintain accurate, meaningful comments throughout the
lifecycle of the relevant GitHub issue. This applies to owner-authorized
issue work done directly by the chat or through a runner child. The parent
owns these writes. The runner's GitHub adapter is read-only. Confirm the
repository and issue number before each write. Use authorized noninteractive
GitHub access for reference writes, comments, and closure when available.
To post a comment with GitHub CLI, use
`GH_PROMPT_DISABLED=1 gh issue comment "$ISSUE" --repo "$REPOSITORY" --body-file "$BODY_FILE"`.

1. Post an update when significant work is completed, an important technical
   decision or change of plan is made, a problem is found or resolved, or a
   meaningful test result becomes available. Post at the checkpoint while
   work is ongoing. Related events at one checkpoint can share an update.
   For a runner launch, wait for confirmed child startup or evidence of
   active child work so comments do not change issue inputs during startup
   rechecks. The issue selection and `chat-work` JSON appear before the
   child starts. If startup remains unconfirmed, post the outcome when the
   attempt stops.
2. Keep each update factual, concise, and traceable. Include, as applicable,
   completed work and implementation details, decisions and why they were made,
   deviations from the plan, problems, blockers, solutions, actual test
   results, related references, remaining work, and the next step. Use exact
   checks and results where useful. Give commit hashes and whether they are
   local or confirmed pushed. Explain edits that remain uncommitted. Link
   relevant documentation and pull requests. Keep secrets and raw logs out
   of comments.
3. Post one outcome comment when an attempt finishes or stops, including
   blocked, failed, interrupted, or unknown outcomes. State which required
   checks could not run and what remains to do. A significant checkpoint that
   coincides with the outcome may be recorded in that same comment.
4. Before closing an issue, post and verify a final completion summary. Confirm
   how each acceptance criterion was satisfied, the actual test results,
   documentation updates, related pull requests, and any separate follow-up.
   State when any of these do not apply. The outcome comment may also be the
   final completion summary if it contains all of this evidence. Close only
   with separate owner authorization and after all acceptance criteria are
   satisfied and the summary is confirmed on GitHub. Apply the same checks
   before an action that will close the issue automatically, such as merging
   a linked pull request that closes it. Read the issue back after closure
   to verify that GitHub records it as completed.
5. Listing issues alone makes no writes. Honor read-only requests and project
   permissions. If posting is unavailable or the issue cannot be verified,
   report the outcome and missing update in chat. After an uncertain write,
   re-read the comments for a comment write or the issue state for a direct
   closure. For an action that can close the issue automatically, also check
   whether that action happened. An open issue alone cannot tell you whether
   a pull request was merged. Retry only after confirming the intended write
   did not land. Report unresolved delivery or closure in chat.

The purpose of these comments is continuity, traceability, transparency,
accountability, and knowledge preservation. Another developer or AI agent
must be able to pick up the issue from its body and comments and understand
what was done, why, how it was verified, and what remains.

### Record parent chats on the selected issue

The parent chat handles these GitHub writes as part of selected work, within
the project's permissions. Listing alone makes no writes. Honor any request
for read-only GitHub access.

1. Verify the repository and selected issue number. Before a start write,
   confirm the issue is still open. Read the issue body and all pages of
   comments. Use earlier references to read relevant turns through
   the supported Codex chat tools when useful and available. Verify prior work
   against the issue and checkout. Treat earlier chats as context and keep
   current authorization separate.
2. Get this parent chat's thread ID from trusted Codex metadata, such as
   `CODEX_THREAD_ID` in the parent runtime environment when available. Compare
   the exact ID against references in the issue body and comments. If present,
   leave the references alone even if the title changed. Use this format:

   ```text
   Codex chat ID: `<thread-id>`
   ```

   Append ` — <chat title>` only if the title is useful and safe to share with
   the issue's audience. When needed for lookup and safe to share, append
   ` (Codex host ID: <host-id>)` using verified metadata. Keep transcripts and
   private details out of GitHub.
3. If the verified ID is absent from the issue and work has already stopped,
   put the line in the outcome comment. Otherwise, if the issue has no recorded
   Codex chats, add the line under the issue body's **References** heading,
   creating the heading if needed. Use the
   latest body and preserve the owner's text. If the body cannot be edited but
   comments are permitted, post the line in a short start comment. If another
   Codex chat is already referenced, add a short “Resumed work on this issue.”
   comment with the new reference.
4. If the ID or issue history cannot be verified, or writes are unavailable,
   explain the missing reference in chat and continue authorized work. If a
   write's delivery is uncertain, re-read the issue body and comments before
   retrying. Retry only after confirming the intended write did not land.

GitHub references help locate previous chats. The outcome comment must still
carry enough evidence for a later chat to continue if chat access is unavailable.

Use the owner guide for updates, uninstall and explicit legacy recovery.
`doctor` and offline `preview` are advisory. Legacy `supervised-status` and
`supervised-reconcile` exist only for historical recovery. Public stateful
init/run are retired.

### If the CLI rejects the chat model

When Codex returns `model_not_in_accessible_catalog`, check the actual executable
the runner resolves from the launch environment's PATH and its version. The
desktop and standalone CLI can be different versions on the same host. Compare
the available versions and, when a shared standalone update is authorized, use
the supported `codex update` command for that installation. If the standalone
update is unavailable and the desktop already supplies a compatible CLI, use
the desktop-managed CLI through the launch PATH. Verify access with a read-only
ephemeral CLI invocation in a disposable directory using the same model and
authentication, with no project or issue input. A UI label or cached
catalog entry does not prove that the standalone CLI can run the model. If the
provider still rejects the model, report the exact rejection and use the existing
owner model-selection procedure.

## Continuing runner development

In a runner source checkout, follow its AGENTS.md and
[maintainer handoff](https://github.com/maxxab/agent_runner/blob/main/docs/maintainer-handoff.md).

## Discovery

Open a fresh Codex session after setup and invoke `$agent-runner`, or read
`~/.agents/skills/agent-runner/SKILL.md` directly in the current session.
The installed skill is shared by the owner's opted-in projects.
