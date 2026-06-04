# Password Vault Manager v2

A local encrypted password manager built with Streamlit and AES-256-GCM encryption (via PBKDF2-HMAC-SHA256 key derivation). Passwords never touch disk in plain text.

## Features

- **AES-256 Encryption** — all passwords and notes encrypted with a master-password-derived key
- **PBKDF2-HMAC-SHA256** — 480,000 iterations key derivation (NIST recommended)
- **Master Password Gate** — vault locked on load, session-only unlock
- **Password Generator** — cryptographically secure, configurable length and character sets
- **Strength Checker** — 6-criterion scoring (length, uppercase, digits, symbols)
- **Search** — find entries by title, username, or URL
- **Categories** — organize by Social, Finance, Work, Shopping, Email, Developer

## Security Design

- Salt (32 bytes) stored in DB; master password never stored
- Verifier token allows password verification without storing it
- Fernet (AES-128-CBC + HMAC-SHA256) for entry encryption
- Vault auto-locks if session ends

## Workflow

| Page | Purpose |
|------|---------|
| Home | Setup/unlock vault |
| 1 Vault | Browse and search entries |
| 2 Add/Edit | Create or update entries |
| 3 Generator | Generate and test password strength |

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

You will be prompted to create a master password on first launch.

## Tech Stack

- Python 3.10+, Streamlit, cryptography, SQLite

## Tests

```bash
python -m pytest tests/ -v
```

40 tests across crypto, database, and generator modules.
