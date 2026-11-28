# 04 · Puntualidad de vuelos · Tableau Public

**Datos:** `bi/datos/04_puntualidad_tableau/` · **Resultado:** libro publicado en Tableau Public

Para que el libro sea ligero, el hecho viene **agregado por mes × aerolínea × aeropuerto de origen × franja horaria** (98.372 filas que resumen 5,8 millones de vuelos). Por eso todos los porcentajes se calculan como **suma / suma**, nunca como promedio de porcentajes.

## 1. Conectar y montar el modelo estrella

1. **Conectar → Archivo de texto** → `fact_vuelos_mes.csv`.
2. Haz **doble clic** en la tabla para abrir la capa física y añade cuatro joins **Izquierda**:

| Tabla | Campo de fact_vuelos_mes | Campo de la dimensión |
|---|---|---|
| dim_aerolinea | Aerolinea Id | Aerolinea Id |
| dim_aeropuerto | Origen Id | Aeropuerto Id |
| dim_franja | Franja Id | Franja Id |
| dim_mes | Mes | Mes |

3. Comprueba que salen **98.372 filas**.
4. En `dim_aeropuerto`, el código **OCT** agrupa octubre: ese mes los datos originales no traen el código IATA. Para los rankings por aeropuerto, filtra `Aeropuerto Id` ≠ OCT.

## 2. Campos calculados

```
// % salidas retrasadas (15+ min)
SUM([Salidas Retrasadas]) / SUM([Operados])

// Puntualidad (OTP)
1 - SUM([Salidas Retrasadas]) / SUM([Operados])

// % cancelados
SUM([Cancelados]) / SUM([Vuelos])

// Taxi-out medio (min)
SUM([Taxi Out Total]) / SUM([Taxi Out N])

// % retrasadas si el vuelo anterior llegó tarde
SUM([Retrasados Anterior Tarde]) / SUM([Operados Anterior Tarde])

// % retrasadas si el vuelo anterior llegó a tiempo
SUM([Retrasados Anterior A Tiempo]) / SUM([Operados Anterior A Tiempo])
```

Formato: todos los `%` como **porcentaje con 1 decimal**.

## 3. Hojas

| Hoja | Cómo se construye |
|---|---|
| **KPI** | Texto con `SUM(Vuelos)`, `Puntualidad (OTP)`, `% cancelados` y `Taxi-out medio` |
| **Retraso por hora** | Columnas: `Franja Id` (discreto) · Filas: `% salidas retrasadas` · filtro `SUM(Operados)` ≥ 20.000 · color coral para la barra más alta |
| **Retraso por mes** | Columnas: `Nombre Mes` (ordenado por `Mes`) · Filas: `% salidas retrasadas` · tipo Línea |
| **Causas del retraso** | Filas: **Nombres de medidas** filtrado a `Min Avion Tardio`, `Min Aerolinea`, `Min Sistema Trafico`, `Min Meteorologia` y `Min Seguridad` · Columnas: **Valores de medidas** · cálculo rápido: **Porcentaje del total** · renombra los alias en español |
| **Efecto cadena** | Dos barras con los dos campos "% retrasadas si el vuelo anterior…" (arrastra ambos a Valores de medidas) |
| **Aeropuertos** | Dispersión: Columnas `Taxi-out medio` · Filas `% salidas retrasadas` · Detalle y etiqueta `Aeropuerto Id` · Tamaño `SUM(Vuelos)` · filtro: los 10 con más vuelos (Superior → por `SUM(Vuelos)`) y sin OCT |
| **Aerolíneas** | Filas: `Aerolinea` · Columnas: `% salidas retrasadas` · orden ascendente |

Colores: cobalto `#2D44FF` como base y coral `#FF5B47` para destacar.

## 4. Dashboard

- Título: *"El retraso viaja con el avión: se acumula durante el día y salta de un vuelo al siguiente"*.
- Distribución:
  - **Fila 1:** KPI.
  - **Fila 2:** Retraso por hora (ancho) + Efecto cadena.
  - **Fila 3:** Causas del retraso + Aeropuertos.
  - **Fila 4:** Aerolíneas + Retraso por mes.
- Filtros visibles para el usuario: `Aerolinea`, `Aeropuerto` y `Nombre Mes`, aplicados a todas las hojas.

## 5. Comprueba que te sale

| Medida | Valor esperado |
|---|---|
| Vuelos · Puntualidad (OTP) · % cancelados | 5.819.079 · 81,6 % · 1,54 % |
| % salidas retrasadas a las 20:00 | 27,8 % |
| Causas: avión que llega tarde · aerolínea · tráfico aéreo | 39,8 % · 32,2 % · 22,9 % |
| % retrasadas si el anterior llegó tarde / a tiempo | 71,9 % / 10,4 % |
| ORD (Chicago O'Hare): % retrasadas · taxi-out | 24,4 % · 19,5 min |

## 6. Publicar

**Archivo → Guardar en Tableau Public como…** → *Puntualidad de vuelos · Andressa Fontes*. Pásame el enlace para añadirlo al portfolio.
