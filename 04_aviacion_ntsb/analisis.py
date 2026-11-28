"""Proyecto 4 · Seguridad operacional en aviación
Dataset: Aviation Accident Database & Synopses (NTSB) · https://www.kaggle.com/datasets/khsamaha/aviation-accident-database-synopses

Qué hace este script:
1. Carga los registros (codificación latin-1) y limpia fechas, categorías y valores desconocidos.
2. Define si un evento es mortal combinando el número de víctimas y la gravedad informada.
3. Construye el modelo estrella en SQLite y lanza las consultas de análisis.
4. Genera los gráficos de img/.

Ejecución:  python 04_aviacion_ntsb/analisis.py
"""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

sys.path.append(str(Path(__file__).resolve().parents[1]))
from comun import DATOS, AZUL, CORAL, GRIS, estilo, crear_modelo, cargar, consultas, guardar_resultados

AQUI = Path(__file__).resolve().parent
IMG, SALIDA = AQUI / "img", AQUI / "salida"
IMG.mkdir(exist_ok=True)
estilo()

# ---------------------------------------------------------------- 1. Datos y limpieza
a = pd.read_csv(DATOS / "AviationData.csv", encoding="latin-1", low_memory=False)
a.columns = [c.replace(".", "_").lower() for c in a.columns]
a["fecha"] = pd.to_datetime(a["event_date"], errors="coerce")
print(f"Registros: {len(a):,} · fechas no válidas: {a.fecha.isna().sum()}")
a = a[a.fecha.notna()].reset_index(drop=True)

def limpia(s, mapa=None, defecto="Desconocido"):
    s = s.astype("string").str.strip()
    s = s.replace({"": pd.NA, "UNK": pd.NA, "Unk": pd.NA, "Unknown": pd.NA, "UNKNOWN": pd.NA})
    if mapa:
        s = s.map(lambda v: mapa.get(v, v) if pd.notna(v) else v)
    return s.fillna(defecto)

lesiones = ["total_fatal_injuries", "total_serious_injuries", "total_minor_injuries", "total_uninjured"]
a[lesiones] = a[lesiones].fillna(0).astype(int)
# Mortal si hay víctimas registradas o si la gravedad informada es "Fatal(n)"
a["es_mortal"] = ((a.total_fatal_injuries > 0) | a.injury_severity.fillna("").str.startswith("Fatal")).astype(int)

a["fabricante"] = limpia(a.make.str.upper())
a["num_motores"] = limpia(a.number_of_engines.map(lambda v: f"{int(v)}" if pd.notna(v) else pd.NA))
a["tipo_motor"] = limpia(a.engine_type)
a["amateur"] = limpia(a.amateur_built, {"Yes": "Sí", "No": "No"})
a["pais"] = limpia(a.country)
a["estado"] = limpia(a.location.str.extract(r",\s*([A-Z]{2})\s*$")[0], defecto="—")
a["meteorologia"] = limpia(a.weather_condition, {"VMC": "Visual (VMC)", "IMC": "Instrumental (IMC)"}, "Desconocida")
FASES = {"LANDING": "Aterrizaje", "TAKEOFF": "Despegue", "CRUISE": "Crucero", "MANEUVERING": "Maniobras",
         "APPROACH": "Aproximación", "TAXI": "Rodaje", "CLIMB": "Ascenso", "DESCENT": "Descenso",
         "GO-AROUND": "Motor y al aire", "STANDING": "Parado", "OTHER": "Otra"}
a["fase_vuelo"] = limpia(a.broad_phase_of_flight.str.upper(), FASES, "Desconocida").replace({"UNKNOWN": "Desconocida"})
PROP = {"Personal": "Privado", "Instructional": "Instrucción", "Aerial Application": "Aplicación aérea (agrícola)",
        "Business": "Negocios", "Positioning": "Posicionamiento", "Other Work Use": "Otros trabajos",
        "Ferry": "Traslado", "Aerial Observation": "Observación aérea", "Public Aircraft": "Aeronave pública",
        "Executive/corporate": "Corporativo", "Executive/Corporate": "Corporativo", "Flight Test": "Vuelo de prueba"}
a["proposito"] = limpia(a.purpose_of_flight, PROP)
a["danio_aeronave"] = limpia(a.aircraft_damage, {"Substantial": "Sustancial", "Destroyed": "Destruida", "Minor": "Leve"})
a["tipo_investigacion"] = a.investigation_type.map({"Accident": "Accidente", "Incident": "Incidente"}).fillna("Desconocido")

# ---------------------------------------------------------------- 2. Modelo estrella
def dimension(cols, clave):
    d = a[cols].drop_duplicates().reset_index(drop=True)
    d.insert(0, clave, range(1, len(d) + 1))
    return d

