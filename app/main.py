
from pathlib import Path
import sys
import json

import pandas as pd
import plotly.express as px
import streamlit as st


# Permitir importaciones desde la raiz del proyecto
BASE_DIR = Path(__file__).resolve().parents[1]

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


from src.analytics import (
    calcular_kpis,
    filtrar_datos,
    ventas_mensuales,
    ventas_por_categoria,
    ventas_por_sucursal,
    productos_mas_vendidos,
)

from src.data_processing import (
    procesar_datos,
    guardar_resultados,
)


# Configuracion de la aplicacion
st.set_page_config(
    page_title="SalesPredict",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


DATA_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "ventas_limpias.csv"
)

REPORT_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "reporte_limpieza.json"
)


COLORES = [
    "#10B981",
    "#3B82F6",
    "#F59E0B",
    "#8B5CF6",
    "#EC4899",
    "#06B6D4",
]


# Estilos personalizados
st.markdown(
    """
    <style>
    [data-testid="stMetric"] {
        background-color: rgba(128,128,128,0.07);
        border: 1px solid rgba(128,128,128,0.2);
        border-radius: 12px;
        padding: 18px;
    }

    [data-testid="stMetricValue"] {
        font-size: 27px;
        font-weight: 700;
    }

    .block-container {
        padding-top: 2rem;
    }
    </style>
    """,
    unsafe_allow_html=True
)


def moneda(valor):
    return f"${valor:,.2f}"


def cargar_dataset():

    if "dataset" in st.session_state:
        return st.session_state["dataset"].copy()

    if not DATA_PATH.exists():
        return None

    df = pd.read_csv(
        DATA_PATH,
        encoding="utf-8-sig"
    )

    df["fecha"] = pd.to_datetime(df["fecha"])

    return df


def cargar_reporte():

    if "reporte" in st.session_state:
        return st.session_state["reporte"]

    if REPORT_PATH.exists():

        with open(
            REPORT_PATH,
            "r",
            encoding="utf-8"
        ) as archivo:
            return json.load(archivo)

    return None


