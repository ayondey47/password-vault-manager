import sys
import os

import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database import add_entry, update_entry, get_all_entries, get_entry, CATEGORIES
from src.crypto import encrypt, decrypt
from src.generator import generate_password, password_strength

st.set_page_config(page_title="Add/Edit — Password Manager", page_icon="✏️", layout="wide")

if not st.session_state.get("unlocked"):
    st.warning("Vault is locked. Return to **Home** to unlock.")
    st.stop()

fernet = st.session_state["fernet"]

st.title("✏️ Add / Edit Entry")

tab_add, tab_edit = st.tabs(["Add New Entry", "Edit Existing Entry"])

# ── ADD ───────────────────────────────────────────────────────────────────────
with tab_add:
    with st.form("add_entry_form"):
        c1, c2 = st.columns(2)
        with c1:
            title = st.text_input("Title *", placeholder="e.g. GitHub")
            username = st.text_input("Username / Email *", placeholder="user@example.com")
            category = st.selectbox("Category", CATEGORIES)
        with c2:
            password = st.text_input("Password *", type="password", placeholder="Enter or generate below")
            url = st.text_input("URL", placeholder="https://github.com")
            notes = st.text_area("Notes", height=80)

        add_submitted = st.form_submit_button("Save Entry", type="primary")

    if add_submitted:
        if not title.strip() or not username.strip() or not password:
            st.error("Title, username, and password are required.")
        else:
            strength, _ = password_strength(password)
            if strength == "Weak":
                st.warning("Password is weak — consider using the Generator tab.")

            pw_enc = encrypt(password, fernet)
            notes_enc = encrypt(notes, fernet) if notes else ""
            add_entry(title.strip(), username.strip(), pw_enc, url.strip(), category, notes_enc)
            st.success(f"Entry **{title}** saved.")

    st.markdown("---")
    st.subheader("Quick Password Generator")
    with st.form("gen_form"):
        gen_len = st.slider("Length", 12, 64, 20)
        gc1, gc2, gc3 = st.columns(3)
        with gc1:
            use_upper = st.checkbox("Uppercase", value=True)
        with gc2:
            use_digits = st.checkbox("Digits", value=True)
        with gc3:
            use_symbols = st.checkbox("Symbols", value=True)
        gen_btn = st.form_submit_button("Generate")

    if gen_btn:
        pw = generate_password(gen_len, use_upper, use_digits, use_symbols)
        strength, score = password_strength(pw)
        st.code(pw, language=None)
        color = {"Strong": "🟢", "Moderate": "🟡", "Weak": "🔴"}.get(strength, "⚪")
        st.markdown(f"{color} Strength: **{strength}** ({score}/6)")


# ── EDIT ──────────────────────────────────────────────────────────────────────
with tab_edit:
    entries = get_all_entries()
    if not entries:
        st.info("No entries to edit yet.")
    else:
        selected_id = st.selectbox(
            "Select entry to edit",
            [e["id"] for e in entries],
            format_func=lambda eid: next(f"{e['title']} ({e['username']})" for e in entries if e["id"] == eid),
        )
        entry = get_entry(selected_id)
        if entry:
            try:
                current_pw = decrypt(entry["password_enc"], fernet)
                current_notes = decrypt(entry["notes_enc"], fernet) if entry["notes_enc"] else ""
            except Exception:
                st.error("Could not decrypt entry.")
                st.stop()

            with st.form("edit_entry_form"):
                ec1, ec2 = st.columns(2)
                with ec1:
                    e_title = st.text_input("Title", value=entry["title"])
                    e_username = st.text_input("Username", value=entry["username"])
                    e_category = st.selectbox("Category", CATEGORIES,
                                              index=CATEGORIES.index(entry["category"]) if entry["category"] in CATEGORIES else 0)
                with ec2:
                    e_password = st.text_input("Password", type="password", value=current_pw)
                    e_url = st.text_input("URL", value=entry["url"] or "")
                    e_notes = st.text_area("Notes", value=current_notes, height=80)

                save = st.form_submit_button("Save Changes", type="primary")

            if save:
                pw_enc = encrypt(e_password, fernet)
                notes_enc = encrypt(e_notes, fernet) if e_notes else ""
                update_entry(entry["id"], e_title.strip(), e_username.strip(),
                             pw_enc, e_url.strip(), e_category, notes_enc)
                st.success("Entry updated.")
                st.rerun()
