-- Consultas de análisis sobre el modelo estrella de aviación.
-- Probadas en SQLite. En SQL Server, "LIMIT 10" se escribe "SELECT TOP 10".

-- consulta: resumen
SELECT COUNT(*)                                     AS eventos,
       SUM(CASE WHEN tipo_investigacion = 'Accidente' THEN 1 ELSE 0 END) AS accidentes,
       SUM(es_mortal)                               AS eventos_mortales,
       ROUND(100.0 * AVG(es_mortal), 1)             AS pct_mortales,
       SUM(victimas_mortales)                       AS victimas_mortales,
       MIN(d.anio)                                  AS primer_anio,
       MAX(d.anio)                                  AS ultimo_anio
FROM fact_evento f JOIN dim_fecha d ON d.fecha_id = f.fecha_id;

-- consulta: eventos_por_anio
-- Desde 1982 el registro es continuo; 2020 está incompleto (hasta mayo).
SELECT d.anio,
       COUNT(*)                         AS eventos,
       SUM(f.es_mortal)                 AS eventos_mortales,
       ROUND(100.0 * AVG(f.es_mortal), 1) AS pct_mortales
FROM fact_evento f JOIN dim_fecha d ON d.fecha_id = f.fecha_id
WHERE d.anio BETWEEN 1982 AND 2019
GROUP BY d.anio
ORDER BY d.anio;

-- consulta: mortalidad_por_fase
SELECT c.fase_vuelo,
       COUNT(*)                         AS eventos,
       ROUND(100.0 * AVG(f.es_mortal), 1) AS pct_mortales
FROM fact_evento f JOIN dim_condiciones c ON c.condiciones_id = f.condiciones_id
WHERE c.fase_vuelo NOT IN ('Desconocida', 'Otra')
GROUP BY c.fase_vuelo
ORDER BY pct_mortales DESC;

-- consulta: mortalidad_por_meteorologia
SELECT c.meteorologia,
       COUNT(*)                         AS eventos,
       ROUND(100.0 * AVG(f.es_mortal), 1) AS pct_mortales
FROM fact_evento f JOIN dim_condiciones c ON c.condiciones_id = f.condiciones_id
GROUP BY c.meteorologia
ORDER BY pct_mortales DESC;

-- consulta: meteorologia_por_fase
-- ¿El vuelo instrumental es más letal en todas las fases o solo en algunas?
SELECT c.fase_vuelo,
       ROUND(100.0 * AVG(CASE WHEN c.meteorologia = 'Visual (VMC)' THEN f.es_mortal END), 1)       AS pct_mortales_vmc,
       ROUND(100.0 * AVG(CASE WHEN c.meteorologia = 'Instrumental (IMC)' THEN f.es_mortal END), 1) AS pct_mortales_imc,
       SUM(CASE WHEN c.meteorologia = 'Instrumental (IMC)' THEN 1 ELSE 0 END)                    AS eventos_imc
FROM fact_evento f JOIN dim_condiciones c ON c.condiciones_id = f.condiciones_id
WHERE c.fase_vuelo NOT IN ('Desconocida', 'Otra')
GROUP BY c.fase_vuelo
ORDER BY eventos_imc DESC;

-- consulta: mortalidad_por_proposito
SELECT o.proposito,
       COUNT(*)                         AS eventos,
       ROUND(100.0 * AVG(f.es_mortal), 1) AS pct_mortales
FROM fact_evento f JOIN dim_operacion o ON o.operacion_id = f.operacion_id
GROUP BY o.proposito
HAVING COUNT(*) >= 500
ORDER BY pct_mortales DESC;

-- consulta: amateur_frente_a_certificada
SELECT a.amateur,
       COUNT(*)                         AS eventos,
       ROUND(100.0 * AVG(f.es_mortal), 1) AS pct_mortales
FROM fact_evento f JOIN dim_aeronave a ON a.aeronave_id = f.aeronave_id
GROUP BY a.amateur
ORDER BY pct_mortales DESC;

-- consulta: danio_aeronave
SELECT danio_aeronave,
       COUNT(*) AS eventos,
       ROUND(100.0 * AVG(es_mortal), 1) AS pct_mortales
FROM fact_evento
GROUP BY danio_aeronave
ORDER BY eventos DESC;
