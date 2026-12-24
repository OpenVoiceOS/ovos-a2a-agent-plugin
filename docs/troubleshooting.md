# Troubleshooting

<!-- agent-hint
covers: what the user hears on a failure, log lines with cause and fix, and a second handler
source: ovos_a2a_solver/engine.py, ovos_a2a_solver/client.py
generated: no
verify: python3 docs/check_examples.py
see: persona.md, conversations.md
-->

Use this page when the persona does not answer, or when it speaks an error.

## What you hear

When no handler of the persona gives an answer, `ovos-persona` speaks one line of its `persona_error.dialog`. It selects the line at random. One English line is:

```text
We encountered an error while chatting with remote agent.
```

With streaming on, the stream can fail after the first sentence. The persona then keeps the spoken sentences, logs the error and tries no other handler.

## The persona does not load

The log holds a line with `Failed to load 'remote agent':`.

| The log line holds | Cause and fix |
|---|---|
| `'agent_url' is required in engine_config` | Put `agent_url` under the key `ovos-a2a-solver` in the persona file. The plugin does not read a key named `engine_config` ([issue 19](https://github.com/OpenVoiceOS/ovos-a2a-agent-plugin/issues/19)). |
| `'ovos-a2a-solver' not installed` | Install the plugin in the environment that runs OpenVoiceOS. |

## The persona does not answer

Make sure that the `intents.pipeline` list holds the persona stages. [Set up a persona](persona.md#ask-the-agent-by-voice) lists them.

## The agent cannot answer

The plugin reads the agent card when the persona loads. An agent that is down does not stop the persona. The plugin logs `could not fetch agent card` and tries again with each question.

A failed question writes `A2AChatEngine: task failed:` in the log, or `A2AChatEngine: streaming task failed:` with streaming on. The rest of the line gives the cause:

| The log line holds | Cause and fix |
|---|---|
| `Network communication error fetching agent card` | The agent is down, or `agent_url` is wrong. Make sure that `<agent_url>/.well-known/agent-card.json` returns JSON. |
| `Failed to fetch agent card from` with `(HTTP 404)` | `agent_url` has the wrong path, or the agent publishes its card at another path, for example `/.well-known/agent.json`. |
| `no compatible transports found` | The card offers no JSON-RPC interface. The plugin uses JSON-RPC only. |
| `Client Request timed out` | The plugin waited longer than `timeout` seconds for a connection or for the next data from the agent. Increase `timeout`. |
| `A2A task ended in TASK_STATE_FAILED` | The agent failed the task. The line ends with the reason of the agent. |

## Other symptoms

| Symptom | Cause and fix |
|---|---|
| The persona speaks only when the answer is complete, although `streaming` is `true`. | The agent card says that the agent cannot stream. The log holds `streaming requested but agent card reports`. |
| The log holds `the agent answered without any text part`. | The reply of the agent has no text. The plugin reads text parts only. |
| The agent forgets earlier turns. | The agent must keep the history of each `contextId`. The plugin sends only the latest message. |
| An `ovos-persona-server` agent forgets earlier turns. | Set `CHAT_MEMORY=transparent` on the server. |

## Answer something else when the agent is down

The persona tries its handlers in order. Add a second handler after this plugin:

```json
{
  "name": "remote agent",
  "handlers": ["ovos-a2a-solver", "ovos-solver-failure-plugin"],
  "ovos-a2a-solver": {
    "agent_url": "https://my-a2a-agent.example.com"
  }
}
```

[ovos-solver-failure-plugin](https://github.com/OpenVoiceOS/ovos-solver-failure-plugin) is a dependency of `ovos-persona`. It answers with a line of its `no_brain.dialog`, for example `404 brain not found`.

---
[← Prev](conversations.md) · [Home](index.md) · [Next →](python-api.md)
