import pytest
import string
from src.generator import generate_password, password_strength


class TestGeneratePassword:
    def test_returns_string(self):
        assert isinstance(generate_password(), str)

    def test_correct_length(self):
        for length in [12, 16, 20, 32]:
            assert len(generate_password(length)) == length

    def test_contains_lowercase(self):
        pw = generate_password(20, use_upper=False, use_digits=False, use_symbols=False)
        assert any(c.islower() for c in pw)

    def test_contains_uppercase_when_requested(self):
        results = [generate_password(20, use_upper=True) for _ in range(20)]
        assert any(any(c.isupper() for c in pw) for pw in results)

    def test_contains_digit_when_requested(self):
        results = [generate_password(20, use_digits=True) for _ in range(20)]
        assert any(any(c.isdigit() for c in pw) for pw in results)

    def test_contains_symbol_when_requested(self):
        symbols = "!@#$%^&*()-_=+[]{}|;:,.<>?"
        results = [generate_password(20, use_symbols=True) for _ in range(20)]
        assert any(any(c in symbols for c in pw) for pw in results)

    def test_no_uppercase_when_disabled(self):
        for _ in range(10):
            pw = generate_password(20, use_upper=False, use_digits=True, use_symbols=False)
            assert not any(c.isupper() for c in pw)

    def test_unique_passwords(self):
        passwords = [generate_password(20) for _ in range(10)]
        assert len(set(passwords)) == 10


class TestPasswordStrength:
    def test_short_password_weak(self):
        strength, _ = password_strength("abc")
        assert strength == "Weak"

    def test_long_complex_is_strong(self):
        strength, _ = password_strength("MyP@ssw0rd!Complex2024")
        assert strength == "Strong"

    def test_returns_tuple(self):
        result = password_strength("password")
        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_score_is_int(self):
        _, score = password_strength("MyPassword1!")
        assert isinstance(score, int)

    def test_all_lowercase_weak(self):
        strength, _ = password_strength("abcdefghijkl")
        assert strength in ("Weak", "Moderate")

    def test_moderate(self):
        strength, _ = password_strength("Abcdefgh1")
        assert strength in ("Moderate", "Strong")
