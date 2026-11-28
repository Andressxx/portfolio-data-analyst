# Detección de fraude con tarjeta

**Dataset:** [Credit Card Fraud Detection · ULB (Kaggle)](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud)
**Herramientas:** SQL · Python (pandas, scikit-learn, matplotlib) · modelo estrella para Power BI

## STAR

**Situación.** 284.807 transacciones con tarjeta de titulares europeos en dos días de 2013. Solo 492 son fraude: el 0,17 %.

**Tarea.** Detectar el fraude sin bloquear a clientes legítimos. Un modelo que diga «todo es legítimo» acierta el 99,8 % y no sirve para nada, así que la métrica no puede ser la exactitud (accuracy).

**Acción.**
1. Agregué las transacciones por hora y por tramo de importe y medí la tasa de fraude en cada corte (`sql/consultas.sql`).
2. Diseñé un modelo estrella (`sql/modelo_estrella.sql`) listo para Power BI, con una tabla `curva_umbral` para un parámetro «qué pasa si».
3. Separé los datos **por tiempo** (60 % entrenamiento, 15 % validación, 25 % test): el modelo aprende del pasado y se evalúa con el futuro, como en producción.
4. Comparé una regresión logística (línea base) con un gradient boosting, midiendo con la curva precisión-recall.
5. Elegí el umbral en validación (máximo F1) y lo apliqué sin tocar al conjunto de test.

**Resultado.**

| | Valor |
|---|---|
| Fraude en horas valle (< 2.500 tx/hora) | **0,62 %**, 4,5 veces más que en el resto de horas (0,14 %) |
| Fraude en importes ≤ 1 | **0,59 %**, 3,4 veces la media (posible prueba de tarjeta) |
| Gradient boosting en test · recall | **69,1 %** del fraude detectado (65 de 94) |
| Gradient boosting en test · precisión | **91,5 %** de las alertas son fraude (6 falsos positivos en 71.107 operaciones legítimas) |
| PR-AUC · gradient boosting / logística | 0,76 / 0,75 |

**Lectura honesta.** El gradient boosting apenas mejora a la regresión logística. Para negocio eso es una buena noticia: un modelo lineal es más fácil de explicar a Fraude y a Auditoría. El siguiente salto no vendrá de un algoritmo más complejo, sino de variables nuevas (historial del cliente, comercio, dispositivo) que este dataset no trae.

![Fraude por hora](img/fraude_por_hora.png)
![Fraude por tramo de importe](img/fraude_por_tramo.png)
![Curva precisión-recall](img/curva_precision_recall.png)

## Modelo estrella

```
dim_hora ─────────┐
dim_tramo_importe ─┤
                   ├── fact_transaccion (importe, es_fraude, score_modelo)
dim_conjunto ──────┤
dim_resultado ─────┘   (VP, FP, FN, VN en test)

curva_umbral: precisión, recall y falsos positivos por umbral → parámetro "qué pasa si"
```

## Cómo reproducirlo

```bash
pip install -r requirements.txt
# descarga creditcard.csv de Kaggle en data/
python 01_fraude_tarjetas/analisis.py
```

Genera `salida/fraude.db` (SQLite con el modelo estrella), los resultados de cada consulta en CSV y los gráficos de `img/`.

**Nota.** La variable `Time` cuenta segundos desde la primera transacción, no la hora real del día, por eso las horas van de 0 a 47.
