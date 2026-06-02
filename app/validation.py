import re

_LICENSE_RE = re.compile(r"^[A-Za-z0-9\-]{3,20}$")

_US_STATES = {
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA",
    "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD",
    "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ",
    "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC",
    "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY",
    "DC",
}


def validate_npi(npi: str) -> bool:
    """CMS NPI Luhn check: prepend 80840, run standard Luhn on 15-digit string."""
    if not npi.isdigit() or len(npi) != 10:
        return False
    number = "80840" + npi
    total = 0
    for i, digit in enumerate(reversed(number)):
        n = int(digit)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def validate_license_number(license_number: str) -> bool:
    return bool(_LICENSE_RE.match(license_number))


def validate_state(state: str) -> bool:
    return state in _US_STATES
