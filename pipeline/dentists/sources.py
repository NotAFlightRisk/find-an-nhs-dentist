"""Every download the site needs, and nothing else."""

import hashlib
import json
import time
from http.client import IncompleteRead
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

NHSBSA = "https://opendata.nhsbsa.net/api/3/action"
DIRECTORY = "https://www.odsdatasearchandexport.nhs.uk/api/getReport?report=egdpprac"
NHS_PAGES = "https://www.nhs.uk/sitemap-profiles-dentist.xml"
CODE_POINT = (
    "https://api.os.uk/downloads/v1/products/CodePointOpen/downloads?area=GB&format=CSV&redirect"
)


def fetch(url: str, tries: int = 4) -> bytes:
    request = Request(url, headers={"User-Agent": "dentist.peng.ly"})
    for attempt in range(1, tries + 1):
        try:
            with urlopen(request, timeout=300) as response:
                return response.read()
        except (URLError, IncompleteRead, TimeoutError, ConnectionError):
            if attempt == tries:
                raise
            time.sleep(10 * attempt)
    raise AssertionError("unreachable")


def dataset(package: str) -> dict:
    return json.loads(fetch(f"{NHSBSA}/package_show?id={package}"))["result"]


def files(package: dict, prefix: str) -> dict[str, dict]:
    """Every file in a dataset by name, since NHSBSA sometimes gives them new ids."""
    return {file["name"]: file for file in package["resources"] if file["name"].startswith(prefix)}


def download(file: dict) -> bytes:
    body = fetch(file["url"])
    if hashlib.sha256(body).hexdigest() != file["hash"]:
        raise ValueError(f"{file['name']} doesn't match the hash NHSBSA lists for it")
    return body


def query(file: dict, sql: str) -> list[dict]:
    """Run SQL on one of NHSBSA's files, written as {table}."""
    params = urlencode(
        {"resource_id": file["id"], "sql": sql.replace("{table}", f"`{file['id']}`")}
    )
    result = json.loads(fetch(f"{NHSBSA}/datastore_search_sql?{params}"))["result"]
    return result.get("result", result)["records"]
