from pathlib import Path
import hashlib

import pandas as pd


ACTIVITY_DIR = Path(__file__).resolve().parents[1]
RAW_FILE = ACTIVITY_DIR / "data" / "raw.csv"
OUTPUT_DIR = ACTIVITY_DIR / "submission"
OUTPUT_FILE = OUTPUT_DIR / "anonymized.csv"
def anonymize_loyalty_card(number):
    number = str(number).zfill(12)
    return "********" + number[-4:]


def generate_customer_id(document):
    hashed = hashlib.sha256(str(document).encode()).hexdigest().upper()
    return "CUST-" + hashed[:12]


def group_age(age):
    age = int(age)
    lower = (age // 10) * 10
    return f"{lower}-{lower + 9}"


def group_region(city):
    regions = {
        "Barranquilla": "Caribe",
        "Cartagena": "Caribe",
        "Cali": "Pacífica",
    }

    return regions.get(city, "Andina")


def group_occupation(occupation):
    groups = {
        "Comerciante": "Comercio y oficios",
        "Técnico electricista": "Comercio y oficios",
        "Médico": "Salud y educación",
        "Enfermera": "Salud y educación",
        "Docente": "Salud y educación",
        "Abogada": "Servicios profesionales",
        "Administradora": "Servicios profesionales",
        "Analista financiera": "Servicios profesionales",
        "Contadora": "Servicios profesionales",
        "Arquitecta": "Servicios profesionales",
        "Ingeniero de sistemas": "Tecnología y diseño",
        "Diseñadora gráfica": "Tecnología y diseño",
    }

    return groups[occupation]
def main():
    df = pd.read_csv(RAW_FILE)

    anonymized = pd.DataFrame({
        "loyalty_card_number": df["loyalty_card_number"].apply(anonymize_loyalty_card),
        "annual_spend": df["annual_spend"],
        "customer_id": df["document_id"].apply(generate_customer_id),
        "age_group": df["age"].apply(group_age),
        "region": df["city"].apply(group_region),
        "occupation_group": df["occupation"].apply(group_occupation),
    })

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    anonymized.to_csv(OUTPUT_FILE, index=False)

    print("Anonimizacion completada.")
    print(f"Registros procesados: {len(anonymized)}")
    print(f"Archivo generado: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()