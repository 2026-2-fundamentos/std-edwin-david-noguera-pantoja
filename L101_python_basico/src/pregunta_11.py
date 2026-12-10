# def pregunta_11():
#     """
#     La cuarta columna (`codes`) contiene letras minúsculas separadas por
#     comas. Para cada una de esas letras, sume los valores de la segunda
#     columna (`value`) de los registros en los que aparece. Retorne un
#     diccionario `{letra: suma}` con las letras en orden alfabético.

#     Ejemplo del formato de la respuesta:

#         {"a": 122, "b": 49, "c": 91, ...}
#     """

#     raise NotImplementedError
import csv
import gzip


def pregunta_11():
    sumas = {}
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        separador = "\t" if "\t" in archivo.readline() else ","
        archivo.seek(0)
        lector = csv.reader(archivo, delimiter=separador)
        for fila in lector:
            if not fila or not fila[1].isdigit():
                continue
            valor = int(fila[1])
            letras = fila[3].split(",")
            for letra in letras:
                letra = letra.strip()
                sumas[letra] = sumas.get(letra, 0) + valor

    return dict(sorted(sumas.items()))