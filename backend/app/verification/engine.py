
import re
from collections import Counter


class AnswerVerifier:
    """
    Explainable evidence verifier for NEXORA.

    Measures query-term coverage and evidence relevance.
    This is retrieval-support scoring, not proof of factual correctness.
    """

    STOPWORDS = {
        "what", "which", "when", "where", "who",
        "does", "this", "that", "with", "from",
        "have", "has", "are", "the", "and",
        "for", "how", "why", "was", "were",
        "can", "could", "would", "should",
        "into", "about", "their", "there",
        "explain", "describe", "tell", "give",
        "using", "used", "use", "based",

        # Question-intent words, not evidence keywords
        "feature", "features", "function", "functions",
        "capability", "capabilities", "provide",
        "provides", "support", "supports"
    }

    def _clean_terms(self, text):
        words = re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())

        return [
            word for word in words
            if word not in self.STOPWORDS and len(word) > 1
        ]

    def verify(self, query, results):
        query_terms = self._clean_terms(query)
        unique_query_terms = set(query_terms)

        if not unique_query_terms:
            return {
                "verified": False,
                "confidence": 0.0,
                "status": "insufficient_query_terms",
                "message": "The query contains no useful searchable terms.",
                "evidence_count": len(results),
                "matched_terms": [],
                "missing_terms": [],
                "coverage": 0.0,
                "evidence_relevance": 0.0
            }

        if not results:
            return {
                "verified": False,
                "confidence": 0.0,
                "status": "no_evidence",
                "message": "No supporting document evidence was found.",
                "evidence_count": 0,
                "matched_terms": [],
                "missing_terms": sorted(unique_query_terms),
                "coverage": 0.0,
                "evidence_relevance": 0.0
            }

        evidence_text = " ".join(
            item.get("text", "")
            for item in results
            if isinstance(item.get("text", ""), str)
        )

        evidence_terms = self._clean_terms(evidence_text)
        evidence_counts = Counter(evidence_terms)
        evidence_vocabulary = set(evidence_terms)

        matched_terms = sorted(
            unique_query_terms.intersection(evidence_vocabulary)
        )

        missing_terms = sorted(
            unique_query_terms.difference(evidence_vocabulary)
        )

        coverage = (
            len(matched_terms) / len(unique_query_terms)
        )

        total_weight = 0.0
        matched_weight = 0.0

        for term in unique_query_terms:
            weight = 1.0 / (1.0 + evidence_counts[term])
            total_weight += weight

            if term in evidence_vocabulary:
                matched_weight += weight

        weighted_coverage = (
            matched_weight / total_weight
            if total_weight else 0.0
        )

        relevance_values = []

        for item in results:
            value = item.get("relevance")

            if value is None:
                fallback_score = item.get("score")

                if (
                    isinstance(fallback_score, (int, float))
                    and 0.0 <= float(fallback_score) <= 1.0
                ):
                    value = fallback_score

            if isinstance(value, (int, float)):
                relevance_values.append(
                    max(0.0, min(float(value), 1.0))
                )

        evidence_relevance = (
            sum(relevance_values) / len(relevance_values)
            if relevance_values else coverage
        )

        confidence = (
            0.50 * coverage
            + 0.30 * weighted_coverage
            + 0.20 * evidence_relevance
        )

        confidence = round(
            max(0.0, min(confidence, 1.0)), 2
        )

        verified = confidence >= 0.45 and coverage >= 0.30

        if verified:
            status = "verified"
            message = (
                "Retrieved evidence provides reasonable keyword support."
            )
        elif confidence >= 0.20:
            status = "partial_evidence"
            message = (
                "Retrieved evidence provides partial keyword support."
            )
        else:
            status = "low_evidence"
            message = (
                "Retrieved evidence provides limited keyword support."
            )

        return {
            "verified": verified,
            "confidence": confidence,
            "status": status,
            "message": message,
            "evidence_count": len(results),
            "matched_terms": matched_terms,
            "missing_terms": missing_terms,
            "coverage": round(coverage, 2),
            "evidence_relevance": round(evidence_relevance, 2)
        }


answer_verifier = AnswerVerifier()
