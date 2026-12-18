
import json
import urllib.error
import urllib.request


# TEMPORARY: Closed port to simulate Ollama being unavailable.
# Restore port 11434 after the offline fallback test.
OLLAMA_URL = "http://localhost:11434/api/generate"

MODEL_NAME = "qwen2.5:1.5b"


class OllamaClient:

    def generate(self, prompt: str) -> str:

        payload = {
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.2,
                "num_predict": 768
            }
        }

        request = urllib.request.Request(
            OLLAMA_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json"
            },
            method="POST"
        )

        try:

            with urllib.request.urlopen(
                request,
                timeout=120
            ) as response:

                result = json.loads(
                    response.read().decode("utf-8")
                )

            answer = result.get("response", "").strip()

            if not answer:
                raise RuntimeError(
                    "Ollama returned an empty response."
                )

            return answer

        except urllib.error.URLError as exc:

            raise RuntimeError(
                "Could not connect to Ollama. "
                "Offline fallback should be activated. "
                f"Details: {exc}"
            ) from exc


ollama_client = OllamaClient()
