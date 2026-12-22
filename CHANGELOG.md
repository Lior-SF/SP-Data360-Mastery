# Changelog

Notable changes to this skill. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.12.0] - 2026-12-22

Full live-documentation audit and Winter '27 (October–December 2026 + Connect REST API `v68.0`) alignment, validator/CI hardening, code-sample bug fixes, privacy scrub, and blind QA pass (also rolls up the November 5, 2026 doc cross-check fixes from `main`).

### Added

- **Web experience templates (`Handlebars with JavaScript`):** documented all three template types (`Handlebars` legacy, `Handlebars with JavaScript` / `EnhancedHandlebars`, `Agent Script`), lifecycle hooks (`preRender`, `postRender`, `revert`, Promise/rejection/timeout/cleanup rules and `context` fields), direct Output Data Path & wildcard `*` substitution variable rules, WPM picker `defaultValue` requirement, and Content Security Policy (CSP nonce + WPM `style-src 'unsafe-inline'`) in `SKILL.md`, `references/wpm-experiences-campaigns.md`, `references/web-sdk-and-sitemap.md`, `references/troubleshooting.md`, `references/implementation-playbook.md` and `references/sp-vs-mcp.md`.
- **New Winter '27 (Oct–Dec 2026) Salesforce Personalization & Data 360 features:**
  - Third personalization type **`Profile Data`** (merge fields only, works with Data 360 real-time without an SP license or SP credits; points only).
  - **Offer Treatment Selection** (Dec 2026, objective-based recommenders selecting from up to 100 variants per offer via a directly related `Content Variant DMO`), **Objective-Based Account Recommendations** (Oct 2026, B2B Account graphs), two predefined email objectives (**`Maximize Email Clicks`**, **`Maximize Revenue with Email Content`** on `Electronic Media`), and the **Full-Screen Guided Recommender Flow** with nested filter groups.
  - New targeting resources **`User Agent`** and **`Location`** across decisioning, playbook, mobile and field-guide references.
  - **On-Demand Analytics (`Update Analytics Now`)** up to 1×/hour for both Experiments and Attribution Intelligence, plus the **24-hour** Attribution schedule.
  - **Marketing Cloud Next Campaigns** 1:1 linking with Personalization Campaigns, **Personalization Path Flow Elements** limits, and the **SP Learning Map**.
  - **MCP Guided Transfer** (Nov 2026, External Client App per dataset + integrated Sitemap Converter) in `references/sp-vs-mcp.md` and `references/platform-and-setup.md`.
  - **Data 360 SQL / `SQL Insights Builder`** (CTEs, `Data Lens`, `OR`/`IN`/`COALESCE`, Currency unsupported, Legacy SQL deprecation, `Data Cloud Calculated Insights Agent` Beta), **Data Graph Secondary Lookups** (3 fields on Standard DG, unsupported on Real-Time DG), **Automatic Empty String Exclusion**, **Adhoc Filter Child Limit**, **Idempotent Data Kit Redeployment**, and **Identity Resolution Recommended Match Rules**, **Per-Job Processing History** and **MDM Prematched Profile Import**.
- **`scripts/test_validate_skill.py`:** 39-test stdlib `unittest` suite covering frontmatter, fences (including tilde and unclosed fences), links, URL-decoded paths, case-exactness, repo-root containment, anchors, citations, listings, cross-references, MCP rules and publication-safety patterns; executed automatically in GitHub Actions CI.
- **Additional Data 360 & SDK details (Nov 5 cross-check):** streaming insight limits in `references/calculated-insights.md`, note that the SDK doesn't set `locale` automatically in `references/decisioning.md`, `Personalization Intelligence Admin` and enhanced data space security prerequisites in `SKILL.md`, and `PUT` guard for campaign-created and Marketing Cloud Next points in `references/headless-decisions.md`.

### Changed

