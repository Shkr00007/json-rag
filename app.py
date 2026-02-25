# from loader import load_all_data
# from indexes import build_indexes
# from intent import extract_patient_identifier
# from datetime import datetime


# def build_final_response(patient_record, indexes, trace=None):

#     """
#     Build the final output JSON in the EXACT schema required,
#     with provider details resolved from personnel_master.json
#     """

#     medications = []

#     for m in patient_record.get("medication_instruction", []):

#         # ---- resolve provider ----
#         provider_id = (
#             m.get("performing_provider_id")
#             or m.get("ordering_provider_id")
#             or patient_record.get("performing_provider_id")
#         )

#         provider = indexes["provider_by_id"].get(provider_id, {})

#         medications.append({
#             "id": m.get("med_order_id"),
#             "drug_name": m.get("drug_name"),
#             "drug_code": m.get("drug_code"),
#             "dose": m.get("dose"),
#             "frequency": m.get("frequency"),
#             "route": m.get("route"),
#             "form": m.get("form", "Rx"),
#             "start_date": m.get("start_date"),
#             "end_date": m.get("end_date"),
#             "instructions": m.get("instructions"),
#             "status": "Confirmed",

#             "provider": {
#                 "id": provider_id,
#                 "name": provider.get("name"),
#                 "specialty": provider.get("specialty")
#             },

#             "diagnosis": {
#                 "description": patient_record.get("diagnosis_description"),
#                 "code": patient_record.get("icd10_code"),
#                 "status": patient_record.get("diagnosis_status")
#             },

#             "alerts": []  # will be populated later
#         })

#     # ---- labs ----
#     labs = []
#     for l in patient_record.get("lab_results", []):
#         labs.append({
#             "id": l.get("lab_result_id"),
#             "test_name": l.get("test_name"),
#             "value": str(l.get("value")),
#             "unit": l.get("unit"),
#             "normal_range": l.get("reference_range"),
#             "status": "High" if "High" in str(l.get("value")) else "Normal",
#             "date": datetime.utcfromtimestamp(
#                 int(l.get("result_datetime")) / 1000
#             ).isoformat() + "Z",
#             "result_datetime": l.get("result_datetime")
#         })

#     return {
#         "medicationReview": {
#             "medications": medications,
#             "lastSynced": "2025-09-15T10:30:00Z",
#             "totalMedications": len(medications)
#         },

#         "patientContext": {
#             "demographics": {
#                 "name": patient_record.get("name"),
#                 "mrn": patient_record.get("mrn"),
#                 "age": patient_record.get("age"),
#                 "gender": patient_record.get("gender"),
#                 "dob": patient_record.get("dob")
#             },

#             "encounter": {
#                 "department": patient_record.get("department"),
#                 "bed_id": patient_record.get("bed_id"),
#                 "care_status": patient_record.get("care_status"),
#                 "admission_datetime": patient_record.get("admission_datetime"),
#                 "discharge_datetime": patient_record.get("discharge_datetime")
#             },

#             "recentLabs": labs,

#             "insurance": {
#                 "type": patient_record.get("insurance_type"),
#                 "coverage_status": "Active"
#             }
#         }
#     }


# def main():
#     # ---- load once ----
#     data = load_all_data()
#     indexes = build_indexes(data)

#     user_input = input("Enter patient name or patient ID: ").strip()

#     identifier = extract_patient_identifier(user_input)

#     patient = None

#     if identifier.get("patient_id"):
#         patient = indexes["patient_by_id"].get(identifier["patient_id"])

#     elif identifier.get("patient_name"):
#         matches = indexes["patient_by_name"].get(
#             identifier["patient_name"].lower(), []
#         )
#         if matches:
#             patient = matches[0]

#     if not patient:
#         print({"error": "Patient not found"})
#         return

#     result = build_final_response(patient, indexes)
#     print(result)


# if __name__ == "__main__":
#     main()
from loader import load_all_data
from indexes import build_indexes
from intent import extract_patient_identifier
from datetime import datetime

