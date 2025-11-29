import os
import pandas as pd
import requests

API_URL = "http://127.0.0.1:8800/ingest_mapped_rows"
FOLDER = "data/meetings"   # Folder containing CSVs

MAPPING = {
    "external_id": "item_id",
    "project_id": "__STATIC_LongBeachCouncil",
    "role": "__STATIC_CityCouncilMeeting",
    "meeting_series": "Meeting_ID",
    "occurred_at": "Date",
    "content": "Transcript"
}

def ingest_csv(path):
    print(f"Ingesting: {path}")
    df = pd.read_csv(path)
    rows = df.to_dict(orient="records")

    payload = {
        "rows": rows,
        "mapping": MAPPING,
        "regenerate_existing": False
    }

    r = requests.post(API_URL, json=payload)
    if r.status_code == 200:
        print(f"✔ Success: {path}")
    else:
        print(f"✘ Error on {path}: {r.status_code}")
        print(r.text)


def ingest_folder(folder):
    csv_files = [f for f in os.listdir(folder) if f.endswith(".csv")]

    if not csv_files:
        print("No CSV files found.")
        return

    for file in csv_files:
        path = os.path.join(folder, file)
        ingest_csv(path)


if __name__ == "__main__":
    ingest_folder(FOLDER)