import pytest

from dentists.names import address, name

STREET = {"line1": "12A HIGH STREET", "line2": "", "line3": "ST. JOHN'S-ON-SEA", "line4": "LEEDS"}


@pytest.mark.parametrize(
    ("directory", "ours"),
    [
        ("RABY ROAD DENTAL CENTRE", "Raby Road Dental Centre"),
        ("DENTAL SURGERY", "Dental surgery, 12A High Street"),
        ("THE DENTAL PRACTICE", "Dental practice, 12A High Street"),
        ("UNIT 3", "Dental surgery, 12A High Street"),
        ("2ND FLOOR", "Dental surgery, 12A High Street"),
        ("36 QUEENS WAY", "Dental surgery, 36 Queens Way"),
        ("MYDENTIST, MCDONALD ROAD", "mydentist, McDonald Road"),
        ("ADP LEEDS", "ADP Leeds"),
    ],
)
def test_names_read_like_names(directory, ours):
    assert name({"name": directory, **STREET}) == ours


def test_addresses_stop_shouting():
    assert address(STREET) == "12A High Street, St. John's-on-Sea, Leeds"
