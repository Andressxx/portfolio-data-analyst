"""Proyecto 3 · Marketplace: dónde crecer de verdad
Dataset: Brazilian E-Commerce (Olist) · https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Qué hace este script:
1. Une las tablas de pedidos, artículos, clientes, productos, vendedores y reseñas.
2. Construye el modelo estrella en SQLite (grano: línea de artículo entregado).
3. Lanza las consultas de análisis: evolución, categorías, estados, retrasos y recompra.
4. Segmentación RFM de clientes y análisis de cohortes de recompra.
5. Genera los gráficos de img/.

Ejecución:  python 03_olist_ecommerce/analisis.py
"""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

sys.path.append(str(Path(__file__).resolve().parents[1]))
from comun import DATOS, AZUL, CORAL, GRIS, estilo, crear_modelo, cargar, consultas, guardar_resultados

AQUI = Path(__file__).resolve().parent
IMG, SALIDA = AQUI / "img", AQUI / "salida"
IMG.mkdir(exist_ok=True)
estilo()
D = DATOS / "olist"

# ---------------------------------------------------------------- 1. Datos
fechas = ["order_purchase_timestamp", "order_delivered_customer_date", "order_estimated_delivery_date"]
pedidos = pd.read_csv(D / "olist_orders_dataset.csv", parse_dates=fechas)
items = pd.read_csv(D / "olist_order_items_dataset.csv")
clientes = pd.read_csv(D / "olist_customers_dataset.csv")
productos = pd.read_csv(D / "olist_products_dataset.csv")
vendedores = pd.read_csv(D / "olist_sellers_dataset.csv")
resenas = pd.read_csv(D / "olist_order_reviews_dataset.csv", parse_dates=["review_answer_timestamp"])
traduccion = pd.read_csv(D / "product_category_name_translation.csv")
print(f"Pedidos: {len(pedidos):,} · entregados: {(pedidos.order_status == 'delivered').sum():,}")

# Solo pedidos entregados con fecha de entrega: es donde la venta y la experiencia son completas
ent = pedidos[(pedidos.order_status == "delivered") & pedidos.order_delivered_customer_date.notna()].copy()
ent = ent.merge(clientes[["customer_id", "customer_unique_id", "customer_city", "customer_state"]], on="customer_id")
ent["dias_entrega"] = (ent.order_delivered_customer_date - ent.order_purchase_timestamp).dt.days
ent["entrega_tarde"] = (ent.order_delivered_customer_date.dt.normalize() > ent.order_estimated_delivery_date).astype(int)

# Una reseña por pedido: si hay varias, la última respondida
r1 = resenas.sort_values("review_answer_timestamp").drop_duplicates("order_id", keep="last")
ent = ent.merge(r1[["order_id", "review_score"]], on="order_id", how="left")
ent["resena_id"] = ent["review_score"].fillna(0).astype(int)

# ---------------------------------------------------------------- 2. Dimensiones
CAT_ES = {"health_beauty": "Salud y belleza", "watches_gifts": "Relojes y regalos", "bed_bath_table": "Cama, mesa y baño",
          "sports_leisure": "Deporte y ocio", "computers_accessories": "Informática", "furniture_decor": "Muebles y decoración",
          "housewares": "Hogar", "cool_stuff": "Artículos curiosos", "auto": "Automóvil", "garden_tools": "Jardín",
          "toys": "Juguetes", "baby": "Bebé", "perfumery": "Perfumería", "telephony": "Telefonía", "office_furniture": "Mobiliario de oficina"}
prod = productos.merge(traduccion, on="product_category_name", how="left")
prod["categoria"] = prod.product_category_name_english.map(lambda c: CAT_ES.get(c, c.replace("_", " ").capitalize() if isinstance(c, str) else "Sin categoría"))
dim_producto = prod.rename(columns={"product_id": "producto_id", "product_weight_g": "peso_g"})[["producto_id", "categoria", "peso_g"]]

dim_cliente = (ent.sort_values("order_purchase_timestamp").drop_duplicates("customer_unique_id")
               .rename(columns={"customer_unique_id": "cliente_id", "customer_city": "ciudad", "customer_state": "estado"})
               [["cliente_id", "ciudad", "estado"]])
