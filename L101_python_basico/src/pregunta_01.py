# def pregunta_01():
#     """
#     Calcule la suma de los valores de la segunda columna (`value`) del
#     archivo `data/data.csv.gz` y retorne el resultado como un número entero.

#     Ejemplo del formato de la respuesta:

#         214
#     """

#     raise NotImplementedError
import csv
import gzip


def pregunta_01():
    total = 0
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        separador = "\t" if "\t" in archivo.readline() else ","
        archivo.seek(0)
        lector = csv.reader(archivo, delimiter=separador)
        for fila in lector:
            if not fila or not fila[1].isdigit():
                continue
            total += int(fila[1])
    return total