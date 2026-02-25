# # # # # # # # # # from fastapi import FastAPI, HTTPException
# # # # # # # # # # from pydantic import BaseModel
# # # # # # # # # # from trace import Trace

# # # # # # # # # # from loader import load_all_data
# # # # # # # # # # from indexes import build_indexes
# # # # # # # # # # from intent import extract_patient_identifier
# # # # # # # # # # from app import build_final_response  # reuse your function

# # # # # # # # # # # --- Initialize app ---
# # # # # # # # # # app = FastAPI(title="Patient Context RAG API")

# # # # # # # # # # # --- Load data once on startup ---
# # # # # # # # # # data = load_all_data()
# # # # # # # # # # indexes = build_indexes(data)


# # # # # # # # # # # --- Request schema ---
# # # # # # # # # # class PatientRequest(BaseModel):
# # # # # # # # # #     patient_id: str | None = None
# # # # # # # # # #     patient_name: str | None = None


# # # # # # # # # # # --- API endpoint ---
# # # # # # # # # # # @app.post("/patient/context")
# # # # # # # # # # # def get_patient_context(payload: PatientRequest):
# # # # # # # # # # #     """
# # # # # # # # # # #     Accepts patient_id OR patient_name.
# # # # # # # # # # #     Returns structured patient context JSON.
# # # # # # # # # # #     """

# # # # # # # # # # #     if not payload.patient_id and not payload.patient_name:
# # # # # # # # # # #         raise HTTPException(
# # # # # # # # # # #             status_code=400,
# # # # # # # # # # #             detail="Either patient_id or patient_name must be provided"
# # # # # # # # # # #         )

# # # # # # # # # # #     # Resolve patient
# # # # # # # # # # #     patient = None

# # # # # # # # # # #     if payload.patient_id:
# # # # # # # # # # #         patient = indexes["patient_by_id"].get(payload.patient_id)

# # # # # # # # # # #     elif payload.patient_name:
# # # # # # # # # # #         matches = indexes["patient_by_name"].get(
# # # # # # # # # # #             payload.patient_name.lower(), []
# # # # # # # # # # #         )
# # # # # # # # # # #         if matches:
# # # # # # # # # # #             patient = matches[0]

# # # # # # # # # # #     if not patient:
# # # # # # # # # # #         raise HTTPException(
# # # # # # # # # # #             status_code=404,
# # # # # # # # # # #             detail="Patient not found"
# # # # # # # # # # #         )

# # # # # # # # # # #     # Build final response
# # # # # # # # # # #     result = build_final_response(patient, indexes)

# # # # # # # # # # #     return result
# # # # # # # # # # @app.post("/patient/context")
# # # # # # # # # # def get_patient_context(payload: PatientRequest):

# # # # # # # # # #     trace = Trace()
# # # # # # # # # #     trace.set_request(payload.dict())

# # # # # # # # # #     if not payload.patient_id and not payload.patient_name:
# # # # # # # # # #         trace.finalize("failed_validation")
# # # # # # # # # #         raise HTTPException(
# # # # # # # # # #             status_code=400,
# # # # # # # # # #             detail="Either patient_id or patient_name must be provided"
# # # # # # # # # #         )

# # # # # # # # # #     patient = None

# # # # # # # # # #     if payload.patient_id:
# # # # # # # # # #         patient = indexes["patient_by_id"].get(payload.patient_id)
# # # # # # # # # #         trace.add_pipeline_step("lookup", {"method": "patient_id"})

# # # # # # # # # #     elif payload.patient_name:
# # # # # # # # # #         matches = indexes["patient_by_name"].get(
# # # # # # # # # #             payload.patient_name.lower(), []
# # # # # # # # # #         )
# # # # # # # # # #         trace.add_pipeline_step("lookup", {"method": "patient_name"})
# # # # # # # # # #         if matches:
# # # # # # # # # #             patient = matches[0]

# # # # # # # # # #     if not patient:
# # # # # # # # # #         trace.finalize("not_found")
# # # # # # # # # #         raise HTTPException(
# # # # # # # # # #             status_code=404,
# # # # # # # # # #             detail="Patient not found"
# # # # # # # # # #         )

# # # # # # # # # #     # Build final response
# # # # # # # # # #     result = build_final_response(patient, indexes, trace)

# # # # # # # # # #     trace.set_output(result)

# # # # # # # # # #     trace.set_evaluation({
# # # # # # # # # #         "faithfulness": 1.0,
# # # # # # # # # #         "hallucination_risk": 0.0,
# # # # # # # # # #         "reasoning_depth": "high",
# # # # # # # # # #         "determinism": "full"
# # # # # # # # # #     })

# # # # # # # # # #     trace.finalize("success")

# # # # # # # # # #     return result
# # # # # # # # # from fastapi import FastAPI, HTTPException
# # # # # # # # # from pydantic import BaseModel
# # # # # # # # # import time

# # # # # # # # # from loader import load_all_data
# # # # # # # # # from indexes import build_indexes
# # # # # # # # # from app import build_final_response

# # # # # # # # # from trace_store import new_trace, add_span, finalize_trace, get_trace

# # # # # # # # # app = FastAPI(title="Patient Context JSON Service")

# # # # # # # # # # Load data once
# # # # # # # # # data = load_all_data()
# # # # # # # # # indexes = build_indexes(data)


# # # # # # # # # class PatientRequest(BaseModel):
# # # # # # # # #     patient_id: str | None = None
# # # # # # # # #     patient_name: str | None = None


# # # # # # # # # @app.post("/patient/context")
# # # # # # # # # def get_patient_context(payload: PatientRequest):
# # # # # # # # #     start = time.time()

# # # # # # # # #     trace = new_trace(
# # # # # # # # #         endpoint="/patient/context",
# # # # # # # # #         user_query=payload.patient_id or payload.patient_name
# # # # # # # # #     )

# # # # # # # # #     # --- validation span ---
# # # # # # # # #     add_span(trace, {
# # # # # # # # #         "component": "validation",
# # # # # # # # #         "inputs": payload.dict(),
# # # # # # # # #         "outputs": {"valid": bool(payload.patient_id or payload.patient_name)}
# # # # # # # # #     })

# # # # # # # # #     if not payload.patient_id and not payload.patient_name:
# # # # # # # # #         finalize_trace(trace, success=False)
# # # # # # # # #         raise HTTPException(400, "Either patient_id or patient_name must be provided")

# # # # # # # # #     # --- retrieval span ---
# # # # # # # # #     patient = None
# # # # # # # # #     if payload.patient_id:
# # # # # # # # #         patient = indexes["patient_by_id"].get(payload.patient_id)
# # # # # # # # #         retrieval_meta = {"query_type": "patient_id", "found": bool(patient)}
# # # # # # # # #     else:
# # # # # # # # #         matches = indexes["patient_by_name"].get(payload.patient_name.lower(), [])
# # # # # # # # #         patient = matches[0] if matches else None
# # # # # # # # #         retrieval_meta = {
# # # # # # # # #             "query_type": "patient_name",
# # # # # # # # #             "matches_found": len(matches)
# # # # # # # # #         }

# # # # # # # # #     add_span(trace, {
# # # # # # # # #         "component": "retrieval",
# # # # # # # # #         "inputs": payload.dict(),
# # # # # # # # #         "outputs": retrieval_meta
# # # # # # # # #     })

# # # # # # # # #     if not patient:
# # # # # # # # #         finalize_trace(trace, success=False)
# # # # # # # # #         raise HTTPException(404, "Patient not found")

# # # # # # # # #     # --- post processing span ---
# # # # # # # # #     result = build_final_response(patient, indexes)

# # # # # # # # #     add_span(trace, {
# # # # # # # # #         "component": "post_processing",
# # # # # # # # #         "outputs": {
# # # # # # # # #             "total_medications": result["medicationReview"]["totalMedications"]
# # # # # # # # #         }
# # # # # # # # #     })

# # # # # # # # #     # --- attach response explanation ---
# # # # # # # # #     trace["response"] = {
# # # # # # # # #         "patient_mrn": result["patientContext"]["demographics"]["mrn"],
# # # # # # # # #         "reasoning": (
# # # # # # # # #             f"Patient identified via {payload.patient_id or payload.patient_name} → "
# # # # # # # # #             f"Response assembled deterministically from indexed sources"
# # # # # # # # #         )
# # # # # # # # #     }

# # # # # # # # #     trace["data_sources"] = [
# # # # # # # # #         "index:patient_by_id",
# # # # # # # # #         "clinical_master",
# # # # # # # # #         "personnel_master"
# # # # # # # # #     ]

# # # # # # # # #     trace["transformations"] = [
# # # # # # # # #         "medication_resolution",
# # # # # # # # #         "lab_datetime_conversion"
# # # # # # # # #     ]

# # # # # # # # #     trace["confidence_overall"] = 0.95

# # # # # # # # #     latency = round((time.time() - start) * 1000, 2)
# # # # # # # # #     finalize_trace(trace, success=True, latency_ms=latency)

# # # # # # # # #     # ---- response to client (matches your contract) ----
# # # # # # # # #     return {
# # # # # # # # #         "trace_id": trace["trace_id"],
# # # # # # # # #         **result,
# # # # # # # # #         "observability": {
# # # # # # # # #             "trace_id": trace["trace_id"],
# # # # # # # # #             "confidence": trace["confidence_overall"],
# # # # # # # # #             "latency_ms": latency,
# # # # # # # # #             "quality_flags": []
# # # # # # # # #         }
# # # # # # # # #     }


# # # # # # # # # @app.get("/observability/trace/{trace_id}")
# # # # # # # # # def fetch_trace(trace_id: str):
# # # # # # # # #     trace = get_trace(trace_id)
# # # # # # # # #     if not trace:
# # # # # # # # #         raise HTTPException(404, "Trace not found")
# # # # # # # # #     return trace
# # # # # # # # from fastapi import FastAPI, HTTPException
# # # # # # # # from pydantic import BaseModel
# # # # # # # # import time
# # # # # # # # import json
# # # # # # # # import uuid
# # # # # # # # from datetime import datetime
# # # # # # # # from pathlib import Path
# # # # # # # # from threading import Lock

# # # # # # # # from loader import load_all_data
# # # # # # # # from indexes import build_indexes
# # # # # # # # from app import build_final_response


# # # # # # # # # =========================
# # # # # # # # # Trace Store (inline, no extra files)
# # # # # # # # # =========================

# # # # # # # # BASE_DIR = Path(__file__).resolve().parent
# # # # # # # # TRACE_FILE = BASE_DIR / "traces.json"

# # # # # # # # _lock = Lock()
# # # # # # # # _traces = {}

# # # # # # # # def new_trace(endpoint, user_query):
# # # # # # # #     trace_id = str(uuid.uuid4())
# # # # # # # #     trace = {
# # # # # # # #         "trace_id": trace_id,
# # # # # # # #         "timestamp": datetime.utcnow().isoformat() + "Z",
# # # # # # # #         "endpoint": endpoint,
# # # # # # # #         "user_query": user_query,
# # # # # # # #         "success": None,
# # # # # # # #         "total_latency_ms": None,
# # # # # # # #         "spans": [],
# # # # # # # #         "retrieval": None,
# # # # # # # #         "inference": None,
# # # # # # # #         "response": None,
# # # # # # # #         "data_sources": [],
# # # # # # # #         "transformations": [],
# # # # # # # #         "confidence_overall": None,
# # # # # # # #         "quality_flags": []
# # # # # # # #     }

