import csv
from datetime import date
from http.client import IncompleteRead
from io import BytesIO

import pytest

from dentists import checks, sources, update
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


def test_two_months_at_once_both_get_checked(tmp_path, monkeypatch):
    files = {f"{update.MONTH_FILE}{month}": {"hash": month} for month in ("202608", "202609")}

    def download(file):
        row = {**ROW, "YEAR_MONTH": file["hash"], "ADULT_24M_COUNT": "9000"}
        return "\n".join([",".join(row), ",".join(row.values())]).encode()

    monkeypatch.setattr(update, "MONTHLY", tmp_path)
    monkeypatch.setattr(update.sources, "files", lambda *_: files)
    monkeypatch.setattr(update.sources, "download", download)
    (tmp_path / "202607.csv").write_text("contract,postcode,adults,children\n1,LS1 1AA,1000,300\n")
    with pytest.raises(checks.Failed, match="202608 file has 9,000 adults"):
        update.update_months({}, False, {f"{update.MONTH_FILE}202607": "july"}, date(2026, 12, 15))


def test_tries_again_when_a_download_is_cut_off(monkeypatch):
    replies = [IncompleteRead(b"half"), BytesIO(b"all of it")]

    def urlopen(*_, **__):
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply

    monkeypatch.setattr(sources, "urlopen", urlopen)
    monkeypatch.setattr(sources.time, "sleep", lambda _: None)
    assert sources.fetch("https://example.com") == b"all of it"


def test_stops_if_the_list_of_files_is_empty():
    with pytest.raises(checks.Failed, match="no monthly files"):
        update.update_months({"resources": []}, False, {}, date(2026, 12, 15))


def test_the_copyright_line_gets_its_new_year(tmp_path, monkeypatch):
    readme = tmp_path / "README.md"
    readme.write_text("NHSBSA Copyright 2023-2026. The figures are NHSBSA's")
    monkeypatch.setattr(update, "CREDITED", [readme])
    update.update_credit(checks.credit("&ldquo;NHSBSA Copyright 2023-2027&rdquo; Failure to do so"))
    assert readme.read_text() == "NHSBSA Copyright 2023-2027. The figures are NHSBSA's"


def test_stops_if_the_copyright_line_is_reworded():
    with pytest.raises(checks.Failed, match="copyright line"):
        checks.credit("Information you receive which is not subject to NHSBSA Copyright")


def test_the_copyright_line_is_still_where_it_gets_updated():
    assert all(checks.credit(path.read_text()) for path in update.CREDITED)


def test_january_comes_after_december():
    assert [month_before(month) for month in ("202601", "202610")] == ["202512", "202609"]


@pytest.mark.skipif((DATA / "reissues.csv").exists(), reason="NHSBSA has changed a file since")
def test_september_2026_still_has_everybody_in_it():
    with (MONTHLY / "202609.csv").open() as file:
        assert sum(int(row["adults"]) for row in csv.DictReader(file)) == 17_802_409
