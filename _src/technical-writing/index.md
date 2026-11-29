# Technical writing

<p class="lede">Two documentation sets for tools I built and use. I wrote each page from the source code and from my own test runs, so every flag, default, error message, and timing comes from the real thing.</p>

## Cloud GPU rendering toolkit

Bash scripts that render Remotion (React) videos on rented Runpod GPU pods: create a pod, set it up, render with parallel processes, join the parts, and copy the video back.

| Page | Type | Shows |
|---|---|---|
| [Render a Remotion video on a cloud GPU pod](gpu-rendering/index.md) | Getting-started guide | A task from zero to a finished file in six steps, with expected output and measured results. |
| [Command reference](gpu-rendering/cli-reference.md) | CLI reference | Every script's arguments, environment variables, outputs, and exit codes. |
| [Troubleshooting](gpu-rendering/troubleshooting.md) | Troubleshooting | Real failures from setup, rendering, and joining, each with the cause and the fix. |

## Lumen developer docs

Lumen is a local Node.js app that runs Claude Code and Codex CLI workers on goals typed into a browser page.

| Page | Type | Shows |
|---|---|---|
| [Overview](lumen/index.md) | Concepts | Key terms, goal modes, and the safety limits built into the code. |
| [Getting started](lumen/getting-started.md) | Install guide | Prerequisites, install, first goal, stop and restart behavior. |
| [HTTP API reference](lumen/api-reference.md) | API reference | Each route with its body fields, responses, errors, and source line references. |
| [Event stream reference](lumen/events.md) | Event reference | The server-sent event shape, the replay rules, every event type, and a client example. |

## How I write

- **Task first.** Guides start from what the reader is trying to do, and every step ends with what they should see.
- **From the source.** Reference pages are checked against the code. Where a script's comment and its code disagree, the docs follow the code.
- **Measured, not guessed.** Timings are marked *measured* and come from real runs.
- **Plain words.** Short sentences, active voice, one term for one thing, and no secrets, keys, or personal paths in examples.
