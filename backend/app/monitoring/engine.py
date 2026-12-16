import psutil
from datetime import datetime, timezone


class ResourceMonitor:

    def get_cpu_usage(self):
        return psutil.cpu_percent(interval=0.5)

    def get_memory_usage(self):
        memory = psutil.virtual_memory()

        return {
            "total_gb": round(memory.total / (1024 ** 3), 2),
            "used_gb": round(memory.used / (1024 ** 3), 2),
            "available_gb": round(memory.available / (1024 ** 3), 2),
            "percent": memory.percent
        }

    def get_resource_status(self):
        return {
            "cpu_percent": self.get_cpu_usage(),
            "memory": self.get_memory_usage(),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }


resource_monitor = ResourceMonitor()