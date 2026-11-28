# 03 · Marketplace Olist · Power BI

**Datos:** `bi/datos/03_olist_powerbi/` · **Resultado:** `bi/03_olist.pbix`

## 1. Importar

1. **Inicio → Obtener datos → Texto/CSV** con los 6 ficheros → **Transformar datos**.
2. Decimales con punto (`precio`, `coste_envio`): **Cambiar tipo → Usar configuración regional → Número decimal · Inglés (Estados Unidos)**. O pon el archivo en Inglés (EE. UU.) antes de importar.
3. Tipos que hay que revisar:
   - `dim_fecha[fecha]` → **Fecha** (con configuración regional Inglés EE. UU., porque viene como 2017-11-24).
   - `fact_ventas[fecha_id]` y `dim_fecha[fecha_id]` → número entero.
   - `pedido_id`, `cliente_id`, `producto_id`, `vendedor_id` → texto.
4. **Cerrar y aplicar**.

## 2. Modelo estrella

| Desde (varios) | Hacia (uno) |
|---|---|
| `fact_ventas[cliente_id]` | `dim_cliente[cliente_id]` |
| `fact_ventas[producto_id]` | `dim_producto[producto_id]` |
| `fact_ventas[vendedor_id]` | `dim_vendedor[vendedor_id]` |
| `fact_ventas[fecha_id]` | `dim_fecha[fecha_id]` |
| `fact_ventas[resena_id]` | `dim_resena[resena_id]` |

- Marca `dim_fecha` como **tabla de fechas** (Herramientas de tabla → Marcar como tabla de fechas → columna `fecha`).
- Ordena `dim_fecha[anio_mes]` por `fecha_id`.

## 3. Medidas

```DAX
Pedidos = DISTINCTCOUNT ( fact_ventas[pedido_id] )

Facturación = SUM ( fact_ventas[precio] )

Ticket medio = DIVIDE ( [Facturación], [Pedidos] )

Clientes = DISTINCTCOUNT ( fact_ventas[cliente_id] )

Pedidos con retraso =
CALCULATE ( DISTINCTCOUNT ( fact_ventas[pedido_id] ), fact_ventas[entrega_tarde] = 1 )

% con retraso = DIVIDE ( [Pedidos con retraso], [Pedidos] )

-- La reseña es por pedido: se promedia una vez por pedido, no por línea
Nota media =
AVERAGEX (
    FILTER (
        SUMMARIZE ( fact_ventas, fact_ventas[pedido_id], dim_resena[nota] ),
        NOT ISBLANK ( dim_resena[nota] )
    ),
    dim_resena[nota]
)

% reseñas negativas =
VAR t =
    FILTER (
        SUMMARIZE ( fact_ventas, fact_ventas[pedido_id], dim_resena[nota] ),
        NOT ISBLANK ( dim_resena[nota] )
    )
RETURN
    DIVIDE ( COUNTROWS ( FILTER ( t, dim_resena[nota] <= 2 ) ), COUNTROWS ( t ) )

% clientes que repiten =
VAR t =
    ADDCOLUMNS (
        VALUES ( fact_ventas[cliente_id] ),
        "n", CALCULATE ( DISTINCTCOUNT ( fact_ventas[pedido_id] ) )
    )
RETURN
    DIVIDE ( COUNTROWS ( FILTER ( t, [n] > 1 ) ), COUNTROWS ( t ) )
```

Formato: `Facturación` y `Ticket medio` con prefijo "R$ "; los `%` como porcentaje con 1 decimal; `Nota media` con 2 decimales.

## 4. Páginas

**Tema:** `tema_portfolio_powerbi.json`. Lienzo 16:9.

### Página 1 · "Ventas"
| Zona | Visual | Campos |
|---|---|---|
| Arriba, 4 tarjetas | Tarjeta | `Pedidos` · `Facturación` · `Ticket medio` · `Clientes` |
| Centro, ancho completo | Gráfico de líneas | Eje `dim_fecha[anio_mes]` · Valor `Pedidos` · filtro del visual: `anio_mes` desde 2017-01 |
| Abajo izquierda | Barras horizontales (Top 8) | Eje `dim_producto[categoria]` · Valor `Facturación` · filtro N superior = 8 |
| Abajo derecha | Barras horizontales (Top 8) | Eje `dim_cliente[estado]` · Valor `Facturación` |
| Lateral | Segmentación | `dim_fecha[anio]` |

Título: *"Crecimiento sostenido hasta 2018, con el pico en noviembre de 2017"*.

### Página 2 · "Experiencia y recompra"
| Zona | Visual | Campos |
|---|---|---|
| Arriba, 3 tarjetas | Tarjeta | `% con retraso` · `Nota media` · `% clientes que repiten` |
| Centro izquierda | Barras agrupadas | Eje `fact_ventas[entrega]` · Valor `Nota media` · coral para "Con retraso" |
| Centro derecha | Barras agrupadas | Eje `fact_ventas[entrega]` · Valor `% reseñas negativas` |
| Abajo | Gráfico de líneas | Eje `dim_fecha[anio_mes]` · Valor `% con retraso` |

Título: *"Un retraso hunde la reseña, y casi nadie vuelve a comprar"*.

## 5. Comprueba que te sale

| Medida | Valor esperado |
|---|---|
| Pedidos · Clientes | 96.470 · 93.350 |
| Facturación · Ticket medio | 13,22 M R$ · 137,04 R$ |
| Nota media: A tiempo · Con retraso | 4,29 · 2,27 |
| % reseñas negativas: A tiempo · Con retraso | 9,3 % · 62,4 % |
| % clientes que repiten | 3,0 % |
| % con retraso | 6,8 % (6.534 pedidos) |

El 6,8 % cuenta todos los pedidos entregados. En el README del proyecto aparece 6,7 % porque allí solo se cuentan los pedidos con reseña.

## 6. Guardar
- `bi/03_olist.pbix`
- Capturas de las dos páginas en `bi/capturas/03_olist_p1.png` y `03_olist_p2.png`.
