import pytest

HOME, AWAY = "LS1 1AA", "LS2 2BB"


def grew(ago: int) -> int:
    return 1100 if ago < 6 else 1000


def test_ranks_on_the_change_over_six_months(world):
    world.practice("V000001", HOME)
    world.contract("1", "V000001", grew, HOME)
    assert world.ranked() == {"V000001": (0.1, None)}


def test_adds_up_every_contract_a_practice_has(world):
    world.practice("V000001", HOME)
    world.contract("1", "V000001", grew, HOME)
    world.contract("2", "V000001", 1000, HOME)
    assert world.ranked()["V000001"] == (0.05, None)


@pytest.mark.parametrize(
    ("reason", "contract"),
    [
        ("small", {"adults": lambda ago: 900 if ago < 6 else 399}),
        ("shared", {"postcode": lambda ago: AWAY if ago == 10 else HOME}),
        ("moved", {"postcode": lambda ago: HOME if ago < 2 else AWAY}),
        ("elsewhere", {"postcode": AWAY}),
        ("referral", {"referral": 1}),
        ("urgent", {"urgent": 51}),
        ("gone", {"adults": lambda ago: 1000 if ago > 3 else None}),
    ],
)
def test_says_why_it_cant_rank_one(world, reason, contract):
    world.practice("V000001", HOME)
    world.contract("1", None, **{"adults": 1000, "postcode": HOME, **contract})
    world.con.execute(
        "INSERT INTO codes VALUES ('1','V000001',?,'2019-04-01','2026-06-01')", [HOME]
    )
    assert world.ranked()["V000001"][1] == reason


@pytest.mark.parametrize(
    "adults", [lambda ago: 500 if ago > 12 else None, lambda ago: 500 if ago < 3 else None]
)
def test_a_big_contract_coming_or_going_is_paperwork(world, adults):
    world.practice("V000001", HOME)
    world.contract("1", "V000001", 1000, HOME)
    world.contract("2", "V000001", adults, HOME)
    assert world.ranked()["V000001"] == (None, "contract")


def test_a_contract_with_no_code_goes_to_the_only_practice_there(world):
    world.practice("V000001", HOME)
    world.practice("V000002", HOME, active=False)
    world.contract("1", None, 1000, HOME)
    assert world.ranked()["V000001"] == (0, None)


def test_a_contract_with_two_places_it_could_be_goes_nowhere(world):
    world.practice("V000001", HOME)
    world.practice("V000002", HOME)
    world.contract("1", None, 1000, HOME)
    assert world.ranked() == {}


def test_overrides_can_say_a_contract_is_shared(world):
    world.practice("V000001", HOME)
    world.contract("1", "V000001", grew, HOME)
    assert world.ranked(also_shared=["1"])["V000001"] == (None, "shared")
