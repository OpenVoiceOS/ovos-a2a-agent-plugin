# ovos-a2a-solver-plugin

<!-- agent-hint
covers: what the plugin does, install, persona settings, one Python example and the page table
source: ovos_a2a_solver/engine.py, ovos_a2a_solver/client.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://openvoiceos.org) plugin lets an [ovos-persona](https://github.com/OpenVoiceOS/ovos-persona) answer through a remote agent. The agent must speak the [Agent2Agent (A2A) protocol](https://a2a-protocol.org). The plugin is the client side: it sends each question of the user to the agent, and the persona speaks the answer.

The repository is `ovos-a2a-agent-plugin`. The PyPI package is `ovos-a2a-solver-plugin`, and the Python module is `ovos_a2a_solver`. The plugin id is `ovos-a2a-solver`, in the entry point group `opm.agents.chat`.

## Install

Run this command in the environment that runs OpenVoiceOS:

```bash
uv pip install --prerelease=allow ovos-a2a-solver-plugin "ovos-persona>=0.9.0a17"
```

The command allows prereleases because the plugin has only prerelease versions. The stable `ovos-persona` does not load `opm.agents.chat` plugins. With `ovos-persona` below 0.9.0a17, the plugin gets the language in place of the session id. All sessions of one language then share one remote conversation.

You also need an A2A agent that the machine can reach.

## Configuration

Write a persona file in `~/.config/ovos_persona/`, for example `remote-agent.json`:

```json
{
  "name": "remote agent",
  "handlers": ["ovos-a2a-solver"],
  "ovos-a2a-solver": {
    "agent_url": "https://my-a2a-agent.example.com"
  }
}
```

The key `ovos-a2a-solver` holds the settings of the plugin. `agent_url` is the part of the agent address before `/.well-known/agent-card.json`.

The default OpenVoiceOS pipeline does not contain the persona stages. [Set up a persona](docs/persona.md) shows how to add them.

### Settings

| Key | Default | Effect |
|---|---|---|
| `agent_url` | none, required | Base URL of the A2A agent. |
| `auth_header` | none | Full value of the `Authorization` header, for example `Bearer <token>`. It goes on each request, the card request included. |
| `timeout` | `60` | Seconds that the plugin waits for a connection, or for the next data from the agent. |
| `streaming` | `false` | Speak each sentence when the agent has sent it. With `false`, the persona speaks after the agent has finished. |

Write `streaming` as a JSON boolean. A string turns streaming on, and `"false"` is a string too.

## Example

This code loads the persona without ovos-core and asks one question. Change `agent_url` to the address of your agent.

```python
from ovos_bus_client.session import Session
from ovos_persona import Persona
from ovos_plugin_manager.templates.agents import AgentMessage, MessageRole

persona = Persona("remote agent", {
    "name": "remote agent",
    "handlers": ["ovos-a2a-solver"],
    "ovos-a2a-solver": {"agent_url": "http://127.0.0.1:9999"},
})
question = AgentMessage(role=MessageRole.USER, content="what is the speed of light?")
print(persona.chat([question], Session("kitchen")))
```

The script prints the text that the agent returns. It prints `None` when no handler of the persona gives an answer.

## Documentation

| Page | What you get there |
|---|---|
| [Set up a persona](docs/persona.md) | The persona file, the pipeline stages, a test agent and `ovos-persona-server`. |
| [Conversations and streaming](docs/conversations.md) | What the plugin sends, who keeps the history, and how streaming works. |
| [Troubleshooting](docs/troubleshooting.md) | Log lines, their causes and a second handler for failures. |
| [Python API](docs/python-api.md) | `A2AClient`, `A2AChatEngine`, `AgentCard` and `AgentSkill`. |
| [OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/ai-agent-a2a-solver/) | The A2A solver in the context of OpenVoiceOS. |

## Credits

Developed by [TigreGótico](https://tigregotico.pt) for [OpenVoiceOS](https://openvoiceos.org).

[![NGI0 Commons Fund](./ngi.png)](https://nlnet.nl/project/OpenVoiceOS)

This project was funded through the [NGI0 Commons Fund](https://nlnet.nl/commonsfund),
a fund established by [NLnet](https://nlnet.nl) with financial support from the
European Commission's [Next Generation Internet](https://ngi.eu) programme, under
the aegis of [DG Communications Networks, Content and Technology](https://commission.europa.eu/about-european-commission/departments-and-executive-agencies/communications-networks-content-and-technology_en)
under grant agreement No [101135429](https://cordis.europa.eu/project/id/101135429).

## License

Apache License 2.0. See [LICENSE](LICENSE).
