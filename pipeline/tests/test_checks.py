from pathlib import Path

import duckdb
import pytest

from dentists import checks

FIXTURES = Path(__file__).parent / "fixtures"


def monthly(folder: Path, name: str, adults: list[int]) -> Path:
    file = folder / f"{name}.csv"
    rows = [f"{number},{count}" for number, count in enumerate(adults)]
    file.write_text("\n".join(["contract,adults", *rows]) + "\n")
    return file


@pytest.fixture
def march() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    for table, file in (("patients", "patients"), ("areas", "regions")):
        con.execute(f"CREATE TABLE {table} AS FROM read_csv('{FIXTURES}/{file}-2026-03.csv')")
    return con


def test_every_contract_adds_up_to_the_headline(march):
    totals = checks.national(march)
    assert [round(count / 1e6, 1) for count in totals["adults"]] == [18.8, 18.8]
    assert round(totals["children"][1] / 1e6, 2) == 7.17


def test_stops_if_contracts_go_missing(march):
    march.execute("DELETE FROM patients WHERE contract::VARCHAR LIKE '1%'")
    with pytest.raises(checks.Failed, match="add up to"):
        checks.national(march)


@pytest.mark.parametrize("code", ["V06244", "V006244"])
def test_practice_codes_get_their_zero_back(code):
    assert checks.practice_code(code) == "V006244"


@pytest.mark.parametrize("code", ["V6244", "V0062441", "G06244", ""])
def test_stops_at_a_code_it_doesnt_recognise(code):
    with pytest.raises(checks.Failed):
        checks.practice_code(code)


def test_a_month_can_move_a_bit(tmp_path):
    checks.month(monthly(tmp_path, "202609", [101] * 100), monthly(tmp_path, "202608", [100] * 100))


@pytest.mark.parametrize("adults", [[97] * 100, [120] * 85])
def test_stops_at_a_month_that_looks_nothing_like_the_last(tmp_path, adults):
    with pytest.raises(checks.Failed, match="month before"):
        checks.month(monthly(tmp_path, "202609", adults), monthly(tmp_path, "202608", [100] * 100))


def test_stops_at_a_contract_thats_in_twice(tmp_path):
    file = tmp_path / "202609.csv"
    file.write_text("contract,adults\n1,5\n1,5\n")
    with pytest.raises(checks.Failed, match="twice"):
        checks.month(file, None)


def test_a_big_correction_waits_for_a_person(tmp_path):
    old, new = monthly(tmp_path, "old", [100] * 10), monthly(tmp_path, "new", [100] * 9 + [111])
    with pytest.raises(checks.Failed, match="moves 11 of 1,000"):
        checks.reissue(old, new, accepted=False)
    assert checks.reissue(old, new, accepted=True) == 11


def test_stops_if_anybodys_been_lost():
    checks.adds_up({"practices": 90, "combined": 9, "unplaced": 1}, 100)
    with pytest.raises(checks.Failed):
        checks.adds_up({"practices": 90, "combined": 9, "unplaced": 0}, 100)


def test_council_totals_match_the_changes_shown_in_the_table():
    practices = [
        {"adults": 110, "adults_then": 100, "change": 0.1, "reason": None},
        {"adults": 90, "adults_then": 120, "change": -0.25, "reason": "referral"},
        {"adults": 100, "adults_then": 100, "change": 0, "reason": None},
        {"change": None, "reason": "shared"},
        {"change": None, "reason": "hidden"},
        {"change": None, "reason": "small"},
    ]
    latest = {"month": "2026-09", "practices": 3, "rose": 1, "fell": 1, "up": 10, "down": 30}
    checks.council_changes({"A": practices}, {"A": [latest]}, "2026-09")
    for key in ("practices", "rose", "fell", "up", "down"):
        with pytest.raises(checks.Failed, match=f"A 2026-09: {key}"):
            checks.council_changes({"A": practices}, {"A": [latest | {key: 0}]}, "2026-09")


def test_no_council_changes_is_not_the_same_as_a_missing_month():
    latest = {"month": "2026-09", "practices": 0, "rose": 0, "fell": 0, "up": 0, "down": 0}
    practices = {"A": [{"change": None, "reason": "shared"}]}
    checks.council_changes(practices, {"A": [latest]}, "2026-09")
    with pytest.raises(checks.Failed, match="A has no figures for 2026-10"):
        checks.council_changes(practices, {"A": [latest]}, "2026-10")
