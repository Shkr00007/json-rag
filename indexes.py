def build_indexes(data):
    """
    Build all in-memory indexes required for fast deterministic lookup.

    Expected keys in `data`:
    - clinical
    - financial
    - personnel
    """

    clinical = data.get("clinical", [])
    financial = data.get("financial", [])
    personnel = data.get("personnel", [])

    # -----------------------------
    # Patient-related indexes
    # -----------------------------
    patient_by_id = {}
    patient_by_name = {}

    # Optional: group records by patient
    encounters_by_patient = {}
    claims_by_patient = {}

    # -----------------------------
    # Provider index (IMPORTANT FIX)
    # -----------------------------
    provider_by_id = {}

    # Build provider index from personnel_master.json
    for p in personnel:
        provider_id = p.get("provider_id")
        if not provider_id:
            continue

        provider_by_id[provider_id] = {
            "id": provider_id,
            # Some records use provider_name, some staff_name
            "name": p.get("provider_name") or p.get("staff_name"),
            "specialty": p.get("specialty")
        }

    # -----------------------------
    # Clinical data indexing
    # -----------------------------
    for record in clinical:
        patient_id = record.get("patient_id")
        patient_name = record.get("name")

        if patient_id:
            # Last write wins (acceptable for now)
            patient_by_id[patient_id] = record
            encounters_by_patient.setdefault(patient_id, []).append(record)

        if patient_name:
            patient_by_name.setdefault(
                patient_name.lower(), []
            ).append(record)

    # -----------------------------
    # Financial data indexing (claims)
    # -----------------------------
    for claim in financial:
        patient_id = claim.get("patient_id")
        if patient_id:
            claims_by_patient.setdefault(patient_id, []).append(claim)

    # -----------------------------
    # Return all indexes
    # -----------------------------
    return {
        "patient_by_id": patient_by_id,
        "patient_by_name": patient_by_name,
        "encounters_by_patient": encounters_by_patient,
        "claims_by_patient": claims_by_patient,
        "provider_by_id": provider_by_id
    }
