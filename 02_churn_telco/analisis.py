"""Proyecto 2 · Predicción de bajas en una operadora
Dataset: Telco Customer Churn (IBM) · https://www.kaggle.com/datasets/blastchar/telco-customer-churn

Qué hace este script:
1. Carga y limpia los 7.043 clientes (cargos totales vacíos en clientes recién llegados).
2. Construye el modelo estrella en SQLite y lanza las consultas de análisis.
3. Compara regresión logística y random forest con validación cruzada estratificada.
4. Calcula una probabilidad de baja para cada cliente (fuera de muestra) y mide
   qué parte de las bajas se captura contactando solo al decil de más riesgo.
5. Genera los gráficos de img/.

Ejecución:  python 02_churn_telco/analisis.py
"""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.metrics import roc_auc_score, recall_score, precision_score

sys.path.append(str(Path(__file__).resolve().parents[1]))
from comun import DATOS, AZUL, CORAL, GRIS, estilo, crear_modelo, cargar, consultas, guardar_resultados

AQUI = Path(__file__).resolve().parent
IMG, SALIDA = AQUI / "img", AQUI / "salida"
IMG.mkdir(exist_ok=True)
estilo()

# ---------------------------------------------------------------- 1. Datos y limpieza
df = pd.read_csv(DATOS / "WA_Fn-UseC_-Telco-Customer-Churn.csv")
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"].str.strip(), errors="coerce")
vacios = df["TotalCharges"].isna().sum()
df["TotalCharges"] = df["TotalCharges"].fillna(0)   # son clientes con 0 meses: aún no han pagado nada
print(f"Clientes: {len(df):,} · cargos totales vacíos corregidos: {vacios}")

TRAD = {"Month-to-month": "Mes a mes", "One year": "Un año", "Two year": "Dos años",
        "Fiber optic": "Fibra óptica", "No internet service": "Sin internet", "No phone service": "Sin teléfono",
        "Electronic check": "Cheque electrónico", "Mailed check": "Cheque por correo",
        "Bank transfer (automatic)": "Transferencia (automática)", "Credit card (automatic)": "Tarjeta (automática)",
        "Yes": "Sí", "No": "No", "Male": "Hombre", "Female": "Mujer", "DSL": "DSL"}
t = lambda s: s.map(lambda v: TRAD.get(v, v))
df["baja"] = (df["Churn"] == "Yes").astype(int)
df["mayor_65"] = df["SeniorCitizen"].map({1: "Sí", 0: "No"})

# ---------------------------------------------------------------- 2. Dimensiones
def dimension(cols, nombres, clave):
    d = df[cols].drop_duplicates().reset_index(drop=True)
    d.insert(0, clave, range(1, len(d) + 1))
    out = d.copy()
    for c in cols:
        out[c] = t(out[c].astype(str))
    out = out.rename(columns=dict(zip(cols, nombres)))
    return d, out

c_cols = ["Contract", "PaperlessBilling", "PaymentMethod"]
s_cols = ["PhoneService", "MultipleLines", "InternetService", "OnlineSecurity", "OnlineBackup",
          "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies"]
p_cols = ["gender", "mayor_65", "Partner", "Dependents"]
c_map, dim_contrato = dimension(c_cols, ["tipo_contrato", "factura_electronica", "metodo_pago"], "contrato_id")
s_map, dim_servicios = dimension(s_cols, ["telefono", "lineas_multiples", "internet", "seguridad_online",
                                          "copia_seguridad", "proteccion_equipo", "soporte_tecnico", "tv", "peliculas"], "servicios_id")
p_map, dim_perfil = dimension(p_cols, ["genero", "mayor_65", "pareja", "dependientes"], "perfil_id")
TRAMOS = [(0, 12, "0–12"), (13, 24, "13–24"), (25, 36, "25–36"), (37, 48, "37–48"), (49, 60, "49–60"), (61, 72, "61–72")]
dim_antiguedad = pd.DataFrame([(i + 1, n, a, b) for i, (a, b, n) in enumerate(TRAMOS)],
                              columns=["antiguedad_id", "tramo", "meses_min", "meses_max"])
df = df.merge(c_map, on=c_cols).merge(s_map, on=s_cols).merge(p_map, on=p_cols)
df["antiguedad_id"] = pd.cut(df["tenure"], [-1, 12, 24, 36, 48, 60, 72], labels=range(1, 7)).astype(int)

# ---------------------------------------------------------------- 3. Modelos
num = ["tenure", "MonthlyCharges", "TotalCharges"]
cat = c_cols + s_cols + ["gender", "SeniorCitizen", "Partner", "Dependents"]
X, y = df[num + cat], df["baja"]
prep = ColumnTransformer([("num", StandardScaler(), num),
                          ("cat", OneHotEncoder(handle_unknown="ignore", drop="if_binary"), cat)])