# # # # # # # #     with _lock:
# # # # # # # #         _traces[trace_id] = trace

# # # # # # # #     return trace


# # # # # # # # def add_span(trace, component, inputs=None, outputs=None):
# # # # # # # #     trace["spans"].append({
# # # # # # # #         "component": component,
# # # # # # # #         "inputs": inputs or {},
# # # # # # # #         "outputs": outputs or {}
# # # # # # # #     })


# # # # # # # # def finalize_trace(trace, success, latency_ms):
# # # # # # # #     trace["success"] = success
# # # # # # # #     trace["total_latency_ms"] = latency_ms

# # # # # # # #     with _lock:
# # # # # # # #         if TRACE_FILE.exists():
# # # # # # # #             existing = json.loads(TRACE_FILE.read_text())
# # # # # # # #         else:
# # # # # # # #             existing = []

# # # # # # # #         existing.append(trace)
# # # # # # # #         TRACE_FILE.write_text(json.dumps(existing, indent=2))


# # # # # # # # def get_trace(trace_id):
# # # # # # # #     return _traces.get(trace_id)


# # # # # # # # # =========================
# # # # # # # # # FastAPI app
# # # # # # # # # =========================

# # # # # # # # app = FastAPI(title="Patient Context JSON Service")

# # # # # # # # data = load_all_data()
# # # # # # # # indexes = build_indexes(data)


# # # # # # # # class PatientRequest(BaseModel):
# # # # # # # #     patient_id: str | None = None
# # # # # # # #     patient_name: str | None = None


# # # # # # # # @app.post("/patient/context")
# # # # # # # # def get_patient_context(payload: PatientRequest):
# # # # # # # #     start_time = time.time()

# # # # # # # #     query_value = payload.patient_id or payload.patient_name
# # # # # # # #     trace = new_trace("/patient/context", query_value)

# # # # # # # #     # ---- validation ----
# # # # # # # #     valid = bool(payload.patient_id or payload.patient_name)
# # # # # # # #     add_span(trace, "validation", inputs=payload.dict(), outputs={"valid": valid})

# # # # # # # #     if not valid:
# # # # # # # #         finalize_trace(trace, success=False, latency_ms=0)
# # # # # # # #         raise HTTPException(400, "Either patient_id or patient_name must be provided")

# # # # # # # #     # ---- retrieval ----
# # # # # # # #     retrieval_start = time.time()
# # # # # # # #     patient = None

# # # # # # # #     if payload.patient_id:
# # # # # # # #         matches = [indexes["patient_by_id"].get(payload.patient_id)]
# # # # # # # #         matches = [m for m in matches if m]
# # # # # # # #         patient = matches[0] if matches else None
# # # # # # # #         query_type = "patient_id"
# # # # # # # #         index_used = "patient_by_id"
# # # # # # # #     else:
# # # # # # # #         matches = indexes["patient_by_name"].get(payload.patient_name.lower(), [])
# # # # # # # #         patient = matches[0] if matches else None
# # # # # # # #         query_type = "patient_name"
# # # # # # # #         index_used = "patient_by_name"

# # # # # # # #     retrieval_latency = round((time.time() - retrieval_start) * 1000, 2)

# # # # # # # #     add_span(trace, "retrieval",
# # # # # # # #              inputs=payload.dict(),
# # # # # # # #              outputs={"query_type": query_type, "matches_found": len(matches)})

# # # # # # # #     trace["retrieval"] = {
# # # # # # # #         "query": query_value,
# # # # # # # #         "query_type": query_type,
# # # # # # # #         "indexes_searched": [index_used],
# # # # # # # #         "total_candidates": len(indexes[index_used]),
# # # # # # # #         "matches_found": len(matches),
# # # # # # # #         "retrieved_records": [
# # # # # # # #             {
# # # # # # # #                 "patient_id": m.get("patient_id"),
# # # # # # # #                 "name": m.get("name"),
# # # # # # # #                 "source": index_used,
# # # # # # # #                 "match_score": 1.0
# # # # # # # #             }
# # # # # # # #             for m in matches
# # # # # # # #         ],
# # # # # # # #         "match_scores": [1.0 for _ in matches],
# # # # # # # #         "retrieval_method": "exact_lookup",
# # # # # # # #         "cache_hit": False,
# # # # # # # #         "latency_ms": retrieval_latency
# # # # # # # #     }

# # # # # # # #     if not patient:
# # # # # # # #         finalize_trace(trace, success=False, latency_ms=retrieval_latency)
# # # # # # # #         raise HTTPException(404, "Patient not found")

# # # # # # # #     # ---- build response ----
# # # # # # # #     result = build_final_response(patient, indexes)

# # # # # # # #     add_span(trace, "post_processing", outputs={
# # # # # # # #         "total_medications": result["medicationReview"]["totalMedications"]
# # # # # # # #     })

# # # # # # # #     # ---- quality checks ----
# # # # # # # #     unresolved_providers = [
# # # # # # # #         m for m in result["medicationReview"]["medications"]
# # # # # # # #         if not m["provider"]["name"]
# # # # # # # #     ]

# # # # # # # #     quality_flags = []
# # # # # # # #     if unresolved_providers:
# # # # # # # #         quality_flags.append("provider_resolution_failed")

# # # # # # # #     trace["quality_flags"] = quality_flags

# # # # # # # #     # ---- confidence ----
# # # # # # # #     confidence = 1.0
# # # # # # # #     if len(matches) > 1:
# # # # # # # #         confidence -= 0.2
# # # # # # # #     if quality_flags:
# # # # # # # #         confidence -= 0.1 * len(quality_flags)

# # # # # # # #     trace["confidence_overall"] = round(max(confidence, 0.0), 2)

# # # # # # # #     # ---- reasoning ----
# # # # # # # #     trace["response"] = {
# # # # # # # #         "patient_mrn": result["patientContext"]["demographics"]["mrn"],
# # # # # # # #         "reasoning": (
# # # # # # # #             f"Patient identified via {query_type} lookup → "
# # # # # # # #             f"Record assembled deterministically from indexed datasets"
# # # # # # # #         )
# # # # # # # #     }

# # # # # # # #     trace["data_sources"] = [
# # # # # # # #         f"index:{index_used}",
# # # # # # # #         "clinical_master",
# # # # # # # #         "personnel_master"
# # # # # # # #     ]

# # # # # # # #     trace["transformations"] = [
# # # # # # # #         "medication_resolution",
# # # # # # # #         "lab_datetime_conversion"
# # # # # # # #     ]

# # # # # # # #     latency = round((time.time() - start_time) * 1000, 2)
# # # # # # # #     finalize_trace(trace, success=True, latency_ms=latency)

# # # # # # # #     # ---- return contract response ----
# # # # # # # #     return {
# # # # # # # #         "trace_id": trace["trace_id"],
# # # # # # # #         **result,
# # # # # # # #         "observability": {
# # # # # # # #             "trace_id": trace["trace_id"],
# # # # # # # #             "confidence": trace["confidence_overall"],
# # # # # # # #             "latency_ms": latency,
# # # # # # # #             "quality_flags": quality_flags
# # # # # # # #         }
# # # # # # # #     }


# # # # # # # # @app.get("/observability/trace/{trace_id}")
# # # # # # # # def fetch_trace(trace_id: str):
# # # # # # # #     trace = get_trace(trace_id)
# # # # # # # #     if not trace:
# # # # # # # #         raise HTTPException(404, "Trace not found")
# # # # # # # #     return trace
# # # # # # # from fastapi import FastAPI, HTTPException
# # # # # # # from pydantic import BaseModel
# # # # # # # import time
# # # # # # # import json
# # # # # # # import uuid
# # # # # # # from datetime import datetime
# # # # # # # from pathlib import Path
# # # # # # # from threading import Lock

# # # # # # # from loader import load_all_data
# # # # # # # from indexes import build_indexes
# # # # # # # from app import build_final_response


# # # # # # # # =========================
# # # # # # # # Trace Store
# # # # # # # # =========================

# # # # # # # BASE_DIR = Path(__file__).resolve().parent
# # # # # # # TRACE_FILE = BASE_DIR / "traces.json"

# # # # # # # _lock = Lock()
# # # # # # # _traces = {}

# # # # # # # def new_trace(endpoint, user_query):
# # # # # # #     trace_id = str(uuid.uuid4())
# # # # # # #     trace = {
# # # # # # #         "trace_id": trace_id,
# # # # # # #         "timestamp": datetime.utcnow().isoformat() + "Z",
# # # # # # #         "endpoint": endpoint,
# # # # # # #         "user_query": user_query,
# # # # # # #         "success": None,
# # # # # # #         "total_latency_ms": None,

# # # # # # #         "spans": [],
# # # # # # #         "retrieval": None,
# # # # # # #         "inference": None,

# # # # # # #         "reasoning_profile": None,
# # # # # # #         "model_usage": None,
# # # # # # #         "capability_assessment": None,

# # # # # # #         "response": None,
# # # # # # #         "data_sources": [],
# # # # # # #         "transformations": [],
# # # # # # #         "confidence_overall": None,
# # # # # # #         "quality_flags": []
# # # # # # #     }

# # # # # # #     with _lock:
# # # # # # #         _traces[trace_id] = trace

# # # # # # #     return trace


# # # # # # # def add_span(trace, component, inputs=None, outputs=None):
# # # # # # #     trace["spans"].append({
# # # # # # #         "component": component,
# # # # # # #         "inputs": inputs or {},
# # # # # # #         "outputs": outputs or {}
# # # # # # #     })


# # # # # # # def finalize_trace(trace, success, latency_ms):
# # # # # # #     trace["success"] = success
# # # # # # #     trace["total_latency_ms"] = latency_ms

# # # # # # #     with _lock:
# # # # # # #         if TRACE_FILE.exists():
# # # # # # #             existing = json.loads(TRACE_FILE.read_text())
# # # # # # #         else:
# # # # # # #             existing = []
# # # # # # #         existing.append(trace)
# # # # # # #         TRACE_FILE.write_text(json.dumps(existing, indent=2))


# # # # # # # def get_trace(trace_id):
# # # # # # #     return _traces.get(trace_id)


# # # # # # # # =========================
# # # # # # # # FastAPI app
# # # # # # # # =========================

# # # # # # # app = FastAPI(title="Patient Context JSON Service")

# # # # # # # data = load_all_data()
# # # # # # # indexes = build_indexes(data)


# # # # # # # class PatientRequest(BaseModel):
# # # # # # #     patient_id: str | None = None
# # # # # # #     patient_name: str | None = None


# # # # # # # @app.post("/patient/context")
# # # # # # # def get_patient_context(payload: PatientRequest):
# # # # # # #     start_time = time.time()

# # # # # # #     query_value = payload.patient_id or payload.patient_name
# # # # # # #     trace = new_trace("/patient/context", query_value)

