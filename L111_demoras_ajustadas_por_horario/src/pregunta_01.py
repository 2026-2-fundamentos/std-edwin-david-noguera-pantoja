# import pandas as pd


# def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame]:
#     """
#     Una autoridad aeronáutica publica cada año un ranking de aerolíneas según
#     su tasa de demora, y algunas aerolíneas se quejan de que es injusto: las
#     demoras se acumulan a lo largo del día, de modo que una aerolínea con
#     muchos vuelos en la tarde y la noche parece peor aunque opere igual de
#     bien que las demás. Su tarea es construir un ranking que tenga en cuenta
#     la mezcla de horarios de cada aerolínea.

#     El archivo `data/flights_by_carrier_day_hour.csv.gz` tiene los vuelos
#     nacionales entre 2006 y 2008, agregados por año, mes, día de la semana,
#     hora programada de salida (`scheduled_departure_hour`) y aerolínea
#     (`reporting_airline`). Use las columnas `operated_flights` (vuelos
#     operados) y `delayed_departure_15_flights` (vuelos que salieron con 15
#     minutos o más de demora).

#     Siga estos pasos:

#     1. Calcule la tasa nacional de demora de cada hora programada de salida:
#        vuelos demorados sobre vuelos operados, con todas las aerolíneas
#        juntas.
#     2. Para cada aerolínea, calcule las demoras esperadas: en cada hora,
#        multiplique sus vuelos operados por la tasa nacional de esa hora, y
#        sume sobre todas las horas. Son las demoras que tendría si en cada hora
#        se comportara como el promedio nacional.
#     3. Divida las demoras observadas entre las esperadas. Un valor mayor que 1
#        significa que la aerolínea se demora más de lo que explican sus
#        horarios.

#     Genere dos archivos en `submission/`, sin el índice de Pandas y con las
#     columnas en el orden indicado:

#     1. `hourly_delay_rates.csv`, con una fila por hora, de 0 a 23:
#        `scheduled_departure_hour`, `operated_flights`,
#        `delayed_departure_15_flights` y `delay_rate`.

#     2. `carrier_adjusted_delays.csv`, con una fila por aerolínea:
#        `reporting_airline`, `operated_flights`,
#        `delayed_departure_15_flights`, `delay_rate` (la tasa sin ajustar),
#        `expected_delayed_flights`, `observed_to_expected_ratio`, `crude_rank`
#        y `adjusted_rank`. Incluya solamente aerolíneas con al menos 100 000
#        vuelos operados. `crude_rank` es la posición según `delay_rate` y
#        `adjusted_rank` la posición según `observed_to_expected_ratio`; en
#        ambos, 1 es la peor aerolínea. Ordene la tabla por `adjusted_rank`.

#     Compare los dos rankings: las aerolíneas que cambian de posición son las
#     que el ranking sin ajustar juzga mal por sus horarios.

#     La función también debe retornar las dos tablas, en el mismo orden.

#     Ejemplo del formato de `carrier_adjusted_delays.csv`:

#         reporting_airline,operated_flights,...,crude_rank,adjusted_rank
#         EV,819223,...,1,1
#         ...
#     """

#     raise NotImplementedError
import zipfile
from pathlib import Path

import pandas as pd

COLS_REQUERIDAS = [
    "reporting_airline",
    "scheduled_departure_hour",
    "operated_flights",
    "delayed_departure_15_flights",
]


