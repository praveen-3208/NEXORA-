
from backend.app.verification.engine import answer_verifier


def test_empty_results():
    result = answer_verifier.verify(
        "What are the features of NEXORA?",
        []
    )

    assert result["verified"] is False
    assert result["confidence"] == 0.0
    assert result["status"] == "no_evidence"
    assert result["evidence_count"] == 0


def test_matching_evidence():
    results = [
        {
            "text": (
                "NEXORA provides CPU monitoring, RAM monitoring, "
                "document processing and knowledge retrieval."
            )
        }
    ]

    result = answer_verifier.verify(
        "What are the features of NEXORA?",
        results
    )

    assert result["verified"] is True
    assert result["status"] == "verified"
    assert result["evidence_count"] == 1


def test_unrelated_evidence():
    results = [
        {
            "text": "The weather is sunny today."
        }
    ]

    result = answer_verifier.verify(
        "Explain NEXORA resource monitoring",
        results
    )

    assert result["verified"] is False
    assert result["status"] == "low_evidence"


def test_confidence_range():
    results = [
        {
            "text": "NEXORA provides CPU monitoring."
        }
    ]

    result = answer_verifier.verify(
        "Explain NEXORA CPU monitoring",
        results
    )

    assert 0.0 <= result["confidence"] <= 1.0
