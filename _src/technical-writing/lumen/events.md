# Event stream reference

Every change in Lumen becomes an event. The server appends each event to `world/events.jsonl` and pushes it to every open page through [`GET /api/events`](api-reference.md#get-apievents). The 3D world and the panels draw only from events, so a reloaded page rebuilds its view from the replay.

## Event shape

Source: `emit()` in `server.js` (L362–369).

```json
{
  "id": 1042,
  "t": 1764100000000,
  "type": "task_start",
  "goal": "g<id>",
  "task": "g<id>-t1",
  "room": "citadel",
  "agent": "claude",
  "text": "Draft the checklist",
  "data": {"model": "claude-sonnet-5-5", "effort": null, "why": null}
}
```

| Field | Type | Always present | Description |
|---|---|---|---|
| `id` | number | yes | Sequence number. It continues across restarts from the last stored event. |
| `t` | number | yes | Server time in epoch milliseconds. |
| `type` | string | yes | Event type, listed below. |
| `goal` | string | no | Goal ID. |
| `task` | string | no | Task ID. |
| `room` | string | no | Island ID. |
| `agent` | string | no | `claude`, `codex`, `image`, or `mastermind`. |
| `text` | string | no | Human-readable text. Cut to 4,000 characters. |
| `data` | object | no | Type-specific payload. |

## Replay and live-only events

- A new client first receives up to the last 200 stored events, then live events.
- `answer_stream` events are **live-only**. They carry `live: true`, are never written to `events.jsonl`, and are never replayed. They stream a partial answer while a question runs.

## Event types

These are the type names passed to `emit()` and `emitLive()` in `server.js`.

### Goals and plans

| Type | When | Notable fields |
|---|---|---|
| `goal_new` | A goal was created or resumed. | `data.mode`, `data.resume`, `data.routine`, `data.playbook`, `data.autoAsk`, `data.craft` |
| `plan` | The Mastermind finished a plan. | `text` (summary), `data.tasks`, `data.mastermind`, `data.why` |
| `handoff` | Planning moved to a different model. | `data.from`, `data.to` |
| `goal_done` | The goal finished. | `text` is the final status (`done` or `partial`). |
| `goal_fail` | The goal failed. | `text` is the error. |
| `stopped` | The user stopped a goal, or dropped an interrupted one. | `text` |

### Tasks and files

| Type | When | Notable fields |
|---|---|---|
| `task_start` | A worker or the planner started. | `agent`, `text` (task title), `data.model`, `data.effort` |
| `task_log` | A worker printed a line, or a guard stopped it. | `text` |
| `task_added` | A review or follow-up task joined the goal. | `data.task` |
| `file_new` | A file in the island folder was created or changed. | `text` is the relative path. |
| `task_done` | A task finished. | `text` is the result. |
| `task_fail` | A task failed. | `text` is the error. |
| `task_stopped` | A task was stopped. | |
| `computer_on`, `computer_off` | A task with computer use started or ended. | `text` is the task title (`computer_on` only). |
| `answer_stream` | Live partial answer to a question. Not stored. | `text`, `final` |

### Approvals

| Type | When | Notable fields |
|---|---|---|
| `approval_new` | A goal waits on the user. | `text` (card title), `data` (the card, including its `id` and `kind`: `plan` or `question`) |
| `approval_done` | The card was answered. | `text` is the decision; `data` is the answer. |

### World, schedules, and settings

| Type | When |
|---|---|
| `room_new` | An island was created. `text` is its name. |
| `playbooks` | A playbook was saved, installed, run, or removed. |
| `routine_run` | A routine started a goal. `data.id` is the routine. |
| `routine_skip` | A routine was skipped because a plan limit was at 90% or more. |
| `settings` | Settings changed. `data` is the new settings object. |

### Usage, health, and maintenance

| Type | When |
|---|---|
| `usage` | Usage totals changed. `data` holds the summary and the goal's running total. |
| `limit_warn` | A plan limit passed 80%. `data.agent`, `data.pct` |
| `memory` | Chat-memory progress. `data` is the run state. |
| `qa` | A quality check finished or a card was dismissed. `data` is the goal's QA record. |
| `cleanup` | Cleanup scan or recycle progress. `data.running` |
| `forge` | Forge stopped a pod (job ended or deadline passed). |
| `forge_state` | Pod counts and spend changed. `data.running`, `data.spendPerHr`, `data.alerts` |

## Listen from a script

The stream is plain SSE, so any client works. This Node.js 24 example prints each event type:

```js
const res = await fetch('http://127.0.0.1:4777/api/events');
const reader = res.body.pipeThrough(new TextDecoderStream()).getReader();
let buf = '';
for (;;) {
  const { value, done } = await reader.read();
  if (done) break;
  buf += value;
  let i;
  while ((i = buf.indexOf('\n\n')) >= 0) {
    const msg = buf.slice(0, i); buf = buf.slice(i + 2);
    if (msg.startsWith('data: ')) console.log(JSON.parse(msg.slice(6)).type);
  }
}
```

The default `fetch` in Node.js sends `Host: 127.0.0.1:4777`, which passes the host check. `GET` routes do not need an `Origin` header.
