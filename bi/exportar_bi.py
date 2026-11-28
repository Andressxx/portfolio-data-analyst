"""Exporta el modelo estrella de cada proyecto a CSV para Power BI y Tableau.

Requisito: haber ejecutado antes los cuatro scripts analisis.py (crean salida/*.db).
Resultado: bi/datos/<proyecto>/<tabla>.csv  (UTF-8, separador coma, decimales con punto)

Ejecución:  python bi/exportar_bi.py
"""
from pathlib import Path
import sqlite3

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "bi" / "datos"

# Columnas de ayuda que facilitan los visuales (se calculan en SQL sobre el modelo)
EXTRA = {
    "02_churn_tableau": {
        "fact_cliente": """
            SELECT f.*, NTILE(10) OVER (ORDER BY f.prob_baja DESC) AS decil_riesgo
            FROM fact_cliente f""",
    },
    "03_olist_powerbi": {
        "fact_ventas": """
            SELECT f.*, CASE WHEN f.entrega_tarde = 1 THEN 'Con retraso' ELSE 'A tiempo' END AS entrega
            FROM fact_ventas f""",
    },
}

PROYECTOS = {
    "01_fraude_powerbi": RAIZ / "01_fraude_tarjetas" / "salida" / "fraude.db",
    "02_churn_tableau": RAIZ / "02_churn_telco" / "salida" / "churn.db",
    "03_olist_powerbi": RAIZ / "03_olist_ecommerce" / "salida" / "olist.db",
    "04_aviacion_tableau": RAIZ / "04_aviacion_ntsb" / "salida" / "aviacion.db",
}

for nombre, db in PROYECTOS.items():
    if not db.exists():
        raise SystemExit(f"Falta {db}: ejecuta primero el analisis.py de ese proyecto")
    con = sqlite3.connect(db)
    carpeta = DESTINO / nombre
    carpeta.mkdir(parents=True, exist_ok=True)
    tablas = [t for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")]
    for tabla in tablas:
        sql = EXTRA.get(nombre, {}).get(tabla, f"SELECT * FROM {tabla}")
        df = pd.read_sql_query(sql, con)
        df.to_csv(carpeta / f"{tabla}.csv", index=False, encoding="utf-8")
        print(f"{nombre}/{tabla}.csv · {len(df):,} filas")
print(f"\nCSV listos en {DESTINO}")
