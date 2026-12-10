# import pandas as pd


# def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
#     """
#     Una entidad pública recibe peticiones, quejas, reclamos y sugerencias
#     (PQRS) por dos canales, la página web y las cartas, y la ley le da 15 días
#     hábiles para responder cada una. Su tarea es medir si la entidad cumple
#     ese plazo.

#     Los archivos `data/historical_requests_web.csv.gz` y
#     `data/historical_requests_letter.csv.gz` tienen una fila por solicitud
#     recibida entre 2016 y 2021 por cada canal, con su identificador
#     (`record_id`), la fecha de entrada (`in_date`), el día de la semana de
#     entrada (`day_name`) y la fecha de respuesta (`out_date`). Si `out_date`
#     está vacía, la solicitud todavía no ha sido respondida.

#     Tenga en cuenta lo siguiente:

#     - Algunas solicitudes aparecen repetidas: elimine las filas idénticas
#       dentro de cada canal, para contar cada solicitud una sola vez. Las
#       filas sin `record_id` son solicitudes válidas.
#     - Llame `letter` al canal de las cartas y `web` al de la página web.
#     - Los días hábiles de respuesta son los días de lunes a viernes
#       posteriores a la fecha de entrada, hasta la fecha de respuesta
#       incluida. Por ejemplo, una solicitud que entra un viernes y se responde
#       el lunes siguiente tardó 1 día hábil. No considere los festivos.
#     - Los días calendario de respuesta son la diferencia entre la fecha de
#       respuesta y la de entrada.
#     - Una solicitud cumple el plazo si fue respondida en 15 días hábiles o
#       menos. Una solicitud pendiente no ha cumplido el plazo.
#     - `on_time_rate` es la proporción de solicitudes que cumplen el plazo,
#       sobre el total de solicitudes, incluidas las pendientes.
#     - Las medianas de días se calculan solamente con las solicitudes
#       respondidas.

#     Genere tres archivos en `submission/`, sin el índice de Pandas y con las
#     columnas en el orden indicado:

#     1. `channel_summary.csv`, con una fila por canal, en orden alfabético:
#        `channel`, `requests`, `answered`, `pending`,
#        `median_business_days` y `on_time_rate`.

#     2. `yearly_summary.csv`, con una fila por año de entrada y canal,
#        ordenada por año y luego por canal: `year`, `channel`, `requests`,
#        `pending` y `on_time_rate`.

#     3. `entry_day_summary.csv`, con una fila por día de entrada, de lunes a
#        domingo, con los dos canales juntos: `day_name`, `requests`,
#        `median_calendar_days` y `median_business_days`.

#     Observe en el tercer archivo cómo cambia la lectura del tiempo de
#     respuesta según se cuenten días calendario o días hábiles.

#     La función también debe retornar las tres tablas, en el mismo orden.

#     Ejemplo del formato de `channel_summary.csv`:

#         channel,requests,answered,pending,median_business_days,on_time_rate
#         letter,28138,...
#         ...
#     """

#     raise NotImplementedError

import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

DIAS_SEMANA = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

CHANNEL_COLS = {
    "channel", "canal", "entry_channel",
    "request_channel", "via", "medio"
}

ENTRY_DATE_COLS = {
    "in_date", "entry_date", "request_date",
    "created_date", "start_date"
}

ANSWER_DATE_COLS = {
    "out_date", "answer_date", "response_date",
    "close_date", "end_date"
}


def leer_csv_flexible(fuente, compresion="infer"):
    for codificacion in ("utf-8-sig", "latin-1"):
        try:
            if hasattr(fuente, "seek"):
                fuente.seek(0)

            df = pd.read_csv(
                fuente,
                compression=compresion,
                encoding=codificacion,
                low_memory=False
            )

            if df.shape[1] == 1:
                if hasattr(fuente, "seek"):
                    fuente.seek(0)

                df = pd.read_csv(
                    fuente,
                    sep=None,
                    engine="python",
                    compression=compresion,
                    encoding=codificacion,
                )

            return df

        except UnicodeDecodeError:
            continue

    raise ValueError("No se pudo decodificar el archivo CSV.")