def mostrar_grafica(fig):

    fig.update_layout(
        height=370,
        margin=dict(
            l=15,
            r=15,
            t=55,
            b=15
        ),
        legend_title_text="",
        font=dict(size=12)
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


def mostrar_dashboard(df):

    st.title("Dashboard de ventas")

    st.caption(
        "Analisis interactivo del rendimiento comercial"
    )

    if df is None or df.empty:
        st.warning("No hay datos disponibles.")
        return

    # Filtros interactivos
    st.sidebar.divider()
    st.sidebar.header("Filtros")

    fecha_minima = df["fecha"].min().date()
    fecha_maxima = df["fecha"].max().date()

    fechas = st.sidebar.date_input(
        "Periodo",
        value=(fecha_minima, fecha_maxima),
        min_value=fecha_minima,
        max_value=fecha_maxima
    )

    categorias = sorted(
        df["categoria"].unique().tolist()
    )

    categorias_seleccionadas = (
        st.sidebar.multiselect(
            "Categorias",
            options=categorias,
            default=categorias
        )
    )

    sucursales = sorted(
        df["sucursal"].unique().tolist()
    )

    sucursales_seleccionadas = (
        st.sidebar.multiselect(
            "Sucursales",
            options=sucursales,
            default=sucursales
        )
    )

    if len(fechas) != 2:
        st.info(
            "Selecciona una fecha inicial y final."
        )
        return

    filtrado = filtrar_datos(
        df,
        fechas[0],
        fechas[1],
        categorias_seleccionadas,
        sucursales_seleccionadas
    )

    st.caption(
        f"Mostrando {len(filtrado):,} "
        f"de {len(df):,} registros."
    )

    if filtrado.empty:
        st.warning(
            "No existen registros para los filtros "
            "seleccionados."
        )
        return

    # Indicadores KPI
    kpis = calcular_kpis(filtrado)

    fila1 = st.columns(3)

    fila1[0].metric(
        "Ingresos totales",
        moneda(kpis["ingresos"])
    )

    fila1[1].metric(
        "Unidades vendidas",
        f"{kpis['unidades']:,}"
    )

    fila1[2].metric(
        "Transacciones",
        f"{kpis['transacciones']:,}"
    )

    fila2 = st.columns(3)

    fila2[0].metric(
        "Ticket promedio",
        moneda(kpis["ticket_promedio"])
    )

    fila2[1].metric(
        "Ganancia total",
        moneda(kpis["ganancia"])
    )

    fila2[2].metric(
        "Margen de ganancia",
        f"{kpis['margen']:.2f}%"
    )

    st.caption("Importes expresados en MXN.")

    st.divider()

    # Grafica 1: linea temporal
    mensual = ventas_mensuales(filtrado)

    fig1 = px.line(
        mensual,
        x="periodo",
        y="ingresos",
        markers=True,
        title="Evolucion mensual de ingresos",
        color_discrete_sequence=COLORES,
        labels={
            "periodo": "Mes",
            "ingresos": "Ingresos (MXN)"
        }
    )

    fig1.update_traces(
        line=dict(width=3),
        marker=dict(size=8)
    )

    mostrar_grafica(fig1)

    columna1, columna2 = st.columns(2)

    # Grafica 2: barras por categoria
    with columna1:

        categoria = ventas_por_categoria(
            filtrado
        )

        fig2 = px.bar(
            categoria,
            x="categoria",
            y="ingresos",
            color="categoria",
            title="Ingresos por categoria",
            color_discrete_sequence=COLORES,
            labels={
                "categoria": "Categoria",
                "ingresos": "Ingresos (MXN)"
            }
        )

        fig2.update_layout(showlegend=False)

        mostrar_grafica(fig2)

    # Grafica 3: dona por sucursal
    with columna2:

        sucursal = ventas_por_sucursal(
            filtrado
        )

        fig3 = px.pie(
            sucursal,
            names="sucursal",
            values="ingresos",
            hole=0.5,
            title="Participacion por sucursal",
            color_discrete_sequence=COLORES
        )

        fig3.update_traces(
            textinfo="percent+label"
        )

        mostrar_grafica(fig3)

    columna3, columna4 = st.columns(2)

    # Grafica 4: dispersion
    with columna3:

        fig4 = px.scatter(
            filtrado,
            x="precio_unitario",
            y="unidades_vendidas",
            color="categoria",
            hover_data=[
                "producto",
                "sucursal",
                "descuento"
            ],
            title="Precio y unidades vendidas",
            color_discrete_sequence=COLORES,
            labels={
                "precio_unitario": "Precio (MXN)",
                "unidades_vendidas": "Unidades",
                "categoria": "Categoria"
            }
        )

        mostrar_grafica(fig4)

    # Grafica 5: histograma
    with columna4:

        fig5 = px.histogram(
            filtrado,
            x="ingresos",
            nbins=30,
            title="Distribucion de ingresos",
            color_discrete_sequence=COLORES,
            labels={
                "ingresos": "Ingresos (MXN)"
            }
        )

        fig5.update_layout(
            yaxis_title="Frecuencia"
        )

        mostrar_grafica(fig5)

    # Grafica 6: barras horizontales
    productos = productos_mas_vendidos(
        filtrado
    )

    fig6 = px.bar(
        productos,
        x="unidades_vendidas",
        y="producto",
        orientation="h",
        title="Top 10 productos mas vendidos",
        color="unidades_vendidas",
        color_continuous_scale="Greens",
        labels={
            "unidades_vendidas": "Unidades",
            "producto": "Producto"
        }
    )

    fig6.update_layout(
        coloraxis_showscale=False
    )

    mostrar_grafica(fig6)

    # Tabla de resultados
    st.subheader("Detalle de ventas")

    st.dataframe(
        filtrado,
        use_container_width=True,
        hide_index=True
    )


def mostrar_importacion():

    st.title("Importacion de datos")

    st.write(
        "Carga un archivo CSV de ventas para "
        "limpiarlo y transformarlo automaticamente."
    )

    archivo = st.file_uploader(
        "Selecciona un archivo CSV",
        type=["csv"]
    )

    if archivo is not None:

        if st.button(
            "Procesar archivo",
            type="primary"
        ):

            try:

                with st.spinner(
                    "Procesando datos..."
                ):

                    original, procesado, reporte = (
                        procesar_datos(archivo)
                    )

                    if procesado.empty:
                        st.error(
                            "El archivo no contiene "
                            "registros validos."
                        )
                        return

                    st.session_state["dataset"] = (
                        procesado
                    )

                    st.session_state["reporte"] = (
                        reporte
                    )

                    st.session_state["original"] = (
                        original
                    )

                st.success(
                    "Archivo procesado correctamente."
                )

            except Exception as error:

                st.error(
                    f"Error al procesar el archivo: "
                    f"{error}"
                )

    if "original" in st.session_state:

        original = st.session_state["original"]
        procesado = st.session_state["dataset"]

        col1, col2 = st.columns(2)

        col1.metric(
            "Registros originales",
            len(original)
        )

        col2.metric(
            "Registros procesados",
            len(procesado)
        )

        st.subheader("Datos originales")

        st.dataframe(
            original.head(20),
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Datos procesados")

        st.dataframe(
            procesado.head(20),
            use_container_width=True,
            hide_index=True
        )

        if st.button(
            "Guardar datos procesados"
        ):

            guardar_resultados(
                procesado,
                st.session_state["reporte"]
            )

            st.success(
                "Datos guardados en data/processed/."
            )


def mostrar_calidad():

    st.title("Calidad de datos")

    reporte = cargar_reporte()

    if reporte is None:
        st.warning(
            "No existe un reporte de procesamiento."
        )
        return

    original = reporte["original"]
    procesado = reporte["procesado"]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Registros originales",
        original["registros"]
    )

    col2.metric(
        "Registros procesados",
        procesado["registros"]
    )

    col3.metric(
        "Registros eliminados",
        reporte["registros_eliminados"]
    )

    st.progress(
        reporte["porcentaje_conservado"] / 100
    )

    st.caption(
        f"Datos conservados: "
        f"{reporte['porcentaje_conservado']}%"
    )

    comparacion = pd.DataFrame({
        "Indicador": [
            "Registros",
            "Columnas",
            "Duplicados",
            "Valores nulos"
        ],
        "Original": [
            original["registros"],
            original["columnas"],
            original["duplicados"],
            original["valores_nulos"]
        ],
        "Procesado": [
            procesado["registros"],
            procesado["columnas"],
            procesado["duplicados"],
            procesado["valores_nulos"]
        ]
    })

    st.subheader(
        "Comparacion antes y despues"
    )

    st.dataframe(
        comparacion,
        use_container_width=True,
        hide_index=True
    )

    errores = pd.DataFrame({
        "Indicador": [
            "Duplicados",
            "Valores nulos"
        ],
        "Original": [
            original["duplicados"],
            original["valores_nulos"]
        ],
        "Procesado": [
            procesado["duplicados"],
            procesado["valores_nulos"]
        ]
    })

    errores = errores.melt(
        id_vars="Indicador",
        var_name="Estado",
        value_name="Cantidad"
    )

    fig = px.bar(
        errores,
        x="Indicador",
        y="Cantidad",
        color="Estado",
        barmode="group",
        title="Comparacion de calidad de datos",
        color_discrete_map={
            "Original": "#F59E0B",
            "Procesado": "#10B981"
        }
    )

    mostrar_grafica(fig)

    with st.expander(
        "Consultar reporte completo"
    ):
        st.json(reporte)


# Menu lateral
st.sidebar.title("📊 SalesPredict")

st.sidebar.caption(
    "Sistema de analisis y prediccion de ventas"
)

pagina = st.sidebar.radio(
    "Navegacion",
    [
        "Dashboard",
        "Importar datos",
        "Calidad de datos",
        "Machine Learning",
        "Predicciones"
    ]
)


# Navegacion principal
if pagina == "Dashboard":

    mostrar_dashboard(
        cargar_dataset()
    )

elif pagina == "Importar datos":

    mostrar_importacion()

elif pagina == "Calidad de datos":

    mostrar_calidad()

elif pagina == "Machine Learning":

    st.title("Machine Learning")

    st.info(
        "El modulo de entrenamiento de modelos "
        "se implementara en la etapa 9."
    )

elif pagina == "Predicciones":

    st.title("Predicciones")

    st.info(
        "La interfaz de predicciones se "
        "implementara en la etapa 10."
    )


st.sidebar.divider()

st.sidebar.caption(
    "SalesPredict | Proyecto integrador"
)
