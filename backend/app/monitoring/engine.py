
import os
import psutil
from datetime import datetime, timezone


# Hackathon application memory budget
RAM_BUDGET_GB = 8.0
BYTES_PER_GB = 1024 ** 3


class ResourceMonitor:

    def __init__(self):
        self.process = psutil.Process(os.getpid())

    def get_cpu_usage(self):
        return psutil.cpu_percent(interval=0.5)

    def get_memory_usage(self):
        memory = psutil.virtual_memory()

        return {
            "total_gb": round(memory.total / BYTES_PER_GB, 2),
            "used_gb": round(memory.used / BYTES_PER_GB, 2),
            "available_gb": round(memory.available / BYTES_PER_GB, 2),
            "percent": memory.percent
        }

    def get_process_memory(self):
        process_memory = self.process.memory_info().rss
        process_gb = process_memory / BYTES_PER_GB

        return {
            "process_ram_mb": round(process_memory / (1024 ** 2), 2),
            "process_ram_gb": round(process_gb, 3),
            "budget_gb": RAM_BUDGET_GB,
            "budget_usage_percent": round(
                (process_gb / RAM_BUDGET_GB) * 100, 2
            ),
            "within_budget": process_gb <= RAM_BUDGET_GB
        }

    def get_resource_status(self):
        return {
            "cpu_percent": self.get_cpu_usage(),
            "memory": self.get_memory_usage(),
            "process_memory": self.get_process_memory(),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }


resource_monitor = ResourceMonitor()
