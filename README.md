# SP Data360 Mastery

## TL;DR

- **What:** an open [Agent Skill](https://agentskills.io) (`SKILL.md` plus reference files) that turns an AI agent into a Salesforce Personalization (Data 360 / Marketing Cloud Next) expert. The same folder works in any client that loads that format, including Cursor, Claude Code, GitHub Copilot, Codex, and Gemini CLI. The full client list is at [agentskills.io/clients](https://agentskills.io/clients).
- **Why trust it:** every documented fact cites current official Salesforce docs. Lessons from real implementations that the docs don't state are labeled `(Field-observed, undocumented)`. See [Accuracy model](#accuracy-model) for what was independently verified.
- **Guards against the #1 mistake:** answering with Marketing Cloud Personalization (Interaction Studio / Evergage) knowledge.
- **Use it for:**
  - jump-starting a new customer (discovery, architecture by site type and channel, setup order, go-live)
  - Web SDK and sitemaps, WPM, decisions and recommenders
  - data graphs and calculated, streaming and real-time insights
  - identity resolution, consent, attribution and reporting SQL
  - troubleshooting
- **Install (shared folder):**

  ```bash
  git clone https://github.com/Lior-SF/SP-Data360-Mastery.git ~/.agents/skills/sp-data360-mastery
  ```

  GitHub Copilot and Gemini CLI read that path. Cursor, Claude Code, and Codex use their own folders; the table below has each one. Then ask the agent about Salesforce Personalization.
- **Try it:** *"We're starting a Salesforce Personalization project for a multi-page retail site. Give me the discovery checklist and setup order."* More in [Example prompts](#example-prompts).
- **Update:** `git -C ~/.agents/skills/sp-data360-mastery pull` (use the path you cloned into)
- **Found something wrong?** [Open an issue](https://github.com/Lior-SF/SP-Data360-Mastery/issues/new/choose) with an official source link.

## About

An open Agent Skill that makes AI agents expert in **Salesforce Personalization** — the Data 360–native personalization product sold with Marketing Cloud Next (formerly Einstein Personalization). It follows the [Agent Skills specification](https://agentskills.io/specification): one `SKILL.md` and a `references/` folder. Nothing in the skill is specific to Cursor or Claude.

Every platform fact comes from current official Salesforce documentation and is cited inline. The skill also guards against the most common failure mode: answering with **Marketing Cloud Personalization (MCP)** knowledge. MCP (formerly Interaction Studio / Evergage) is a different product with different objects, SDK behavior and reporting.

## Example prompts

Ask in plain language. Mentioning "Salesforce Personalization", "Data 360", "WPM" or "personalization point" helps the agent pick the skill up. Replace anything in angle brackets with your own details.

**Starting a new implementation**
- "We're starting Salesforce Personalization for a `<multi-page / SPA / Experience Cloud>` site. Give me the discovery questions, the setup order and the go-live checklist."
- "Which license do we need to personalize web and mobile, and what consumes credits?"
- "Recommend an architecture for a site plus a native app that should share one unified profile."

**Web SDK and sitemap**
- "Write a starter sitemap for a server-rendered site with home, category, product, cart and order confirmation pages, wired to `<CMP_NAME>`."
- "How do I send the signed-in customer ID so it matches the CRM record in identity resolution?"
- "Our site is a React SPA. What changes in the sitemap, and do I need `reinit()`?"

**Decisions, WPM and experiments**
- "Personalize a homepage hero slot: one version for known customers, one for anonymous visitors. What goes in each decision, and in what priority order?"
- "I'm starting a personalization point from scratch. Help me design its decisions, write them, and QA the result."
- "WPM doesn't list my personalization point. What should I check?"
- "How do I cap how often a visitor sees an overlay?"
- "Set up an A/B test between two recommenders on one personalization point."

**Data 360 and identity**
- "Design the identity resolution ruleset: match rules, party identification and reconciliation for web plus CRM data."
- "Explain data stream → DLO → DMO → data graph for personalization, and which graph a point needs."
- "Give me Query Editor SQL to check that web visitors are being unified with CRM contacts."

**Measurement and troubleshooting**
- "Give me SQL for views, clicks and CTR per personalization point for the last 30 days."
- "Set up a view → click → purchase funnel with attribution."
- "Decisions come back in the network tab but nothing renders on the page. Walk me through the checks."
- "Events aren't showing up in Data 360 after I accepted the consent banner. Why?"

**Keeping the two products apart**
- "A colleague wants an Einstein Recipe on our personalization point. What's the Salesforce Personalization equivalent?"
- "What's the difference between Salesforce Personalization and Marketing Cloud Personalization (Interaction Studio)?"

## What's inside

| File | Covers |
|---|---|
| [SKILL.md](SKILL.md) | Product guardrails, answer workflow, routing, and the facts agents most often get wrong |
| [references/implementation-playbook.md](references/implementation-playbook.md) | Jump-start for a new customer: discovery checklist, architecture choices by channel and site type, setup order, use-case patterns, measurement plan, go-live checklist |
| [references/platform-and-setup.md](references/platform-and-setup.md) | Architecture, licensing, permissions, Personalization Setup, DMOs, limits, feature timeline |
| [references/data-360-foundations.md](references/data-360-foundations.md) | Data 360 data layer for personalization: data stream → DSO → DLO → DMO, mapping, identity DMOs, match and reconciliation rules, resolution outputs, data graphs, data-layer QA queries |
| [references/web-sdk-and-sitemap.md](references/web-sdk-and-sitemap.md) | Salesforce Interactions SDK, sitemap, consent, identity, Personalization module, flicker defense, Decisioning API |
| [references/sitemap-templates.md](references/sitemap-templates.md) | Copy-ready multi-page / server-rendered starter sitemap, CMP-agnostic consent adapter, optional SPA add-on, catalog/cart/order event formats |
| [references/decisioning.md](references/decisioning.md) | Profile and item data graphs, personalization points, content schemas, decisions, targeting rules, recommenders |
| [references/headless-decisions.md](references/headless-decisions.md) | Reading, QA'ing and writing a personalization point's decisions as JSON through the Connect API: endpoints, input schema, rule tree, GET-to-PUT conversion, safe workflow, building decisions from scratch, decision QA checklist, data graph record lookup |
| [references/calculated-insights.md](references/calculated-insights.md) | Calculated, streaming and real-time insights: types, SQL rules, adding insights to data graphs, targeting and recommender use, freshness, limits, cost, troubleshooting |
| [references/wpm-experiences-campaigns.md](references/wpm-experiences-campaigns.md) | Web Personalization Manager, experience templates, personalization campaigns, experimentation |
| [references/measurement-and-attribution.md](references/measurement-and-attribution.md) | Engagement signals and metrics, attribution, Pipeline and Attribution Intelligence, reporting |
| [references/mobile-and-channels.md](references/mobile-and-channels.md) | Engagement Mobile SDK, server-side decisioning, batch decisions, Agentforce, Einstein Studio |
| [references/sp-vs-mcp.md](references/sp-vs-mcp.md) | How to tell Salesforce Personalization and MCP apart, and what never to say about SP |
| [references/troubleshooting.md](references/troubleshooting.md) | Symptom → cause → confirm → fix playbook |
| [references/sql-cookbook.md](references/sql-cookbook.md) | Data 360 SQL for personalization reporting |
| [references/field-guide-web.md](references/field-guide-web.md) | Field-verified web lessons the docs don't state: consent wiring, browser identity capture, sitemap engineering, SPA hardening, WPM anchors, offline sitemap testing |
| [references/field-guide-data.md](references/field-guide-data.md) | Field-verified data lessons the docs don't state: identity resolution design, connector mapping traps, child-record targeting, SQL diagnosis, credits, rollout, privacy sign-offs |

## Install

Clone into a folder named `sp-data360-mastery` so the folder matches the skill's `name`. The files are the same for every client. Only the parent directory changes.

**Shared path** (GitHub Copilot and Gemini CLI both read this)

```bash
git clone https://github.com/Lior-SF/SP-Data360-Mastery.git ~/.agents/skills/sp-data360-mastery
```

For one project, clone into `.agents/skills/sp-data360-mastery` at the repo root. To commit it with the project, delete its `.git` folder first, or add it as a git submodule. Otherwise git records an embedded repository, not the files.

| Client | All your projects | This project only |
|---|---|---|
| Cursor | `~/.cursor/skills/` | `.cursor/skills/` |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| GitHub Copilot | `~/.copilot/skills/` or `~/.agents/skills/` | `.github/skills/`, `.agents/skills/`, or `.claude/skills/` |
| Codex | `~/.codex/skills/` | `.codex/skills/` |
| Gemini CLI | `~/.gemini/skills/` or `~/.agents/skills/` | `.gemini/skills/` or `.agents/skills/` |

Check your client's documentation for the current skills folder path. Cursor also loads skills placed in the Claude and Codex directories. Gemini CLI can install from the git URL:

```bash
gemini skills install https://github.com/Lior-SF/SP-Data360-Mastery.git --consent
```

Other products on the [client list](https://agentskills.io/clients) use the same `SKILL.md`. Put the clone in the skills directory that product documents.

An agent that does not discover skills on its own can still use the repo: clone it anywhere and tell the agent to read `SKILL.md` and follow it, opening a file under `references/` only when `SKILL.md` routes there.

A web chat with no skill upload and no access to the clone will not pick this up by itself. Claude.ai and Cowork load skills enabled on the claude.ai account, not the `~/.claude/skills/` folder on your machine.

## Update

```bash
git -C ~/.agents/skills/sp-data360-mastery pull
```

Use the path you cloned into. Releases are tagged (`v1.0.0`, …); see [CHANGELOG.md](CHANGELOG.md) for what changed.

**Installed version:** run `git -C <your skill folder> describe --tags` (or `git log -1`). The files carry no version number.

Install by git clone only. Don't copy or zip the folder with a private terms file inside it; that file belongs outside the repository (see [CONTRIBUTING.md](CONTRIBUTING.md)).

## How it works

- Clients that implement Agent Skills load the skill when a prompt matches the description in `SKILL.md`.
- `SKILL.md` holds the guardrails and routing. The agent reads only the reference files a question needs.
- When the Salesforce Docs MCP server is available, the skill tells the agent to re-check volatile facts (limits, UI labels, new features) against live documentation before answering.

## Accuracy model

- **Baseline:** Salesforce release 264 (Winter '27, including October–December 2026 updates and Connect REST API `v68.0`) documentation.
- **Sources:** Salesforce Personalization help, the Salesforce Personalization developer guide, the Salesforce Interactions SDK (Data 360) guide, Data 360 help, and release notes. Workshop and third-party sources are secondary and always labeled. MCP pages are cited only to explain differences.
- **`[src](url)`** — the fact is supported by that official page.
- **`(UNVERIFIED)`** — useful, but not confirmed in documentation.
- **`(Field-observed, undocumented)`** — behavior seen in real implementations but absent from documentation. Re-test after SDK upgrades.
- **`(Field-verified)`** — behavior confirmed by testing in an org, not stated in documentation.
- **`(inference)`** — reasoned from the cited documentation, not stated by it.
- **`(workshop source)`** and **`(third-party)`** — a secondary source: a Salesforce partner workshop, or a site that isn't Salesforce. Treat these as hints, not documentation.
- **`(verbatim)`** / **`doc sample (verbatim)`** — copied directly from an official Salesforce page or sample.
- **Verification:** the entire skill — `SKILL.md` and every file under `references/`, including `headless-decisions.md` and the field guides — was re-verified against live release 264 (Winter '27, October–December 2026) documentation and Connect REST API `v68.0` in v1.12.0 (December 2026), confirming each cited page belongs to Salesforce Personalization rather than MCP, plus blind QA evaluation and automated validator unit tests. Statements labeled `(UNVERIFIED)`, `(Field-observed, undocumented)`, `(Field-verified)` or `(inference)` stay labeled where the docs don't confirm them. See [CHANGELOG.md](CHANGELOG.md). Where two official pages disagree, the skill says so instead of picking one.

## Report a problem or contribute

- **Wrong or outdated fact:** open an issue with the **Incorrect or outdated fact** template. An official source link is required.
- **Missing topic:** use the **Missing topic** template.
- **Changes:** follow [CONTRIBUTING.md](CONTRIBUTING.md). Every pull request runs `scripts/validate_skill.py`.

## Disclaimer

Released under the [MIT License](LICENSE): copy, change and share it, keeping the license notice.

A community knowledge base, not official Salesforce documentation. Salesforce documentation remains authoritative, and features, limits and UI labels change with each release. The skill contains no customer data and no forward-looking statements.

Maintained by Lior Omri ([@Lior-SF](https://github.com/Lior-SF)).
