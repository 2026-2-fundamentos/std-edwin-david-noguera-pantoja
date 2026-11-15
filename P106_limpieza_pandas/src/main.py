#Este script se encarga de ralizar un diagnostico columna por columna para identificar posibles errores

from pathlib import Path
from altair import value
import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1] # para aceder a la carpeta raiz
INPUT_FILE = ACTIVITY_DIR / "data" / "ventas.csv"
OUTPUT_FILE = ACTIVITY_DIR / "submission" / "ventas.csv" # genera un archivo de salida, para no tocar el original

suppliers_replaces = {
    "amazon web services colombia": "Amazon Web Services Colombia",
    "BANCOLOMBIA S.A.": "Bancolombia S.A.",
    "Cementos Argos SA": "Cementos Argos S.A.",
    "cementos argos s.a.": "Cementos Argos S.A.",
    "Corona SAS": "Corona S.A.S.",
    "Ecopetrol  S.A.": "Ecopetrol S.A.",
    "GOOGLE COLOMBIA LTDA.": "Google Colombia Ltda.",
    "Grupo  Éxito  S.A.": "Grupo Éxito S.A.",
    "IBM Colombia SAS.": "IBM Colombia S.A.S.",
    "ibm colombia s.a.s.": "IBM Colombia S.A.S.",
    "MICROSOFT COLOMBIA INC.": "Microsoft Colombia Inc.",
    "Nutresa SA": "Nutresa S.A.",
    "nutresa s.a.": "Nutresa S.A.",
    "oracle colombia ltda.": "Oracle Colombia Ltda.",
    "POSTOBÓN S.A.": "Postobon S.A.",
    "SAP Colombia SAS": "SAP Colombia S.A.S.",
    "Schneider  Electric": "Schneider Electric",
    "SIEMENS S.A.S.": "Siemens S.A.S.",
    "siemens s.a.s.": "Siemens S.A.S.",
    "Sura  S.A.": "Sura S.A.",
    "Telefónica  Colombia": "Telefónica Colombia",

}

COUNTRY_REPLACEMENTS = {
    "CO": "COL",
    "COLOMBIA": "COL",
    "Colombia": "COL",
    "colombia": "COL",
}

CITY_REPLACEMENTS = {
    "bogotá": "Bogotá",
    "BOGOTÁ": "Bogotá",
    "Medellin": "Medellín",
    "medellín": "Medellín",
    "MEDELLÍN": "Medellín",
}

# Creacion de las funciones para realizar los diagnosticos requeridos , como poe ejmplo limpar nombres de columnas 

# limpir nombres de columnas
def clean_column_names(df):
    # Casos tipicos en la columna
    # ' Supplier ID ' -> "supplier_id"
    # 'City ' -> "city"
    # 'Purchase Date' -> "purchase_date"
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_") # elimina espacios, converte a minusculas y remplaza espacios por gion bajo
    return df

def clean_supplier_column(df): #Arregla espacios al final o inicio y pasa todo a minusculas
    df["supplier"] = df["supplier"].str.strip() # corrige errores de espacios en blanco
    df["supplier"] = df["supplier"].replace(suppliers_replaces) # reemplaza los nombres de los proveedores
    return df


def clean_country_column(df): #Arregla espacios al final o inicio y pasa todo a minusculas
    df["country"] = df["country"].str.strip() # corrige errores de espacios en blanco
    df["country"] = df["country"].replace(COUNTRY_REPLACEMENTS) # reemplaza los nombres de los proveedores
    return df

def clean_city_column(df): #Arregla espacios al final o inicio y pasa todo a minusculas
    df["city"] = df["city"].str.strip() # corrige errores de espacios en blanco
    df["city"] = df["city"].replace(CITY_REPLACEMENTS) # reemplaza los nombres de lAS ciudades
    return df