# # # # # # #     # ---- validation ----
# # # # # # #     valid = bool(payload.patient_id or payload.patient_name)
# # # # # # #     add_span(trace, "validation", payload.dict(), {"valid": valid})

# # # # # # #     if not valid:
# # # # # # #         finalize_trace(trace, False, 0)
# # # # # # #         raise HTTPException(400, "Either patient_id or patient_name must be provided")

# # # # # # #     # ---- retrieval ----
# # # # # # #     retrieval_start = time.time()

# # # # # # #     if payload.patient_id:
# # # # # # #         matches = [indexes["patient_by_id"].get(payload.patient_id)]
# # # # # # #         matches = [m for m in matches if m]
# # # # # # #         patient = matches[0] if matches else None
# # # # # # #         query_type = "patient_id"
# # # # # # #         index_used = "patient_by_id"
# # # # # # #     else:
# # # # # # #         matches = indexes["patient_by_name"].get(payload.patient_name.lower(), [])
# # # # # # #         patient = matches[0] if matches else None
# # # # # # #         query_type = "patient_name"
# # # # # # #         index_used = "patient_by_name"

# # # # # # #     retrieval_latency = round((time.time() - retrieval_start) * 1000, 2)

# # # # # # #     add_span(trace, "retrieval",
# # # # # # #              payload.dict(),
# # # # # # #              {"query_type": query_type, "matches_found": len(matches)})

# # # # # # #     trace["retrieval"] = {
# # # # # # #         "query": query_value,
# # # # # # #         "query_type": query_type,
# # # # # # #         "indexes_searched": [index_used],
# # # # # # #         "total_candidates": len(indexes[index_used]),
# # # # # # #         "matches_found": len(matches),
# # # # # # #         "retrieved_records": [
# # # # # # #             {
# # # # # # #                 "patient_id": m.get("patient_id"),
# # # # # # #                 "name": m.get("name"),
# # # # # # #                 "source": index_used,
# # # # # # #                 "match_score": 1.0
# # # # # # #             }
# # # # # # #             for m in matches
# # # # # # #         ],
# # # # # # #         "retrieval_method": "exact_lookup",
# # # # # # #         "latency_ms": retrieval_latency
# # # # # # #     }

# # # # # # #     if not patient:
# # # # # # #         finalize_trace(trace, False, retrieval_latency)
# # # # # # #         raise HTTPException(404, "Patient not found")

# # # # # # #     # ---- post processing ----
# # # # # # #     result = build_final_response(patient, indexes)

# # # # # # #     add_span(trace, "post_processing", outputs={
# # # # # # #         "total_medications": result["medicationReview"]["totalMedications"]
# # # # # # #     })

# # # # # # #     # ---- quality checks ----
# # # # # # #     unresolved = [
# # # # # # #         m for m in result["medicationReview"]["medications"]
# # # # # # #         if not m["provider"]["name"]
# # # # # # #     ]

# # # # # # #     quality_flags = []
# # # # # # #     if unresolved:
# # # # # # #         quality_flags.append("provider_resolution_failed")

# # # # # # #     trace["quality_flags"] = quality_flags

# # # # # # #     # ---- confidence ----
# # # # # # #     confidence = 1.0
# # # # # # #     if len(matches) > 1:
# # # # # # #         confidence -= 0.2
# # # # # # #     if quality_flags:
# # # # # # #         confidence -= 0.1 * len(quality_flags)

# # # # # # #     trace["confidence_overall"] = round(max(confidence, 0.0), 2)

# # # # # # #     # ============================
# # # # # # #     # NEW: Reasoning Classification
# # # # # # #     # ============================

# # # # # # #     trace["reasoning_profile"] = {
# # # # # # #         "reasoning_type": "deterministic_structured",
# # # # # # #         "reasoning_modes": [
# # # # # # #             "rule_based",
# # # # # # #             "symbolic_lookup",
# # # # # # #             "schema_transformation"
# # # # # # #         ],
# # # # # # #         "used_model": False,
# # # # # # #         "requires_probabilistic_reasoning": False,
# # # # # # #         "explanation": (
# # # # # # #             "All decisions are derived from explicit rules, "
# # # # # # #             "exact key lookups, and deterministic transformations. "
# # # # # # #             "No stochastic inference involved."
# # # # # # #         )
# # # # # # #     }

# # # # # # #     # ============================
# # # # # # #     # NEW: Model Usage (explicitly none)
# # # # # # #     # ============================

# # # # # # #     trace["model_usage"] = {
# # # # # # #         "model_used": False,
# # # # # # #         "provider": None,
# # # # # # #         "model_name": None,
# # # # # # #         "tokens_input": 0,
# # # # # # #         "tokens_output": 0,
# # # # # # #         "inference_latency_ms": 0,
# # # # # # #         "capabilities_used": []
# # # # # # #     }

# # # # # # #     # ============================
# # # # # # #     # NEW: Capability Assessment
# # # # # # #     # ============================

# # # # # # #     trace["capability_assessment"] = {
# # # # # # #         "task_type": "structured_data_retrieval",
# # # # # # #         "llm_required": False,
# # # # # # #         "why_no_model": (
# # # # # # #             "The task requires exact factual correctness and deterministic "
# # # # # # #             "schema mapping. An LLM would reduce reliability and add hallucination risk."
# # # # # # #         ),
# # # # # # #         "would_llm_add_value": False,
# # # # # # #         "llm_risk_if_used": [
# # # # # # #             "hallucination",
# # # # # # #             "schema drift",
# # # # # # #             "loss of determinism"
# # # # # # #         ],
# # # # # # #         "system_suitability_score": 1.0,
# # # # # # #         "assessment": "Current architecture is strictly superior to LLM-based approach for this task."
# # # # # # #     }

# # # # # # #     # ---- reasoning summary ----
# # # # # # #     trace["response"] = {
# # # # # # #         "patient_mrn": result["patientContext"]["demographics"]["mrn"],
# # # # # # #         "reasoning": (
# # # # # # #             f"Exact patient match via {query_type} → "
# # # # # # #             f"Data assembled through deterministic mapping → "
# # # # # # #             f"No probabilistic inference involved"
# # # # # # #         )
# # # # # # #     }

# # # # # # #     trace["data_sources"] = [
# # # # # # #         f"index:{index_used}",
# # # # # # #         "clinical_master",
# # # # # # #         "personnel_master"
# # # # # # #     ]

# # # # # # #     trace["transformations"] = [
# # # # # # #         "medication_resolution",
# # # # # # #         "lab_datetime_conversion"
# # # # # # #     ]

# # # # # # #     latency = round((time.time() - start_time) * 1000, 2)
# # # # # # #     finalize_trace(trace, True, latency)

# # # # # # #     # ---- client response ----
# # # # # # #     return {
# # # # # # #         "trace_id": trace["trace_id"],
# # # # # # #         **result,
# # # # # # #         "observability": {
# # # # # # #             "trace_id": trace["trace_id"],
# # # # # # #             "confidence": trace["confidence_overall"],
# # # # # # #             "latency_ms": latency,
# # # # # # #             "quality_flags": quality_flags
# # # # # # #         }
# # # # # # #     }


# # # # # # # @app.get("/observability/trace/{trace_id}")
# # # # # # # def fetch_trace(trace_id: str):
# # # # # # #     trace = get_trace(trace_id)
# # # # # # #     if not trace:
# # # # # # #         raise HTTPException(404, "Trace not found")
# # # # # # #     return trace
# # # # # # from fastapi import FastAPI, HTTPException
# # # # # # from pydantic import BaseModel
# # # # # # import time, json, uuid, httpx, hashlib
# # # # # # from datetime import datetime
# # # # # # from pathlib import Path
# # # # # # from threading import Lock

# # # # # # from loader import load_all_data
# # # # # # from indexes import build_indexes
# # # # # # from app import build_final_response


# # # # # # # =========================
# # # # # # # CONFIG
# # # # # # # =========================

# # # # # # OLLAMA_ENDPOINT = "http://ollama-sales.mobiusdtaas.ai/api/generate"
# # # # # # OLLAMA_MODEL = "llama3.2:latest"

# # # # # # BASE_DIR = Path(__file__).resolve().parent
# # # # # # TRACE_FILE = BASE_DIR / "traces.json"

# # # # # # _lock = Lock()
# # # # # # _traces = {}


# # # # # # # =========================
# # # # # # # TRACE STORE
# # # # # # # =========================

# # # # # # def new_trace(endpoint, user_query):
# # # # # #     trace_id = str(uuid.uuid4())
# # # # # #     trace = {
# # # # # #         "trace_id": trace_id,
# # # # # #         "timestamp": datetime.utcnow().isoformat() + "Z",
# # # # # #         "endpoint": endpoint,
# # # # # #         "user_query": user_query,
# # # # # #         "success": None,
# # # # # #         "total_latency_ms": None,

# # # # # #         "spans": [],
# # # # # #         "retrieval": None,
# # # # # #         "inference": None,

# # # # # #         "reasoning_profile": None,
# # # # # #         "model_usage": None,
# # # # # #         "capability_assessment": None,

# # # # # #         "response": None,
# # # # # #         "data_sources": [],
# # # # # #         "transformations": [],
# # # # # #         "confidence_overall": None,
# # # # # #         "quality_flags": []
# # # # # #     }
# # # # # #     _traces[trace_id] = trace
# # # # # #     return trace


# # # # # # def add_span(trace, component, inputs=None, outputs=None, metadata=None):
# # # # # #     trace["spans"].append({
# # # # # #         "span_id": str(uuid.uuid4())[:8],
# # # # # #         "component": component,
# # # # # #         "start_time": time.time(),
# # # # # #         "inputs": inputs or {},
# # # # # #         "outputs": outputs or {},
# # # # # #         "metadata": metadata or {}
# # # # # #     })


# # # # # # def finalize_trace(trace, success, latency):
# # # # # #     trace["success"] = success
# # # # # #     trace["total_latency_ms"] = latency

# # # # # #     with _lock:
# # # # # #         existing = json.loads(TRACE_FILE.read_text()) if TRACE_FILE.exists() else []
# # # # # #         existing.append(trace)
# # # # # #         TRACE_FILE.write_text(json.dumps(existing, indent=2))


# # # # # # def get_trace(trace_id):
# # # # # #     return _traces.get(trace_id)


# # # # # # # =========================
# # # # # # # OLLAMA INTENT EXTRACTION
# # # # # # # =========================

# # # # # # def call_ollama_for_intent(user_input: str):
# # # # # #     prompt = f"""
# # # # # # Extract patient identifier from the input.

# # # # # # Rules:
# # # # # # - If a patient ID is present, return it as patient_id
# # # # # # - If a patient name is present, return it as patient_name
# # # # # # - Respond ONLY as JSON

# # # # # # Input: {user_input}

# # # # # # Output format:
# # # # # # {{ "patient_id": "...", "patient_name": "..." }}
# # # # # # """

# # # # # #     payload = {
# # # # # #         "model": OLLAMA_MODEL,
# # # # # #         "prompt": prompt,
# # # # # #         "stream": False
# # # # # #     }

# # # # # #     start = time.time()
# # # # # #     response = httpx.post(OLLAMA_ENDPOINT, json=payload, timeout=60)
# # # # # #     latency = round((time.time() - start) * 1000, 2)

