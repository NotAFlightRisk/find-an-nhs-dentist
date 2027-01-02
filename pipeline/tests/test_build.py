from datetime import date

from dentists import build


def fill_in(world) -> None:
    """The tables and columns that work_out needs, and the ranking doesn't."""
    world.con.execute("""
        CREATE TABLE practices AS
          SELECT *, code AS name, '' AS line1, '' AS line2, '' AS line3, '' AS line4,
            '' AS nhs_page FROM homes;
        CREATE TABLE postcodes AS
          SELECT postcode, 'council' AS council, 1 AS easting, 2 AS northing FROM homes;
        DROP TABLE homes;
        ALTER TABLE activity ADD COLUMN children INT DEFAULT 0;
        ALTER TABLE activity ADD COLUMN target INT DEFAULT 0;
        ALTER TABLE activity ADD COLUMN delivered INT DEFAULT 0;
        CREATE TABLE patients (contract VARCHAR, under_2s INT, hidden INT);
    """)


def test_council_history_excludes_shared_practices_only_while_they_share(world, monkeypatch):
    for code in ("A", "B", "C", "H"):
        world.practice(code, code)
    # B has an ordinary contract of its own, but for the last two months it
    # has also shared contract S with A. H is always hidden.
    world.contract("S", "A", lambda ago: 900 if ago < 2 else None, "A")
    world.contract("2", "B", lambda ago: 1000 - 10 * ago, "B")
    world.contract("3", "C", lambda ago: 1000 + 10 * ago, "C")
    world.contract("4", "H", lambda ago: 1000 - 10 * ago, "H")
    overrides = {"shared": {"S": {"practices": ["B"]}}, "hide": {"H": "hidden"}}
    monkeypatch.setattr(build, "override", overrides.__getitem__)
    fill_in(world)

    practices, history = build.work_out(world.con, date(2026, 9, 1), "2026-06-01")

    assert {r["code"] for r in practices if r["reason"] == "shared"} == {"A", "B"}
    assert [
        (m["practices"], m["rose"], m["fell"], m["up"], m["down"]) for m in history["council"]
    ] == [(2, 1, 1, 60, 60)] * 10 + [(1, 0, 1, 0, 60)] * 2


def test_hiding_a_practice_hides_everybody_it_shares_a_count_with(world, monkeypatch):
    for code in ("A", "B", "C"):
        world.practice(code, code)
    world.contract("S", "A", 900, "A")
    world.contract("2", "C", 1000, "C")
    overrides = {"shared": {"S": {"practices": ["B"]}}, "hide": {"B": "wrong"}}
    monkeypatch.setattr(build, "override", overrides.__getitem__)
    fill_in(world)

    practices, _ = build.work_out(world.con, date(2026, 9, 1), "2026-06-01")

    assert {r["code"]: (r["reason"], r["adults"]) for r in practices} == {
        "A": ("hidden", None),
        "B": ("hidden", None),
        "C": ("nopage", 1000),
    }
    left_out = "SELECT sum(adults) FROM ranked WHERE reason = 'hidden'"
    assert world.con.execute(left_out).fetchone()[0] == 900


def test_work_done_leaves_out_contracts_without_a_real_target(world, monkeypatch):
    for code in ("A", "B"):
        world.practice(code, code)
    world.contract("1", "A", 1000, "A")
    world.contract("2", "A", 1000, "A")
    overrides = {"shared": {"1": {"practices": ["B"]}}, "hide": {}}
    monkeypatch.setattr(build, "override", overrides.__getitem__)
    fill_in(world)
    world.con.execute("UPDATE activity SET delivered = 50, target = if(contract = '1', 600, 0)")

    practices, _ = build.work_out(world.con, date(2026, 9, 1), "2026-06-01")

    assert {(r["work"], r["target"], r["delivered"]) for r in practices} == {(50, 600, 600)}
