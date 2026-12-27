"""The NHS directory shouts everything, so this turns it back into something you'd read."""

import re

LOWER = {"and", "at", "by", "de", "for", "in", "la", "le", "next", "of", "on", "the", "to"}
LOWER |= {"under", "upon"}
UPPER = {"ADP", "IDH", "NHS", "OOH", "UK"}
SPOKEN = {"DR", "DRS", "MR", "MRS", "MS", "ST", "RD", "LTD", "NTH", "STH", "CTR"}
STARTS = re.compile(r"(\d[A-Z]?|,)$")
STREET = re.compile(
    r"\b(road|street|lane|avenue|drive|close|way|parade|square|place|terrace|hill|crescent"
    r"|court|row|walk|gardens|green|grove|mews|broadway|rd|st|gate|market|precinct|centre)\b",
    re.IGNORECASE,
)
GENERIC = re.compile(
    r"(the )?((family |nhs )?dental (surgery|practice|clinic|department|dept\.?|centre|care"
    r"|surgeon|surgeons|unit|suite|access centre)|surgery|dentist)|(unit )?[\d /&-]+[a-z]?"
    r"|(ground|first|second|1st|2nd) floor",
    re.IGNORECASE,
)
DENTAL = re.compile(r"dent|surg|clinic|practice|smile|tooth|teeth|ortho", re.IGNORECASE)
ADDRESS = re.compile(r"\d.*|.*\b(road|street|lane|avenue|drive|place|square|way)", re.IGNORECASE)


def word(text: str, starts: bool) -> str:
    bare = text.strip("().,&'")
    if bare == "MYDENTIST" or re.fullmatch(r"\d+(ST|ND|RD|TH)", bare):
        return text.lower()
    if bare.lower() in LOWER and not starts:
        return text.lower()
    initials = len(bare) > 1 and bare.isalpha() and not re.search("[AEIOUY]", bare)
    if bare in UPPER or (initials and bare not in SPOKEN) or re.search(r"\d[A-Z]{0,2}$", bare):
        return re.sub("[A-Z]{4,}", lambda part: part[0].capitalize(), text)
    if re.fullmatch(r"MC[A-Z]{3,}", bare):
        return text.replace(bare, f"Mc{bare[2:].capitalize()}")
    return re.sub(r"[A-Z]+('S\b)?", lambda part: part[0].capitalize(), text)


def title(text: str) -> str:
    """30A HIGH STREET, ST. JOHN'S-ON-SEA to 30A High Street, St. John's-on-Sea."""
    parts = re.split(r"([ /-]+)", " ".join(text.upper().split()).strip(" ,"))
    return "".join(
        part if index % 2 else word(part, index == 0 or bool(STARTS.search(parts[index - 2])))
        for index, part in enumerate(parts)
    )


def lines(practice: dict, upto: int) -> list[str]:
    found = (title(practice[f"line{number}"] or "") for number in range(1, upto + 1))
    return list(dict.fromkeys(filter(None, found)))


def address(practice: dict) -> str:
    return ", ".join(lines(practice, upto=4))


def name(practice: dict) -> str:
    """The practice's name, with its street when it's only called Dental Surgery."""
    plain = " ".join(re.sub(r"[()\[\]]", " ", practice["name"]).split())
    where = lines(practice, upto=3)
    if GENERIC.fullmatch(plain) and where:
        kind = re.sub("^the ", "", plain, flags=re.I).capitalize()
        street = next(filter(STREET.search, where), where[0])
        return f"{kind if DENTAL.search(kind) and ' ' in kind else 'Dental surgery'}, {street}"
    if ADDRESS.fullmatch(plain) and not DENTAL.search(plain):
        return f"Dental surgery, {title(plain)}"
    return title(plain)
