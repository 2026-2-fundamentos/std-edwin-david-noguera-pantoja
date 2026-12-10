# import pandas as pd


# def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
#     """
#     Una cadena de suministros de oficina vende mucho, pero la gerencia
#     sospecha que parte de esas ventas no deja utilidad. El archivo
#     `data/superstore_orders.csv.gz` tiene una fila por línea de pedido, con
#     el número de pedido (`Order ID`), las ventas (`Sales`), la utilidad
#     (`Profit`), el descuento aplicado (`Discount`, como proporción), el
#     segmento del cliente (`Customer Segment`) y la categoría del producto
#     (`Product Category`). Una utilidad negativa significa que la línea se
#     vendió con pérdida.

#     Use estas definiciones:

#     - Margen (`profit_margin`): utilidad sobre ventas.
#     - Línea con pérdida: una línea cuya utilidad es negativa.
#     - `loss_line_rate`: la proporción de líneas con pérdida.
#     - `lost_profit`: la suma de las pérdidas de las líneas con pérdida,
#       escrita como número positivo.
#     - Rango de descuento (`discount_band`): `0%` si no hubo descuento,
#       `1%-5%` si fue mayor que 0 y hasta 5 %, `6%-10%` si fue mayor que 5 % y
#       hasta 10 %, y `más de 10%` en otro caso.

#     Genere tres archivos en `submission/`, sin el índice de Pandas y con las
#     columnas en el orden indicado:

#     1. `profitability_summary.csv`, con una sola fila: `lines` (cantidad de
#        líneas), `orders` (pedidos distintos), `sales`, `profit`,
#        `profit_margin`, `loss_lines` (cantidad de líneas con pérdida),
#        `loss_line_rate` y `lost_profit`.

#     2. `discount_summary.csv`, con una fila por rango de descuento, en el
#        orden en que se definieron arriba: `discount_band`, `lines`, `sales`,
#        `profit`, `profit_margin`, `loss_line_rate` y `lost_profit`.

#     3. `priority_segments.csv`, con los cinco segmentos segmento–categoría
#        que más utilidad pierden: `Customer Segment`, `Product Category`,
#        `lines`, `sales`, `profit`, `profit_margin` y `lost_profit`. Considere
#        solamente segmentos con al menos 100 líneas y ordénelos por
#        `lost_profit` de mayor a menor.

#     La función también debe retornar las tres tablas, en el mismo orden.

#     Ejemplo del formato de `discount_summary.csv`:

#         discount_band,lines,sales,profit,profit_margin,loss_line_rate,...
#         0%,166,170539.05,29472.3789,0.1728,0.488,...
#         ...
#     """

#     raise NotImplementedError
import gzip
import zipfile
from pathlib import Path

import pandas as pd


def leer_csv_flexible(fuente):
    for codificacion in ("utf-8-sig", "latin-1"):
        try:
            if hasattr(fuente, "seek"):
                fuente.seek(0)
            return pd.read_csv(fuente, sep=None, engine="python", encoding=codificacion)
        except UnicodeDecodeError:
            continue
    raise ValueError("No se pudo decodificar el archivo CSV.")


def cargar_datos(data_dir):
    ruta_datos = next(
        f
        for f in sorted(data_dir.iterdir())
        if f.is_file() and f.name != ".gitkeep" and not f.name.startswith(".")
    )

    if ruta_datos.suffix == ".zip":
        with zipfile.ZipFile(ruta_datos, "r") as zf:
            nombre = next(
                n
                for n in sorted(zf.namelist())
                if "__MACOSX" not in Path(n).parts
                and not Path(n).name.startswith(".")
                and n.endswith((".csv", ".xlsx", ".xls"))
            )
            with zf.open(nombre) as archivo:
                if nombre.endswith((".xlsx", ".xls")):
                    return pd.read_excel(archivo)
                return leer_csv_flexible(archivo)

    if ruta_datos.suffix == ".gz":
        with gzip.open(ruta_datos, "rb") as archivo:
            return leer_csv_flexible(archivo)

    if ruta_datos.suffix in (".xlsx", ".xls"):
        return pd.read_excel(ruta_datos)

    return leer_csv_flexible(ruta_datos)


