# Getting started

This guide shows how to install and start Lumen from its source folder. The steps come from `package.json`, the top of `server.js`, and the HTTP listener code.

## Prerequisites

| Requirement | Details |
|---|---|
| Windows | Lumen stops processes with `taskkill`, opens folders with `explorer.exe`, and opens sign-in windows with `cmd.exe`. |
| Node.js | 24.x. `lib/cleanup.js` targets Node 24; `lib/runpod.js` needs Node 18 or later for global `fetch`. |
| Claude Code CLI | Installed and signed in. Lumen looks for `%USERPROFILE%\.local\bin\claude.exe` first, then for `claude` on `PATH`. |
| Codex CLI | Installed by `npm install` as the `@openai/codex` dependency. A global npm install is the fallback. Sign in once. |
| Free port | `4777` on `127.0.0.1`. |
| Optional: `RUNPOD_API_KEY` | Turns on the cloud GPU panel (Forge). Without it, Forge calls return `RUNPOD_API_KEY not set`. |

## Folder layout

Lumen expects its data folder next to the app folder:

```text
<hub>/
├── app/          source: server.js, lib/, public/, tools/, package.json
└── world/        data: rooms.json, board.json, events.jsonl, settings, logs, island folders
```

`server.js` resolves the data folder as `../world` relative to itself.

!!! warning "`world/rooms.json` must exist"
    The server reads `world/rooms.json` on start and does not create it. It must contain a JSON array of island objects. `createRoom()` in `server.js` writes these fields: `id`, `name`, `kind`, `x`, `y`, `size`, `look`, `glyph`, `purpose`, and optional `links` and `keywords`. Several routes default to an island with the ID `citadel`.

## Install

1. Open a terminal in the app folder:

    ```powershell
    cd <hub>\app
    ```

2. Install the dependencies listed in `package.json`:

    ```powershell
    npm install
    ```

    This installs `@openai/codex`, `three`, `postprocessing`, `n8ao`, `camera-controls`, and `marked`. The browser UI loads the last five from the `/vendor/` route.

## Start

1. Start the server:

    ```powershell
    npm start
    ```

    `npm start` runs `node server.js`. The console prints the Claude and Codex paths it found, then:

    ```text
    Lumen is open at http://127.0.0.1:4777
    ```

2. Open `http://127.0.0.1:4777` in a browser. Use that exact host and port: the server rejects other `Host` headers with `421`.

3. Check sign-in with [`GET /api/accounts`](api-reference.md#get-apiaccounts). To sign in, use [`POST /api/accounts/login`](api-reference.md#post-apiaccountslogin), which opens the official CLI sign-in window. You finish the sign-in yourself.

!!! note "Second start"
    If port 4777 is already in use, the new process prints `Lumen is already running at http://127.0.0.1:4777` and exits with code 0.

## Run your first goal

The browser UI has a composer (`<form id="composer">` in `public/index.html`) with the prompt "Ask a question, or describe a job…". Whatever you send there becomes a `POST /api/goal` request. You can send the same request from a script:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:4777/api/goal `
  -Headers @{ Origin = 'http://127.0.0.1:4777' } -ContentType 'application/json' `
  -Body '{"room": "citadel", "text": "Write a one-page checklist for publishing a blog post", "mode": "auto"}'
```

1. The response is the new goal with `status: "queued"`.
2. Follow progress on the [event stream](events.md): `goal_new`, `plan`, `task_start`, `task_log`, `file_new`, and finally `goal_done` or `goal_fail`.
3. List the results with [`GET /api/files/{room}`](api-reference.md#get-apifilesroom), and open one with `GET /files/{room}/{path}`.

## Stop

- To stop one goal, send `POST /api/stop` with `{"goalId": "<id>"}`.
- To stop all work, send `POST /api/stop` with an empty body. The UI's global stop does the same.
- To stop the server, press Ctrl+C in its terminal. On exit, Lumen ends every live worker process tree.

!!! tip "Restarts"
    After a restart, goals that never started and goals waiting on a plan check go back in the queue. Goals that were running or waiting on another card come back as `interrupted`, because their files may be half-written. Resume or drop each one with [`POST /api/goal/resume`](api-reference.md#post-apigoalresume).

## Developer tool

`tools/cutout.py` removes the flat dark background around an island illustration and saves a transparent PNG. It needs Python with NumPy, Pillow, and SciPy:

```powershell
python -I tools\cutout.py in.png out.png 800
```
