
from backend.app.database.engine import DatabaseManager


def test_database_initialization(tmp_path, monkeypatch):
    import backend.app.database.engine as database_module

    test_db = tmp_path / "test_nexora.db"

    monkeypatch.setattr(
        database_module,
        "DATABASE_PATH",
        test_db
    )

    database = DatabaseManager()

    assert test_db.exists()


def test_save_and_get_search_history(tmp_path, monkeypatch):
    import backend.app.database.engine as database_module

    test_db = tmp_path / "test_history.db"

    monkeypatch.setattr(
        database_module,
        "DATABASE_PATH",
        test_db
    )

    database = DatabaseManager()

    database.save_search(
        "What are NEXORA features?",
        3,
        False
    )

    history = database.get_search_history()

    assert len(history) == 1
    assert history[0]["query"] == "What are NEXORA features?"
    assert history[0]["result_count"] == 3


def test_save_system_log(tmp_path, monkeypatch):
    import backend.app.database.engine as database_module

    test_db = tmp_path / "test_logs.db"

    monkeypatch.setattr(
        database_module,
        "DATABASE_PATH",
        test_db
    )

    database = DatabaseManager()

    database.save_log(
        "test_event",
        "Testing NEXORA database"
    )

    stats = database.get_database_stats()

    assert stats["system_log_entries"] == 1


def test_cache_hit_storage(tmp_path, monkeypatch):
    import backend.app.database.engine as database_module

    test_db = tmp_path / "test_cache.db"

    monkeypatch.setattr(
        database_module,
        "DATABASE_PATH",
        test_db
    )

    database = DatabaseManager()

    database.save_search("NEXORA search", 2, True)

    history = database.get_search_history()

    assert history[0]["cache_hit"] == 1