- **Personalization Campaigns expanded:** updated all references and `SKILL.md` to reflect October 2026 support for both **`Dynamic Content`** and **`Recommendations & Offers`** across both **`website`** and **`mobile`** channels (flagging the stale `persnl_campaign_prereq.htm` doc conflict).
- **Billing & limits:** updated billable usage to two usage types (`Personalization Decision` Personalization Credits vs `Personalization Decisioning` Flex Credits), added the `Real-Time Personalization - MUVs (100K)` add-on and MC Next non-billed feature split, and raised documented limits (filter conditions `10` → `25`, item CI / profile DG / DMO filter values `100` → `500`, MCA/MCE+ `3` objective-based recommenders).
- **WPM access & `Page URL` caveat:** promoted the `Data Cloud Setup` → `Websites & Mobile Apps` → `Personalization` tab → `Open Web Personalization Manager` launch path (keeping `?sf_personalization_wpm` as Alternative) and documented that WPM `Page URL` runs before sitemap resolution, skipping contextual attributes (`Visit Context`, `anchorId`) unless `Current Page Type` is used.
- **Connect REST API `v68.0` & DMO API names:** bumped `references/headless-decisions.md` and troubleshooting examples to `v68.0` (`v67.0+` min for `targetingRules`), added `GET /personalization/personalization-points` and `personalization-schemas`, added `"experiments"` to `READ_ONLY` in `clean()`, added `MarketingPersonalizationCampaign`/`Wpm` to `source`, resolved `isMapped` as `v68.0` API version skew, updated DMO API names to `ssot__…__dlm` and `PersnlRcmdItemLog_std__dlm`, and resolved the 15 KB IR input-record limit (primary + contact points) and the 10 related-DMO real-time insight cap (org-wide across all data spaces).
- **Mobile SDK, Agentforce & Experience Cloud:** documented the **React Native Low-Code v3.0.0** breaking split (`@salesforce-data-cloud/react-native-cdp` + `@sfmc/react-native-sfmc-core`), iOS low-code pod `~> 1.2`, Android `compileSdk 36`, native `eventFlushRate` quantity `1`, Agentforce `Topic` → `Subagent` rename, Experience Cloud `Data 360` card / modern LWR URLs / Aura mappings / Agentforce Orchestrator editions, and marked `track-personalization-engagement.html` as legacy for web alongside `persnl_experience_web_engagement_tracking.htm` (`No Schema (Default)`, View/Click only on web).
- **Real-time refresh & insights:** documented the two-layer `Data Graph Refresh Process` (millisecond Overlay for Web SDK, Ingestion API and CRM + 30-minute background lakehouse graph + daily full rebuild), real-time session merge behavior for CIs and standard segments, the internal 264 real-time insight aggregate conflict (`Count`/`Sum`/`Maximum`/`Minimum`), and removal of streaming insights from the 264 data-graph structures doc.
- **Validator & CI hardening:** `.github/workflows/validate.yml` now fails closed on `push` and same-repo PRs when `BANNED_TERMS` is missing/empty (instead of silently dropping `--require-terms`), and `scripts/validate_skill.py` now checks JWTs, AWS `ASIA` keys, Salesforce `3MVG9` consumer keys, hyphenated Data 360 tenant hosts, beacon URLs, `vf.force.com`/`evergage.com` hosts, non-`\b` Salesforce IDs, concatenated multi-word banned terms, explicit missing `--terms-file`, UTF-8 BOM, inline triple-backtick/tilde/unclosed fences, MCP heading-stack inheritance and root `.htm` URLs, titled `[src]` links, case-exact paths, repo-root containment, duplicate GitHub anchor slugs, stale listing entries, range endpoints and intra-file `§N` cross-references.
- **`README.md` & `CONTRIBUTING.md`:** updated the Accuracy model verification record to v1.12.0 (December 2026), added `(verbatim)`, aligned `SKILL.md` limit wording (`500 lines or fewer`), and documented the validator unit tests and fail-closed CI behavior.

### Fixed

- **Privacy & generic wording:** generalized field examples and troubleshooting wording across references, and replaced unlisted `(design pattern)` in `references/implementation-playbook.md` with `(inference)`.
- **Removed dead 404 docs & doc-drift bugs:** removed dead links (`mc_persnl_personalization_schema_configure.htm`, `persnl_analytics_attribution_settings.htm`, `persnl_setup_pers_attribution_intel_data_deploy.htm`), replaced stale `c360_a_calculated_insights_aggregates.htm` identity-link citations, updated `50% HDI` → `50% Credible Interval`, fixed `Chance to beat all` control condition and no-control-cohort experiment option, aligned WPM `Disabled` off-label as `(UNVERIFIED)`, fixed the `troubleshooting.md` experiment participant-count contradiction, fixed `implementation-playbook.md` Pattern 5 (`Current Page Type`) and setup order (IR ruleset & Use Case Setup after stream mapping + Basic Settings step), and incorporated the Nov 5 doc cross-check fixes (`IDName` default, `clearPersistedIdentities()`, `window.getSalesforceInteractions()`, live `cookieDomain` warning, child-record cap/sort wording, `Exact Normalized` email/phone qualifier, `event_day` alias, HTTP 429 throttling, Query Editor permission label, and Q10b source-records framing).
- **JavaScript & SQL sample bugs:** fixed `references/troubleshooting.md` reload triage (IIFE + SPA/`reinit()` vs Local Overrides/`Inject` + guarded `getConsents()` purpose check), hardened `references/sitemap-templates.md` (`H.mem` fallback on `QuotaExceededError`, single `CMP.subscribe` hook, non-empty `order.id` guard, deferred `sendPageLoadEvents`, unified `readItemId`, `onDomReady(initSitemap)`, safe path regex helper, immediate `H.poll` clear), restored `el.dataset.spOriginal` on empty content in `references/wpm-experiences-campaigns.md`, made all JS blocks pass `node --check`, and fixed SQL across `references/sql-cookbook.md`, `references/measurement-and-attribution.md`, `references/data-360-foundations.md` and `references/field-guide-data.md` (Data 360 SQL `DATE_TRUNC`/`DATE_ADD`, `NULLIF` divide-by-zero guard, `WHERE` action and `IS NOT NULL` filters, ad-hoc funnel `GROUP BY` IDs, and missing SQL status tag).

## [1.11.1] - 2026-11-02

Full audit of the repo: contradictions, code errors, dangling references and use-case hints fixed.

### Added

