"""Proyecto 4 · Puntualidad de vuelos: dónde se pierde y qué se puede controlar
Dataset: 2015 Flight Delays and Cancellations (US DOT) · https://www.kaggle.com/datasets/usdot/flight-delays

Qué hace este script:
1. Carga los 5,8 millones de vuelos de 2015 y limpia horas, aeropuertos y causas.
2. Calcula, para cada vuelo, el retraso con el que llegó el vuelo anterior del mismo avión ese día.
3. Construye el modelo estrella en SQLite y lanza las consultas de análisis.
4. Entrena dos modelos de alerta temprana de retraso (≥ 15 min en la salida):
   - con la información del plan de vuelos,
   - con el plan más el retraso del vuelo anterior del avión (dato en tiempo real).
   Entrena con enero-agosto, elige en septiembre y evalúa en noviembre-diciembre.
5. Genera los gráficos de img/.

Ejecución:  python 04_puntualidad_vuelos/analisis.py   (unos minutos: son 5,8 M de filas)
"""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score, average_precision_score

sys.path.append(str(Path(__file__).resolve().parents[1]))
from comun import DATOS, AZUL, CORAL, GRIS, estilo, crear_modelo, cargar, consultas, guardar_resultados

AQUI = Path(__file__).resolve().parent
IMG, SALIDA = AQUI / "img", AQUI / "salida"
IMG.mkdir(exist_ok=True)
estilo()
D = DATOS / "vuelos"

# ---------------------------------------------------------------- 1. Datos
cols = ["MONTH", "DAY", "DAY_OF_WEEK", "AIRLINE", "TAIL_NUMBER", "ORIGIN_AIRPORT", "DESTINATION_AIRPORT",
        "SCHEDULED_DEPARTURE", "DEPARTURE_DELAY", "TAXI_OUT", "DISTANCE", "ARRIVAL_DELAY", "DIVERTED", "CANCELLED",
        "CANCELLATION_REASON", "AIR_SYSTEM_DELAY", "SECURITY_DELAY", "AIRLINE_DELAY", "LATE_AIRCRAFT_DELAY", "WEATHER_DELAY"]
v = pd.read_csv(D / "flights.csv", usecols=cols, low_memory=False,
                dtype={"ORIGIN_AIRPORT": str, "DESTINATION_AIRPORT": str, "SCHEDULED_DEPARTURE": str, "TAIL_NUMBER": str})
aerolineas = pd.read_csv(D / "airlines.csv")
aeropuertos = pd.read_csv(D / "airports.csv")
print(f"Vuelos: {len(v):,}")

# En octubre de 2015 los aeropuertos vienen con un código numérico interno, no con el IATA.
# No se pueden unir con la tabla de aeropuertos: se agrupan en el miembro 'OCT'.
for c in ["ORIGIN_AIRPORT", "DESTINATION_AIRPORT"]:
    numerico = v[c].str.isnumeric()
    print(f"{c}: {numerico.sum():,} registros con código numérico (meses: {sorted(v.loc[numerico, 'MONTH'].unique())})")
    v.loc[numerico, c] = "OCT"

for c in ["AIRLINE", "ORIGIN_AIRPORT", "DESTINATION_AIRPORT", "CANCELLATION_REASON"]:
    v[c] = v[c].astype("category")   # ahorra memoria con 5,8 M de filas
v["fecha"] = pd.to_datetime(dict(year=2015, month=v.MONTH, day=v.DAY))
v["hora"] = v.SCHEDULED_DEPARTURE.str.zfill(4).str[:2].astype(int) % 24
v["minuto_prog"] = v.hora * 60 + v.SCHEDULED_DEPARTURE.str.zfill(4).str[2:].astype(int)
v["cancelado"] = v.CANCELLED.astype(int)
v["salida_retrasada"] = np.where(v.cancelado == 1, np.nan, (v.DEPARTURE_DELAY >= 15).astype(float))

# Efecto cadena: retraso de llegada del vuelo anterior del mismo avión, el mismo día
v = v.sort_values(["TAIL_NUMBER", "fecha", "minuto_prog"]).reset_index(drop=True)
mismo = (v.TAIL_NUMBER == v.TAIL_NUMBER.shift()) & (v.fecha == v.fecha.shift()) & v.TAIL_NUMBER.notna()
v["retraso_vuelo_anterior"] = np.where(mismo, v.ARRIVAL_DELAY.shift(), np.nan)

# ---------------------------------------------------------------- 4. Modelos de alerta temprana
op = v.loc[v.cancelado == 0, ["MONTH", "DAY_OF_WEEK", "hora", "DISTANCE", "AIRLINE", "ORIGIN_AIRPORT",
                               "retraso_vuelo_anterior", "salida_retrasada"]].copy()
