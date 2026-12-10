# def pregunta_07():
#     """
#     Para cada valor distinto de la segunda columna (`value`), construya la
#     lista de letras de la primera columna (`letter`) que aparecen con ese
#     valor. Conserve las letras repetidas y el orden en que aparecen en el
#     archivo. Retorne una lista de tuplas `(valor, letras)` ordenada por el
#     valor.

#     Ejemplo del formato de la respuesta:

#         [(0, ["C"]), (1, ["E", "B", "E"]), (2, ["A", "E"]), ...]
#     """

#     raise NotImplementedError
import csv
import gzip


def pregunta_07():
    grupos = {}
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        separador = "\t" if "\t" in archivo.readline() else ","
        archivo.seek(0)
        lector = csv.reader(archivo, delimiter=separador)
        for fila in lector:
            if not fila or not fila[1].isdigit():
                continue
            letra = fila[0]
            numero = int(fila[1])
            if numero not in grupos:
                grupos[numero] = []
            grupos[numero].append(letra)

    return sorted(grupos.items())