import json
import uuid
from datetime import datetime
from pathlib import Path
from threading import Lock

BASE_DIR = Path(__file__).resolve().parent
TRACE_FILE = BASE_DIR / "traces.json"

_lock = Lock()
_traces = {}  # in-memory store


def new_trace(endpoint: str, user_query: str | None = None):
    trace_id = str(uuid.uuid4())
    trace = {
        "trace_id": trace_id,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "endpoint": endpoint,
        "user_query": user_query,
        "success": None,
        "total_latency_ms": None,
        "spans": [],
        "retrieval": None,
        "inference": None,
        "response": None,
        "data_sources": [],
        "transformations": [],
        "confidence_overall": None,
        "quality_flags": []
    }

    with _lock:
        _traces[trace_id] = trace

    return trace


def add_span(trace, span: dict):
    trace["spans"].append(span)


def finalize_trace(trace, success=True, latency_ms=None):
    trace["success"] = success
    trace["total_latency_ms"] = latency_ms

    with _lock:
        if TRACE_FILE.exists():
            existing = json.loads(TRACE_FILE.read_text())
        else:
            existing = []

        existing.append(trace)
        TRACE_FILE.write_text(json.dumps(existing, indent=2))


def get_trace(trace_id: str):
    return _traces.get(trace_id)
