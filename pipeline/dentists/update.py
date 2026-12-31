"""Pulls whatever NHSBSA has published since last time into data/."""

import csv
import json
import re
import tempfile
from datetime import date
from pathlib import Path

import duckdb

from . import checks, sources
from .paths import DATA, MONTHLY, OFFICIAL, ROOT

FIRST_MONTH = "202110"
MONTH_FILE = "UDA_CONTRACTOR_"
CONTRACTS_FILE = "SDC_DENTAL_PATIENTS_SEEN_INDIVIDUAL_CONTRACTS_"
COUNCILS_FILE = "SDC_GEO_DENTAL_PATIENTS_SEEN_CONTRACT_LOCATION_"

COLUMNS = {
    "month": ["YEAR_MONTH"],
    "contract": ["CONTRACT_NUMBER"],
    "provider": ["PROVIDER_NAME"],
    "postcode": ["LATEST_PPC_ADDRESS_POSTCODE"],
    "adults": ["ADULT_24M_COUNT"],
    "children": ["CHILD_12M_COUNT"],
    "target": ["UDA_PERF_TARGET"],
    "delivered": ["UDA_DELIVERED"],
    "urgent": ["BAND_UNSCHEDULED_DELIVERED", "BAND_URGENT_DELIVERED"],
}
CREDITED = [ROOT / ".github/README.md", ROOT / "src/lib/site.ts"]
REFERRAL = r"NHS.*TRUST|(FOUNDATION|COMMUNITY) TRUST|COMMUNITY DENTAL SERVICE|\bCIC\b"

