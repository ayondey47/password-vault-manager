import secrets
import string


def generate_password(length: int = 20, use_upper: bool = True, use_digits: bool = True,
                      use_symbols: bool = True) -> str:
    chars = string.ascii_lowercase
    required = [secrets.choice(string.ascii_lowercase)]

    if use_upper:
        chars += string.ascii_uppercase
        required.append(secrets.choice(string.ascii_uppercase))
    if use_digits:
        chars += string.digits
        required.append(secrets.choice(string.digits))
    if use_symbols:
        symbols = "!@#$%^&*()-_=+[]{}|;:,.<>?"
        chars += symbols
        required.append(secrets.choice(symbols))

    remaining = length - len(required)
    password_chars = required + [secrets.choice(chars) for _ in range(remaining)]
    secrets.SystemRandom().shuffle(password_chars)
    return "".join(password_chars)


def password_strength(password: str) -> tuple[str, int]:
    score = 0
    if len(password) >= 12:
        score += 1
    if len(password) >= 16:
        score += 1
    if any(c.isupper() for c in password):
        score += 1
    if any(c.islower() for c in password):
        score += 1
    if any(c.isdigit() for c in password):
        score += 1
    if any(c in "!@#$%^&*()-_=+[]{}|;:,.<>?" for c in password):
        score += 1

    if score <= 2:
        return "Weak", score
    if score <= 4:
        return "Moderate", score
    return "Strong", score
