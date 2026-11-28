# Marketplace: dónde crecer de verdad

**Dataset:** [Brazilian E-Commerce · Olist (Kaggle)](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
**Herramientas:** SQL · Python (pandas, matplotlib) · modelo estrella para Power BI

## STAR

**Situación.** Un marketplace brasileño con 99.441 pedidos entre 2016 y 2018, repartidos en varias tablas CSV sin un modelo común: pedidos, artículos, clientes, productos, vendedores y reseñas.

**Tarea.** Decidir dónde poner el esfuerzo: captar más clientes, conseguir que repitan o mejorar la logística.

**Acción.**
1. Uní las tablas y me quedé con los pedidos entregados con fecha de entrega: 96.470 pedidos.
2. Diseñé un modelo estrella con grano «línea de artículo» y cinco dimensiones: cliente, producto, vendedor, fecha y reseña (`sql/modelo_estrella.sql`).
3. Analicé evolución mensual, categorías, estados, retrasos y recompra con SQL (`sql/consultas.sql`).
4. Identifiqué al cliente real con `customer_unique_id`. El `customer_id` cambia en cada pedido y, si se usa, la recompra sale siempre a cero.
5. Segmenté a los clientes con RFM (recencia, frecuencia y valor) y medí la recompra por cohortes mensuales.

**Resultado.**

| | Valor |
|---|---|
| Facturación · ticket medio | 13,2 M R$ · 137 R$ |
| Clientes que compran una sola vez | **97,0 %** |
| Clientes que repiten en sus 6 primeros meses | **1,8 %** (cohortes de ene-2017 a feb-2018) |
| Pedidos entregados con retraso | 6,7 % |
| Nota media · a tiempo / con retraso | 4,29 / **2,27** |
| Reseñas de 1 o 2 estrellas · a tiempo / con retraso | 9,3 % / **62,4 %** |
| Peso de São Paulo en la facturación | 38,3 % |

**Lectura para negocio.**
- **La recompra es la gran palanca sin explotar.** El crecimiento depende casi entero de captar clientes nuevos. Los 14.572 clientes «recientes de alto valor» (15,6 % de la base, 29,4 % de la facturación) son el público natural de una campaña de segunda compra.
- **El retraso destruye la experiencia.** Con retraso, más de 6 de cada 10 reseñas son de 1 o 2 estrellas. Reducir retrasos es la condición para que esa segunda compra ocurra.

![Pedidos por mes](img/pedidos_por_mes.png)
![Retraso y reseña](img/retraso_y_resena.png)
![Ventas por categoría](img/ventas_por_categoria.png)
![Cohortes de recompra](img/cohortes_recompra.png)

## Modelo estrella

```
dim_cliente ──┐
dim_producto ─┤
dim_vendedor ─┼── fact_ventas (precio, coste de envío, días de entrega, entrega tarde)
dim_fecha ────┤
dim_resena ───┘
```

## Cómo reproducirlo

```bash
pip install -r requirements.txt
# descarga y descomprime el dataset de Kaggle en data/olist/
python 03_olist_ecommerce/analisis.py
```

**Notas.** Un pedido cuenta como «con retraso» si se entregó un día posterior a la fecha estimada. Las consultas están probadas en SQLite; en SQL Server, `LIMIT 10` se escribe `SELECT TOP 10`.
