# Lumen: one calm screen for a team of AI agents

<p class="lede">A local workspace where two AI coding assistants take on jobs across many projects, and the owner only steps in when a decision is needed.</p>

| | |
|---|---|
| **My role** | Solo: product owner, designer, and builder. I wrote the briefs, made the UX calls, tested every version, and built it with AI coding agents (Claude Code and Codex), the same tools the product runs. |
| **Timeline** | 18 to 23 November 2026, about 20 versions |
| **Platform** | Desktop web app on `127.0.0.1`, Node.js server, Three.js world view |
| **Status** | Working app, in use on my own machine |

![Lumen home view: a 3D map of project islands, an Activity rail on the left, and the typing box at the bottom](../../assets/img/lumen-world-v19.jpg)

## The problem

I run several kinds of work at once: video production, an online shop, coding projects, and research. AI coding assistants can do much of it, but each one lives in its own terminal window. With two assistants and a dozen projects there was no overview, no single place to approve a risky step, and no memory shared between them.

The goal: one screen that answers three questions at a glance.

1. **Does anything need me?** What exactly, and what happens when I press each button?
2. **What is happening right now?**
3. **Where do I type, and who will do the work?**

## Users

One primary user: the owner, who delegates the work and reviews results but does not want to read logs or learn model names. Every round of feedback came from using the app for real jobs, then writing down where it stopped making sense.

## Constraints

- **Local and private.** The server answers only on the local machine. It uses the assistants' own signed-in command-line tools, never private back ends or pasted keys.
- **Safety in code, not in prompts.** Workers may not send, post, pay, or delete. Plans, browser use, and paid cloud GPUs each wait for the owner's click.
- **Plan limits.** Both assistants run on subscription plans with usage limits, so the app caps parallel work (3 jobs at once, 2 workers per assistant) and shows how much of each plan is used.
- **Nothing removed.** When the screen got busy, features had to move or fold, not disappear. Everything stays within two clicks.

## Process

I did not sketch on paper. I sketched in working code and kept written briefs as the spec, because a running prototype with real jobs exposed problems faster than static frames.

<figure>
<svg viewBox="0 0 760 150" role="img" aria-labelledby="flowTitle" class="diagram">
<title id="flowTitle">Job flow: the owner types a job, the Mastermind plans it, the owner checks the plan, workers run it, a second check reviews it, and the result is ready</title>
<g class="d-node"><rect x="4" y="40" width="108" height="56" rx="10"/><text x="58" y="64">Owner types</text><text x="58" y="82">a job</text></g>
<g class="d-node"><rect x="132" y="40" width="108" height="56" rx="10"/><text x="186" y="64">Mastermind</text><text x="186" y="82">plans ≤ 5 tasks</text></g>
<g class="d-node d-accent"><rect x="260" y="40" width="108" height="56" rx="10"/><text x="314" y="64">Owner checks</text><text x="314" y="82">the plan</text></g>
<g class="d-node"><rect x="388" y="40" width="108" height="56" rx="10"/><text x="442" y="64">Workers run</text><text x="442" y="82">in parallel</text></g>
<g class="d-node"><rect x="516" y="40" width="108" height="56" rx="10"/><text x="570" y="64">Second check</text><text x="570" y="82">by other AI</text></g>
<g class="d-node d-done"><rect x="644" y="40" width="112" height="56" rx="10"/><text x="700" y="64">Result ready</text><text x="700" y="82">to review</text></g>
<g class="d-line"><path d="M112 68h20M240 68h20M368 68h20M496 68h20M624 68h20"/></g>
<text x="314" y="124" class="d-small">optional: "Check the plan with me first"</text>
<text x="186" y="24" class="d-small">a plain question skips planning and gets a fast answer</text>
</svg>
<figcaption>The job flow. Amber marks the one step that waits for the owner.</figcaption>
</figure>

