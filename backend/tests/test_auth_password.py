from app.core.security import validate_password_strength


def test_password_strength_checks_complexity():
    assert validate_password_strength("short1A") is False
    assert validate_password_strength("alllowercase123") is False
    assert validate_password_strength("ALLUPPERCASE123") is False
    assert validate_password_strength("NoDigitsHere!") is False
    assert validate_password_strength("StrongPass1") is True
