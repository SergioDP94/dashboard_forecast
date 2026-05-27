from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from statsmodels.tsa.holtwinters import ExponentialSmoothing


# Cambia estos dos valores para personalizar el dashboard.
NOMBRE_AUTOR = "Sergio Diaz"
LINKEDIN_AUTOR = "https://www.linkedin.com/in/sergio-diaz-paredes/"

DATA_PATH = Path(__file__).with_name("ventas_dashboard.csv")


@st.cache_data
def cargar_datos():
    df = pd.read_csv(DATA_PATH, parse_dates=["fecha"])
    return df


def formato_numero(valor):
    return f"{valor:,.0f}".replace(",", ".")


def opciones_con_todos(valores):
    return ["Todos"] + sorted(valores)


def entrenar_modelo(serie):
    modelo = ExponentialSmoothing(
        serie,
        trend="add",
        seasonal="add",
        seasonal_periods=7,
        initialization_method="estimated",
    )
    return modelo.fit(optimized=True)


st.set_page_config(page_title="Dashboard Forecasting", layout="wide")

st.title("Dashboard de ventas y forecasting")
st.markdown(f"**Autor:** {NOMBRE_AUTOR} | [Perfil de LinkedIn]({LINKEDIN_AUTOR})")

if not DATA_PATH.exists():
    st.error("No se encontro el archivo ventas_dashboard.csv. Ejecuta primero: python generar_datos.py")
    st.stop()


df = cargar_datos()

st.sidebar.header("Filtros")

# Filtro 1: categoria
categoria = st.sidebar.selectbox(
    "Categoria",
    opciones_con_todos(df["categoria"].unique()),
)

# Filtro 2: subcategoria. Cambia segun la categoria elegida.
df_subcategorias = df.copy()
if categoria != "Todos":
    df_subcategorias = df_subcategorias[df_subcategorias["categoria"] == categoria]

subcategoria = st.sidebar.selectbox(
    "Subcategoria",
    opciones_con_todos(df_subcategorias["subcategoria"].unique()),
)

# Filtro 3: region. Cambia segun categoria y subcategoria.
df_regiones = df.copy()
if categoria != "Todos":
    df_regiones = df_regiones[df_regiones["categoria"] == categoria]
if subcategoria != "Todos":
    df_regiones = df_regiones[df_regiones["subcategoria"] == subcategoria]

region = st.sidebar.selectbox(
    "Region",
    opciones_con_todos(df_regiones["region"].unique()),
)

horizonte = st.sidebar.slider(
    "Dias a pronosticar",
    min_value=7,
    max_value=30,
    value=14,
    step=7,
)

dias_historicos = st.sidebar.slider(
    "Dias historicos en la grafica",
    min_value=30,
    max_value=150,
    value=90,
    step=10,
)

# Aplicamos los filtros. Si el usuario elige "Todos", ese filtro no se aplica.
df_filtrado = df.copy()

if categoria != "Todos":
    df_filtrado = df_filtrado[df_filtrado["categoria"] == categoria]

if subcategoria != "Todos":
    df_filtrado = df_filtrado[df_filtrado["subcategoria"] == subcategoria]

if region != "Todos":
    df_filtrado = df_filtrado[df_filtrado["region"] == region]

if df_filtrado.empty:
    st.warning("No hay datos para los filtros seleccionados.")
    st.stop()

# Si los filtros devuelven varias series, se suman las ventas por fecha.
serie_df = (
    df_filtrado.groupby("fecha", as_index=False)["ventas"]
    .sum()
    .sort_values("fecha")
)

serie = serie_df.set_index("fecha")["ventas"].asfreq("D")
serie = serie.interpolate().ffill().bfill()

ajuste = entrenar_modelo(serie)
forecast_30 = ajuste.forecast(30)
forecast = forecast_30.head(horizonte)

st.subheader("Metricas principales")
col1, col2, col3, col4 = st.columns(4)

ventas_ultima_semana = serie.tail(7).sum()
ventas_proxima_semana = forecast_30.head(7).sum()
ventas_proximo_mes = forecast_30.sum()
ventas_horizonte = forecast.sum()

col1.metric("Ultimos 7 dias", formato_numero(ventas_ultima_semana))
col2.metric("Forecast 7 dias", formato_numero(ventas_proxima_semana))
col3.metric("Forecast 30 dias", formato_numero(ventas_proximo_mes))
col4.metric(f"Forecast {horizonte} dias", formato_numero(ventas_horizonte))

st.subheader("Serie historica y forecast")

historico = serie.tail(dias_historicos)

fig = go.Figure()
fig.add_trace(
    go.Scatter(
        x=historico.index,
        y=historico.values,
        mode="lines+markers",
        name="Ventas historicas",
    )
)
fig.add_trace(
    go.Scatter(
        x=forecast.index,
        y=forecast.values,
        mode="lines+markers",
        name="Forecast",
    )
)

# El eje Y se calcula con los datos visibles. No se fuerza a iniciar en cero.
valores_visibles = list(historico.values) + list(forecast.values)
y_min = min(valores_visibles)
y_max = max(valores_visibles)
margen = (y_max - y_min) * 0.12 if y_max > y_min else 10

fig.update_layout(
    xaxis_title="Fecha",
    yaxis_title="Ventas",
    hovermode="x unified",
    legend_title="Serie",
    margin=dict(l=20, r=20, t=30, b=20),
)
fig.update_yaxes(range=[y_min - margen, y_max + margen])

st.plotly_chart(fig, use_container_width=True)
