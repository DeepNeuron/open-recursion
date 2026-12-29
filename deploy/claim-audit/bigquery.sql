-- Replace PROJECT_ID, DATASET_ID, REGION, CONNECTION_ID and SERVICE_URL.
-- Use the same region throughout. SERVICE_URL includes https:// with no trailing slash.
CREATE FUNCTION `PROJECT_ID.DATASET_ID.audit_rates`(record_json STRING)
RETURNS STRING
REMOTE WITH CONNECTION `PROJECT_ID.REGION.CONNECTION_ID`
OPTIONS (
  endpoint = 'SERVICE_URL/bigquery-v1',
  max_batching_rows = 50
);

-- Synthetic smoke test. Expected output is mismatch, 12, 12.
WITH audited AS (
  SELECT `PROJECT_ID.DATASET_ID.audit_rates`(TO_JSON_STRING(STRUCT(
    'timeouts' AS id, '40% relative improvement' AS claim,
    'Synthetic test, timeouts count as failures' AS source,
    STRUCT(50 AS successes, 100 AS trials, 0 AS `unknown`) AS baseline,
    STRUCT(56 AS successes, 100 AS trials, 0 AS `unknown`) AS candidate,
    'relative_percent' AS unit, 40 AS change
  ))) AS verdict
)
SELECT JSON_VALUE(verdict, '$.arithmetic') AS arithmetic,
       JSON_VALUE(verdict, '$.bounds[0]') AS lower_bound,
       JSON_VALUE(verdict, '$.bounds[1]') AS upper_bound
FROM audited;

-- Same cohort, two denominators. Replace the first two CTEs with real trial
-- assignments and one final outcome per trial. Validate unique keys first.
-- This synthetic plan explicitly scores all 20 absent responses as failures.
-- Unexplained gaps in real logs must remain unknown until resolved.
WITH planned AS (
  SELECT trial_id FROM UNNEST(GENERATE_ARRAY(1, 100)) AS trial_id
), responses AS (
  SELECT trial_id, trial_id <= 56 AS won
  FROM UNNEST(GENERATE_ARRAY(1, 80)) AS trial_id
), counts AS (
  SELECT COUNT(*) AS assigned, COUNT(r.trial_id) AS returned_count,
         COUNTIF(r.won) AS wins
  FROM planned AS p LEFT JOIN responses AS r ON p.trial_id = r.trial_id
), scenarios AS (
  SELECT 'returned_only' AS scope_id, wins, returned_count AS total FROM counts
  UNION ALL
  SELECT 'as_planned', wins, assigned FROM counts
), checked AS (
  SELECT scope_id, wins, total,
    `PROJECT_ID.DATASET_ID.audit_rates`(TO_JSON_STRING(STRUCT(
      scope_id AS id, '40% relative improvement' AS claim,
      'Synthetic trial ledger' AS source,
      STRUCT(50 AS successes, 100 AS trials, 0 AS `unknown`) AS baseline,
      STRUCT(wins AS successes, total AS trials, 0 AS `unknown`) AS candidate,
      'relative_percent' AS unit, 40 AS change
    ))) AS verdict
  FROM scenarios
)
SELECT scope_id, wins, total, JSON_VALUE(verdict, '$.arithmetic') AS arithmetic,
       JSON_VALUE(verdict, '$.bounds[0]') AS relative_gain
FROM checked ORDER BY scope_id;
-- as_planned       56  100  mismatch  12
-- returned_only    56   80  match     40
