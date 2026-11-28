"""Utilidades compartidas por los cuatro proyectos.

- Rutas a los datos (carpeta data/ en la raíz del repositorio).
- Estilo común de los gráficos (mismos colores que el portfolio).
- Ejecución de los ficheros .sql: crea el modelo estrella en SQLite
  y lanza las consultas de análisis, que están separadas por
  comentarios del tipo  -- consulta: nombre
"""
from pathlib import Path
import re
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RAIZ = Path(__file__).resolve().parent
DATOS = RAIZ / "data"

AZUL = "#2d44ff"
CORAL = "#ff5b47"
GRIS = "#62646c"
TINTA = "#0b0c0f"


def estilo():
    """Estilo sobrio y legible para todos los gráficos."""
    plt.rcParams.update({
        "figure.dpi": 130,
        "savefig.bbox": "tight",
        "font.size": 10.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#c9c9c4",
        "axes.labelcolor": GRIS,
        "xtick.color": GRIS,
        "ytick.color": GRIS,
        "axes.titleweight": "bold",
        "axes.titlesize": 12,
        "axes.titlelocation": "left",
        "axes.grid": True,
        "axes.grid.axis": "y",
        "grid.color": "#ececea",
    })


def crear_modelo(db: Path, ddl: Path) -> sqlite3.Connection:
    """Borra la base de datos si existe y crea las tablas del modelo estrella."""
    db.parent.mkdir(parents=True, exist_ok=True)
    if db.exists():
        db.unlink()
    con = sqlite3.connect(db)
    con.executescript(ddl.read_text(encoding="utf-8"))
    return con


def cargar(con: sqlite3.Connection, tabla: str, df: pd.DataFrame) -> None:
    """Inserta un DataFrame en una tabla ya creada (respeta tipos y claves)."""
    df.to_sql(tabla, con, if_exists="append", index=False, chunksize=20_000)


def consultas(con: sqlite3.Connection, fichero: Path) -> dict[str, pd.DataFrame]:
    """Ejecuta cada consulta del fichero y devuelve {nombre: resultado}."""
    texto = fichero.read_text(encoding="utf-8")
    bloques = re.split(r"^--\s*consulta:\s*(\S+)\s*$", texto, flags=re.M)
    resultados = {}
    for nombre, sql in zip(bloques[1::2], bloques[2::2]):
        resultados[nombre] = pd.read_sql_query(sql.strip().rstrip(";"), con)
    return resultados


def guardar_resultados(res: dict[str, pd.DataFrame], carpeta: Path) -> None:
    carpeta.mkdir(parents=True, exist_ok=True)
    for nombre, df in res.items():
        df.to_csv(carpeta / f"{nombre}.csv", index=False)
