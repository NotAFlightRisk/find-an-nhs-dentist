"""Turns data/ into what the pages are built from, the search files, and the CSV."""

import csv
import json
import re
import unicodedata
from datetime import date

import duckdb

from . import checks, names
from .backtest import add_months
from .paths import BUILT, DATA, OFFICIAL, STATIC
from .ranking import MONTHS_BACK, rank
from .tables import load, override

CSV_FILE = STATIC / "nhs-dentists.csv"
MONTHS_IN_FEED = 12
WINNING_BY = 10
REAL_TARGET = 100

FIGURES = """
WITH mine AS (
  SELECT unit, activity.*, contract IN (SELECT contract FROM contracts WHERE listed) AS listed,
    max(target) FILTER (month = getvariable('now')) OVER (PARTITION BY contract) >= $real
      AS targeted
  FROM activity JOIN placed USING (contract) JOIN units USING (code)
), totals AS (
  SELECT unit,
    sum(adults) FILTER (month = getvariable('now')) AS adults,
    sum(adults) FILTER (month = getvariable('six_ago')) AS adults_then,
    sum(children) FILTER (month = getvariable('now')) AS children,
    sum(delivered) FILTER (listed AND month >= getvariable('april')) AS delivered,
    sum(target) FILTER (month = getvariable('now')) AS target,
    100 * sum(delivered) FILTER (targeted AND month >= getvariable('april'))
      / sum(target) FILTER (targeted AND month = getvariable('now')) AS work,
    max(month) FILTER (adults + children > 0) AS last_seen
  FROM mine GROUP BY unit
), yearly AS (
  SELECT unit, sum(under_2s) AS under_2s, sum(hidden) AS hidden
  FROM patients JOIN placed USING (contract) JOIN units USING (code) GROUP BY unit
), by_month AS (
  SELECT unit, month, sum(adults) AS adults, sum(children) AS children
  FROM (SELECT DISTINCT unit FROM units)
  CROSS JOIN (SELECT DISTINCT month FROM activity WHERE month >= getvariable('since'))
  LEFT JOIN mine USING (unit, month) GROUP BY unit, month
), series AS (
  SELECT unit, list(adults ORDER BY month) AS adults, list(children ORDER BY month) AS children
  FROM by_month GROUP BY unit
)
SELECT practices.*, council, easting, northing, ranked.change, reason,
  totals.* EXCLUDE (unit), under_2s, hidden,
  series.adults AS adults_by_month, series.children AS children_by_month
FROM units JOIN practices USING (code) LEFT JOIN postcodes USING (postcode)
LEFT JOIN ranked USING (code) LEFT JOIN totals USING (unit) LEFT JOIN yearly USING (unit)
LEFT JOIN series USING (unit)
ORDER BY code
"""

COUNCILS = """
SELECT council, count(change) AS practices,
  count(*) FILTER (change > 0) AS rose, count(*) FILTER (change < 0) AS fell,
  coalesce(sum(adults - adults_then) FILTER (change > 0), 0)::INT AS up,
  coalesce(sum(adults_then - adults) FILTER (change < 0), 0)::INT AS down,
  count(*) FILTER (reason = 'gone' AND adults_then > 0) AS left
FROM ranked JOIN practices USING (code) JOIN postcodes USING (postcode) GROUP BY council
"""


def rows(con: duckdb.DuckDBPyConnection, sql: str, params=None) -> list[dict]:
    found = con.execute(sql, params)
    header = [column[0] for column in found.description]
    return [dict(zip(header, row, strict=True)) for row in found.fetchall()]


def slug(text: str) -> str:
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", plain.replace("'", "")).strip("-")


