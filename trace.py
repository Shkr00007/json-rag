import json
import uuid
from datetime import datetime
from pathlib import Path

TRACE_FILE = Path("traces.json")

class Trace:
    def __init__(self):
        self.data = {
            "trace_id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "request": {},
            "pipeline": {},
            "reasoning": {},
            "output": {},
            "evaluation": {},
            "system": {}
        }

    def set_request(self, payload):
        self.data["request"] = payload

    def add_pipeline_step(self, step, detail):
        self.data["pipeline"][step] = detail

    def set_reasoning(self, reasoning_type, used_logic, data_sources):
        self.data["reasoning"] = {
            "type": reasoning_type,
            "used_logic": used_logic,
            "data_sources": data_sources
        }

    def set_output(self, output):
        self.data["output"] = output

    def set_evaluation(self, evaluation):
        self.data["evaluation"] = evaluation

    def finalize(self, status="success"):
        self.data["system"]["status"] = status

        if TRACE_FILE.exists():
            existing = json.loads(TRACE_FILE.read_text())
        else:
            existing = []

        existing.append(self.data)
        TRACE_FILE.write_text(json.dumps(existing, indent=2))
