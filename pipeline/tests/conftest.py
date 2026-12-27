from datetime import date

import duckdb
import pytest

NOW = date(2026, 9, 1)


class World:
    """A small country with three years of made-up dentists in it."""

    def __init__(self) -> None:
        self.con = duckdb.connect()
        self.con.execute("""
            CREATE TABLE activity (month DATE, contract VARCHAR, adults INT, urgent INT,
              courses INT, referral INT, postcode VARCHAR);
            CREATE TABLE codes (contract VARCHAR, code VARCHAR, postcode VARCHAR,
              first DATE, last DATE);
            CREATE TABLE homes (code VARCHAR, postcode VARCHAR, active BOOLEAN);
        """)

    def practice(self, code: str, postcode: str, active: bool = True) -> None:
        self.con.execute("INSERT INTO homes VALUES (?, ?, ?)", [code, postcode, active])

    def contract(self, number, code, adults, postcode, urgent=0, referral=0) -> None:
        """Both adults and postcode can be a function of how many months ago it was."""
        for ago in range(36):
            count = adults(ago) if callable(adults) else adults
            if count is not None:
                place = postcode(ago) if callable(postcode) else postcode
                self.con.execute(
                    "INSERT INTO activity VALUES (?::DATE - to_months(?), ?, ?, ?, 100, ?, ?)",
                    [NOW, ago, number, count, urgent, referral, place],
                )
        if code:
            home = postcode(35) if callable(postcode) else postcode
            self.con.execute(
                "INSERT INTO codes VALUES (?, ?, ?, '2019-04-01', '2026-06-01')",
                [number, code, home],
            )

    def ranked(self, also_shared=()) -> dict[str, tuple]:
        from dentists.ranking import rank

        rank(self.con, NOW.isoformat(), "2026-06-01", also_shared)
        found = self.con.execute("SELECT code, round(change, 3), reason FROM ranked").fetchall()
        return {code: (change, reason) for code, change, reason in found}


@pytest.fixture
def world() -> World:
    return World()
