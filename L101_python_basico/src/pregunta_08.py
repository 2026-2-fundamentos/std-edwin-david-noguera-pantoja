# def pregunta_08():
#     """
#     Repita la pregunta 7, pero ahora cada lista de letras debe contener cada
#     letra una sola vez y estar ordenada alfabéticamente. Retorne una lista de
#     tuplas `(valor, letras)` ordenada por el valor.

#     Ejemplo del formato de la respuesta:

#         [(0, ["C"]), (1, ["B", "E"]), (2, ["A", "E"]), ...]
#     """

#     raise NotImplementedError
import csv
import gzip


def pregunta_08():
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
                grupos[numero] = set()
            grupos[numero].add(letra)

    resultado = []
    for numero in sorted(grupos):
        resultado.append((numero, sorted(grupos[numero])))
    return resultado