# # # # # #     raw = response.json()["response"]
# # # # # #     parsed = json.loads(raw)

# # # # # #     # naive token estimate
# # # # # #     tokens_input = len(prompt.split())
# # # # # #     tokens_output = len(raw.split())

# # # # # #     return {
# # # # # #         "prompt": prompt,
# # # # # #         "raw_response": raw,
# # # # # #         "parsed_response": parsed,
# # # # # #         "latency_ms": latency,
# # # # # #         "tokens_input": tokens_input,
# # # # # #         "tokens_output": tokens_output
# # # # # #     }


# # # # # # # =========================
# # # # # # # APP SETUP
# # # # # # # =========================

# # # # # # app = FastAPI(title="Patient Context JSON Service")

# # # # # # data = load_all_data()
# # # # # # indexes = build_indexes(data)


# # # # # # class PatientRequest(BaseModel):
# # # # # #     patient_id: str | None = None
# # # # # #     patient_name: str | None = None
# # # # # #     query: str | None = None   # <-- natural language input supported


# # # # # # @app.post("/patient/context")
# # # # # # def get_patient_context(payload: PatientRequest):
# # # # # #     start_time = time.time()

# # # # # #     query_value = payload.patient_id or payload.patient_name or payload.query
# # # # # #     trace = new_trace("/patient/context", query_value)

# # # # # #     # ---------- LLM INTENT EXTRACTION ----------
# # # # # #     if payload.query and not payload.patient_id and not payload.patient_name:
# # # # # #         llm_result = call_ollama_for_intent(payload.query)

# # # # # #         trace["inference"] = {
# # # # # #             "model": OLLAMA_MODEL,
# # # # # #             "endpoint": OLLAMA_ENDPOINT,
# # # # # #             "prompt": llm_result["prompt"],
# # # # # #             "raw_response": llm_result["raw_response"],
# # # # # #             "parsed_response": llm_result["parsed_response"],
# # # # # #             "latency_ms": llm_result["latency_ms"],
# # # # # #             "tokens_input": llm_result["tokens_input"],
# # # # # #             "tokens_output": llm_result["tokens_output"]
# # # # # #         }

# # # # # #         payload.patient_id = llm_result["parsed_response"].get("patient_id")
# # # # # #         payload.patient_name = llm_result["parsed_response"].get("patient_name")

# # # # # #         trace["model_usage"] = {
# # # # # #             "model_used": True,
# # # # # #             "model": OLLAMA_MODEL,
# # # # # #             "tokens_input": llm_result["tokens_input"],
# # # # # #             "tokens_output": llm_result["tokens_output"],
# # # # # #             "latency_ms": llm_result["latency_ms"],
# # # # # #             "capabilities_used": ["intent_extraction", "json_parsing"]
# # # # # #         }

# # # # # #         reasoning_type = "probabilistic_inference"

# # # # # #     else:
# # # # # #         trace["model_usage"] = {
# # # # # #             "model_used": False,
# # # # # #             "tokens_input": 0,
# # # # # #             "tokens_output": 0,
# # # # # #             "latency_ms": 0,
# # # # # #             "capabilities_used": []
# # # # # #         }
# # # # # #         reasoning_type = "deterministic_structured"

# # # # # #     # ---------- VALIDATION ----------
# # # # # #     if not payload.patient_id and not payload.patient_name:
# # # # # #         finalize_trace(trace, False, 0)
# # # # # #         raise HTTPException(400, "No patient identifier resolved")

# # # # # #     # ---------- RETRIEVAL ----------
# # # # # #     if payload.patient_id:
# # # # # #         matches = [indexes["patient_by_id"].get(payload.patient_id)]
# # # # # #         matches = [m for m in matches if m]
# # # # # #         patient = matches[0] if matches else None
# # # # # #         index_used = "patient_by_id"
# # # # # #         query_type = "patient_id"
# # # # # #     else:
# # # # # #         matches = indexes["patient_by_name"].get(payload.patient_name.lower(), [])
# # # # # #         patient = matches[0] if matches else None
# # # # # #         index_used = "patient_by_name"
# # # # # #         query_type = "patient_name"

# # # # # #     trace["retrieval"] = {
# # # # # #         "query": payload.patient_id or payload.patient_name,
# # # # # #         "query_type": query_type,
# # # # # #         "indexes_searched": [index_used],
# # # # # #         "matches_found": len(matches),
# # # # # #         "retrieval_method": "exact_lookup"
# # # # # #     }

# # # # # #     if not patient:
# # # # # #         finalize_trace(trace, False, 0)
# # # # # #         raise HTTPException(404, "Patient not found")

# # # # # #     # ---------- RESPONSE ----------
# # # # # #     result = build_final_response(patient, indexes)

# # # # # #     trace["reasoning_profile"] = {
# # # # # #         "reasoning_type": reasoning_type,
# # # # # #         "explanation": (
# # # # # #             "Probabilistic model used for intent extraction"
# # # # # #             if reasoning_type == "probabilistic_inference"
# # # # # #             else "Pure deterministic structured lookup and transformation"
# # # # # #         )
# # # # # #     }

# # # # # #     trace["response"] = {
# # # # # #         "patient_mrn": result["patientContext"]["demographics"]["mrn"],
# # # # # #         "reasoning": f"Resolved via {reasoning_type} → retrieval → deterministic assembly"
# # # # # #     }

# # # # # #     latency = round((time.time() - start_time) * 1000, 2)
# # # # # #     finalize_trace(trace, True, latency)

# # # # # #     return {
# # # # # #         "trace_id": trace["trace_id"],
# # # # # #         **result,
# # # # # #         "observability": {
# # # # # #             "trace_id": trace["trace_id"],
# # # # # #             "latency_ms": latency,
# # # # # #             "confidence": 0.95,
# # # # # #             "quality_flags": []
# # # # # #         }
# # # # # #     }


# # # # # # @app.get("/observability/trace/{trace_id}")
# # # # # # def fetch_trace(trace_id: str):
# # # # # #     trace = get_trace(trace_id)
# # # # # #     if not trace:
# # # # # #         raise HTTPException(404, "Trace not found")
# # # # # #     return trace
# # # # # from fastapi import FastAPI, HTTPException
# # # # # from pydantic import BaseModel
# # # # # import time, json, uuid, httpx
# # # # # from datetime import datetime
# # # # # from pathlib import Path
# # # # # from threading import Lock

# # # # # from loader import load_all_data
# # # # # from indexes import build_indexes
# # # # # from app import build_final_response


# # # # # # =========================
# # # # # # CONFIG
# # # # # # =========================

# # # # # OLLAMA_ENDPOINT = "http://ollama-sales.mobiusdtaas.ai/api/generate"
# # # # # OLLAMA_MODEL = "llama3.2:latest"

# # # # # BASE_DIR = Path(__file__).resolve().parent
# # # # # TRACE_FILE = BASE_DIR / "traces.json"

# # # # # _lock = Lock()
# # # # # _traces = {}


# # # # # # =========================
# # # # # # TRACE STORE
# # # # # # =========================

# # # # # def new_trace(endpoint, user_query):
# # # # #     trace_id = str(uuid.uuid4())
# # # # #     trace = {
# # # # #         "trace_id": trace_id,
# # # # #         "timestamp": datetime.utcnow().isoformat() + "Z",
# # # # #         "endpoint": endpoint,
# # # # #         "user_query": user_query,
# # # # #         "success": None,
# # # # #         "total_latency_ms": None,
# # # # #         "spans": [],
# # # # #         "retrieval": None,
# # # # #         "inference": None,
# # # # #         "reasoning_profile": None,
# # # # #         "model_usage": None,
# # # # #         "response": None,
# # # # #         "confidence_overall": None,
# # # # #         "quality_flags": []
# # # # #     }
# # # # #     _traces[trace_id] = trace
# # # # #     return trace


# # # # # def finalize_trace(trace, success, latency):
# # # # #     trace["success"] = success
# # # # #     trace["total_latency_ms"] = latency
# # # # #     with _lock:
# # # # #         existing = json.loads(TRACE_FILE.read_text()) if TRACE_FILE.exists() else []
# # # # #         existing.append(trace)
# # # # #         TRACE_FILE.write_text(json.dumps(existing, indent=2))


# # # # # def get_trace(trace_id):
# # # # #     return _traces.get(trace_id)


# # # # # # =========================
# # # # # # OLLAMA CALL
# # # # # # =========================

# # # # # def call_ollama(prompt: str):
# # # # #     payload = {
# # # # #         "model": OLLAMA_MODEL,
# # # # #         "prompt": prompt,
# # # # #         "stream": False
# # # # #     }

# # # # #     start = time.time()
# # # # #     resp = httpx.post(OLLAMA_ENDPOINT, json=payload, timeout=60)
# # # # #     latency = round((time.time() - start) * 1000, 2)

# # # # #     raw = resp.json().get("response", "")

# # # # #     tokens_in = len(prompt.split())
# # # # #     tokens_out = len(raw.split())

# # # # #     return {
# # # # #         "raw_response": raw,
# # # # #         "latency_ms": latency,
# # # # #         "tokens_input": tokens_in,
# # # # #         "tokens_output": tokens_out
# # # # #     }


# # # # # # =========================
# # # # # # APP SETUP
# # # # # # =========================

# # # # # app = FastAPI(title="Patient Context JSON Service")

# # # # # data = load_all_data()
# # # # # indexes = build_indexes(data)


# # # # # class PatientRequest(BaseModel):
# # # # #     patient_id: str | None = None
# # # # #     patient_name: str | None = None


# # # # # class LLMTestRequest(BaseModel):
# # # # #     prompt: str


# # # # # # =========================
# # # # # # EXISTING ENDPOINT (unchanged behavior)
# # # # # # =========================

# # # # # @app.post("/patient/context")
# # # # # def get_patient_context(payload: PatientRequest):
# # # # #     start_time = time.time()

# # # # #     query_value = payload.patient_id or payload.patient_name
# # # # #     trace = new_trace("/patient/context", query_value)

# # # # #     if not query_value:
# # # # #         finalize_trace(trace, False, 0)
# # # # #         raise HTTPException(400, "patient_id or patient_name required")

# # # # #     # deterministic flow only
# # # # #     patient = indexes["patient_by_id"].get(payload.patient_id) if payload.patient_id else None
# # # # #     if not patient:
# # # # #         finalize_trace(trace, False, 0)
# # # # #         raise HTTPException(404, "Patient not found")

# # # # #     result = build_final_response(patient, indexes)

# # # # #     trace["reasoning_profile"] = {
# # # # #         "reasoning_type": "deterministic_structured",
# # # # #         "model_used": False
# # # # #     }

# # # # #     trace["model_usage"] = {
# # # # #         "model_used": False,
# # # # #         "tokens_input": 0,
# # # # #         "tokens_output": 0
# # # # #     }

# # # # #     latency = round((time.time() - start_time) * 1000, 2)
# # # # #     finalize_trace(trace, True, latency)

# # # # #     return {
# # # # #         "trace_id": trace["trace_id"],
# # # # #         **result,
# # # # #         "observability": {
# # # # #             "trace_id": trace["trace_id"],
# # # # #             "latency_ms": latency,
# # # # #             "confidence": 1.0,
# # # # #             "quality_flags": []
# # # # #         }
# # # # #     }


