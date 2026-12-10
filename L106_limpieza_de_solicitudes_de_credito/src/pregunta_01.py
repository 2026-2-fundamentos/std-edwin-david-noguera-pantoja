# def pregunta_01():
#     """
#     El archivo `data/solicitudes_de_credito.csv.gz` contiene las solicitudes de
#     un programa de crédito, pero llegó sucio: tiene una columna de índice que
#     no pertenece a los datos, registros duplicados, registros incompletos y
#     valores que representan lo mismo escritos de formas distintas en los
#     campos de texto, las fechas, el estrato y el monto.

#     Su tarea es limpiarlo y guardar el resultado en
#     `submission/solicitudes_de_credito.csv`, usando punto y coma (`;`) como
#     separador y sin el índice de Pandas.

#     El archivo limpio debe cumplir lo siguiente:

#     - Contiene solamente las nueve columnas `sexo`, `tipo_de_emprendimiento`,
#       `idea_negocio`, `barrio`, `estrato`, `comuna_ciudadano`,
#       `fecha_de_beneficio`, `monto_del_credito` y `línea_credito`, en ese
#       orden.
#     - Los campos de texto están en minúsculas y sus palabras separadas por
#       espacios.
#     - `estrato` y `monto_del_credito` son números enteros, sin símbolos ni
#       separadores de miles.
#     - Todas las fechas de `fecha_de_beneficio` usan un mismo formato, por
#       ejemplo `AAAA-MM-DD`.
#     - No hay registros incompletos. La única excepción es
#       `comuna_ciudadano`: sus valores faltantes son parte de los datos
#       originales y deben conservarse.
#     - No hay registros duplicados.

#     Ejemplo del formato del archivo:

#         sexo;tipo_de_emprendimiento;idea_negocio;barrio;estrato;...
#         femenino;comercio;almacen de ropa en;los cerros el vergel;2;...
#         ...
#     """

#     raise NotImplementedError
import gzip
from pathlib import Path

import pandas as pd

COLUMNAS_TEXTO = [
    "sexo",
    "tipo_de_emprendimiento",
    "idea_negocio",
    "barrio",
    "línea_credito",
]

COLUMNAS_FINALES = [
    "sexo",
    "tipo_de_emprendimiento",
    "idea_negocio",
    "barrio",
    "estrato",
    "comuna_ciudadano",
    "fecha_de_beneficio",
    "monto_del_credito",
    "línea_credito",
]


def detectar_separador(ruta):
    if ruta.suffix == ".gz":
        with gzip.open(ruta, "rt", encoding="utf-8") as archivo:
            encabezado = archivo.readline()
    else:
        with open(ruta, "r", encoding="utf-8") as archivo:
            encabezado = archivo.readline()

    return ";" if ";" in encabezado else ","


def pregunta_01():
    actividad_dir = Path(__file__).resolve().parents[1]
    data_dir = actividad_dir / "data"
    submission_dir = actividad_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    archivos = list(data_dir.glob("solicitudes_de_credito*"))
    ruta_datos = archivos[0] if archivos else next(
        f for f in sorted(data_dir.iterdir()) if f.is_file() and f.name != ".gitkeep"
    )

    separador = detectar_separador(ruta_datos)
    df = pd.read_csv(ruta_datos, sep=separador)

    if "Unnamed: 0" in df.columns:
        df = df.drop(columns=["Unnamed: 0"])

    # 1. Limpieza de columnas de texto
    for columna in COLUMNAS_TEXTO:
        df[columna] = (
            df[columna]
            .str.lower()
            .str.replace("_", " ", regex=False)
            .str.replace("-", " ", regex=False)
            .str.strip()
        )

    # 2. Normalización de fechas (soporta DD/MM/YYYY, YYYY/MM/DD y YYYY-MM-DD)
    fechas_texto = df["fecha_de_beneficio"].astype(str).str.strip()
    fechas = pd.to_datetime(fechas_texto, format="%d/%m/%Y", errors="coerce")
    for formato in ("%Y/%m/%d", "%Y-%m-%d"):
        fechas = fechas.fillna(
            pd.to_datetime(fechas_texto, format=formato, errors="coerce")
        )
    df["fecha_de_beneficio"] = fechas.dt.strftime("%Y-%m-%d")

    # 3. Limpieza de columnas numéricas
    df["monto_del_credito"] = (
        df["monto_del_credito"]
        .astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
    )
    df["monto_del_credito"] = pd.to_numeric(df["monto_del_credito"], errors="coerce")
    df["estrato"] = pd.to_numeric(df["estrato"], errors="coerce")
    df["comuna_ciudadano"] = pd.to_numeric(df["comuna_ciudadano"], errors="coerce")

    # 4. Eliminar nulos (excepto en comuna_ciudadano) y duplicados
    columnas_requeridas = [c for c in COLUMNAS_FINALES if c != "comuna_ciudadano"]
    df = df.dropna(subset=columnas_requeridas)
    df = df.drop_duplicates()

    # 5. Tipos finales y exportación
    df["estrato"] = df["estrato"].astype(int)
    df["monto_del_credito"] = df["monto_del_credito"].astype(int)
    df["comuna_ciudadano"] = df["comuna_ciudadano"].astype("Int64")

    df = df[COLUMNAS_FINALES]
    df.to_csv(submission_dir / "solicitudes_de_credito.csv", sep=";", index=False)