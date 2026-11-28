-- Modelo estrella: detección de fraude con tarjeta
-- Compatible con SQLite y SQL Server (tipos estándar).

CREATE TABLE dim_hora (
    hora_id        INT PRIMARY KEY,      -- 0..47: horas desde la primera transacción
    dia_registro   INT NOT NULL,         -- 1 o 2
    hora_del_dia   INT NOT NULL          -- 0..23 (relativa al inicio del registro)
);

CREATE TABLE dim_tramo_importe (
    tramo_id       INT PRIMARY KEY,
    tramo          VARCHAR(20) NOT NULL, -- '≤ 1', '1–10', ...
    importe_min    DECIMAL(10,2) NOT NULL,
    importe_max    DECIMAL(10,2)
);

CREATE TABLE dim_conjunto (
    conjunto_id    INT PRIMARY KEY,
    conjunto       VARCHAR(20) NOT NULL  -- entrenamiento / validación / test
);

CREATE TABLE dim_resultado (
    resultado_id   INT PRIMARY KEY,
    codigo         VARCHAR(2) NOT NULL,  -- VP, FP, FN, VN
    descripcion    VARCHAR(60) NOT NULL
);

CREATE TABLE fact_transaccion (
    transaccion_id INT PRIMARY KEY,
    hora_id        INT NOT NULL REFERENCES dim_hora(hora_id),
    tramo_id       INT NOT NULL REFERENCES dim_tramo_importe(tramo_id),
    conjunto_id    INT NOT NULL REFERENCES dim_conjunto(conjunto_id),
    resultado_id   INT REFERENCES dim_resultado(resultado_id), -- solo en test
    importe        DECIMAL(10,2) NOT NULL,
    es_fraude      INT NOT NULL,
    score_modelo   FLOAT                                          -- solo en test
);

-- Tabla auxiliar para un parámetro "qué pasa si" en Power BI:
-- precisión, recall y falsos positivos para cada umbral del modelo.
CREATE TABLE curva_umbral (
    umbral                   DECIMAL(4,2) PRIMARY KEY,
    precision_modelo         FLOAT,
    recall_modelo            FLOAT,
    fraudes_detectados       INT,
    falsos_positivos         INT,
    falsos_positivos_x1000   FLOAT
);
