# Python API

<!-- agent-hint
covers: the public classes and methods of ovos_a2a_solver
source: ovos_a2a_solver/__init__.py, ovos_a2a_solver/client.py, ovos_a2a_solver/engine.py
generated: no
verify: python3 docs/check_examples.py
see: conversations.md
-->

Use these classes to call an A2A agent from your own program. The module `ovos_a2a_solver` exports `A2AChatEngine`, `A2AClient`, `AgentCard` and `AgentSkill`.

## A2AClient

`A2AClient` is a blocking client that works without a persona. This example uses the [test agent](persona.md#try-the-plugin-with-the-test-agent):

```python
from ovos_a2a_solver import A2AClient

with A2AClient("http://127.0.0.1:9999") as client:
    print(client.fetch_agent_card().name)  # test-agent
    print(client.send_task("hello", session_id="my-session"))  # echo[<contextId>]: hello
    for chunk in client.stream_task("hello", session_id="my-session"):
        print(chunk, end="")
```

The constructor is `A2AClient(base_url, auth_header=None, timeout=60.0, streaming=False)`.

| Method | What it does |
|---|---|
| `fetch_agent_card()` | Reads the agent card and returns an `AgentCard`. |
| `send_task(message_text, session_id=None)` | Sends one message with `SendMessage` and returns the answer text. |
| `stream_task(message_text, session_id=None)` | Sends one message with `SendStreamingMessage` and yields text chunks. |
| `close()` | Closes the HTTP connections and stops the thread of the client. |

The method that you call selects the A2A operation. The `streaming` argument of the constructor does not change it. When the agent card says that the agent cannot stream, `stream_task` sends one blocking request.

Calls with one `session_id` share one remote conversation. A call without `session_id` starts a conversation of its own.

The client runs on a private thread, so you can call it from any thread.

### Errors

| Error | When |
|---|---|
| `a2a.client.errors.AgentCardResolutionError` | The client cannot read a valid agent card. |
| `a2a.client.errors.A2AClientTimeoutError` | A message request waits longer than `timeout` for a connection or for the next data. A timeout of the card request raises `AgentCardResolutionError`. |
| `a2a.client.errors.A2AClientError` | A network or HTTP failure. The two errors above are subclasses. |
| `a2a.utils.errors.A2AError` | The base class of the errors above and of the errors of the agent. |
| `RuntimeError` | The task of the agent fails, is rejected or is canceled. |
| `ValueError` | The agent card offers no JSON-RPC interface. `fetch_agent_card()` does not raise it. |

## A2AChatEngine

`A2AChatEngine(config)` is the `ChatEngine` plugin. `config` takes the [settings](../README.md#settings). It raises `ValueError` without `agent_url`.

| Method | Returns |
|---|---|
| `continue_chat(messages, session_id="default")` | An `AgentMessage` with the answer. The content is empty when no user message waits for an answer. |
| `stream_tokens(messages, session_id="default")` | Text chunks. With streaming off, one chunk with the whole answer. |
| `stream_sentences(messages, session_id="default")` | With streaming on, one sentence or line at a time. With streaming off, the lines of the whole answer. |

The methods accept `lang` and `units`, and `continue_chat` accepts `tools`. The plugin ignores all three. `supports_tools` is `False`.

## AgentCard and AgentSkill

| `AgentCard` field | Content |
|---|---|
| `name` | Name of the agent. |
| `description` | Description of the agent. |
| `url` | URL of the first supported interface, or the `url` of an A2A 0.3 card. |
| `version` | Version that the agent gives, `1.0` when the card has none. |
| `skills` | A list of `AgentSkill`. |
| `streaming` | `True` when the agent can stream. |
| `raw` | The card as a dictionary. |

| `AgentSkill` field | Content |
|---|---|
| `id` | Identifier of the skill. |
| `name` | Name of the skill. |
| `description` | Description of the skill. |
| `tags` | A list of tags. |
| `examples` | A list of example requests. |

---
[← Prev](troubleshooting.md) · [Home](index.md)
