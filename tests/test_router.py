
from backend.app.router.engine import IntelligentRouter


def test_simple_query():
    router = IntelligentRouter()

    result = router.classify_query("Hi NEXORA")

    assert result == "simple"


def test_medium_query():
    router = IntelligentRouter()

    result = router.classify_query(
        "NEXORA checks CPU usage and RAM availability during normal "
        "platform operation while handling incoming user requests efficiently"
    )

    assert result == "medium"


def test_complex_query():
    router = IntelligentRouter()

    result = router.classify_query(
        "Analyze and compare the relationship between CPU and RAM usage"
    )

    assert result == "complex"


def test_complex_keyword_detection():
    router = IntelligentRouter()

    result = router.classify_query("Analyze system performance")

    assert result == "complex"


def test_long_query_detection():
    router = IntelligentRouter()

    query = " ".join(["NEXORA"] * 31)

    result = router.classify_query(query)

    assert result == "complex"