def cargar_contingencia(data_dir):
    tablas = []
    for ruta in sorted(data_dir.rglob("*")):
        if not ruta.is_file() or ruta.name == ".gitkeep" or ruta.name.startswith("."):
            continue

        if ruta.suffix == ".zip":
            with zipfile.ZipFile(ruta, "r") as zf:
                for nombre in sorted(zf.namelist()):
                    partes = Path(nombre).parts
                    if "__MACOSX" in partes or Path(nombre).name.startswith("."):
                        continue
                    if nombre.endswith((".csv", ".csv.gz")):
                        with zf.open(nombre) as archivo:
                            tablas.append(pd.read_csv(archivo, usecols=COLS_REQUERIDAS))
                    elif nombre.endswith(".parquet"):
                        with zf.open(nombre) as archivo:
                            tablas.append(
                                pd.read_parquet(archivo, columns=COLS_REQUERIDAS)
                            )
        elif ruta.name.endswith((".csv", ".csv.gz")):
            tablas.append(pd.read_csv(ruta, usecols=COLS_REQUERIDAS))
        elif ruta.suffix == ".parquet":
            tablas.append(pd.read_parquet(ruta, columns=COLS_REQUERIDAS))

    df = pd.concat(tablas, ignore_index=True)
    df["reporting_airline"] = df["reporting_airline"].astype(str).str.strip()
    df["scheduled_departure_hour"] = df["scheduled_departure_hour"].astype(int)
    df["operated_flights"] = df["operated_flights"].astype("int64")
    df["delayed_departure_15_flights"] = df["delayed_departure_15_flights"].astype(
        "int64"
    )

    return df.groupby(
        ["reporting_airline", "scheduled_departure_hour"], as_index=False
    )[["operated_flights", "delayed_departure_15_flights"]].sum()


def pregunta_01():
    actividad_dir = Path(__file__).resolve().parents[1]
    data_dir = actividad_dir / "data"
    submission_dir = actividad_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    contingencia = cargar_contingencia(data_dir)

    # 1. Tasas globales de retraso por hora programada (hourly_delay_rates.csv)
    hourly = (
        contingencia.groupby("scheduled_departure_hour", as_index=False)[
            ["operated_flights", "delayed_departure_15_flights"]
        ]
        .sum()
        .set_index("scheduled_departure_hour")
        .reindex(range(24), fill_value=0)
        .reset_index()
    )
    hourly["delay_rate"] = (
        hourly["delayed_departure_15_flights"] / hourly["operated_flights"]
    )
    hourly.to_csv(submission_dir / "hourly_delay_rates.csv", index=False)

    # 2. Demoras ajustadas por horario para aerolíneas con >= 150,000 vuelos operados
    totales_aerolinea = contingencia.groupby("reporting_airline", as_index=False)[
        "operated_flights"
    ].sum()
    aerolineas_validas = totales_aerolinea.loc[
        totales_aerolinea["operated_flights"] >= 150_000, "reporting_airline"
    ]

    detalle = contingencia[
        contingencia["reporting_airline"].isin(aerolineas_validas)
    ].merge(
        hourly[["scheduled_departure_hour", "delay_rate"]],
        on="scheduled_departure_hour",
        how="left",
    )
    detalle["expected_delayed_flights"] = (
        detalle["operated_flights"] * detalle["delay_rate"]
    )

    carriers = detalle.groupby("reporting_airline", as_index=False).agg(
        operated_flights=("operated_flights", "sum"),
        delayed_departure_15_flights=("delayed_departure_15_flights", "sum"),
        expected_delayed_flights=("expected_delayed_flights", "sum"),
    )
    carriers["delay_rate"] = (
        carriers["delayed_departure_15_flights"] / carriers["operated_flights"]
    )
    carriers["observed_to_expected_ratio"] = (
        carriers["delayed_departure_15_flights"]
        / carriers["expected_delayed_flights"]
    )
    carriers["crude_rank"] = (
        carriers["delay_rate"].rank(ascending=False, method="min").astype(int)
    )
    carriers["adjusted_rank"] = (
        carriers["observed_to_expected_ratio"]
        .rank(ascending=False, method="min")
        .astype(int)
    )

    carriers = carriers.sort_values("adjusted_rank").reset_index(drop=True)[
        [
            "reporting_airline",
            "operated_flights",
            "delayed_departure_15_flights",
            "delay_rate",
            "expected_delayed_flights",
            "observed_to_expected_ratio",
            "crude_rank",
            "adjusted_rank",
        ]
    ]
    carriers.to_csv(submission_dir / "carrier_adjusted_delays.csv", index=False)


if __name__ == "__main__":
    pregunta_01()