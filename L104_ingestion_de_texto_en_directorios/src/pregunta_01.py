# def pregunta_01():
#     """
#     Las frases de este laboratorio no están en una tabla, sino en miles de
#     archivos de texto organizados en carpetas. Dentro de `data/` hay dos
#     carpetas, `train/` y `test/`, y cada una contiene las carpetas
#     `negative/`, `neutral/` y `positive/`. Cada archivo `.txt` contiene una
#     frase, y la carpeta donde se encuentra indica su sentimiento.

#     Su tarea es construir un dataset para cada división y guardarlo en:

#     - `submission/train_dataset.csv`
#     - `submission/test_dataset.csv`

#     Cada archivo debe tener dos columnas: `phrase`, con el texto de la frase,
#     y `target`, con el nombre de la carpeta de sentimiento (`negative`,
#     `neutral` o `positive`). Recorra las carpetas y los archivos en orden
#     alfabético, de modo que el resultado sea siempre el mismo. No guarde el
#     índice de Pandas en el CSV.

#     Ejemplo del formato de cada archivo:

#         phrase,target
#         "The real estate company posted a net loss ...",negative
#         ...
#         "Cardona slowed her vehicle , turned around ...",neutral
#         ...
#     """

#     raise NotImplementedError
import tarfile
import zipfile
from pathlib import Path

import pandas as pd


def pregunta_01():
    actividad_dir = Path(__file__).resolve().parents[1]
    data_dir = actividad_dir / "data"
    submission_dir = actividad_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    archivos_zip = list(data_dir.glob("*.zip"))
    archivos_tar = list(data_dir.glob("*.tar.gz")) + list(data_dir.glob("*.tgz"))

    for split in ("train", "test"):
        filas = []

        if archivos_zip:
            with zipfile.ZipFile(archivos_zip[0], "r") as zf:
                for target in ("negative", "neutral", "positive"):
                    nombres = [
                        n
                        for n in zf.namelist()
                        if len(Path(n).parts) >= 3
                        and "__MACOSX" not in Path(n).parts
                        and Path(n).parts[-3] == split
                        and Path(n).parts[-2] == target
                        and Path(n).parts[-1].endswith(".txt")
                        and not Path(n).parts[-1].startswith(".")
                    ]
                    for nombre in sorted(nombres, key=lambda n: Path(n).name):
                        texto = zf.read(nombre).decode("utf-8").strip()
                        filas.append({"phrase": texto, "target": target})

        elif archivos_tar:
            with tarfile.open(archivos_tar[0], "r:*") as tf:
                miembros = [m for m in tf.getmembers() if m.isfile()]
                for target in ("negative", "neutral", "positive"):
                    seleccion = [
                        m
                        for m in miembros
                        if len(Path(m.name).parts) >= 3
                        and "__MACOSX" not in Path(m.name).parts
                        and Path(m.name).parts[-3] == split
                        and Path(m.name).parts[-2] == target
                        and Path(m.name).parts[-1].endswith(".txt")
                        and not Path(m.name).parts[-1].startswith(".")
                    ]
                    for miembro in sorted(seleccion, key=lambda m: Path(m.name).name):
                        texto = tf.extractfile(miembro).read().decode("utf-8").strip()
                        filas.append({"phrase": texto, "target": target})

        else:
            for target in ("negative", "neutral", "positive"):
                carpeta = next(
                    p
                    for p in data_dir.rglob(target)
                    if p.is_dir() and p.parent.name == split
                )
                for ruta in sorted(carpeta.glob("*.txt")):
                    if ruta.name.startswith("."):
                        continue
                    texto = ruta.read_text(encoding="utf-8").strip()
                    filas.append({"phrase": texto, "target": target})

        df = pd.DataFrame(filas, columns=["phrase", "target"])
        df.to_csv(submission_dir / f"{split}_dataset.csv", index=False)