dim_vendedor = vendedores.rename(columns={"seller_id": "vendedor_id", "seller_city": "ciudad", "seller_state": "estado"})[["vendedor_id", "ciudad", "estado"]]

dias = pd.date_range(ent.order_purchase_timestamp.min().normalize(), ent.order_purchase_timestamp.max().normalize())
DIAS_ES = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
dim_fecha = pd.DataFrame({"fecha_id": dias.strftime("%Y%m%d").astype(int), "fecha": dias.strftime("%Y-%m-%d"),
                          "anio": dias.year, "mes": dias.month, "anio_mes": dias.strftime("%Y-%m"),
                          "trimestre": dias.quarter, "dia_semana": [DIAS_ES[d] for d in dias.dayofweek]})
dim_resena = pd.DataFrame({"resena_id": range(6), "nota": [None, 1, 2, 3, 4, 5],
                           "valoracion": ["Sin reseña", "Negativa", "Negativa", "Neutra", "Positiva", "Positiva"]})

fact = items.merge(ent, on="order_id")
fact = fact.rename(columns={"order_id": "pedido_id", "order_item_id": "linea", "customer_unique_id": "cliente_id",
                            "product_id": "producto_id", "seller_id": "vendedor_id", "price": "precio", "freight_value": "coste_envio"})
fact["fecha_id"] = fact.order_purchase_timestamp.dt.strftime("%Y%m%d").astype(int)
fact = fact[["pedido_id", "linea", "cliente_id", "producto_id", "vendedor_id", "fecha_id", "resena_id",
             "precio", "coste_envio", "dias_entrega", "entrega_tarde"]]

con = crear_modelo(SALIDA / "olist.db", AQUI / "sql" / "modelo_estrella.sql")
for nombre, tabla in [("dim_cliente", dim_cliente), ("dim_producto", dim_producto), ("dim_vendedor", dim_vendedor),
                      ("dim_fecha", dim_fecha), ("dim_resena", dim_resena), ("fact_ventas", fact)]:
    cargar(con, nombre, tabla)
res = consultas(con, AQUI / "sql" / "consultas.sql")

# ---------------------------------------------------------------- 4. RFM y cohortes
ped = fact.groupby(["cliente_id", "pedido_id"]).agg(importe=("precio", "sum"), fecha_id=("fecha_id", "first")).reset_index()
ped["fecha"] = pd.to_datetime(ped.fecha_id.astype(str))
hoy = ped.fecha.max() + pd.Timedelta(days=1)
rfm = ped.groupby("cliente_id").agg(recencia=("fecha", lambda s: (hoy - s.max()).days),
                                    frecuencia=("pedido_id", "nunique"), valor=("importe", "sum"))