def share_out(con: duckdb.DuckDBPyConnection, overrides: dict) -> dict[str, list[str]]:
    """The practices behind each combined count, joined up where contracts overlap."""
    found = con.execute("""
        SELECT contract, list(DISTINCT code) FROM (
          SELECT contract, place AS code FROM stays WHERE kind = 'code'
          UNION ALL
          SELECT contract, min(code) FROM stays JOIN practices ON postcode = place
          WHERE kind = 'postcode' AND active GROUP BY contract, place HAVING count(*) = 1
        ) JOIN practices USING (code)
        WHERE contract IN (SELECT contract FROM contracts WHERE shared AND listed)
        GROUP BY contract ORDER BY contract
    """).fetchall()
    groups: list[set[str]] = []
    for contract, codes in found:
        codes = set(codes) | set(overrides.get(contract, {}).get("practices", []))
        joined = [group for group in groups if group & codes]
        groups = [group for group in groups if not group & codes] + [codes.union(*joined)]
    return {code: sorted(group) for group in groups if len(group) > 1 for code in group}


def work_out(con: duckdb.DuckDBPyConnection, now: date, released: str) -> tuple[list, dict]:
    """Every practice's figures, and each council's for the last year of months."""
    shared, hide = override("shared"), override("hide")
    con.execute("CREATE TEMP TABLE homes AS SELECT code, postcode, active FROM practices")

    councils: dict[str, list] = {}
    for back in reversed(range(MONTHS_IN_FEED)):
        month = add_months(now, -back)
        rank(con, month.isoformat(), released, shared)
        groups = share_out(con, shared)
        hidden = hide.keys() | {code for code, group in groups.items() if hide.keys() & group}
        con.execute(
            "UPDATE ranked SET change = NULL, reason = 'shared' WHERE code IN (SELECT unnest(?))",
            [list(groups)],
        )
        con.execute(
            "UPDATE ranked SET change = NULL, reason = 'hidden' WHERE code IN (SELECT unnest(?))",
            [list(hidden)],
        )
        for row in rows(con, COUNCILS):
            councils.setdefault(row.pop("council"), []).append({"month": f"{month:%Y-%m}", **row})

    con.execute("CREATE TEMP TABLE grouped (code VARCHAR, unit VARCHAR)")
    con.executemany("INSERT INTO grouped VALUES (?, ?)", [[c, g[0]] for c, g in groups.items()])
    con.execute(f"SET VARIABLE since = getvariable('now') - INTERVAL {MONTHS_BACK} MONTH")
    con.execute(f"SET VARIABLE april = DATE '{now.year - (now.month < 4)}-04-01'")
    con.execute("""
        CREATE TEMP TABLE units AS
        SELECT code, coalesce(unit, code) AS unit FROM (
          SELECT code FROM activity JOIN placed USING (contract)
          WHERE month >= getvariable('since') AND adults + children > 0 AND code IS NOT NULL
          UNION SELECT code FROM grouped
        ) LEFT JOIN grouped USING (code)
    """)
    practices = rows(con, FIGURES, {"real": REAL_TARGET})
    for row in practices:
        group = groups.get(row["code"], [])
        row["group"] = group
        row["name"], row["address"] = names.name(row), names.address(row)
        row["town"] = names.title(row["line4"] or row["line3"] or "")
        if row["code"] in hidden:
            row["reason"] = "hidden"
            row |= dict.fromkeys(
                ("adults", "adults_then", "children", "under_2s", "target", "work")
            )
            row["adults_by_month"] = row["children_by_month"] = []
        elif group:
            row["reason"], row["change"] = "shared", None
        elif row["adults"] is None:
            row["reason"], row["change"] = "gone", None
        elif row["reason"] == "shared":
            row["reason"] = "moved"
        elif not row["reason"] and not (row["nhs_page"] and row["active"]):
            row["reason"] = "nopage"
    return practices, councils


def under_2s(row: dict) -> dict | None:
    if row["under_2s"] is None:
        return None
    return {"count": int(row["under_2s"]), "hidden": bool(row["hidden"])}


def write_json(path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, separators=(",", ":"), ensure_ascii=False))