def clean_purchase_date_column(df):

    def convert_yyyy_s_mm_s_dd_to_yyyy_mm_dd(series): #lo que se dice en el nombre de debe  hacer en el codigo de abjo
        # Convierte fechas en formato "YYYY/MM/DD" a "YYYY-MM-DD"
        series = series.str.replace(r"(\d{4})/(\d{2})/(\d{2})", r"\1-\2-\3", regex=True)
        return series

    def convert_mmddyyyy_to_yyyy_mm_dd(series):
        # Corrige solo fechas con el día primero, cuando el día es mayor que 12.
        def convert_date(match):
            g1, g2, g3 = match.groups()
            if int(g2) > 12:  # el dia aparece en la mitad
                return f"{g3}-{g1}-{g2}"
            return f"{g3}-{g2}-{g1}"

        return series.str.replace(r"(\d{2})/(\d{2})/(\d{4})", convert_date, regex=True)
    
    def convert_mmddyy_to_yyyy_mm_dd_separate_whit_dots(Series):
        #corrige fechas en formato "DD.MM.YY" a "YYYY-MM-DD"
        return Series.str.replace(r"(\d{2})\.(\d{2})\.(\d{4})", r"\3-\2-\1", regex=True)

    def conver_dd_mm_yy_to_yyyy_mm_dd_separate_with_hyphens(Series):
        #corrige fechas con "DD-MM-YY" a "YYYY-MM-DD" separando con guiones
        return Series.str.replace(r"^(\d{2})-(\d{2})-(\d{2})$", r"20\3-\2-\1", regex=True)

    

    df["purchase_date"] = df["purchase_date"].str.strip()
    df["purchase_date"] = convert_yyyy_s_mm_s_dd_to_yyyy_mm_dd(df["purchase_date"])
    df["purchase_date"] = convert_mmddyyyy_to_yyyy_mm_dd(df["purchase_date"])
    df["purchase_date"] = convert_mmddyy_to_yyyy_mm_dd_separate_whit_dots(df["purchase_date"])
    df["purchase_date"] = conver_dd_mm_yy_to_yyyy_mm_dd_separate_with_hyphens(df["purchase_date"])
    return df

def clean_amount_column(df): #Arregla espacios al final o inicio y pasa todo a minusculas
    def clean_string_anding_whit_K(series):
        #convierte valores como 1.5K a 1500
        def convert_value(value):
            if isinstance(value, str) and value.endswith("K"):
                try:
                    return int(float(value[:-1]) * 1000)
                except ValueError:
                    return value
            return value
        return series.apply(convert_value)

    def clean_string_anding_whih_COP(series):
        #convierte valores como 'COP 1,250,000' a 1250000
        def convert_value(value):
            if isinstance(value, str) and value.startswith("COP"):
                try:
                    return int(value[3:].replace(",", "").strip())
                except ValueError:
                    return value
            return value
        return series.apply(convert_value)

    def clean_string_anding_whih_dollar(series):
        #convierte valores como '$1,250,000' a 1250000
        def convert_value(value):
            if isinstance(value, str) and value.startswith("$"):
                try:
                    return int(value[1:].replace(",", "").strip())
                except ValueError:
                    return value
            return value
        return series.apply(convert_value)

    def remove_dots(series):
        #convierte valores como '1.250.000' a 1250000
        def convert_value(value):
            if isinstance(value, str) and "." in value:
                try:
                    return int(value.replace(".", "").strip())
                except ValueError:
                    return value
            return value
        return series.apply(convert_value)

    df["amount"] = df["amount"].str.strip() # corrige errores de espacios en blanco
    df["amount"] = clean_string_anding_whit_K(df["amount"])
    df["amount"] = clean_string_anding_whih_COP(df["amount"])
    df["amount"] = remove_dots(df["amount"])
    df["amount"] = clean_string_anding_whih_dollar(df["amount"])
    return df

