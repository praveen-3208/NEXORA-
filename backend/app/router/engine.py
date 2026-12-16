from dataclasses import dataclass
import psutil


@dataclass
class RoutingDecision:
    strategy: str
    reason: str
    complexity: str
    available_ram_gb: float
    cpu_percent: float


class IntelligentRouter:

    def classify_query(self, query: str) -> str:
        words = query.lower().split()

        complex_terms = {
            "analyze", "compare", "explain",
            "summarize", "relationship",
            "evaluate", "reason"
        }

        if len(words) > 30 or complex_terms.intersection(words):
            return "complex"

        if len(words) > 12:
            return "medium"

        return "simple"

    def decide(self, query: str) -> RoutingDecision:
        memory = psutil.virtual_memory()
        available_ram = round(memory.available / (1024 ** 3), 2)
        cpu = psutil.cpu_percent(interval=0.3)
        complexity = self.classify_query(query)

        if available_ram < 2 or cpu > 90:
            strategy = "lightweight"
            reason = "System resources are constrained"
        elif complexity == "simple":
            strategy = "fast"
            reason = "Simple query: lightweight processing"
        else:
            strategy = "local_ai"
            reason = "Resources available for deeper processing"

        return RoutingDecision(
            strategy=strategy,
            reason=reason,
            complexity=complexity,
            available_ram_gb=available_ram,
            cpu_percent=cpu
        )


router = IntelligentRouter()