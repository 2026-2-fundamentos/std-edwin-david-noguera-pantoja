# def pregunta_05():
#     """
#     Para cada letra de la primera columna (`letter`), encuentre el valor
#     máximo y el valor mínimo de la segunda columna (`value`). Retorne una lista
#     de tuplas `(letra, máximo, mínimo)` ordenada alfabéticamente por la letra.

#     Ejemplo del formato de la respuesta:

#         [("A", 9, 2), ("B", 9, 1), ...]
#     """

#     raise NotImplementedError
import csv
import gzip


def pregunta_05():
    valores = {}
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        separador = "\t" if "\t" in archivo.readline() else ","
        archivo.seek(0)
        lector = csv.reader(archivo, delimiter=separador)
        for fila in lector:
            if not fila or not fila[1].isdigit():
                continue
            letra = fila[0]
            valor = int(fila[1])
            if letra not in valores:
                valores[letra] = []
            valores[letra].append(valor)

    resultado = []
    for letra in sorted(valores):
        resultado.append((letra, max(valores[letra]), min(valores[letra])))
    return resultado