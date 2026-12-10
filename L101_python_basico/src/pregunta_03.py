# def pregunta_03():
#     """
#     Sume los valores de la segunda columna (`value`) para cada letra de la
#     primera columna (`letter`). Retorne una lista de tuplas `(letra, suma)`
#     ordenada alfabéticamente por la letra.

#     Ejemplo del formato de la respuesta:

#         [("A", 53), ("B", 36), ("C", 27), ...]
#     """

#     raise NotImplementedError
import csv
import gzip


def pregunta_03():
    sumas = {}
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        separador = "\t" if "\t" in archivo.readline() else ","
        archivo.seek(0)
        lector = csv.reader(archivo, delimiter=separador)
        for fila in lector:
            if not fila or not fila[1].isdigit():
                continue
            letra = fila[0]
            valor = int(fila[1])
            sumas[letra] = sumas.get(letra, 0) + valor
    return sorted(sumas.items())