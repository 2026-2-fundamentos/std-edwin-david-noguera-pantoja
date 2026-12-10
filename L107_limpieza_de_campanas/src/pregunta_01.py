#import pandas as pd


# def clean_campaign_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
#     """
#     Los datos de una campaña de mercadeo bancario llegaron repartidos en diez
#     archivos comprimidos, `data/bank-marketing-campaing-*.csv.gz`, con
#     información mezclada del cliente, de la campaña y del contexto económico.
#     Su tarea es leerlos directamente desde los archivos comprimidos, sin
#     descomprimirlos a mano, y separarlos en tres tablas limpias.

#     Guarde cada tabla como un CSV sin comprimir en `submission/`, sin el índice
#     de Pandas y con las columnas en el orden indicado:

#     1. `client.csv`: `client_id`, `age`, `job`, `marital`, `education`,
#        `credit_default` y `mortgage`.
#        - En `job`, elimine los puntos y cambie los guiones por guiones bajos.
#        - En `education`, cambie los puntos por guiones bajos y deje el valor
#          `unknown` como faltante.
#        - En `credit_default` y `mortgage`, escriba 1 si el valor es `yes` y 0
#          en cualquier otro caso.

#     2. `campaign.csv`: `client_id`, `number_contacts`, `contact_duration`,
#        `previous_campaign_contacts`, `previous_outcome`, `campaign_outcome` y
#        `last_contact_date`.
#        - En `previous_outcome`, escriba 1 si el valor es `success` y 0 en
#          cualquier otro caso.
#        - En `campaign_outcome`, escriba 1 si el valor es `yes` y 0 en
#          cualquier otro caso.
#        - Construya `last_contact_date` a partir de las columnas `month` y
#          `day`, usando el año 2022 y el formato `AAAA-MM-DD`.

#     3. `economics.csv`: `client_id`, `cons_price_idx` y
#        `euribor_three_months`.

#     La función también debe retornar las tres tablas, en el orden `client`,
#     `campaign` y `economics`.

#     Ejemplo del formato de `campaign.csv`:

#         client_id,number_contacts,contact_duration,...,last_contact_date
#         0,1,261,...,2022-05-13
#         ...
#     """

#     raise NotImplementedError
import zipfile
from pathlib import Path

import pandas as pd

MESES = {
    "jan": "01",
    "feb": "02",
    "mar": "03",
    "apr": "04",
    "may": "05",
    "jun": "06",
    "jul": "07",
    "aug": "08",
    "sep": "09",
    "oct": "10",
    "nov": "11",
    "dec": "12",
}


def cargar_datos(data_dir):
    tablas = []
    for ruta in sorted(data_dir.rglob("*")):
        if not ruta.is_file() or ruta.name.startswith(".") or ruta.name == ".gitkeep":
            continue

        if ruta.suffix == ".zip":
            with zipfile.ZipFile(ruta, "r") as zf:
                for nombre in sorted(zf.namelist()):
                    partes = Path(nombre).parts
                    if (
                        "__MACOSX" in partes
                        or Path(nombre).name.startswith(".")
                        or not nombre.endswith(".csv")
                    ):
                        continue
                    with zf.open(nombre) as archivo:
                        tablas.append(pd.read_csv(archivo))
        elif ruta.name.endswith((".csv", ".csv.gz")):
            tablas.append(pd.read_csv(ruta))

    return pd.concat(tablas, ignore_index=True)


def clean_campaign_data():
    actividad_dir = Path(__file__).resolve().parents[1]
    data_dir = actividad_dir / "data"
    submission_dir = actividad_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    df = cargar_datos(data_dir)
    df = df.sort_values("client_id").reset_index(drop=True)

    # 1. client.csv
    client = pd.DataFrame(
        {
            "client_id": df["client_id"],
            "age": df["age"],
            "job": (
                df["job"]
                .astype(str)
                .str.replace(".", "", regex=False)
                .str.replace("-", "_", regex=False)
            ),
            "marital": df["marital"],
            "education": (
                df["education"]
                .astype(str)
                .str.replace(".", "_", regex=False)
                .replace("unknown", pd.NA)
            ),
            "credit_default": (
                df["credit_default"].astype(str).str.strip().str.lower() == "yes"
            ).astype(int),
            "mortgage": (
                df["mortgage"].astype(str).str.strip().str.lower() == "yes"
            ).astype(int),
        }
    )

    # 2. campaign.csv
    mes = df["month"].astype(str).str.strip().str.lower().map(MESES)
    dia = df["day"].astype(int).astype(str).str.zfill(2)

    campaign = pd.DataFrame(
        {
            "client_id": df["client_id"],
            "number_contacts": df["number_contacts"],
            "contact_duration": df["contact_duration"],
            "previous_campaign_contacts": df["previous_campaign_contacts"],
            "previous_outcome": (
                df["previous_outcome"].astype(str).str.strip().str.lower() == "success"
            ).astype(int),
            "campaign_outcome": (
                df["campaign_outcome"].astype(str).str.strip().str.lower() == "yes"
            ).astype(int),
            "last_contact_date": "2022-" + mes + "-" + dia,
        }
    )

    # 3. economics.csv
    economics = df[["client_id", "cons_price_idx", "euribor_three_months"]].copy()

    # Guardar los tres archivos
    client.to_csv(submission_dir / "client.csv", index=False)
    campaign.to_csv(submission_dir / "campaign.csv", index=False)
    economics.to_csv(submission_dir / "economics.csv", index=False)


if __name__ == "__main__":
    clean_campaign_data()