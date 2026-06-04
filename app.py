import sys
import os
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.database import init_db, vault_initialized, get_vault_meta, setup_vault
from src.crypto import generate_salt, make_verifier, verify_master_password

st.set_page_config(
    page_title="Password Vault",
    page_icon="🔐",
    layout="centered",
    initial_sidebar_state="expanded",
)

init_db()


def unlock_vault(master_password: str) -> bool:
    if not vault_initialized():
        return False
    meta = get_vault_meta()
    salt = bytes.fromhex(meta["salt"])
    return verify_master_password(master_password, salt, meta["verifier"])


# ── Session state setup ───────────────────────────────────────────────────────
if "unlocked" not in st.session_state:
    st.session_state["unlocked"] = False
if "fernet" not in st.session_state:
    st.session_state["fernet"] = None


# ── Gate: Setup or Unlock ─────────────────────────────────────────────────────
if not st.session_state["unlocked"]:
    st.title("🔐 Password Vault Manager")

    if not vault_initialized():
        st.subheader("Set Up Your Vault")
        st.info("Create a strong master password. It cannot be recovered if lost.")
        with st.form("setup_form"):
            pw1 = st.text_input("Master Password", type="password")
            pw2 = st.text_input("Confirm Password", type="password")
            submitted = st.form_submit_button("Create Vault", type="primary")
        if submitted:
            if not pw1:
                st.error("Password cannot be empty.")
            elif pw1 != pw2:
                st.error("Passwords do not match.")
            elif len(pw1) < 8:
                st.error("Password must be at least 8 characters.")
            else:
                salt = generate_salt()
                verifier = make_verifier(pw1, salt)
                setup_vault(salt.hex(), verifier)
                st.success("Vault created. Please unlock below.")
                st.rerun()
    else:
        st.subheader("Unlock Your Vault")
        with st.form("unlock_form"):
            master_pw = st.text_input("Master Password", type="password")
            unlock_btn = st.form_submit_button("Unlock", type="primary")
        if unlock_btn:
            if unlock_vault(master_pw):
                from src.crypto import make_fernet
                meta = get_vault_meta()
                salt = bytes.fromhex(meta["salt"])
                st.session_state["unlocked"] = True
                st.session_state["fernet"] = make_fernet(master_pw, salt)
                st.rerun()
            else:
                st.error("Incorrect master password.")
else:
    st.title("🔐 Password Vault")
    st.success("Vault unlocked. Use the sidebar to navigate.")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("**1 Vault**\nBrowse & search passwords")
    with col2:
        st.info("**2 Add/Edit**\nAdd or update entries")
    with col3:
        st.info("**3 Generator**\nGenerate strong passwords")

    st.markdown("---")
    if st.button("🔒 Lock Vault", type="secondary"):
        st.session_state["unlocked"] = False
        st.session_state["fernet"] = None
        st.rerun()
