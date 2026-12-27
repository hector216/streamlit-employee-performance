# ============================================================
# Reto C4SC4 - Dashboard de desempeño de los colaboradores
# Empresa: Socialize your knowledge
# Ejecutar con: streamlit run app.py
# ============================================================

# ------------------------------------------------------------
# SECCIÓN 0. Librerías, configuración y carga de datos
# ------------------------------------------------------------
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

CARPETA = Path(__file__).parent
COLOR = "#257de0"

# Columnas del archivo anonimizado
COLUMNAS = [
    "age", "gender", "marital_status", "salary", "performance_score",
    "average_work_hours", "satisfaction_level", "absences",
]
GENEROS = {"F": "Femenino", "M": "Masculino"}
ESTADOS_CIVILES = {
    "Single": "Soltero(a)", "Married": "Casado(a)",
    "Divorced": "Divorciado(a)", "Separated": "Separado(a)",
    "Widowed": "Viudo(a)",
}

st.set_page_config(page_title="Desempeño de colaboradores", layout="wide")


@st.cache_data
def cargar_datos():
    df = pd.read_csv(CARPETA / "Employee_data.csv",
                     usecols=COLUMNAS, encoding="utf-8-sig")
    # Se eliminan espacios sobrantes en los textos
    for columna in ["gender", "marital_status"]:
        df[columna] = df[columna].str.strip()
    df["gender"] = df["gender"].map(GENEROS)
    df["marital_status"] = df["marital_status"].map(ESTADOS_CIVILES)
    return df


datos = cargar_datos()

# ------------------------------------------------------------
# SECCIÓN 1. Logotipo de la empresa
# ------------------------------------------------------------
st.image(str(CARPETA / "logo.png"), width=320)

# ------------------------------------------------------------
# SECCIÓN 2. Título y descripción
# ------------------------------------------------------------
st.title("Desempeño de los colaboradores")
st.write(
    "Esta aplicación muestra los indicadores de desempeño de los "
    "colaboradores de Socialize your knowledge. Usa los filtros de la "
    "barra lateral para explorar los resultados e identificar fortalezas "
    "y áreas de oportunidad."
)

st.sidebar.header("Filtros")

# ------------------------------------------------------------
# SECCIÓN 3. Control para seleccionar el género
# ------------------------------------------------------------
genero = st.sidebar.selectbox(
    "Género del empleado", ["Todos"] + list(GENEROS.values())
)

# ------------------------------------------------------------
# SECCIÓN 4. Control para seleccionar el rango de desempeño
# ------------------------------------------------------------
puntaje_min, puntaje_max = st.sidebar.slider(
    "Rango del puntaje de desempeño",
    min_value=1, max_value=5, value=(1, 5),
)

# ------------------------------------------------------------
# SECCIÓN 5. Control para seleccionar el estado civil
# ------------------------------------------------------------
estado_civil = st.sidebar.selectbox(
    "Estado civil del empleado", ["Todos"] + list(ESTADOS_CIVILES.values())
)

# ------------------------------------------------------------
# SECCIÓN 6. Aplicación de los filtros e indicadores (KPI)
# ------------------------------------------------------------
filtro = datos["performance_score"].between(puntaje_min, puntaje_max)
if genero != "Todos":
    filtro &= datos["gender"] == genero
if estado_civil != "Todos":
    filtro &= datos["marital_status"] == estado_civil
df = datos[filtro]

if df.empty:
    st.warning("No hay empleados con esa combinación de filtros.")
    st.stop()

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("Empleados", len(df))
kpi2.metric("Desempeño (1 a 5)", f"{df['performance_score'].mean():.2f}")
kpi3.metric("Satisfacción (1 a 5)", f"{df['satisfaction_level'].mean():.2f}")
kpi4.metric("Ausencias", f"{df['absences'].mean():.1f}")

st.caption("Desempeño, satisfacción y ausencias son promedios de la selección.")

# Las gráficas se acomodan en dos filas de dos columnas
fila1_izq, fila1_der = st.columns(2)
fila2_izq, fila2_der = st.columns(2)

# ------------------------------------------------------------
# SECCIÓN 7. Distribución de los puntajes de desempeño
# ------------------------------------------------------------
conteo = (
    df["performance_score"].value_counts()
    .reindex(range(1, 6), fill_value=0)
    .rename_axis("puntaje").reset_index(name="empleados")
)
fig_distribucion = px.bar(
    conteo, x="puntaje", y="empleados", text="empleados",
    labels={"puntaje": "Puntaje de desempeño", "empleados": "Empleados"},
    color_discrete_sequence=[COLOR],
)
fig_distribucion.update_traces(textposition="outside", cliponaxis=False)
fila1_izq.subheader("Distribución de los puntajes de desempeño")
fila1_izq.plotly_chart(fig_distribucion)

