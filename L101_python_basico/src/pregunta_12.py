# def pregunta_12():
#     """
#     Para cada letra de la primera columna (`letter`), sume todos los valores
#     numéricos de los pares `clave:valor` de la quinta columna (`metrics`).
#     Retorne un diccionario `{letra: suma}` con las letras en orden alfabético.

#     Ejemplo del formato de la respuesta:

#         {"A": 177, "B": 187, "C": 114, ...}
#     """

#     raise NotImplementedError
import csv
import gzip


def pregunta_12():
    sumas = {}
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        separador = "\t" if "\t" in archivo.readline() else ","
        archivo.seek(0)
        lector = csv.reader(archivo, delimiter=separador)
        for fila in lector:
            if not fila or not fila[1].isdigit():
                continue
            letra = fila[0]
            suma_fila = 0
            for par in fila[4].split(","):
                numero = int(par.split(":")[1])
                suma_fila += numero
            sumas[letra] = sumas.get(letra, 0) + suma_fila

    return dict(sorted(sumas.items()))