# 01 · Fraude con tarjeta · Power BI

**Datos:** `bi/datos/01_fraude_powerbi/` · **Resultado:** `bi/01_fraude.pbix`

## 1. Importar

1. **Inicio → Obtener datos → Texto/CSV** y carga los 6 ficheros. Pulsa **Transformar datos** (no "Cargar").
2. Decimales con punto: en cada tabla con decimales (`fact_transaccion`, `curva_umbral`, `dim_tramo_importe`), selecciona la columna → botón derecho → **Cambiar tipo → Usar configuración regional…** → **Número decimal** · **Inglés (Estados Unidos)**.
   - Atajo: **Archivo → Opciones → Archivo actual → Configuración regional → Inglés (Estados Unidos)** *antes* de importar.
3. Comprueba los tipos: `importe`, `score_modelo` y las columnas de `curva_umbral` como número decimal; los `_id` como número entero.
4. **Cerrar y aplicar**.

## 2. Modelo estrella (Vista de modelo)

| Desde (varios) | Hacia (uno) |
|---|---|
| `fact_transaccion[hora_id]` | `dim_hora[hora_id]` |
| `fact_transaccion[tramo_id]` | `dim_tramo_importe[tramo_id]` |
| `fact_transaccion[conjunto_id]` | `dim_conjunto[conjunto_id]` |
| `fact_transaccion[resultado_id]` | `dim_resultado[resultado_id]` |

- Todas **de varios a uno**, dirección de filtro **única**.
- `curva_umbral` queda **sin relación**: es la tabla del parámetro "qué pasa si".
- Oculta en la vista de informe las columnas `_id` de la tabla de hechos.
- En `dim_tramo_importe`, ordena la columna `tramo` por `tramo_id` (**Herramientas de columnas → Ordenar por columna**).

## 3. Medidas (crea una tabla vacía `_Medidas` y ponlas ahí)

```DAX
Transacciones = COUNTROWS ( fact_transaccion )

Fraudes = CALCULATE ( COUNTROWS ( fact_transaccion ), fact_transaccion[es_fraude] = 1 )

Tasa de fraude = DIVIDE ( [Fraudes], [Transacciones] )

Tasa media = CALCULATE ( [Tasa de fraude], REMOVEFILTERS () )

Veces la media = DIVIDE ( [Tasa de fraude], [Tasa media] )

Importe defraudado = CALCULATE ( SUM ( fact_transaccion[importe] ), fact_transaccion[es_fraude] = 1 )

Umbral elegido = SELECTEDVALUE ( curva_umbral[umbral], 0.7 )

Fraudes detectados =
VAR u = [Umbral elegido]
RETURN
    CALCULATE (
        COUNTROWS ( fact_transaccion ),
        fact_transaccion[es_fraude] = 1,
        fact_transaccion[score_modelo] >= u
    )

Falsos positivos =
VAR u = [Umbral elegido]
RETURN
    CALCULATE (
        COUNTROWS ( fact_transaccion ),
        fact_transaccion[es_fraude] = 0,
        fact_transaccion[score_modelo] >= u
    )

Fraudes en test =
CALCULATE ( [Fraudes], dim_conjunto[conjunto] = "test" )

Recall = DIVIDE ( [Fraudes detectados], [Fraudes en test] )

Precisión = DIVIDE ( [Fraudes detectados], [Fraudes detectados] + [Falsos positivos] )
```

Formato: `Tasa de fraude`, `Tasa media`, `Recall` y `Precisión` como **porcentaje con 2 decimales**; `Veces la media` como número con 1 decimal y sufijo "×".

## 4. Páginas

**Tema:** Vista → Temas → Buscar temas → `tema_portfolio_powerbi.json`. Lienzo 16:9.

### Página 1 · "Dónde está el fraude"
| Zona | Visual | Campos |
|---|---|---|
| Arriba, 4 tarjetas | Tarjeta | `Transacciones` · `Fraudes` · `Tasa de fraude` · `Importe defraudado` |
| Centro izquierda | Gráfico de columnas | Eje `dim_hora[hora_id]` · Valor `Transacciones` |
| Centro derecha | Gráfico de líneas | Eje `dim_hora[hora_id]` · Valor `Tasa de fraude` · línea de referencia con `Tasa media` (panel Análisis) |
| Abajo | Barras horizontales | Eje `dim_tramo_importe[tramo]` · Valor `Veces la media` · formato condicional: coral si > 2 |

Título de página: *"El fraude se concentra en las horas valle y en importes de 1 o menos"*.

### Página 2 · "El modelo"
| Zona | Visual | Campos |
|---|---|---|
| Izquierda | Segmentación (selección única, estilo "Lista") | `curva_umbral[umbral]` |
| Arriba, 4 tarjetas | Tarjeta | `Recall` · `Precisión` · `Fraudes detectados` · `Falsos positivos` |
| Centro | Gráfico de dispersión | Eje X `curva_umbral[recall_modelo]` · Eje Y `curva_umbral[precision_modelo]` · Detalles `curva_umbral[umbral]` |
| Abajo | Matriz | Filas `dim_resultado[descripcion]` · Valor `Transacciones` · filtro de página `dim_conjunto[conjunto] = test` |

Título de página: *"Mueve el umbral: más fraude detectado a cambio de más clientes molestados"*.

## 5. Comprueba que te sale

| Medida | Valor esperado |
|---|---|
| Transacciones · Fraudes | 284.807 · 492 |
| Tasa de fraude | 0,17 % |
| Veces la media en tramo "≤ 1" | 3,4× |
| Con umbral 0,70: Recall · Precisión | 69,15 % · 91,55 % |
| Con umbral 0,70: Detectados · Falsos positivos | 65 · 6 |

Si algún valor no cuadra, casi siempre es el separador decimal del paso 1.

## 6. Guardar
- `bi/01_fraude.pbix`
- Capturas: **Archivo → Exportar → Exportar a PDF**, o recorte de pantalla de cada página en `bi/capturas/01_fraude_p1.png` y `01_fraude_p2.png`.
