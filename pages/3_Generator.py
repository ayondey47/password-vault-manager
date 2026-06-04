import sys
import os

import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.generator import generate_password, password_strength

st.set_page_config(page_title="Generator — Password Manager", page_icon="⚙️", layout="centered")
st.title("⚙️ Password Generator")

col1, col2 = st.columns([4, 6])

with col1:
    st.subheader("Options")
    length = st.slider("Password Length", min_value=8, max_value=128, value=20, step=1)
    use_upper = st.checkbox("Uppercase letters (A-Z)", value=True)
    use_digits = st.checkbox("Digits (0-9)", value=True)
    use_symbols = st.checkbox("Symbols (!@#$...)", value=True)

    n_passwords = st.slider("Generate N passwords", 1, 10, 1)
    generate = st.button("Generate", type="primary", use_container_width=True)

with col2:
    st.subheader("Generated Passwords")

    if generate:
        passwords = [generate_password(length, use_upper, use_digits, use_symbols)
                     for _ in range(n_passwords)]
        st.session_state["generated_passwords"] = passwords

    passwords = st.session_state.get("generated_passwords", [])
    if passwords:
        for pw in passwords:
            strength, score = password_strength(pw)
            color = {"Strong": "🟢", "Moderate": "🟡", "Weak": "🔴"}.get(strength, "⚪")
            st.code(pw, language=None)
            st.caption(f"{color} {strength} ({score}/6 criteria)")
    else:
        st.info("Click **Generate** to create passwords.")

st.markdown("---")
st.subheader("Password Strength Checker")
check_pw = st.text_input("Enter a password to check", type="password")
if check_pw:
    strength, score = password_strength(check_pw)
    color = {"Strong": "#2ecc71", "Moderate": "#f39c12", "Weak": "#e74c3c"}.get(strength, "#95a5a6")
    st.markdown(
        f"<div style='padding:12px;border-radius:8px;background:{color};color:white'>"
        f"<b>Strength: {strength}</b> — {score}/6 criteria met"
        f"</div>",
        unsafe_allow_html=True,
    )
    st.markdown("")
    criteria = [
        ("At least 12 characters", len(check_pw) >= 12),
        ("At least 16 characters", len(check_pw) >= 16),
        ("Contains uppercase", any(c.isupper() for c in check_pw)),
        ("Contains lowercase", any(c.islower() for c in check_pw)),
        ("Contains digit", any(c.isdigit() for c in check_pw)),
        ("Contains symbol", any(c in "!@#$%^&*()-_=+[]{}|;:,.<>?" for c in check_pw)),
    ]
    for label, passed in criteria:
        st.markdown(f"{'✅' if passed else '❌'} {label}")
