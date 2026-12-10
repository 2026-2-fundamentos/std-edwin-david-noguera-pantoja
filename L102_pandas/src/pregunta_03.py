# def pregunta_03():
#     """
#     Usando `data/tbl0.tsv`, cuente cuántos registros hay para cada categoría
#     de la columna `c1`. Retorne una Serie de Pandas cuyo índice son las
#     categorías, en orden alfabético, y cuyos valores son las cantidades.

#     Ejemplo del formato de la respuesta:

#         c1
#         A     8
#         B     7
#         C     5
#         ...
#     """

#     raise NotImplementedError
from pathlib import Path
import pandas as pd


def pregunta_03():
    ruta = next((Path(__file__).resolve().parents[1] / "data").glob("tbl0.*"))
    tbl0 = pd.read_csv(ruta, sep=None, engine="python")
    return tbl0["c1"].value_counts().sort_index()