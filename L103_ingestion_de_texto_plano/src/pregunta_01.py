# def pregunta_01():
#     """
#     El archivo `data/clusters_report.txt` es un reporte de clústeres de
#     palabras clave pensado para ser leído por una persona, no por un programa:
#     los encabezados ocupan varias líneas, las columnas están alineadas con
#     espacios y la lista de palabras clave de un clúster continúa en las líneas
#     siguientes.

#     Su tarea es convertir ese reporte en un DataFrame de Pandas con una fila
#     por clúster y las columnas:

#     - `cluster`: número del clúster, como entero.
#     - `cantidad_de_palabras_clave`: como entero.
#     - `porcentaje_de_palabras_clave`: como número decimal; por ejemplo, el
#       texto `15,9 %` debe quedar como `15.9`.
#     - `principales_palabras_clave`: todas las palabras clave del clúster en un
#       solo texto, separadas por una coma y un único espacio.

#     Retorne el DataFrame.

#     Ejemplo del formato de la respuesta (se omite la última columna):

#            cluster  cantidad_de_palabras_clave  porcentaje_de_palabras_clave
#         0        1                         105                          15.9
#         1        2                         102                          15.4
#         ...
#     """

#     raise NotImplementedError
import gzip
import re
from pathlib import Path

import pandas as pd


def pregunta_01():
    carpeta_datos = Path(__file__).resolve().parents[1] / "data"
    archivos = list(carpeta_datos.glob("clusters_report*"))
    ruta = archivos[0] if archivos else next(
        f for f in carpeta_datos.iterdir() if f.is_file() and f.name != ".gitkeep"
    )

    if ruta.suffix == ".gz":
        with gzip.open(ruta, "rt", encoding="utf-8") as archivo:
            lineas = archivo.readlines()
    else:
        with open(ruta, "r", encoding="utf-8") as archivo:
            lineas = archivo.readlines()

    patron_inicio = re.compile(r"^\s*(\d+)\s+(\d+)\s+(\d+[.,]\d+)\s*%?\s+(.*)$")
    registros = []
    actual = None

    for linea in lineas:
        coincidencia = patron_inicio.match(linea)
        if coincidencia:
            actual = {
                "cluster": int(coincidencia.group(1)),
                "cantidad_de_palabras_clave": int(coincidencia.group(2)),
                "porcentaje_de_palabras_clave": float(
                    coincidencia.group(3).replace(",", ".")
                ),
                "principales_palabras_clave": [coincidencia.group(4).strip()],
            }
            registros.append(actual)
        elif actual is not None and linea.strip():
            actual["principales_palabras_clave"].append(linea.strip())

    for registro in registros:
        texto = " ".join(registro["principales_palabras_clave"])
        texto = re.sub(r"\s+", " ", texto).strip()
        texto = re.sub(r"\s*,\s*", ", ", texto)
        registro["principales_palabras_clave"] = texto.rstrip(" .").lower()

    return pd.DataFrame(registros)