modelos = {
    "Regresión logística": make_pipeline(prep, LogisticRegression(max_iter=3000, class_weight="balanced")),
    "Random forest": make_pipeline(prep, RandomForestClassifier(n_estimators=400, min_samples_leaf=10,
                                                                class_weight="balanced", random_state=42, n_jobs=-1)),
}
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
filas, probs = [], {}
for nombre, m in modelos.items():
    p = cross_val_predict(m, X, y, cv=cv, method="predict_proba")[:, 1]
    probs[nombre] = p
    filas.append([nombre, roc_auc_score(y, p), recall_score(y, p >= 0.5), precision_score(y, p >= 0.5)])
metricas = pd.DataFrame(filas, columns=["modelo", "roc_auc", "recall", "precision"]).round(3)
print(metricas.to_string(index=False))
mejor = metricas.sort_values("roc_auc", ascending=False).modelo.iloc[0]
df["prob_baja"] = probs[mejor]

# Variables con más peso (coeficientes de la logística, sobre todos los datos)
lr = modelos["Regresión logística"].fit(X, y)
nombres = lr[0].get_feature_names_out()
coef = pd.Series(lr[-1].coef_[0], index=nombres).sort_values()
pesos = pd.concat([coef.head(6), coef.tail(6)]).rename("coeficiente").reset_index().rename(columns={"index": "variable"})

# ---------------------------------------------------------------- 4. Modelo estrella y consultas
con = crear_modelo(SALIDA / "churn.db", AQUI / "sql" / "modelo_estrella.sql")
cargar(con, "dim_contrato", dim_contrato)
cargar(con, "dim_servicios", dim_servicios)
cargar(con, "dim_perfil", dim_perfil)
cargar(con, "dim_antiguedad", dim_antiguedad)
fact = df.rename(columns={"customerID": "cliente_id", "tenure": "antiguedad_meses", "MonthlyCharges": "cargo_mensual",
                          "TotalCharges": "cargo_total"})
cargar(con, "fact_cliente", fact[["cliente_id", "contrato_id", "servicios_id", "perfil_id", "antiguedad_id",
                                  "antiguedad_meses", "cargo_mensual", "cargo_total", "baja", "prob_baja"]])
res = consultas(con, AQUI / "sql" / "consultas.sql")
res["metricas_modelo"] = metricas
res["pesos_logistica"] = pesos.round(3)
guardar_resultados(res, SALIDA)
for k in ("resumen", "baja_por_contrato", "baja_por_antiguedad", "baja_por_metodo_pago", "segmento_mayor_riesgo", "captura_por_decil"):
    print(f"\n{k}\n{res[k].to_string(index=False)}")
dec = res["captura_por_decil"]
top1, top2 = dec.bajas.iloc[0] / dec.bajas.sum(), dec.bajas.iloc[:2].sum() / dec.bajas.sum()
print(f"\nModelo usado para el ranking: {mejor} · el 10 % con más riesgo concentra el {top1:.1%} de las bajas; el 20 %, el {top2:.1%}")

# ---------------------------------------------------------------- 5. Gráficos
a = res["baja_por_antiguedad"]
media = res["resumen"].tasa_baja_pct[0]
fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(a.tramo, a.tasa_baja_pct, color=[CORAL] + [AZUL] * 5)
ax.axhline(media, color=GRIS, ls="--", lw=1)
for x, v in zip(a.tramo, a.tasa_baja_pct):
    ax.text(x, v + 1, f"{v:.1f} %".replace(".", ","), ha="center", fontsize=10)
ax.set_title("Tasa de baja por antigüedad (meses) · la línea marca la media")
fig.savefig(IMG / "baja_por_antiguedad.png"); plt.close(fig)

c = res["baja_por_contrato"]
fig, ax = plt.subplots(figsize=(7, 3))
ax.barh(c.tipo_contrato[::-1], c.tasa_baja_pct[::-1], color=[AZUL, AZUL, CORAL])
ax.axvline(media, color=GRIS, ls="--", lw=1); ax.grid(axis="x"); ax.grid(axis="y", visible=False)
ax.set_title("Tasa de baja por tipo de contrato (%)")
fig.savefig(IMG / "baja_por_contrato.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(7.5, 4))
acum = dec.bajas.cumsum() / dec.bajas.sum() * 100
ax.plot(range(0, 110, 10), [0] + list(acum), color=AZUL, lw=2.5, marker="o", label=f"Ranking del modelo ({mejor.lower()})")
ax.plot([0, 100], [0, 100], color=GRIS, ls="--", lw=1, label="Contacto al azar")
ax.set_xlabel("% de clientes contactados (de más a menos riesgo)"); ax.set_ylabel("% de bajas capturadas")
ax.set_title("Cuántas bajas capturamos según a cuántos clientes llamamos"); ax.legend(frameon=False); ax.grid(axis="x")
fig.savefig(IMG / "curva_captura.png"); plt.close(fig)
print("\nListo: resultados en salida/ y gráficos en img/")
