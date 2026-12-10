import pandas as pd


def clean_campaign_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    (docstring del enunciado)
    """
    import glob
    import os

    archivos = sorted(glob.glob("data/bank-marketing-campaing-*.csv.gz"))
    df = pd.concat(
        [pd.read_csv(a, compression="gzip") for a in archivos],
        ignore_index=True,
    )

    # ---------------- client ----------------
    client = df[["client_id", "age", "job", "marital", "education",
                 "credit_default", "mortgage"]].copy()

    client["job"] = (
        client["job"].str.replace(".", "", regex=False)
        .str.replace("-", "_", regex=False)
    )
    client["education"] = client["education"].str.replace(".", "_", regex=False)
    client["education"] = client["education"].replace("unknown", pd.NA)
    client["credit_default"] = (client["credit_default"] == "yes").astype(int)
    client["mortgage"] = (client["mortgage"] == "yes").astype(int)

    # ---------------- campaign ----------------
    campaign = df[["client_id", "number_contacts", "contact_duration",
                   "previous_campaign_contacts", "previous_outcome",
                   "campaign_outcome"]].copy()

    campaign["previous_outcome"] = (campaign["previous_outcome"] == "success").astype(int)
    campaign["campaign_outcome"] = (campaign["campaign_outcome"] == "yes").astype(int)

    meses = {
        "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
        "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
    }

    mes = df["month"].astype(str).str.strip().str.lower().str[:3].map(meses)
    campaign["last_contact_date"] = pd.to_datetime(
        {"year": 2022, "month": mes, "day": df["day"]}
    ).dt.strftime("%Y-%m-%d")

    # ---------------- economics ----------------
    economics = df[["client_id", "cons_price_idx", "euribor_three_months"]].copy()

    # ---------------- guardado ----------------
    os.makedirs("submission", exist_ok=True)
    client.to_csv("submission/client.csv", index=False)
    campaign.to_csv("submission/campaign.csv", index=False)
    economics.to_csv("submission/economics.csv", index=False)

    return client, campaign, economics