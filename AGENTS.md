# AGENTS.md

This repository is the `ovos-a2a-solver-plugin` package. It is an `opm.agents.chat` plugin that lets an OVOS persona answer through a remote Agent2Agent (A2A) agent.

## Map

| Path | Content |
|---|---|
| `ovos_a2a_solver/engine.py` | `A2AChatEngine`, the plugin: settings, pending user message, sentence streaming. |
| `ovos_a2a_solver/client.py` | `A2AClient`, the card, the session map, the error rules and the stream text rules. |
| `ovos_a2a_solver/version.py` | The version. The release workflow writes it. |
| `test/a2a_agent.py` | A real a2a-sdk agent. The fixtures in `test/conftest.py` start it as a subprocess. |
| `test/test_client.py`, `test/test_engine.py`, `test/test_agent_card.py` | Tests of the client, the engine and the card parser. |
| `test/end2end/` | An utterance goes through the persona pipeline to the test agent. |
| `docs/` | The user documentation. `docs/index.md` gives the order. |

## Setup and test

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest test/             # build-tests.yml and coverage.yml
.venv/bin/pytest test/end2end/     # ovoscope.yml
ruff check .                       # lint.yml
python3 docs/check_examples.py     # docs against the source, not in CI
```

## Rules that the tests enforce

- A missing `agent_url` raises `ValueError`, and the message names `agent_url`.
- An agent that is down does not stop the engine from loading. The first question raises.
- Only the latest user message without an answer goes to the agent.
- The agent assigns the `contextId`. The `session_id` never goes out as `contextId`.
- A timeout keeps the session and the open task.
- A refused context starts another conversation.
- `supports_tools` stays `False`.
- The `pytest` timeout is 600 seconds (`pyproject.toml`). The tests in `test/end2end/` turn it off.

## Rules that the workflows enforce

- `license_check.yml` checks the licenses of the dependencies.
- `opm-check.yml` imports the plugin from the built package.
- Do not edit `ovos_a2a_solver/version.py` or `CHANGELOG.md` by hand. `release_workflow.yml` writes them.

## Docs

Change the docs in the same pull request as a setting, a public method or an error rule. `python3 docs/check_examples.py` must exit 0.