| Round | What I saw while using it | What changed |
|---|---|---|
| First build | The flat map felt "too basic" to want to open every day. | A 3D world of islands, one per project, with characters that walk to work when a real job starts. |
| Clarity 1 | The camera moved on its own and I lost my place. | The camera never moves unless I move it. A left rail lists Needs you and Working now. |
| Layout | At 1280 px the project bar covered the menus. | The project bar always sits on its own row. Short windows get compact rules. |
| Trust | I couldn't tell whether everything was actually running. | A status pill opens "Is everything working?", built only from real checks. |
| Speed | A simple question took 19 to 134 seconds, because it went through full planning. | Questions are detected and answered directly. Measured: first words in 1.5 s, full answer in 4 to 5 s. |
| Room | The chat panel felt cramped. | A wider panel that resizes, docks, or pops out, and remembers its size. |
| Clear words | "I just don't understand a lot of what it's asking me." | The rework below. |

## Key decisions

The last round was the biggest. Earlier rounds had made the screen tidier, but the wording still did not answer the three questions. I wrote one brief with principles, a word map, and a card template, then applied it to every screen.

### 1. Fixed zones, one focus each

Top bar for status and menus, left rail for activity, the world in the center, the typing box at the bottom, project details on the right. Nothing floats over the world unless it is needed now.

### 2. Every card that asks something follows one template

- **The title is a question:** "Approve this plan?", "Claude has a question", "Use your Chrome?"
- **One line of context:** which job, which project.
- **Buttons named by outcome**, recommended one first: "Yes, start it", "Fix these for me", "Skip this step".
- **One line under the buttons** says what happens next.
- **Details fold away.**

### 3. Plain names first

| Before | After |
|---|---|
| Waiting for you | **Needs you (5)** |
| 1 thing to check | **2 results to review** |
| Playbooks | **Ready-made jobs** |
| Routines | **Scheduled jobs** |
| Pods, Runpod Forge | **Cloud GPUs** |
| Cross-check | **Second check by the other AI** |
| Show me the plan first | **Check the plan with me first** |
| Tokens, effort levels | Folded into "How it was done". The main view shows cost only. |

The playful island names stayed, as secondary labels: **Jobs** · Guild Hall.

### 4. One color per meaning

Amber means needs you, mint means done or OK, red means a problem, lavender means working. "Needs you" appears in the top bar only when the count is above zero.

<div class="compare">
<figure><img src="../../assets/img/lumen-before-v17.jpg" alt="Before: a project panel titled YouTube Observatory, a Right now rail, and a status line reading 1 thing to check" loading="lazy"><figcaption><strong>Before.</strong> Fancy names lead, the rail mixes team settings with activity, and tokens sit in the main view.</figcaption></figure>
<figure><img src="../../assets/img/lumen-after-v19.jpg" alt="After: an amber Needs you button with a count, an Activity rail with Needs you and Working now cards, and a plan with a second check" loading="lazy"><figcaption><strong>After.</strong> "Needs you (5)" leads, cards ask questions, each step shows who did it, and the result carries a "checked" chip.</figcaption></figure>
</div>
<p class="note-small">Screenshots from test runs. Personal job titles are blurred.</p>

## Outcome

- Lumen is where I hand out work across my projects. Each approval card now says what it wants and what each button does, with the details folded.
- Plain questions answer in seconds instead of minutes (measured: first words in 1.5 s).
- Every feature from before the rework is still there, and each is within two clicks.
- Work done by one assistant can get a second check from the other before I review it, and the outcome chip says whether it passed.

These results are from one user. Nobody else has tested Lumen yet.

## What I'd do next

1. **Test with people who aren't me.** Five short sessions with people who run AI tools for their work, watching the first job from an empty screen.
2. **Measure the cards.** Log the time from a card appearing to a decision, and how often "Details" gets opened. If people open it often, the summary line is missing something.
3. **An accessibility pass.** Keyboard paths through the world view, and contrast checks of text over the 3D background.
4. **A narrow layout.** The app is desktop-only today. A phone view for approving cards away from the desk is the most-wanted missing piece.
