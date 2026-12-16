
from time import time


class QueryCache:

    def __init__(self, ttl_seconds=300, max_entries=100):
        self.cache = {}
        self.ttl_seconds = ttl_seconds
        self.max_entries = max_entries

    def get(self, key):
        entry = self.cache.get(key)

        if entry is None:
            return None

        value, created_at = entry

        if time() - created_at > self.ttl_seconds:
            del self.cache[key]
            return None

        return value

    def set(self, key, value):
        if key in self.cache:
            del self.cache[key]

        if len(self.cache) >= self.max_entries:
            oldest_key = min(
                self.cache,
                key=lambda item: self.cache[item][1]
            )
            del self.cache[oldest_key]

        self.cache[key] = (value, time())

    def clear(self):
        self.cache.clear()

    def get_stats(self):
        return {
            "entries": len(self.cache),
            "max_entries": self.max_entries,
            "ttl_seconds": self.ttl_seconds
        }


query_cache = QueryCache()