# NEW import
from trace import Trace


def build_final_response(patient_record, indexes, trace=None):
    """
    Build the final output JSON in the EXACT schema required,
    with provider details resolved from personnel_master.json
    """

    # ---- TRACE: mark entry into response builder ----
    if trace:
        trace.add_pipeline_step("response_builder", {
            "function": "build_final_response",
            "patient_mrn": patient_record.get("mrn")
        })

    medications = []

    for m in patient_record.get("medication_instruction", []):

        # ---- resolve provider ----
        provider_id = (
            m.get("performing_provider_id")
            or m.get("ordering_provider_id")
            or patient_record.get("performing_provider_id")
        )

        provider = indexes["provider_by_id"].get(provider_id, {})

        medications.append({
            "id": m.get("med_order_id"),
            "drug_name": m.get("drug_name"),
            "drug_code": m.get("drug_code"),
            "dose": m.get("dose"),
            "frequency": m.get("frequency"),
            "route": m.get("route"),
            "form": m.get("form", "Rx"),
            "start_date": m.get("start_date"),
            "end_date": m.get("end_date"),
            "instructions": m.get("instructions"),
            "status": "Confirmed",

            "provider": {
                "id": provider_id,
                "name": provider.get("name"),
                "specialty": provider.get("specialty")
            },

            "diagnosis": {
                "description": patient_record.get("diagnosis_description"),
                "code": patient_record.get("icd10_code"),
                "status": patient_record.get("diagnosis_status")
            },

            "alerts": []
        })

    # ---- labs ----
    labs = []
    for l in patient_record.get("lab_results", []):
        labs.append({
            "id": l.get("lab_result_id"),
            "test_name": l.get("test_name"),
            "value": str(l.get("value")),
            "unit": l.get("unit"),
            "normal_range": l.get("reference_range"),
            "status": "High" if "High" in str(l.get("value")) else "Normal",
            "date": datetime.utcfromtimestamp(
                int(l.get("result_datetime")) / 1000
            ).isoformat() + "Z",
            "result_datetime": l.get("result_datetime")
        })

    final_output = {
        "medicationReview": {
            "medications": medications,
            "lastSynced": "2025-09-15T10:30:00Z",
            "totalMedications": len(medications)
        },

        "patientContext": {
            "demographics": {
                "name": patient_record.get("name"),
                "mrn": patient_record.get("mrn"),
                "age": patient_record.get("age"),
                "gender": patient_record.get("gender"),
                "dob": patient_record.get("dob")
            },

            "encounter": {
                "department": patient_record.get("department"),
                "bed_id": patient_record.get("bed_id"),
                "care_status": patient_record.get("care_status"),
                "admission_datetime": patient_record.get("admission_datetime"),
                "discharge_datetime": patient_record.get("discharge_datetime")
            },

            "recentLabs": labs,

            "insurance": {
                "type": patient_record.get("insurance_type"),
                "coverage_status": "Active"
            }
        }
    }

    # ---- TRACE: explicit reasoning declaration ----
    if trace:
        trace.set_reasoning(
            reasoning_type="deterministic_structured_reasoning",
            used_logic=True,
            data_sources=[
                "clinical_master.json",
                "financial_master.json",
                "governance_risk.json",
                "operational_master.json",
                "personnel_master.json",
                "utility_master.json"
            ]
        )

    return final_output


def main():
    # unchanged CLI behavior
    data = load_all_data()
    indexes = build_indexes(data)

    user_input = input("Enter patient name or patient ID: ").strip()

    identifier = extract_patient_identifier(user_input)

    patient = None

    if identifier.get("patient_id"):
        patient = indexes["patient_by_id"].get(identifier["patient_id"])

    elif identifier.get("patient_name"):
        matches = indexes["patient_by_name"].get(
            identifier["patient_name"].lower(), []
        )
        if matches:
            patient = matches[0]

    if not patient:
        print({"error": "Patient not found"})
        return

    result = build_final_response(patient, indexes)
    print(result)


if __name__ == "__main__":
    main()
