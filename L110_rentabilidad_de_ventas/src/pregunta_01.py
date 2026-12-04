
import pandas as pd
from pathlib import Path


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:

    ruta = Path(__file__).resolve().parents[1]

    datos = pd.read_csv(
        ruta / "data" / "superstore_orders.csv.gz",
        sep=";",
        decimal=","
    )

    datos["is_loss"] = datos["Profit"] < 0
    datos["lost_profit"] = (-datos["Profit"]).where(datos["is_loss"], 0)

    datos["discount_band"] = "más de 10%"

    datos.loc[datos["Discount"] == 0, "discount_band"] = "0%"

    datos.loc[
        (datos["Discount"] > 0) & (datos["Discount"] <= 0.05),
        "discount_band"
    ] = "1%-5%"

    datos.loc[
        (datos["Discount"] > 0.05) & (datos["Discount"] <= 0.10),
        "discount_band"
    ] = "6%-10%"

    def calcular_indicadores(grupo):
        ventas = grupo["Sales"].sum()
        utilidad = grupo["Profit"].sum()

        return pd.Series({
            "lines": len(grupo),
            "sales": ventas,
            "profit": utilidad,
            "profit_margin": utilidad / ventas if ventas != 0 else 0,
            "loss_line_rate": grupo["is_loss"].mean(),
            "lost_profit": grupo["lost_profit"].sum()
        })

    resumen = calcular_indicadores(datos).to_frame().T

    resumen.insert(1, "orders", datos["Order ID"].nunique())
    resumen["loss_lines"] = datos["is_loss"].sum()

    resumen = resumen[
        ["lines", "orders", "sales", "profit", "profit_margin",
         "loss_lines", "loss_line_rate", "lost_profit"]
    ]

    orden_descuentos = ["0%", "1%-5%", "6%-10%", "más de 10%"]

    descuentos = (
        datos.groupby("discount_band", sort=False)
        .apply(calcular_indicadores, include_groups=False)
        .reset_index()
    )

    descuentos["discount_band"] = pd.Categorical(
        descuentos["discount_band"],
        categories=orden_descuentos,
        ordered=True
    )

    descuentos = descuentos.sort_values(
        "discount_band"
    ).reset_index(drop=True)

    descuentos = descuentos[
        ["discount_band", "lines", "sales", "profit",
         "profit_margin", "loss_line_rate", "lost_profit"]
    ]

    segmentos = (
        datos.groupby(["Customer Segment", "Product Category"])
        .apply(calcular_indicadores, include_groups=False)
        .reset_index()
    )

    segmentos = segmentos[segmentos["lines"] >= 100]

    segmentos = segmentos.sort_values(
        "lost_profit", ascending=False
    ).head(5)

    segmentos = segmentos[
        ["Customer Segment", "Product Category", "lines", "sales",
         "profit", "profit_margin", "lost_profit"]
    ].reset_index(drop=True)

    carpeta = ruta / "submission"
    carpeta.mkdir(exist_ok=True)

    resumen.to_csv(
        carpeta / "profitability_summary.csv",
        index=False
    )

    descuentos.to_csv(
        carpeta / "discount_summary.csv",
        index=False
    )

    segmentos.to_csv(
        carpeta / "priority_segments.csv",
        index=False
    )

    return resumen, descuentos, segmentos


   
