"""What has to be true before anything's published. Each of these stops the run if it isn't."""

import re
from pathlib import Path

import duckdb

CREDIT = r"NHSBSA Copyright 2023-\d{4}"


class Failed(Exception):
    """A check that didn't pass, worded for the issue it opens."""


def need(passed: bool, message: str) -> None:
    if not passed:
        raise Failed(message)


def credit(notes: str) -> str:
    """The copyright line that NHSBSA wants quoted next to its figures."""
    line = re.search(CREDIT, notes)
    need(bool(line), "NHSBSA has reworded the copyright line that we have to quote")
    return line[0]


def practice_code(code: str) -> str:
    """The six-digit form NHSBSA uses, as the directory drops a zero from the front."""
    need(bool(re.fullmatch(r"V\d{5,6}", code)), f"{code!r} isn't the shape of a practice code")
    return f"V{code[1:]:0>6}"


def same_month(expected: str, found: list[str]) -> None:
    need(found == [expected], f"the {expected} file has rows for {', '.join(found) or 'no month'}")


def month(file: Path, previous: Path | None) -> None:
    """The newest month should look a lot like the one before it."""
    size = "SELECT count(*), count(DISTINCT contract), sum(adults) FROM read_csv(?)"
    rows, contracts, adults = duckdb.execute(size, [str(file)]).fetchone()
    need(rows == contracts, f"{rows - contracts} contracts are in the {file.stem} file twice")
    if previous and previous.exists():
        rows_then, _, adults_then = duckdb.execute(size, [str(previous)]).fetchone()
        for what, now, then, most in (
            ("rows", rows, rows_then, 0.1),
            ("adults", adults, adults_then, 0.02),
        ):
            need(
                abs(now / then - 1) <= most,
                f"the {file.stem} file has {now:,} {what}, and the month before had {then:,}",
            )


def reissue(old: Path, new: Path, accepted: bool) -> int:
    """How many adults moved when NHSBSA swapped a month's file for another one."""
    moved, total = duckdb.execute(
        """
        SELECT sum(abs(coalesce(new.adults, 0) - coalesce(old.adults, 0)))::INT, sum(old.adults)
        FROM read_csv(?, types = {'contract': 'VARCHAR'}) old
        FULL JOIN read_csv(?, types = {'contract': 'VARCHAR'}) new USING (contract)
        """,
        [str(old), str(new)],
    ).fetchone()
    need(
        accepted or moved <= total * 0.01,
        f"the new {old.stem} file moves {moved:,} of {total:,} adults, so somebody needs to look",
    )
    return moved


def directory(practices: dict, links: dict) -> None:
    active = sum(row["active"] for row in practices.values())
    need(active > 8000, f"only {active:,} active practices in the NHS directory")
    need(len(links) > 5000, f"only {len(links):,} dentists on the NHS website's list")


def adds_up(parts: dict[str, int], total: int) -> None:
    need(
        sum(parts.values()) == total,
        f"{sum(parts.values()):,} adults placed, out of {total:,} in NHSBSA's file",
    )


def councils(without: int) -> None:
    """A brand new council is in Code-Point Open months before it's in the yearly release."""
    need(without <= 10, f"{without} practices are in a council the yearly release doesn't have")


def council_changes(by_council: dict, history: dict, month: str) -> None:
    """The latest council figures should add up to the changes shown in its table."""
    for council, practices in by_council.items():
        months = history.get(council, [])
        need(bool(months) and months[-1]["month"] == month, f"{council} has no figures for {month}")
        changes = [
            r["adults"] - r["adults_then"]
            for r in practices
            if r["reason"] not in ("hidden", "shared") and r["change"] is not None
        ]
        expected = {
            "practices": len(changes),
            "rose": sum(n > 0 for n in changes),
            "fell": sum(n < 0 for n in changes),
            "up": sum(n for n in changes if n > 0),
            "down": -sum(n for n in changes if n < 0),
        }
        for key, count in expected.items():
            found = months[-1][key]
            need(
                found == count,
                f"{council} {month}: {key} is {found}, its practice table gives {count}",
            )


def national(con: duckdb.DuckDBPyConnection) -> dict[str, list[int]]:
    """Every contract in the yearly release, added up, beside the total NHSBSA gives."""
    totals = {}
    for what in ("adults", "children"):
        ours, theirs = con.execute(f"""
            SELECT (SELECT sum({what}) FROM patients),
              (SELECT sum({what}) FROM areas WHERE type = 'REGION')
        """).fetchone()
        need(
            abs(ours / theirs - 1) <= 0.005,
            f"the yearly release's contracts add up to {ours:,} {what}, not {theirs:,}",
        )
        totals[what] = [ours, theirs]
    return totals


def official(con: duckdb.DuckDBPyConnection, released: str) -> dict:
    """The last month in both files, with contracts where they were at the end of the tax year."""
    march = f"{int(released[:4]) - (released[5:7] < '03')}-03-01"
    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE compared AS
        WITH known AS (
          SELECT contract, coalesce(arg_max(postcode, first) FILTER (first <= $march),
            arg_max(postcode, first)) AS postcode
          FROM codes GROUP BY contract
        ), monthly AS (SELECT contract, adults FROM activity WHERE month = $released)
        SELECT patients.adults AS theirs, monthly.adults AS ours,
          coalesce(postcodes.council, home.council) AS council
        FROM patients LEFT JOIN monthly USING (contract) LEFT JOIN known USING (contract)
        LEFT JOIN postcodes ON postcodes.postcode = known.postcode
        LEFT JOIN placed USING (contract) LEFT JOIN practices USING (code)
        LEFT JOIN postcodes home ON home.postcode = practices.postcode
        """,
        {"released": released, "march": march},
    )
    within = con.execute("""
        SELECT avg((abs(ours / theirs - 1) <= 0.05)::INT) FROM compared
        WHERE theirs >= 100 AND ours IS NOT NULL
    """).fetchone()[0]
    need(within >= 0.95, f"only {within:.1%} of contracts are within 5% of the yearly release")

    totals = national(con)
    councils = con.execute("""
        SELECT avg((abs(coalesce(ours, 0) / areas.adults - 1) <= 0.005)::INT) FROM areas
        LEFT JOIN (SELECT council, sum(theirs) AS ours FROM compared GROUP BY council)
          ON council = code
        WHERE type = 'LOCAL_AUTHORITY' AND areas.adults > 0
    """).fetchone()[0]
    need(councils >= 0.9, f"only {councils:.1%} of councils are within 0.5% of NHSBSA's figures")

    monthly = con.execute(
        "SELECT sum(adults) FROM activity WHERE month = ?", [released]
    ).fetchone()[0]
    return {
        "month": released[:7],
        "within": round(100 * within, 1),
        "councils": round(100 * councils, 1),
        "lower": round(100 * (1 - monthly / totals["adults"][1]), 1),
        **totals,
    }