CODES = """
SELECT contract, code, postcode, MIN(date) AS first, MAX(date) AS last FROM (
  SELECT *, SUM(changed) OVER (PARTITION BY contract ORDER BY date) AS stay FROM (
    SELECT *, IF(LAG(code || postcode) OVER (PARTITION BY contract ORDER BY date)
      = code || postcode, 0, 1) AS changed
    FROM (
      SELECT DISTINCT REPLACE(CONTRACTOR_TAG, '/', '') AS contract, PSEEN_END_DATE AS date,
        IFNULL(PRACTICE_CODE, '') AS code, IFNULL(PRACTICE_POSTCODE, '') AS postcode
      FROM {table}
    )
  )
) GROUP BY contract, code, postcode, stay ORDER BY contract, first
"""
PATIENTS = """
SELECT REPLACE(CONTRACTOR_TAG, '/', '') AS contract,
  IFNULL(SUM(IF(PATIENT_TYPE = 'Adult', PATIENTS_SEEN, 0)), 0) AS adults,
  IFNULL(SUM(IF(PATIENT_TYPE = 'Child', PATIENTS_SEEN, 0)), 0) AS children,
  IFNULL(SUM(IF(AGE_BAND IN ('0', '1'), PATIENTS_SEEN, 0)), 0) AS under_2s,
  COUNTIF(AGE_BAND IN ('0', '1') AND PATIENTS_SEEN IS NULL) AS hidden
FROM {table} WHERE PSEEN_END_DATE = '%s' GROUP BY contract ORDER BY contract
"""
ADULTS = """
SELECT REPLACE(CONTRACTOR_TAG, '/', '') AS contract, SUM(PATIENTS_SEEN) AS adults
FROM {table} WHERE PSEEN_END_DATE = '%s' AND PATIENT_TYPE = 'Adult'
GROUP BY contract HAVING adults > 0 ORDER BY contract
"""
AREAS = """
SELECT GEOGRAPHY_TYPE AS type, GEOGRAPHY_ONS_CODE AS code, GEOGRAPHY_NAME AS name,
  IFNULL(SUM(IF(PATIENT_TYPE = 'Adult', PATIENTS_SEEN, 0)), 0) AS adults,
  IFNULL(SUM(IF(PATIENT_TYPE = 'Child', PATIENTS_SEEN, 0)), 0) AS children
FROM {table} WHERE PSEEN_END_DATE = '%s' AND GEOGRAPHY_TYPE IN ('REGION', 'LOCAL_AUTHORITY')
GROUP BY type, code, name ORDER BY type DESC, code
"""


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(file, rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def month_before(month: str) -> str:
    return f"{int(month) - 1}" if month[4:] != "01" else f"{int(month[:4]) - 1}12"


def column(name: str, header: list[str]) -> str:
    found = next((alias for alias in COLUMNS[name] if alias in header), None)
    if not found:
        raise checks.Failed(f"there's no {name} column, looked for {' or '.join(COLUMNS[name])}")
    return f'"{found}"'


def tidy(source: Path, out: Path) -> None:
    """One month's file with just the columns we use, and no provider names."""
    con = duckdb.connect()
    con.execute("CREATE TABLE raw AS FROM read_csv(?, all_varchar = true)", [str(source)])
    header = [name for name, *_ in con.execute("DESCRIBE raw").fetchall()]
    bands = [f'"{name}"' for name in header if re.fullmatch(r"BAND_\w+_DELIVERED", name)]
    number = "coalesce(try_cast({} AS DOUBLE), 0)".format
    names = {name: column(name, header) for name in COLUMNS}

    months = con.execute(
        f"SELECT DISTINCT regexp_replace({names['month']}, '\\D', '', 'g') FROM raw"
    )
    checks.same_month(out.stem, [month for (month,) in months.fetchall()])

    out.parent.mkdir(parents=True, exist_ok=True)
    con.execute(f"""
        COPY (
          SELECT {names["contract"]} AS contract, upper(trim({names["postcode"]})) AS postcode,
            {number(names["adults"])}::INT AS adults, {number(names["children"])}::INT AS children,
            round({number(names["target"])})::INT AS target,
            round({number(names["delivered"])})::INT AS delivered,
            ({" + ".join(map(number, bands))})::INT AS courses,
            {number(names["urgent"])}::INT AS urgent,
            regexp_matches(upper({names["provider"]}), '{REFERRAL}')::INT AS referral
          FROM raw ORDER BY contract
        ) TO '{out}' (HEADER)
    """)


def update_months(dataset: dict, accept_reissues: bool, known: dict, today: date) -> dict:
    """Fetch any month that's new or has changed, and log the ones that were changed on us."""
    files = sources.files(dataset, MONTH_FILE)
    files = {name: files[name] for name in sorted(files) if name >= MONTH_FILE + FIRST_MONTH}
    checks.need(bool(files), "NHSBSA's list has no monthly files in it")
    newest = max((name for name in known if name.startswith(MONTH_FILE)), default=max(files))
    log = DATA / "reissues.csv"
    reissues = list(csv.DictReader(log.open())) if log.exists() else []

    for name, file in files.items():
        if known.get(name) == file["hash"]:
            continue
        month, new = name.removeprefix(MONTH_FILE), MONTHLY / f"{name.removeprefix(MONTH_FILE)}.csv"
        with tempfile.TemporaryDirectory() as folder:
            raw, tidied = Path(folder, "raw.csv"), Path(folder, f"{month}.csv")
            raw.write_text(sources.download(file).decode(errors="replace"))
            tidy(raw, tidied)
            before = MONTHLY / f"{month_before(month)}.csv"
            checks.month(tidied, before if name >= newest else None)
            if name in known:
                moved = checks.reissue(new, tidied, accept_reissues)
                named = f"{month[:4]}-{month[4:]}"
                reissues.append({"month": named, "noticed": today.isoformat(), "moved": moved})
            new.parent.mkdir(parents=True, exist_ok=True)
            new.write_bytes(tidied.read_bytes())
        print(f"{month} imported", flush=True)

    if reissues:
        write_csv(log, reissues)
    return {name: file["hash"] for name, file in files.items()}


def update_official(known: dict) -> dict:
    """The yearly release: who runs which practice, under-2s, and totals to check ours against."""
    files = sources.files(sources.dataset("dental-official-statistics"), "SDC_")
    contracts, councils = (
        files[max(name for name in files if name.startswith(prefix))]
        for prefix in (CONTRACTS_FILE, COUNCILS_FILE)
    )
    hashes = {file["name"]: file["hash"] for file in (contracts, councils)}
    if hashes.items() <= known.items():
        return hashes

    write_csv(OFFICIAL / "codes.csv", sources.query(contracts, CODES))
    dates = sources.query(contracts, "SELECT DISTINCT PSEEN_END_DATE AS date FROM {table}")
    dates = sorted(row["date"] for row in dates)
    write_csv(OFFICIAL / "patients.csv", sources.query(contracts, PATIENTS % dates[-1]))
    write_csv(OFFICIAL / "areas.csv", sources.query(councils, AREAS % dates[-1]))
    (OFFICIAL / "latest.json").write_text(json.dumps({"date": dates[-1]}) + "\n")

    # The monthly file drops contracts now and then, which would look like everyone had gone
    known, missing = set(), []
    for day in dates:
        month = day[:4] + day[5:7]
        ours = MONTHLY / f"{month}.csv"
        if ours.exists():
            with ours.open() as file:
                seen = {row["contract"] for row in csv.DictReader(file) if row["adults"] != "0"}
            rows = sources.query(contracts, ADULTS % day)
            missing += [{"month": month, **row} for row in rows if row["contract"] in known - seen]
            known |= seen
    write_csv(OFFICIAL / "missing.csv", missing)
    print(f"official release to {dates[-1]} imported", flush=True)
    return hashes


def update_practices() -> None:
    """Names and addresses from the NHS directory, and which ones have an NHS page."""
    pages = re.findall(
        r"<loc>(https://www\.nhs\.uk/[^<]*/(V\d+))</loc>", sources.fetch(sources.NHS_PAGES).decode()
    )
    links = {checks.practice_code(code): url for url, code in pages}
    with (OFFICIAL / "codes.csv").open() as file:
        used = {row["code"] for row in csv.DictReader(file)}
    directory = csv.reader(sources.fetch(sources.DIRECTORY).decode("utf-8-sig").splitlines())
    practices = {}
    for row in directory:
        code = checks.practice_code(row[0])
        if code in practices:
            raise checks.Failed(f"two practices in the directory come out as {code}")
        practices[code] = {
            "code": code,
            "name": row[1],
            **{f"line{number}": row[number + 3] for number in range(1, 6)},
            "postcode": row[9],
            "active": int(row[12] == "ACTIVE"),
            "nhs_page": links.get(code, ""),
        }
    kept = [row for code, row in sorted(practices.items()) if row["active"] or code in used]
    path = DATA / "practices.csv"
    with path.open() as file:
        checks.directory(kept, list(csv.DictReader(file)))
    write_csv(path, kept)


def update_credit(line: str) -> None:
    """NHSBSA's copyright line has the year in it, so ours has to keep up."""
    for path in CREDITED:
        path.write_text(re.sub(checks.CREDIT, line, path.read_text()))


def update(accept_reissues: bool = False) -> bool:
    path = DATA / "sources.json"
    known = json.loads(path.read_text()) if path.exists() else {}
    monthly = sources.dataset("english-contractor-monthly-general-dental-activity")
    credit = checks.credit(monthly["notes"])
    seen = update_months(monthly, accept_reissues, known, date.today()) | update_official(known)
    if seen == known:
        return False
    update_practices()
    update_credit(credit)
    path.write_text(json.dumps(seen, indent=2) + "\n")
    return True