def inferir_canal_desde_nombre(nombre_archivo):
    nombre = nombre_archivo.lower()

    if "letter" in nombre:
        return "letter"

    if "web" in nombre:
        return "web"

    return None


def cargar_solicitudes(data_dir):
    tablas = []

    for ruta in sorted(data_dir.rglob("*")):
        if (
            not ruta.is_file()
            or ruta.name == ".gitkeep"
            or ruta.name.startswith(".")
        ):
            continue

        if ruta.suffix == ".zip":
            with zipfile.ZipFile(ruta, "r") as zf:

                for nombre in sorted(zf.namelist()):
                    if (
                        "__MACOSX" in Path(nombre).parts
                        or Path(nombre).name.startswith(".")
                    ):
                        continue

                    if nombre.endswith(".csv.gz"):
                        with zf.open(nombre) as archivo:
                            df_parte = leer_csv_flexible(
                                archivo, compresion="gzip"
                            )

                    elif nombre.endswith(".csv"):
                        with zf.open(nombre) as archivo:
                            df_parte = leer_csv_flexible(
                                archivo, compresion=None
                            )

                    elif nombre.endswith(".parquet"):
                        with zf.open(nombre) as archivo:
                            df_parte = pd.read_parquet(archivo)

                    else:
                        continue

                    canal_archivo = (
                        inferir_canal_desde_nombre(nombre)
                        or inferir_canal_desde_nombre(ruta.name)
                    )

                    if (
                        canal_archivo
                        and "channel" not in {
                            c.lower() for c in df_parte.columns
                        }
                    ):
                        df_parte["channel"] = canal_archivo

                    tablas.append(df_parte)

        elif ruta.name.endswith((".csv", ".csv.gz", ".gz")):
            df_parte = leer_csv_flexible(
                ruta, compresion="infer"
            )

            canal_archivo = inferir_canal_desde_nombre(ruta.name)

            if (
                canal_archivo
                and "channel" not in {
                    c.lower() for c in df_parte.columns
                }
            ):
                df_parte["channel"] = canal_archivo

            tablas.append(df_parte)

        elif ruta.suffix == ".parquet":
            df_parte = pd.read_parquet(ruta)

            canal_archivo = inferir_canal_desde_nombre(ruta.name)

            if (
                canal_archivo
                and "channel" not in {
                    c.lower() for c in df_parte.columns
                }
            ):
                df_parte["channel"] = canal_archivo

            tablas.append(df_parte)

    if not tablas:
        raise FileNotFoundError(
            f"No se encontraron archivos de datos en {data_dir}"
        )

    return (
        pd.concat(tablas, ignore_index=True)
        if len(tablas) > 1
        else tablas[0]
    )


def buscar_columna(columnas, candidatas):
    mapa = {
        col.strip().lower(): col
        for col in columnas
    }

    return next(
        (mapa[c] for c in candidatas if c in mapa),
        None
    )


def extraer_canal(df, col_channel):
    if col_channel is not None:
        limpio = (
            df[col_channel]
            .astype(str)
            .str.strip()
            .str.lower()
        )

        return limpio.replace({
            "carta": "letter",
            "correo": "letter",
            "internet": "web"
        })

    if "record_id" in df.columns:
        rid = (
            df["record_id"]
            .astype(str)
            .str.strip()
            .str.lower()
        )

        canal = pd.Series(
            pd.NA,
            index=df.index,
            dtype="object"
        )

        canal[
            rid.str.contains("letter", na=False)
            | rid.str.match(r"^l(?:[-_0-9]|$)", na=False)
        ] = "letter"

        canal[
            rid.str.contains("web", na=False)
            | rid.str.match(r"^w(?:[-_0-9]|$)", na=False)
        ] = "web"

        if canal.notna().all():
            return canal

        raise ValueError(
            "No se pudo inferir channel desde record_id. "
            f"Ejemplos: {rid.head(5).tolist()}"
        )

    raise ValueError(
        f"No se encontró columna de canal en: {list(df.columns)}"
    )


def parsear_fecha(serie):
    limpio = serie.astype("string").str.strip()

    fechas = pd.to_datetime(
        limpio,
        format="mixed",
        errors="coerce"
    )

    return fechas.dt.normalize()


