# Data 360 SQL Cookbook for Personalization

## Scope
- SQL for Salesforce Personalization (SP) reporting and debugging on Data 360: views and clicks per point, decision breakdowns, daily trends, unified-individual counts, calculated insights (CIs), SP's own attribution sample, decision latency, orphan engagement events, and identity checks.
- Run ad-hoc SQL in Query Editor, which queries DLOs, DMOs, calculated insight objects (CIOs), and data graphs; you need data space access to each object, and creating queries needs the `Data Cloud Activation Specialist` permission set (label confirmed in the Query Editor help; you also select or create a workspace first) [src](https://help.salesforce.com/s/articleView?id=data.c360_a_query_editor.htm&release=264.0.0&type=5) [src](https://help.salesforce.com/s/articleView?id=data.c360_a_query_editor_create_queries.htm&release=264.0.0&type=5). Tableau and DBeaver are the other integrated apps [src](https://developer.salesforce.com/docs/data/data-cloud-query-guide/guide/int-apps-data-cloud.html). Save recurring metrics as CIs, which need `Data Cloud Architect` [src](https://help.salesforce.com/s/articleView?id=data.c360_a_get_started_with_calculated_insights.htm&release=264.0.0&type=5).
- Status tags: `field-verified (Query Editor)` ran successfully in a live SP org; `doc-derived (untested)` uses only documented object, field, and function names but hasn't been run; `doc sample (verbatim)` is copied from SP Help.
- Every query assumes the default data space (`ssot__` names) and the Website Engagement destination used by Dynamic Content (formerly Manual Content), except Q4b (Product Browse Engagement); see "Joins and values" to switch channels. Placeholders including `__dlm`: `<ENGAGEMENT_DMO>`, `<PERSONALIZATION_LOG_DMO>`, `<PRODUCT_BROWSE_ENGAGEMENT_DMO>`. Placeholders omitting suffixes: `<LINK_DMO>` (used as `<LINK_DMO>__dlm` in Q5/Q10c), `<CI_API_NAME>` (used as `<CI_API_NAME>__cio` in Q6). Other placeholders: `<POINT_ID>`, `<PAGE_TYPE>`, `<VIEW_ACTION>`, `<CLICK_ACTION>`, `<START_DATE>`, `<END_DATE>`, `<ACTION_FIELD>`, `<PERSONALIZATION_CONTENT_ID_FIELD>`, `<DATETIME_FIELD>`.

## Rules

### Query Editor SQL vs calculated insight SQL
New calculated insights authored with **`Use SQL Insights Builder`** (Nov 2026) use **Data 360 SQL** [src](https://help.salesforce.com/s/articleView?id=release-notes.rn_cdp_2026_winter_calculated_insights_data_360_sql_authoring.htm&release=264.0.0&type=5) [src](https://help.salesforce.com/s/articleView?id=data.c360_a_calculated_insights_general_sql_rules.htm&release=264.0.0&type=5); existing Legacy SQL CIs remain in the legacy builder until migrated [src](https://help.salesforce.com/s/articleView?id=data.c360_a_ci_legacy_sql_migration.htm&release=264.0.0&type=5).

| Topic | Query Editor, Query API, JDBC | Calculated insight SQL (Data 360 SQL / `SQL Insights Builder`) |
| --- | --- | --- |
| Dialect | Data 360 SQL, shared with the Query API and Tableau Hyper API [src](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/dc-sql-reference/data-cloud-sql-context.html) | Data 360 SQL (`SELECT dims, agg(measures) FROM dmo [JOIN] [WHERE] GROUP BY dims`), minus unsupported functions such as AI/JSON/`ARRAY_AGG`/`LISTAGG`/`unnest` [src](https://help.salesforce.com/s/articleView?id=data.c360_a_calculated_insights_general_sql_rules.htm&release=264.0.0&type=5) [src](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/dc-sql-reference/support-matrix.html) |
| `COUNT(*)` & `COALESCE` | Works (Q1) | Supported in Data 360 SQL CIs [src](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/dc-sql-reference/support-matrix.html) (`COUNT(*)` and `COALESCE` were unsupported/replaced by `IFNULL` in Legacy SQL [src](https://help.salesforce.com/s/articleView?id=data.c360_a_ci_legacy_sql_migration.htm&release=264.0.0&type=5)) |
| Unique counts | `COUNT(DISTINCT x)` (Q1) or `approx_count_distinct(x [, error])` [src](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/dc-sql-reference/approx-count-distinct.html); multi-column `COUNT(DISTINCT a, b)` isn't supported in Query API V3 [src](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/data-cloud-query-api-reference/query-api-migration.html) | `COUNT(DISTINCT x)` (exact) and `APPROX_COUNT_DISTINCT` (non-aggregatable) supported in Data 360 SQL [src](https://help.salesforce.com/s/articleView?id=data.c360_a_ci_legacy_sql_migration.htm&release=264.0.0&type=5) |
| `ORDER BY`, `LIMIT` | Allowed; `LIMIT` and `OFFSET` are supported [src](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/dc-sql-reference/select.html) | No top-level `ORDER BY` for CI output definitions (check the [Support Matrix](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/dc-sql-reference/support-matrix.html)) |
| Dates | `date_trunc('day', ts)`, `CURRENT_DATE`, `DATE_ADD('day', -n, ts)`, `ts - INTERVAL '7 days'` [src](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/dc-sql-reference/datetime-func.html) | `DATE_TRUNC('day', ts)`, 3-arg `DATE_ADD('day', -n, ts)`, `CURRENT_DATE`, `NOW()`; Legacy `DATE_SUB`, `IFNULL`, `CDPDAY`, and 2-arg `DATE_ADD(ts, 0)` are deprecated [src](https://help.salesforce.com/s/articleView?id=data.c360_a_ci_legacy_sql_migration.htm&release=264.0.0&type=5) |
| Filters & CTEs | Standard SQL: `IN`, `OR`, `WITH` CTEs | `OR`, `IN`, `COALESCE`, and `WITH` CTEs are supported in Data 360 SQL CIs [src](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/dc-sql-reference/support-matrix.html) (Legacy SQL lacked `IN`/`OR`) |
| Subqueries | Standard SQL | Nested subqueries and CTEs allowed in `WHERE` or `JOIN` [src](https://developer.salesforce.com/s/articleView?id=data.c360_a_calculated_insights_general_sql_rules.htm&release=264.0.0&type=5) |
| Aliases | Any | Follow the documented `__c` suffix convention on CI measure/dimension aliases (no explicit rule stated, but every documented CI uses it) |

- Check the [Data 360 SQL Function and Operator Support Matrix](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/dc-sql-reference/support-matrix.html) (`Data 360 Apps` column) before pasting Query Editor SQL into a CI, and migrate Legacy SQL expressions (`DATE_SUB`, `IFNULL`, 2-arg `DATE_ADD`) when moving old CIs to Data 360 SQL [src](https://help.salesforce.com/s/articleView?id=data.c360_a_ci_legacy_sql_migration.htm&release=264.0.0&type=5).

### Calculated insight rules that cause most failures
- Every CI needs at least one measure, and every non-aggregated `SELECT` field is a dimension that must appear in `GROUP BY`; **Currency data types aren't supported** in Data 360 SQL calculated insights [src](https://help.salesforce.com/s/articleView?id=data.c360_a_calculated_insights_general_sql_rules.htm&release=264.0.0&type=5).
- No aggregate inside an aggregate; `WHERE` can't contain aggregates or aliases; `GROUP BY` may reference dimension aliases (not inside expressions) but never measure aliases [src](https://help.salesforce.com/s/articleView?id=data.c360_a_calculated_insights_general_sql_rules.htm&release=264.0.0&type=5).
- Rollups: aggregatable measures (`SUM`, `COUNT`, `AVG`, `MIN`, `MAX`) can be queried on any subset of dimensions. Non-aggregatable ones (`APPROX_COUNT_DISTINCT`, `CASE` wrapping an aggregate, `RANK`, `NTILE`) need all dimensions whenever they're queried [src](https://help.salesforce.com/s/articleView?id=data.c360_a_calculated_insights_general_sql_rules.htm&release=264.0.0&type=5); reports show them only after you add every dimension [src](https://help.salesforce.com/s/articleView?id=analytics.rd_dc_reports_calculated_insights_limits.htm&release=264.0.0&type=5).
- An aggregatable insight accepts only aggregatable measures [src](https://help.salesforce.com/s/articleView?id=data.c360_a_edit_a_calculated_insight_in_customer_data_platform.htm&release=264.0.0&type=5), so keep counts and uniques in separate CIs (Q6a, Q6b). `SUM(CASE WHEN … THEN 1 ELSE 0 END)` is a `CASE` inside `SUM`, not an aggregate inside `CASE`, so whether it stays aggregatable is UNVERIFIED; Q6a uses `COUNT` only, and CASE-based CIs ([measurement-and-attribution.md](measurement-and-attribution.md) §8.6) should be reported with all dimensions until checked.
- DMO names are case-sensitive; copy them from the Object API Name column on the Data Model tab [src](https://help.salesforce.com/s/articleView?id=data.c360_a_get_started_with_calculated_insights.htm&release=264.0.0&type=5).
- Limits: 10 dimensions, 50 measures, 300 CIs per tenant, 4 nested CIs, a 2-hour runtime, and 30 manual runs per 24 hours per calculated insight [src](https://help.salesforce.com/s/articleView?id=data.c360_a_limits_and_guidelines.htm&release=264.0.0&type=5); SQL up to 131,021 characters [src](https://help.salesforce.com/s/articleView?id=data.c360_a_get_started_with_calculated_insights.htm&release=264.0.0&type=5).
- Schedules: every 1, 6, 12, or 24 hours, or `Not Scheduled`. A run still in progress makes the next one skip, 15-minute start times round to the next 30 minutes, and the user's time zone applies [src](https://help.salesforce.com/s/articleView?id=data.c360_a_schedule_a_calculated_insight_in_data_cloud.htm&release=264.0.0&type=5). A CI doesn't run when source data, mappings, and configuration are unchanged [src](https://help.salesforce.com/s/articleView?id=data.c360_a_limits_and_guidelines.htm&release=264.0.0&type=5).
- After creation you can't change a measure's API name, data type, or rollup behavior, remove measures or dimensions, or add a dimension unless it's a key qualifier dimension [src](https://help.salesforce.com/s/articleView?id=data.c360_a_edit_a_calculated_insight_in_customer_data_platform.htm&release=264.0.0&type=5). Get the design right before you activate.
- Streaming insights support only `SUM` and `COUNT`; real-time insights have an internal 264.0.0 doc conflict: `Working with Nodes in Visual Insight Builder` documents `Count`, `Sum`, `Maximum`, `Minimum` plus Case/Filter/Transform ops [src](https://help.salesforce.com/s/articleView?id=data.c360_a_working_with_nodes_in_builder.htm&release=264.0.0&type=5) (matching the June 2026 262 release note [src](https://help.salesforce.com/s/articleView?id=release-notes.rn_cdp_2026_summer_realtime_insights_advanced_functions.htm&release=262.0.0&type=5)), while `Create a Real-Time Insight Using Builder` and the 264 SQL functions page still state `SUM` and `COUNT` only [src](https://help.salesforce.com/s/articleView?id=data.c360_a_create_real_time_insight.htm&release=264.0.0&type=5) [src](https://help.salesforce.com/s/articleView?id=data.c360_a_calculated_insights_aggregates.htm&release=264.0.0&type=5) (see [calculated-insights.md](calculated-insights.md) §1; confirm in the builder).
- Segments: the Segment On DMO must be Profile type, the CI must join the segmented table and include its primary key as a dimension, and a non-aggregatable measure is hidden in the segment builder if the CI has a date dimension [src](https://help.salesforce.com/s/articleView?id=data.c360_a_calculated_insights_in_segments.htm&release=264.0.0&type=5). Validate a CI in Data Explorer before using it in a segment [src](https://help.salesforce.com/s/articleView?id=data.c360_a_validate_an_insight_in_data_cloud.htm&release=264.0.0&type=5).

### Names: data spaces and documented DMO naming
- Default data space: prefix DMO names and fields with `ssot__`; other data spaces: `{prefix}__`. The same page's non-default sample writes `{prefix}_PersonalizationLog__dlm.RequestDateTime__c` (one underscore, unprefixed field), so confirm real names in Data Explorer [src](https://help.salesforce.com/s/articleView?id=mktg.persnl_setup_insights_dmo_name_field_reqs.htm&release=264.0.0&type=5).
- Current `ssot__` DMOs (used by SP's own CI definitions and the live 264 Data 360 DMO Mapping Guide): `ssot__PersonalizationLog__dlm`, `ssot__PersonalizationPoint__dlm`, `ssot__PersonalizationDecision__dlm`, `ssot__Personalizer__dlm`, `ssot__WebsiteEngagement__dlm`, `ssot__PartyIdentification__dlm` (plus `PersnlRcmdItemLog_std__dlm` for recommender item logs) [src](https://help.salesforce.com/s/articleView?id=mktg.persnl_references_daily_personalization_requests_ci_ref.htm&release=264.0.0&type=5) [src](https://developer.salesforce.com/docs/data/data-cloud-dmo-mapping/guide/c360dm-si-personalizationlogdmo-dmo.html). Every query below is written against `ssot__`.
- Unprefixed dev-guide form: the SP developer guide shows the log without a namespace (`PersonalizationLog__dlm`) and with other field names (`RequestStartDateTime__c`, `ResponseTimeMillis__c`) [src](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/personalization-log-dmo.html). Earlier releases also documented `std__…Dmo__dlm` standard-DMO aliases; check the Data Model tab before porting. Casing still drifts between pages: `ssot__ContentObjectAPIName__c` (SP CI) vs `ContentObjectApiname` (DMO Mapping Guide), and `ssot__IdentificationNumber__c` (identity resolution troubleshooting) vs `ssot__Identificationnumber__c` (Party Identification DMO) [src](https://help.salesforce.com/s/articleView?id=mktg.persnl_references_daily_personalization_uniques_ci_ref.htm&release=264.0.0&type=5) [src](https://help.salesforce.com/s/articleView?id=data.c360_a_resolution_troubleshooting_ir_errors.htm&release=264.0.0&type=5) [src](https://developer.salesforce.com/docs/data/data-cloud-dmo-mapping/guide/c360dm-party-identification-dmo.html).
- If an unquoted identifier doesn't bind, double-quote it (`"ssot__Id__c"`): the Semantic Layer docs say Data 360 identifiers are case-sensitive and unquoted ones are case-folded [src](https://developer.salesforce.com/docs/data/semantic-layer/guide/query-api-in-depth-logical-views.html). (UNVERIFIED for Query Editor, where Q1 and Q2 ran unquoted.)

### Joins and values used below
- Website Engagement → Personalization Log is a documented many-to-one relationship, and the log's `Id` must store the Personalization Content Id [src](https://developer.salesforce.com/docs/data/data-cloud-dmo-mapping/guide/c360dm-website-engagement-dmo.html) [src](https://developer.salesforce.com/docs/data/data-cloud-dmo-mapping/guide/c360dm-si-personalizationlogdmo-dmo.html). Join on `w.ssot__PersonalizationContentId__c = p.ssot__Id__c` (field-verified for Website Engagement; the SP developer guide's log field list also shows a `PersonalizationContentId__c` column, so for other engagement DMOs confirm which log column holds the content ID (UNVERIFIED)). Website Engagement has no point field of its own.
- Log → point, decision, personalizer: `ssot__PersonalizationPointId__c`, `ssot__PersonalizationDecisionId__c`, `ssot__PersonalizerId__c` equal each object's `ssot__Id__c`; display names are in `ssot__Name__c` [src](https://help.salesforce.com/s/articleView?id=mktg.persnl_references_daily_personalization_requests_ci_ref.htm&release=264.0.0&type=5).
- `ssot__EngagementChannelActionId__c` holds `personalization-view` / `personalization-click` for the Website Engagement destination (Field-verified). Recommendation experiences using Product Engagement land in Product Browse Engagement as `catalog-object-view-start` / `catalog-object-click`, and custom destinations can rename interactions [src](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/track-personalization-engagement.html).
- On web events, `ssot__IndividualId__c` is the source Individual keyed by the device ID, not a person (the web mapping sends `deviceId` → Individual ID [src](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/integrate-salesforce-interactions-sdk.html)); use Q5 for people.
- Other channels: substitute `<ENGAGEMENT_DMO>` (for example `ssot__ProductBrowseEngagement__dlm`, or the `{prefix}__` / unprefixed form your org exposes; earlier releases documented `std__…Dmo__dlm`) and `<VIEW_ACTION>` / `<CLICK_ACTION>` (for example `catalog-object-view-start` / `catalog-object-click`), keeping the join `<ENGAGEMENT_DMO>.…PersonalizationContentId__c = <PERSONALIZATION_LOG_DMO>.…Id__c`. The FK is documented on the DMOs listed in measurement-and-attribution.md §1.6, for example Product Browse Engagement [src](https://developer.salesforce.com/docs/data/data-cloud-dmo-mapping/guide/c360dm-si-productbrowseengagementdmo-dmo.html). Field-verified results come from one org; re-verify names in the target org's Data Model tab.
- Take point IDs from the log (Q2). Setup-UI URL IDs (prefix `0Wl`, Field-observed, undocumented) don't match log IDs (prefix `9pp`; the documented web response example shows a `9pp`-prefixed `personalizationPointId` [src](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/request-personalization-through-sitemap.html)).

## Queries

### Q1. Views vs clicks for one point — `field-verified (Query Editor)`
Purpose: events and unique source individuals per action for one personalization point.
```sql
SELECT w.ssot__EngagementChannelActionId__c AS action,
       COUNT(*) AS events,
       COUNT(DISTINCT w.ssot__IndividualId__c) AS unique_individuals
FROM ssot__WebsiteEngagement__dlm w
JOIN ssot__PersonalizationLog__dlm p
  ON w.ssot__PersonalizationContentId__c = p.ssot__Id__c
WHERE w.ssot__EngagementChannelActionId__c IN ('personalization-view', 'personalization-click')
  AND p.ssot__PersonalizationPointId__c = '<POINT_ID>'
GROUP BY w.ssot__EngagementChannelActionId__c
```
- Unique individuals are per action row; don't add them across rows. Q6 is the CI version.

### Q2. Point IDs present in the log for a page type — `field-verified (Query Editor)`
Purpose: find the real point IDs to use in Q1, engagement signal filters, and attribution.
```sql
SELECT p.ssot__PersonalizationPointId__c AS point_id,
       COUNT(*) AS events
FROM ssot__WebsiteEngagement__dlm w
JOIN ssot__PersonalizationLog__dlm p
  ON w.ssot__PersonalizationContentId__c = p.ssot__Id__c
WHERE w.ssot__WebpageType__c = '<PAGE_TYPE>'
GROUP BY p.ssot__PersonalizationPointId__c
```
- `ssot__WebpageType__c` is documented [src](https://developer.salesforce.com/docs/data/data-cloud-dmo-mapping/guide/c360dm-website-engagement-dmo.html); that it holds the sitemap page type name is Field-observed, undocumented.
- Variant with point names and a page type inventory, `doc-derived (untested)`; a renamed page type shows up here as two names:
```sql
SELECT w.ssot__WebpageType__c AS page_type,
       p.ssot__PersonalizationPointId__c AS point_id,
       pp.ssot__Name__c AS point_name,
       COUNT(*) AS events
FROM ssot__WebsiteEngagement__dlm w
JOIN ssot__PersonalizationLog__dlm p
  ON w.ssot__PersonalizationContentId__c = p.ssot__Id__c
LEFT JOIN ssot__PersonalizationPoint__dlm pp
  ON p.ssot__PersonalizationPointId__c = pp.ssot__Id__c
GROUP BY 1, 2, 3
ORDER BY events DESC
```

### Q3. Breakdown by decision — `doc-derived (untested)`
Purpose: which decision each viewer received, and how each performed. `ssot__PersonalizationDecisionId__c` on the log and `ssot__PersonalizationDecision__dlm.ssot__Name__c` come from SP's Daily Personalization Requests CI [src](https://help.salesforce.com/s/articleView?id=mktg.persnl_references_daily_personalization_requests_ci_ref.htm&release=264.0.0&type=5).
```sql
SELECT p.ssot__PersonalizationDecisionId__c AS decision_id,
       d.ssot__Name__c AS decision_name,
       SUM(CASE WHEN w.ssot__EngagementChannelActionId__c = 'personalization-view' THEN 1 ELSE 0 END) AS views,
       SUM(CASE WHEN w.ssot__EngagementChannelActionId__c = 'personalization-click' THEN 1 ELSE 0 END) AS clicks,
       COUNT(DISTINCT w.ssot__IndividualId__c) AS unique_individuals
FROM ssot__WebsiteEngagement__dlm w
JOIN ssot__PersonalizationLog__dlm p
  ON w.ssot__PersonalizationContentId__c = p.ssot__Id__c
LEFT JOIN ssot__PersonalizationDecision__dlm d
  ON p.ssot__PersonalizationDecisionId__c = d.ssot__Id__c
WHERE p.ssot__PersonalizationPointId__c = '<POINT_ID>'
  AND w.ssot__EngagementChannelActionId__c IN ('personalization-view', 'personalization-click')
GROUP BY p.ssot__PersonalizationDecisionId__c, d.ssot__Name__c
ORDER BY views DESC
```
- A visitor whose profile changes can receive different decisions over time, so per-decision uniques don't sum to Q1's total.

### Q4. Daily trend of views, clicks, and CTR — `doc-derived (untested)`
Purpose: spot drops after a release, a sitemap change, or a consent change.
```sql
SELECT date_trunc('day', w.ssot__EngagementDateTm__c) AS event_day,
       SUM(CASE WHEN w.ssot__EngagementChannelActionId__c = 'personalization-view' THEN 1 ELSE 0 END) AS views,
       SUM(CASE WHEN w.ssot__EngagementChannelActionId__c = 'personalization-click' THEN 1 ELSE 0 END) AS clicks,
       100.0 * SUM(CASE WHEN w.ssot__EngagementChannelActionId__c = 'personalization-click' THEN 1 ELSE 0 END)
             / NULLIF(SUM(CASE WHEN w.ssot__EngagementChannelActionId__c = 'personalization-view' THEN 1 ELSE 0 END), 0) AS ctr_pct
FROM ssot__WebsiteEngagement__dlm w
JOIN ssot__PersonalizationLog__dlm p
  ON w.ssot__PersonalizationContentId__c = p.ssot__Id__c
WHERE p.ssot__PersonalizationPointId__c = '<POINT_ID>'
  AND w.ssot__EngagementChannelActionId__c IN ('personalization-view', 'personalization-click')
  AND w.ssot__EngagementDateTm__c >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY 1
ORDER BY 1
```
- `date_trunc` on a `timestamp with time zone` truncates in the current time zone by default [src](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/dc-sql-reference/datetime-func.html), and the event `dateTime` comes from the visitor's clock, which can be skewed [src](https://developer.salesforce.com/docs/data/salesforce-interactions-sdk/guide/c360a-api-event-structure.html).
- This is event CTR. Attribution funnels use individual-based entrance counts and conversions per later stage (individual vs event counting UNVERIFIED), so their rates differ from event CTR [src](https://help.salesforce.com/s/articleView?id=mktg.persnl_analytics_pers_attrib_intelligence_using.htm&release=264.0.0&type=5).

### Q4b. Views and clicks per point and decision for Recommendations points — `doc-derived (untested)`
Purpose: the Product Engagement destination (`eventType` `catalog`, `catalog-object-view-start` / `catalog-object-click`, recommended DMO Product Browse Engagement; payload carries `personalizationId` and `personalizationContentId`) [src](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/track-personalization-engagement.html). Field names vary by mapping; confirm them in the Data Model tab.
```sql
SELECT pl.ssot__PersonalizationPointId__c AS point_id,
       pl.ssot__PersonalizationDecisionId__c AS decision_id,
       SUM(CASE WHEN pbe.<ACTION_FIELD> = 'catalog-object-view-start' THEN 1 ELSE 0 END) AS views,
       SUM(CASE WHEN pbe.<ACTION_FIELD> = 'catalog-object-click' THEN 1 ELSE 0 END) AS clicks
FROM <PRODUCT_BROWSE_ENGAGEMENT_DMO> pbe
JOIN ssot__PersonalizationLog__dlm pl ON pbe.<PERSONALIZATION_CONTENT_ID_FIELD> = pl.ssot__Id__c
WHERE pbe.<DATETIME_FIELD> >= CAST('<START_DATE>' AS DATE)
  AND pbe.<ACTION_FIELD> IN ('catalog-object-view-start', 'catalog-object-click')
GROUP BY 1, 2
```
- To combine with a Website Engagement query through `UNION ALL` (mixed Dynamic Content + Recommendations report), select the same columns in the same order in both, for example `point_id, decision_id, views, clicks` (Q3 as written has a different select list).

### Q5. Unified individuals for an identity resolution ruleset — `doc-derived (untested)`
Purpose: count people instead of devices.
```sql
SELECT w.ssot__EngagementChannelActionId__c AS action,
       COUNT(DISTINCT w.ssot__IndividualId__c) AS source_individuals,
       COUNT(DISTINCT l.UnifiedRecordId__c) AS unified_individuals,
       COUNT(DISTINCT COALESCE(l.UnifiedRecordId__c, w.ssot__IndividualId__c)) AS people_estimate
FROM ssot__WebsiteEngagement__dlm w
JOIN ssot__PersonalizationLog__dlm p
  ON w.ssot__PersonalizationContentId__c = p.ssot__Id__c
LEFT JOIN <LINK_DMO>__dlm l
  ON w.ssot__IndividualId__c = l.SourceRecordId__c
WHERE p.ssot__PersonalizationPointId__c = '<POINT_ID>'
  AND w.ssot__EngagementChannelActionId__c IN ('personalization-view', 'personalization-click')
GROUP BY w.ssot__EngagementChannelActionId__c
```
- `<LINK_DMO>__dlm` is the full link object name. A ruleset without a ruleset ID produces `IndividualIdentityLink__dlm` (so `<LINK_DMO>` = `IndividualIdentityLink`). With a ruleset ID the name changes shape, for example `UnifiedLinkIndividualTest__dlm` and `UnifiedssotIndividualTest__dlm` for ruleset `Test`; the doc examples are inconsistent, so copy the real name from the Data Model tab. Link fields are `SourceRecordId__c` (Individual Id) and `UnifiedRecordId__c` (Unified Individual Id) [src](https://help.salesforce.com/s/articleView?id=data.c360_a_identity_resolution_data_modeling_unified_and_link_objects.htm&release=264.0.0&type=5).
- The ruleset ID is optional, up to four characters, and can't be changed; the creation wizard tells you to note the DMO names it generates [src](https://help.salesforce.com/s/articleView?id=data.c360_a_identity_resolution_ruleset_create.htm&release=264.0.0&type=5). Otherwise open the Identity Resolutions tab for the ruleset ID, or search "Unified Link Individual" on the Data Model tab.
- The documented identity-link join pattern (no ruleset ID) is Source → `IndividualIdentityLink__dlm.SourceRecordId__c`, then `UnifiedRecordId__c` → `UnifiedIndividual__dlm.ssot__Id__c` [src](https://help.salesforce.com/s/articleView?id=data.c360_a_identity_resolution_data_modeling_unified_and_link_objects.htm&release=264.0.0&type=5).
- `people_estimate` counts unlinked devices as one person each (inference); individuals appear in the link DMO only after the ruleset processes them (inference).

### Q6. Calculated insight versions of Q1 — `doc-derived (untested)`
Purpose: schedule Q1 as reusable metrics for reports and dashboards. Q6a holds aggregatable counts; Q6b holds non-aggregatable uniques.
```sql
/* Q6a: events per point, action, and day (aggregatable, Data 360 SQL Insights Builder) */
SELECT
  ssot__PersonalizationLog__dlm.ssot__PersonalizationPointId__c AS point_id__c,
  ssot__WebsiteEngagement__dlm.ssot__EngagementChannelActionId__c AS engagement_action__c,
  DATE_TRUNC('day', ssot__WebsiteEngagement__dlm.ssot__EngagementDateTm__c) AS engagement_date__c,
  COUNT(ssot__WebsiteEngagement__dlm.ssot__Id__c) AS events__c
FROM ssot__WebsiteEngagement__dlm
JOIN ssot__PersonalizationLog__dlm
  ON ssot__WebsiteEngagement__dlm.ssot__PersonalizationContentId__c = ssot__PersonalizationLog__dlm.ssot__Id__c
WHERE ssot__WebsiteEngagement__dlm.ssot__EngagementChannelActionId__c IN ('personalization-view', 'personalization-click')
GROUP BY point_id__c, engagement_action__c, engagement_date__c
```
```sql
/* Q6b: unique individuals per point, action, and day (non-aggregatable, Data 360 SQL Insights Builder) */
SELECT
  ssot__PersonalizationLog__dlm.ssot__PersonalizationPointId__c AS point_id__c,
  ssot__WebsiteEngagement__dlm.ssot__EngagementChannelActionId__c AS engagement_action__c,
  DATE_TRUNC('day', ssot__WebsiteEngagement__dlm.ssot__EngagementDateTm__c) AS engagement_date__c,
  APPROX_COUNT_DISTINCT(ssot__WebsiteEngagement__dlm.ssot__IndividualId__c) AS unique_individuals__c
FROM ssot__WebsiteEngagement__dlm
JOIN ssot__PersonalizationLog__dlm
  ON ssot__WebsiteEngagement__dlm.ssot__PersonalizationContentId__c = ssot__PersonalizationLog__dlm.ssot__Id__c
WHERE ssot__WebsiteEngagement__dlm.ssot__EngagementChannelActionId__c IN ('personalization-view', 'personalization-click')
GROUP BY point_id__c, engagement_action__c, engagement_date__c
```
- Uses `DATE_TRUNC('day', ...)` and `IN (...)` for **Data 360 SQL Insights Builder** (`COUNT(*)` and exact `COUNT(DISTINCT ...)` also work there) [src](https://help.salesforce.com/s/articleView?id=data.c360_a_ci_legacy_sql_migration.htm&release=264.0.0&type=5) [src](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/dc-sql-reference/support-matrix.html). On Legacy SQL CIs, replace `IN (...)` with `LIKE 'personalization-%'` and `DATE_TRUNC('day', ts)` with 2-arg `DATE_ADD(ts, 0)` (note that Salesforce's own verbatim reference CIs still publish Legacy 2-arg `DATE_ADD(..., 0)` [src](https://help.salesforce.com/s/articleView?id=mktg.persnl_references_daily_personalization_uniques_ci_ref.htm&release=264.0.0&type=5)).
- Counting the Website Engagement primary key `ssot__Id__c` keeps Q6a portable across both SQL builders [src](https://developer.salesforce.com/docs/data/data-cloud-dmo-mapping/guide/c360dm-website-engagement-dmo.html); `APPROX_COUNT_DISTINCT` uses HyperLogLog++ [src](https://help.salesforce.com/s/articleView?id=data.c360_a_calculated_insights_aggregates.htm&release=264.0.0&type=5). Documented web action tokens are `personalization-view` and `personalization-click` [src](https://help.salesforce.com/s/articleView?id=mktg.persnl_experience_web_engagement_tracking.htm&release=264.0.0&type=5); `engagement_action__c` keeps them separate.
- The point filter becomes the `point_id__c` dimension, so one CI serves every point, and fully qualified `DMO.field` references match SP's CI definitions [src](https://help.salesforce.com/s/articleView?id=mktg.persnl_references_daily_personalization_uniques_ci_ref.htm&release=264.0.0&type=5).
- Read the output with `SELECT * FROM <CI_API_NAME>__cio WHERE point_id__c = '<POINT_ID>'` in Query Editor, or validate it in Data Explorer [src](https://help.salesforce.com/s/articleView?id=data.c360_a_validate_an_insight_in_data_cloud.htm&release=264.0.0&type=5). In reports, add all three dimensions before Q6b's measure appears [src](https://help.salesforce.com/s/articleView?id=analytics.rd_dc_reports_calculated_insights_limits.htm&release=264.0.0&type=5); daily uniques aren't additive across days.
- Neither CI is usable in segments: they carry no Profile-type primary key, and Q6b's non-aggregatable measure with a date dimension is hidden in the segment builder [src](https://help.salesforce.com/s/articleView?id=data.c360_a_calculated_insights_in_segments.htm&release=264.0.0&type=5).
- CI reports can't add row-level or summary formulas [src](https://help.salesforce.com/s/articleView?id=analytics.rd_dc_reports_calculated_insights_limits.htm&release=264.0.0&type=5), so compute CTR in SQL (Q4) or in the BI tool.

### Q7. SP's Intelligence SQL for attribution — `doc sample (verbatim)`
Source: "Query Personalization Attribution by Personalization Point" [src](https://help.salesforce.com/s/articleView?id=mktg.persnl_analytics_query_personalization_attribution_by_personalization_point.htm&release=264.0.0&type=5).
```sql
SELECT
AttributionDate__c,
PersonalizationDecision__c,
PersonalizationPoint__c,
Personalizer__c,
SUM(PersonalizationRequestCount__c) as personalization_requests,
SUM (UniqueProfileCount__c) as unique_individuals,
SUM (AttributedViewsCount__c) as views,
SUM (AttributedClicksCount__c) as clicks,
SUM (AttributedCartsCount__c) as carts,
SUM (AttributedOrdersCount__c) as orders,
SUM(AttributedOrdersCount__c) / NULLIF(SUM(AttributedViewsCount__c), 0)*100 as orderConversionRate,
SUM (AttributedRevenue__c) as revenue
FROM scm_PersonalizationPointViewAttribution__dlm
WHERE  AttributionDate__c >= date('2024-01-01') AND AttributionDate__c <= date('2024-04-01')
GROUP BY 1,2,3,4
ORDER BY AttributionDate__c ASC;
```
Inconsistencies in the docs:
- The sample multiplies a ratio of two sums by 100 with no decimal literal; on engines that use integer division this truncates (UNVERIFIED which applies here). The adapted query below uses `100.0 *`.
- `scm_PersonalizationPointViewAttribution__dlm` isn't a deployed name. Deployed attribution DMOs follow `{dataspacePrefix}_{irSuffix}_PersnlPointFirstTouchViewAttr__dlm` and `..._PersnlPointLastTouchViewAttr__dlm` (plus `PersnlContent…` equivalents); check the exact deployed API name in Data Explorer (note: the earlier predefined attribution deployment Help page was removed in live 264.0.0 [src](https://help.salesforce.com/s/articleView?id=mktg.persnl_setup_install_data_and_intelligence.htm&release=264.0.0&type=5)). `scm_` reads like a data space prefix.
- `AttributedOrdersCount__c` is on neither **point** DMO. Point First Touch has `AttributedOrderCount__c` and `AttributedOrdersPlaced__c`; point Last Touch has only `AttributedOrdersPlaced__c` [src](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/personalization-point-view-attribution-dmo.html) [src](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/personalization-point-click-attribution-dmo.html). Content Last Touch also has `AttributedOrderCount__c` and `AttributedOrdersPlaced__c` [src](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/personalization-content-click-attribution.html).
- For the two **point** DMOs the field names split by model (the content DMOs differ, see [measurement-and-attribution.md](measurement-and-attribution.md) §2.1). Point First Touch uses `RootPersonalizationPoint__c`, `AttributedClickCount__c`, and has `AttributedViewsCount__c`; point Last Touch uses `PersonalizationPoint__c`, `AttributedClicksCount__c`, and has no views field, so the sample's order ratio can't run on it. The Last Touch object API name is printed as `PersnlPointLastTouchViewAttr__dmo` and lives at a `-click-attribution` URL (same sources).
- First Touch describes `AttributedViewsCount__c` as "Number of orders attributed to personalization views", which is a copy error [src](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/personalization-point-view-attribution-dmo.html).
- Top-level `ORDER BY` makes this Query Editor or JDBC SQL; it isn't valid CI SQL [src](https://help.salesforce.com/s/articleView?id=data.c360_a_calculated_insights_general_sql_rules.htm&release=264.0.0&type=5). Summing `UniqueProfileCount__c` across dates over-counts people active on several days (inference).
- The sibling pipeline samples mix dialects and field generations: "View Personalization Pipeline Metrics by Date" uses `approx_distinct` with `RequestStartDateTime__c`, `ResponseTimeMillis__c`, and `NumContentItems__c` [src](https://help.salesforce.com/s/articleView?id=mktg.persnl_analytics_view_pipeline_metrics_by_date.htm&release=264.0.0&type=5); "Get Information About Personalization Pipeline Requests" uses `to_iso8601` with `RequestDateTime__c` and `ResponseTimeMillisecond__c` on the same `PersonalizationLog__dlm` [src](https://help.salesforce.com/s/articleView?id=mktg.persnl_analytics_query_pipeline_request_results.htm&release=264.0.0&type=5). The Query API V3 replacements are `approx_count_distinct` and `TO_CHAR` [src](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/data-cloud-query-api-reference/query-api-migration.html), and SP's own CIs use `ssot__RequestDateTime__c` / `ssot__ResponseTimeMillisecond__c`.

Adapted for the deployed First Touch point DMO, `doc-derived (untested)`:
```sql
SELECT AttributionDate__c,
       RootPersonalizationPoint__c AS point_id,
       PersonalizationDecision__c AS decision_id,
       Personalizer__c AS personalizer_id,
       SUM(PersonalizationRequestCount__c) AS personalization_requests,
       SUM(AttributedViewsCount__c) AS views,
       SUM(AttributedClickCount__c) AS clicks,
       SUM(AttributedCartsCount__c) AS carts,
       SUM(AttributedOrdersPlaced__c) AS orders,
       SUM(AttributedRevenue__c) AS revenue,
       100.0 * SUM(AttributedOrdersPlaced__c) / NULLIF(SUM(AttributedViewsCount__c), 0) AS orders_per_100_views
FROM PersnlPointFirstTouchViewAttr__dlm   -- replace with the deployed API name from the Data Model tab
WHERE AttributionDate__c >= CAST('<START_DATE>' AS DATE)
  AND AttributionDate__c < CAST('<END_DATE>' AS DATE)
GROUP BY 1, 2, 3, 4
ORDER BY 1
```
- `orders_per_100_views` is attributed orders over attributed views (end to end). The Analytics-tab funnel instead shows stage-to-stage rates (for example orders/carts), so the two aren't comparable.
- For Last Touch, use `PersonalizationPoint__c` and `AttributedClicksCount__c`, and drop views and the ratio.
- Predefined commerce attribution DMOs expect Product Browse, Shopping Cart, and Product Order Engagement objects; a manual-content-only site may have empty predefined attribution DMOs (inference) and should use custom attribution models ([measurement-and-attribution.md](measurement-and-attribution.md) §2.4).

### Q8. Decision latency per point — `doc-derived (untested)`
Purpose: check whether slow decisions explain flicker-defense timeouts (default `redisplayTimeoutMilliseconds` is 2000 [src](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/configure-flicker-defense.html)).
```sql
SELECT p.ssot__PersonalizationPointId__c AS point_id,
       COUNT(DISTINCT p.ssot__PersonalizationRequestId__c) AS requests,
       AVG(p.ssot__ResponseTimeMillisecond__c) AS avg_ms,
       PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY p.ssot__ResponseTimeMillisecond__c) AS p95_ms,
       MAX(p.ssot__ResponseTimeMillisecond__c) AS max_ms
FROM ssot__PersonalizationLog__dlm p
WHERE p.ssot__RequestDateTime__c >= CAST('<START_DATE>' AS DATE)   -- or CURRENT_DATE - INTERVAL '7 days'
GROUP BY p.ssot__PersonalizationPointId__c
ORDER BY p95_ms DESC
```
- Response time covers the augmenting, qualifying, and personalizing stages plus overhead [src](https://developer.salesforce.com/docs/data/data-cloud-dmo-mapping/guide/c360dm-si-personalizationlogdmo-dmo.html); network and rendering time come on top (inference). `PERCENTILE_CONT(<fraction>) WITHIN GROUP (ORDER BY …)` is the documented syntax [src](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/dc-sql-reference/percentile-cont.html).
- The log can hold one row per content item (`ContentItemsQuantity` counts items "included in the denormalized Personalization Log"), which is why SP's CI divides response time by the item count [src](https://developer.salesforce.com/docs/data/data-cloud-dmo-mapping/guide/c360dm-si-personalizationlogdmo-dmo.html) [src](https://help.salesforce.com/s/articleView?id=mktg.persnl_references_daily_personalization_requests_ci_ref.htm&release=264.0.0&type=5). Multi-item recommendation requests therefore weigh more in `AVG` and the percentile.

### Q9. Engagement events without a matching log row — `doc-derived (untested)`
Purpose: catch manual events with a wrong `contentId`, and other joins that silently drop data.
```sql
SELECT w.ssot__EngagementChannelActionId__c AS action,
       COUNT(*) AS events,
       SUM(CASE WHEN p.ssot__Id__c IS NULL THEN 1 ELSE 0 END) AS events_without_log_row
FROM ssot__WebsiteEngagement__dlm w
LEFT JOIN ssot__PersonalizationLog__dlm p
  ON w.ssot__PersonalizationContentId__c = p.ssot__Id__c
WHERE w.ssot__EngagementChannelActionId__c IN ('personalization-view', 'personalization-click')
  AND w.ssot__EngagementDateTm__c >= CURRENT_DATE - INTERVAL '7 days'
GROUP BY w.ssot__EngagementChannelActionId__c
```
- Likely causes: manual events without the response's `personalizationId` / `personalizationContentId` [src](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/track-personalization-engagement.html), decisions requested with `TestMode`, which records nothing to the data lake [src](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/decisioning-api-request-personalization.html), or log rows still ingesting (inference).

### Q10. Identity sanity checks — `doc-derived (untested)`
Purpose: explain unrecognized signed-in visitors and merged strangers. The web mapping sends `IDName` → Identification Name, `IDType` → Party Identification Type, `userId` → Identification Number, and `deviceId` → Party [src](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/integrate-salesforce-interactions-sdk.html); field API names come from the Party Identification DMO page [src](https://developer.salesforce.com/docs/data/data-cloud-dmo-mapping/guide/c360dm-party-identification-dmo.html).
```sql
/* Q10a: name and type pairs actually ingested; compare with the match rule's values */
SELECT pi.ssot__Name__c AS identification_name,
       pi.ssot__PartyIdentificationTypeId__c AS identification_type,
       COUNT(*) AS party_identification_rows
FROM ssot__PartyIdentification__dlm pi
GROUP BY 1, 2
ORDER BY 3 DESC

/* Q10b (masked): how many identification numbers are shared by N source records, by value length. Web Party Identification is keyed per device, so one person with several browsers also counts several times; treat the output as 'source records sharing', not people; placeholders such as NA or 0 show as short, widely shared values */
SELECT t.individuals_sharing,
       t.id_length,
       COUNT(*) AS identification_numbers
FROM (SELECT pi.ssot__Identificationnumber__c AS id_value,
             LENGTH(pi.ssot__Identificationnumber__c) AS id_length,
             COUNT(DISTINCT pi.ssot__PartyId__c) AS individuals_sharing
      FROM ssot__PartyIdentification__dlm pi
      WHERE pi.ssot__Identificationnumber__c IS NOT NULL
      GROUP BY 1, 2) t
GROUP BY 1, 2
ORDER BY 1 DESC
LIMIT 20

/* Q10c: largest unified profiles; <LINK_DMO> as defined in Q5 */
SELECT l.UnifiedRecordId__c AS unified_individual,
       COUNT(*) AS linked_individuals
FROM <LINK_DMO>__dlm l
GROUP BY 1
ORDER BY 2 DESC
LIMIT 20
```
- Run each statement separately. Q10b is masked (counts and lengths only). A raw-value variant, selecting `pi.ssot__Identificationnumber__c` itself, is **sensitive**: it returns user identifiers, so don't run it unless needed and never paste it into tickets or chat.
- Compare Q10a with the match rule's Party Identification Type and Name values [src](https://help.salesforce.com/s/articleView?id=mktg.persnl_setup_real_time_identity_resolution_for_einstein_personalization.htm&release=264.0.0&type=5). Placeholder values are a documented cause of oversized unified profiles, and identity resolution can't combine more than 50,000 records into one unified profile [src](https://help.salesforce.com/s/articleView?id=data.c360_a_resolution_troubleshooting_ir_errors.htm&release=264.0.0&type=5).
- Next steps when a rule matches nothing: group Party Identification by data source as well as Name and Type, then run the web-to-CRM acceptance query on the link object with a negative control ([field-guide-data.md](field-guide-data.md) §4).
- Q10b uses the DMO page spelling `ssot__Identificationnumber__c`; identity resolution troubleshooting writes `ssot__IdentificationNumber__c`. If one fails, use the other or the Query Editor field picker.

## Gaps and uncertainties
- Only Q1 and Q2 have run in a live org. Interval literals, `PERCENTILE_CONT`, and `CAST(... AS DATE)` literals in Q4, Q4b, Q7, Q8, and Q9 follow the Data 360 SQL reference but are untested.
- No rule states that CI aliases must end in `__c`; every documented example does.
- Two live naming forms remain (`ssot__` in SP CI docs & the Data 360 DMO Mapping Guide vs unprefixed names in the SP dev guide, plus `PersnlRcmdItemLog_std__dlm` for recommender item logs; earlier releases documented `std__…Dmo__dlm`; see [platform-and-setup.md](platform-and-setup.md) §6); which form an org exposes isn't documented, so confirm in the Data Model tab. Attribution DMO naming is documented for empty prefixes and suffixes (see Q7), but no page shows a fully resolved example.
- Whether Query Editor requires quoted identifiers for mixed-case names is unconfirmed; Q1 and Q2 ran unquoted.
- The SP mapping table doesn't document the Website Engagement mapping for `userEngagement`; the `ssot__EngagementChannelActionId__c` values rely on the field-verified Q1.
- The Personalization Log field that stores diagnostic codes for unauthenticated calls isn't identified. The standard DMO has `StatusCode` "defined by HTTP status codes (200, 500, 501)" [src](https://developer.salesforce.com/docs/data/data-cloud-dmo-mapping/guide/c360dm-si-personalizationlogdmo-dmo.html); its `ssot__` name is unverified.

## Sources
- Query Editor and Data 360 SQL: [Query Editor](https://help.salesforce.com/s/articleView?id=data.c360_a_query_editor.htm&release=264.0.0&type=5), [Create queries](https://help.salesforce.com/s/articleView?id=data.c360_a_query_editor_create_queries.htm&release=264.0.0&type=5), [Integrated apps](https://developer.salesforce.com/docs/data/data-cloud-query-guide/guide/int-apps-data-cloud.html), [SQL reference](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/dc-sql-reference/data-cloud-sql-context.html), [Support matrix](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/dc-sql-reference/support-matrix.html), [SELECT](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/dc-sql-reference/select.html), [Date/time](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/dc-sql-reference/datetime-func.html), [approx_count_distinct](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/dc-sql-reference/approx-count-distinct.html), [percentile_cont](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/dc-sql-reference/percentile-cont.html), [Query API V3 migration](https://developer.salesforce.com/docs/data/data-cloud-query-guide/references/data-cloud-query-api-reference/query-api-migration.html), [Logical views (quoting)](https://developer.salesforce.com/docs/data/semantic-layer/guide/query-api-in-depth-logical-views.html)
- Calculated insights: [Use SQL](https://help.salesforce.com/s/articleView?id=data.c360_a_create_a_calculated_insights_sql_function.htm&release=264.0.0&type=5), [Create with SQL](https://help.salesforce.com/s/articleView?id=data.c360_a_get_started_with_calculated_insights.htm&release=264.0.0&type=5), [SQL rules](https://help.salesforce.com/s/articleView?id=data.c360_a_calculated_insights_general_sql_rules.htm&release=264.0.0&type=5), [Legacy SQL migration](https://help.salesforce.com/s/articleView?id=data.c360_a_ci_legacy_sql_migration.htm&release=264.0.0&type=5), [Data 360 SQL authoring (RN)](https://help.salesforce.com/s/articleView?id=release-notes.rn_cdp_2026_winter_calculated_insights_data_360_sql_authoring.htm&release=264.0.0&type=5), [Functions](https://help.salesforce.com/s/articleView?id=data.c360_a_calculated_insights_aggregates.htm&release=264.0.0&type=5), [Operators](https://help.salesforce.com/s/articleView?id=data.c360_a_calculated_insights_operators.htm&release=264.0.0&type=5), [Edit](https://help.salesforce.com/s/articleView?id=data.c360_a_edit_a_calculated_insight_in_customer_data_platform.htm&release=264.0.0&type=5), [Schedule](https://help.salesforce.com/s/articleView?id=data.c360_a_schedule_a_calculated_insight_in_data_cloud.htm&release=264.0.0&type=5), [Limits](https://help.salesforce.com/s/articleView?id=data.c360_a_limits_and_guidelines.htm&release=264.0.0&type=5), [Segments](https://help.salesforce.com/s/articleView?id=data.c360_a_calculated_insights_in_segments.htm&release=264.0.0&type=5), [Validate](https://help.salesforce.com/s/articleView?id=data.c360_a_validate_an_insight_in_data_cloud.htm&release=264.0.0&type=5), [Report considerations](https://help.salesforce.com/s/articleView?id=analytics.rd_dc_reports_calculated_insights_limits.htm&release=264.0.0&type=5)
- SP data: [CI naming](https://help.salesforce.com/s/articleView?id=mktg.persnl_setup_insights_dmo_name_field_reqs.htm&release=264.0.0&type=5), [Daily Requests CI](https://help.salesforce.com/s/articleView?id=mktg.persnl_references_daily_personalization_requests_ci_ref.htm&release=264.0.0&type=5), [Daily Uniques CI](https://help.salesforce.com/s/articleView?id=mktg.persnl_references_daily_personalization_uniques_ci_ref.htm&release=264.0.0&type=5), [Install data & intelligence](https://help.salesforce.com/s/articleView?id=mktg.persnl_setup_install_data_and_intelligence.htm&release=264.0.0&type=5), [Attribution by point](https://help.salesforce.com/s/articleView?id=mktg.persnl_analytics_query_personalization_attribution_by_personalization_point.htm&release=264.0.0&type=5), [Pipeline by date](https://help.salesforce.com/s/articleView?id=mktg.persnl_analytics_view_pipeline_metrics_by_date.htm&release=264.0.0&type=5), [Pipeline requests](https://help.salesforce.com/s/articleView?id=mktg.persnl_analytics_query_pipeline_request_results.htm&release=264.0.0&type=5), [Attribution dashboard](https://help.salesforce.com/s/articleView?id=mktg.persnl_analytics_pers_attrib_intelligence_using.htm&release=264.0.0&type=5), [Web experiences](https://help.salesforce.com/s/articleView?id=mktg.persnl_experience_web.htm&release=264.0.0&type=5), [Web engagement tracking](https://help.salesforce.com/s/articleView?id=mktg.persnl_experience_web_engagement_tracking.htm&release=264.0.0&type=5), [Real-time IR](https://help.salesforce.com/s/articleView?id=mktg.persnl_setup_real_time_identity_resolution_for_einstein_personalization.htm&release=264.0.0&type=5)
- SP developer guide: [Personalization Log DMO](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/personalization-log-dmo.html), [First Touch DMO](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/personalization-point-view-attribution-dmo.html), [Last Touch DMO](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/personalization-point-click-attribution-dmo.html), [Track engagement](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/track-personalization-engagement.html), [Integrate SDK](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/integrate-salesforce-interactions-sdk.html), [Request Personalization](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/decisioning-api-request-personalization.html), [Flicker defense](https://developer.salesforce.com/docs/marketing/einstein-personalization/guide/configure-flicker-defense.html)
- DMOs and identity: [Website Engagement](https://developer.salesforce.com/docs/data/data-cloud-dmo-mapping/guide/c360dm-website-engagement-dmo.html), [Std Website Engagement](https://developer.salesforce.com/docs/data/data-cloud-dmo-mapping/guide/c360dm-si-websiteengagementdmo-dmo.html), [Std Personalization Log](https://developer.salesforce.com/docs/data/data-cloud-dmo-mapping/guide/c360dm-si-personalizationlogdmo-dmo.html), [Party Identification](https://developer.salesforce.com/docs/data/data-cloud-dmo-mapping/guide/c360dm-party-identification-dmo.html), [Link objects](https://help.salesforce.com/s/articleView?id=data.c360_a_identity_resolution_data_modeling_unified_and_link_objects.htm&release=264.0.0&type=5), [Create ruleset](https://help.salesforce.com/s/articleView?id=data.c360_a_identity_resolution_ruleset_create.htm&release=264.0.0&type=5), [IR errors](https://help.salesforce.com/s/articleView?id=data.c360_a_resolution_troubleshooting_ir_errors.htm&release=264.0.0&type=5), [Event structure](https://developer.salesforce.com/docs/data/salesforce-interactions-sdk/guide/c360a-api-event-structure.html)
