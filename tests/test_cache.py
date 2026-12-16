
from backend.app.cache.engine import QueryCache


def test_cache_set_and_get():
    cache = QueryCache()

    cache.set("query1", {"result": "NEXORA"})

    assert cache.get("query1") == {"result": "NEXORA"}


def test_missing_cache_key():
    cache = QueryCache()

    assert cache.get("missing") is None


def test_cache_clear():
    cache = QueryCache()

    cache.set("query1", "data")
    cache.clear()

    assert cache.get("query1") is None


def test_cache_max_entries():
    cache = QueryCache(max_entries=2)

    cache.set("first", 1)
    cache.set("second", 2)
    cache.set("third", 3)

    assert cache.get("first") is None
    assert cache.get("third") == 3


def test_cache_stats():
    cache = QueryCache(max_entries=10)

    cache.set("query1", "data")

    stats = cache.get_stats()

    assert stats["entries"] == 1
    assert stats["max_entries"] == 10
    assert stats["ttl_seconds"] == 300
