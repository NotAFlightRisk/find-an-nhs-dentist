"""Which practice each contract belongs to, and which practices can be ranked.

The live site and the backtest both come through here. The backtest just passes an earlier
month, and the practice codes that were out at the time.
"""

import duckdb

ENOUGH = 400
MONTHS_BACK = 36

# The practice each contract was last at, or the only one at its postcode if that's no help
PLACED = """
CREATE OR REPLACE TEMP TABLE placed AS
WITH released AS (
  SELECT contract, arg_max(code, first) AS code FROM codes
  WHERE first <= getvariable('released') GROUP BY contract
), alone AS (
  SELECT postcode, any_value(code) AS code FROM homes WHERE active
  GROUP BY postcode HAVING count(*) = 1
), addressed AS (
  SELECT contract, arg_max(postcode, month) AS postcode FROM activity
  WHERE month <= getvariable('now') GROUP BY contract
)
SELECT contract,
  CASE WHEN homes.active THEN homes.code ELSE coalesce(alone.code, homes.code) END AS code
FROM addressed LEFT JOIN released USING (contract)
LEFT JOIN homes ON homes.code = released.code
LEFT JOIN alone ON alone.postcode = addressed.postcode
"""

# Everywhere a contract's been in three years. One that went back somewhere is really several
STAYS = """
CREATE OR REPLACE TEMP TABLE stays AS
SELECT * FROM (
  SELECT contract, 'postcode' AS kind, month AS since, postcode AS place FROM activity
  WHERE month > getvariable('now') - to_months($months) AND month <= getvariable('now')
  UNION ALL
  SELECT contract, 'code', first, code FROM codes
  WHERE last > getvariable('now') - to_months($months) AND first <= getvariable('released')
) WHERE place != ''
QUALIFY place IS DISTINCT FROM lag(place) OVER (PARTITION BY contract, kind ORDER BY since)
"""
SHARED = """
CREATE OR REPLACE TEMP TABLE shared AS
SELECT DISTINCT contract FROM (
  SELECT contract FROM stays GROUP BY contract, kind HAVING count(*) > count(DISTINCT place)
)
"""

# What each contract did in six months, and anything that makes its change hard to trust
CONTRACTS = """
CREATE OR REPLACE TEMP TABLE contracts AS
WITH history AS (
  SELECT contract,
    coalesce(sum(adults) FILTER (month = getvariable('now')), 0) AS adults,
    coalesce(sum(adults) FILTER (month = getvariable('six_ago')), 0) AS adults_then,
    coalesce(max(adults) FILTER (month < getvariable('now')), 0) AS most,
    count(*) FILTER (month = getvariable('now')) = 1 AS listed,
    coalesce(bool_or(referral = 1) FILTER (month = getvariable('now')), false) AS referral,
    coalesce(sum(urgent) FILTER (month > getvariable('six_ago')), 0) AS urgent,
    coalesce(sum(courses) FILTER (month > getvariable('six_ago')), 0) AS courses,
    count(DISTINCT postcode)
      FILTER (month >= getvariable('six_ago') AND postcode != '') > 1 AS new_postcode
  FROM activity
  WHERE month BETWEEN getvariable('now') - INTERVAL 24 MONTH AND getvariable('now')
  GROUP BY contract
), new_code AS (
  SELECT contract FROM codes
  WHERE last >= getvariable('six_ago') AND first <= getvariable('released')
  GROUP BY contract HAVING count(DISTINCT code) > 1
)
SELECT history.* EXCLUDE (most, new_postcode), placed.code,
  listed AND contract IN (FROM shared) AS shared,
  (adults = 0 AND most >= $enough) OR (adults_then = 0 AND adults >= $enough) AS slipped,
  new_postcode OR contract IN (FROM new_code)
    OR (NOT listed AND adults_then > 0 AND contract IN (FROM shared)) AS moved
FROM history JOIN placed USING (contract)
"""

RANKED = """
CREATE OR REPLACE TEMP TABLE ranked AS
WITH own AS (
  SELECT code, sum(adults) AS adults, sum(adults_then) AS adults_then,
    bool_or(listed) AS listed, bool_or(shared) AS shared, bool_or(slipped) AS slipped,
    bool_or(moved) AS moved, bool_or(referral) AS referral,
    sum(urgent) > sum(courses) / 2 AS urgent
  FROM contracts WHERE code IS NOT NULL GROUP BY code
), here AS (
  SELECT code, sum(adults) FILTER (month = getvariable('now')) AS adults,
    sum(adults) FILTER (month = getvariable('six_ago')) AS adults_then
  FROM (
    SELECT code, postcode FROM homes
    UNION
    SELECT code, arg_max(postcode, first) FROM codes
    WHERE first <= getvariable('released') GROUP BY code
  ) JOIN activity USING (postcode)
  WHERE month IN (getvariable('now'), getvariable('six_ago')) GROUP BY code
), judged AS (
  SELECT own.*,
    CASE
      WHEN shared THEN 'shared'
      WHEN NOT listed THEN 'gone'
      WHEN slipped THEN 'contract'
      WHEN moved THEN 'moved'
      WHEN least(own.adults, own.adults_then) < $enough THEN 'small'
      WHEN coalesce(here.adults, 0) < own.adults
        OR coalesce(here.adults_then, 0) < own.adults_then THEN 'elsewhere'
    END AS doubt
  FROM own LEFT JOIN here USING (code)
)
SELECT code, adults, adults_then,
  CASE WHEN doubt IS NULL THEN adults / adults_then - 1 END AS change,
  CASE
    WHEN doubt IN ('shared', 'gone') THEN doubt
    WHEN referral THEN 'referral'
    WHEN urgent THEN 'urgent'
    ELSE doubt
  END AS reason
FROM judged
"""


def rank(con: duckdb.DuckDBPyConnection, now: str, released: str, also_shared=()) -> None:
    """Fill the ranked table for a month, going by the practice codes released by then.

    Needs a homes table with every practice's code, postcode, and whether it's active.
    """
    con.execute(f"SET VARIABLE now = DATE '{now}'")
    con.execute("SET VARIABLE six_ago = (getvariable('now') - INTERVAL 6 MONTH)::DATE")
    con.execute(f"SET VARIABLE released = DATE '{released}'")
    con.execute(PLACED)
    con.execute(STAYS, {"months": MONTHS_BACK})
    con.execute(SHARED)
    for contract in also_shared:
        con.execute("INSERT INTO shared SELECT ? WHERE ? NOT IN (FROM shared)", [contract] * 2)
    con.execute(CONTRACTS, {"enough": ENOUGH})
    con.execute(RANKED, {"enough": ENOUGH})
