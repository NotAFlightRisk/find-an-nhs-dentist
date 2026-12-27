"""Loads data/ into DuckDB."""

import tempfile
import zipfile
from pathlib import Path

import duckdb
import yaml

from . import sources
from .paths import CODE_POINT, DATA, MONTHLY, OFFICIAL, OVERRIDES

CONTRACT = "types = {'contract': 'VARCHAR'}"


def override(name: str) -> dict:
    return yaml.safe_load((OVERRIDES / f"{name}.yml").read_text()) or {}


def load() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.execute("SET enable_progress_bar = false")
    con.execute(f"""
        CREATE TABLE activity AS
          SELECT strptime(parse_filename(filename, true), '%Y%m')::DATE AS month,
            * EXCLUDE (filename, postcode), coalesce(postcode, '') AS postcode
          FROM read_csv('{MONTHLY}/*.csv', filename = true, {CONTRACT});

        CREATE TABLE codes AS
          SELECT contract, code, postcode, date_trunc('month', first)::DATE AS first,
            date_trunc('month', last)::DATE AS last
          FROM read_csv('{OFFICIAL}/codes.csv', {CONTRACT});

        CREATE TABLE patients AS FROM read_csv('{OFFICIAL}/patients.csv', {CONTRACT});
        CREATE TABLE areas AS FROM read_csv('{OFFICIAL}/areas.csv');
        CREATE TABLE missing AS
          SELECT strptime(month, '%Y%m')::DATE AS month, contract, adults::INT AS adults
          FROM read_csv('{OFFICIAL}/missing.csv', all_varchar = true);

        CREATE TABLE practices AS
          SELECT * REPLACE (active = '1' AS active)
          FROM read_csv('{DATA}/practices.csv', all_varchar = true);
    """)
    load_postcodes(con)
    return con


def load_postcodes(con: duckdb.DuckDBPyConnection) -> None:
    """Every postcode in Great Britain, with the council it's in."""
    if not CODE_POINT.exists():
        CODE_POINT.parent.mkdir(parents=True, exist_ok=True)
        CODE_POINT.write_bytes(sources.fetch(sources.CODE_POINT))
    with tempfile.TemporaryDirectory() as folder:
        with zipfile.ZipFile(CODE_POINT) as archive:
            wanted = [name for name in archive.namelist() if name.startswith("Data/CSV/")]
            archive.extractall(folder, wanted)
        con.execute(f"""
            CREATE TABLE postcodes AS
            SELECT regexp_replace(replace(column0, ' ', ''), '(...)$', ' \\1') AS postcode,
              column2::INT AS easting, column3::INT AS northing, column8 AS council
            FROM read_csv('{Path(folder)}/Data/CSV/*.csv', header = false, all_varchar = true)
        """)
    for postcode, at in override("postcodes").items():
        con.execute("DELETE FROM postcodes WHERE postcode = ?", [postcode])
        con.execute(
            "INSERT INTO postcodes VALUES (?, ?, ?, ?)",
            [postcode, at["easting"], at["northing"], at["council"]],
        )