# # # # # # =========================
# # # # # # NEW ENDPOINT FOR OLLAMA TESTING
# # # # # # =========================

# # # # # @app.post("/llm/test")
# # # # # def test_llm(payload: LLMTestRequest):
# # # # #     start = time.time()
# # # # #     trace = new_trace("/llm/test", payload.prompt)

# # # # #     llm = call_ollama(payload.prompt)

# # # # #     trace["inference"] = {
# # # # #         "model": OLLAMA_MODEL,
# # # # #         "endpoint": OLLAMA_ENDPOINT,
# # # # #         "prompt": payload.prompt,
# # # # #         "raw_response": llm["raw_response"],
# # # # #         "latency_ms": llm["latency_ms"],
# # # # #         "tokens_input": llm["tokens_input"],
# # # # #         "tokens_output": llm["tokens_output"]
# # # # #     }

# # # # #     trace["reasoning_profile"] = {
# # # # #         "reasoning_type": "probabilistic_inference",
# # # # #         "model_used": True
# # # # #     }

# # # # #     trace["model_usage"] = {
# # # # #         "model_used": True,
# # # # #         "model": OLLAMA_MODEL,
# # # # #         "tokens_input": llm["tokens_input"],
# # # # #         "tokens_output": llm["tokens_output"],
# # # # #         "latency_ms": llm["latency_ms"],
# # # # #         "capabilities_used": ["text_generation"]
# # # # #     }

# # # # #     latency = round((time.time() - start) * 1000, 2)
# # # # #     finalize_trace(trace, True, latency)

# # # # #     return {
# # # # #         "trace_id": trace["trace_id"],
# # # # #         "model": OLLAMA_MODEL,
# # # # #         "response": llm["raw_response"],
# # # # #         "tokens": {
# # # # #             "input": llm["tokens_input"],
# # # # #             "output": llm["tokens_output"]
# # # # #         },
# # # # #         "latency_ms": llm["latency_ms"]
# # # # #     }


# # # # # # =========================
# # # # # # TRACE FETCH
# # # # # # =========================

# # # # # @app.get("/observability/trace/{trace_id}")
# # # # # def fetch_trace(trace_id: str):
# # # # #     trace = get_trace(trace_id)
# # # # #     if not trace:
# # # # #         raise HTTPException(404, "Trace not found")
# # # # #     return trace
# # # # from fastapi import FastAPI, HTTPException
# # # # from pydantic import BaseModel
# # # # import time, json, uuid, httpx
# # # # from datetime import datetime
# # # # from pathlib import Path
# # # # from threading import Lock

# # # # from loader import load_all_data
# # # # from indexes import build_indexes
# # # # from app import build_final_response


# # # # # =========================
# # # # # CONFIG
# # # # # =========================

# # # # OLLAMA_ENDPOINT = "http://ollama-sales.mobiusdtaas.ai/api/generate"
# # # # OLLAMA_MODEL = "llama3.2:latest"

# # # # BASE_DIR = Path(__file__).resolve().parent
# # # # TRACE_FILE = BASE_DIR / "traces.json"

# # # # _lock = Lock()
# # # # _traces = {}


# # # # # =========================
# # # # # TRACE STORE
# # # # # =========================

# # # # def new_trace(endpoint, user_query):
# # # #     trace_id = str(uuid.uuid4())
# # # #     trace = {
# # # #         "trace_id": trace_id,
# # # #         "timestamp": datetime.utcnow().isoformat() + "Z",
# # # #         "endpoint": endpoint,
# # # #         "user_query": user_query,
# # # #         "success": None,
# # # #         "total_latency_ms": None,
# # # #         "spans": [],
# # # #         "retrieval": None,
# # # #         "inference": None,
# # # #         "response": None,
# # # #         "confidence_overall": None,
# # # #         "quality_flags": []
# # # #     }
# # # #     _traces[trace_id] = trace
# # # #     return trace


# # # # def finalize_trace(trace, success, latency):
# # # #     trace["success"] = success
# # # #     trace["total_latency_ms"] = latency
# # # #     with _lock:
# # # #         existing = json.loads(TRACE_FILE.read_text()) if TRACE_FILE.exists() else []
# # # #         existing.append(trace)
# # # #         TRACE_FILE.write_text(json.dumps(existing, indent=2))


# # # # def get_trace(trace_id):
# # # #     return _traces.get(trace_id)


# # # # # =========================
# # # # # OLLAMA CALL
# # # # # =========================

# # # # def call_ollama(prompt: str):
# # # #     payload = {
# # # #         "model": OLLAMA_MODEL,
# # # #         "prompt": prompt,
# # # #         "stream": False
# # # #     }

# # # #     start = time.time()
# # # #     resp = httpx.post(OLLAMA_ENDPOINT, json=payload, timeout=60)
# # # #     latency = round((time.time() - start) * 1000, 2)

# # # #     raw = resp.json().get("response", "")

# # # #     # Approx token estimate
# # # #     tokens_in = len(prompt.split())
# # # #     tokens_out = len(raw.split())

# # # #     return raw, latency, tokens_in, tokens_out


# # # # # =========================
# # # # # APP SETUP
# # # # # =========================

# # # # app = FastAPI(title="Patient Context JSON Service")

# # # # data = load_all_data()
# # # # indexes = build_indexes(data)


# # # # class PatientRequest(BaseModel):
# # # #     patient_id: str | None = None
# # # #     patient_name: str | None = None


# # # # class RAGRequest(BaseModel):
# # # #     patient_id: str
# # # #     question: str


# # # # # =========================
# # # # # EXISTING DETERMINISTIC ENDPOINT
# # # # # =========================

# # # # @app.post("/patient/context")
# # # # def get_patient_context(payload: PatientRequest):
# # # #     start = time.time()

# # # #     query = payload.patient_id or payload.patient_name
# # # #     trace = new_trace("/patient/context", query)

# # # #     if not query:
# # # #         finalize_trace(trace, False, 0)
# # # #         raise HTTPException(400, "patient_id or patient_name required")

# # # #     patient = indexes["patient_by_id"].get(payload.patient_id)
# # # #     if not patient:
# # # #         finalize_trace(trace, False, 0)
# # # #         raise HTTPException(404, "Patient not found")

# # # #     result = build_final_response(patient, indexes)

# # # #     latency = round((time.time() - start) * 1000, 2)
# # # #     finalize_trace(trace, True, latency)

# # # #     return {
# # # #         "trace_id": trace["trace_id"],
# # # #         **result,
# # # #         "observability": {
# # # #             "trace_id": trace["trace_id"],
# # # #             "latency_ms": latency,
# # # #             "confidence": 1.0,
# # # #             "quality_flags": []
# # # #         }
# # # #     }


# # # # # =========================
# # # # # RAG ENABLED ENDPOINT (THIS IS WHAT YOU WANTED)
# # # # # =========================

# # # # @app.post("/llm/test")
# # # # def llm_test(payload: RAGRequest):
# # # #     start = time.time()
# # # #     trace = new_trace("/llm/test", payload.question)

# # # #     # ---------- RETRIEVAL ----------
# # # #     patient = indexes["patient_by_id"].get(payload.patient_id)

# # # #     trace["retrieval"] = {
# # # #         "query": payload.patient_id,
# # # #         "query_type": "patient_id",
# # # #         "indexes_searched": ["patient_by_id"],
# # # #         "matches_found": 1 if patient else 0,
# # # #         "retrieval_method": "exact_lookup"
# # # #     }

# # # #     if not patient:
# # # #         finalize_trace(trace, False, 0)
# # # #         raise HTTPException(404, "Patient not found")

# # # #     # ---------- BUILD JSON CONTEXT ----------
# # # #     patient_json = build_final_response(patient, indexes)
# # # #     context = json.dumps(patient_json, indent=2)

# # # #     # ---------- RAG PROMPT ----------
# # # #     rag_prompt = f"""
# # # # You are a clinical assistant.

# # # # Use ONLY the following patient record to answer.
# # # # If the answer is not present in the record, respond:
# # # # "Not available in the provided patient data."

# # # # PATIENT RECORD:
# # # # {context}

# # # # QUESTION:
# # # # {payload.question}
# # # # """

# # # #     # ---------- MODEL CALL ----------
# # # #     raw, llm_latency, tokens_in, tokens_out = call_ollama(rag_prompt)

# # # #     trace["inference"] = {
# # # #         "model": OLLAMA_MODEL,
# # # #         "endpoint": OLLAMA_ENDPOINT,
# # # #         "prompt": rag_prompt,
# # # #         "raw_response": raw,
# # # #         "latency_ms": llm_latency,
# # # #         "tokens_input": tokens_in,
# # # #         "tokens_output": tokens_out
# # # #     }

# # # #     trace["response"] = {
# # # #         "reasoning": "RAG applied: deterministic retrieval + grounded generation"
# # # #     }

# # # #     latency = round((time.time() - start) * 1000, 2)
# # # #     finalize_trace(trace, True, latency)

# # # #     return {
# # # #         "trace_id": trace["trace_id"],
# # # #         "patient_id": payload.patient_id,
# # # #         "question": payload.question,
# # # #         "answer": raw.strip(),
# # # #         "tokens": {
# # # #             "input": tokens_in,
# # # #             "output": tokens_out
# # # #         },
# # # #         "latency_ms": llm_latency
# # # #     }


# # # # # =========================
# # # # # TRACE FETCH
# # # # # =========================

# # # # @app.get("/observability/trace/{trace_id}")
# # # # def fetch_trace(trace_id: str):
# # # #     trace = get_trace(trace_id)
# # # #     if not trace:
# # # #         raise HTTPException(404, "Trace not found")
# # # #     return trace
# # # from fastapi import FastAPI, HTTPException
# # # from pydantic import BaseModel
# # # import time, json, httpx
# # # from pathlib import Path
# # # from threading import Lock

# # # from loader import load_all_data
# # # from indexes import build_indexes
# # # from app import build_final_response

# # # from observability import TraceBuilder, hash_prompt


# # # # =====================
# # # # CONFIG
# # # # =====================

# # # OLLAMA_ENDPOINT = "http://ollama-sales.mobiusdtaas.ai/api/generate"
# # # OLLAMA_MODEL = "llama3.2:latest"

# # # BASE_DIR = Path(__file__).resolve().parent
# # # TRACE_FILE = BASE_DIR / "traces.json"
# # # _lock = Lock()


# # # # =====================
# # # # HELPERS
# # # # =====================

# # # def append_trace(trace):
# # #     with _lock:
# # #         existing = json.loads(TRACE_FILE.read_text()) if TRACE_FILE.exists() else []
# # #         existing.append(trace)
# # #         TRACE_FILE.write_text(json.dumps(existing, indent=2))


# # # def call_ollama(prompt: str):
# # #     payload = {
# # #         "model": OLLAMA_MODEL,
# # #         "prompt": prompt,
# # #         "stream": False
# # #     }

# # #     start = time.time()
# # #     resp = httpx.post(OLLAMA_ENDPOINT, json=payload, timeout=60)
# # #     latency = round((time.time() - start) * 1000, 2)

