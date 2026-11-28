-- Consultas de análisis sobre el modelo estrella de bajas.

-- consulta: resumen
SELECT COUNT(*)                                        AS clientes,
       SUM(baja)                                       AS bajas,
       ROUND(100.0 * AVG(baja), 1)                     AS tasa_baja_pct,
       ROUND(SUM(cargo_mensual), 2)                    AS facturacion_mensual,
       ROUND(SUM(CASE WHEN baja = 1 THEN cargo_mensual ELSE 0 END), 2) AS facturacion_mensual_perdida,
       ROUND(100.0 * SUM(CASE WHEN baja = 1 THEN cargo_mensual ELSE 0 END) / SUM(cargo_mensual), 1) AS pct_facturacion_perdida,
       ROUND(AVG(CASE WHEN baja = 1 THEN cargo_mensual END), 2) AS cargo_medio_bajas,
       ROUND(AVG(CASE WHEN baja = 0 THEN cargo_mensual END), 2) AS cargo_medio_activos
FROM fact_cliente;

-- consulta: baja_por_contrato
SELECT c.tipo_contrato,
       COUNT(*) AS clientes, SUM(f.baja) AS bajas,
       ROUND(100.0 * AVG(f.baja), 1) AS tasa_baja_pct
FROM fact_cliente f JOIN dim_contrato c ON c.contrato_id = f.contrato_id
GROUP BY c.tipo_contrato
ORDER BY tasa_baja_pct DESC;

-- consulta: baja_por_antiguedad
SELECT a.antiguedad_id, a.tramo,
       COUNT(*) AS clientes, SUM(f.baja) AS bajas,
       ROUND(100.0 * AVG(f.baja), 1) AS tasa_baja_pct
FROM fact_cliente f JOIN dim_antiguedad a ON a.antiguedad_id = f.antiguedad_id
GROUP BY a.antiguedad_id, a.tramo
ORDER BY a.antiguedad_id;

-- consulta: baja_por_metodo_pago
SELECT c.metodo_pago,
       COUNT(*) AS clientes, ROUND(100.0 * AVG(f.baja), 1) AS tasa_baja_pct
FROM fact_cliente f JOIN dim_contrato c ON c.contrato_id = f.contrato_id
GROUP BY c.metodo_pago
ORDER BY tasa_baja_pct DESC;

-- consulta: baja_por_servicio
SELECT CONCAT('Internet: ', s.internet) AS segmento, COUNT(*) AS clientes, ROUND(100.0 * AVG(f.baja), 1) AS tasa_baja_pct
FROM fact_cliente f JOIN dim_servicios s ON s.servicios_id = f.servicios_id
GROUP BY s.internet
UNION ALL
SELECT CONCAT('Soporte técnico: ', s.soporte_tecnico), COUNT(*), ROUND(100.0 * AVG(f.baja), 1)
FROM fact_cliente f JOIN dim_servicios s ON s.servicios_id = f.servicios_id
GROUP BY s.soporte_tecnico
UNION ALL
SELECT CONCAT('Seguridad online: ', s.seguridad_online), COUNT(*), ROUND(100.0 * AVG(f.baja), 1)
FROM fact_cliente f JOIN dim_servicios s ON s.servicios_id = f.servicios_id
GROUP BY s.seguridad_online
ORDER BY tasa_baja_pct DESC;

-- consulta: segmento_mayor_riesgo
-- Combinación de los tres factores más fuertes: contrato mes a mes, fibra óptica y primer año.
SELECT CASE WHEN c.tipo_contrato = 'Mes a mes' AND s.internet = 'Fibra óptica' AND f.antiguedad_meses <= 12
            THEN 'Mes a mes + fibra + primer año' ELSE 'Resto de clientes' END AS segmento,
       COUNT(*) AS clientes,
       SUM(f.baja) AS bajas,
       ROUND(100.0 * AVG(f.baja), 1) AS tasa_baja_pct,
       ROUND(SUM(CASE WHEN f.baja = 1 THEN f.cargo_mensual ELSE 0 END), 2) AS facturacion_mensual_perdida
FROM fact_cliente f
JOIN dim_contrato c ON c.contrato_id = f.contrato_id
JOIN dim_servicios s ON s.servicios_id = f.servicios_id
GROUP BY CASE WHEN c.tipo_contrato = 'Mes a mes' AND s.internet = 'Fibra óptica' AND f.antiguedad_meses <= 12
              THEN 'Mes a mes + fibra + primer año' ELSE 'Resto de clientes' END;

-- consulta: captura_por_decil
-- Si ordenamos a los clientes por probabilidad de baja, ¿qué parte de las bajas está en cada decil?
SELECT decil,
       COUNT(*) AS clientes,
       SUM(baja) AS bajas,
       ROUND(100.0 * AVG(baja), 1) AS tasa_baja_pct
FROM (
    SELECT baja, NTILE(10) OVER (ORDER BY prob_baja DESC) AS decil
    FROM fact_cliente
) x
GROUP BY decil
ORDER BY decil;
