# Dashboards en Power BI y Tableau

Cada proyecto tiene su modelo estrella exportado a CSV y una guía para montar el dashboard paso a paso.

| Proyecto | Herramienta | Guía |
|---|---|---|
| 01 · Fraude con tarjeta | Power BI | [01_fraude_powerbi.md](01_fraude_powerbi.md) |
| 03 · Marketplace Olist | Power BI | [03_olist_powerbi.md](03_olist_powerbi.md) |
| 02 · Bajas en telco | Tableau Public | [02_churn_tableau.md](02_churn_tableau.md) |
| 04 · Puntualidad de vuelos | Tableau Public | [04_puntualidad_tableau.md](04_puntualidad_tableau.md) |

## Preparación

1. Ejecuta los cuatro `analisis.py` (crean el modelo estrella en `salida/*.db`).
2. Ejecuta `python bi/exportar_bi.py`: deja los CSV en `bi/datos/<proyecto>/`.
3. Sigue la guía de cada proyecto.

Los CSV usan **punto como separador decimal**. Con Power BI o Tableau en español hay que indicarlo al importar; cada guía explica cómo.

## Tema de colores

`tema_portfolio_powerbi.json` aplica en Power BI la paleta del portfolio: cobalto `#2D44FF`, coral `#FF5B47` y tinta `#0B0C0F`. Se carga en **Vista → Temas → Buscar temas**.

## Dónde guardar el resultado

- Power BI: guarda el `.pbix` en esta carpeta (`bi/`) y una captura de cada página en `bi/capturas/`.
- Tableau: publica en Tableau Public y añade el enlace a la tabla de arriba.
