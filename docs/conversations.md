# Conversations and streaming

<!-- agent-hint
covers: the message that goes out, the answer text, contextId and taskId, agent errors and streaming
source: ovos_a2a_solver/client.py, ovos_a2a_solver/engine.py
generated: no
verify: python3 docs/check_examples.py
see: persona.md, troubleshooting.md
-->

This page says what the plugin sends to the agent and what it does with the reply. Read it to decide whether your agent fits.

## What the plugin sends

The plugin sends one message with one text part and the role `ROLE_USER`. The text is the latest user message that has no answer. It does not send these items:

- earlier turns, so the short-term memory of `ovos-persona` does not reach the agent
- system messages, so a system prompt in the persona has no effect on the agent
- the language, the unit system or tool definitions

The agent keeps the history and selects the language of the answer.

## Who keeps the conversation

The agent assigns an A2A `contextId`. The first message of an OpenVoiceOS session goes without one. Each later message of that session carries the value of the agent. The plugin never makes its own `contextId`.

- Each OpenVoiceOS session has its own remote conversation. This needs `ovos-persona` 0.9.0a17 or later.
- Callers that use one OpenVoiceOS session share one remote conversation.
- Each persona keeps its own conversations.
- The plugin keeps the values in memory. A restart starts each conversation from the beginning.
- The plugin keeps at most `1024` sessions. It drops the session that it used longest ago.

[Run the plugin inside ovos-persona-server](persona.md#run-the-plugin-inside-ovos-persona-server) gives the session rules of the server.

## Tasks that wait for you

| Task state | What the plugin does |
|---|---|
| `TASK_STATE_INPUT_REQUIRED` | Keeps the `taskId`. The next message of the session goes to this task. |
| `TASK_STATE_AUTH_REQUIRED` | Keeps the `taskId`. The next message of the session goes to this task. |
| `TASK_STATE_COMPLETED` | Drops the `taskId`. |
| `TASK_STATE_FAILED` | Drops the `taskId` and raises `RuntimeError`. |
| `TASK_STATE_REJECTED` | Drops the `taskId` and raises `RuntimeError`. |
| `TASK_STATE_CANCELED` | Drops the `taskId` and raises `RuntimeError`. |

## Errors of the agent

An agent can lose a task or refuse a conversation. The plugin reacts to the A2A error:

| Agent answer | Plugin action |
|---|---|
| `TaskNotFoundError` or `UnsupportedOperationError`, to a message that named a task | Drops the task and keeps the conversation. |
| `TaskNotFoundError` or `UnsupportedOperationError`, to a message that named no task | Drops the conversation. |
| `InvalidParamsError` | Drops the conversation. |
| Timeout, HTTP error, network error or another A2A error | Keeps the task and the conversation. |

An agent also uses `InvalidParamsError` for one message that it finds invalid. Such a message ends the conversation too.

After an A2A error, the next message reads the agent card again. A change of the protocol version or of the URL of the agent then needs no restart.

## What becomes the answer

The plugin reads only the text parts. It takes them from agent messages, artifacts, artifact updates and status messages. A task with no artifact text answers with its status message, for example the question of a waiting task.

## Streaming

Set `"streaming": true` to speak a long answer sentence by sentence. The agent card must say that the agent can stream. When it says otherwise, the plugin logs a warning and waits for the whole answer.

With streaming on, the persona speaks each sentence when the agent has sent it. These rules apply to the other parts of a stream:

- The plugin speaks a progress message of a working task only when the stream carries no other text.
- The plugin speaks the closing message of a completed task only when the stream carries no text in an agent message or an artifact update. It then does not speak the progress messages.
- The persona cannot take back a sentence that it spoke. An agent can replace an artifact with a different text. The plugin then gives the full replacement after the stream ends.

## Protocol versions and transport

The plugin reads the agent card at `<agent_url>/.well-known/agent-card.json` with the [a2a-sdk](https://pypi.org/project/a2a-sdk/) client. It speaks A2A 1.0, or 0.3 for an older agent. It uses the JSON-RPC transport only. It sends each request to the URL in the card, so the OpenVoiceOS machine must reach that URL.

---
[← Prev](persona.md) · [Home](index.md) · [Next →](troubleshooting.md)