- `scripts/validate_skill.py`:
  - `--require-terms` fails when no private customer terms were loaded. CI sets it only when the `BANNED_TERMS` secret exists, so pull requests from forks run without the term check.
  - The terms file can live outside the repository (`~/.config/sp-data360-mastery/customer-terms.txt`); `.customer-terms.txt` stays as a git-ignored fallback; `--terms-file` can be repeated.
  - `#anchor` checks for links, and links with parentheses or titles.
  - `§N` cross-references now also work inside backticks, in ranges (`§2.1–§2.3`) and as `web §` / `data §` shorthand. Lines marked "since renumbered" are skipped.
  - The safety scan covers every text file (including `LICENSE`), tenant hosts such as `*.my.salesforce.com`, email addresses, and customer terms split by extra spaces or a line break.
  - `README.md` and `CONTRIBUTING.md` are checked for unlabeled MCP citations.
  - A `[src]` link to a non-Salesforce or workshop host must carry a `(workshop source)` or `(third-party)` label, and only `help.salesforce.com` and `developer.salesforce.com` links count toward the 10 required citations.
- `CONTRIBUTING.md`: a table of every label in use, a "What is checked, and by whom" section, and where the private terms file lives.
- `README.md`: how to see the installed version, and a note that `.git` must be removed before committing a clone.
- References: corrected `references/sitemap-templates.md` starter (IIFE wrapper, guarded `Personalization.Config.initialize`, re-injection handles) and a QA query for the Individual row count in `references/data-360-foundations.md`.

### Changed