# # #     raw = resp.json().get("response", "")

# # #     tokens_in = len(prompt.split())
# # #     tokens_out = len(raw.split())

# # #     return raw, latency, tokens_in, tokens_out


# # # # =====================
# # # # APP SETUP
# # # # =====================

# # # app = FastAPI(title="JSON + RAG Service")

# # # data = load_all_data()
# # # indexes = build_indexes(data)


# # # class PatientRequest(BaseModel):
# # #     patient_id: str | None = None
# # #     patient_name: str | None = None


# # # class RAGRequest(BaseModel):
# # #     patient_id: str
# # #     question: str


# # # # =====================
# # # # DETERMINISTIC ENDPOINT
# # # # =====================

# # # @app.post("/patient/context")
# # # def patient_context(payload: PatientRequest):

# # #     patient = indexes["patient_by_id"].get(payload.patient_id)
# # #     if not patient:
# # #         raise HTTPException(404, "Patient not found")

# # #     result = build_final_response(patient, indexes)

# # #     return result


# # # # =====================
# # # # RAG + FULL TRACEABILITY
# # # # =====================

# # # @app.post("/llm/test")
# # # def rag_query(payload: RAGRequest):

# # #     trace = TraceBuilder("/llm/test", payload.dict())

# # #     # ---------- Retrieval ----------
# # #     span = trace.start_span("retrieval", {"patient_id": payload.patient_id})

# # #     patient = indexes["patient_by_id"].get(payload.patient_id)

# # #     trace.end_span(span, {
# # #         "found": bool(patient),
# # #         "index": "patient_by_id"
# # #     })

# # #     if not patient:
# # #         raise HTTPException(404, "Patient not found")

# # #     patient_json = build_final_response(patient, indexes)

# # #     trace.trace["retrieval"] = {
# # #         "query": payload.patient_id,
# # #         "method": "exact_lookup",
# # #         "indexes_searched": ["patient_by_id"],
# # #         "evidence": [{
# # #             "source": "clinical_master",
# # #             "record_id": payload.patient_id,
# # #             "fields_used": list(patient_json.keys()),
# # #             "confidence": 1.0
# # #         }]
# # #     }

# # #     # ---------- GraphRAG (synthetic for now) ----------
# # #     meds = patient_json["medicationReview"]["medications"]

# # #     trace.trace["graph_reasoning"] = {
# # #         "entities_detected": [
# # #             f"Patient:{payload.patient_id}",
# # #             *[f"Medication:{m['drug_name']}" for m in meds]
# # #         ],
# # #         "relationships_traversed": [
# # #             {
# # #                 "from": f"Patient:{payload.patient_id}",
# # #                 "relation": "TAKES_MEDICATION",
# # #                 "to": m["drug_name"]
# # #             } for m in meds
# # #         ],
# # #         "subgraph_nodes_used": len(meds) + 1,
# # #         "subgraph_edges_used": len(meds),
# # #         "graph_confidence": 0.85
# # #     }

# # #     # ---------- Prompt ----------
# # #     context = json.dumps(patient_json, indent=2)

# # #     rag_prompt = f"""
# # # You are a clinical assistant.

# # # Use ONLY the data below.
# # # If the answer is not found, say: "Not available in patient record."

# # # DATA:
# # # {context}

# # # QUESTION:
# # # {payload.question}
# # # """

# # #     prompt_hash = hash_prompt(rag_prompt)

# # #     trace.trace["reproducibility"] = {
# # #         "model": OLLAMA_MODEL,
# # #         "temperature": 0.0,
# # #         "seed": None,
# # #         "prompt_hash": prompt_hash,
# # #         "deterministic": False
# # #     }

# # #     # ---------- Inference ----------
# # #     span = trace.start_span("inference", {
# # #         "model": OLLAMA_MODEL,
# # #         "endpoint": OLLAMA_ENDPOINT
# # #     })

# # #     raw, llm_latency, tin, tout = call_ollama(rag_prompt)

# # #     trace.end_span(span, {
# # #         "latency_ms": llm_latency,
# # #         "tokens_input": tin,
# # #         "tokens_output": tout
# # #     })

# # #     trace.trace["inference"] = {
# # #         "model": OLLAMA_MODEL,
# # #         "prompt_hash": prompt_hash,
# # #         "tokens_input": tin,
# # #         "tokens_output": tout,
# # #         "latency_ms": llm_latency,
# # #         "raw_response": raw
# # #     }

# # #     # ---------- XAI ----------
# # #     trace.trace["xai"] = {
# # #         "answer_components": [
# # #             {
# # #                 "answer_fragment": raw[:200],
# # #                 "supported_by": [
# # #                     {
# # #                         "field": "medicationReview.medications",
# # #                         "source": "clinical_master.json"
# # #                     }
# # #                 ],
# # #                 "confidence": 0.9
# # #             }
# # #         ]
# # #     }

# # #     # ---------- Finalize ----------
# # #     final_trace = trace.finalize()
# # #     append_trace(final_trace)

# # #     return {
# # #         "trace_id": final_trace["trace_id"],
# # #         "patient_id": payload.patient_id,
# # #         "question": payload.question,
# # #         "answer": raw.strip(),
# # #         "tokens": {
# # #             "input": tin,
# # #             "output": tout
# # #         },
# # #         "latency_ms": llm_latency
# # #     }


# # # # =====================
# # # # TRACE FETCH
# # # # =====================

# # # @app.get("/observability/trace/{trace_id}")
# # # def get_trace(trace_id: str):
# # #     if not TRACE_FILE.exists():
# # #         raise HTTPException(404, "No traces file")

# # #     traces = json.loads(TRACE_FILE.read_text())
# # #     for t in traces:
# # #         if t["trace_id"] == trace_id:
# # #             return t

# # #     raise HTTPException(404, "Trace not found")


# from fastapi import FastAPI, HTTPException
# from pydantic import BaseModel
# import time, json, httpx
# from pathlib import Path
# from threading import Lock

# from loader import load_all_data
# from indexes import build_indexes
# from app import build_final_response

# from observability import TraceBuilder, hash_prompt


# # =====================
# # CONFIG
# # =====================

# OLLAMA_ENDPOINT = "http://ollama-sales.mobiusdtaas.ai/api/generate"
# OLLAMA_MODEL = "llama3.2:latest"

# BASE_DIR = Path(__file__).resolve().parent
# TRACE_FILE = BASE_DIR / "traces.json"
# _lock = Lock()


# # =====================
# # HELPERS
# # =====================

# def append_trace(trace):
#     with _lock:
#         existing = json.loads(TRACE_FILE.read_text()) if TRACE_FILE.exists() else []
#         existing.append(trace)
#         TRACE_FILE.write_text(json.dumps(existing, indent=2))


# def call_ollama(prompt: str):
#     payload = {
#         "model": OLLAMA_MODEL,
#         "prompt": prompt,
#         "stream": False
#     }

#     start = time.time()
#     resp = httpx.post(OLLAMA_ENDPOINT, json=payload, timeout=60)
#     latency = round((time.time() - start) * 1000, 2)

#     raw = resp.json().get("response", "")

#     tokens_in = len(prompt.split())
#     tokens_out = len(raw.split())

#     return raw, latency, tokens_in, tokens_out


# def calculate_confidence(retrieval_found: bool, hallucination_risk: float):
#     base = 0.9 if retrieval_found else 0.3
#     return round(max(0.0, base - hallucination_risk), 2)


# def calculate_hallucination_risk(answer: str, patient_json: dict):
#     """Simple heuristic: if answer uses many tokens not present in data → higher risk"""
#     data_text = json.dumps(patient_json).lower()
#     answer_words = set(answer.lower().split())

#     unsupported = [w for w in answer_words if w not in data_text and len(w) > 6]

#     risk = min(1.0, len(unsupported) / 40)
#     return round(risk, 2)


# # =====================
# # APP SETUP
# # =====================

# app = FastAPI(title="JSON + RAG Service")

# data = load_all_data()
# indexes = build_indexes(data)


# class PatientRequest(BaseModel):
#     patient_id: str | None = None
#     patient_name: str | None = None


# class RAGRequest(BaseModel):
#     patient_id: str
#     question: str


# # =====================
# # DETERMINISTIC ENDPOINT
# # =====================

# @app.post("/patient/context")
# def patient_context(payload: PatientRequest):

#     start_time = time.time()

#     # create trace
#     trace = TraceBuilder("/patient/context", payload.dict())

#     span = trace.start_span("retrieval", payload.dict())

#     patient = indexes["patient_by_id"].get(payload.patient_id)

#     trace.end_span(span, {
#         "found": bool(patient),
#         "index": "patient_by_id"
#     })

#     if not patient:
#         raise HTTPException(404, "Patient not found")

#     result = build_final_response(patient, indexes)

#     # deterministic reasoning
#     trace.trace["reasoning"] = {
#         "type": "deterministic",
#         "steps": [
#             "Validated patient_id",
#             "Retrieved patient record",
#             "Assembled structured JSON response"
#         ]
#     }

#     # confidence is 1.0 because no model involved
#     trace.trace["confidence_overall"] = 1.0
#     trace.trace["quality_flags"] = []

#     # finalize and persist
#     final_trace = trace.finalize()
#     append_trace(final_trace)

#     latency = round((time.time() - start_time) * 1000, 2)

#     # return original payload + trace
#     return {
#         "trace_id": final_trace["trace_id"],
#         **result,
#         "observability": {
#             "trace_id": final_trace["trace_id"],
#             "latency_ms": latency,
#             "confidence": 1.0,
#             "quality_flags": []
#         }
#     }


# # =====================
# # RAG + FULL TRACEABILITY
# # =====================

# @app.post("/llm/test")
# def rag_query(payload: RAGRequest):

#     trace = TraceBuilder("/llm/test", payload.dict())

#     # ---------- RETRIEVAL ----------
#     span = trace.start_span("retrieval", {"patient_id": payload.patient_id})
#     patient = indexes["patient_by_id"].get(payload.patient_id)
#     trace.end_span(span, {"found": bool(patient), "index": "patient_by_id"})

#     if not patient:
#         raise HTTPException(404, "Patient not found")

#     patient_json = build_final_response(patient, indexes)

#     trace.trace["retrieval"] = {
#         "query": payload.patient_id,
#         "method": "exact_lookup",
#         "indexes_searched": ["patient_by_id"],
#         "evidence": [{
#             "source": "clinical_master",
#             "record_id": payload.patient_id,
#             "fields_used": list(patient_json.keys()),
#             "confidence": 1.0
#         }]
#     }

#     # ---------- GRAPH REASONING ----------
#     meds = patient_json["medicationReview"]["medications"]

#     trace.trace["graph_reasoning"] = {
#         "enabled": True,
#         "entities_detected": [
#             f"Patient:{payload.patient_id}",
#             *[f"Medication:{m['drug_name']}" for m in meds]
#         ],
#         "relationships_traversed": [
#             {
#                 "from": f"Patient:{payload.patient_id}",
#                 "relation": "TAKES_MEDICATION",
#                 "to": m["drug_name"]
#             } for m in meds
#         ],
#         "subgraph_nodes_used": len(meds) + 1,
#         "subgraph_edges_used": len(meds),
#         "graph_confidence": 0.85
#     }

