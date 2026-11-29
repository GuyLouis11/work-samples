# Lumen developer docs

Lumen is a local web app that runs AI coding agents as workers on one machine. You type a goal into a browser page. A planner model splits the goal into at most five tasks, and Lumen runs each task as a Claude Code or Codex CLI process inside a project folder. A 3D "world" of islands shows each project and animates the work as it happens.

!!! info "How these pages were written"
    I wrote these pages from Lumen's source code (`server.js`, `lib/`, `public/`, and `package.json`) as it stood on 2026-11-25. Lumen is my own app. Paths use placeholders such as `<hub>`, and no user data, chat content, or keys appear here.

## Key concepts

| Term | Meaning |
|---|---|
| Island (room, district) | A project area. Each island has a name, a purpose, a working folder under `<hub>/world/rooms/<id>/`, and optional links to real project folders. The world holds up to 12 islands. |
| Goal | One request typed by the user, for example "Draft a release checklist". A goal belongs to one island. |
| Mastermind | The planner. It reads the goal and returns a JSON plan of up to 5 tasks, grouped into steps. |
| Task | One unit of work run by one worker. Tasks in the same step run in parallel; later steps see earlier results. |
| Worker | A CLI process: a Claude Code worker, a Codex worker, or an image worker (Codex with an image-generation skill). |
| Approval card | A pause that waits for the user: a plan check or a question a worker raised. |
| Playbook | A saved plan that runs again in one click, skipping the planning step. |
| Routine | A schedule that starts a goal or playbook every hour, day, weekday, or week. |
| Event | One line in the append-only event log. The UI draws every animation from events. |

## Mode of a goal

| Mode | What runs |
|---|---|
| `auto` | The Mastermind plans, then workers run the tasks. A plain question in `auto` mode switches to `ask`. |
| `ask` | A fast answer to a question, without a plan. |
| `claude` | One Claude Code worker. |
| `codex` | One Codex worker. |
| `image` | One image worker. |
| `resume` | Continues an existing desktop chat. Set internally by `POST /api/history/continue`. |

## Built-in safety limits

These limits are in code, not in prompts:

- Up to 3 goals at once, and only 1 working goal per island.
- At most 2 Claude processes, 2 Codex processes, and 1 image job at the same time.
- At most 5 tasks per goal and 15 minutes per task.
- A guard stops a worker that loops, passes a step limit, or passes a token or spending cap.
- Workers cannot start other workers. Every worker prompt forbids sending, posting, publishing, paying, or deleting.
- The HTTP server answers only on `127.0.0.1:4777` and checks the `Host` and `Origin` headers.

## Where to go next

- [Getting started](getting-started.md): install, start, and open Lumen.
- [HTTP API reference](api-reference.md): every route in `server.js`.
- [Event stream reference](events.md): the server-sent events the UI listens to.
