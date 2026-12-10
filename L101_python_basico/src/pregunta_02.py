# def pregunta_02():
#     """
#     Cuente cuántos registros hay para cada letra de la primera columna
#     (`letter`). Retorne una lista de tuplas `(letra, cantidad)` ordenada
#     alfabéticamente por la letra.

#     Ejemplo del formato de la respuesta:

#         [("A", 8), ("B", 7), ("C", 5), ...]
#     """

#     raise NotImplementedError
import csv
import gzip


def pregunta_02():
    conteo = {}
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        separador = "\t" if "\t" in archivo.readline() else ","
        archivo.seek(0)
        lector = csv.reader(archivo, delimiter=separador)
        for fila in lector:
            if not fila or not fila[1].isdigit():
                continue
            letra = fila[0]
            conteo[letra] = conteo.get(letra, 0) + 1
    return sorted(conteo.items())