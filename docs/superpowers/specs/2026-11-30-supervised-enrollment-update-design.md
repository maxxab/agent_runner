# Approve a new supervised project revision

**Superseded direction, 1 December 2026:** this unapproved proposal is not the
solution selected by `UA-RNR-OWNER-ISSUES-20261201-01`. The owner instead requires
fresh issue discovery and zero workflow persistence, and accepts the stateless
execution limits. See the [replacement design](2026-12-01-owner-selected-issues-design.md),
which is implemented in current source. This file retains the historical
proposal and the reason it was considered.

## Problem and verified cause

`automation/supervised_state.py` keys registration by repository, but hashes the
entire enrolled context into its binding, including the approved commit.
`open_project` rejects another binding and `initialize` refuses existing state.
The retained User Admin registration matches its approved `7927a17` context;
a context for the current `1471d86` source does not match. Installing the same
wheel in another folder does not change this account-level registration.

## Goal and scope

Allow an operator to approve a fresh trial at a new committed revision of the
same repository, while preserving existing attempts, results, clearances and
state identity. Keep all per-run terminal approvals and uncertainty blocks.
Use the existing runner checkout and main branch; no new branches or worktrees.
Do not change native-runtime gates, other projects, credentials or global settings.

## Approaches

Reusing the old enrolled revision works with the current release, but does not
test the owner's latest code. Deleting/reinitializing registration would discard
identity/history and bypass uncertainty safeguards; reject that approach.
The proposed fix is one explicit enrollment-update command. The owner requested
the latest-code fresh start; this technical design still needs approval.

## Proposed behavior

Add `supervised-update-enrollment` with explicit new project/enrollment,
previous project/enrollment and a bounded operator note. Validate both private
enrollments through the existing configuration loader, require the same
repository and current host, and refuse an unchanged binding. Do not discover,
invent, overwrite or modify an enrollment file.

Load the prior committed context without changing its checkout. Open its existing
state using the normal repository lock and require `inspect()` to return ready.
Refuse lock contention, interrupted preparation, missing/malformed records or an
uncertain attempt. Preserve the original recovery/reconciliation process.

Use the existing trusted-checkout warning before any new-checkout inspection.
Require the new checkout to be clean at its enrolled commit with the reviewed
origin and ignored files. Show both revisions, configuration digests, checkout
paths, state location and operator note, then require foreground `APPROVE`.
Decline/nonterminal input must leave protected state unchanged.

Keep the original state directory, lock, immutable identity and all historical
files. Introduce a strictly validated versioned registration that separates its
original identity binding from its current approved enrollment binding. Retain
legacy reading for unchanged version-1 registrations; an old runner must reject
the updated format rather than silently accept it.

Before changing the active binding, durably retain an immutable transition
receipt containing old/new bindings, revisions, config digests, the already-cleared
prior guard, timestamp and note. Only a previously verified cleared/empty guard
may become the empty guard. Atomically replace and fsync the active registration
as the final activation step. Failures must leave the old or new fully validated
registration usable, or refuse operation with explicit recovery evidence; never
guess success after uncertain persistence. Retain incomplete transition evidence.

Updating enrollment starts no child, clears no unresolved attempt, resets no
consumption or history, and grants no provider run. The old enrollment ceases to
authorize a new attempt after successful update.

## Verification and delivery

Write temporary-home regression tests first: version mismatch reproduction,
approved ready-state update, retained history/identity, old-binding refusal,
successive updates, unchanged/nonterminal/declined input, different repository,
bad private inputs, lock contention, unresolved/preparing state and interrupted
filesystem operations. Add CLI tests using existing fixture terminals, with no
real provider, host-state mutation or automated live approval.

Document the command and walkthrough prerequisite. Verify the integrated state,
CLI, observer and packaging boundaries; build a separately identified wheel and
verify its installation before proposing a live registration update. Record
source/test outcomes separately from actual operator migration. User Admin's
setup/config commit and private enrollment must be reviewed before use; preserve
the original enrollment. Only after the operator approves the displayed update
can walkthrough step 2 establish readiness. No supervised task runs in this fix.