def pregunta_01():
    actividad_dir = Path(__file__).resolve().parents[1]
    data_dir = actividad_dir / "data"
    submission_dir = actividad_dir / "submission"

    submission_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    df = cargar_solicitudes(data_dir)

    df.columns = [
        col.strip() for col in df.columns
    ]

    col_channel = buscar_columna(
        df.columns, CHANNEL_COLS
    )

    col_entry = buscar_columna(
        df.columns, ENTRY_DATE_COLS
    )

    col_answer = buscar_columna(
        df.columns, ANSWER_DATE_COLS
    )

    if not all([col_entry, col_answer]):
        raise ValueError(
            f"Columnas de fecha no encontradas en: {list(df.columns)}"
        )

    df["channel"] = extraer_canal(df, col_channel)

    df["entry_date"] = parsear_fecha(
        df[col_entry]
    )

    df["answer_date"] = parsear_fecha(
        df[col_answer]
    )

    df = df.dropna(
        subset=["channel", "entry_date"]
    ).copy()

    # Las respuestas anteriores al ingreso
    # se consideran solicitudes pendientes.
    invalida_resp = (
        df["answer_date"].notna()
        & (df["answer_date"] < df["entry_date"])
    )

    df.loc[invalida_resp, "answer_date"] = pd.NaT

    # Eliminación de duplicados.
    if "record_id" in df.columns:
        df["record_id"] = (
            df["record_id"]
            .astype(str)
            .str.strip()
        )

        df = df.drop_duplicates(
            subset=[
                "channel",
                "record_id",
                "entry_date",
                "answer_date"
            ]
        ).copy()

    else:
        df = df.drop_duplicates().copy()

    df["is_answered"] = df["answer_date"].notna()
    df["is_pending"] = ~df["is_answered"]

    # Días calendario.
    df["calendar_days"] = (
        df["answer_date"] - df["entry_date"]
    ).dt.days

    # Días hábiles.
    df["business_days"] = float("nan")

    mask_resp = df["is_answered"]

    if mask_resp.any():
        inicio = (
            df.loc[mask_resp, "entry_date"]
            .values.astype("datetime64[D]")
        )

        fin = (
            df.loc[mask_resp, "answer_date"]
            .values.astype("datetime64[D]")
        )

        # Se excluye el día de ingreso
        # y se incluye el día de respuesta.
        df.loc[mask_resp, "business_days"] = np.busday_count(
            inicio + np.timedelta64(1, "D"),
            fin + np.timedelta64(1, "D"),
        )

    df["is_on_time"] = (
        df["is_answered"]
        & (df["business_days"] <= 15)
    )

    # 1. Resumen por canal.
    channels = (
        df.groupby("channel", as_index=False)
        .agg(
            requests=("is_answered", "size"),
            answered=("is_answered", "sum"),
            pending=("is_pending", "sum"),
            median_business_days=("business_days", "median"),
            on_time_rate=("is_on_time", "mean"),
        )
        .sort_values("channel")
        .reset_index(drop=True)
    )

    channels.to_csv(
        submission_dir / "channel_summary.csv",
        index=False
    )

    # 2. Evolución anual por canal.
    df["year"] = df["entry_date"].dt.year.astype(int)

    yearly = (
        df.groupby(
            ["year", "channel"],
            as_index=False
        )
        .agg(
            requests=("is_answered", "size"),
            pending=("is_pending", "sum"),
            on_time_rate=("is_on_time", "mean"),
        )
        .sort_values(
            ["year", "channel"]
        )
        .reset_index(drop=True)
    )

    yearly.to_csv(
        submission_dir / "yearly_summary.csv",
        index=False
    )

    # 3. Tiempos medianos por día de ingreso.
    df["day_name"] = (
        df["entry_date"]
        .dt.dayofweek
        .map(dict(enumerate(DIAS_SEMANA)))
    )

    days = (
        df.groupby("day_name", as_index=False)
        .agg(
            requests=("is_answered", "size"),
            median_calendar_days=("calendar_days", "median"),
            median_business_days=("business_days", "median"),
        )
        .set_index("day_name")
        .reindex(DIAS_SEMANA)
        .reset_index()
    )

    days.to_csv(
        submission_dir / "entry_day_summary.csv",
        index=False
    )


if __name__ == "__main__":
    pregunta_01()
