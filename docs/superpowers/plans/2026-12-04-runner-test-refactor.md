# Refactor the agent-runner test system

Tracker: [#11](https://github.com/maxxab/agent_runner/issues/11).
Baseline: `a3a16bfb66a479dbd2f07c80195b501cd32ed2cf` on local `main`.
Codex chat ID: `01a23d61-257b-7171-ac8b-a599f9e7c1bd`.

Keep the existing unittest and CI entry points. Preserve every distinct scenario, variant, assertion, skip, strict native check, and existing release boundary. Restrict implementation to tests, package-verification scripts, and their documentation. Baseline discovery is 1,624 entries for 1,492 distinct definitions by source, class and method. The last complete host verification reported seven skips.

1. **Discovery.** Remove accidental collection of imported TestCases. Extract fixture-only setup and resource ownership starting with DispatchStoreTests; follow for guarded inspection and recorded workflows. Compare discovered case identities and configuration variants. Add a regression check that catches duplicates and works with full and focused discovery.
2. **Python fixtures.** Simplify the stateful Store/journal test lifecycle, reuse existing bootstrap builders, and consolidate repeated failure injections such as fail_state_directory in supervised state. Use classes for resource lifetime, functions for pure data, and preserve visible inputs and assertions.
3. **Native tests.** Share compiler invocation and executable cleanup for genuinely similar drivers. Keep flags, link inputs, timeouts, environment and symbol assertions visible. Remove confirmed duplicate C fixture setup using existing fixture headers where appropriate. Execute substituted or abort-only fixtures; packaged artifacts are build-only.
4. **Package checks and docs.** Reuse temporary consumer and command setup. Preserve independent archive, rebuilt-wheel, CLI, skill durability, and native-build checks. Update the verification walkthrough with focused commands and fixture placement.

The parent creates one issue per phase, launches the installed runner for that issue with this plan and the invoking chat's verified model, and reviews and verifies the diff before committing. Host checks supplement sandbox-restricted checks. Record each phase's verified commit and outcome. Compare final and baseline discovery and line totals by test layer. Run full discovery, strict package metadata, archive parity and both installation checks. Verify changelog and clean checkout. Push, publish and close only with separate authority.
