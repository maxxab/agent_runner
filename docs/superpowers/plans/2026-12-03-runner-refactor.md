# Agent Runner refactor

[Parent tracking issue #1](https://github.com/maxxab/agent_runner/issues/1)

## Baseline and scope

Start from `2e2907be529555df93661d48af77db73f24b2ca2` on the existing `main` in `maxxab/agent_runner`. Refactor all maintained layers in seven independently verifiable phases. Preserve observable CLI behavior, historic data and fingerprints, native exports, and the original runtime qualification boundaries. The installed coordinator uses the reviewed PyPI release `maxxab-agent-runner==0.1.0rc7` for every phase.

Before dispatch, run `python3 -m unittest discover -s tests -v` on the pre-refactor checkout and retain the actual results. Prior planning verified 260 focused tests and the direct wheel, rebuilt wheel comparison, and two-consumer installation check. These results describe the baseline.

## Phases

1. **CLI and terminal reporting.** Give terminal detection, approval and complete JSON delivery shared ownership outside the CLI and work modules. Separate parsing from dispatch. Verify both entry points, help, invalid arguments, noninteractive refusal, retired commands, short writes, flush failures, and legacy notification after flush.
2. **Stateless issue work.** Separate issue selection, chat execution and terminal approval. Construct the existing Review using named fields. Keep separate GitHub budgets and both launch rechecks. Test named and priority selection, models, credential isolation, changed-input refusal, one ephemeral child, and zero workflow-state writes.
3. **Historical recovery.** Consolidate attempt-history directory access in ProjectState. Preserve descriptor ownership and sync order. Exercise pre-refactor records, interrupted preparation, failed sync, repeated reconciliation and terminal loss.
4. **SQLite journals.** Consolidate schema queries, markers and empty initialization in sqlite_support. Preserve journal-specific limits and replay semantics. Verify older databases, exact replay, foreign schemas, caller-owned transactions, rollback and readback after uncertain commits.
5. **Python control runtime.** Extract workspace, release-allocation, and session-binding operations into named private Store methods. Keep explicit dispatch and worker-owned transactions. Exercise Store.submit retries, conflicts, rollback, capacity, restart recovery, fingerprints and release identity.
6. **First-party native C.** Extract identical owner/error initialization used in five preparer paths. Retain phase-specific state transitions, errors, cleanup, deadlines and exported symbols. Run strict substituted native fixtures and symbol audits, then build installed native artifacts.
7. **Tools, fixtures and packaging.** Split installation checks by archive, consumer and native-build concerns. Extract the per-role preflight operation and share disposable test fixtures where nested setup repeats. Run preflight tests and full discovery. Run the package workflow locally, including strict metadata validation, direct/rebuilt wheel member comparison and both installed-package checks.

## Execution and completion

The parent chat manages the tracking issue and one implementation issue per phase, and commits verified changes locally. The tracking issue holds this plan, the baseline links, the planning chat ID, and the links to all seven issues. Verify the selected phase issue before launch. Run the installed `agent-runner issues --project /home/faris/agent_runner --from-chat` and then one `work --project /home/faris/agent_runner --from-chat --issue NUMBER --chat-model MODEL --related-path docs/superpowers/plans/2026-12-03-runner-refactor.md` invocation for that phase. Resolve MODEL from trusted metadata. Keep issue data stable during startup. Inspect the actual diff and verification evidence before committing a phase locally. Record the outcome and commit on its phase issue, update the tracking checklist, then advance. Inspect any uncertain prior effects before retrying.

Use standard Python naming and keep resource ownership inside existing objects. Keep pure transformations as functions. Record the net first-party production line change, test and vendored line changes separately, and list the removed duplication. Compare final and baseline discovery results and resolve regressions. Preserve the five open operational qualification gates. Pushing, publishing and closing the issue require separate authorization.

## References

Codex chat ID: `01a23d61-257b-7171-ac8b-a599f9e7c1bd` — Review architecture and plan refactoring

[Architecture](https://github.com/maxxab/agent_runner/blob/2e2907be529555df93661d48af77db73f24b2ca2/docs/architecture.md) · [Requirements](https://github.com/maxxab/agent_runner/blob/2e2907be529555df93661d48af77db73f24b2ca2/docs/requirements.md) · [Owner workflow](https://github.com/maxxab/agent_runner/blob/2e2907be529555df93661d48af77db73f24b2ca2/docs/project-owner.md)
