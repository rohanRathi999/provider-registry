import pytest
from app.validation import validate_npi, validate_license_number, validate_state


class TestNPIValidation:
    def test_valid_npi(self):
        # NPI 1234567893 is a known-valid NPI per CMS Luhn spec
        assert validate_npi("1234567893") is True

    def test_invalid_npi_wrong_checksum(self):
        assert validate_npi("1234567890") is False

    def test_invalid_npi_not_10_digits(self):
        assert validate_npi("123456789") is False

    def test_invalid_npi_contains_letters(self):
        assert validate_npi("123456789A") is False

    def test_invalid_npi_too_long(self):
        assert validate_npi("12345678901") is False


class TestLicenseValidation:
    def test_valid_license_alphanumeric(self):
        assert validate_license_number("ML12345") is True

    def test_valid_license_with_hyphen(self):
        assert validate_license_number("ML-12345") is True

    def test_valid_license_min_length(self):
        assert validate_license_number("ABC") is True

    def test_valid_license_max_length(self):
        assert validate_license_number("A" * 20) is True

    def test_invalid_license_too_short(self):
        assert validate_license_number("AB") is False

    def test_invalid_license_too_long(self):
        assert validate_license_number("A" * 21) is False

    def test_invalid_license_special_chars(self):
        assert validate_license_number("ML@12345") is False

    def test_invalid_license_empty(self):
        assert validate_license_number("") is False


class TestStateValidation:
    def test_valid_state_ca(self):
        assert validate_state("CA") is True

    def test_valid_state_ny(self):
        assert validate_state("NY") is True

    def test_valid_state_dc(self):
        assert validate_state("DC") is True

    def test_invalid_state_lowercase(self):
        assert validate_state("ca") is False

    def test_invalid_state_fake_code(self):
        assert validate_state("ZZ") is False

    def test_invalid_state_too_long(self):
        assert validate_state("CAL") is False
