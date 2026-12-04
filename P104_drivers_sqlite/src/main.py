
from pathlib import Path
import sqlite3

import pandas as pd
import matplotlib.pyplot as plt


ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ACTIVITY_DIR / "data"
SUBMISSION_DIR = ACTIVITY_DIR / "submission"
TEMP_DIR = ACTIVITY_DIR / "temp"


def main():
    SUBMISSION_DIR.mkdir(exist_ok=True)
    TEMP_DIR.mkdir(exist_ok=True)

    drivers = pd.read_csv(DATA_DIR / "drivers.csv")
    timesheet = pd.read_csv(DATA_DIR / "timesheet.csv")

    drivers.columns = drivers.columns.str.strip()
    timesheet.columns = timesheet.columns.str.strip()

    database = TEMP_DIR / "drivers.db"

    with sqlite3.connect(database) as connection:
        drivers.to_sql("drivers", connection, if_exists="replace", index=False)
        timesheet.to_sql("timesheet", connection, if_exists="replace", index=False)

        query = """
            SELECT
                t.driverId AS driver_id,
                SUM(t."hours-logged") AS hours_logged,
                SUM(t."miles-logged") AS miles_logged,
                d.name
            FROM timesheet AS t
            INNER JOIN drivers AS d
                ON t.driverId = d.driverId
            GROUP BY t.driverId, d.name
            ORDER BY driver_id
        """

        summary = pd.read_sql_query(query, connection)

    summary.to_csv(SUBMISSION_DIR / "summary.csv", index=False)

    top10 = summary.nlargest(10, "hours_logged").sort_values(
        "hours_logged"
    )

    plt.figure(figsize=(10, 6))
    plt.barh(top10["name"], top10["hours_logged"])
    plt.xlabel("Hours logged")
    plt.ylabel("Driver")
    plt.title("Top 10 Drivers by Hours Logged")
    plt.tight_layout()
    plt.savefig(SUBMISSION_DIR / "top10_drivers.png", dpi=150)
    plt.close()

    print("Activity completed successfully.")


if __name__ == "__main__":
    main()
