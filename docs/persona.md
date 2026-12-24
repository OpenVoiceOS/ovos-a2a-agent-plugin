# Set up a persona

<!-- agent-hint
covers: the persona file, the persona pipeline stages, the test agent and ovos-persona-server
source: ovos_a2a_solver/engine.py, test/a2a_agent.py, test/end2end/test_e2e_persona_pipeline.py
generated: no
verify: python3 docs/check_examples.py
see: conversations.md, troubleshooting.md
-->

Use this page to make your voice assistant hand questions to an A2A agent. The agent can be a service that you wrote, a third-party service or a second OpenVoiceOS machine.

## Ask the agent by voice

First [install the plugin](../README.md#install). Then write a persona file in `~/.config/ovos_persona/`:

```json
{
  "name": "remote agent",
  "handlers": ["ovos-a2a-solver"],
  "ovos-a2a-solver": {
    "agent_url": "https://my-a2a-agent.example.com",
    "auth_header": "Bearer <token>",
    "timeout": 30
  }
}
```

`ovos-persona` reads each `*.json` file in that folder. `name` is the persona name. Without `name`, the file name is the persona name. `handlers` lists the plugins that answer, in order. Remove `auth_header` when the agent asks for no token.

Then add the persona stages to the `intents.pipeline` list in `mycroft.conf`:

| Stage | What it matches |
|---|---|
| `ovos-persona-pipeline-plugin-high` | "ask remote agent about ...", "chat with remote agent", and each utterance that reaches it while a persona is active. |
| `ovos-persona-pipeline-plugin-low` | The utterances that no earlier stage takes, when a persona is active or `handle_fallback` is `true`. |

Your `pipeline` list replaces the default list. Copy the full default list first, then add the stages. The [persona pipeline page](https://openvoiceos.github.io/beta-technical-manual/persona-pipeline/) of the manual explains the order.

Restart OpenVoiceOS. Then use one of these sentences:

| You say | Result |
|---|---|
| "ask remote agent about the speed of light" | The agent gets one question. |
| "chat with remote agent" | The persona stays active, and your next utterances go to the agent. |
| "goodbye" | The persona stops being active. |

## Send unmatched utterances to the agent

Set the persona as the default persona, and turn the fallback on:

```json
{
  "intents": {
    "ovos-persona-pipeline-plugin": {
      "default_persona": "remote agent",
      "handle_fallback": true
    }
  }
}
```

## Answer a question of the agent

An agent can stop a task and ask for more input. The persona speaks the question. Your next utterance must reach the persona, so make the persona active or use it as the default persona. The plugin sends that utterance to the same task. [Conversations and streaming](conversations.md) gives the rules.

## Try the plugin with the test agent

The repository holds a small A2A agent for the tests, `test/a2a_agent.py`. Run it from a clone:

```bash
git clone https://github.com/OpenVoiceOS/ovos-a2a-agent-plugin
cd ovos-a2a-agent-plugin
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/python test/a2a_agent.py 9999
```

Set `agent_url` to `http://127.0.0.1:9999`. The agent answers a plain sentence with `echo[<contextId>]: <text>`. It answers the message `ask` with the question `which city?`.

## Use ovos-persona-server as the agent

[ovos-persona-server](https://github.com/OpenVoiceOS/ovos-persona-server) can publish a persona as an A2A agent. A second machine can then answer through that persona. Install the server with its A2A extra. The command allows prereleases because the stable server has no A2A endpoint.

```bash
uv pip install --prerelease=allow "ovos-persona-server[a2a]"
```

Start the server with `--a2a-base-url`. The file `my-persona.json` is a persona of the server.

```bash
ovos-persona-server --persona my-persona.json --host 0.0.0.0 --port 8337 \
    --a2a-base-url http://192.168.1.10:8337/a2a
```

Set `agent_url` to the value of `--a2a-base-url`. Use an address that the OpenVoiceOS machine can reach.

By default, the server gives its persona only the latest message. Set the environment variable `CHAT_MEMORY=transparent` on the server so that its persona keeps them.

## Run the plugin inside ovos-persona-server

The server can also load a persona that uses this plugin. The server then identifies a caller by the OpenAI `user` field or the A2A `contextId`, in version 0.18.10a1 and later. Each identified caller gets a separate conversation with the remote agent. This needs `ovos-persona` 0.9.0a17 or later. The callers that send no identity share one conversation. The server does not check the identity against a credential, so the identity is not an access boundary.

## Network

The plugin opens outbound HTTP connections and needs no open port. Use an `https://` address when the agent is on another machine.

---
[← Prev](index.md) · [Home](index.md) · [Next →](conversations.md)
