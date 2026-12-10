# def main():
#     """
#     Antes de limpiar o analizar un conjunto de datos, un analista debe
#     documentar qué problemas tiene. En este laboratorio usted no va a limpiar
#     `data/ventas.csv.gz`: va a construir un reporte de calidad que deje evidencia
#     de sus problemas, tal como están en el archivo.

#     Lea `data/ventas.csv.gz` sin modificar sus valores. Para trabajar con los
#     encabezados, normalícelos: páselos a minúsculas, elimine los espacios al
#     inicio y al final (y cualquier marca BOM) y reemplace los espacios
#     internos por `_`. Las columnas requeridas son `supplier_id`, `supplier`,
#     `country`, `city`, `purchase_date`, `amount`, `discount`, `weight`,
#     `units`, `unit_price` y `contact_email`.

#     Escriba el reporte en `submission/data_quality_report.json` con estas
#     claves:

#     - `row_count`: cantidad de filas de datos.
#     - `column_count`: cantidad de columnas.
#     - `missing_required_columns`: lista ordenada de columnas requeridas que no
#       están en el archivo.
#     - `unexpected_columns`: lista ordenada de columnas del archivo que no son
#       requeridas.
#     - `duplicate_row_count`: cantidad de filas idénticas a una fila anterior.
#     - `duplicate_supplier_id_row_count`: cantidad de filas cuyo `supplier_id`
#       aparece más de una vez (cuente todas esas filas, no solo las
#       repetidas).
#     - `missing_value_count_by_column`: diccionario con la cantidad de valores
#       faltantes de cada columna. Considere faltantes las celdas vacías y las
#       que contienen `N/A`.
#     - `invalid_email_count`: cantidad de valores de `contact_email` que no
#       tienen la forma `usuario@dominio.extension`.
#     - `invalid_unit_count`: cantidad de valores numéricos de `units` que no son
#       enteros positivos. Los valores faltantes no se cuentan aquí.
#     - `country_values`: lista ordenada de los valores distintos de `country`,
#       escritos exactamente como aparecen en el archivo.

#     La función también debe retornar el reporte como un diccionario.

#     Ejemplo del formato del reporte:

#         {
#           "row_count": 103,
#           "column_count": 11,
#           "missing_required_columns": [],
#           ...
#           "country_values": [" Colombia ", "CO", ...]
#         }
#     """

#     raise NotImplementedErrorr

import gzip
import json
import re
from pathlib import Path

import pandas as pd

COLUMNAS_REQUERIDAS = [
    "supplier_id",
    "supplier",
    "country",
    "city",
    "purchase_date",
    "amount",
    "discount",
    "weight",
    "units",
    "unit_price",
    "contact_email",
]

PATRON_EMAIL = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def detectar_separador(ruta):
    if ruta.suffix == ".gz":
        with gzip.open(ruta, "rt", encoding="utf-8") as archivo:
            encabezado = archivo.readline()
    else:
        with open(ruta, "r", encoding="utf-8") as archivo:
            encabezado = archivo.readline()

    for sep in (",", ";", "\t"):
        if sep in encabezado:
            return sep
    return ","


def main():
    actividad_dir = Path(__file__).resolve().parents[1]
    data_dir = actividad_dir / "data"
    submission_dir = actividad_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    ruta_datos = next(
        f for f in sorted(data_dir.iterdir()) if f.is_file() and f.name != ".gitkeep"
    )
    separador = detectar_separador(ruta_datos)
    df = pd.read_csv(ruta_datos, sep=separador)

    # Normaliza los nombres de columnas a snake_case
    df.columns = [re.sub(r"\s+", "_", col.strip().lower()) for col in df.columns]

    missing_required = [c for c in COLUMNAS_REQUERIDAS if c not in df.columns]
    unexpected = [c for c in df.columns if c not in COLUMNAS_REQUERIDAS]

    missing_by_col = {}
    for col in df.columns:
        serie = df[col]
        if pd.api.types.is_string_dtype(serie) or serie.dtype == "object":
            faltantes = serie.isna() | (serie.astype(str).str.strip() == "")
            missing_by_col[col] = int(faltantes.sum())
        else:
            missing_by_col[col] = int(serie.isna().sum())

    emails = df["contact_email"].dropna().astype(str)
    invalid_email_count = int((~emails.str.match(PATRON_EMAIL)).sum())

    unidades = pd.to_numeric(df["units"].dropna(), errors="coerce")
    invalid_unit_count = int((unidades.isna() | (unidades <= 0)).sum())

    reporte = {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "missing_required_columns": missing_required,
        "unexpected_columns": unexpected,
        "duplicate_row_count": int(df.duplicated().sum()),
        "duplicate_supplier_id_row_count": int(
            df.duplicated(subset=["supplier_id"], keep=False).sum()
        ),
        "missing_value_count_by_column": missing_by_col,
        "invalid_email_count": invalid_email_count,
        "invalid_unit_count": invalid_unit_count,
        "country_values": sorted(df["country"].dropna().astype(str).unique().tolist()),
    }

    ruta_reporte = submission_dir / "data_quality_report.json"
    ruta_reporte.write_text(
        json.dumps(reporte, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