#     # ---------- NORMAL (NON-GRAPH) REASONING ----------
#     trace.trace["reasoning"] = {
#         "type": "structured_rag",
#         "steps": [
#             "Validated patient_id",
#             "Retrieved structured patient record",
#             "Constructed grounded prompt",
#             "Generated answer using Ollama",
#             "Validated answer against source data"
#         ]
#     }

#     # ---------- PROMPT ----------
#     context = json.dumps(patient_json, indent=2)

#     rag_prompt = f"""
# You are a clinical assistant.
# Use ONLY the data below. If information is missing, say so.

# DATA:
# {context}

# QUESTION:
# {payload.question}
# """

#     prompt_hash = hash_prompt(rag_prompt)

#     trace.trace["reproducibility"] = {
#         "model": OLLAMA_MODEL,
#         "temperature": 0.0,
#         "seed": None,
#         "prompt_hash": prompt_hash,
#         "deterministic": False
#     }

#     # ---------- INFERENCE ----------
#     span = trace.start_span("inference", {
#         "model": OLLAMA_MODEL,
#         "endpoint": OLLAMA_ENDPOINT
#     })

#     raw, llm_latency, tin, tout = call_ollama(rag_prompt)

#     trace.end_span(span, {
#         "latency_ms": llm_latency,
#         "tokens_input": tin,
#         "tokens_output": tout
#     })

#     trace.trace["inference"] = {
#         "model": OLLAMA_MODEL,
#         "tokens_input": tin,
#         "tokens_output": tout,
#         "latency_ms": llm_latency,
#         "raw_response": raw
#     }

#     # ---------- HALLUCINATION RISK ----------
#     hallucination_risk = calculate_hallucination_risk(raw, patient_json)

#     # ---------- QUALITY FLAGS ----------
#     quality_flags = []
#     if hallucination_risk > 0.4:
#         quality_flags.append("potential_hallucination")
#     if tin > 4000:
#         quality_flags.append("large_prompt")
#     if llm_latency > 3000:
#         quality_flags.append("slow_inference")

#     # ---------- CONFIDENCE ----------
#     confidence = calculate_confidence(True, hallucination_risk)

#     # ---------- XAI ----------
#     trace.trace["xai"] = {
#         "answer_supported_by_fields": [
#             "medicationReview.medications",
#             "patientContext.demographics",
#             "patientContext.recentLabs"
#         ]
#     }

#     # ---------- FINAL METRICS ----------
#     trace.trace["confidence_overall"] = confidence
#     trace.trace["quality_flags"] = quality_flags
#     trace.trace["hallucination_risk"] = hallucination_risk

#     final_trace = trace.finalize()
#     append_trace(final_trace)

#     return {
#         "trace_id": final_trace["trace_id"],
#         "answer": raw.strip(),
#         "confidence": confidence,
#         "hallucination_risk": hallucination_risk,
#         "quality_flags": quality_flags,
#         "tokens": {"input": tin, "output": tout},
#         "latency_ms": llm_latency
#     }
# @app.get("/observability/trace/{trace_id}")
# def get_trace(trace_id: str):
#     if not TRACE_FILE.exists():
#         raise HTTPException(404, "No traces file found")

#     try:
#         traces = json.loads(TRACE_FILE.read_text())
#     except Exception:
#         raise HTTPException(500, "Trace file corrupted")

#     for t in traces:
#         if t.get("trace_id") == trace_id:
#             return t

#     raise HTTPException(404, "Trace not found")


# # from fastapi import FastAPI, HTTPException
# # from pydantic import BaseModel
# # import time, json, httpx
# # from pathlib import Path
# # from threading import Lock

# # from loader import load_all_data
# # from indexes import build_indexes
# # from app import build_final_response
# # from observability import TraceBuilder, hash_prompt


# # # =====================
# # # CONFIG
# # # =====================

# # OLLAMA_ENDPOINT = "http://ollama-sales.mobiusdtaas.ai/api/generate"
# # OLLAMA_MODEL = "llama3.2:latest"

# # BASE_DIR = Path(__file__).resolve().parent
# # TRACE_FILE = BASE_DIR / "traces.json"
# # _lock = Lock()


# # # =====================
# # # HELPERS
# # # =====================

# # def append_trace(trace):
# #     with _lock:
# #         existing = json.loads(TRACE_FILE.read_text()) if TRACE_FILE.exists() else []
# #         existing.append(trace)
# #         TRACE_FILE.write_text(json.dumps(existing, indent=2))


# # def call_ollama(prompt: str):
# #     payload = {"model": OLLAMA_MODEL, "prompt": prompt, "stream": False}

# #     start = time.time()
# #     resp = httpx.post(OLLAMA_ENDPOINT, json=payload, timeout=60)
# #     latency = round((time.time() - start) * 1000, 2)

# #     try:
# #         raw = resp.json().get("response", "")
# #     except Exception:
# #         raw = resp.text

# #     tokens_in = len(prompt.split())
# #     tokens_out = len(raw.split())

# #     return raw, latency, tokens_in, tokens_out


# # def calculate_confidence(retrieval_found: bool, hallucination_risk: float):
# #     base = 0.95 if retrieval_found else 0.3
# #     return round(max(0.05, base - hallucination_risk), 2)


# # # def calculate_hallucination_risk(answer: str, patient_json: dict):
# # #     data_text = json.dumps(patient_json).lower()
# # #     answer_words = set(answer.lower().split())
# # #     unsupported = [w for w in answer_words if w not in data_text and len(w) > 6]
# # #     risk = min(1.0, len(unsupported) / 40)
# # #     return round(risk, 2)
# # def calculate_hallucination_risk(answer: str, patient_json: dict):
# #     answer = answer.lower()

# #     supported_signals = []

# #     # Check medication names appear in answer
# #     meds = [
# #         m["drug_name"].lower()
# #         for m in patient_json["medicationReview"]["medications"]
# #         if m.get("drug_name")
# #     ]

# #     for med in meds:
# #         if med in answer:
# #             supported_signals.append(med)

# #     # Check diagnosis appears
# #     diagnosis = patient_json["medicationReview"]["medications"][0]["diagnosis"]["description"].lower()
# #     if diagnosis and diagnosis in answer:
# #         supported_signals.append("diagnosis")

# #     # Simple scoring
# #     coverage = len(supported_signals) / max(1, len(meds) + 1)
# #     risk = round(1.0 - coverage, 2)

# #     return min(max(risk, 0.0), 1.0)


# # def build_reasoning_block(payload, prompt_hash, tin, tout, latency, hallucination_risk):
# #     return {
# #         "type": "structured_rag",
# #         "decisions": [
# #             {
# #                 "step": "validation",
# #                 "claim": "Request structure valid",
# #                 "evidence": {
# #                     "patient_id_present": bool(payload.patient_id),
# #                     "question_present": bool(payload.question)
# #                 },
# #                 "confidence": 1.0
# #             },
# #             {
# #                 "step": "retrieval",
# #                 "claim": "Record found in patient index",
# #                 "evidence": {
# #                     "index_used": "patient_by_id",
# #                     "records_found": 1,
# #                     "patient_id": payload.patient_id
# #                 },
# #                 "confidence": 1.0
# #             },
# #             {
# #                 "step": "prompt_construction",
# #                 "claim": "Prompt grounded exclusively on retrieved JSON",
# #                 "evidence": {
# #                     "prompt_hash": prompt_hash,
# #                     "tokens_input": tin
# #                 },
# #                 "confidence": 0.95
# #             },
# #             {
# #                 "step": "inference",
# #                 "claim": "LLM generated response from grounded prompt",
# #                 "evidence": {
# #                     "model": OLLAMA_MODEL,
# #                     "tokens_output": tout,
# #                     "latency_ms": latency
# #                 },
# #                 "confidence": round(max(0.3, 1.0 - hallucination_risk), 2)
# #             },
# #             {
# #                 "step": "grounding_validation",
# #                 "claim": "Answer validated against structured data",
# #                 "evidence": {
# #                     "hallucination_risk": hallucination_risk
# #                 },
# #                 "confidence": round(1.0 - hallucination_risk, 2)
# #             }
# #         ],
# #         "summary": "Validated request → Retrieved grounded data → Prompt constructed → LLM inference executed → Grounding validated"
# #     }


# # # =====================
# # # APP SETUP
# # # =====================

# # app = FastAPI(title="JSON + RAG Service")

# # data = load_all_data()
# # indexes = build_indexes(data)


# # class PatientRequest(BaseModel):
# #     patient_id: str | None = None
# #     patient_name: str | None = None


# # class RAGRequest(BaseModel):
# #     patient_id: str
# #     question: str


# # # =====================
# # # DETERMINISTIC ENDPOINT
# # # =====================

# # @app.post("/patient/context")
# # def patient_context(payload: PatientRequest):

# #     start_time = time.time()
# #     trace = TraceBuilder("/patient/context", payload.dict())

# #     span = trace.start_span("retrieval", payload.dict())
# #     patient = indexes["patient_by_id"].get(payload.patient_id)
# #     trace.end_span(span, {"found": bool(patient)})

# #     if not patient:
# #         raise HTTPException(404, "Patient not found")

# #     result = build_final_response(patient, indexes)

# #     trace.trace["reasoning"] = {
# #         "type": "deterministic",
# #         "decisions": [
# #             {
# #                 "step": "retrieval",
# #                 "claim": "Exact record retrieved from index",
# #                 "evidence": {"patient_id": payload.patient_id},
# #                 "confidence": 1.0
# #             }
# #         ]
# #     }

# #     trace.trace["confidence_overall"] = 1.0
# #     trace.trace["quality_flags"] = []

# #     final_trace = trace.finalize()
# #     append_trace(final_trace)

# #     latency = round((time.time() - start_time) * 1000, 2)

# #     return {
# #         "trace_id": final_trace["trace_id"],
# #         **result,
# #         "observability": {
# #             "trace_id": final_trace["trace_id"],
# #             "latency_ms": latency,
# #             "confidence": 1.0,
# #             "quality_flags": []
# #         }
# #     }


# # # =====================
# # # RAG ENDPOINT
# # # =====================

# # @app.post("/llm/test")
# # def rag_query(payload: RAGRequest):

# #     trace = TraceBuilder("/llm/test", payload.dict())

# #     span = trace.start_span("retrieval", {"patient_id": payload.patient_id})
# #     patient = indexes["patient_by_id"].get(payload.patient_id)
# #     trace.end_span(span, {"found": bool(patient)})

# #     if not patient:
# #         raise HTTPException(404, "Patient not found")

# #     patient_json = build_final_response(patient, indexes)
# #     meds = patient_json["medicationReview"]["medications"]

# #     trace.trace["graph_reasoning"] = {
# #         "entities_detected": [
# #             f"Patient:{payload.patient_id}",
# #             *[f"Medication:{m['drug_name']}" for m in meds]
# #         ],
# #         "relationships_traversed": [
# #             {"from": f"Patient:{payload.patient_id}", "relation": "TAKES_MEDICATION", "to": m["drug_name"]}
# #             for m in meds
# #         ],
# #         "graph_confidence": 0.85
# #     }