dim_aeronave = dimension(["fabricante", "num_motores", "tipo_motor", "amateur"], "aeronave_id")
dim_ubicacion = dimension(["pais", "estado"], "ubicacion_id")
dim_condiciones = dimension(["meteorologia", "fase_vuelo"], "condiciones_id")
dim_operacion = dimension(["proposito"], "operacion_id")
a["fecha_id"] = a.fecha.dt.year * 100 + a.fecha.dt.month
dim_fecha = (a[["fecha_id"]].drop_duplicates().assign(anio=lambda d: d.fecha_id // 100, mes=lambda d: d.fecha_id % 100)
             .assign(decada=lambda d: (d.anio // 10 * 10).astype(str) + "s"))
a = (a.merge(dim_aeronave, on=list(dim_aeronave.columns[1:])).merge(dim_ubicacion, on=["pais", "estado"])
      .merge(dim_condiciones, on=["meteorologia", "fase_vuelo"]).merge(dim_operacion, on="proposito"))
a["registro_id"] = range(1, len(a) + 1)
fact = a.rename(columns={"event_id": "evento_id", "accident_number": "numero_accidente",
                         "total_fatal_injuries": "victimas_mortales", "total_serious_injuries": "heridos_graves",
                         "total_minor_injuries": "heridos_leves", "total_uninjured": "ilesos"})

con = crear_modelo(SALIDA / "aviacion.db", AQUI / "sql" / "modelo_estrella.sql")
for nombre, tabla in [("dim_fecha", dim_fecha), ("dim_aeronave", dim_aeronave), ("dim_ubicacion", dim_ubicacion),
                      ("dim_condiciones", dim_condiciones), ("dim_operacion", dim_operacion)]:
    cargar(con, nombre, tabla)
cargar(con, "fact_evento", fact[["registro_id", "evento_id", "numero_accidente", "fecha_id", "aeronave_id", "ubicacion_id",
                                 "condiciones_id", "operacion_id", "tipo_investigacion", "danio_aeronave",
                                 "victimas_mortales", "heridos_graves", "heridos_leves", "ilesos", "es_mortal"]])

# ---------------------------------------------------------------- 3. Consultas
res = consultas(con, AQUI / "sql" / "consultas.sql")
guardar_resultados(res, SALIDA)
for k in ("resumen", "mortalidad_por_fase", "mortalidad_por_meteorologia", "meteorologia_por_fase",
          "mortalidad_por_proposito", "amateur_frente_a_certificada", "danio_aeronave"):
    print(f"\n{k}\n{res[k].to_string(index=False)}")
y = res["eventos_por_anio"]
print(f"\nEventos 1982 → 2019: {y.eventos.iloc[0]} → {y.eventos.iloc[-1]} ({y.eventos.iloc[-1] / y.eventos.iloc[0] - 1:.0%}) · "
      f"% mortales: {y.pct_mortales.iloc[0]} → {y.pct_mortales.iloc[-1]}")
print(f"Fase de vuelo desconocida: {(a.fase_vuelo == 'Desconocida').mean():.1%} de los registros")

# ---------------------------------------------------------------- 4. Gráficos
fig, ax1 = plt.subplots(figsize=(10, 4))
ax1.bar(y.anio, y.eventos, color=AZUL, alpha=.85, width=.8, label="Eventos")
ax2 = ax1.twinx()
ax2.plot(y.anio, y.pct_mortales, color=CORAL, lw=2.5, label="% de eventos mortales")
ax2.set_ylim(0, 30); ax2.spines["right"].set_visible(True); ax2.grid(False)
ax1.set_title("Eventos por año (barras) y % de eventos mortales (línea), 1982–2019")
fig.legend(loc="upper right", bbox_to_anchor=(.9, .88), frameon=False)
fig.savefig(IMG / "eventos_por_anio.png"); plt.close(fig)

f_ = res["mortalidad_por_fase"]
media = res["resumen"].pct_mortales[0]
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.barh(f_.fase_vuelo[::-1], f_.pct_mortales[::-1], color=[CORAL if i == 0 else AZUL for i in range(len(f_))][::-1])
ax.axvline(media, color=GRIS, ls="--", lw=1)
ax.set_title("% de eventos mortales por fase de vuelo · la línea marca la media"); ax.grid(axis="x"); ax.grid(axis="y", visible=False)
fig.savefig(IMG / "mortalidad_por_fase.png"); plt.close(fig)

m = res["meteorologia_por_fase"].head(7)
x = np.arange(len(m))
fig, ax = plt.subplots(figsize=(9, 4))
ax.bar(x - .2, m.pct_mortales_vmc, .4, color=AZUL, label="Visual (VMC)")
ax.bar(x + .2, m.pct_mortales_imc, .4, color=CORAL, label="Instrumental (IMC)")
ax.set_xticks(x); ax.set_xticklabels(m.fase_vuelo, rotation=0)
ax.set_title("% de eventos mortales por fase y meteorología"); ax.legend(frameon=False)
fig.savefig(IMG / "meteorologia_por_fase.png"); plt.close(fig)
print("\nListo: resultados en salida/ y gráficos en img/")
