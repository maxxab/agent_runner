# agent_runner

Dedicated runner project, extracted from development-standards. Current source
adds fresh owner-selected GitHub work with **no runner workflow persistence**:

Start with the [owner guide](https://github.com/maxxab/agent_runner/blob/main/docs/project-owner.md) to opt in, configure and
install the runner in your project. Installation leaves it idle. Ask the chat
to read the **agent-runner** skill and resume work when you are ready.

```sh
RUNNER="$PROJECT/.agent-runner/venv/bin/agent-runner"
"$RUNNER" issues --project "$PROJECT" --from-chat
"$RUNNER" work --project "$PROJECT" --from-chat --issue "$ISSUE" --chat-model "$CHAT_MODEL"
```

The chat sets `PROJECT` to the absolute project root and uses the issue number
you select, or passes `--priority` in place of `--issue` when you choose priority
order. The chat supplies its effective model identifier unless you request a
different model. One ephemeral Codex child does the local work and runs relevant
checks. The parent chat verifies the result, commits accepted work locally when
required checks pass, and posts the issue follow-up within your permissions.

Install the [PyPI release candidate](https://pypi.org/project/maxxab-agent-runner/0.1.0rc7/)
in the opted-in project's existing `.agent-runner/venv`:

```sh
uv pip install --python "$PROJECT/.agent-runner/venv/bin/python" 'maxxab-agent-runner==0.1.0rc7'
```

The **0.1.0rc7** candidate adds automatic GitHub credential discovery.
The 0.1.0rc4 chat workflow passed the live User Admin trial.
See the [owner guide](docs/project-owner.md) and [release evidence](docs/releases/2026-12-01-owner-selected-stateless-source.md).
Automatic service startup and the original hardened runtime remain unavailable.

Use the [verification walkthrough](docs/supervised-test-walkthrough.md) to
check either the chat-started or optional terminal-supervised workflow.

The [architecture guide](docs/architecture.md) diagrams the current components
and the [sequence from issue selection to handoff](docs/architecture.md#sequence-from-issue-selection-to-handoff).
It also preserves the historical stateful lifecycle and recovery diagrams.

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
`python3 scripts/check_installation.py dist/maxxab_agent_runner-0.1.0rc7-py3-none-any.whl`.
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
