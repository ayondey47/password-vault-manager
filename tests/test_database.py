import pytest
from pathlib import Path

from src.database import (
    init_db, vault_initialized, setup_vault, get_vault_meta,
    add_entry, get_all_entries, get_entry, update_entry, delete_entry,
    search_entries, touch_entry,
)


@pytest.fixture
def tmp_db(tmp_path):
    db_path = tmp_path / "test.db"
    init_db(db_path)
    return db_path


class TestVaultSetup:
    def test_not_initialized_by_default(self, tmp_db):
        assert not vault_initialized(tmp_db)

    def test_initialized_after_setup(self, tmp_db):
        setup_vault("deadbeef", "verifier_value", tmp_db)
        assert vault_initialized(tmp_db)

    def test_get_meta(self, tmp_db):
        setup_vault("saltvalue", "verifier", tmp_db)
        meta = get_vault_meta(tmp_db)
        assert meta["salt"] == "saltvalue"
        assert meta["verifier"] == "verifier"


class TestEntries:
    def test_add_and_get(self, tmp_db):
        add_entry("GitHub", "user@test.com", "enc_pw", "https://github.com", "Developer", "", tmp_db)
        entries = get_all_entries(tmp_db)
        assert len(entries) == 1
        assert entries[0]["title"] == "GitHub"

    def test_get_by_id(self, tmp_db):
        eid = add_entry("Slack", "user@test.com", "enc_pw", db_path=tmp_db)
        entry = get_entry(eid, tmp_db)
        assert entry is not None
        assert entry["title"] == "Slack"

    def test_get_nonexistent(self, tmp_db):
        assert get_entry(999, tmp_db) is None

    def test_update_entry(self, tmp_db):
        eid = add_entry("Old Title", "user", "pw", db_path=tmp_db)
        update_entry(eid, "New Title", "user2", "newpw", "", "Social", "", tmp_db)
        entry = get_entry(eid, tmp_db)
        assert entry["title"] == "New Title"
        assert entry["username"] == "user2"

    def test_delete_entry(self, tmp_db):
        eid = add_entry("ToDelete", "user", "pw", db_path=tmp_db)
        delete_entry(eid, tmp_db)
        assert get_entry(eid, tmp_db) is None

    def test_multiple_entries(self, tmp_db):
        add_entry("A", "a@a.com", "pw1", db_path=tmp_db)
        add_entry("B", "b@b.com", "pw2", db_path=tmp_db)
        add_entry("C", "c@c.com", "pw3", db_path=tmp_db)
        assert len(get_all_entries(tmp_db)) == 3

    def test_search_by_title(self, tmp_db):
        add_entry("GitHub", "user@test.com", "pw", db_path=tmp_db)
        add_entry("Gmail", "user@test.com", "pw", db_path=tmp_db)
        add_entry("Amazon", "user@test.com", "pw", db_path=tmp_db)
        results = search_entries("git", tmp_db)
        assert len(results) == 1
        assert results[0]["title"] == "GitHub"

    def test_search_by_username(self, tmp_db):
        add_entry("Site", "alice@example.com", "pw", db_path=tmp_db)
        results = search_entries("alice", tmp_db)
        assert len(results) == 1

    def test_touch_entry_updates_last_used(self, tmp_db):
        eid = add_entry("Test", "user", "pw", db_path=tmp_db)
        touch_entry(eid, tmp_db)
        entry = get_entry(eid, tmp_db)
        assert entry["last_used"] is not None
