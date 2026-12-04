
import pandas as pd
from pathlib import Path


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame]:

    ruta = Path(__file__).resolve().parents[1]

    datos = pd.read_csv(
        ruta / "data" / "flights_by_carrier_day_hour.csv.gz"
    )

    # Tasas nacionales por hora
    hourly = (
        datos.groupby("scheduled_departure_hour")
        .agg(
            operated_flights=("operated_flights", "sum"),
            delayed_departure_15_flights=(
                "delayed_departure_15_flights", "sum"
            )
        )
        .reindex(range(24), fill_value=0)
        .rename_axis("scheduled_departure_hour")
        .reset_index()
    )

    hourly["delay_rate"] = (
        hourly["delayed_departure_15_flights"]
        / hourly["operated_flights"]
    )

    # Tasas nacionales para cada hora
    tasas_horarias = hourly.set_index(
        "scheduled_departure_hour"
    )["delay_rate"]

    # Demoras esperadas por aerolínea y hora
    datos["expected_delayed_flights"] = (
        datos["operated_flights"]
        * datos["scheduled_departure_hour"].map(tasas_horarias)
    )

    # Resumen por aerolínea
    carriers = (
        datos.groupby("reporting_airline")
        .agg(
            operated_flights=("operated_flights", "sum"),
            delayed_departure_15_flights=(
                "delayed_departure_15_flights", "sum"
            ),
            expected_delayed_flights=(
                "expected_delayed_flights", "sum"
            )
        )
        .reset_index()
    )

    # Filtrar aerolíneas con al menos 100.000 vuelos
    carriers = carriers[
        carriers["operated_flights"] >= 100000
    ].copy()

    # Tasas y comparación entre demoras observadas y esperadas
    carriers["delay_rate"] = (
        carriers["delayed_departure_15_flights"]
        / carriers["operated_flights"]
    )

    carriers["observed_to_expected_ratio"] = (
        carriers["delayed_departure_15_flights"]
        / carriers["expected_delayed_flights"]
    )

    # Rankings: 1 representa la peor aerolínea
    carriers["crude_rank"] = carriers["delay_rate"].rank(
        ascending=False, method="min"
    ).astype(int)

    carriers["adjusted_rank"] = (
        carriers["observed_to_expected_ratio"]
        .rank(ascending=False, method="min")
        .astype(int)
    )

    carriers = carriers.sort_values(
        "adjusted_rank"
    ).reset_index(drop=True)

    carriers = carriers[
        [
            "reporting_airline",
            "operated_flights",
            "delayed_departure_15_flights",
            "delay_rate",
            "expected_delayed_flights",
            "observed_to_expected_ratio",
            "crude_rank",
            "adjusted_rank"
        ]
    ]

    # Guardar archivos
    carpeta = ruta / "submission"
    carpeta.mkdir(exist_ok=True)

    hourly.to_csv(
        carpeta / "hourly_delay_rates.csv",
        index=False
    )

    carriers.to_csv(
        carpeta / "carrier_adjusted_delays.csv",
        index=False
    )

    return hourly, carriers

   