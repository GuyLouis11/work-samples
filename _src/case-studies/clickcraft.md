# ClickCraft: an AI phone-answering service a busy owner can understand in one minute

<p class="lede">A website and an operator console for a service that answers calls for small local businesses, built so that a visitor can hear the product in one click and nothing can go live by accident.</p>

| | |
|---|---|
| **My role** | Founder and product owner. I set the product rules, chose the direction, and reviewed every version. Design and build were done with AI coding agents working from my briefs. |
| **Timeline** | October 2026 |
| **Platform** | Marketing site on Cloudflare Workers with a Supabase sign-up form. Operator console served locally by FastAPI. |
| **Status** | Pilot. The site is live at [clickcraft.ink](https://clickcraft.ink). Answering for client businesses is not switched on yet. |

![ClickCraft home page: the headline "Good calls. Even when you're busy." above a voice picker with a play button](../../assets/img/clickcraft-hero.jpg)

## The problem

Plumbers, HVAC techs, and cleaners miss calls while their hands are busy, and a missed call is often a lost job. AI answering services exist, but their sites lead with features and jargon. An owner who reads the page between jobs, usually on a phone, has to work out on their own what a call would sound like and what happens to it.

There was a second, internal problem. The service runs with one operator. That person needs to set up each business without editing code, and must never switch on answering for a business before it has been tested.

## Users

| User | Context | What they need |
|---|---|---|
| Business owner | On a phone, between jobs, skeptical of "AI" | Hear the voice, see what happens to a call, and ask for a call plan in under a minute. |
| Operator (me) | At a desk, setting up and reviewing | Plain forms, visible save state, and an honest list of what is still missing before launch. |

## Constraints

- **Honest samples.** Voice previews are scripted text-to-speech. The page says so, and nothing plays until the visitor presses play.
- **Off by default.** Answering stays off for a business until every launch check is recorded.
- **No secrets on screen.** The console never shows keys or tokens.
- **Free tiers.** Hosting, database, and forms run on free plans.

## Process

1. **Research.** I compared eleven answering services from their own pricing and product pages: how each one bills, and what setup and usage include. This set the plan structure and the questions the page had to answer.
2. **Page structure.** Hear it, see the flow, pick a plan, ask for a call plan. Each section answers one question an owner has.
3. **Flows.** The call flow on the page is three steps and an end state. The sign-up flow is one form. The operator flow is set up, check, launch.
4. **UI and checks.** Each version was reviewed in desktop and phone screenshots. The sign-up form was tested end to end with test requests: an invalid request returns 400, a request from another site returns 403, a valid one returns 201, and a retry returns the same reference instead of a duplicate.

## Key decisions

### 1. Lead with sound

The voice picker sits directly under the headline: two voices, each described in three words ("Warm. Clear. Conversational."), and one large play button. Hearing the product is the fastest way to decide whether it sounds like your business.

### 2. Show the outcome, not the technology

Under the player, a three-step strip goes from "A customer calls" to "The details reach you". It ends on a sample of the message the owner gets ("Kitchen sink · weekday visit · Customer requested a callback"). The strip is labeled as a scripted preview and an illustrative workflow.

<div class="compare">
<figure><img src="../../assets/img/clickcraft-flow.jpg" alt="Desktop: voice picker, play button, and a three-step call flow ending in a sample message card" loading="lazy"><figcaption>Desktop: the call flow ends on the message the owner receives.</figcaption></figure>
<figure class="phone"><img src="../../assets/img/clickcraft-mobile.jpg" alt="Phone: the same voice picker and call flow stacked in one column" loading="lazy"><figcaption>Phone: voices side by side, the flow stacked, the play button within thumb reach.</figcaption></figure>
</div>

### 3. A settings page, not a dashboard

The operator console uses a plain preferences pattern: labeled fields, a visible save state, and no charts or invented metrics. Each section opens with an honest "Still needed" line, so the operator sees what is missing before reading any field.

![Operator console: the Offer and audience form with a "Still needed" line and a "Saved" confirmation next to the save button](../../assets/img/clickcraft-controls.jpg)

### 4. Launch is a checklist, and the default is off

Each client workspace shows how many launch checks remain and says outright that the service is off. Answering can't be switched on until voice quality, the transcript test, business facts, the fallback, the calendar test, and the usage limit have each been recorded.

<figure class="narrow"><img src="../../assets/img/clickcraft-launch-checks.jpg" alt="Client workspace: 10 launch checks remaining, service is off, followed by the list of checks" loading="lazy"><figcaption>A demo workspace: "10 launch checks remaining. Service is off."</figcaption></figure>

## Outcome

- The site is live with voice previews, plans, an FAQ, and a working sign-up form. Duplicate requests are caught.
- The console covers setup, appointment rules, usage limits, and launch checks, backed by 40 automated tests that run offline.
- No client business has the service switched on yet, so there are no conversion or call numbers to report.

## What I'd do next

1. **Five owner interviews.** Watch owners use the page on their own phones, and time how long it takes them to say what the service does.
2. **Measure the funnel.** Track play-button presses, scroll depth to the plans, and form starts against form submissions.
3. **One live pilot.** Switch on one business with every check recorded, then review a week of real calls with the owner and adjust the message format they receive.