- CI runs the validator with `--strict`.
- Reference files may have at most 500 lines (the validator failed only above 600 before).
- `README.md` Accuracy model: the baseline is release 264; the last full independent re-verification was v1.6.1 (September 2026), and later additions are cited or labeled. Added the `(Field-verified)`, `(workshop source)` and `(third-party)` labels and the secondary-source rule.
- `CONTRIBUTING.md` and `.github/pull_request_template.md`: all labels, SQL tags, `--strict`, and the places that state the baseline release.
- `CONTRIBUTING.md`: MCP-citation rule matches the validator (heading exemption documented).
- References: decision write workflow in `references/headless-decisions.md` (a `Draft` can't test rules, `TestMode` is used on a test point, live decisions are never edited first); identity-link and unified object names in SQL use placeholders; DMO naming forms, diagnostics and permission conflicts are marked UNVERIFIED where the docs disagree; example wording made generic.
- `README.md`: the `headless-decisions.md` row now lists building decisions from scratch and the QA checklist, and the example prompts include a from-scratch decision request.
- `references/headless-decisions.md` §7: the reachability check names the catch-all item it relies on, and the checks from **Reachability** onward are labeled review practice rather than documented requirements.

### Fixed

- `SKILL.md`: `isMatch`, real-time freshness, sign-in linking, funnel counting, experiment settings, consent replay, `Personalization User` permissions and the Gears claim now match the references and carry labels where unverified. The description is shorter.
- `references/sitemap-templates.md`: order and cart memos, no empty `ReplaceCart` when data isn't ready, guarded consent calls, safe `sessionStorage`, and no stacked page-load listeners in the SPA add-on.
- `references/field-guide-web.md`: the consent-gate example uses `<CATEGORY_A>` / `<CATEGORY_B>`, states the AND behavior and the Shadow DOM caveat, and the wording is generic.
- `references/sp-vs-mcp.md`, `references/web-sdk-and-sitemap.md`: claims that came only from the MCP migration page are labeled UNVERIFIED for SP (selector-less zones, `onConsentGrant`, Shadow DOM); cookie prefix test is `/^_{1,2}sfid_/`.
- `references/wpm-experiences-campaigns.md`: the content zone handler example guards null and restores the original content on revert.
- `references/sql-cookbook.md`, `references/measurement-and-attribution.md`: click-through rate uses `100.0 *`, the shared-identifier query is masked by default, a dead documentation link was removed, and IDs and consent values in examples are placeholders.
- `references/decisioning.md`, `references/troubleshooting.md`, `references/implementation-playbook.md`, `references/calculated-insights.md`: `EnableDiagnostics` on authenticated calls is marked UNVERIFIED, plus smaller wording and cross-reference fixes.
- `CHANGELOG.md` compare links: `[Unreleased]` now starts at `v1.11.1`, and `[1.11.0]` was added. Two historic `field-guide-data.md §3.1` mentions are marked "since renumbered".

## [1.11.0] - 2026-11-02

### Added

- `SKILL.md`: a "Building decisions from scratch" fact. Ask for the decision matrix, the point's schema and data graph, a seed decision read raw through the API and the stored values of the tested fields before drafting rules.
- `references/headless-decisions.md` §6.1: the from-scratch workflow (intake, derive from a seed decision, write as `Draft` to a test point, QA, `TestMode`), including the fallback when the user has no API access.
- `references/headless-decisions.md` §7: QA checks for reachability, same-row conditions, content matching targeting, coverage and flags against their source rows.

## [1.10.5] - 2026-10-18

### Added

- `references/field-guide-web.md` §2.4: a reload inside the sign-in refresh window loses the refresh timer with the page, so store the bind time in `sessionStorage` and refresh once on the next page, treating a negative gap (clock moved back) as not recent. Also in `SKILL.md` and the `troubleshooting.md` symptom "Signed-in visitors still get anonymous or default decisions".
- `references/field-guide-web.md` testing: continue the virtual clock across a simulated reload.
- `references/field-guide-data.md` §7: a sign-in that brings no new identifier isn't a switch under either unbind policy, with the attribution and device-split trade-off. Also in the same `troubleshooting.md` symptom.

### Changed

- `references/field-guide-web.md` §2.3: arm network logout signals with intent **and disarm once handled**. Left armed, a logout's 2xx could rotate the device of a different user who signed straight back in. Once intent resets at once and disarms, the network signal never acts.

## [1.10.4] - 2026-10-13

### Added

- `SKILL.md`: a "Real-time freshness" fact. Web SDK events reach a real-time graph at once, and a sign-in links the device to the member's existing unified profile in milliseconds without a scheduled identity resolution run (documented). Unified profiles arrive once a day and the lakehouse version refreshes hourly, so data from other streams shows later (Field-observed).
- `references/headless-decisions.md` §8: before and after a sign-in, the lookup moves the device from its own unified ID to the member's, which matches documented real-time matching.
- `references/field-guide-web.md` §2.2: a sign-in after an in-place sign-out binds only if the site pushes the identifier again (Field-observed). Also in the §2.1 identity contract and its regression test, the `troubleshooting.md` symptom "Signed-in visitors still get anonymous or default decisions", and `SKILL.md`.

### Changed

- `references/field-guide-data.md` §3: "Batch updates can lag for active visitors" now separates the documented refresh behavior (real-time events, hourly lakehouse version, session extension) from the field-observed delay for source data streams. It marks the end-to-end delay and the effect of CRM connector streaming as undocumented, and labels the real-time matching of people who exist only in a source stream as inference.

## [1.10.3] - 2026-10-12

### Changed

- `references/wpm-experiences-campaigns.md` §3:
  - `Replace an Element` accepts only `div`, `p`, `header`, `footer`, `section`, `article`, `nav` and `table` targets (Field-observed); whether the Add methods share the list is (UNVERIFIED).
  - "Element must be present on page" is now described from field observation, replacing the earlier UNVERIFIED note, with the reload-and-check fix.
  - Check the selector `Select Element` proposes for runtime state classes and multiple matches.

## [1.10.2] - 2026-10-12

### Changed

- Reading a profile's real-time data graph record now starts with a question: does the user have Workbench or other API access to the org? If yes, the REST lookup (`references/headless-decisions.md` §8, with the Workbench REST Explorer steps); if not, the Flow action (`references/troubleshooting.md`). The inputs to ask for are listed once. Added to `SKILL.md`, §8 and the troubleshooting bullet.

## [1.10.1] - 2026-10-12

### Added

- `references/headless-decisions.md`:
  - §2: an example `GET` of a point, with fake values.
  - §8: example lookup, standard-copy and metadata requests, with fake values, and the identity link DMO name for the standard Individual graph.
  - §6: the `TestMode` step says it uses the Decisioning API with a Data 360 token, links to [decisioning.md](references/decisioning.md) §5.3, and adds an example body and the on-page `Personalization.fetch` call.

### Changed

- `references/headless-decisions.md`, Gaps: "a link with nothing nested under it" now gives the observed context (record skipped by identity resolution's 15 KB limit, duplicate contact points from unstable keys), how to check it and how to fix it, with the causal link labeled as inference.

## [1.10.0] - 2026-10-12

### Added

- `references/headless-decisions.md` §8: read the profile data graph record a decision evaluates through the Data 360 Connect API, as a REST alternative to the Flow lookup.
  - The lookup, by-ID and metadata resources, the lookup key forms and `noCache` (documented).
  - What was field-verified: the call works with the caller's org session and no Data 360 tenant token, the response wraps the record in an entity-encoded `json_blob__c` string, and a no-match response is empty.
  - A decoder script that counts the rows on each path.
  - How to read the result (Field-observed): a fresh session exists only in the real-time copy, child rows stop at the documented default of 100 per DMO, and how to walk a decision's rules against the record.
  - Two new gaps: a link returned with nothing nested under it, and whether the decision engine reads the same record.
- §6 adds a step that reads both test profiles' records before the `TestMode` check.

### Changed

- `references/troubleshooting.md`: the Flow lookup now has a REST alternative, and "The point returns no content for some visitors" adds walking the record and the child-row cap.
- `references/data-360-foundations.md`: the data graph record check lists the Connect API lookup and metadata resources.
- `SKILL.md`, `README.md` and `CONTRIBUTING.md` list the data graph lookup under `headless-decisions.md`.

## [1.9.0] - 2026-10-08

### Added

- Exclusion targeting, "no child row where X":
  - `references/field-guide-data.md` §3: why a negative operator nested in a `WHERE` doesn't exclude, and the fix, a separate top-level `Count` · `Is Equal To` · `0` condition.
  - `references/headless-decisions.md` §4: the JSON form, written through `PUT` and displayed in the wizard (Field-verified), with a generic example. Count runs over every row reachable from the root. Evaluation for a profile with no matching rows stays unverified.
  - `references/decisioning.md` §6.3 lists the pattern.
- `references/headless-decisions.md` §7: check stored values with a `GROUP BY` before writing an `In` list.

### Changed

- `references/headless-decisions.md` §2 and gaps: a decision appended at the end of `decisions[]` gets the next priority (Field-verified). Reordering existing decisions through the API is still unverified. Number `Equals` is added to the operators seen.

## [1.8.1] - 2026-10-08

### Changed

- `references/headless-decisions.md` §2, §6 and the gaps list: how `PUT` treats `decisions[]` is now field-verified. Sending every existing decision plus a new one adds it. An existing decision sent back under the same `name` keeps its `id` and `createdDate`. A body that omits an existing decision is rejected as a whole (`You cannot update records for the PersonalizationPoint object.`). A decision without `targetingRules` reads back as `null`. Still open: matching by name or position, deleting through the API, and priority on write.

## [1.8.0] - 2026-10-08

### Added

- `references/headless-decisions.md`: a guide to reading, QA'ing and writing a personalization point's decisions through the Connect REST API, without the decision wizard.
  - Endpoints, the v67.0 requirement for `targetingRules`, raw output with `X-Chatter-Entity-Encoding: false`, and the `_HttpMethod` override.
  - The documented `PersonalizationPointInput` schema: decision, attribute-value and merge-field inputs, enums and constraints.
  - The rule tree written through `PUT` and rendered in the wizard (Field-verified), with a generic example.
  - Converting a `GET` response into a `PUT` body: `contextName` and read-only keys are rejected or not in the input schema (Field-verified), plus a small converter script.
  - A safe workflow (test point, backup, full decision list, `Draft` first, Test Mode check), the QA checklist, and open questions: replace vs merge, priority on write, decision IDs on update.

### Changed

- The decision JSON section added to `references/field-guide-data.md` §3.1 (since renumbered) in 1.7.0 moved to the new guide; `field-guide-data.md` §3, `decisioning.md` §6.3 and §6.4, and `SKILL.md` point to it. Its "headless authoring (UNVERIFIED)" note is replaced by the field-verified `PUT` results.

## [1.7.0] - 2026-10-08

### Added

- `references/field-guide-data.md` §3.1 (since renumbered): reading a personalization point's decisions as JSON through the Connect REST API (`GET`/`PUT`/`DELETE /personalization/personalization-points/{idOrName}`, `POST` to create), raw output with `X-Chatter-Entity-Encoding: false`, and a QA checklist for the decisions. The decision shape, the rule tree (`Group`, `Field`, `RelatedField`), the stored operator names seen and the `{{{<MERGE_FIELD_NAME>}}}` token form are labeled field-observed. Headless authoring with `PUT` is labeled unverified.
- Pointers from `references/decisioning.md` §6.3, §6.4 and the gaps list, and from `SKILL.md`.

## [1.6.1] - 2026-09-30

Repository review: the text added in 1.4.0 to 1.6.0 was fact-checked independently against the release 264 documentation, and the gaps it found are fixed.

### Fixed

- **Wrong claim from 1.5.1.** `references/field-guide-data.md` §1.4 and `references/field-guide-web.md` §1.3 said the Data 360 Web SDK connector mapping sends the `identity` event's `dateTime` to Individual Last Modified Date. Both documented mappings send it to Created Date only. Mapping it to Last Modified Date as well stays, now labeled as an addition to the documented mappings (Field-observed).
- `references/calculated-insights.md`, `SKILL.md`, `references/decisioning.md`, `references/sql-cookbook.md`:
  - Real-time insights: the 264 pages document `Sum` and `Count` only, while a 262 release note adds `Min` and `Max` (June 2026). The skill now states the conflict and says to check the builder.
  - Streaming insights can be added to a data graph (the skill said this was undocumented). Only how a decision evaluates them is undocumented.
  - A calculated insight is described as scheduled, which SP calls "near real time", instead of just "batch".
  - The "profile graph must be real-time" wording on one SP page is flagged as stale, as in `decisioning.md` §1.2.
  - Citations moved to the pages that state the fact: the limits page (4 nested insights, 30 manual runs per 24 hours, streaming sources), the relative-time page (365+ day windows), the create-graph page (refresh intervals) and the streaming-insight page (the `Processing` status).
  - Edit rules are split into measures and dimensions. Unlabeled reasoning is tagged `(inference)`.
- `references/field-guide-data.md`:
  - The `cdp_sys_*` device fields are documented on the connector mapping page, so they're no longer labeled field-observed.
  - The same-source Source Priority fallback is stated exactly, and Ignore Empty Values is described as documented only for `Most Frequent` and `Source Priority`.
- `references/field-guide-web.md` §1.3: the related Individual node behavior is labeled `(inference)`.
- `references/troubleshooting.md`: lookup-key formats for the `cdpGetDataGraphByLookup` Flow action are documented (an unbracketed example on the Flow page, bracketed forms for Apex and the Query API); only "both bracketed keys worked" is field-observed. Added the documented fallback from a real-time graph to the standard graph, and `noCache`, as a check when a lookup looks stale.
- `references/platform-and-setup.md`: the `PersonalizationSchema` object reference is now a source for the shared platform-event and sharing objects.

### Added

- `scripts/validate_skill.py` checks that every reference file is listed in the README, `CONTRIBUTING.md` and the "Incorrect or outdated fact" issue template, and that cross-references such as `decisioning.md §1.6` point at real numbered headings.

### Changed

- `SKILL.md` description names calculated and real-time insights.
- `README.md` adds insights to "Use it for", documents the `(inference)` label and states what was independently verified.
- `CONTRIBUTING.md` and the issue template list `references/calculated-insights.md`.

## [1.6.0] - 2026-09-30

### Added

- `references/calculated-insights.md`, a consolidated guide to calculated, streaming and real-time insights with data graphs in Salesforce Personalization:
  - which insight type to use, and why a calculated insight isn't for real-time decisions;
  - SQL authoring rules, data-space naming, schedule behavior, validation, and the narrow edit rules;
  - real-time insight authoring, approximate time windows, and the data subject rights lag;
  - adding an insight to a profile or item graph (root only, primary key as a dimension, 5 measures, array shape) and why freshness is two clocks;
  - use in targeting rules, merge fields (sort criteria) and rule-based recommenders, with the Top Sellers and Co-Bought patterns;
  - a decision table, limits, cost, a list of behaviors to test before promising them, and a troubleshooting checklist.
- `references/troubleshooting.md`: new symptom for a calculated insight that is missing, stale or empty in a rule or merge field.

### Changed

- `SKILL.md`: routing row and an "Insights" facts section; the measurement row now covers reporting insights only.
- `README.md`, `references/decisioning.md`, `references/measurement-and-attribution.md`: pointers to the new guide.

## [1.5.2] - 2026-09-29

### Changed

- `references/field-guide-web.md` §1.3 (consent categories as a profile attribute):
  - A text **Contains** condition on the root consent field is available and works in the decision wizard.
  - Put the consent field on the Unified Individual root and target that field. The related Individual node lists every browser's row, so a condition there matches if any browser ever granted the category.
  - Step 5 points to the `dateTime` → Last Modified Date mapping that `Last Updated` needs.
  - The pattern is verified end to end: a consent change on one browser reached the real-time root value and the decision within seconds.

## [1.5.1] - 2026-09-29

### Changed

- `references/field-guide-data.md` §1.4:
  - `Last Updated` picks the latest record by Last Modified Date, needs that field mapped from the stream, and breaks ties alphabetically.
  - Map the web `identity` event's `dateTime` to Individual Last Modified Date as well as Created Date. (Corrected in 1.6.1: this isn't what the Data 360 Web SDK connector mapping does; it maps `dateTime` to Created Date only.) Without it, the unified consent showed the alphabetically first value. With it, the real-time root followed the latest browser.
  - `Last Updated` compares records and has no Ignore Empty Values, so check that a nightly-refreshed CRM record without the field can't blank it, or use Source Priority with the web stream first.
- `references/troubleshooting.md`: read the real-time graph record with the **Data Cloud Get Data Graph By Lookup** Flow action (lookup key formats that worked), and compare Query Editor, the Data Graph view and the real-time lookup when they disagree.

## [1.5.0] - 2026-09-28

### Added

- Field-verified consent and sign-in freshness lessons:
  - `references/field-guide-web.md` §2.4: the profile upsert sent with the sign-in bind doesn't reach the unified profile, so re-send it once the device is linked; refresh decisions after a new sign-in or an in-place sign-out, with the cases to skip; label refresh page events through `onActionEvent` by returning a copy.
  - §1.2: refresh decisions once after a consent change, debounced against duplicate CMP events.
  - §1.3: gating display on the browser's live consent, upgraded from inference to verified (fails closed, no `personalization-view` while hidden).
  - `references/field-guide-data.md` §1.2: test members accumulate devices past the data graph's 100-record default, and the unified value is reconciled across all of them.
  - `references/troubleshooting.md`: a "consent change or sign-in isn't reflected in the decision" symptom.
  - A `SKILL.md` summary line.

### Changed

- Author named as Lior Omri in `LICENSE`, the README and `SKILL.md` metadata.
- `README.md`: an "Example prompts" section grouped by task, and a sample prompt in the TL;DR.

## [1.4.4] - 2026-09-24

### Added

- MIT `LICENSE`, `license: MIT` in the `SKILL.md` frontmatter, and a license line in the README.

## [1.4.3] - 2026-09-24

### Changed

- `README.md`: the skill is the open Agent Skills format, not a Cursor or Claude Code plugin. Install instructions cover the shared `~/.agents/skills/` path plus Cursor, Claude Code, GitHub Copilot, Codex, and Gemini CLI.

## [1.4.2] - 2026-09-24

### Fixed

- Fact and consistency corrections from the 2026-09-24 audit:
  - Data graph cap is 25 standard plus 25 real-time everywhere.
  - `dataCloud.timeTracking` is a documented `init` option.
  - Website connector wait time cites both the 15-minute / 1-hour ingest page and the 2–3 minute (300 ms real-time) limits row, and records that they disagree.
  - The copy-ready sitemap always calls `updateConsents()` first, keys the identity memo to `getAnonymousId()`, and sends `IDNameWeb` (superseded: the template now sends `IDName`, which the official schemas define).
  - Recommendation default (12) vs maximum (24), diagnostic `511` vs `512`, calculated-insight measure scope, and Personalization Log `std__*` field API names.
  - Dynamic Content and content schema used as the current names.

## [1.4.1] - 2026-09-24

### Changed

- `README.md`: a TL;DR section at the top covering what the skill is, why to trust it, what to use it for, a one-line install, updating and reporting issues.

## [1.4.0] - 2026-09-24

### Added

- Test-experience hygiene:
  - `references/wpm-experiences-campaigns.md`: the risk of leftover `Enabled` POC or test experiences, naming conventions, the pre-go-live sweep with `Show All Personalization Experiences`, returning test decisions to `Draft`, a data check through the Personalization Log, and an experience register.
  - Also a go-live checklist item in `references/implementation-playbook.md`, an "old, test or unexpected content appears" symptom in `references/troubleshooting.md`, and a summary under WPM in `SKILL.md`.

## [1.3.0] - 2026-09-24

### Added

- `references/data-360-foundations.md`: the documented Data 360 data layer SP depends on (data stream → DSO → DLO → DMO, categories, refresh modes, formula fields, mapping rules, naming, data spaces), the identity DMOs and web identity mappings, rulesets, match methods and advanced settings, real-time matching, unified and link outputs, consolidation rate, reconciliation rules and their effect on targeting, data graphs, a stage-by-stage QA checklist with `doc-derived (untested)` SQL, and generic field lessons. Routed from `SKILL.md` (new row and the identity resolution row), README, CONTRIBUTING and the incorrect-fact issue template.

### Changed

- Consistency fixes from the verification pass:
  - `Exact` matching ignores letter case unless `Case Sensitive` is on (`field-guide-web.md`), and the Help and Apex API docs disagree on that setting's scope (`field-guide-data.md`).
  - The real-time Unified Individual graph requirement is scoped to WPM, with the doc disagreement noted (`web-sdk-and-sitemap.md`).
  - Data graph limits are 25 standard plus 25 real-time (`implementation-playbook.md`).
  - Party is also mapped on the web email and phone contact points (`field-guide-data.md`).

## [1.2.1] - 2026-09-24

### Changed

- `SKILL.md` routing: an explicit identity resolution row. Questions about rulesets, match rules, party identification, unification timing, reruns and reconciliation now go straight to `field-guide-data.md` §1, the identity events in the Web SDK reference and the identity SQL checks.

## [1.2.0] - 2026-09-24

Field-knowledge release. It captures lessons verified in production implementations that the official docs don't state, written generically and labeled "Field-observed, undocumented" unless a doc confirms them.

### Added

- `references/field-guide-web.md`: field-verified web lessons that the docs don't state:
  - consent wiring: CMP adapter sources and precedence, cookie parsing, empty and unparseable answers, persistent listeners, ceiling sizing, handler order, replay guards, memos written only after transmission, consent categories as a profile attribute
  - identity capture in the browser: auth-signal probing, byte-for-byte identifiers, append-only data layers with positional logout suppression, login bursts, intent-armed logout, persisted binding, storage-key versioning, cross-tab staleness, memos keyed to the anonymous ID, re-sends after rotation
  - sitemap engineering: page types vs eligibility, segment-boundary and hostname matching, locale handling, guarded module initialization, `.catch` on `init()`, version banner, re-injection safety
  - SPA hardening, WPM anchors, and offline sitemap testing (scenario harness, stub fidelity, mutation self-test, versioned test assets)
- `references/field-guide-data.md`: field-verified data and operations lessons:
  - identity resolution design: party identifiers, the cross-object "Match to" pitfall, case sensitivity, limits, real-time prerequisites, full-rerun triggers and batching, pre-run checks, Is Anonymous, reconciliation
  - website connector schema and mapping traps: Sync Schema and Add Events, optional-only schema changes, refresh modes, automapping, Replace Mapping, event-group `eventType`, envelope fields, `deviceId` mappings
  - child-record targeting (`Count` > `0`), data graph edits, SQL diagnosis and a web-to-CRM acceptance query
  - credits, rollout and UAT practice, and privacy decisions that need sign-off
- Both guides registered in `SKILL.md` (routing row and a "Field-verified lessons" summary), `README.md`, `CONTRIBUTING.md` (with a rule that field lessons must be generic, labeled and reproducible) and the incorrect-fact issue template. Existing references gained one-line pointers or short fixes where the topics already live: Web SDK, sitemap templates, troubleshooting (including a new "content shows for some users only" symptom), implementation playbook, platform and setup, decisioning, WPM, measurement and SQL cookbook.
- WPM bookmarklet: Google Chrome steps in `references/wpm-experiences-campaigns.md`, a troubleshooting symptom for `?sf_personalization_wpm` doing nothing or erroring on launch, and the bookmarklet fallback under "Opening WPM" in `SKILL.md`.

### Changed

- Opt Out correction: `references/web-sdk-and-sitemap.md` §3 and `references/sitemap-templates.md` §3 no longer say that an explicit init-time `Opt Out` records an opt-out for undecided visitors. Consent Log rows are documented only for the first event after opt-in and on revocation, so whether that `Opt Out` writes a row is now marked undocumented.

## [1.1.0] - 2026-09-24

Generality and QA release. A blind QA ran 24 new-customer questions against v1.0.1 using only the skill, and independent graders checked every answer against the official docs. This release applies the fixes, and a regression QA of 10 questions confirmed no bias toward single-page apps, banners, industries or any past customer.

### Added

- `references/sitemap-templates.md`: a multi-page / server-rendered starter sitemap as the primary template (no polling, no `reinit()`), a CMP-agnostic consent adapter with vendor calls as placeholders, an optional SPA add-on for client-side routing only, and the documented catalog, cart, order and identity event formats with their landing DMOs. Registered in `SKILL.md`, `README.md`, `CONTRIBUTING.md` and the incorrect-fact issue template.

### Changed

- De-biased web guidance toward multi-page sites: `SKILL.md` site-type table (each site type gets its own guidance; SPA handling is an optional add-on), new facts (`reinit()` is for virtual navigation, with two narrow one-time exceptions, documented commerce events, first-event identity rule), a routing row for the templates and a checklist item for architecture, industry and item type.
- Web SDK and sitemap: the SPA-flavored annotated sitemap replaced by a link to the templates; tag placement and `cookieDomain` guidance; CMP adapter summary; commerce event summary; `Order Item` mapping note for Maximize Revenue; first-event identity consequence; an architecture → rendering-method table in §9.
- Troubleshooting: triage snippet no longer calls `reinit()`; new "multi-page site records duplicate page views or decisions" symptom; the first-view consent replay marked optional on multi-page sites.
- Decisioning: targeting-rule operator note, per-request context scope (UTM captured from the current URL only; MCP `UTM Parameter Mapping` has no SP counterpart), `anchorType` and context-variable operator support.
- Platform and setup: Card recommender limit attributed to the limits page, add-on naming variants; WPM permission-set conflict quoted from both pages and aligned with `wpm-experiences-campaigns.md`.

- `SKILL.md`: channel-neutral feedback model and engagement ↔ log join; license channel test; MCP migration facts; frequency capping described as a pattern; experiment rollout and rate-metric notes; connector-level engagement tracking; profile-extension wording without loyalty assumptions; frontmatter description trimmed under the 1,024-character limit.
- Measurement: every standard engagement DMO with a Personalization Log foreign key, a non-web attribution pattern, a corrected Pipeline Intelligence statement, dashboard notes and neutral recipe placeholders.
- Platform and setup: license channel test, the engagement DMO list, and Data 360 consent controls for server-side and batch decisions.
- Mobile and channels: mobile landing DMO, a server-side caller checklist, and the batch → Marketing Cloud Engagement activation, scheduling and ID mapping.
- Decisioning: Account/B2B design options, the calculated-insight inclusion rule, the targeting-operator caveat, a "recently viewed" recipe and a frequency-capping pattern (§8.1).
- WPM and experiments: overlay gaps, template-type note, primary-metric eligibility, participant counts and winner rollout.
- SQL cookbook: how to switch the engagement source, plus a Recommendations query (Q4b).
- SP vs MCP: the MCP catalog export is sandbox-only, and the MCP connector has no profile backfill.
- Experience Cloud: the "UNVERIFIED" path replaced with the documented options (Aura Web SDK via header markup and Relaxed CSP, the enhanced LWR native Data Cloud integration with `set-consent`, Agentforce Orchestrator referencing SP points), discovery questions, an architecture row, a `SKILL.md` site-type row and narrower gap wording (WPM and SP rendering on Experience Cloud stay undocumented).
- Server-side decisions: no-profile requests with `ContextOnly`, `unifiedIndividualId` for experiment partitioning and `correlationId` in the Web SDK Decisioning API section, the server-side caller checklist and the `SKILL.md` headless row.
- Server-side engagement: Data 360 Ingestion API streaming for view, click and outcome events in the server-side caller checklist, the measurement non-web pattern and the playbook.
- Consent: `getConsents()` entries read through `consent.purpose` / `consent.status`, and a caveat that a `consents` Promise resolving `[]` isn't a documented shape (Web SDK reference and sitemap template).
- Placeholders: banner-specific names replaced with `<TARGET_SELECTOR>`, `<POINT_API_NAME>`, `<TEMPLATE_API_NAME>` and `<SIGNAL_METRIC_NAME>` across references, troubleshooting and `CONTRIBUTING.md`.

## [1.0.1] - 2026-09-24

### Changed

- `SKILL.md` implementation defaults:
  - Real-time identity matching behavior: `Exact`, with `Exact Normalized` for phone and email; case sensitivity is opt-in.
  - The shared-device risk when a browser stays bound to a member after sign-out.
  - Consent compliance ownership, and the risk of mapping `Opt In` to an always-active category.

## [1.0.0] - 2026-09-24

### Added

- `SKILL.md` with the rules that keep answers on Salesforce Personalization rather than MCP, the answer workflow, routing, and the facts agents most often get wrong.
- Reference files, each researched from official documentation and then independently re-verified claim by claim:
  - platform and setup
  - Web SDK and sitemap
  - decisioning
  - WPM, experiences and campaigns
  - measurement and attribution
  - mobile and channels
  - SP vs MCP
  - troubleshooting
  - SQL cookbook
- `scripts/validate_skill.py` and a CI workflow that check structure, links, citations and publication safety.
- Issue templates, a pull request template and code owners.

[Unreleased]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.12.0...HEAD
[1.12.0]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.11.1...v1.12.0
[1.11.1]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.11.0...v1.11.1
[1.11.0]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.10.5...v1.11.0
[1.10.5]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.10.4...v1.10.5
[1.10.4]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.10.3...v1.10.4
[1.10.3]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.10.2...v1.10.3
[1.10.2]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.10.1...v1.10.2
[1.10.1]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.10.0...v1.10.1
[1.10.0]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.9.0...v1.10.0
[1.9.0]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.8.1...v1.9.0
[1.8.1]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.8.0...v1.8.1
[1.8.0]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.7.0...v1.8.0
[1.7.0]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.6.1...v1.7.0
[1.6.1]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.6.0...v1.6.1
[1.6.0]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.5.2...v1.6.0
[1.5.2]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.5.1...v1.5.2
[1.5.1]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.5.0...v1.5.1
[1.5.0]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.4.4...v1.5.0
[1.4.4]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.4.3...v1.4.4
[1.4.3]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.4.2...v1.4.3
[1.4.2]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.4.1...v1.4.2
[1.4.1]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.4.0...v1.4.1
[1.4.0]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.3.0...v1.4.0
[1.3.0]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.2.1...v1.3.0
[1.2.1]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.2.0...v1.2.1
[1.2.0]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.0.1...v1.1.0
[1.0.1]: https://github.com/Lior-SF/SP-Data360-Mastery/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/Lior-SF/SP-Data360-Mastery/releases/tag/v1.0.0
