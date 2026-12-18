
from pathlib import Path
import re
import hashlib
import shutil

import pymupdf
import pytesseract
from PIL import Image
from io import BytesIO
from rank_bm25 import BM25Okapi


# Configure Tesseract on Windows.
WINDOWS_TESSERACT = Path(
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

if WINDOWS_TESSERACT.exists():
    pytesseract.pytesseract.tesseract_cmd = str(
        WINDOWS_TESSERACT
    )
elif shutil.which("tesseract"):
    pytesseract.pytesseract.tesseract_cmd = (
        shutil.which("tesseract")
    )


class KnowledgeEngine:

    STOPWORDS = {
        "a", "an", "the", "is", "are", "was", "were",
        "what", "who", "when", "where", "why", "how",
        "do", "does", "did", "can", "could", "would",
        "should", "i", "you", "we", "they", "he", "she",
        "it", "my", "your", "our", "their", "this", "that",
        "these", "those", "of", "in", "on", "at", "to",
        "for", "from", "with", "by", "and", "or", "but",
        "about", "as", "into", "through", "between"
    }

    def __init__(self):
        self.chunks = []
        self.metadata = []
        self.index = None
        self.document_hashes = set()

    def _tokenize(self, text):

        words = re.findall(r"\w+", text.lower())

        return [
            word for word in words
            if word not in self.STOPWORDS
            and len(word) > 1
        ]

    def _get_file_hash(self, content):

        return hashlib.sha256(content).hexdigest()

    def _extract_pdf_pages(self, path):

        pages = []

        with pymupdf.open(path) as pdf:

            for page_number, page in enumerate(
                pdf,
                start=1
            ):

                # First try normal PDF text extraction.
                text = page.get_text().strip()

                # If the page has no text, use OCR.
                if not text:

                    print(
                        f"NEXORA: Running OCR on "
                        f"{path.name}, page {page_number}"
                    )

                    pix = page.get_pixmap(
                        matrix=pymupdf.Matrix(2, 2),
                        alpha=False
                    )

                    image = Image.open(
                        BytesIO(pix.tobytes("png"))
                    )

                    try:
                        text = pytesseract.image_to_string(
                            image,
                            config="--psm 3"
                        ).strip()

                    except pytesseract.TesseractNotFoundError:
                        print(
                            "NEXORA WARNING: Tesseract "
                            "was not found. OCR skipped."
                        )
                        text = ""

                    except Exception as exc:
                        print(
                            f"NEXORA OCR ERROR: {exc}"
                        )
                        text = ""

                pages.append((page_number, text))

        return pages

    def add_document(self, file_path):

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Document not found: {path}"
            )

        extension = path.suffix.lower()

        if extension not in {".pdf", ".txt"}:
            raise ValueError(
                "Only PDF and TXT files are supported."
            )

        content = path.read_bytes()

        if not content:
            raise ValueError("The document is empty.")

        file_hash = self._get_file_hash(content)

        if file_hash in self.document_hashes:
            return {
                "filename": path.name,
                "chunks_added": 0,
                "duplicate": True,
                "message": "Document already indexed."
            }

        if extension == ".pdf":

            pages = self._extract_pdf_pages(path)

        else:

            text = content.decode(
                "utf-8",
                errors="ignore"
            )

            pages = [(1, text)]

        added = 0

        for page_number, text in pages:

            words = text.split()

            for start in range(0, len(words), 180):

                chunk = " ".join(
                    words[start:start + 180]
                )

                if chunk.strip():

                    self.chunks.append(chunk)

                    self.metadata.append({
                        "source": path.name,
                        "page": page_number,
                        "chunk": len(self.chunks)
                    })

                    added += 1

        if added > 0:

            self.document_hashes.add(file_hash)

            self._build_index()

        return {
            "filename": path.name,
            "chunks_added": added,
            "duplicate": False
        }

    def _build_index(self):

        if not self.chunks:
            self.index = None
            return

        tokenized = [
            self._tokenize(chunk)
            for chunk in self.chunks
        ]

        self.index = BM25Okapi(tokenized)

    def search(self, query, top_k=5):

        query_words = set(
            self._tokenize(query)
        )

        if not query_words or not self.chunks:
            return []

        if self.index is None:
            return []

        scores = self.index.get_scores(
            list(query_words)
        )

        ranked = []

        for chunk_index, score in enumerate(scores):

            chunk_words = set(
                self._tokenize(
                    self.chunks[chunk_index]
                )
            )

            overlap = len(
                query_words & chunk_words
            )

            coverage = overlap / len(query_words)

            if overlap == 0 or coverage < 0.25:
                continue

            final_score = max(
                float(score),
                float(overlap)
            )

            ranked.append(
                (chunk_index, final_score, coverage)
            )

        ranked.sort(
            key=lambda item: item[1],
            reverse=True
        )

        results = []

        for chunk_index, score, coverage in ranked[:top_k]:

            results.append({
                "text": self.chunks[chunk_index],
                "score": round(score, 4),
                "relevance": round(coverage, 2),
                **self.metadata[chunk_index]
            })

        return results

    def clear(self):

        self.chunks.clear()
        self.metadata.clear()
        self.document_hashes.clear()
        self.index = None


knowledge_engine = KnowledgeEngine()