def write_search(con: duckdb.DuckDBPyConnection, practices: list[dict]) -> int:
    """One file of practices, and one of postcodes for each first half. Tens of metres will do."""
    listed = [r for r in practices if r["active"] and r["nhs_page"] and r["easting"]]
    base = "https://www.nhs.uk/services/dentist/"
    write_json(
        STATIC / "search" / "practices.json",
        {
            "code": [r["code"] for r in listed],
            "name": [r["name"] for r in listed],
            "address": [f"{r['address']} {r['postcode']}" for r in listed],
            "page": [r["nhs_page"].removeprefix(base).split("/")[0] for r in listed],
            "at": [[r["easting"] // 10, r["northing"] // 10] for r in listed],
            "adults": [r["adults"] and int(r["adults"]) for r in listed],
            "change": [None if r["change"] is None else round(r["change"], 4) for r in listed],
            "reason": [r["reason"] for r in listed],
            "count": [len(r["group"]) or None for r in listed],
            "under2s": [
                None if r["group"] or not (seen := under_2s(r)) else [seen["count"], seen["hidden"]]
                for r in listed
            ],
        },
    )
    areas = con.execute("""
        SELECT split_part(postcode, ' ', 1) AS outcode,
          (avg(easting) / 10)::INT, (avg(northing) / 10)::INT,
          list([easting // 10, northing // 10] ORDER BY postcode),
          list(split_part(postcode, ' ', 2) ORDER BY postcode)
        FROM postcodes WHERE council LIKE 'E%' GROUP BY outcode
    """).fetchall()
    # There's no such thing as SW1 without a letter after it, but try telling that to London
    areas += con.execute("""
        SELECT regexp_extract(postcode, '^([A-Z]+\\d)[A-Z] ', 1) AS district,
          (avg(easting) / 10)::INT, (avg(northing) / 10)::INT, [], []
        FROM postcodes WHERE council LIKE 'E%'
        GROUP BY district HAVING district != ''
          AND district NOT IN (SELECT split_part(postcode, ' ', 1) FROM postcodes)
    """).fetchall()
    for outcode, easting, northing, places, inwards in areas:
        write_json(
            STATIC / "search" / f"{outcode.lower()}.json",
            {"": [easting, northing], **dict(zip(inwards, places, strict=True))},
        )
    return len(listed)


def write_table(practices: list[dict], councils: dict[str, dict], month: str) -> None:
    with CSV_FILE.open("w", newline="") as file:
        writer = None
        for r in practices:
            seen, shown = under_2s(r), r["reason"] != "hidden"
            row = {
                "code": r["code"],
                "name": r["name"],
                "address": r["address"],
                "postcode": r["postcode"],
                "council": councils.get(r["council"], {}).get("name", ""),
                "nhs_page": r["nhs_page"],
                "month": month,
                "adults": r["adults"],
                "adults_six_months_ago": r["adults_then"],
                "change_percent": None if r["change"] is None else round(100 * r["change"], 1),
                "children": r["children"],
                "under_2s": seen and seen["count"],
                "under_2s_at_least": seen and ("yes" if seen["hidden"] else "no"),
                "contracted_uda": r["target"],
                "delivered_uda": r["delivered"] if shown else None,
                "combined_with": " ".join(code for code in r["group"] if code != r["code"]),
                "not_ranked_because": r["reason"],
            }
            writer = writer or csv.DictWriter(file, row.keys(), lineterminator="\n")
            if r is practices[0]:
                writer.writeheader()
            writer.writerow(row)


def build() -> None:
    con = load()
    now = con.execute("SELECT max(month) FROM activity").fetchone()[0]
    release = json.loads((OFFICIAL / "latest.json").read_text())["date"]
    released = f"{release[:7]}-01"
    backtest = json.loads((DATA / "backtest.json").read_text())
    practices, history = work_out(con, now, released)

    place = rows(con, "SELECT code, name FROM areas WHERE type = 'LOCAL_AUTHORITY' ORDER BY name")
    councils = {
        row["code"]: {
            "name": (name := re.sub(r", (City|County) of$", "", row["name"])),
            "slug": slug(name),
        }
        for row in place
    }
    checks.councils([r["council"] for r in practices], councils)
    by_council: dict[str, list] = {}
    for r in practices:
        if r["reason"] != "gone" and r["council"] in councils:
            by_council.setdefault(r["council"], []).append(r)

    checks.council_changes(by_council, history, f"{now:%Y-%m}")

    combined = {r["group"][0]: r for r in practices if r["group"]}
    alone = [r for r in practices if not r["group"]]
    unplaced = con.execute("""
        SELECT coalesce(sum(adults), 0)::INT, count(*) FROM contracts WHERE code IS NULL AND listed
    """).fetchone()
    total = con.execute("SELECT sum(adults)::INT FROM activity WHERE month = ?", [now]).fetchone()[
        0
    ]
    hidden = con.execute(
        "SELECT coalesce(sum(adults), 0)::INT FROM ranked WHERE reason = 'hidden'"
    ).fetchone()[0]
    parts = {
        "practices": int(sum(r["adults"] or 0 for r in alone)) + hidden,
        "combined": int(sum(r["adults"] or 0 for r in combined.values())),
        "unplaced": unplaced[0],
    }
    checks.adds_up(parts, total)

    searchable = write_search(con, practices)
    write_table(practices, councils, f"{now:%Y-%m}")
    write_json(
        BUILT / "practices.json",
        {
            r["code"]: {
                **{
                    key: r[key] for key in ("code", "name", "address", "town", "postcode", "reason")
                },
                "council": councils.get(r["council"]),
                "page": r["nhs_page"] if r["active"] else None,
                "adults": r["adults"] and int(r["adults"]),
                "children": r["children"] and int(r["children"]),
                "adultsThen": r["adults_then"] and int(r["adults_then"]),
                "change": None if r["change"] is None else round(r["change"], 4),
                "adultsBy": [value and int(value) for value in r["adults_by_month"]],
                "childrenBy": [value and int(value) for value in r["children_by_month"]],
                "lastSeen": r["last_seen"] and f"{r['last_seen']:%Y-%m}",
                "under2s": under_2s(r),
                "work": None if r["work"] is None else round(r["work"]),
                "sharedWith": [code for code in r["group"] if code != r["code"]],
            }
            for r in practices
        },
    )
    write_json(
        BUILT / "councils.json",
        [
            {
                **councils[code],
                "practices": [r["code"] for r in sorted(found, key=lambda r: r["name"].lower())],
                "months": history.get(code, []),
            }
            for code, found in sorted(
                by_council.items(), key=lambda item: councils[item[0]]["name"]
            )
        ],
    )
    reissues = DATA / "reissues.csv"
    write_json(
        BUILT / "site.json",
        {
            "month": f"{now:%Y-%m}",
            "sixAgo": f"{add_months(now, -6):%Y-%m}",
            "since": f"{add_months(now, -MONTHS_BACK):%Y-%m}",
            "april": f"{now.year - (now.month < 4)}-04",
            "released": release,
            "practices": len(practices),
            "ranked": sum(r["reason"] is None for r in practices),
            "backtest": {k: backtest[k] for k in ("top", "nearest", "first", "last", "searches")},
            "ringFirst": backtest["top"] - backtest["nearest"] >= WINNING_BY,
            "csvBytes": CSV_FILE.stat().st_size,
            "checks": {
                "parts": parts,
                "total": total,
                "official": checks.official(con, released),
                "reissues": list(csv.DictReader(reissues.open())) if reissues.exists() else [],
            },
        },
    )
    lost = sum(1 for r in practices if not r["easting"])
    print(f"{len(practices):,} practices, {searchable:,} of them searchable")
    print(f"{lost} without a postcode we can place, {unplaced[1]} contracts without a practice")
