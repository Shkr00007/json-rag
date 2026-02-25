import json
from pathlib import Path

DATA_DIR = Path("data")

def load_json(filename):
    path = DATA_DIR / filename
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def load_all_data():
    return {
        "clinical": load_json("clinical_master.json"),
        "financial": load_json("financial_master.json"),
        "risk": load_json("governance_risk.json"),
        "operations": load_json("operational_master.json"),
        "personnel": load_json("personnel_master.json"),
        "utility": load_json("utility_master.json"),
    }
if __name__ == "__main__":
    data = load_all_data()
    print("Clinical records:", len(data["clinical"]))
    print("Financial records:", len(data["financial"]))
