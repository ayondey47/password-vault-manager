import pytest
from src.crypto import (
    generate_salt, derive_key, make_fernet, encrypt, decrypt,
    make_verifier, verify_master_password,
)
from cryptography.fernet import InvalidToken


class TestGenerateSalt:
    def test_returns_bytes(self):
        assert isinstance(generate_salt(), bytes)

    def test_length_32(self):
        assert len(generate_salt()) == 32

    def test_unique(self):
        assert generate_salt() != generate_salt()


class TestDeriveKey:
    def test_returns_bytes(self):
        salt = generate_salt()
        key = derive_key("password", salt)
        assert isinstance(key, bytes)

    def test_same_inputs_same_key(self):
        salt = generate_salt()
        k1 = derive_key("password", salt)
        k2 = derive_key("password", salt)
        assert k1 == k2

    def test_different_passwords_different_keys(self):
        salt = generate_salt()
        k1 = derive_key("password1", salt)
        k2 = derive_key("password2", salt)
        assert k1 != k2

    def test_different_salts_different_keys(self):
        k1 = derive_key("password", generate_salt())
        k2 = derive_key("password", generate_salt())
        assert k1 != k2


class TestEncryptDecrypt:
    def test_roundtrip(self):
        salt = generate_salt()
        f = make_fernet("master123", salt)
        plaintext = "my secret password"
        assert decrypt(encrypt(plaintext, f), f) == plaintext

    def test_encrypted_differs_from_plaintext(self):
        salt = generate_salt()
        f = make_fernet("master123", salt)
        plain = "my secret"
        assert encrypt(plain, f) != plain

    def test_wrong_key_raises(self):
        salt = generate_salt()
        f1 = make_fernet("password1", salt)
        f2 = make_fernet("password2", salt)
        ciphertext = encrypt("secret", f1)
        with pytest.raises(InvalidToken):
            decrypt(ciphertext, f2)

    def test_empty_string_roundtrip(self):
        salt = generate_salt()
        f = make_fernet("pass", salt)
        assert decrypt(encrypt("", f), f) == ""


class TestVerifyMasterPassword:
    def test_correct_password_returns_true(self):
        salt = generate_salt()
        verifier = make_verifier("correct_password", salt)
        assert verify_master_password("correct_password", salt, verifier)

    def test_wrong_password_returns_false(self):
        salt = generate_salt()
        verifier = make_verifier("correct_password", salt)
        assert not verify_master_password("wrong_password", salt, verifier)

    def test_empty_password_wrong_returns_false(self):
        salt = generate_salt()
        verifier = make_verifier("mypassword", salt)
        assert not verify_master_password("", salt, verifier)
