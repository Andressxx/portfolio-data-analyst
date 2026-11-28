# 04 · Seguridad operacional en aviación · Tableau Public

**Datos:** `bi/datos/04_aviacion_tableau/` · **Resultado:** libro publicado en Tableau Public

## 1. Conectar y montar el modelo estrella

1. **Conectar → Archivo de texto** → `fact_evento.csv`.
2. Haz **doble clic** en `fact_evento` y arrastra las 5 dimensiones. Configura cada join como **Izquierda**:

| Tabla | Campo de fact_evento | Campo de la dimensión |
|---|---|---|
| dim_fecha | Fecha Id | Fecha Id |
| dim_aeronave | Aeronave Id | Aeronave Id |
| dim_ubicacion | Ubicacion Id | Ubicacion Id |
| dim_condiciones | Condiciones Id | Condiciones Id |
| dim_operacion | Operacion Id | Operacion Id |

3. Comprueba que salen **84.983 filas**. Si salen más, algún join está duplicando filas: revisa que cada campo esté emparejado con su propio id.
4. `Anio` → clic derecho → **Convertir en dimensión** (déjalo continuo para la línea temporal).

## 2. Campos calculados

```
// Eventos
COUNT([Registro Id])

// Eventos mortales
SUM([Es Mortal])

// % mortales
AVG([Es Mortal])

// Víctimas mortales
SUM([Victimas Mortales])

// Fase conocida (para filtrar)
NOT ([Fase Vuelo] = "Desconocida" OR [Fase Vuelo] = "Otra")

// Periodo continuo (para la tendencia)
[Anio] >= 1982 AND [Anio] <= 2019
```

Formato: `% mortales` como **porcentaje con 1 decimal**.

## 3. Hojas

| Hoja | Cómo se construye |
|---|---|
| **KPI** | Texto con `Eventos`, `% mortales` y `Víctimas mortales` |
| **Tendencia** | Columnas: `Anio` (continuo) · Filas: `Eventos` (barras) y `% mortales` (línea) en **eje doble** · Filtro: `Periodo continuo` = Verdadero |
| **Por fase de vuelo** | Filas: `Fase Vuelo` · Columnas: `% mortales` · filtro `Fase conocida` = Verdadero · orden descendente · línea de referencia con el promedio |
| **Meteorología × fase** | Filas: `Fase Vuelo` · Columnas: `% mortales` · Color: `Meteorologia` · filtro: excluir "Desconocida" · barras **lado a lado** (Meteorologia también en Filas) |
| **Por propósito** | Filas: `Proposito` · Columnas: `% mortales` · filtro por condición: `Eventos` ≥ 500 |
| **Aeronave amateur** | Filas: `Amateur` · Columnas: `% mortales` |

Colores: visual (VMC) en cobalto `#2D44FF` e instrumental (IMC) en coral `#FF5B47`.

## 4. Dashboard

- Título: *"Hay menos accidentes que en 1982, pero los que ocurren son más graves"*.
- Distribución:
  - **Fila 1:** KPI.
  - **Fila 2:** Tendencia (ancho completo).
  - **Fila 3:** Por fase de vuelo + Meteorología × fase.
  - **Fila 4:** Por propósito + Aeronave amateur.
- Filtros visibles para el usuario: `Decada` y `Proposito` (aplicados a todas las hojas).
- Añade una nota de texto: *"Son recuentos, no tasas: sin horas de vuelo no se puede comparar el riesgo entre años."*

## 5. Comprueba que te sale

| Medida | Valor esperado |
|---|---|
| Eventos · Víctimas mortales | 84.983 · 48.845 |
| % mortales | 20,1 % |
| Eventos 1982 → 2019 | 3.593 → 1.629 |
| % mortales: Maniobras · Aterrizaje | 39,4 % · 1,9 % |
| % mortales: IMC · VMC | 57,9 % · 15,9 % |

## 6. Publicar

**Archivo → Guardar en Tableau Public como…** → *Seguridad operacional en aviación · Andressa Fontes*. Pásame el enlace para añadirlo al portfolio.
