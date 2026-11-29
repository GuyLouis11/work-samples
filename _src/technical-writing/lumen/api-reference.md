# HTTP API reference

Lumen's browser UI talks to `server.js` over a small JSON API. This page lists every route in the `handle()` function of `server.js`. Line numbers refer to the source read on 2026-11-25.

!!! note "Not a public API"
    The API serves Lumen's own UI on the local machine. It has no versioning, no authentication tokens, and no stability promise. Its security comes from the loopback bind and the `Host` and `Origin` checks below.

## Base URL and conventions

```text
http://127.0.0.1:4777
```

| Rule | Behaviour | Source |
|---|---|---|
| Host check | Every request must carry `Host: 127.0.0.1:4777` or `Host: localhost:4777`. Otherwise: `421 {"error": "wrong host"}`. | `server.js` L1875–1877 |
| Origin check | Every `POST` must carry `Origin: http://127.0.0.1:4777` or `http://localhost:4777`. Otherwise: `403 {"error": "origin not allowed"}`. | L1879–1881 |
| Request body | JSON. The server parses at most 100,000 characters and drops the connection beyond that. A body that does not parse counts as `{}`. | L1872 |
| Methods | Routes in the POST table answer `POST` only. Every other route answers any method other than `POST`; the UI uses `GET`. | L1879, L2135 |
| Content type | Responses are `application/json` unless noted. | L1864 |
| Unknown POST route | `404 {"error": "no route"}` | L2133 |
| Unknown GET route | Served as a static file from `public/`, or `404 {"error": "not found"}`. | L2198 |
| Server error | `500 {"error": "Something went wrong on that request."}`. The server keeps running. | L2201–2204 |
| Validation errors | `400`, `404`, or `409` with `{"error": "<plain-English message>"}`. | throughout |

Example call from PowerShell:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:4777/api/goal `
  -Headers @{ Origin = 'http://127.0.0.1:4777' } -ContentType 'application/json' `
  -Body '{"room": "citadel", "text": "Summarize the files in this island", "mode": "auto"}'
