
from pathlib import Path

import numpy as np
import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    base_dir = Path(__file__).resolve().parents[1]
    data_dir = base_dir / "data"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Leer los archivos y eliminar duplicados dentro de cada canal
    web = pd.read_csv(data_dir / "historical_requests_web.csv.gz")
    letter = pd.read_csv(data_dir / "historical_requests_letter.csv.gz")

    web = web.drop_duplicates().copy()
    letter = letter.drop_duplicates().copy()

    web["channel"] = "web"
    letter["channel"] = "letter"

    # Unir los canales
    data = pd.concat([letter, web], ignore_index=True)

    # Convertir las fechas
    data["in_date"] = pd.to_datetime(data["in_date"])
    data["out_date"] = pd.to_datetime(data["out_date"])

    # Identificar solicitudes respondidas y pendientes
    data["answered"] = data["out_date"].notna()
    data["pending"] = ~data["answered"]

    # Calcular días de respuesta
    data["calendar_days"] = (
        data["out_date"] - data["in_date"]
    ).dt.days

    # Calcular días hábiles: lunes a viernes posteriores a la entrada,
    # incluyendo el día de respuesta
    data["business_days"] = np.nan

    answered = data["answered"]

    start_dates = (
        data.loc[answered, "in_date"] + pd.Timedelta(days=1)
    ).to_numpy(dtype="datetime64[D]")

    end_dates = (
        data.loc[answered, "out_date"] + pd.Timedelta(days=1)
    ).to_numpy(dtype="datetime64[D]")

    data.loc[answered, "business_days"] = np.busday_count(
        start_dates,
        end_dates
    )

    # Una solicitud cumple si fue respondida en 15 días hábiles o menos
    data["on_time"] = (
        data["answered"]
        & (data["business_days"] <= 15)
    )

    # Obtener el año de entrada
    data["year"] = data["in_date"].dt.year

    # 1. Resumen por canal
    channel_summary = (
        data.groupby("channel")
        .agg(
            requests=("channel", "size"),
            answered=("answered", "sum"),
            pending=("pending", "sum"),
            median_business_days=("business_days", "median"),
            on_time_rate=("on_time", "mean")
        )
        .reset_index()
        .sort_values("channel")
    )

    channel_summary["requests"] = channel_summary["requests"].astype(int)
    channel_summary["answered"] = channel_summary["answered"].astype(int)
    channel_summary["pending"] = channel_summary["pending"].astype(int)

    channel_summary = channel_summary[
        [
            "channel",
            "requests",
            "answered",
            "pending",
            "median_business_days",
            "on_time_rate"
        ]
    ]

    # 2. Resumen por año y canal
    yearly_summary = (
        data.groupby(["year", "channel"])
        .agg(
            requests=("channel", "size"),
            pending=("pending", "sum"),
            on_time_rate=("on_time", "mean")
        )
        .reset_index()
        .sort_values(["year", "channel"])
    )

    yearly_summary["year"] = yearly_summary["year"].astype(int)
    yearly_summary["requests"] = yearly_summary["requests"].astype(int)
    yearly_summary["pending"] = yearly_summary["pending"].astype(int)

    yearly_summary = yearly_summary[
        [
            "year",
            "channel",
            "requests",
            "pending",
            "on_time_rate"
        ]
    ]

    # 3. Resumen por día de entrada, combinando ambos canales
    day_order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday"
    ]

    entry_day_summary = (
        data.groupby("day_name")
        .agg(
            requests=("day_name", "size"),
            median_calendar_days=("calendar_days", "median"),
            median_business_days=("business_days", "median")
        )
        .reindex(day_order)
        .reset_index()
    )

    entry_day_summary["requests"] = (
        entry_day_summary["requests"].astype(int)
    )

    entry_day_summary = entry_day_summary[
        [
            "day_name",
            "requests",
            "median_calendar_days",
            "median_business_days"
        ]
    ]

    # Guardar los tres archivos sin índice
    channel_summary.to_csv(
        output_dir / "channel_summary.csv",
        index=False
    )

    yearly_summary.to_csv(
        output_dir / "yearly_summary.csv",
        index=False
    )

    entry_day_summary.to_csv(
        output_dir / "entry_day_summary.csv",
        index=False
    )

    return channel_summary, yearly_summary, entry_day_summary

