
from pathlib import Path
import sys
import json

import pandas as pd
import plotly.express as px
import streamlit as st


# ==========================================
# CONFIGURACION DE RUTAS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


# ==========================================
# IMPORTACION DE MODULOS DEL PROYECTO
# ==========================================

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

from src.reports import (
    generar_csv,
    generar_excel,
    generar_json,
)


# ==========================================
# CONFIGURACION DE STREAMLIT
# ==========================================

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


# ==========================================
# ESTILOS PERSONALIZADOS
# ==========================================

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


# ==========================================
# FUNCIONES AUXILIARES
# ==========================================

def moneda(valor):
    """Formatea cantidades monetarias."""

    return f"${valor:,.2f}"


def cargar_dataset():
    """Carga los datos procesados."""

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
    """Carga el reporte de calidad de datos."""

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
    """Aplica un formato uniforme a las graficas."""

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


# ==========================================
# DASHBOARD PRINCIPAL
# ==========================================

def mostrar_dashboard(df):

    st.title("Dashboard de ventas")

    st.caption(
        "Análisis interactivo del rendimiento comercial"
    )

    if df is None or df.empty:

        st.warning(
            "No hay datos disponibles. "
            "Importa un archivo CSV para comenzar."
        )

        return

    # --------------------------------------
    # FILTROS INTERACTIVOS
    # --------------------------------------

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
            "Categorías",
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

    # --------------------------------------
    # INDICADORES KPI
    # --------------------------------------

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

    st.caption(
        "Importes expresados en pesos mexicanos (MXN)."
    )

    st.divider()

    # --------------------------------------
    # GRAFICA 1: EVOLUCION MENSUAL
    # --------------------------------------

    mensual = ventas_mensuales(filtrado)

    fig1 = px.line(
        mensual,
        x="periodo",
        y="ingresos",
        markers=True,
        title="Evolución mensual de ingresos",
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

    # --------------------------------------
    # GRAFICA 2: INGRESOS POR CATEGORIA
    # --------------------------------------

    with columna1:

        categoria = ventas_por_categoria(
            filtrado
        )

        fig2 = px.bar(
            categoria,
            x="categoria",
            y="ingresos",
            color="categoria",
            title="Ingresos por categoría",
            color_discrete_sequence=COLORES,
            labels={
                "categoria": "Categoría",
                "ingresos": "Ingresos (MXN)"
            }
        )

        fig2.update_layout(
            showlegend=False
        )

        mostrar_grafica(fig2)

    # --------------------------------------
    # GRAFICA 3: PARTICIPACION POR SUCURSAL
    # --------------------------------------

    with columna2:

        sucursal = ventas_por_sucursal(
            filtrado
        )

        fig3 = px.pie(
            sucursal,
            names="sucursal",
            values="ingresos",
            hole=0.5,
            title="Participación por sucursal",
            color_discrete_sequence=COLORES
        )

        fig3.update_traces(
            textinfo="percent+label"
        )

        mostrar_grafica(fig3)

    columna3, columna4 = st.columns(2)

    # --------------------------------------
    # GRAFICA 4: DISPERSION
    # --------------------------------------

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
                "categoria": "Categoría"
            }
        )

        mostrar_grafica(fig4)

    # --------------------------------------
    # GRAFICA 5: HISTOGRAMA
    # --------------------------------------

    with columna4:

        fig5 = px.histogram(
            filtrado,
            x="ingresos",
            nbins=30,
            title="Distribución de ingresos",
            color_discrete_sequence=COLORES,
            labels={
                "ingresos": "Ingresos (MXN)"
            }
        )

        fig5.update_layout(
            yaxis_title="Frecuencia"
        )

        mostrar_grafica(fig5)

    # --------------------------------------
    # GRAFICA 6: PRODUCTOS MAS VENDIDOS
    # --------------------------------------

    productos = productos_mas_vendidos(
        filtrado
    )

    fig6 = px.bar(
        productos,
        x="unidades_vendidas",
        y="producto",
        orientation="h",
        title="Top 10 productos más vendidos",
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

    # --------------------------------------
    # TABLA DE RESULTADOS
    # --------------------------------------

    st.subheader("Detalle de ventas")

    st.dataframe(
        filtrado,
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------
    # DESCARGA DE REPORTES
    # NUEVA FUNCIONALIDAD - PASO 8
    # --------------------------------------

    st.divider()

    st.subheader("📥 Descargar reportes")

    st.caption(
        "Los reportes contienen los datos "
        "correspondientes a los filtros seleccionados."
    )

    col_csv, col_excel = st.columns(2)

    with col_csv:

        st.download_button(
            label="Descargar reporte CSV",
            data=generar_csv(filtrado),
            file_name="reporte_ventas.csv",
            mime="text/csv",
            use_container_width=True,
            key="descarga_reporte_csv"
        )

    with col_excel:

        st.download_button(
            label="Descargar reporte Excel",
            data=generar_excel(filtrado),
            file_name="reporte_ventas.xlsx",
            mime=(
                "application/vnd.openxmlformats-"
                "officedocument.spreadsheetml.sheet"
            ),
            use_container_width=True,
            key="descarga_reporte_excel"
        )

    st.info(
        f"Los reportes incluyen "
        f"{len(filtrado):,} registros seleccionados."
    )


# ==========================================
# IMPORTACION Y PROCESAMIENTO DE DATOS
# ==========================================

def mostrar_importacion():

    st.title("Importación de datos")

    st.write(
        "Carga un archivo CSV de ventas para "
        "limpiarlo y transformarlo automáticamente."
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

                    archivo.seek(0)

                    original, procesado, reporte = (
                        procesar_datos(archivo)
                    )

                    if procesado.empty:

                        st.error(
                            "El archivo no contiene "
                            "registros válidos."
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

                if len(procesado) < 200:

                    st.warning(
                        "El archivo contiene menos de "
                        "200 registros válidos."
                    )

            except Exception as error:

                st.error(
                    f"Error al procesar el archivo: "
                    f"{error}"
                )

    # --------------------------------------
    # COMPARACION ORIGINAL Y PROCESADO
    # --------------------------------------

    if "original" in st.session_state:

        original = st.session_state["original"]

        procesado = st.session_state["dataset"]

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Registros originales",
            len(original)
        )

        col2.metric(
            "Registros procesados",
            len(procesado)
        )

        col3.metric(
            "Registros eliminados",
            len(original) - len(procesado)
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

        # ----------------------------------
        # DESCARGA DE DATOS LIMPIOS
        # NUEVA FUNCIONALIDAD - PASO 8
        # ----------------------------------

        st.divider()

        st.subheader("Exportar datos procesados")

        col_descarga, col_guardar = st.columns(2)

        with col_descarga:

            st.download_button(
                label="Descargar datos limpios",
                data=generar_csv(procesado),
                file_name="ventas_limpias.csv",
                mime="text/csv",
                use_container_width=True,
                key="descarga_datos_limpios"
            )

        with col_guardar:

            if st.button(
                "Guardar datos procesados",
                use_container_width=True
            ):

                guardar_resultados(
                    procesado,
                    st.session_state["reporte"]
                )

                st.success(
                    "Datos guardados en data/processed/."
                )

        st.caption(
            "La opción Guardar datos procesados "
            "reemplaza el CSV y el reporte JSON "
            "existentes en data/processed/."
        )


# ==========================================
# CALIDAD DE DATOS
# ==========================================

def mostrar_calidad():

    st.title("Calidad de datos")

    st.caption(
        "Evaluación del proceso de limpieza "
        "y transformación."
    )

    reporte = cargar_reporte()

    if reporte is None:

        st.warning(
            "No existe un reporte de procesamiento."
        )

        return

    original = reporte["original"]

    procesado = reporte["procesado"]

    # --------------------------------------
    # INDICADORES DE CALIDAD
    # --------------------------------------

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

    # --------------------------------------
    # TABLA COMPARATIVA
    # --------------------------------------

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
        "Comparación antes y después"
    )

    st.dataframe(
        comparacion,
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------
    # GRAFICA DE CALIDAD
    # --------------------------------------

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
        title="Comparación de calidad de datos",
        color_discrete_map={
            "Original": "#F59E0B",
            "Procesado": "#10B981"
        }
    )

    mostrar_grafica(fig)

    # --------------------------------------
    # REPORTE COMPLETO
    # --------------------------------------

    with st.expander(
        "Consultar reporte completo"
    ):

        st.json(reporte)

    # --------------------------------------
    # DESCARGA DEL REPORTE JSON
    # NUEVA FUNCIONALIDAD - PASO 8
    # --------------------------------------

    st.divider()

    st.subheader("Exportar reporte de calidad")

    st.download_button(
        label="Descargar reporte de calidad",
        data=generar_json(reporte),
        file_name="reporte_limpieza.json",
        mime="application/json",
        use_container_width=True,
        key="descarga_reporte_calidad"
    )


# ==========================================
# MACHINE LEARNING
# PENDIENTE PARA EL PASO 9
# ==========================================

def mostrar_machine_learning():

    st.title("Machine Learning")

    st.caption(
        "Entrenamiento y evaluación de modelos "
        "de aprendizaje automático."
    )

    st.info(
        "El módulo de entrenamiento de modelos "
        "se implementará en la etapa 9."
    )


# ==========================================
# PREDICCIONES
# PENDIENTE PARA EL PASO 10
# ==========================================

def mostrar_predicciones():

    st.title("Predicciones")

    st.caption(
        "Estimación de unidades vendidas "
        "mediante aprendizaje automático."
    )

    st.info(
        "La interfaz de predicciones se "
        "implementará en la etapa 10."
    )


# ==========================================
# MENU LATERAL
# ==========================================

st.sidebar.title("📊 SalesPredict")

st.sidebar.caption(
    "Sistema de análisis y predicción de ventas"
)

pagina = st.sidebar.radio(
    "Navegación",
    [
        "Dashboard",
        "Importar datos",
        "Calidad de datos",
        "Machine Learning",
        "Predicciones"
    ]
)


# ==========================================
# NAVEGACION PRINCIPAL
# ==========================================

if pagina == "Dashboard":

    mostrar_dashboard(
        cargar_dataset()
    )

elif pagina == "Importar datos":

    mostrar_importacion()

elif pagina == "Calidad de datos":

    mostrar_calidad()

elif pagina == "Machine Learning":

    mostrar_machine_learning()

elif pagina == "Predicciones":

    mostrar_predicciones()


# ==========================================
# PIE DEL MENU LATERAL
# ==========================================

st.sidebar.divider()

st.sidebar.caption(
    "SalesPredict | Proyecto integrador"
)

st.sidebar.caption(
    "Python · Streamlit · Plotly"
)
