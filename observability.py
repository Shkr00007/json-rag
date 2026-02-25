import time, uuid, hashlib
from datetime import datetime


class TraceBuilder:
    def __init__(self, endpoint, request_payload):
        self.start_time = time.time()

        self.trace = {
            "trace_id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "endpoint": endpoint,

            "request": request_payload,

            "versions": {
                "code_version": "1.0.0",
                "data_version": "2026-01-14",
                "prompt_version": "rag-v1"
            },

            "timing": {},
            "spans": [],
            "retrieval": None,
            "graph_reasoning": None,
            "inference": None,
            "xai": None,
            "quality": {},
            "reproducibility": {}
        }

    def start_span(self, component, inputs=None):
        span = {
            "span_id": str(uuid.uuid4()),
            "component": component,
            "start_time": time.time(),
            "inputs": inputs or {}
        }
        self.trace["spans"].append(span)
        return span

    def end_span(self, span, outputs=None):
        span["end_time"] = time.time()
        span["duration_ms"] = round((span["end_time"] - span["start_time"]) * 1000, 2)
        span["outputs"] = outputs or {}

    def finalize(self):
        total = round((time.time() - self.start_time) * 1000, 2)

        self.trace["timing"]["total_latency_ms"] = total
        self.trace["timing"]["component_latencies"] = {
            s["component"]: s["duration_ms"] for s in self.trace["spans"]
        }

        return self.trace


def hash_prompt(prompt: str):
    return hashlib.sha256(prompt.encode()).hexdigest()
