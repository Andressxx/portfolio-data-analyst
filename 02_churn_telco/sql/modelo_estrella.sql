-- Modelo estrella: bajas de clientes en una operadora (Telco Customer Churn, IBM)

CREATE TABLE dim_contrato (
    contrato_id         INT PRIMARY KEY,
    tipo_contrato       VARCHAR(20) NOT NULL,   -- Mes a mes, Un año, Dos años
    factura_electronica VARCHAR(3)  NOT NULL,
    metodo_pago         VARCHAR(40) NOT NULL
);

CREATE TABLE dim_servicios (
    servicios_id        INT PRIMARY KEY,         -- combinación de servicios contratados
    telefono            VARCHAR(3)  NOT NULL,
    lineas_multiples    VARCHAR(20) NOT NULL,
    internet            VARCHAR(20) NOT NULL,    -- DSL, Fibra óptica, Sin internet
    seguridad_online    VARCHAR(20) NOT NULL,
    copia_seguridad     VARCHAR(20) NOT NULL,
    proteccion_equipo   VARCHAR(20) NOT NULL,
    soporte_tecnico     VARCHAR(20) NOT NULL,
    tv                  VARCHAR(20) NOT NULL,
    peliculas           VARCHAR(20) NOT NULL
);

CREATE TABLE dim_perfil (
    perfil_id           INT PRIMARY KEY,
    genero              VARCHAR(10) NOT NULL,
    mayor_65            VARCHAR(3)  NOT NULL,
    pareja              VARCHAR(3)  NOT NULL,
    dependientes        VARCHAR(3)  NOT NULL
);

CREATE TABLE dim_antiguedad (
    antiguedad_id       INT PRIMARY KEY,
    tramo               VARCHAR(10) NOT NULL,    -- 0–12, 13–24, ...
    meses_min           INT NOT NULL,
    meses_max           INT NOT NULL
);

CREATE TABLE fact_cliente (
    cliente_id          VARCHAR(20) PRIMARY KEY,
    contrato_id         INT NOT NULL REFERENCES dim_contrato(contrato_id),
    servicios_id        INT NOT NULL REFERENCES dim_servicios(servicios_id),
    perfil_id           INT NOT NULL REFERENCES dim_perfil(perfil_id),
    antiguedad_id       INT NOT NULL REFERENCES dim_antiguedad(antiguedad_id),
    antiguedad_meses    INT NOT NULL,
    cargo_mensual       DECIMAL(10,2) NOT NULL,
    cargo_total         DECIMAL(12,2) NOT NULL,
    baja                INT NOT NULL,            -- 1 = se dio de baja el último mes
    prob_baja           FLOAT                    -- score del modelo (validación cruzada)
);
