
import csv
import json
from pathlib import Path


ACTIVITY_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = ACTIVITY_DIR / "data" / "drivers.csv"
SUBMISSION_DIR = ACTIVITY_DIR / "submission"
OUTPUT_FILE = SUBMISSION_DIR / "drivers.json"


def main():
    SUBMISSION_DIR.mkdir(parents=True, exist_ok=True)

    with open(DATA_FILE, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        drivers = [
            {
                "driverId": row["driverId"],
                "name": row["name"],
                "certified": row["certified"],
                "wage-plan": row["wage-plan"]
            }
            for row in reader
        ]

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(drivers, file, indent=4, ensure_ascii=False)

    print("Activity completed successfully.")
    print(f"JSON saved at: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
