# agent_runner

Dedicated runner project, extracted from development-standards. Current source
adds fresh owner-selected GitHub work with **no runner workflow persistence**:

Ask the chat to read the **agent-runner** skill and resume work in an opted-in
project. The skill starts the installed runner with this command.

```sh
agent-runner issues --project /absolute/project --from-chat
agent-runner work --project /absolute/project --from-chat --issue NUMBER --chat-model "$CHAT_MODEL"
```

The runner lists current issues. The owner names an issue or tells the chat to
use priority order, which the chat passes as `--priority`. One ephemeral Codex invocation reviews the selected
issue, does the local work and chooses checks from the issue and plan. The chat
reports the results. The chat supplies its effective model identifier. An explicit
owner model request takes precedence. Keep owner questions for consequential uncertainty or
actions outside the authorized scope.

The unpublished **0.1.0rc7** candidate adds automatic GitHub credential discovery.
The 0.1.0rc4 chat workflow passed the live User Admin trial.
See the [owner guide](docs/project-owner.md) and [release evidence](docs/releases/2026-12-01-owner-selected-stateless-source.md).
Automatic service startup and the original hardened runtime remain unavailable.

For a simple explanation and a small example task with a verification checklist,
use the [supervised test walkthrough](docs/supervised-test-walkthrough.md).

The [architecture guide](docs/architecture.md) explains the complete supervised
lifecycle with component, sequence and state diagrams, including normal-exit
clearance and explicit recovery.

Agents changing the implementation should start with the
[maintainer handoff](docs/maintainer-handoff.md), including current limitations,
pending proposals, protected state and verification guidance.

The installed `agent-runner doctor` and `preview` commands provide read-only
advisory reports. Python >=3.12 and Git are required; ordinary Python runtime
dependencies are empty. Existing `automation` and `tools` import names and flat
native-source paths are retained for compatibility with reviewed source contracts.

Project owner chats must read the single canonical
[agent-runner skill](/home/faris/development-standards/skills/agent-runner/SKILL.md),
then follow [project-owner installation and recovery](docs/project-owner.md).
Shared policy/skills stay in development-standards; there is no runtime import from
that checkout and no copied skill in this repository. Other hosts must establish
the canonical shared skill checkout/discovery path before using that workflow.

Build/check from this checkout with `uv build` and
`python3 -m unittest discover -s tests -v`. Then run
`python3 scripts/check_installation.py dist/agent_runner-0.1.0rc7-py3-none-any.whl`.
That check uses uv to install into separate disposable consumer environments and
builds packaged native artifacts without running them. GCC 13 on Linux x86_64 is
the checked native target; the installed package does not auto-build/activate them.

[Historical experiment setup](docs/experiment-setup.md),
[Migration/provenance](docs/migration/README.md),
[handoff](docs/handoffs/2026-11-19-extraction.md),
[accepted product plan](docs/superpowers/plans/2026-11-09-shared-ai-development-workflow.html),
[advisory contracts](docs/automation.md), [incident history](TROUBLESHOOTING.md).
The [requirements and release evidence index](docs/requirements.md) connects the
product acceptance IDs, current contracts, environment prerequisites and owner flow.
The product plan's historical placement/bootstrap instructions are superseded by
this migration and the owner guide; its acceptance IDs and safety contracts remain.

All five original autonomous-runtime release gates remain OPEN: actual complete runtime profile/original
membership; real private entry and bound session/rnr_command; whole independent
keeper/containment/recovery; immutable startup closure; actual integrated
success/failure/recovery qualification. RootEntry STORE_READY_ONLY and synthetic
or disabled paths are not a release. Production validation NEVER RUN.
The owner-approved narrower [supervised first-release design](docs/superpowers/specs/2026-11-25-supervised-first-release-design.md)
has separate acceptance criteria; it does not close these original gates.

No automatic installation, global service changes, enrollment, credential lookup,
public package publishing or cross-project activation occurs on package import.
