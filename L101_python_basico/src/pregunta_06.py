# def pregunta_06():
#     """
#     La quinta columna (`metrics`) contiene pares `clave:valor` separados por
#     comas. Para cada clave, encuentre el valor mínimo y el valor máximo que
#     aparecen en todo el archivo. Retorne una lista de tuplas
#     `(clave, mínimo, máximo)` ordenada alfabéticamente por la clave.

#     Observe que el orden es mínimo y luego máximo, al contrario de la
#     pregunta 5.

#     Ejemplo del formato de la respuesta:

#         [("aaa", 1, 9), ("bbb", 1, 9), ...]
#     """

#     raise NotImplementedError
import csv
import gzip


def pregunta_06():
    valores = {}
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        separador = "\t" if "\t" in archivo.readline() else ","
        archivo.seek(0)
        lector = csv.reader(archivo, delimiter=separador)
        for fila in lector:
            if not fila or not fila[1].isdigit():
                continue
            pares = fila[4].split(",")
            for par in pares:
                clave, numero = par.split(":")
                clave = clave.strip()
                if clave not in valores:
                    valores[clave] = []
                valores[clave].append(int(numero))

    resultado = []
    for clave in sorted(valores):
        resultado.append((clave, min(valores[clave]), max(valores[clave])))
    return resultado