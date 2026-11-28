# Portfolio · Andressa Fontes · Data Analyst

> Convierto datos dispersos en decisiones que una empresa puede defender.

**Portfolio web:** https://andressxx.github.io/portfolio-data-analyst/

Cuatro proyectos con datos públicos de Kaggle. Cada uno sigue el mismo método:

1. **Una pregunta de negocio**, contada con el método STAR: Situación, Tarea, Acción y Resultado.
2. **Un modelo estrella** en SQL, listo para Power BI.
3. **Consultas SQL de análisis** y, cuando aporta, **un modelo en Python**.
4. **Conclusiones para negocio**, incluidas las limitaciones de los datos.

| # | Proyecto | Pregunta de negocio | Hallazgo principal |
|---|---|---|---|
| 01 | [Detección de fraude con tarjeta](01_fraude_tarjetas/) | ¿Cómo detectar fraude sin bloquear a clientes legítimos? | El modelo detecta el 69 % del fraude con un 91,5 % de precisión; el fraude se multiplica por 4,5 en las horas valle |
| 02 | [Predicción de bajas en una operadora](02_churn_telco/) | ¿Quién se va a ir y a quién llamamos primero? | Llamando al 20 % de clientes con más riesgo se captura la mitad de las bajas |
| 03 | [Marketplace: dónde crecer de verdad](03_olist_ecommerce/) | ¿Captar, fidelizar o mejorar la logística? | El 97 % compra una sola vez y un retraso hunde la nota de 4,29 a 2,27 |
| 04 | [Puntualidad de vuelos](04_puntualidad_vuelos/) | ¿Dónde se pierde la puntualidad y qué se puede controlar? | El retraso viaja con el avión: con el dato del vuelo anterior, el modelo de alerta pasa de 0,64 a 0,82 de ROC-AUC |

## Dashboards en Power BI y Tableau

Cada proyecto tiene su dashboard: fraude y Olist en **Power BI**, churn y puntualidad de vuelos en **Tableau Public**. Las guías, el tema de colores y el exportador de datos están en [`bi/`](bi/).

## Estructura

```
├── docs/                    # portfolio web (GitHub Pages)
├── bi/                      # dashboards de Power BI y Tableau: guías, tema y exportador de CSV
├── comun.py                 # estilo de gráficos y utilidades SQL compartidas
├── data/                    # datasets de Kaggle (no incluidos, ver data/README.md)
├── 01_fraude_tarjetas/
│   ├── analisis.py          # script reproducible de principio a fin
│   ├── sql/
│   │   ├── modelo_estrella.sql
│   │   └── consultas.sql
│   ├── img/                 # gráficos
│   └── salida/              # resultados de cada consulta en CSV
├── 02_churn_telco/
├── 03_olist_ecommerce/
└── 04_puntualidad_vuelos/
```

## Cómo ejecutarlo

```bash
git clone https://github.com/Andressxx/portfolio-data-analyst.git
cd portfolio-data-analyst
pip install -r requirements.txt
# descarga los datasets en data/ (ver data/README.md)
python 01_fraude_tarjetas/analisis.py
python 02_churn_telco/analisis.py
python 03_olist_ecommerce/analisis.py
python 04_puntualidad_vuelos/analisis.py
```

Cada script crea una base de datos SQLite con el modelo estrella (`salida/*.db`), guarda el resultado de cada consulta en CSV y genera los gráficos. El SQL usa tipos estándar y es fácil de llevar a SQL Server; las diferencias de sintaxis están indicadas en cada proyecto.

## Contacto

[LinkedIn](https://www.linkedin.com/in/andressa-fontes-rocha) · andressafontesrocha@gmail.com
