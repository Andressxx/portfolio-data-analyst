-- Modelo estrella: marketplace Olist (Brazilian E-Commerce)
-- Grano de la tabla de hechos: una línea de artículo de un pedido entregado.

CREATE TABLE dim_cliente (
    cliente_id      VARCHAR(40) PRIMARY KEY,   -- customer_unique_id (la persona, no el pedido)
    ciudad          VARCHAR(60),
    estado          VARCHAR(2)
);

CREATE TABLE dim_producto (
    producto_id     VARCHAR(40) PRIMARY KEY,
    categoria       VARCHAR(60) NOT NULL,
    peso_g          INT
);

CREATE TABLE dim_vendedor (
    vendedor_id     VARCHAR(40) PRIMARY KEY,
    ciudad          VARCHAR(60),
    estado          VARCHAR(2)
);

CREATE TABLE dim_fecha (
    fecha_id        INT PRIMARY KEY,           -- AAAAMMDD
    fecha           DATE NOT NULL,
    anio            INT NOT NULL,
    mes             INT NOT NULL,
    anio_mes        VARCHAR(7) NOT NULL,       -- 2017-11
    trimestre       INT NOT NULL,
    dia_semana      VARCHAR(10) NOT NULL
);

CREATE TABLE dim_resena (
    resena_id       INT PRIMARY KEY,           -- 0 = sin reseña, 1..5 = nota
    nota            INT,
    valoracion      VARCHAR(20) NOT NULL       -- Negativa (1-2), Neutra (3), Positiva (4-5)
);

CREATE TABLE fact_ventas (
    pedido_id       VARCHAR(40) NOT NULL,
    linea           INT NOT NULL,
    cliente_id      VARCHAR(40) NOT NULL REFERENCES dim_cliente(cliente_id),
    producto_id     VARCHAR(40) NOT NULL REFERENCES dim_producto(producto_id),
    vendedor_id     VARCHAR(40) NOT NULL REFERENCES dim_vendedor(vendedor_id),
    fecha_id        INT NOT NULL REFERENCES dim_fecha(fecha_id),
    resena_id       INT NOT NULL REFERENCES dim_resena(resena_id),
    precio          DECIMAL(10,2) NOT NULL,
    coste_envio     DECIMAL(10,2) NOT NULL,
    dias_entrega    INT,
    entrega_tarde   INT NOT NULL,              -- 1 si llegó después de la fecha estimada
    PRIMARY KEY (pedido_id, linea)
);
