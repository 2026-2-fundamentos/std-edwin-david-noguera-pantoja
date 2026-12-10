# def pregunta_06():
#     """
#     Usando `data/tbl1.tsv`, obtenga los valores distintos de la columna `c4`,
#     conviértalos a mayúsculas y retórnelos como una lista ordenada
#     alfabéticamente.

#     Ejemplo del formato de la respuesta:

#         ["A", "B", "C", "D", "E", "F", "G"]
#     """

#     raise NotImplementedError
from pathlib import Path
import pandas as pd


def pregunta_06():
    ruta = next((Path(__file__).resolve().parents[1] / "data").glob("tbl1.*"))
    tbl1 = pd.read_csv(ruta, sep=None, engine="python")
    return sorted(tbl1["c4"].str.upper().unique().tolist())