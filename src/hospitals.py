import json
from pathlib import Path

HOSPITAL_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "hospitals.json"
)


def load_hospitals():
    with open(HOSPITAL_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def eligible_hospitals(hospitals, specialty):
    return [
        hospital
        for hospital in hospitals
        if specialty in hospital["specialties"]
        and hospital["capacity"] > 0
    ]