# ------------------------------------------------------------
# SECCIÓN 8. Promedio de horas trabajadas por género
# ------------------------------------------------------------
horas_genero = df.groupby("gender", as_index=False)["average_work_hours"].mean()
fig_horas = px.bar(
    horas_genero, x="gender", y="average_work_hours", text_auto=",.0f",
    labels={"gender": "Género", "average_work_hours": "Horas promedio"},
    color_discrete_sequence=[COLOR],
)
fig_horas.update_traces(textposition="outside", cliponaxis=False, width=0.5)
fila1_der.subheader("Promedio de horas trabajadas por género")
fila1_der.plotly_chart(fig_horas)

# ------------------------------------------------------------
# SECCIÓN 9. Edad de los empleados con respecto al salario
# ------------------------------------------------------------
fig_edad_salario = px.scatter(
    df, x="age", y="salary", opacity=0.6,
    labels={"age": "Edad (años)", "salary": "Salario"},
    color_discrete_sequence=[COLOR],
)
fig_edad_salario.update_traces(marker_size=9)
fig_edad_salario.update_yaxes(tickprefix="$", tickformat=",.0f")
fila2_izq.subheader("Edad de los empleados con respecto al salario")
fila2_izq.plotly_chart(fig_edad_salario)

# ------------------------------------------------------------
# SECCIÓN 10. Horas trabajadas versus puntaje de desempeño
# ------------------------------------------------------------
fig_horas_puntaje = px.box(
    df, x="performance_score", y="average_work_hours", points="all",
    labels={"performance_score": "Puntaje de desempeño",
            "average_work_hours": "Promedio de horas trabajadas"},
    color_discrete_sequence=[COLOR],
)
fig_horas_puntaje.update_traces(boxmean=True, marker_opacity=0.4)
fig_horas_puntaje.update_xaxes(range=[0.4, 5.6], dtick=1)
fila2_der.subheader("Horas trabajadas versus puntaje de desempeño")
fila2_der.plotly_chart(fig_horas_puntaje)
fila2_der.caption("Línea continua: mediana. Línea punteada: promedio.")

# ------------------------------------------------------------
# SECCIÓN 11. Conclusiones del análisis
# ------------------------------------------------------------
st.header("Conclusiones")


def describir_relacion(columna_x, columna_y):
    """Describe con palabras la correlación entre dos columnas."""
    if len(df) < 10 or df[columna_x].nunique() < 2 or df[columna_y].nunique() < 2:
        return "no puede evaluarse con los empleados seleccionados"
    r = df[columna_x].corr(df[columna_y])
    if abs(r) < 0.3:
        fuerza = "es débil o nula"
    elif abs(r) < 0.6:
        fuerza = "es moderada"
    else:
        fuerza = "es fuerte"
    return f"{fuerza} (correlación de {r:.2f})"


porcentaje_alto = (df["performance_score"] >= 4).mean() * 100
porcentaje_medio = (df["performance_score"] == 3).mean() * 100
porcentaje_bajo = (df["performance_score"] <= 2).mean() * 100

st.markdown(f"""
Resultados de los **{len(df)} empleados** seleccionados:

- **Desempeño:** {porcentaje_alto:.0f}% tiene un puntaje alto (4 o 5),
  {porcentaje_medio:.0f}% un puntaje de 3 y {porcentaje_bajo:.0f}% un puntaje
  bajo (1 o 2).
- **Edad y salario:** la relación {describir_relacion("age", "salary")}.
- **Horas y desempeño:** la relación
  {describir_relacion("average_work_hours", "performance_score")}.
- **Satisfacción y desempeño:** la relación
  {describir_relacion("satisfaction_level", "performance_score")}.
""")

st.info(
    "**Conclusión general (311 empleados):** la mayoría cumple con lo "
    "esperado, con un puntaje de 3, y nadie alcanza el 5. Las horas "
    "promedio son casi iguales entre géneros. Trabajar más horas no se "
    "asocia con un mejor desempeño, y la edad casi no se relaciona con el "
    "salario. La satisfacción es lo que más se relaciona con el desempeño, "
    "por lo que conviene atenderla primero, en especial con los 31 "
    "empleados que tienen un puntaje de 1 o 2."
)
st.caption(
    "Nota: el reto define las horas como promedio mensual, pero los valores "
    "(4,006 a 5,102) superan las 744 horas que tiene un mes. Se usan solo "
    "para comparar grupos."
)
