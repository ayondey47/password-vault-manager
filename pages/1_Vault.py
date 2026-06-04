import sys
import os

import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database import get_all_entries, search_entries, delete_entry, touch_entry, CATEGORIES
from src.crypto import decrypt

st.set_page_config(page_title="Vault — Password Manager", page_icon="🗄️", layout="wide")

if not st.session_state.get("unlocked"):
    st.warning("Vault is locked. Return to the **Home** page to unlock.")
    st.stop()

fernet = st.session_state["fernet"]

st.title("🗄️ Vault")

col_search, col_cat = st.columns([5, 3])
with col_search:
    query = st.text_input("Search", placeholder="Search by title, username, or URL...")
with col_cat:
    cat_filter = st.selectbox("Category", ["All"] + CATEGORIES)

if query:
    entries = search_entries(query)
else:
    entries = get_all_entries()

if cat_filter != "All":
    entries = [e for e in entries if e["category"] == cat_filter]

st.caption(f"{len(entries)} entr{'y' if len(entries)==1 else 'ies'} found")

if not entries:
    st.info("No entries found. Go to **2 Add/Edit** to add passwords.")
    st.stop()

for entry in entries:
    with st.expander(f"**{entry['title']}** — {entry['username']} ({entry['category']})"):
        col1, col2 = st.columns([6, 2])
        with col1:
            st.markdown(f"**Username:** `{entry['username']}`")
            if entry.get("url"):
                st.markdown(f"**URL:** {entry['url']}")

            show_pw = st.checkbox("Reveal Password", key=f"show_{entry['id']}")
            if show_pw:
                try:
                    plain = decrypt(entry["password_enc"], fernet)
                    st.code(plain, language=None)
                    touch_entry(entry["id"])
                except Exception:
                    st.error("Failed to decrypt. Vault may have been re-keyed.")

            if entry.get("notes_enc"):
                try:
                    notes = decrypt(entry["notes_enc"], fernet)
                    if notes:
                        st.markdown(f"**Notes:** {notes}")
                except Exception:
                    pass

            st.caption(f"Created: {entry['created_at'][:10]} | Updated: {entry['updated_at'][:10]}")

        with col2:
            if st.button("Delete", key=f"del_{entry['id']}", type="secondary"):
                delete_entry(entry["id"])
                st.success("Entry deleted.")
                st.rerun()
