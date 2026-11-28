"""Proyecto 1 · Detección de fraude con tarjeta
Dataset: Credit Card Fraud Detection (ULB) · https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud

Qué hace este script:
1. Carga las 284.807 transacciones y crea variables de hora y tramo de importe.
2. Construye el modelo estrella en SQLite (sql/modelo_estrella.sql).
3. Lanza las consultas de análisis (sql/consultas.sql) y guarda los resultados.
4. Entrena un modelo de gradient boosting con separación temporal
   (entrena con el pasado y evalúa con el futuro, como en producción).
5. Elige el umbral en validación y mide el resultado en test.
6. Genera los gráficos de la carpeta img/.

Ejecución:  python 01_fraude_tarjetas/analisis.py
"""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import average_precision_score, precision_recall_curve, roc_auc_score

sys.path.append(str(Path(__file__).resolve().parents[1]))
from comun import DATOS, AZUL, CORAL, GRIS, estilo, crear_modelo, cargar, consultas, guardar_resultados

AQUI = Path(__file__).resolve().parent
IMG, SALIDA = AQUI / "img", AQUI / "salida"
IMG.mkdir(exist_ok=True)
estilo()

# ---------------------------------------------------------------- 1. Datos
df = pd.read_csv(DATOS / "creditcard.csv")
assert df.isna().sum().sum() == 0, "Hay valores nulos inesperados"
print(f"Transacciones: {len(df):,} · fraudes: {df.Class.sum()} ({df.Class.mean():.3%})")

df["hora_id"] = (df["Time"] // 3600).astype(int)          # 0..47
df["hora_del_dia"] = df["hora_id"] % 24
TRAMOS = [(-0.01, 1, "≤ 1"), (1, 10, "1–10"), (10, 50, "10–50"), (50, 100, "50–100"),
          (100, 250, "100–250"), (250, 500, "250–500"), (500, np.inf, "> 500")]
df["tramo_id"] = pd.cut(df["Amount"], [t[0] for t in TRAMOS] + [np.inf],
                        labels=range(1, len(TRAMOS) + 1)).astype(int)

# ---------------------------------------------------------------- 4. Modelo
# Separación temporal: 60 % entrenamiento, 15 % validación, 25 % test (por orden de tiempo).
df = df.sort_values("Time").reset_index(drop=True)
n = len(df)
df["conjunto_id"] = np.select([df.index < n * 0.60, df.index < n * 0.75], [1, 2], 3)
X = df[[f"V{i}" for i in range(1, 29)]].assign(log_importe=np.log1p(df["Amount"]),
                                               hora_del_dia=df["hora_del_dia"])
y = df["Class"]
tr, va, te = (df.conjunto_id == 1), (df.conjunto_id == 2), (df.conjunto_id == 3)

# Línea base: regresión logística (simple y explicable)
base = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, class_weight="balanced"))
base.fit(X[tr], y[tr])
p_base = base.predict_proba(X[te])[:, 1]

# Modelo principal: gradient boosting (misma familia que XGBoost, incluido en scikit-learn)
gb = HistGradientBoostingClassifier(learning_rate=0.05, max_iter=400, max_leaf_nodes=31,
                                    l2_regularization=1.0, random_state=42)
gb.fit(X[tr], y[tr])
p_va = gb.predict_proba(X[va])[:, 1]
p_te = gb.predict_proba(X[te])[:, 1]

# Umbral elegido en VALIDACIÓN: el que maximiza F1 (equilibrio entre detectar y molestar)
pr, rc, th = precision_recall_curve(y[va], p_va)
f1 = 2 * pr * rc / np.clip(pr + rc, 1e-9, None)
umbral = float(th[np.argmax(f1[:-1])])

pred = (p_te >= umbral).astype(int)
yt = y[te].to_numpy()
vp, fp = int(((pred == 1) & (yt == 1)).sum()), int(((pred == 1) & (yt == 0)).sum())
fn, vn = int(((pred == 0) & (yt == 1)).sum()), int(((pred == 0) & (yt == 0)).sum())
metricas = pd.DataFrame([
    ["Regresión logística (línea base)", average_precision_score(yt, p_base), roc_auc_score(yt, p_base), None, None],
    ["Gradient boosting", average_precision_score(yt, p_te), roc_auc_score(yt, p_te), vp / (vp + fn), vp / (vp + fp)],
], columns=["modelo", "pr_auc", "roc_auc", "recall", "precision"]).round(3)
print(metricas.to_string(index=False))
print(f"Umbral: {umbral:.3f} · VP {vp} · FP {fp} · FN {fn} · VN {vn}")

df["score_modelo"] = np.nan
df.loc[te, "score_modelo"] = p_te
df["resultado_id"] = np.nan
df.loc[te, "resultado_id"] = np.select([(pred == 1) & (yt == 1), (pred == 1) & (yt == 0), (pred == 0) & (yt == 1)], [1, 2, 3], 4)

