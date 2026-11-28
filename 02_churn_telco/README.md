# Predicción de bajas en una operadora

**Dataset:** [Telco Customer Churn · IBM (Kaggle)](https://www.kaggle.com/datasets/blastchar/telco-customer-churn)
**Herramientas:** SQL · Python (pandas, scikit-learn, matplotlib) · modelo estrella para Power BI

## STAR

**Situación.** Una operadora con 7.043 clientes: el 26,5 % se ha dado de baja en el último mes. Los que se van pagaban más que los que se quedan (74,4 frente a 61,3 al mes).

**Tarea.** Saber quién se va a ir y por qué, para actuar antes de la baja y no después, y decidir a quién llamar primero con un presupuesto de retención limitado.

**Acción.**
1. Limpié los datos: 11 clientes recién llegados tenían el cargo total vacío (aún no habían pagado), así que lo puse a 0.
2. Diseñé un modelo estrella con cuatro dimensiones: contrato, servicios, perfil y antigüedad (`sql/modelo_estrella.sql`).
3. Calculé la tasa de baja por cada dimensión y busqué la combinación de mayor riesgo (`sql/consultas.sql`).
4. Comparé regresión logística y random forest con validación cruzada estratificada de 5 particiones.
5. Puntué a cada cliente con su probabilidad de baja, calculada fuera de muestra, y medí cuántas bajas captura cada decil.

**Resultado.**

| | Valor |
|---|---|
| Facturación mensual que se va con las bajas | **30,5 %** |
| Baja en el primer año / después de 5 años | **47,4 %** / 6,6 % |
| Baja con contrato mes a mes / a dos años | **42,7 %** / 2,8 % |
| Segmento «mes a mes + fibra + primer año» | 13 % de los clientes, **70,2 %** de baja, 34 % de todas las bajas |
| Modelos · ROC-AUC (validación cruzada) | Random forest 0,847 · regresión logística 0,845 |
| Llamando al 20 % de clientes con más riesgo | se captura el **50,6 %** de las bajas |

**Lectura para negocio.** La retención no debe repartirse por igual. Un segmento pequeño (fibra, sin permanencia y recién llegado) concentra un tercio de las bajas. Una oferta de permanencia en los primeros meses ataca a la vez los tres factores. Los dos modelos rinden casi igual, así que la regresión logística es la opción más fácil de explicar al equipo comercial.

![Baja por antigüedad](img/baja_por_antiguedad.png)
![Baja por contrato](img/baja_por_contrato.png)
![Curva de captura](img/curva_captura.png)

## Modelo estrella

```
dim_contrato ──┐
dim_servicios ─┤
               ├── fact_cliente (cargo mensual, cargo total, antigüedad, baja, prob_baja)
dim_perfil ────┤
dim_antiguedad ┘
```

## Cómo reproducirlo

```bash
pip install -r requirements.txt
# descarga WA_Fn-UseC_-Telco-Customer-Churn.csv de Kaggle en data/
python 02_churn_telco/analisis.py
```
