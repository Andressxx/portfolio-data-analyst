-- Consultas de análisis sobre el modelo estrella de puntualidad.
-- Probadas en SQLite. En SQL Server, "LIMIT 10" se escribe "SELECT TOP 10".
-- Puntualidad (OTP) = % de vuelos operados que salen con menos de 15 minutos de retraso.

-- consulta: resumen
SELECT COUNT(*)                                                    AS vuelos_programados,
       SUM(cancelado)                                              AS cancelados,
       ROUND(100.0 * AVG(cancelado), 2)                            AS pct_cancelados,
       ROUND(100.0 * (1 - AVG(salida_retrasada)), 1)               AS otp_salida_pct,
       ROUND(AVG(CASE WHEN salida_retrasada = 1 THEN retraso_salida END), 1) AS retraso_medio_si_retrasa,
       ROUND(AVG(taxi_out), 1)                                     AS taxi_out_medio
FROM fact_vuelo;

-- consulta: otp_por_franja
SELECT fr.franja_id, fr.franja, fr.momento_dia,
       COUNT(*)                                         AS vuelos,
       ROUND(100.0 * AVG(f.salida_retrasada), 1)        AS pct_retrasados,
       ROUND(AVG(f.retraso_salida), 1)                  AS retraso_medio
FROM fact_vuelo f JOIN dim_franja fr ON fr.franja_id = f.franja_id
WHERE f.cancelado = 0
GROUP BY fr.franja_id, fr.franja, fr.momento_dia
ORDER BY fr.franja_id;

-- consulta: otp_por_mes
SELECT d.mes, d.nombre_mes,
       COUNT(*)                                         AS vuelos,
       ROUND(100.0 * AVG(f.salida_retrasada), 1)        AS pct_retrasados,
       ROUND(100.0 * AVG(f.cancelado), 2)               AS pct_cancelados
FROM fact_vuelo f JOIN dim_fecha d ON d.fecha_id = f.fecha_id
GROUP BY d.mes, d.nombre_mes
ORDER BY d.mes;

-- consulta: otp_por_aerolinea
SELECT a.aerolinea,
       COUNT(*)                                         AS vuelos,
       ROUND(100.0 * AVG(f.salida_retrasada), 1)        AS pct_retrasados,
       ROUND(100.0 * AVG(f.cancelado), 2)               AS pct_cancelados
FROM fact_vuelo f JOIN dim_aerolinea a ON a.aerolinea_id = f.aerolinea_id
GROUP BY a.aerolinea
ORDER BY pct_retrasados;

-- consulta: aeropuertos_top10
-- Los 10 aeropuertos con más salidas (sin octubre: ese mes no trae el código IATA).
SELECT ap.aeropuerto_id, ap.aeropuerto, ap.ciudad,
       COUNT(*)                                         AS salidas,
       ROUND(100.0 * AVG(f.salida_retrasada), 1)        AS pct_retrasados,
       ROUND(AVG(f.taxi_out), 1)                        AS taxi_out_medio,
       ROUND(100.0 * AVG(f.cancelado), 2)               AS pct_cancelados
FROM fact_vuelo f JOIN dim_aeropuerto ap ON ap.aeropuerto_id = f.origen_id
WHERE f.origen_id <> 'OCT'
GROUP BY ap.aeropuerto_id, ap.aeropuerto, ap.ciudad
ORDER BY salidas DESC
LIMIT 10;

-- consulta: causas_retraso
-- Minutos de retraso por causa (llegadas con 15+ minutos de retraso).
SELECT causa, minutos, ROUND(100.0 * minutos / SUM(minutos) OVER (), 1) AS pct_minutos, control
FROM (
    SELECT 'Avión que llega tarde' AS causa, SUM(min_avion_tardio) AS minutos, 'Efecto cadena' AS control FROM fact_vuelo
    UNION ALL SELECT 'Aerolínea', SUM(min_aerolinea), 'Aerolínea / handling' FROM fact_vuelo
    UNION ALL SELECT 'Sistema de tráfico aéreo', SUM(min_sistema_trafico), 'Aeropuerto / control aéreo' FROM fact_vuelo
    UNION ALL SELECT 'Meteorología', SUM(min_meteorologia), 'No controlable' FROM fact_vuelo
    UNION ALL SELECT 'Seguridad', SUM(min_seguridad), 'Aeropuerto' FROM fact_vuelo
) x
ORDER BY minutos DESC;

-- consulta: cancelaciones_por_motivo
SELECT c.motivo, COUNT(*) AS cancelados,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
FROM fact_vuelo f JOIN dim_cancelacion c ON c.motivo_id = f.motivo_id
WHERE f.cancelado = 1
GROUP BY c.motivo
ORDER BY cancelados DESC;

-- consulta: efecto_cadena
-- ¿Sale tarde un vuelo si el vuelo anterior del mismo avión llegó tarde?
SELECT CASE WHEN retraso_vuelo_anterior IS NULL THEN '1. Primer vuelo del día'
            WHEN retraso_vuelo_anterior < 15 THEN '2. Anterior llegó a tiempo'
            WHEN retraso_vuelo_anterior < 60 THEN '3. Anterior llegó 15–59 min tarde'
            ELSE '4. Anterior llegó 60+ min tarde' END AS vuelo_anterior,
       COUNT(*)                                  AS vuelos,
       ROUND(100.0 * AVG(salida_retrasada), 1)   AS pct_retrasados
FROM fact_vuelo
WHERE cancelado = 0
GROUP BY CASE WHEN retraso_vuelo_anterior IS NULL THEN '1. Primer vuelo del día'
              WHEN retraso_vuelo_anterior < 15 THEN '2. Anterior llegó a tiempo'
              WHEN retraso_vuelo_anterior < 60 THEN '3. Anterior llegó 15–59 min tarde'
              ELSE '4. Anterior llegó 60+ min tarde' END
ORDER BY vuelo_anterior;

-- consulta: captura_por_decil
-- Test (noviembre y diciembre): qué parte de los retrasos está en cada decil de riesgo del modelo.
SELECT decil, COUNT(*) AS vuelos, SUM(salida_retrasada) AS retrasados,
       ROUND(100.0 * AVG(salida_retrasada), 1) AS pct_retrasados
FROM (
    SELECT salida_retrasada, NTILE(10) OVER (ORDER BY prob_retraso DESC) AS decil
    FROM fact_vuelo
    WHERE prob_retraso IS NOT NULL AND cancelado = 0
) x
GROUP BY decil
ORDER BY decil;
