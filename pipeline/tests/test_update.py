import csv

import pytest

from dentists import checks
from dentists.paths import DATA, MONTHLY
from dentists.update import month_before, tidy

ROW = {
    "YEAR_MONTH": "202609",
    "CONTRACT_NUMBER": "0012340001",
    "PROVIDER_NAME": "DR A PERSON",
    "LATEST_PPC_ADDRESS_POSTCODE": "ls1 1aa ",
    "ADULT_24M_COUNT": "1200",
    "CHILD_12M_COUNT": "300",
    "UDA_PERF_TARGET": "5000",
    "UDA_DELIVERED": "2500.4",
    "BAND_1_DELIVERED": "10",
    "BAND_UNSCHEDULED_DELIVERED": "4",
}


def tidied(folder, row: dict) -> dict:
    raw, out = folder / "raw.csv", folder / "202609.csv"
    with raw.open("w", newline="") as file:
        writer = csv.DictWriter(file, row)
        writer.writeheader()
        writer.writerow(row)
    tidy(raw, out)
    return next(csv.DictReader(out.open()))


def test_keeps_the_figures_and_not_the_dentist(tmp_path):
    row = tidied(tmp_path, ROW)
    assert row == {
        "contract": "0012340001",
        "postcode": "LS1 1AA",
        "adults": "1200",
        "children": "300",
        "target": "5000",
        "delivered": "2500",
        "courses": "14",
        "urgent": "4",
        "referral": "0",
    }


@pytest.mark.parametrize(
    ("provider", "referral"),
    [
        ("LEEDS COMMUNITY HEALTHCARE NHS TRUST", "1"),
        ("SOMEWHERE FOUNDATION TRUST", "1"),
        ("COMMUNITY DENTAL SERVICES CIC", "1"),
        ("COMMUNITY DENTAL CENTRES LTD", "0"),
    ],
)
def test_spots_who_needs_a_referral(tmp_path, provider, referral):
    assert tidied(tmp_path, {**ROW, "PROVIDER_NAME": provider})["referral"] == referral


def test_knows_a_columns_old_name(tmp_path):
    row = dict(ROW)
    row["BAND_URGENT_DELIVERED"] = row.pop("BAND_UNSCHEDULED_DELIVERED")
    assert tidied(tmp_path, row)["urgent"] == "4"


def test_stops_when_a_column_goes_missing(tmp_path):
    with pytest.raises(checks.Failed, match="no adults column"):
        tidied(tmp_path, {key: value for key, value in ROW.items() if key != "ADULT_24M_COUNT"})


def test_stops_at_the_wrong_month(tmp_path):
    with pytest.raises(checks.Failed, match="202608"):
        tidied(tmp_path, {**ROW, "YEAR_MONTH": "202608"})


def test_january_comes_after_december():
    assert [month_before(month) for month in ("202601", "202610")] == ["202512", "202609"]


@pytest.mark.skipif((DATA / "reissues.csv").exists(), reason="NHSBSA has changed a file since")
def test_september_2026_still_has_everybody_in_it():
    with (MONTHLY / "202609.csv").open() as file:
        assert sum(int(row["adults"]) for row in csv.DictReader(file)) == 17_802_409
