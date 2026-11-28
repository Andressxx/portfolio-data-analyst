-- Modelo estrella: puntualidad de vuelos (2015 Flight Delays and Cancellations, US DOT)
-- Grano de la tabla de hechos: un vuelo programado.

CREATE TABLE dim_fecha (
    fecha_id      INT PRIMARY KEY,          -- AAAAMMDD
    fecha         DATE NOT NULL,
    mes           INT NOT NULL,
    nombre_mes    VARCHAR(12) NOT NULL,
    trimestre     INT NOT NULL,
    dia_semana    VARCHAR(10) NOT NULL
);

CREATE TABLE dim_aerolinea (
    aerolinea_id  VARCHAR(3) PRIMARY KEY,   -- código IATA
    aerolinea     VARCHAR(60) NOT NULL
);

CREATE TABLE dim_aeropuerto (
    aeropuerto_id VARCHAR(5) PRIMARY KEY,   -- código IATA ('OCT' = código no disponible)
    aeropuerto    VARCHAR(90) NOT NULL,
    ciudad        VARCHAR(60) NOT NULL,
    estado        VARCHAR(3) NOT NULL
);

CREATE TABLE dim_franja (
    franja_id     INT PRIMARY KEY,          -- hora programada de salida, 0..23
    franja        VARCHAR(12) NOT NULL,     -- 07:00–07:59
    momento_dia   VARCHAR(12) NOT NULL      -- Madrugada, Mañana, Tarde, Noche
);

CREATE TABLE dim_cancelacion (
    motivo_id     VARCHAR(1) PRIMARY KEY,   -- '-' = no cancelado, A, B, C, D
    motivo        VARCHAR(40) NOT NULL
);

CREATE TABLE fact_vuelo (
    vuelo_id                INT PRIMARY KEY,
    fecha_id                INT NOT NULL REFERENCES dim_fecha(fecha_id),
    aerolinea_id            VARCHAR(3) NOT NULL REFERENCES dim_aerolinea(aerolinea_id),
    origen_id               VARCHAR(5) NOT NULL REFERENCES dim_aeropuerto(aeropuerto_id),
    destino_id              VARCHAR(5) NOT NULL REFERENCES dim_aeropuerto(aeropuerto_id),
    franja_id               INT NOT NULL REFERENCES dim_franja(franja_id),
    motivo_id               VARCHAR(1) NOT NULL REFERENCES dim_cancelacion(motivo_id),
    cancelado               INT NOT NULL,
    desviado                INT NOT NULL,
    salida_retrasada        INT,                -- 1 si sale 15 min o más tarde (NULL si cancelado)
    retraso_salida          FLOAT,              -- minutos
    retraso_llegada         FLOAT,
    taxi_out                FLOAT,              -- minutos desde el calzo hasta el despegue
    distancia               INT,
    min_aerolinea           FLOAT,              -- causas (solo en llegadas con 15+ min de retraso)
    min_meteorologia        FLOAT,
    min_sistema_trafico     FLOAT,
    min_seguridad           FLOAT,
    min_avion_tardio        FLOAT,
    retraso_vuelo_anterior  FLOAT,              -- retraso de llegada del vuelo anterior del mismo avión, ese día
    prob_retraso            FLOAT               -- score del modelo (solo noviembre y diciembre)
);
