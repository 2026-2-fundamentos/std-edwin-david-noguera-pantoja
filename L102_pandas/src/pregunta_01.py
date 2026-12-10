# def pregunta_01():
#     """
#     ¿Cuántos registros tiene la tabla `data/tbl0.tsv`? Retorne la cantidad
#     como un número entero.

#     Ejemplo del formato de la respuesta:

#         40
#     """

#     raise NotImplementedError
from pathlib import Path
import pandas as pd


def pregunta_01():
    ruta = next((Path(__file__).resolve().parents[1] / "data").glob("tbl0.*"))
    tbl0 = pd.read_csv(ruta, sep=None, engine="python")
    return len(tbl0)