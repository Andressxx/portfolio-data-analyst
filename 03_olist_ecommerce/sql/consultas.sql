-- Consultas de análisis sobre el modelo estrella de Olist (pedidos entregados).
-- Probadas en SQLite. En SQL Server, "LIMIT 10" se escribe "SELECT TOP 10".

-- consulta: resumen
SELECT COUNT(DISTINCT pedido_id)                       AS pedidos,
       COUNT(DISTINCT cliente_id)                      AS clientes,
       COUNT(*)                                        AS articulos,
       ROUND(SUM(precio), 2)                           AS facturacion,
       ROUND(SUM(precio) / COUNT(DISTINCT pedido_id), 2) AS ticket_medio,
       ROUND(100.0 * SUM(coste_envio) / SUM(precio), 1) AS envio_sobre_ventas_pct
FROM fact_ventas;

-- consulta: ventas_por_mes
SELECT d.anio_mes,
       COUNT(DISTINCT f.pedido_id) AS pedidos,
       ROUND(SUM(f.precio), 2)     AS facturacion
FROM fact_ventas f JOIN dim_fecha d ON d.fecha_id = f.fecha_id
GROUP BY d.anio_mes
ORDER BY d.anio_mes;

-- consulta: ventas_por_categoria
SELECT p.categoria,
       COUNT(DISTINCT f.pedido_id) AS pedidos,
       ROUND(SUM(f.precio), 2)     AS facturacion,
       ROUND(100.0 * SUM(f.precio) / (SELECT SUM(precio) FROM fact_ventas), 1) AS cuota_pct
FROM fact_ventas f JOIN dim_producto p ON p.producto_id = f.producto_id
GROUP BY p.categoria
ORDER BY facturacion DESC
LIMIT 10;

-- consulta: ventas_por_estado
SELECT c.estado,
       COUNT(DISTINCT f.pedido_id) AS pedidos,
       ROUND(SUM(f.precio), 2)     AS facturacion,
       ROUND(100.0 * SUM(f.precio) / (SELECT SUM(precio) FROM fact_ventas), 1) AS cuota_pct
FROM fact_ventas f JOIN dim_cliente c ON c.cliente_id = f.cliente_id
GROUP BY c.estado
ORDER BY facturacion DESC
LIMIT 10;

-- consulta: retraso_y_resena
-- Nivel de pedido: un pedido se considera tarde si alguna de sus líneas llegó tarde.
SELECT CASE WHEN x.tarde = 1 THEN 'Con retraso' ELSE 'A tiempo' END AS entrega,
       COUNT(*)                                                  AS pedidos,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)        AS pct_pedidos,
       ROUND(AVG(CAST(x.nota AS FLOAT)), 2)                      AS nota_media,
       ROUND(100.0 * AVG(CASE WHEN x.nota <= 2 THEN 1.0 ELSE 0 END), 1) AS pct_notas_1_2
FROM (
    SELECT f.pedido_id, MAX(f.entrega_tarde) AS tarde, MAX(r.nota) AS nota
    FROM fact_ventas f JOIN dim_resena r ON r.resena_id = f.resena_id
    WHERE r.nota IS NOT NULL
    GROUP BY f.pedido_id
) x
GROUP BY CASE WHEN x.tarde = 1 THEN 'Con retraso' ELSE 'A tiempo' END;

-- consulta: recompra
SELECT CASE WHEN n_pedidos = 1 THEN '1 pedido' ELSE '2 o más pedidos' END AS tipo_cliente,
       COUNT(*) AS clientes,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_clientes,
       ROUND(SUM(facturacion), 2) AS facturacion
FROM (
    SELECT cliente_id, COUNT(DISTINCT pedido_id) AS n_pedidos, SUM(precio) AS facturacion
    FROM fact_ventas
    GROUP BY cliente_id
) x
GROUP BY CASE WHEN n_pedidos = 1 THEN '1 pedido' ELSE '2 o más pedidos' END;
