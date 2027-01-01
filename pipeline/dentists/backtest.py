"""Did the practices we'd have put first go on to grow more often than the nearest ones?"""

from datetime import date

import duckdb

from .ranking import MONTHS_BACK, rank

NEAREST = 15
SEARCHES = 800
GREW = 0.03
# The same as RISING in search.ts, so it scores the practices people get told to ring
RISING = 0.05

# Growth is scored by today's codes, from when the page would've gone up to six months later
OUTCOMES = """
CREATE OR REPLACE TABLE outcomes AS
SELECT code, month, sum(adults) AS adults FROM (
  SELECT contract, month, adults FROM activity WHERE adults > 0
  UNION ALL FROM (SELECT contract, month, adults FROM missing)
) JOIN placed USING (contract)
WHERE code NOT IN (SELECT code FROM placed JOIN shared USING (contract) WHERE code IS NOT NULL)
GROUP BY code, month
"""
HOMES = """
CREATE OR REPLACE TEMP TABLE homes AS
SELECT code, postcode, true AS active FROM (
  SELECT code, arg_max(postcode, first) AS postcode FROM codes
  WHERE first <= DATE '{released}' GROUP BY code
)
"""
SCORE = """
WITH open AS (
  SELECT code, change, reason, easting, northing,
    coalesce(later.adults / sooner.adults - 1 >= $grew, false) AS grew
  FROM ranked JOIN homes USING (code) JOIN postcodes USING (postcode)
  LEFT JOIN outcomes sooner ON sooner.code = ranked.code
    AND sooner.month = getvariable('now') + INTERVAL 3 MONTH
  LEFT JOIN outcomes later ON later.code = ranked.code
    AND later.month = getvariable('now') + INTERVAL 9 MONTH
  WHERE ranked.adults > 0
), starts AS (
  SELECT code AS start, easting, northing FROM open
  ORDER BY md5(code || getvariable('now')) LIMIT $searches
), near AS (
  SELECT start, open.*, row_number() OVER (
    PARTITION BY start
    ORDER BY (open.easting - starts.easting) ** 2 + (open.northing - starts.northing) ** 2, code
  ) AS nearest
  FROM starts CROSS JOIN open QUALIFY nearest <= $nearest
), best AS (
  SELECT grew FROM near WHERE reason IS NULL AND change >= $rising
  QUALIFY row_number() OVER (PARTITION BY start ORDER BY change DESC, nearest) <= 3
)
SELECT (SELECT avg(grew::INT) FROM best),
  (SELECT avg(grew::INT) FROM near WHERE nearest <= 3),
  (SELECT count(*) FROM starts)
"""


def add_months(month: date, months: int) -> date:
    years, index = divmod(month.year * 12 + month.month - 1 + months, 12)
    return date(years, index + 1, 1)


def released_by(month: date) -> date:
    """The practice codes out when a month's page went up: to March, published by September."""
    page = add_months(month, 3)
    return date(page.year if page.month >= 9 else page.year - 1, 3, 1)


def backtest(con: duckdb.DuckDBPyConnection) -> dict:
    """Expects the latest month to have just been ranked, since that's how growth is scored."""
    con.execute(OUTCOMES)
    first, last = con.execute("SELECT min(month), max(month) FROM activity").fetchone()
    month, results = add_months(first, MONTHS_BACK - 1), []
    while month <= add_months(last, -9):
        released = released_by(month)
        con.execute(HOMES.format(released=released))
        rank(con, month.isoformat(), released.isoformat())
        top, nearest, searches = con.execute(
            SCORE,
            {"grew": GREW, "rising": RISING, "nearest": NEAREST, "searches": SEARCHES},
        ).fetchone()
        results.append({"month": f"{month:%Y-%m}", "top": top, "nearest": nearest, "n": searches})
        month = add_months(month, 1)

    def average(key: str) -> float:
        return round(100 * sum(row[key] for row in results) / len(results), 1)

    return {
        "top": average("top"),
        "nearest": average("nearest"),
        "first": results[0]["month"],
        "last": results[-1]["month"],
        "searches": sum(row["n"] for row in results),
        "months": [
            {"month": row["month"], **{k: round(100 * row[k], 1) for k in ("top", "nearest")}}
            for row in results
        ],
    }