def limpiar_numero(serie):
    def convertir(valor):
        if pd.isna(valor):
            return float("nan")
        if isinstance(valor, (int, float)):
            return float(valor)
        texto = str(valor).strip().replace("$", "").replace(" ", "")
        if not texto:
            return float("nan")
        if "," in texto and "." in texto:
            if texto.rfind(",") > texto.rfind("."):
                texto = texto.replace(".", "").replace(",", ".")
            else:
                texto = texto.replace(",", "")
        elif "," in texto:
            texto = texto.replace(",", ".")
        return float(texto)

    return serie.map(convertir)


def pregunta_01():
    actividad_dir = Path(__file__).resolve().parents[1]
    data_dir = actividad_dir / "data"
    submission_dir = actividad_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    df = cargar_datos(data_dir)
    df.columns = [col.strip() for col in df.columns]

    for col in ("Sales", "Profit", "Discount"):
        df[col] = limpiar_numero(df[col])

    df["is_loss"] = df["Profit"] < 0
    df["loss_amount"] = df["Profit"].where(df["is_loss"], 0.0).abs()

    # 1. Resumen general de rentabilidad (profitability_summary.csv)
    lines = int(len(df))
    orders = int(df["Order ID"].nunique())
    sales = float(df["Sales"].sum())
    profit = float(df["Profit"].sum())
    loss_lines = int(df["is_loss"].sum())
    lost_profit = float(df["loss_amount"].sum())

    summary = pd.DataFrame(
        [
            {
                "lines": lines,
                "orders": orders,
                "sales": sales,
                "profit": profit,
                "profit_margin": profit / sales,
                "loss_lines": loss_lines,
                "loss_line_rate": loss_lines / lines,
                "lost_profit": lost_profit,
            }
        ]
    )
    summary.to_csv(submission_dir / "profitability_summary.csv", index=False)

    # 2. Rentabilidad agrupada por banda de descuento (discount_summary.csv)
    df["discount_band"] = pd.cut(
        df["Discount"].round(6),
        bins=[-1, 0, 0.05, 0.10, float("inf")],
        labels=["0%", "1%-5%", "6%-10%", "más de 10%"],
    )

    discounts = (
        df.groupby("discount_band", observed=False)
        .agg(
            lines=("Profit", "size"),
            sales=("Sales", "sum"),
            profit=("Profit", "sum"),
            loss_lines=("is_loss", "sum"),
            lost_profit=("loss_amount", "sum"),
        )
        .reset_index()
    )
    discounts["profit_margin"] = discounts["profit"] / discounts["sales"]
    discounts["loss_line_rate"] = discounts["loss_lines"] / discounts["lines"]
    discounts = discounts[
        [
            "discount_band",
            "lines",
            "sales",
            "profit",
            "profit_margin",
            "loss_line_rate",
            "lost_profit",
        ]
    ]
    discounts.to_csv(submission_dir / "discount_summary.csv", index=False)

    # 3. Top 5 de segmentos y categorías con mayor pérdida acumulada (mínimo 100 líneas)
    segments = df.groupby(["Customer Segment", "Product Category"], as_index=False).agg(
        lines=("Profit", "size"),
        sales=("Sales", "sum"),
        profit=("Profit", "sum"),
        lost_profit=("loss_amount", "sum"),
    )
    segments = (
        segments[segments["lines"] >= 100]
        .sort_values("lost_profit", ascending=False)
        .head(5)
    )
    segments["profit_margin"] = segments["profit"] / segments["sales"]
    segments = segments[
        [
            "Customer Segment",
            "Product Category",
            "lines",
            "sales",
            "profit",
            "profit_margin",
            "lost_profit",
        ]
    ]
    segments.to_csv(submission_dir / "priority_segments.csv", index=False)


if __name__ == "__main__":
    pregunta_01()