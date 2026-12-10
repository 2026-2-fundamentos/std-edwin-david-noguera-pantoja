# import pandas as pd


# def build_cohort_analysis() -> pd.DataFrame:
#     """
#     Una tienda quiere saber si sus clientes vuelven a comprar después de su
#     primera compra. Para responder, agrupe a los clientes en cohortes según
#     el mes de su primera compra y mida, mes a mes, qué proporción de cada
#     cohorte vuelve a comprar. Use `data/sales.csv.gz`, que tiene una fila por
#     orden con su cliente (`CustomerID`) y su fecha (`OrderDate`).

#     Use estas definiciones:

#     - `cohort_month`: el mes de la primera compra del cliente, escrito como
#       `AAAA-MM`.
#     - `period_index`: los meses transcurridos desde `cohort_month`; es 0 en el
#       mes de la primera compra, 1 en el mes siguiente, y así sucesivamente.
#     - `active_customers`: la cantidad de clientes distintos de la cohorte que
#       compraron en ese período.
#     - `cohort_size`: la cantidad de clientes de la cohorte, es decir, sus
#       clientes activos en el período 0.
#     - `retention_rate`: `active_customers` sobre `cohort_size`.

#     Genere dos archivos en `submission/`:

#     1. `cohort_retention.csv`, sin el índice de Pandas, con las columnas
#        `cohort_month`, `period_index`, `active_customers`, `cohort_size` y
#        `retention_rate`, y una fila por cada combinación cohorte–período
#        observada, ordenadas por cohorte y período.

#     2. `cohort_retention_heatmap.png`, un mapa de calor de `retention_rate`
#        con una fila por cohorte (eje vertical) y una columna por período
#        (eje horizontal). Muestre los valores como porcentajes. Los períodos
#        que todavía no se pueden observar para una cohorte no significan
#        retención cero: déjelos vacíos en el mapa.

#     La función también debe retornar la tabla de retención.

#     Ejemplo del formato de `cohort_retention.csv`:

#         cohort_month,period_index,active_customers,cohort_size,retention_rate
#         2022-01,0,100,100,1.0
#         2022-01,1,26,100,0.26
#         ...
#     """

#     raise NotImplementedError
import gzip
import zipfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

CUSTOMER_COLS = {
    "customer_id",
    "customerid",
    "cust_id",
    "user_id",
    "userid",
    "client_id",
    "cliente_id",
    "id_cliente",
    "customer",
    "cliente",
}

DATE_COLS = {
    "order_date",
    "orderdate",
    "invoice_date",
    "invoicedate",
    "purchase_date",
    "transaction_date",
    "date",
    "fecha",
    "fecha_compra",
    "fecha_orden",
    "created_at",
    "timestamp",
}


def leer_csv_flexible(fuente):
    for codificacion in ("utf-8-sig", "latin-1"):
        try:
            if hasattr(fuente, "seek"):
                fuente.seek(0)
            df = pd.read_csv(fuente, encoding=codificacion)
            if df.shape[1] == 1:
                if hasattr(fuente, "seek"):
                    fuente.seek(0)
                df = pd.read_csv(fuente, sep=None, engine="python", encoding=codificacion)
            return df
        except UnicodeDecodeError:
            continue
    raise ValueError("No se pudo decodificar el archivo CSV.")


def resolver_columnas(columnas):
    mapa = {col.strip().lower(): col for col in columnas}
    col_customer = next((mapa[c] for c in CUSTOMER_COLS if c in mapa), None)
    col_date = next((mapa[c] for c in DATE_COLS if c in mapa), None)
    return col_customer, col_date


def cargar_ordenes(data_dir):
    candidatos = []
    for ruta in sorted(data_dir.rglob("*")):
        if not ruta.is_file() or ruta.name == ".gitkeep" or ruta.name.startswith("."):
            continue

        if ruta.suffix == ".zip":
            with zipfile.ZipFile(ruta, "r") as zf:
                for nombre in sorted(zf.namelist()):
                    if "__MACOSX" in Path(nombre).parts or Path(nombre).name.startswith("."):
                        continue
                    if nombre.endswith((".csv", ".csv.gz")):
                        with zf.open(nombre) as archivo:
                            candidatos.append(leer_csv_flexible(archivo))
                    elif nombre.endswith(".parquet"):
                        with zf.open(nombre) as archivo:
                            candidatos.append(pd.read_parquet(archivo))
                    elif nombre.endswith((".xlsx", ".xls")):
                        with zf.open(nombre) as archivo:
                            candidatos.append(pd.read_excel(archivo))
        elif ruta.suffix == ".gz":
            with gzip.open(ruta, "rb") as archivo:
                candidatos.append(leer_csv_flexible(archivo))
        elif ruta.suffix == ".csv":
            candidatos.append(leer_csv_flexible(ruta))
        elif ruta.suffix == ".parquet":
            candidatos.append(pd.read_parquet(ruta))
        elif ruta.suffix in (".xlsx", ".xls"):
            candidatos.append(pd.read_excel(ruta))

    # Seleccionamos el archivo que contenga tanto identificador de cliente como fecha de orden
    for df in candidatos:
        df.columns = [col.strip() for col in df.columns]
        col_customer, col_date = resolver_columnas(df.columns)
        if col_customer and col_date:
            return df, col_customer, col_date

    raise ValueError("No se encontró un dataset con columnas de cliente y fecha.")


