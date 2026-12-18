
import re

from backend.app.retrieval.engine import knowledge_engine
from backend.app.verification.engine import answer_verifier
from backend.app.llm.ollama_client import ollama_client


class QuestionAnsweringEngine:

    def _build_extractive_answer(self, sources):
        """
        Safe fallback using actual retrieved document excerpts.
        No AI-generated factual claims are added.
        """

        lines = [
            "The following information was found in the uploaded documents:"
        ]

        for source in sources:
            lines.append(
                f"\n[{source['record_id']}] "
                f"{source['snippet']}"
            )

        lines.append(
            "\n\nThe retrieved evidence does not establish "
            "all details requested in the question."
        )

        return "\n".join(lines)

    def _has_valid_citations(self, answer, valid_source_ids):
        citations = set(
            re.findall(r"\[(S\d+)\]", answer)
        )

        return bool(citations.intersection(valid_source_ids))

    def ask(self, query: str, top_k: int = 5):

        query = query.strip()

        if not query:
            raise ValueError("Question cannot be empty.")

        # 1. Retrieve relevant document evidence.
        results = knowledge_engine.search(query, top_k)

        if not results:
            return {
                "answer": (
                    "I cannot answer this question because no relevant "
                    "evidence was found in the uploaded documents."
                ),
                "sources": [],
                "confidence": 0.0,
                "status": "no_evidence"
            }

        # 2. Verify retrieval support.
        verification = answer_verifier.verify(query, results)

        sources = []
        evidence_parts = []

        # 3. Prepare evidence and source references.
        for item in results:

            snippet = item.get("text", "").strip()

            if not snippet:
                continue

            source_id = f"S{len(sources) + 1}"

            source_name = item.get(
                "source",
                "Unknown document"
            )

            page = item.get("page", 1)

            sources.append({
                "record_id": source_id,
                "source": source_name,
                "page": page,
                "snippet": snippet[:1200]
            })

            evidence_parts.append(
                f"[{source_id}] "
                f"Document: {source_name}, Page: {page}\n"
                f"Evidence: {snippet[:1200]}"
            )

        if not sources:
            return {
                "answer": "Retrieved documents contained no usable text.",
                "sources": [],
                "confidence": 0.0,
                "status": "no_evidence"
            }

        valid_source_ids = {
            source["record_id"] for source in sources
        }

        context = "\n\n".join(evidence_parts)

        # 4. Build a strict evidence-grounded prompt.
        prompt = f"""
You are NEXORA, a document-grounded question-answering assistant.

IMPORTANT RULES:

1. Use ONLY the retrieved evidence below.
2. Never use outside knowledge.
3. Never invent technical details or system capabilities.
4. Do not assume that two features are connected unless evidence
   explicitly establishes that connection.
5. Every factual bullet or factual sentence MUST contain a valid
   source citation such as [S1].
6. Only use source IDs provided in the evidence.
7. If evidence does not explain a requested topic, say:
   "The uploaded documents do not establish this detail."
8. Do not describe assumptions as facts.
9. Prefer short, accurate answers over long speculative answers.
10. Do not claim that evidence proves something it does not state.

ANSWER FORMAT:

Supported information:
- List only facts directly supported by evidence.
- Include a citation for each factual statement.

Evidence limitations:
- Identify requested information that the evidence does not establish.

Conclusion:
- Give a short conclusion based only on supported information.

QUESTION:
{query}

RETRIEVED DOCUMENT EVIDENCE:
{context}

Write the answer using these rules.
"""

        # 5. Generate with local Ollama.
        answer = ollama_client.generate(prompt).strip()

        if not answer:
            answer = self._build_extractive_answer(sources)

        # 6. Validate source references.
        has_valid_citations = self._has_valid_citations(
            answer,
            valid_source_ids
        )

        # 7. If citations are missing, use actual document excerpts.
        if not has_valid_citations:
            answer = self._build_extractive_answer(sources)

        # 8. Detect potentially incomplete model output.
        cleaned = answer.rstrip()

        incomplete = (
            len(cleaned) < 80
            or cleaned.endswith((",", ":", ";", "-", "\\"))
            or bool(
                re.search(
                    r"\b(and|or|but|because|which|that)$",
                    cleaned,
                    re.IGNORECASE
                )
            )
        )

        if incomplete:
            answer += (
                "\n\nNote: The generated response may be incomplete. "
                "Review the original evidence sources."
            )

        # 9. Return the existing API response structure.
        return {
            "answer": answer,
            "sources": sources,
            "confidence": verification["confidence"],
            "status": (
                "answered"
                if verification["verified"] and not incomplete
                else "low_evidence"
            )
        }


qa_engine = QuestionAnsweringEngine()
