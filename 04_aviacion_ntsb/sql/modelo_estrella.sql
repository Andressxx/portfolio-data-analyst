-- Modelo estrella: accidentes e incidentes de aviación (NTSB)

CREATE TABLE dim_fecha (
    fecha_id        INT PRIMARY KEY,          -- AAAAMM
    anio            INT NOT NULL,
    mes             INT NOT NULL,
    decada          VARCHAR(5) NOT NULL       -- 1980s, 1990s...
);

CREATE TABLE dim_aeronave (
    aeronave_id     INT PRIMARY KEY,
    fabricante      VARCHAR(60) NOT NULL,
    num_motores     VARCHAR(12) NOT NULL,
    tipo_motor      VARCHAR(30) NOT NULL,
    amateur         VARCHAR(12) NOT NULL      -- construcción amateur: Sí / No / Desconocido
);

CREATE TABLE dim_ubicacion (
    ubicacion_id    INT PRIMARY KEY,
    pais            VARCHAR(60) NOT NULL,
    estado          VARCHAR(10) NOT NULL      -- código de estado en EE. UU.
);

CREATE TABLE dim_condiciones (
    condiciones_id  INT PRIMARY KEY,
    meteorologia    VARCHAR(30) NOT NULL,     -- Visual (VMC), Instrumental (IMC), Desconocida
    fase_vuelo      VARCHAR(30) NOT NULL
);

CREATE TABLE dim_operacion (
    operacion_id    INT PRIMARY KEY,
    proposito       VARCHAR(40) NOT NULL
);

CREATE TABLE fact_evento (
    registro_id        INT PRIMARY KEY,       -- una fila por aeronave implicada
    evento_id          VARCHAR(20) NOT NULL,  -- un evento puede implicar a varias aeronaves
    numero_accidente   VARCHAR(20) NOT NULL,
    fecha_id           INT NOT NULL REFERENCES dim_fecha(fecha_id),
    aeronave_id        INT NOT NULL REFERENCES dim_aeronave(aeronave_id),
    ubicacion_id       INT NOT NULL REFERENCES dim_ubicacion(ubicacion_id),
    condiciones_id     INT NOT NULL REFERENCES dim_condiciones(condiciones_id),
    operacion_id       INT NOT NULL REFERENCES dim_operacion(operacion_id),
    tipo_investigacion VARCHAR(12) NOT NULL,  -- Accidente / Incidente
    danio_aeronave     VARCHAR(20) NOT NULL,
    victimas_mortales  INT NOT NULL,
    heridos_graves     INT NOT NULL,
    heridos_leves      INT NOT NULL,
    ilesos             INT NOT NULL,
    es_mortal          INT NOT NULL
);
