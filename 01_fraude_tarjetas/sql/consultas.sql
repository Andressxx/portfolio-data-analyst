-- Consultas de análisis sobre el modelo estrella de fraude.

-- consulta: resumen
SELECT COUNT(*)                                   AS transacciones,
       SUM(es_fraude)                             AS fraudes,
       ROUND(100.0 * AVG(es_fraude), 3)           AS tasa_fraude_pct,
       ROUND(SUM(importe), 2)                     AS importe_total,
       ROUND(SUM(CASE WHEN es_fraude = 1 THEN importe ELSE 0 END), 2) AS importe_fraude,
       ROUND(AVG(CASE WHEN es_fraude = 1 THEN importe END), 2)        AS importe_medio_fraude,
       ROUND(AVG(CASE WHEN es_fraude = 0 THEN importe END), 2)        AS importe_medio_legitimo
FROM fact_transaccion;

-- consulta: fraude_por_hora
SELECT h.hora_id,
       h.dia_registro,
       h.hora_del_dia,
       COUNT(*)                          AS transacciones,
       SUM(f.es_fraude)                  AS fraudes,
       ROUND(100.0 * AVG(f.es_fraude), 3) AS tasa_fraude_pct
FROM fact_transaccion f
JOIN dim_hora h ON h.hora_id = f.hora_id
GROUP BY h.hora_id, h.dia_registro, h.hora_del_dia
ORDER BY h.hora_id;

-- consulta: fraude_por_tramo
SELECT t.tramo_id,
       t.tramo,
       COUNT(*)                          AS transacciones,
       SUM(f.es_fraude)                  AS fraudes,
       ROUND(100.0 * AVG(f.es_fraude), 3) AS tasa_fraude_pct,
       ROUND(AVG(f.es_fraude) / (SELECT AVG(es_fraude) FROM fact_transaccion), 2) AS veces_la_media
FROM fact_transaccion f
JOIN dim_tramo_importe t ON t.tramo_id = f.tramo_id
GROUP BY t.tramo_id, t.tramo
ORDER BY t.tramo_id;

-- consulta: matriz_confusion_test
SELECT r.codigo,
       r.descripcion,
       COUNT(*)                AS transacciones,
       ROUND(SUM(f.importe), 2) AS importe
FROM fact_transaccion f
JOIN dim_resultado r ON r.resultado_id = f.resultado_id
GROUP BY r.codigo, r.descripcion
ORDER BY r.resultado_id;

-- consulta: fraude_por_hora_valle
-- Horas con menos de 2.500 transacciones (valle de actividad) frente al resto.
SELECT CASE WHEN x.transacciones < 2500 THEN 'Horas valle (< 2.500 tx)' ELSE 'Resto de horas' END AS franja,
       SUM(x.transacciones) AS transacciones,
       SUM(x.fraudes)       AS fraudes,
       ROUND(100.0 * SUM(x.fraudes) / SUM(x.transacciones), 3) AS tasa_fraude_pct
FROM (
    SELECT hora_id, COUNT(*) AS transacciones, SUM(es_fraude) AS fraudes
    FROM fact_transaccion
    GROUP BY hora_id
) x
GROUP BY CASE WHEN x.transacciones < 2500 THEN 'Horas valle (< 2.500 tx)' ELSE 'Resto de horas' END;
