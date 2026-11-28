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

# Para el proyecto de vuelos (5,8 M de filas) se exporta un hecho agregado por
# mes × aerolínea × aeropuerto de origen × franja horaria: mismo resultado, mucho más ligero.
VUELOS = {
    "dim_aerolinea": "SELECT * FROM dim_aerolinea",
    "dim_aeropuerto": "SELECT * FROM dim_aeropuerto",
    "dim_franja": "SELECT * FROM dim_franja",
    "dim_mes": "SELECT DISTINCT mes, nombre_mes, trimestre FROM dim_fecha ORDER BY mes",
    "fact_vuelos_mes": """
        SELECT d.mes, f.aerolinea_id, f.origen_id, f.franja_id,
               COUNT(*)                                                   AS vuelos,
               SUM(f.cancelado)                                           AS cancelados,
               SUM(1 - f.cancelado)                                       AS operados,
               SUM(COALESCE(f.salida_retrasada, 0))                       AS salidas_retrasadas,
               SUM(CASE WHEN f.retraso_salida > 0 THEN f.retraso_salida ELSE 0 END) AS min_retraso_salida,
               SUM(COALESCE(f.taxi_out, 0))                               AS taxi_out_total,
               COUNT(f.taxi_out)                                          AS taxi_out_n,
               SUM(COALESCE(f.min_avion_tardio, 0))                       AS min_avion_tardio,
               SUM(COALESCE(f.min_aerolinea, 0))                          AS min_aerolinea,
               SUM(COALESCE(f.min_sistema_trafico, 0))                    AS min_sistema_trafico,
               SUM(COALESCE(f.min_meteorologia, 0))                       AS min_meteorologia,
               SUM(COALESCE(f.min_seguridad, 0))                          AS min_seguridad,
               SUM(CASE WHEN f.motivo_id = 'A' THEN 1 ELSE 0 END)         AS canc_aerolinea,
               SUM(CASE WHEN f.motivo_id = 'B' THEN 1 ELSE 0 END)         AS canc_meteorologia,
               SUM(CASE WHEN f.motivo_id = 'C' THEN 1 ELSE 0 END)         AS canc_trafico,
               SUM(CASE WHEN f.motivo_id = 'D' THEN 1 ELSE 0 END)         AS canc_seguridad,
               SUM(CASE WHEN f.cancelado = 0 AND f.retraso_vuelo_anterior >= 15 THEN 1 ELSE 0 END) AS operados_anterior_tarde,
               SUM(CASE WHEN f.retraso_vuelo_anterior >= 15 THEN COALESCE(f.salida_retrasada, 0) ELSE 0 END) AS retrasados_anterior_tarde,
               SUM(CASE WHEN f.cancelado = 0 AND f.retraso_vuelo_anterior < 15 THEN 1 ELSE 0 END) AS operados_anterior_a_tiempo,
               SUM(CASE WHEN f.retraso_vuelo_anterior < 15 THEN COALESCE(f.salida_retrasada, 0) ELSE 0 END) AS retrasados_anterior_a_tiempo
        FROM fact_vuelo f JOIN dim_fecha d ON d.fecha_id = f.fecha_id
        GROUP BY d.mes, f.aerolinea_id, f.origen_id, f.franja_id""",
}

PROYECTOS = {
    "01_fraude_powerbi": (RAIZ / "01_fraude_tarjetas" / "salida" / "fraude.db", None),
    "02_churn_tableau": (RAIZ / "02_churn_telco" / "salida" / "churn.db", {
        "fact_cliente": "SELECT f.*, NTILE(10) OVER (ORDER BY f.prob_baja DESC) AS decil_riesgo FROM fact_cliente f"}),
    "03_olist_powerbi": (RAIZ / "03_olist_ecommerce" / "salida" / "olist.db", {
        "fact_ventas": "SELECT f.*, CASE WHEN f.entrega_tarde = 1 THEN 'Con retraso' ELSE 'A tiempo' END AS entrega FROM fact_ventas f"}),
    "04_puntualidad_tableau": (RAIZ / "04_puntualidad_vuelos" / "salida" / "vuelos.db", VUELOS),
}

for nombre, (db, especial) in PROYECTOS.items():
    if not db.exists():
        raise SystemExit(f"Falta {db}: ejecuta primero el analisis.py de ese proyecto")
    con = sqlite3.connect(db)
    carpeta = DESTINO / nombre
    carpeta.mkdir(parents=True, exist_ok=True)
    if especial is VUELOS:
        consultas = especial
    else:
        tablas = [t for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")]
        consultas = {t: (especial or {}).get(t, f"SELECT * FROM {t}") for t in tablas}
    for tabla, sql in consultas.items():
        df = pd.read_sql_query(sql, con)
        df.to_csv(carpeta / f"{tabla}.csv", index=False, encoding="utf-8")
        print(f"{nombre}/{tabla}.csv · {len(df):,} filas")
print(f"\nCSV listos en {DESTINO}")