op["AIRLINE"] = op.AIRLINE.astype(str)
top_origen = op.ORIGIN_AIRPORT.value_counts().head(60).index
op["origen_cat"] = np.where(op.ORIGIN_AIRPORT.isin(top_origen), op.ORIGIN_AIRPORT.astype(str), "OTROS")
cats = {c: {k: i for i, k in enumerate(sorted(op[c].unique()))} for c in ["AIRLINE", "origen_cat"]}
X = pd.DataFrame({"mes": op.MONTH, "dia_semana": op.DAY_OF_WEEK, "hora": op.hora, "distancia": op.DISTANCE,
                  "aerolinea": op.AIRLINE.map(cats["AIRLINE"]), "origen": op.origen_cat.map(cats["origen_cat"])})
X_rt = X.assign(retraso_anterior=op.retraso_vuelo_anterior.fillna(-99),
                tiene_anterior=op.retraso_vuelo_anterior.notna().astype(int))
y = op.salida_retrasada.astype(int)
tr = (op.MONTH <= 8).to_numpy()
te = (op.MONTH >= 11).to_numpy()
rng = np.random.default_rng(42)
tr_idx = rng.choice(np.flatnonzero(tr), size=1_500_000, replace=False)   # muestra para entrenar rápido

filas, scores = [], {}
for nombre, M in [("Plan de vuelos", X), ("Plan + vuelo anterior del avión", X_rt)]:
    m = HistGradientBoostingClassifier(learning_rate=0.1, max_iter=300, max_leaf_nodes=63,
                                       categorical_features=[M.columns.get_loc("aerolinea"), M.columns.get_loc("origen")],
                                       random_state=42)
    m.fit(M.iloc[tr_idx], y.iloc[tr_idx])
    p = m.predict_proba(M[te])[:, 1]
    scores[nombre] = p
    yt = y[te].to_numpy()
    orden = np.argsort(-p)
    top10 = yt[orden[: len(yt) // 10]].sum() / yt.sum()
    filas.append([nombre, roc_auc_score(yt, p), average_precision_score(yt, p), top10])
metricas = pd.DataFrame(filas, columns=["modelo", "roc_auc", "pr_auc", "captura_top10"]).round(3)
print(metricas.to_string(index=False))
v["prob_retraso"] = np.nan
v.loc[op.index[te], "prob_retraso"] = scores["Plan + vuelo anterior del avión"]

# ---------------------------------------------------------------- 2-3. Modelo estrella y consultas
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
dias = pd.date_range("2015-01-01", "2015-12-31")
dim_fecha = pd.DataFrame({"fecha_id": dias.strftime("%Y%m%d").astype(int), "fecha": dias.strftime("%Y-%m-%d"),
                          "mes": dias.month, "nombre_mes": [MESES[m - 1] for m in dias.month],
                          "trimestre": dias.quarter, "dia_semana": [DIAS[d] for d in dias.dayofweek]})
dim_aerolinea = aerolineas.rename(columns={"IATA_CODE": "aerolinea_id", "AIRLINE": "aerolinea"})
dim_aeropuerto = aeropuertos.rename(columns={"IATA_CODE": "aeropuerto_id", "AIRPORT": "aeropuerto", "CITY": "ciudad", "STATE": "estado"})
dim_aeropuerto = pd.concat([dim_aeropuerto[["aeropuerto_id", "aeropuerto", "ciudad", "estado"]],
                            pd.DataFrame([["OCT", "Código no disponible (octubre)", "—", "—"]], columns=["aeropuerto_id", "aeropuerto", "ciudad", "estado"])])
faltan = set(v.ORIGIN_AIRPORT.astype(str)) | set(v.DESTINATION_AIRPORT.astype(str))
faltan -= set(dim_aeropuerto.aeropuerto_id)
if faltan:
    dim_aeropuerto = pd.concat([dim_aeropuerto, pd.DataFrame({"aeropuerto_id": sorted(faltan), "aeropuerto": "Sin datos",
                                                              "ciudad": "—", "estado": "—"})])
momento = lambda h: "Madrugada" if h < 6 else "Mañana" if h < 12 else "Tarde" if h < 18 else "Noche"
dim_franja = pd.DataFrame({"franja_id": range(24), "franja": [f"{h:02d}:00–{h:02d}:59" for h in range(24)],
                           "momento_dia": [momento(h) for h in range(24)]})
dim_cancelacion = pd.DataFrame({"motivo_id": ["-", "A", "B", "C", "D"],
                                "motivo": ["No cancelado", "Aerolínea", "Meteorología", "Sistema de tráfico aéreo", "Seguridad"]})

fact = pd.DataFrame({
    "vuelo_id": np.arange(1, len(v) + 1), "fecha_id": v.fecha.dt.strftime("%Y%m%d").astype(int),
    "aerolinea_id": v.AIRLINE.astype(str), "origen_id": v.ORIGIN_AIRPORT.astype(str), "destino_id": v.DESTINATION_AIRPORT.astype(str), "franja_id": v.hora,
    "motivo_id": np.where(v.CANCELLATION_REASON.isna(), "-", v.CANCELLATION_REASON.astype(object)), "cancelado": v.cancelado, "desviado": v.DIVERTED,
    "salida_retrasada": v.salida_retrasada, "retraso_salida": v.DEPARTURE_DELAY, "retraso_llegada": v.ARRIVAL_DELAY,
    "taxi_out": v.TAXI_OUT, "distancia": v.DISTANCE, "min_aerolinea": v.AIRLINE_DELAY, "min_meteorologia": v.WEATHER_DELAY,
    "min_sistema_trafico": v.AIR_SYSTEM_DELAY, "min_seguridad": v.SECURITY_DELAY, "min_avion_tardio": v.LATE_AIRCRAFT_DELAY,
    "retraso_vuelo_anterior": v.retraso_vuelo_anterior, "prob_retraso": v.prob_retraso})

con = crear_modelo(SALIDA / "vuelos.db", AQUI / "sql" / "modelo_estrella.sql")
for nombre, tabla in [("dim_fecha", dim_fecha), ("dim_aerolinea", dim_aerolinea), ("dim_aeropuerto", dim_aeropuerto),
                      ("dim_franja", dim_franja), ("dim_cancelacion", dim_cancelacion), ("fact_vuelo", fact)]:
    cargar(con, nombre, tabla)
res = consultas(con, AQUI / "sql" / "consultas.sql")
res["metricas_modelo"] = metricas
guardar_resultados(res, SALIDA)
for k in ["resumen", "otp_por_franja", "otp_por_mes", "otp_por_aerolinea", "aeropuertos_top10", "causas_retraso",
          "cancelaciones_por_motivo", "efecto_cadena", "captura_por_decil"]:
    print(f"\n{k}\n{res[k].to_string(index=False)}")

# ---------------------------------------------------------------- 5. Gráficos
h = res["otp_por_franja"]; h = h[h.vuelos >= 20000]   # sin las horas de madrugada con muy pocos vuelos
fig, ax = plt.subplots(figsize=(9, 3.8))
ax.bar(h.franja_id, h.pct_retrasados, color=[CORAL if v_ >= h.pct_retrasados.max() - 0.5 else AZUL for v_ in h.pct_retrasados])
ax.set_xticks(h.franja_id[::2]); ax.set_xticklabels([f"{x:02d}h" for x in h.franja_id[::2]])
ax.set_title("% de salidas con 15+ min de retraso por hora programada: el retraso se acumula durante el día")
fig.savefig(IMG / "retraso_por_hora.png"); plt.close(fig)

c = res["causas_retraso"]
fig, ax = plt.subplots(figsize=(8, 3.2))
ax.barh(c.causa[::-1], c.pct_minutos[::-1], color=[CORAL if i == 0 else AZUL for i in range(len(c))][::-1])
ax.set_title("Minutos de retraso por causa (%)"); ax.grid(axis="x"); ax.grid(axis="y", visible=False)
fig.savefig(IMG / "causas_retraso.png"); plt.close(fig)

e = res["efecto_cadena"]
fig, ax = plt.subplots(figsize=(8, 3.2))
ax.barh(e.vuelo_anterior.str[3:][::-1], e.pct_retrasados[::-1], color=[CORAL, AZUL, AZUL, AZUL])
ax.set_title("% de salidas retrasadas según cómo llegó el vuelo anterior del mismo avión")
ax.grid(axis="x"); ax.grid(axis="y", visible=False)
fig.savefig(IMG / "efecto_cadena.png"); plt.close(fig)

a = res["aeropuertos_top10"]
fig, ax = plt.subplots(figsize=(8, 4))
ax.scatter(a.taxi_out_medio, a.pct_retrasados, s=a.salidas / 1500, color=AZUL, alpha=.8)
for _, r in a.iterrows():
    ax.annotate(r.aeropuerto_id, (r.taxi_out_medio, r.pct_retrasados), xytext=(6, 4), textcoords="offset points", fontsize=9)
ax.set_xlabel("Taxi-out medio (min)"); ax.set_ylabel("% salidas retrasadas")
ax.set_title("Los 10 aeropuertos con más salidas: congestión en pista frente a puntualidad"); ax.grid(axis="x")
fig.savefig(IMG / "aeropuertos_top10.png"); plt.close(fig)
print("\nListo: resultados en salida/ y gráficos en img/")