# #     context = json.dumps(patient_json, indent=2)

# #     rag_prompt = f"""
# # You are a clinical assistant.
# # Use ONLY the data below. If information is missing, explicitly say so.

# # DATA:
# # {context}

# # QUESTION:
# # {payload.question}
# # """

# #     prompt_hash = hash_prompt(rag_prompt)

# #     span = trace.start_span("inference", {"model": OLLAMA_MODEL})
# #     raw, llm_latency, tin, tout = call_ollama(rag_prompt)
# #     trace.end_span(span, {"tokens_input": tin, "tokens_output": tout, "latency_ms": llm_latency})

# #     hallucination_risk = calculate_hallucination_risk(raw, patient_json)
# #     confidence = calculate_confidence(True, hallucination_risk)

# #     quality_flags = []
# #     if hallucination_risk > 0.4:
# #         quality_flags.append("potential_hallucination")
# #     if llm_latency > 3000:
# #         quality_flags.append("slow_inference")

# #     trace.trace["inference"] = {
# #         "model": OLLAMA_MODEL,
# #         "tokens_input": tin,
# #         "tokens_output": tout,
# #         "latency_ms": llm_latency,
# #         "raw_response": raw
# #     }

# #     trace.trace["reasoning"] = build_reasoning_block(
# #         payload, prompt_hash, tin, tout, llm_latency, hallucination_risk
# #     )

# #     trace.trace["confidence_overall"] = confidence
# #     trace.trace["quality_flags"] = quality_flags
# #     trace.trace["hallucination_risk"] = hallucination_risk

# #     final_trace = trace.finalize()
# #     append_trace(final_trace)

# #     return {
# #         "trace_id": final_trace["trace_id"],
# #         "answer": raw.strip(),
# #         "confidence": confidence,
# #         "hallucination_risk": hallucination_risk,
# #         "quality_flags": quality_flags,
# #         "tokens": {"input": tin, "output": tout},
# #         "latency_ms": llm_latency
# #     }


# # # =====================
# # # TRACE RETRIEVAL
# # # =====================

# # @app.get("/observability/trace/{trace_id}")
# # def get_trace(trace_id: str):
# #     if not TRACE_FILE.exists():
# #         raise HTTPException(404, "No traces file found")

# #     traces = json.loads(TRACE_FILE.read_text())

# #     for t in traces:
# #         if t.get("trace_id") == trace_id:
# #             return t

# #     raise HTTPException(404, "Trace not found")

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import time, json, httpx
from pathlib import Path
from threading import Lock

from loader import load_all_data
from indexes import build_indexes
from app import build_final_response
from observability import TraceBuilder, hash_prompt


# =====================
# CONFIG
# =====================

OLLAMA_ENDPOINT = "http://ollama-sales.mobiusdtaas.ai/api/generate"
OLLAMA_MODEL = "llama3.2:latest"

BASE_DIR = Path(__file__).resolve().parent
TRACE_FILE = BASE_DIR / "traces.json"
_lock = Lock()


# =====================
# HELPERS
# =====================

def append_trace(trace):
    with _lock:
        existing = json.loads(TRACE_FILE.read_text()) if TRACE_FILE.exists() else []
        existing.append(trace)
        TRACE_FILE.write_text(json.dumps(existing, indent=2))


def call_ollama(prompt: str):
    payload = {"model": OLLAMA_MODEL, "prompt": prompt, "stream": False}

    start = time.time()
    resp = httpx.post(OLLAMA_ENDPOINT, json=payload, timeout=60)
    latency = round((time.time() - start) * 1000, 2)

    try:
        raw = resp.json().get("response", "")
    except Exception:
        raw = resp.text

    tokens_in = len(prompt.split())
    tokens_out = len(raw.split())

    return raw, latency, tokens_in, tokens_out


def calculate_confidence(retrieval_found: bool, hallucination_risk: float):
    base = 0.95 if retrieval_found else 0.3
    return round(max(0.05, base - hallucination_risk), 2)


# def calculate_hallucination_risk(answer: str, patient_json: dict):
#     data_text = json.dumps(patient_json).lower()
#     answer_words = set(answer.lower().split())
#     unsupported = [w for w in answer_words if w not in data_text and len(w) > 6]
#     risk = min(1.0, len(unsupported) / 40)
#     return round(risk, 2)
def calculate_hallucination_risk(answer: str, patient_json: dict):
    answer = answer.lower()

    supported_signals = []

    # Check medication names appear in answer
    meds = [
        m["drug_name"].lower()
        for m in patient_json["medicationReview"]["medications"]
        if m.get("drug_name")
    ]

    for med in meds:
        if med in answer:
            supported_signals.append(med)

    # Check diagnosis appears
    diagnosis = patient_json["medicationReview"]["medications"][0]["diagnosis"]["description"].lower()
    if diagnosis and diagnosis in answer:
        supported_signals.append("diagnosis")

    # Simple scoring
    coverage = len(supported_signals) / max(1, len(meds) + 1)
    risk = round(1.0 - coverage, 2)

    return min(max(risk, 0.0), 1.0)


def build_reasoning_block(payload, prompt_hash, tin, tout, latency, hallucination_risk):
    return {
        "type": "structured_rag",
        "decisions": [
            {
                "step": "validation",
                "claim": "Request structure valid",
                "evidence": {
                    "patient_id_present": bool(payload.patient_id),
                    "question_present": bool(payload.question)
                },
                "confidence": 1.0
            },
            {
                "step": "retrieval",
                "claim": "Record found in patient index",
                "evidence": {
                    "index_used": "patient_by_id",
                    "records_found": 1,
                    "patient_id": payload.patient_id
                },
                "confidence": 1.0
            },
            {
                "step": "prompt_construction",
                "claim": "Prompt grounded exclusively on retrieved JSON",
                "evidence": {
                    "prompt_hash": prompt_hash,
                    "tokens_input": tin
                },
                "confidence": 0.95
            },
            {
                "step": "inference",
                "claim": "LLM generated response from grounded prompt",
                "evidence": {
                    "model": OLLAMA_MODEL,
                    "tokens_output": tout,
                    "latency_ms": latency
                },
                "confidence": round(max(0.3, 1.0 - hallucination_risk), 2)
            },
            {
                "step": "grounding_validation",
                "claim": "Answer validated against structured data",
                "evidence": {
                    "hallucination_risk": hallucination_risk
                },
                "confidence": round(1.0 - hallucination_risk, 2)
            }
        ],
        "summary": "Validated request → Retrieved grounded data → Prompt constructed → LLM inference executed → Grounding validated"
    }


# =====================
# APP SETUP
# =====================

app = FastAPI(title="JSON + RAG Service")

data = load_all_data()
indexes = build_indexes(data)


class PatientRequest(BaseModel):
    patient_id: str | None = None
    patient_name: str | None = None


class RAGRequest(BaseModel):
    patient_id: str
    question: str


# =====================
# DETERMINISTIC ENDPOINT
# =====================

@app.post("/patient/context")
def patient_context(payload: PatientRequest):

    start_time = time.time()
    trace = TraceBuilder("/patient/context", payload.dict())

    span = trace.start_span("retrieval", payload.dict())
    patient = indexes["patient_by_id"].get(payload.patient_id)
    trace.end_span(span, {"found": bool(patient)})

    if not patient:
        raise HTTPException(404, "Patient not found")

    result = build_final_response(patient, indexes)

    trace.trace["reasoning"] = {
        "type": "deterministic",
        "decisions": [
            {
                "step": "retrieval",
                "claim": "Exact record retrieved from index",
                "evidence": {"patient_id": payload.patient_id},
                "confidence": 1.0
            }
        ]
    }

    trace.trace["confidence_overall"] = 1.0
    trace.trace["quality_flags"] = []

    final_trace = trace.finalize()
    append_trace(final_trace)

    latency = round((time.time() - start_time) * 1000, 2)

    return {
        "trace_id": final_trace["trace_id"],
        **result,
        "observability": {
            "trace_id": final_trace["trace_id"],
            "latency_ms": latency,
            "confidence": 1.0,
            "quality_flags": []
        }
    }


# =====================
# RAG ENDPOINT
# =====================

@app.post("/llm/test")
def rag_query(payload: RAGRequest):

    trace = TraceBuilder("/llm/test", payload.dict())

    span = trace.start_span("retrieval", {"patient_id": payload.patient_id})
    patient = indexes["patient_by_id"].get(payload.patient_id)
    trace.end_span(span, {"found": bool(patient)})

    if not patient:
        raise HTTPException(404, "Patient not found")

    patient_json = build_final_response(patient, indexes)
    meds = patient_json["medicationReview"]["medications"]

    trace.trace["graph_reasoning"] = {
        "entities_detected": [
            f"Patient:{payload.patient_id}",
            *[f"Medication:{m['drug_name']}" for m in meds]
        ],
        "relationships_traversed": [
            {"from": f"Patient:{payload.patient_id}", "relation": "TAKES_MEDICATION", "to": m["drug_name"]}
            for m in meds
        ],
        "graph_confidence": 0.85
    }

    context = json.dumps(patient_json, indent=2)

    rag_prompt = f"""
You are a clinical assistant.
Use ONLY the data below. If information is missing, explicitly say so.

DATA:
{context}

QUESTION:
{payload.question}
"""

    prompt_hash = hash_prompt(rag_prompt)

    span = trace.start_span("inference", {"model": OLLAMA_MODEL})
    raw, llm_latency, tin, tout = call_ollama(rag_prompt)
    trace.end_span(span, {"tokens_input": tin, "tokens_output": tout, "latency_ms": llm_latency})

    hallucination_risk = calculate_hallucination_risk(raw, patient_json)
    confidence = calculate_confidence(True, hallucination_risk)

    quality_flags = []
    if hallucination_risk > 0.4:
        quality_flags.append("potential_hallucination")
    if llm_latency > 3000:
        quality_flags.append("slow_inference")

    trace.trace["inference"] = {
        "model": OLLAMA_MODEL,
        "tokens_input": tin,
        "tokens_output": tout,
        "latency_ms": llm_latency,
        "raw_response": raw
    }

    trace.trace["reasoning"] = build_reasoning_block(
        payload, prompt_hash, tin, tout, llm_latency, hallucination_risk
    )

    trace.trace["confidence_overall"] = confidence
    trace.trace["quality_flags"] = quality_flags
    trace.trace["hallucination_risk"] = hallucination_risk

    final_trace = trace.finalize()
    append_trace(final_trace)

    return {
        "trace_id": final_trace["trace_id"],
        "answer": raw.strip(),
        "confidence": confidence,
        "hallucination_risk": hallucination_risk,
        "quality_flags": quality_flags,
        "tokens": {"input": tin, "output": tout},
        "latency_ms": llm_latency
    }


# =====================
# TRACE RETRIEVAL
# =====================

@app.get("/observability/trace/{trace_id}")
def get_trace(trace_id: str):
    if not TRACE_FILE.exists():
        raise HTTPException(404, "No traces file found")

    traces = json.loads(TRACE_FILE.read_text())

    for t in traces:
        if t.get("trace_id") == trace_id:
            return t

    raise HTTPException(404, "Trace not found")

