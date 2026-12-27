# Input and interpretation

## Claim JSON

Each file describes one claim at one decision cutoff. Choose the policy before reading the outcome. The program evaluates supplied observations and stances. It does not calculate prices from ticks.

| Field | Required value |
| --- | --- |
| claim_id | Identifier for the single claim under review. Keep an external key to the exact claim text and measurement definition. |
| as_of | Inclusive decision cutoff. All timestamps use ISO date and time through seconds with Z or a known UTC offset. Up to six fractional digits are supported. |
| max_age_seconds | Nonnegative integer. A record is stale if the time since observation exceeds this limit. |
| min_origins | Positive integer. Each eligible declared origin can contribute at most once. |
| records | Array of records. An empty list is insufficient. |

Each record has the following fields. Only source_key may be omitted. Use a stable short code for identifiers, with letters, digits, underscore, period, hyphen or colon. Start with a letter, digit or underscore. The maximum length is 160 characters. Do not use personal information, raw titles, account numbers, full URLs, or secrets as identifiers.

| Field | Meaning |
| --- | --- |
| id | Unique ID for this recorded observation. |
| origin | Canonical underlying source ID or null. A publisher carrying someone else's release is a distributor. |
| source_key | Optional common artifact identifier, such as a wire story or filing ID. Reuse the same ID across known copies. |
| observed_at | Instant described by the observation or null. |
| available_at | Earliest documented time this exact version could be used by the analyst, or null. |
| status | State known as of the cutoff. Use valid, withdrawn, cached or unknown. Use cached for an obsolete print, not simply a delayed delivery. |
| stance | supports, opposes or unknown. This is an explicit human or upstream assessment of the record against the claim. |

### Decision order

1. Exclude rows with an unknown required fact, obsolete status, future observation, inverted time, late availability or excessive age. Keep all applicable reasons. A stance of unknown cannot support or oppose the claim.
2. Group surviving records by origin. If a source key spans several supposedly distinct origins, quarantine all implicated origins for review. If retained stances within an origin disagree, give it no vote. An opposing origin or an unresolved group makes the outcome `review_conflict`, even if other origins meet the threshold.
3. With no disputes, compare the number of supporting origins with the minimum. The shortfall is the additional origin count needed to reach that number. A zero gap does not resolve a conflict. The program always sets independence_verified to false.

Use a snapshot with one effective version per observation. If a revision withdraws a prior report, update that report's as-of status before running. A separate withdrawn row cannot revoke another row automatically. Preserve the original version for earlier cutoffs. Supplying retrospective corrections or post-cutoff source mappings can contaminate historical analysis.

## TradingAgents JSONL

Pass an event log and an explicit cutoff using the command in the README. The helper reads tool.completed events with articleSources in the format proposed at TradingAgents commit 6785c5f. It can also recognize a news completion missing this field when a corresponding tool.called event is present. Pairing uses session, run, turn and call. A missing or empty list supplies no corroboration.

Each article retains its session, evidence ID, relative path and provider article ID. Missing times, times strictly after the cutoff and non-publication kinds are flagged separately. A published time alone cannot show when the analyst could access that version. A listed or available timestamp cannot substitute for a publication time. A later article revision may leave the entire metadata record unchanged.

Duplicate groups use zero-based row indexes in output order. They compare exact URLs across the supplied file and exact article IDs within a session. Shared URLs suggest overlap. Distinct URLs may still reproduce the same source. The helper neither retrieves URLs nor exports them, titles or bodies. IDs and times remain in output and may still be sensitive.

Outputs are an inventory. To assess a claim, retrieve dated content from authorized local evidence, establish origin, stance, status and historical availability, then build a separate claim snapshot. Never use event emission time alone to fill missing dates.
