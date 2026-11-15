#Este script se encarga de ralizar un diagnostico columna por columna para identificar posibles errores
# aqui el dignostico ya itera sobre una copia del archivo limpio
from pathlib import Path
import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1] # para aceder a la carpeta raiz
INPUT_FILE = ACTIVITY_DIR / "data" / "ventas.csv"
OUTPUT_FILE = ACTIVITY_DIR / "submission" / "ventas.csv" # genera un archivo de salida, para no tocar el original

# Creacion de las funciones para realizar los diagnosticos requeridos , como poe ejmplo limpar nombres de columnas 


# def main():
#     df = pd.read_csv(OUTPUT_FILE) # le pasamos la copia
#     for col in df.columns:
#         print(repr(col))# imprime la representacion o nombre solamente
#         #print(df[col].describe()) #regresa un resumen estadistico
   
#=========================
#Diagnostico para supliers_id
#=========================

# def main():
#     df = pd.read_csv(OUTPUT_FILE) # le pasamos la copia
#     assert len(df.index) == len(set(df.index)), "Hay indices duplicados en el dataframe" #compara el largo del dataframe con el largo del set de indices, si hay duplicados el set es mas corto
   
#=========================
#Diagnostico para supliers
#========================= 

# def main():
#     df = pd.read_csv(OUTPUT_FILE) # le pasamos la copia pero tener cuidado de no remplazar nada en el def del main , para ver los errores de la columna
#     series = df["purchase_date"]
#     series = series.drop_duplicates()
#     series = series.sort_values(ascending=True)
#     print(series, series.count())
#     #Mejor imprimir el valor para ver toda la cadena
#     for carater in series:
#        print(repr(carater)) # imprime la representacion o nombre solamente, para ver los errores mejor
        #con esta informacion vamos al main a corregir paso por paso los erres enconrados

    ###===========
    ### este codigo es aparte solo para fecha, debe apagar lo demas para ver los errores
    ###===========
# def main():
#     df = pd.read_csv(OUTPUT_FILE) # le pasamos la copia pero tener cuidado de no remplazar nada en el def del main , para ver los errores de la columna
#     series = df["purchase_date"]
#     #series = series.replace(r"\d", "d", regex=True)

#     #selecionar dd/dd/dddd
#     #series = series[series.str.match(r"(\d{2})/(\d{2})/(\d{4})")] #Quedo en dia/mes/año?


#     series = series.drop_duplicates()
#     series = series.sort_values(ascending=True)
#     series = series.to_list()
#     series = sorted(series, key=lambda x: len(x))
#     for value in series:
#             print(repr(value)) # imprime la representacion o nombre solamente, para ver los errores mejor


    ###===========
    ### este codigo es aparte solo para cantidad, es muy similar a las fechas debe apagar lo demas para ver los errores
    ###===========
# def main():
#     df = pd.read_csv(OUTPUT_FILE) # le pasamos la copia pero tener cuidado de no remplazar nada en el def del main , para ver los errores de la columna
#     series = df["amount"]

#     series = series.drop_duplicates()
#     series = series.sort_values(ascending=True)
#     series = series.to_list()
#     # colocamos en una lista todas los valores que terminen en K
#     #series = [s for s in series if isinstance(s, str) and "." in s] # se quita si se quiere diagnosticar con todos los casos
#     #series = sorted(series, key=lambda x: len(x))
#     for value in series:
#             print(repr(value)) # imprime la representacion o nombre solamente, para ver los errores mejor


    ###===========
    ### este codigo es aparte solo para descuento, es muy similar a las montos debe apagar lo demas para ver los errores
    ###===========
# def main():
#     df = pd.read_csv(OUTPUT_FILE) # le pasamos la copia pero tener cuidado de no remplazar nada en el def del main , para ver los errores de la columna
#     series = df["discount"]

#     series = series.drop_duplicates()
#     series = series.sort_values(ascending=True)
#     series = series.to_list()
#     # colocamos en una lista todas los valores que terminen en K
#     #series = [s for s in series if isinstance(s, str) and "." in s] # se quita si se quiere diagnosticar con todos los casos
#     #series = sorted(series, key=lambda x: len(x))
#     for value in series:
#             print(repr(value)) # imprime la representacion o nombre solamente, para ver los errores mejor


###===========
    ### este codigo es aparte solo para peso, es muy similar a las montos debe apagar lo demas para ver los errores
    ###===========
# def main():
#     df = pd.read_csv(OUTPUT_FILE) # le pasamos la copia pero tener cuidado de no remplazar nada en el def del main , para ver los errores de la columna
#     series = df["weight"]

#     series = series.drop_duplicates()
#     series = series.sort_values(ascending=True)
#     series = series.to_list()
#     # colocamos en una lista todas los valores que terminen en ton para ver su eztructura y hacer correciones
#     #series = [s for s in series if isinstance(s, str) and s.endswith(" ton")] # se quita si se quiere diagnosticar con todos los casos
#     #series = sorted(series, key=lambda x: len(x))
#     #series = [s for s in series if isinstance(s, str) and s.endswith(" kg")] # se quita si se quiere diagnosticar con todos los casos

#     for value in series:
#             print(repr(value)) # imprime la representacion o nombre solamente, para ver los errores mejor


###===========
    ### este codigo es aparte solo par ver units,unit_price, es muy similar a las montos debe apagar lo demas para ver los errores
###===========
def main():
    df = pd.read_csv(OUTPUT_FILE) # le pasamos la copia pero tener cuidado de no remplazar nada en el def del main , para ver los errores de la columna
    series = df["contact_email"]
    print(df["contact_email"].dtype)
    series = series.drop_duplicates()
    series = series.sort_values(ascending=True)
    series = series.to_list()
    
    # colocamos en una lista todas los valores que terminen en ton para ver su eztructura y hacer correciones
    #series = [s for s in series if isinstance(s, str) and s.endswith(" ton")] 
    # se quita si se quiere diagnosticar con    print(series) todos los casos
    #series = sorted(series, key=lambda x: len(x))
    #series = [s for s in series if isinstance(s, str) and s.find("$")] # se quita si se quiere diagnosticar con todos los casos

    #consultar el tipo de dato que tiene la columna, numero float o str
    for value in series:
            print(repr(value)) # imprime la representacion o nombre solamente, para ver los errores mejor
            #print(type(value)) # imprime el tipo de dato de cada valor, para ver los errores mejor



    # d = {} # esto es temporal incluso sin tener todo el diccionario de reemplazo, podemos ir viendo los errores y agregando al diccionario
    # for i in  series:
    #     key = i.lower()
    #     key = key.strip() # elimina espacios en blanco al inicio y al final
    #     key = key.replace("  ", " ") # remplaza 2 por 1

    #     if key in d:
    #         d[key].append(i)
    #         d[key] = list(set(d[key])) # elimina duplicados
    #     else:
    #         d[key] = [i]
    # for key, values in d.items():
    #     print(f"{key})")
    #     for v in values:
    #         print(f"    {v}")

if __name__ == "__main__":
    main()