def generar_heatmap(cohort_df, png_path):
    matriz = cohort_df.pivot(
        index="cohort_month", columns="period_index", values="retention_rate"
    )

    fig, ax = plt.subplots(figsize=(10, 6))
    valores = matriz.values.astype(float)
    imagen = ax.imshow(valores, aspect="auto", cmap="YlGnBu", vmin=0.0, vmax=1.0)

    ax.set_xticks(np.arange(len(matriz.columns)))
    ax.set_xticklabels(matriz.columns)
    ax.set_yticks(np.arange(len(matriz.index)))
    ax.set_yticklabels(matriz.index)

    ax.set_xlabel("Period Index (Months)")
    ax.set_ylabel("Cohort Month")
    ax.set_title("Cohort Retention Rate Heatmap")

    # Anotamos el porcentaje de retención en cada celda activa de la matriz
    for i in range(valores.shape[0]):
        for j in range(valores.shape[1]):
            val = valores[i, j]
            if not np.isnan(val):
                color_texto = "white" if val > 0.5 else "#1a1a1a"
                ax.text(
                    j,
                    i,
                    f"{val * 100:.1f}%",
                    ha="center",
                    va="center",
                    color=color_texto,
                    fontsize=9,
                )

    cbar = fig.colorbar(imagen, ax=ax)
    cbar.set_label("Retention Rate")

    fig.tight_layout()
    fig.savefig(png_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def build_cohort_analysis():
    actividad_dir = Path(__file__).resolve().parents[1]
    data_dir = actividad_dir / "data"
    submission_dir = actividad_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    df, col_customer, col_date = cargar_ordenes(data_dir)

    # Normalizamos fechas y descartamos registros incompletos
    fechas = pd.to_datetime(df[col_date], errors="coerce")
    if fechas.isna().mean() > 0.5:
        fechas = pd.to_datetime(df[col_date], errors="coerce", dayfirst=True)

    df = df.assign(_fecha=fechas).dropna(subset=[col_customer, "_fecha"]).copy()
    df[col_customer] = df[col_customer].astype(str).str.strip()

    # Asignamos a cada cliente su cohorte según el mes de su primera compra
    df["order_period"] = df["_fecha"].dt.to_period("M")
    df["cohort_period"] = df.groupby(col_customer)["order_period"].transform("min")

    # Calculamos los meses transcurridos desde el ingreso de cada cohorte (period_index)
    df["period_index"] = (
        df["order_period"].dt.year - df["cohort_period"].dt.year
    ) * 12 + (df["order_period"].dt.month - df["cohort_period"].dt.month)

    # Contamos clientes únicos activos por cohorte y periodo
    cohort_df = (
        df.groupby(["cohort_period", "period_index"], as_index=False)[col_customer]
        .nunique()
        .rename(columns={col_customer: "active_customers"})
    )

    # Extraemos el tamaño inicial de cada cohorte (period_index == 0) y la tasa de retención
    tamanos = (
        cohort_df[cohort_df["period_index"] == 0]
        .set_index("cohort_period")["active_customers"]
        .rename("cohort_size")
    )
    cohort_df = cohort_df.merge(tamanos, on="cohort_period", how="left")
    cohort_df["cohort_month"] = cohort_df["cohort_period"].astype(str)
    cohort_df["retention_rate"] = (
        cohort_df["active_customers"] / cohort_df["cohort_size"]
    )

    cohort_df = cohort_df.sort_values(["cohort_month", "period_index"]).reset_index(
        drop=True
    )[
        [
            "cohort_month",
            "period_index",
            "active_customers",
            "cohort_size",
            "retention_rate",
        ]
    ]

    cohort_df.to_csv(submission_dir / "cohort_retention.csv", index=False)
    generar_heatmap(cohort_df, submission_dir / "cohort_retention_heatmap.png")


if __name__ == "__main__":
    build_cohort_analysis()