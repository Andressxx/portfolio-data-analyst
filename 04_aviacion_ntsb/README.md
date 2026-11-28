# Seguridad operacional en aviación

**Dataset:** [Aviation Accident Database & Synopses · NTSB (Kaggle)](https://www.kaggle.com/datasets/khsamaha/aviation-accident-database-synopses), versión hasta mayo de 2020
**Herramientas:** SQL · Python (pandas, matplotlib) · modelo estrella para Power BI

## STAR

**Situación.** 84.983 registros de accidentes e incidentes de aviación investigados por la NTSB entre 1948 y mayo de 2020. El registro es continuo desde 1982. Hay campos en texto libre, mayúsculas mezcladas y muchos valores desconocidos.

**Tarea.** Encontrar en qué fases de vuelo, condiciones meteorológicas y tipos de operación se concentran los eventos mortales, para priorizar dónde revisar procedimientos.

**Acción.**
1. Limpié y normalicé el fichero:
   - fabricantes en mayúsculas;
   - estado de EE. UU. extraído de la ubicación;
   - "UNK", "Unknown" y vacíos unificados como "Desconocido";
   - categorías traducidas.
2. Definí «evento mortal» combinando dos fuentes: el número de víctimas, que falta en el 33 % de los registros, y la gravedad informada (`Fatal(n)`).
3. Diseñé un modelo estrella con cinco dimensiones: fecha, aeronave, ubicación, condiciones y operación (`sql/modelo_estrella.sql`). Cada fila de la tabla de hechos es una aeronave implicada.
4. Analicé la mortalidad por fase, meteorología, propósito del vuelo y tipo de aeronave, y crucé fase con meteorología (`sql/consultas.sql`).

**Resultado.**

| | Valor |
|---|---|
| Eventos con víctimas mortales | **20,1 %** (17.104 eventos, 48.845 víctimas) |
| Eventos al año, 1982 → 2019 | 3.593 → 1.629 (**−55 %**) |
| % de eventos mortales, 1982 → 2019 | 18,3 % → **23,2 %** |
| Mortalidad en maniobras / en aterrizaje | **39,4 %** / 1,9 % |
| Mortalidad en vuelo instrumental (IMC) / visual (VMC) | **57,9 %** / 15,9 % |
| En crucero · IMC frente a VMC | 66,8 % frente a 18,7 % |
| Aeronaves de construcción amateur / certificadas | 28,0 % / 19,2 % |

**Lectura para seguridad operacional.**
- **Hay menos eventos, pero los que ocurren son más graves.** La proporción mortal sube cinco puntos en 38 años.
- **El aterrizaje es la fase con más eventos (20.857), pero casi nunca son mortales.** Las maniobras a baja altura concentran el riesgo.
- **La meteorología instrumental multiplica la mortalidad en todas las fases de vuelo.** La formación y los mínimos operativos en IMC son una prioridad clara.

**Limitación importante.** Son recuentos, no tasas. Sin datos de exposición (horas o vuelos realizados) no se puede afirmar que volar sea más o menos seguro que antes, solo cómo se reparten los eventos. El siguiente paso sería cruzarlo con horas de vuelo para calcular tasas por cada 100.000 horas.

![Eventos por año](img/eventos_por_anio.png)
![Mortalidad por fase](img/mortalidad_por_fase.png)
![Meteorología por fase](img/meteorologia_por_fase.png)

## Modelo estrella

```
dim_fecha ───────┐
dim_aeronave ────┤
dim_ubicacion ───┼── fact_evento (víctimas, heridos, ilesos, daño, es_mortal)
dim_condiciones ─┤   (meteorología + fase de vuelo)
dim_operacion ───┘
```

## Cómo reproducirlo

```bash
pip install -r requirements.txt
# descarga AviationData.csv de Kaggle en data/
python 04_aviacion_ntsb/analisis.py
```