# Curva de umbrales en test, para el parámetro "qué pasa si" del dashboard
filas = []
for u in np.round(np.arange(0.05, 0.96, 0.05), 2):
    pu = p_te >= u
    d, f = int((pu & (yt == 1)).sum()), int((pu & (yt == 0)).sum())
    filas.append([u, d / max(d + f, 1), d / yt.sum(), d, f, 1000 * f / (yt == 0).sum()])
curva = pd.DataFrame(filas, columns=["umbral", "precision_modelo", "recall_modelo", "fraudes_detectados",
                                     "falsos_positivos", "falsos_positivos_x1000"])

# ---------------------------------------------------------------- 2. Modelo estrella
con = crear_modelo(SALIDA / "fraude.db", AQUI / "sql" / "modelo_estrella.sql")
cargar(con, "dim_hora", pd.DataFrame({"hora_id": range(48), "dia_registro": [1] * 24 + [2] * 24,
                                      "hora_del_dia": list(range(24)) * 2}))
cargar(con, "dim_tramo_importe", pd.DataFrame({"tramo_id": range(1, len(TRAMOS) + 1),
                                               "tramo": [t[2] for t in TRAMOS],
                                               "importe_min": [max(t[0], 0) for t in TRAMOS],
                                               "importe_max": [None if np.isinf(t[1]) else t[1] for t in TRAMOS]}))
cargar(con, "dim_conjunto", pd.DataFrame({"conjunto_id": [1, 2, 3], "conjunto": ["entrenamiento", "validación", "test"]}))
cargar(con, "dim_resultado", pd.DataFrame({"resultado_id": [1, 2, 3, 4], "codigo": ["VP", "FP", "FN", "VN"],
                                           "descripcion": ["Fraude detectado", "Cliente legítimo bloqueado",
                                                           "Fraude no detectado", "Legítima aprobada"]}))
fact = df.reset_index().rename(columns={"index": "transaccion_id", "Amount": "importe", "Class": "es_fraude"})
cargar(con, "fact_transaccion", fact[["transaccion_id", "hora_id", "tramo_id", "conjunto_id", "resultado_id",
                                      "importe", "es_fraude", "score_modelo"]])
cargar(con, "curva_umbral", curva)

# ---------------------------------------------------------------- 3. Consultas
res = consultas(con, AQUI / "sql" / "consultas.sql")
res["metricas_modelo"] = metricas
res["curva_umbral"] = curva.round(4)
guardar_resultados(res, SALIDA)
for k in ("resumen", "fraude_por_tramo", "fraude_por_hora_valle", "matriz_confusion_test"):
    print(f"\n{k}\n{res[k].to_string(index=False)}")

# ---------------------------------------------------------------- 6. Gráficos
h = res["fraude_por_hora"]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 5.6), sharex=True)
a1.bar(h.hora_id, h.transacciones, color=AZUL, width=0.85)
a1.set_title("Transacciones por hora (48 h desde el inicio del registro)")
top = h.nlargest(3, "tasa_fraude_pct").hora_id
a2.bar(h.hora_id, h.tasa_fraude_pct, color=[CORAL if i in set(top) else "#ffb3a9" for i in h.hora_id], width=0.85)
a2.axhline(res["resumen"].tasa_fraude_pct[0], color=GRIS, ls="--", lw=1)
a2.set_title("Tasa de fraude por hora (%) · la línea marca la media")
a2.set_xlabel("Horas desde la primera transacción")
fig.savefig(IMG / "fraude_por_hora.png"); plt.close(fig)

t = res["fraude_por_tramo"]
fig, ax = plt.subplots(figsize=(8, 3.8))
ax.barh(t.tramo[::-1], t.tasa_fraude_pct[::-1], color=[CORAL if i == 1 else AZUL for i in t.tramo_id[::-1]])
ax.axvline(res["resumen"].tasa_fraude_pct[0], color=GRIS, ls="--", lw=1)
ax.set_title("Tasa de fraude por tramo de importe (%)"); ax.grid(axis="x"); ax.grid(axis="y", visible=False)
fig.savefig(IMG / "fraude_por_tramo.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(6.5, 4.6))
for p, nombre, color in [(p_base, "Regresión logística", GRIS), (p_te, "Gradient boosting", AZUL)]:
    a, b, _ = precision_recall_curve(yt, p)
    ax.plot(b, a, color=color, lw=2, label=f"{nombre} (PR-AUC {average_precision_score(yt, p):.2f})")
ax.scatter([vp / (vp + fn)], [vp / (vp + fp)], color=CORAL, zorder=3, s=50, label=f"Umbral elegido ({umbral:.2f})")
ax.set_xlabel("Recall (fraude detectado)"); ax.set_ylabel("Precisión (alertas que son fraude)")
ax.set_title("Curva precisión-recall en test"); ax.legend(frameon=False, loc="lower left"); ax.grid(axis="x")
fig.savefig(IMG / "curva_precision_recall.png"); plt.close(fig)
print("\nListo: resultados en salida/ y gráficos en img/")
