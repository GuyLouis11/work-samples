# Projects

<p class="lede">Open-source tools I built and published on GitHub. Each one runs from its README, ships with tests, and says plainly in its Limitations section what was and was not tested.</p>

## ai-lead-router

**Inbound lead scoring and routing.** [github.com/GuyLouis11/ai-lead-router](https://github.com/GuyLouis11/ai-lead-router) · Python, n8n, webhooks

A Python service and CLI that takes inbound leads as JSON, validates and de-duplicates them, and enriches each one with company size, industry, free-mail detection and seniority from the job title. It then scores the lead through a pluggable provider: a deterministic mock by default, or any OpenAI-compatible or Anthropic endpoint, with strict JSON checks and a recorded fallback. Tiers, owner round-robin and SLAs come from a TOML rules file. Each routed lead becomes a CRM-style JSON record and a Slack-style webhook alert. It runs as an HTTP service, and an included n8n workflow calls it. 46 tests; the 15 fictional sample leads route as labeled in mock mode.

## llm-eval-harness

**Rubric grading and regression gates for LLM outputs.** [github.com/GuyLouis11/llm-eval-harness](https://github.com/GuyLouis11/llm-eval-harness) · Python, LLM evaluation

A small eval harness. Rubrics are TOML files with weighted criteria and score anchors, and golden sets are JSONL. It runs deterministic checks first (regex, length, required terms, banned phrases, valid JSON, chapter timestamps, opt-in unit tests), then grades with a pluggable judge: mock, OpenAI-compatible or Anthropic. It also runs pairwise A/B comparisons with position swap to catch position bias, and a baseline-vs-candidate regression gate that exits non-zero for CI. Reports come out as Markdown and self-contained HTML. Example packs cover writing, code and video descriptions. 54 tests.

## remotion-ad-variants

**One creative brief to a matrix of paid-social ads.** [github.com/GuyLouis11/remotion-ad-variants](https://github.com/GuyLouis11/remotion-ad-variants) · Remotion, React, TypeScript

A Remotion template that reads a brief as JSON or CSV and expands it into every hook x CTA x aspect ratio (9:16, 1:1, 16:9) x duration variant. Include and exclude rules and a cap trim the list, and each variant gets a stable name such as `hookA-cta1-9x16-15s`. Pure TypeScript modules handle the brief schema, safe zones per placement, caption timing in frames and the render plan; a React component draws the ad in brand colors. A GitHub Actions workflow, started by hand, renders each variant to MP4. 49 unit tests plus a type check; the sample brief plans 24 variants.
