import re
from collections import Counter


class AnswerVerifier:

    def verify(self, query, results):
        if not results:
            return {
                "verified": False,
                "confidence": 0.0,
                "status": "no_evidence",
                "message": "No supporting document evidence was found.",
                "evidence_count": 0,
                "matched_terms": []
            }

        query_terms = self._clean_terms(query)

        evidence_text = " ".join(
            item.get("text", "") for item in results
        )

        evidence_terms = self._clean_terms(evidence_text)

        query_keywords = [
            word for word in query_terms if len(word) > 3
        ]

        if not query_keywords:
            query_keywords = query_terms

        matched_terms = sorted(
            set(query_keywords).intersection(evidence_terms)
        )

        confidence = (
            len(matched_terms) / len(set(query_keywords))
            if query_keywords else 0.0
        )

        confidence = round(confidence, 2)

        verified = confidence >= 0.25

        return {
            "verified": verified,
            "confidence": confidence,
            "status": "verified" if verified else "low_evidence",
            "message": (
                "Retrieved evidence contains matching query terms."
                if verified
                else "Retrieved evidence provides limited keyword support."
            ),
            "evidence_count": len(results),
            "matched_terms": matched_terms
        }

    def _clean_terms(self, text):
        words = re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())

        ignored = {
            "what", "which", "when", "where", "who",
            "does", "this", "that", "with", "from",
            "have", "has", "are", "the", "and",
            "for", "how", "why", "was", "were"
        }

        return [
            word for word in words
            if word not in ignored
        ]


answer_verifier = AnswerVerifier()