```

## Route index

| Area | Routes |
|---|---|
| [Goals and tasks](#goals-and-tasks) | `GET /api/state`, `POST /api/goal`, `POST /api/stop`, `POST /api/stop-task`, `POST /api/approve`, `POST /api/goal/resume` |
| [Event stream](#event-stream) | `GET /api/events` |
| [Islands and files](#islands-and-files) | `POST /api/rooms`, `POST /api/rooms/links`, `POST /api/rooms/archive`, `POST /api/rooms/from-chat`, `GET /api/files/{room}`, `GET /files/{room}/{path}`, `GET /api/brain` |
| [Playbooks](#playbooks) | `GET /api/playbooks`, `POST /api/playbooks/run`, `POST /api/playbooks/install`, `POST /api/playbooks/save`, `POST /api/playbooks/delete` |
| [Routines](#routines) | `GET /api/routines`, `POST /api/routines`, `POST /api/routines/toggle`, `POST /api/routines/delete`, `POST /api/routines/run` |
| [Settings, models, and accounts](#settings-models-and-accounts) | `GET /api/settings`, `POST /api/settings`, `GET /api/models`, `GET /api/usage`, `GET /api/accounts`, `POST /api/accounts/login`, `GET /api/prefs`, `GET /api/status`, `GET /api/brief` |
| [Chat history and memory](#chat-history-and-memory) | `GET /api/history`, `GET /api/history/item`, `POST /api/history/link`, `POST /api/history/continue`, `GET /api/memory`, `GET /api/memory/item`, `POST /api/memory/run`, `GET /api/knows`, `POST /api/knows/open`, `GET /api/atlas`, `POST /api/atlas/rebuild` |
| [Quality Tower](#quality-tower) | `GET /api/qa`, `POST /api/qa/check`, `POST /api/qa/fix`, `POST /api/qa/deep`, `POST /api/qa/dismiss` |
| [Cleanup](#cleanup) | `GET /api/cleanup`, `POST /api/cleanup/scan`, `POST /api/cleanup/recycle`, `POST /api/cleanup/explain`, `POST /api/cleanup/keep`, `POST /api/cleanup/reveal` |
| [Forge (cloud GPUs)](#forge-cloud-gpus) | `GET /api/forge`, `GET /api/forge/gpus`, `POST /api/forge/start`, `POST /api/forge/stop`, `POST /api/forge/delete`, `POST /api/forge/create` |
| [Static files](#static-files) | `GET /`, `GET /vendor/{package}/{path}`, `GET /{file}` |

## Goals and tasks

### GET /api/state

Returns a snapshot of the world. The UI calls it once on load, then follows the event stream. Source: L2135.

| Field | Type | Description |
|---|---|---|
| `rooms` | array | Every island from `rooms.json`. |
| `goals` | array | The last 60 goals from `board.json`, with their tasks. |
| `running` | array of strings | IDs of goals that are running now. |
| `queued` | array of strings | IDs of goals in the queue. |
| `limits` | object | `{tasksPerGoal: 5, taskTimeoutMin: 15, goalsAtOnce: 3, perAgent: {claude: 2, codex: 2, image: 1, computer: 1, helper: 1, quick: 2}}` |
| `usage` | object | Same as [`GET /api/usage`](#get-apiusage). |
| `health` | object | `{claude: boolean, codex: boolean}`: whether each CLI was found. |
| `now` | number | Server time in epoch milliseconds. |

### POST /api/goal

Creates a goal and queues it. Source: L1883–1893.

| Body field | Type | Required | Description |
|---|---|---|---|
| `text` | string | yes | The goal. Trimmed and cut to 4,000 characters. |
| `room` | string | no | Island ID. Default `citadel`. An unknown ID falls back to the first island. |
| `mode` | string | no | `auto` (default), `ask`, `claude`, `codex`, or `image`. Any other value becomes `auto`. |
| `review` | boolean | no | In `auto` mode, pause for a plan check before workers start. |
| `model` | string | no | Model ID to use instead of the default. |

In `auto` mode, a text that looks like a plain question switches to `ask` and gets `autoAsk: true`.

**Response `200`:** the new goal object.

```json
{
  "id": "g<base36 time>",
  "room": "citadel",
  "text": "Summarize the files in this island",
  "mode": "auto",
  "review": false,
  "model": null,
  "status": "queued",
  "created": 1764100000000,
  "tasks": [],
  "craft": null
}
```

**Errors:** `400 {"error": "empty goal"}` when `text` is empty.

### POST /api/stop

Stops one goal, or every active goal when `goalId` is absent. It cancels pending approval cards, removes queued goals, and ends worker process trees. Source: L2094 and `stop()`.

| Body field | Type | Required | Description |
|---|---|---|---|
| `goalId` | string | no | Goal to stop. Omit to stop all. |

**Response `200`:** `{"stopped": <number of goals stopped>}`

### POST /api/stop-task

Stops one worker without stopping its goal. Source: L2127–2132.

| Body field | Type | Required |
|---|---|---|
| `taskId` | string | yes |

**Response `200`:** `{"ok": true}`. **Errors:** `404 {"error": "That worker has already finished."}`

### POST /api/approve

Answers a waiting approval card. Source: L1994–2001.

| Body field | Type | Required | Description |
|---|---|---|---|
| `goalId` | string | yes | Goal that waits. |
| `approvalId` | string | yes | ID of the card, from the `approval_new` event. |
| `decision` | string | no | `approve` (default), `revise`, `cancel`, `answer`, or `skip`. |
| `choice` | string | no | Chosen option for a question card. Max 300 characters. |
| `note` | string | no | What to change (`revise`) or a free answer. Max 1,000 characters. |
| `models` | object | no | Per-task model overrides. |

**Response `200`:** `{"ok": true}`. **Errors:** `409 {"error": "That card was already answered."}`

### POST /api/goal/resume

Resumes or drops a goal that a server restart interrupted. Source: L2002–2010.

| Body field | Type | Required | Description |
|---|---|---|---|
| `goalId` | string | yes | Goal with status `interrupted`. |
| `drop` | boolean | no | `true` marks the goal `stopped` instead of resuming it. |

**Response `200`:** `{"ok": true}`. **Errors:** `409 {"error": "That goal is not waiting to be resumed."}`

## Event stream

### GET /api/events

Opens a [server-sent events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events) stream. The server first replays up to the last 200 stored events, then pushes each new event as it happens. Source: L2180–2184.

- Response headers: `Content-Type: text/event-stream`, `Cache-Control: no-cache`, `Connection: keep-alive`.
- Each message is one line: `data: <event JSON>`.

See the [Event stream reference](events.md) for the event shape and types.

## Islands and files

### POST /api/rooms

Creates an island. Source: L1993 and `createRoom()`.

| Body field | Type | Required | Description |
|---|---|---|---|
| `name` | string | yes | Max 40 characters. The ID is derived from it. |
| `purpose` | string | yes | Max 600 characters. Goes into every worker prompt for this island. |
| `kind` | string | no | Short label. Default `New island`. |
| `look` | string | no | `tower` (default), `market`, `farm`, `workshop`, `chapel`, or `mine`. |
| `glyph` | string | no | One or two characters shown on the island. |
| `links` | array of strings | no | Existing project folders to link. Folders that do not exist are ignored. |
| `keywords` | array of strings | no | Up to 12 words for matching chats to this island. |

**Response `200`:** the island object. **Errors:** `400` when `name` or `purpose` is missing, or when the world already has 12 islands.

### POST /api/rooms/links

Adds or removes a linked project folder. Nothing is moved. Source: L1932–1945.

| Body field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes | Island ID. |
| `path` | string | yes | Absolute folder path. |
| `remove` | boolean | no | `true` removes the link. |

**Response `200`:** the updated island. **Errors:** `404` for an unknown island; `400` when the folder does not exist, or when the path is a whole drive or a system folder.

### POST /api/rooms/archive

Archives an island the user added. Its folder moves to `world/archived/`; nothing is deleted. Its routines are removed. Source: L1965–1975.

| Body field | Type | Required |
|---|---|---|
| `id` | string | yes |

**Response `200`:** `{"ok": true}`. **Errors:** `400` for a built-in island; `409 {"error": "Stop the work running there first."}`

### POST /api/rooms/from-chat

Creates an island from a desktop chat in the history list. The island is named after the chat and linked to the chat's project folder when that folder is a real project. Source: L1976–1992.

| Body field | Type | Required | Description |
|---|---|---|---|
| `source` | string | yes | `claude` or `codex`. |
| `id` | string | yes | Chat ID from [`GET /api/history`](#chat-history-and-memory). |
| `name` | string | no | Island name. Default: the chat title. |

**Response `200`:** `{"room": <island>, "linked": boolean}`. **Errors:** `404 {"error": "That chat is gone."}`; `400` from `createRoom()`.

### GET /api/files/{room}

Lists the user-facing files in an island folder, newest first. Lumen's own bookkeeping (`requests/` and every dot-named file or folder) is left out. Source: L2187–2195.

**Response `200`:**

```json
[
  {"path": "notes/checklist.md", "size": 2048, "mtime": 1764100000000}
]
```

**Errors:** `404 {"error": "No such island."}`

### GET /files/{room}/{path}

Returns one raw file from an island folder. The content type comes from the file extension (for example `.md` is `text/plain; charset=utf-8`, `.png` is `image/png`). Source: L2196 and `serveFile()`.

**Errors:** `404 {"error": "not found"}` for an unknown island, a folder, a missing file, or a path that escapes the island folder.

### GET /api/brain

Returns the digest that workers read for an island. Source: L2139–2144.

| Query parameter | Description |
|---|---|
| `room` | Island ID. Default: the first island. |

**Response `200`:** `{"journal": "<markdown>", "chats": "<markdown>"}`. The server rewrites the digest when it is more than a minute old.

## Playbooks

### GET /api/playbooks

**Response `200`:** `{"installed": [<playbook>], "templates": [<template>]}`. Source: L2145.

### POST /api/playbooks/run

Starts a goal from a saved playbook. Source: L2011–2015.

| Body field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes | Playbook ID. |
| `input` | string | depends | Extra instructions. Required when the playbook's `input.required` is `true`. |
| `review` | boolean | no | Overrides the playbook's plan-check setting. |

**Response `200`:** the new goal object. **Errors:** `404 {"error": "No such playbook."}`; `400` when required input is missing.

### POST /api/playbooks/install

Installs a template as a playbook. If the template suggests a schedule, Lumen creates the routine switched **off**. Source: L2016–2019.

| Body field | Type | Required | Description |
|---|---|---|---|
| `template` | string | yes | Template ID. |
| `room` | string | no | Island ID. Default: the template's island, or a new island the template describes. |

**Response `200`:** `{"ok": true, "playbook": <playbook>, "room": <island>}`. **Errors:** `404` for an unknown template; `400` when no island fits.

### POST /api/playbooks/save

Saves a finished goal's plan as a playbook. Source: L2020–2031.

| Body field | Type | Required | Description |
|---|---|---|---|
| `goalId` | string | yes | A goal with status `done` or `partial` that has tasks. |
| `name` | string | no | Max 40 characters. Default: the goal text. |

**Response `200`:** the playbook object. **Errors:** `400 {"error": "Only a finished goal can be saved as a playbook."}`

### POST /api/playbooks/delete

Moves a playbook file to `playbooks/removed/` and removes its routines. Source: L2032–2038.

| Body field | Type | Required |
|---|---|---|
| `id` | string | yes |

**Response `200`:** `{"ok": true}`. **Errors:** `404 {"error": "No such playbook."}`

## Routines

### GET /api/routines

**Response `200`:** an array of routine objects. Source: L2168.

### POST /api/routines

Creates a routine, or updates one when `id` matches. Source: L1951–1961.

| Body field | Type | Required | Description |
|---|---|---|---|
| `room` | string | yes | Island ID. |
| `text` | string | yes | Goal text. Max 2,000 characters. |
| `id` | string | no | Existing routine to update. |
| `every` | string | no | `hour`, `day` (default), `weekday`, or `week`. |
| `time` | string | no | `HH:MM`. Default `09:00`. |
| `day` | number | no | Day for weekly routines. Default `1`. |
| `mode` | string | no | `auto` (default), `claude`, `codex`, or `image`. |
| `review` | boolean | no | Pause for a plan check. |
| `enabled` | boolean | no | Default `true`. |

**Response `200`:** the routine object with its computed `nextRun`. **Errors:** `400 {"error": "A routine needs an island and a goal."}`

### POST /api/routines/toggle

Body: `{"id": "<routine id>", "enabled": true}`. **Response `200`:** the routine. **Errors:** `404`. Source: L1962.

### POST /api/routines/delete

Body: `{"id": "<routine id>"}`. **Response `200`:** `{"ok": true}`. Source: L1963.

### POST /api/routines/run

Starts a routine now. Body: `{"id": "<routine id>"}`. **Response `200`:** the routine. **Errors:** `404`. Source: L1964.

## Settings, models, and accounts

### GET /api/settings

**Response `200`:** `{"settings": <settings>, "models": [<model>], "skills": [<skill>]}`. Source: L2169.

### POST /api/settings

Updates settings. The server accepts only known keys and valid values, ignores everything else, saves, and emits a `settings` event. Source: L1894–1923.

| Body field | Accepted values |
|---|---|
| `mastermind`, `techMastermind`, `quickModel` | A model ID from the model list. |
| `researchMastermind` | A model ID, or `""` for none. |
| `routing` | `smart`, `best`, or `fixed`. |
| `codexEffort` | `low`, `medium`, or `high`. |
| `allowed` | Array of model IDs. Must include at least one Claude and one GPT model. |
| `defaults` | `{claude, codex, image}` model IDs of the matching family. |
| `skills`, `web`, `autoTech`, `limitAware`, `crossCheck`, `qualityFirst` | Boolean. |
| `brainPick` | `main` or `rules`. |
| `guard` | Object of positive numbers for `claudeUSD`, `codexTokens`, `steps`, `repeat`, `window`. |
| `renderGuard`, `qa`, `deepMemory` | `on` or `off`. |
| `cleanupScan` | `week` or `off`. |
| `helperModel` | A model ID of tier 2 or lower. |
| `computerUse` | `ask`, `allowed`, or `off`. |
| `roomMasterminds` | Object mapping island IDs to model IDs. |

**Response `200`:** same shape as `GET /api/settings`.

### GET /api/models

Returns the model catalog with plan-limit usage. Source: L2137–2138.

| Field | Description |
|---|---|
| `models` | Array of `{id, family, label, tier, best, use, avoid, score, cost, mins}`. |
| `allowed` | Model IDs the user allows. |
| `pct` | `{claude, gpt}`: current plan-limit use in percent. |
| `hot`, `limitAware` | Routing hints. |
| `used` | Per-model runs, tokens, and cost for the last 7 days. |
| `roles` | `{mastermind, technical, research, helper, defaults}` |
| `source` | Citation for the benchmark figures. |

### GET /api/usage

Source: L2136 and `usageSummary()`.

| Field | Description |
|---|---|
| `today` | Today's usage record. |
| `days` | The last 7 days, oldest first. |
| `rooms` | Per-island `{tokens, costUSD, runs}`. |
| `top` | The 5 goals with the most tokens. |
| `models` | Per-model `{runs, tokens, costUSD}` over the last 7 days. |
| `limits` | Last known plan limits per agent. |

### GET /api/accounts

Reports whether each CLI is signed in. Source: L2170 and `accountStatus()`.

```json
{
  "claude": {"signedIn": true, "method": "Claude subscription", "email": "u…@example.com", "expires": null},
  "codex": {"signedIn": true, "method": "ChatGPT subscription", "plan": null, "raw": "<first 120 characters of the CLI status line>"}
}
```

The email is always masked, because any local page can read this route.

### POST /api/accounts/login

Opens the official sign-in window for one CLI in a new console. The user finishes the sign-in. Source: L1925–1930.

| Body field | Values |
|---|---|
| `who` | `claude` (default) or `codex` |

**Response `200`:** `{"ok": true}`

### GET /api/prefs

**Response `200`:** the stored preferences plus `text`, a plain-text rendering. Source: L2167.

### GET /api/status

Health report for the status panel. Source: L2174 and `statusReport()`.

| Query parameter | Description |
|---|---|
| `fresh` | `1` forces a new check. |

**Response `200`:** `{"at": <ms>, "worst": "ok" | "warn" | "bad", "items": [{"key", "name", "state", "says", "fix"}], ...}`. Items are sorted worst first.

### GET /api/brief

The "since you last looked" summary. Source: L2148–2160.

| Query parameter | Description |
|---|---|
| `since` | Epoch milliseconds. Default: 24 hours ago. |

**Response `200`:** `{since, finished, waiting, interrupted, pct, forge, today, offRoutines, qaOpen, qaRoom, cleanup}`. `finished` lists up to 20 goals that ended since `since`.

## Chat history and memory

These routes read the user's local Claude Code and Codex chat histories. They never edit or delete them.

| Route | Purpose | Source |
|---|---|---|
| `GET /api/history` | List of chats with matched islands, the reason for each match, the pinned island, and a one-line memory gist. | L2171–2173 |
| `GET /api/history/item?source=&id=` | One chat. `404` when not found. | L2178 |
| `POST /api/history/link` | Body `{id, room}`. Pins a chat to an island; `room: "none"` means no island, `""` lets Lumen decide again. Returns `{ok, rooms}`. | L2095–2103 |
| `POST /api/history/continue` | Body `{source, id, text, model?, room?}`. Continues the chat as a new goal in mode `resume`. Returns the goal. | L2118–2126 |
| `GET /api/memory` | Status of background chat summaries: `{on, run, total, done, stale, changed, lastAt, helper}`. | L2175 |
| `GET /api/memory/item?id=` | One chat summary, or `{none: true, running}`. | L2176 |
| `POST /api/memory/run` | Body `{id?}` reads one chat now; no `id` reads every changed chat. `409` when deep memory is off or a run is in progress. | L2104–2111 |
| `GET /api/knows` | What Lumen knows about: a list of `sources` with counts. | L2177 |
| `POST /api/knows/open` | Body `{key}`. Opens one known source folder in Explorer. | L2112–2117 |
| `GET /api/atlas` | The project map: `{text, path, updated}`. | L2179 |
| `POST /api/atlas/rebuild` | Starts a Claude goal that rebuilds the project map. Returns the goal. | L1947–1950 |

## Quality Tower

| Route | Body | Effect | Source |
|---|---|---|---|
| `GET /api/qa` | | Weekly pass rate, per-island stats, open issues, and recent checks. | L2166 |
| `POST /api/qa/check` | `{goalId}` | Runs the quality check on a finished goal. | L2079–2083 |
| `POST /api/qa/fix` | `{goalId}` | Starts a goal that fixes the listed issues, with a plan check. Returns the goal. | L2084–2088 |
| `POST /api/qa/deep` | `{goalId}` | Starts a deep review by a top model from the other model family. Returns the goal. | L2089–2092 |
| `POST /api/qa/dismiss` | `{goalId}` | Closes the open issue card. | L2082 |

All four POST routes return `404 {"error": "That job is gone."}` for an unknown goal.

## Cleanup

| Route | Body | Effect | Source |
|---|---|---|---|
| `GET /api/cleanup` | | Last scan with its piles, kept count, schedule, and cached explanations. | L2161–2165 |
| `POST /api/cleanup/scan` | | Starts a read-only scan. `400` when the scanner is not installed. | L2061 |
| `POST /api/cleanup/recycle` | `{confirm: true, paths: [...]}` | Moves up to 2,000 chosen items to the Recycle Bin. `400` without `confirm: true`. | L2062–2071 |
| `POST /api/cleanup/explain` | `{pile, paths?}` | Asks the helper model to explain a pile. | L2072 |
| `POST /api/cleanup/keep` | `{paths: [...]}` | Adds paths to the keep list. Returns `{ok, kept}`. | L2073 |
| `POST /api/cleanup/reveal` | `{path}` | Shows one scanned file in Explorer. `400` if it is not in the last scan. | L2074–2078 |

## Forge (cloud GPUs)

Forge manages Runpod GPU pods through `lib/runpod.js`. It needs `RUNPOD_API_KEY`. Results from the client have the shape `{ok: true, ...}` or `{ok: false, error}`; the routes return `200` or `400` to match.

| Route | Body or query | Effect | Source |
|---|---|---|---|
| `GET /api/forge` | `?fresh=1` | Pods, balance, spend per hour, and alerts. Refreshes when the cache is older than 15 seconds. | L2146 |
| `GET /api/forge/gpus` | `?cloud=SECURE` or `COMMUNITY` | Available GPU types. | L2147 |
| `POST /api/forge/start` | `{id}` | Starts a stopped pod. | L2039–2043 |
| `POST /api/forge/stop` | `{id}` | Stops a pod. | L2039–2043 |
| `POST /api/forge/delete` | `{id, confirmName}` | Deletes a pod and its disk. `confirmName` must equal the pod name. | L2044–2049 |
| `POST /api/forge/create` | `{confirm: true, gpuTypeId, name?, hours?, imageName?, containerDiskGb?, volumeGb?, cloudType?}` | Rents a pod. `hours` (0.25–24, default 2) sets an automatic stop deadline. `400` without `confirm: true`. | L2050–2060 |

## Static files

| Route | Serves | Source |
|---|---|---|
| `GET /` | `public/index.html` | L2198 |
| `GET /vendor/{package}/{path}` | Files from `node_modules/` for `three`, `postprocessing`, `n8ao`, `camera-controls`, and `marked` only. | L2197 |
| `GET /{file}` | Any file under `public/`, for example `/app.js` or `/style.css`. | L2198 |
