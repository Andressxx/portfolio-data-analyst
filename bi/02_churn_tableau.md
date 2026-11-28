# 02 · Bajas en una operadora · Tableau Public

**Datos:** `bi/datos/02_churn_tableau/` · **Resultado:** libro publicado en Tableau Public

Tableau Public es gratis: descárgalo en public.tableau.com y crea una cuenta.

## 1. Conectar y montar el modelo estrella

1. **Conectar → A un archivo → Archivo de texto** → `fact_cliente.csv`.
2. En la página de fuente de datos, **haz doble clic** en `fact_cliente` para abrir la capa física. Arrastra al lienzo `dim_contrato`, `dim_servicios`, `dim_perfil` y `dim_antiguedad`.
   - Usamos **joins** (y no relaciones) porque así los campos calculados pueden combinar columnas de varias tablas.
3. Configura cada join como **Izquierda**:

| Tabla | Campo de fact_cliente | Campo de la dimensión |
|---|---|---|
| dim_contrato | Contrato Id | Contrato Id |
| dim_servicios | Servicios Id | Servicios Id |
| dim_perfil | Perfil Id | Perfil Id |
| dim_antiguedad | Antiguedad Id | Antiguedad Id |

4. Decimales con punto: si `Cargo Mensual` o `Prob Baja` aparecen como texto o con valores enormes, haz clic derecho en la tabla → **Propiedades del archivo de texto → Configuración regional: Inglés (Estados Unidos)**.
5. Comprueba que salen **7.043 filas** (la vista previa indica el total).

## 2. Campos calculados

```
// Clientes
COUNTD([Cliente Id])

// Bajas
SUM([Baja])

// Tasa de baja
SUM([Baja]) / COUNTD([Cliente Id])

// Facturación mensual perdida
SUM(IF [Baja] = 1 THEN [Cargo Mensual] END)

// % facturación perdida
[Facturación mensual perdida] / SUM([Cargo Mensual])

// Segmento de riesgo
IF [Tipo Contrato] = "Mes a mes" AND [Internet] = "Fibra óptica" AND [Antiguedad Meses] <= 12
THEN "Mes a mes + fibra + primer año"
ELSE "Resto de clientes"
END

// Captura acumulada (cálculo de tabla a lo largo de Decil Riesgo)
RUNNING_SUM(SUM([Baja])) / TOTAL(SUM([Baja]))
```

Formato: `Tasa de baja`, `% facturación perdida` y `Captura acumulada` como **porcentaje con 1 decimal**.
Convierte `Decil Riesgo` en **dimensión discreta** (clic derecho → Convertir en dimensión, luego en discreto).

## 3. Hojas

| Hoja | Cómo se construye |
|---|---|
| **KPI** | Texto con `Clientes`, `Tasa de baja` y `% facturación perdida` en Valores de medida |
| **Por antigüedad** | Columnas: `Tramo` · Filas: `Tasa de baja` · ordena por `Antiguedad Id` · línea de referencia "Promedio" de toda la tabla · color coral para el tramo 0–12 |
| **Por contrato** | Filas: `Tipo Contrato` · Columnas: `Tasa de baja` · barras ordenadas de mayor a menor |
| **Por método de pago** | Igual que la anterior, con `Metodo Pago` |
| **Segmento de riesgo** | Filas: `Segmento de riesgo` · Columnas: `Tasa de baja` · en Etiqueta: `Clientes` y `Bajas` |
| **Curva de captura** | Columnas: `Decil Riesgo` · Filas: `Captura acumulada` · tipo Línea · Calcular usando: `Decil Riesgo` |

Colores: cobalto `#2D44FF` para las barras normales y coral `#FF5B47` para lo destacado. Usa **Formato → Libro de trabajo** para poner una sola fuente en todo el libro.

## 4. Dashboard

- Tamaño **Automático** o 1200 × 800.
- Título: *"La baja se concentra en el primer año y en el contrato mes a mes"*.
- Distribución:
  - **Fila 1:** KPI.
  - **Fila 2:** Por antigüedad (ancho) + Por contrato.
  - **Fila 3:** Segmento de riesgo + Curva de captura + Por método de pago.
- Acción de filtro: **Dashboard → Acciones → Agregar acción → Filtro**, origen "Por contrato" y destino el resto de hojas. Al hacer clic en un tipo de contrato, todo se filtra.

## 5. Comprueba que te sale

| Medida | Valor esperado |
|---|---|
| Clientes · Tasa de baja | 7.043 · 26,5 % |
| % facturación perdida | 30,5 % |
| Tramo 0–12 meses | 47,4 % |
| Contrato Mes a mes · Dos años | 42,7 % · 2,8 % |
| Segmento "Mes a mes + fibra + primer año" | 70,2 % de baja |
| Curva de captura en los deciles 1 y 2 | 28,9 % · 50,6 % |

## 6. Publicar

**Archivo → Guardar en Tableau Public como…** → nombre: *Predicción de bajas en una operadora · Andressa Fontes*. Al abrirse en el navegador, copia el enlace y pásamelo para añadirlo al portfolio.