def clean_discount_column(df):
    df["discount"] = df["discount"].str.strip() # corrige errores de espacios en blanco
    #corregir '10','10%', '15%','20','20%'
    df["discount"] = df["discount"].str.replace("%", "", regex=False)
    # dejar todos en decimal, si es mayor a 1, dividir entre 100
    df["discount"] = df["discount"].map(lambda x: float(x)/100 if not pd.isna(x) and float(x) > 1 else x)
    return df

def clean_weight_column(df):
    #Esta funcion se encargara de limpiar la columna de peso, eliminando espaciosn u otras represntaciones diferentes a la estandar, como por ejemplo "ton" y convertirlo a kilogramos
    df["weight"] = df["weight"].str.strip() # corrige errores de espacios
    # corregir valores que terminan en ' ton' y multiplicar por 1000
    def convert_ton_to_kg(value):
        if isinstance(value, str) and value.endswith(" ton"):
            try:
                return float(value[:-4].strip()) * 1000
            except ValueError:
                return value
        return value

    def convert_g_to_kg(value):
        if isinstance(value, str) and value.endswith("g"):
            try:
                return float(value[:-1].strip()) / 1000
            except ValueError:
                return value
        return value

    def remove_kg(value):
        if isinstance(value, str) and value.endswith("kg"):
            try:
                return float(value[:-2].strip())
            except ValueError:
                return value
        return value

    df["weight"] = df["weight"].apply(convert_ton_to_kg)
    df["weight"] = df["weight"].str.replace(",", ".", regex=False) #Remplaza coma por punto, regex=False porque estamos buscando una coma literal, no una expresión regular.
    df["weight"] = df["weight"].apply(convert_g_to_kg)
    df["weight"] = df["weight"].apply(remove_kg)
    return df

def clean_unit_price_column(df):
    df["unit_price"] = df["unit_price"].str.strip() # corrige errores de espacios
    # eliminar decimales .00
    def remove_decimal_zeros(value):
        if isinstance(value, str) and value.endswith(".00"):
            return value[:-3]
        return value

    df["unit_price"] = df["unit_price"].apply(remove_decimal_zeros)
    df["unit_price"] = df["unit_price"].str.replace(r"[$,.]", "", regex=True) #Remplaza $ por nada regex=False porque estamos buscando una coma literal, no una expresión regular.

    #convertir negativos a positivo
    # 1. Convertir la columna de texto a numérico (entero o flotante)
    df["unit_price"] = pd.to_numeric(df["unit_price"])

    # 2. Ahora sí puedes aplicar abs() sin que lance TypeError
    df["unit_price"] = df["unit_price"].abs()

    # convertir valores negativos a positivos
    return df

def clean_email_column(df):
    # Corrige errores de espacios en blanco al inicio y al final
    df["contact_email"] = df["contact_email"].str.strip() 
    
    # Reemplazamos "sin correo" o "no correo" por pd.NA
    # (no|sin) permite que detecte ambas variaciones sin importar mayúsculas/minúsculas
    df["contact_email"] = df["contact_email"].replace(r"(?i)^(no|sin)\s*correo$", pd.NA, regex=True)
    
    # Si los valores vinieran con comillas literales desde el CSV (ej: 'sin correo')
    # también podemos limpiarlas por si acaso:
    df["contact_email"] = df["contact_email"].replace(r"(?i)^'(no|sin)\s*correo'$", pd.NA, regex=True)
    
    return df

def main():
    df = pd.read_csv(INPUT_FILE) # le pasamos la copia
    df = clean_column_names(df) # limpiamos los nombres de las columnas
    df = clean_supplier_column(df) 
    df = clean_country_column(df)
    df = clean_city_column(df)
    df = clean_purchase_date_column(df)
    df = clean_amount_column(df)
    df = clean_discount_column(df)
    df = clean_weight_column(df)
    df = clean_unit_price_column(df)
    df = clean_email_column(df)
    df.to_csv(OUTPUT_FILE, index=False) # guardamos el archivo limpio en la carpeta submission  
   


if __name__ == "__main__":
    main()