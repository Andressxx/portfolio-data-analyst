# Puntualidad de vuelos: dónde se pierde y qué se puede controlar

**Dataset:** [2015 Flight Delays and Cancellations · US DOT (Kaggle)](https://www.kaggle.com/datasets/usdot/flight-delays)
**Herramientas:** SQL · Python (pandas, scikit-learn, matplotlib) · modelo estrella para BI

## STAR

**Situación.** 5,8 millones de vuelos domésticos de 14 aerolíneas en EE. UU. durante 2015. El 81,6 % sale a tiempo (menos de 15 minutos de retraso), el 1,5 % se cancela y, cuando un vuelo se retrasa, lo hace de media una hora.

**Tarea.** Desde el punto de vista de un centro de operaciones de aeropuerto: encontrar dónde y por qué se pierde la puntualidad, separar lo que se puede controlar de lo que no y anticipar qué salidas van a retrasarse.

**Acción.**
1. Limpié 5,8 millones de filas. En octubre los aeropuertos vienen con un código numérico interno en lugar del IATA: los agrupé en un miembro aparte y los dejé fuera de los rankings por aeropuerto, sin perder ese mes para el resto del análisis.
2. Calculé, para cada vuelo, con cuánto retraso llegó el vuelo anterior del mismo avión ese día (efecto cadena).
3. Diseñé un modelo estrella con cinco dimensiones: fecha, aerolínea, aeropuerto, franja horaria y motivo de cancelación (`sql/modelo_estrella.sql`).
4. Analicé puntualidad por hora, mes, aerolínea y aeropuerto, causas del retraso y cancelaciones (`sql/consultas.sql`).
5. Entrené dos modelos de alerta temprana con gradient boosting:
   - uno solo con el plan de vuelos;
   - otro que además conoce el retraso del vuelo anterior del avión.

   Entrenan con enero-agosto y se evalúan con noviembre-diciembre, que el modelo no ha visto.

**Resultado.**

| | Valor |
|---|---|
| Puntualidad en salida (OTP) · cancelaciones | 81,6 % · 1,54 % |
| Salidas retrasadas a las 05:00 / a las 20:00 | 5,8 % / **27,8 %**: el retraso se acumula durante el día |
| Minutos de retraso por avión que llega tarde | **39,8 %**, la primera causa |
| Aerolínea · sistema de tráfico aéreo · meteorología | 32,2 % · 22,9 % · 4,9 % |
| Sale tarde si el vuelo anterior llegó a tiempo / con 60+ min de retraso | 10,4 % / **86,0 %** |
| Cancelaciones por meteorología | 54,3 % |
| Modelo solo con el plan · ROC-AUC | 0,64 |
| Modelo con el vuelo anterior del avión · ROC-AUC | **0,82** |
| El 10 % de salidas con más riesgo según el modelo | concentra el **44,7 %** de los retrasos (el 80 % de esos vuelos sale tarde) |

**Lectura para operaciones.**
- **El retraso viaja con el avión.** Casi 4 de cada 10 minutos de retraso vienen de un avión que ya llegaba tarde. Proteger los primeros vuelos del día y los tiempos de rotación evita la bola de nieve de la tarde.
- **El plan de vuelos solo predice poco; el dato en tiempo real, mucho.** El mismo modelo pasa de 0,64 a 0,82 de ROC-AUC al saber cómo llegó el vuelo anterior. Un centro de operaciones puede usarlo para avisar con antelación a handling, puertas y pasajeros.
- **Lo que depende del aeropuerto se ve en pista.** Chicago O'Hare tiene el taxi-out más largo (19,5 min) y la peor puntualidad de los 10 grandes (24,4 %).

![Retraso por hora](img/retraso_por_hora.png)
![Causas del retraso](img/causas_retraso.png)
![Efecto cadena](img/efecto_cadena.png)
![Aeropuertos](img/aeropuertos_top10.png)

## Modelo estrella

```
dim_fecha ───────┐
dim_aerolinea ───┤
dim_aeropuerto ──┼── fact_vuelo (retrasos, taxi-out, minutos por causa, cancelado,
dim_franja ──────┤               retraso del vuelo anterior, probabilidad de retraso)
dim_cancelacion ─┘   (dim_aeropuerto se usa dos veces: origen y destino)
```

## Cómo reproducirlo

```bash
pip install -r requirements.txt
# descarga el dataset de Kaggle y deja flights.csv, airlines.csv y airports.csv en data/vuelos/
python 04_puntualidad_vuelos/analisis.py
```

Tarda un par de minutos (5,8 M de filas) y necesita unos 6 GB de RAM.