rfm["R"] = pd.qcut(rfm.recencia, 5, labels=[5, 4, 3, 2, 1]).astype(int)   # 5 = más reciente
rfm["M"] = pd.qcut(rfm.valor.rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
def segmento(r):
    if r.frecuencia > 1:
        return "Repetidores"
    reciente, alto = r.R >= 4, r.M >= 4
    return {(True, True): "Recientes de alto valor", (True, False): "Recientes de bajo valor",
            (False, True): "Antiguos de alto valor", (False, False): "Antiguos de bajo valor"}[(reciente, alto)]
rfm["segmento"] = rfm.apply(segmento, axis=1)
seg = (rfm.groupby("segmento").agg(clientes=("valor", "size"), valor_medio=("valor", "mean"),
                                   recencia_media_dias=("recencia", "mean"), facturacion=("valor", "sum"))
       .assign(pct_clientes=lambda d: 100 * d.clientes / d.clientes.sum(),
               pct_facturacion=lambda d: 100 * d.facturacion / d.facturacion.sum())
       .sort_values("facturacion", ascending=False).round(1).reset_index())
res["segmentos_rfm"] = seg

ped["cohorte"] = ped.groupby("cliente_id").fecha.transform("min").dt.to_period("M")
ped["mes_pedido"] = ped.fecha.dt.to_period("M")
ped["mes_n"] = (ped.mes_pedido - ped.cohorte).apply(lambda x: x.n)
coh = ped[ped.cohorte.between(pd.Period("2017-01", "M"), pd.Period("2018-02", "M"))]
tam = coh.groupby("cohorte").cliente_id.nunique()
ret = coh[coh.mes_n.between(1, 6)].groupby(["cohorte", "mes_n"]).cliente_id.nunique().unstack(fill_value=0)
ret = (ret.div(tam, axis=0) * 100).reindex(columns=range(1, 7), fill_value=0).round(2)
ret.index = ret.index.astype(str)
res["cohortes_recompra_pct"] = ret.reset_index()
recompra_6m = coh[coh.mes_n.between(1, 6)].cliente_id.nunique() / tam.sum() * 100

guardar_resultados(res, SALIDA)
for k in ("resumen", "ventas_por_categoria", "ventas_por_estado", "retraso_y_resena", "recompra", "segmentos_rfm"):
    print(f"\n{k}\n{res[k].to_string(index=False)}")
print(f"\nClientes de las cohortes ene-2017 a feb-2018 que repiten en sus 6 primeros meses: {recompra_6m:.2f} %")

# ---------------------------------------------------------------- 5. Gráficos
m = res["ventas_por_mes"]; m = m[m.anio_mes >= "2017-01"]
fig, ax = plt.subplots(figsize=(10, 3.8))
ax.fill_between(range(len(m)), m.pedidos, color=AZUL, alpha=.12); ax.plot(range(len(m)), m.pedidos, color=AZUL, lw=2.5)
i = int(m.pedidos.values.argmax())
ax.scatter([i], [m.pedidos.iloc[i]], color=CORAL, zorder=3)
ax.annotate(f"{m.pedidos.iloc[i]:,} pedidos · {m.anio_mes.iloc[i]}".replace(",", "."), (i, m.pedidos.iloc[i]),
            xytext=(8, 4), textcoords="offset points", fontsize=10, fontweight="bold")
ax.set_xticks(range(0, len(m), 3)); ax.set_xticklabels(m.anio_mes.iloc[::3])
ax.set_title("Pedidos entregados por mes")
fig.savefig(IMG / "pedidos_por_mes.png"); plt.close(fig)

r = res["retraso_y_resena"].set_index("entrega").loc[["A tiempo", "Con retraso"]]
fig, ax = plt.subplots(figsize=(6.5, 3))
ax.barh(r.index[::-1], r.nota_media[::-1], color=[CORAL, AZUL])
for y_, v in enumerate(r.nota_media[::-1]):
    ax.text(v + .05, y_, f"{v:.2f}".replace(".", ","), va="center", fontweight="bold")
ax.set_xlim(0, 5); ax.grid(axis="x"); ax.grid(axis="y", visible=False)
ax.set_title("Nota media de la reseña según la entrega")
fig.savefig(IMG / "retraso_y_resena.png"); plt.close(fig)

c = res["ventas_por_categoria"].head(8)
fig, ax = plt.subplots(figsize=(8, 4))
ax.barh(c.categoria[::-1], c.facturacion[::-1] / 1e6, color=[AZUL] * 7 + [CORAL])
ax.set_title("Facturación por categoría (millones de R$)"); ax.grid(axis="x"); ax.grid(axis="y", visible=False)
fig.savefig(IMG / "ventas_por_categoria.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 4.6))
im = ax.imshow(ret.values, cmap="Blues", aspect="auto", vmin=0)
ax.set_xticks(range(6)); ax.set_xticklabels([f"Mes {k}" for k in range(1, 7)])
ax.set_yticks(range(len(ret))); ax.set_yticklabels(ret.index); ax.grid(False)
for (a_, b_), v in np.ndenumerate(ret.values):
    ax.text(b_, a_, f"{v:.1f}".replace(".", ","), ha="center", va="center", fontsize=8, color="white" if v > ret.values.max() * .55 else "#0b0c0f")
ax.set_title("Cohortes: % de clientes que vuelven a comprar cada mes")
fig.savefig(IMG / "cohortes_recompra.png"); plt.close(fig)
print("\nListo: resultados en salida/ y gráficos en img/")
