
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ACTIVITY_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = ACTIVITY_DIR / "data"
SUBMISSION_DIR = ACTIVITY_DIR / "submission"

DRIVERS_FILE = DATA_DIR / "drivers.csv"
TIMESHEET_FILE = DATA_DIR / "timesheet.csv"

SUMMARY_FILE = SUBMISSION_DIR / "summary.csv"
CHART_FILE = SUBMISSION_DIR / "top10_drivers.png"


def main():
    SUBMISSION_DIR.mkdir(parents=True, exist_ok=True)

    drivers = pd.read_csv(DRIVERS_FILE)
    timesheet = pd.read_csv(TIMESHEET_FILE)

    summary = (
        timesheet
        .groupby("driverId", as_index=False)[
            ["hours-logged", "miles-logged"]
        ]
        .sum()
        .merge(
            drivers[["driverId", "name"]],
            on="driverId",
            how="inner"
        )
    )

    summary = summary[
        ["driverId", "hours-logged", "miles-logged", "name"]
    ]

    summary.to_csv(SUMMARY_FILE, index=False)

    top10 = (
        summary
        .nlargest(10, "miles-logged")
        .sort_values("miles-logged")
    )

    plt.figure(figsize=(12, 7))
    plt.barh(top10["name"], top10["miles-logged"])

    plt.title("Top 10 Drivers by Miles Logged")
    plt.xlabel("Total Miles Logged")
    plt.ylabel("Driver")
    plt.tight_layout()

    plt.savefig(CHART_FILE, dpi=150)
    plt.close()

    print("Activity completed successfully.")
    print(f"Summary saved at: {SUMMARY_FILE}")
    print(f"Chart saved at: {CHART_FILE}")


if __name__ == "__main__":
    main()
