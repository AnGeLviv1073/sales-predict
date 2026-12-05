
import json

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.machine_learning import (
    entrenar_modelos,
    MODEL_PATH,
    METRICS_PATH,
    INFO_PATH,
    PREDICTIONS_PATH,
)


def mostrar_machine_learning():

    st.title("Machine Learning")

    st.caption(
        "Entrenamiento, comparación y selección "
        "automática de modelos de regresión."
    )

    st.info(
        "Variable objetivo: unidades vendidas. "
        "El entrenamiento utiliza el dataset "
        "original de ventas del proyecto."
    )

    # ======================================
    # ALGORITMOS DISPONIBLES
    # ======================================

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Algoritmos",
        3
    )

    col2.metric(
        "Entrenamiento",
        "80%"
    )

    col3.metric(
        "Prueba",
        "20%"
    )

    st.write(
        "Modelos disponibles:"
    )

    st.markdown(
        """
        - Linear Regression
        - Random Forest
        - Gradient Boosting
        """
    )

    # ======================================
    # ENTRENAMIENTO
    # ======================================

    if st.button(
        "Entrenar y comparar modelos",
        type="primary",
        use_container_width=True
    ):

        try:

            with st.spinner(
                "Entrenando los tres algoritmos. "
                "Espera un momento..."
            ):

                entrenar_modelos()

            st.success(
                "Entrenamiento completado correctamente."
            )

        except Exception as error:

            st.error(
                f"Error de entrenamiento: {error}"
            )

            return

    # ======================================
    # CARGA DE RESULTADOS
    # ======================================

    archivos = [
        MODEL_PATH,
        METRICS_PATH,
        INFO_PATH,
        PREDICTIONS_PATH
    ]

    if not all(
        ruta.exists()
        for ruta in archivos
    ):

        st.warning(
            "Todavía no existe un entrenamiento "
            "completo. Presiona el botón para comenzar."
        )

        return

    metricas = pd.read_csv(
        METRICS_PATH,
        encoding="utf-8-sig"
    )

    predicciones = pd.read_csv(
        PREDICTIONS_PATH,
        encoding="utf-8-sig"
    )

    with open(
        INFO_PATH,
        "r",
        encoding="utf-8"
    ) as archivo:

        informacion = json.load(archivo)

    # ======================================
    # MEJOR MODELO
    # ======================================

    st.divider()

    st.subheader("Modelo seleccionado")

    st.success(
        informacion["mejor_modelo"]
    )

    st.caption(
        "Criterio de selección: menor RMSE "
        "de validación cruzada."
    )

    mejor = informacion["metricas_prueba"]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "MAE",
        f"{mejor['MAE']:.4f}"
    )

    col2.metric(
        "RMSE",
        f"{mejor['RMSE']:.4f}"
    )

    col3.metric(
        "R²",
        f"{mejor['R2']:.4f}"
    )

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Registros totales",
        informacion["registros_totales"]
    )

    col5.metric(
        "Entrenamiento",
        informacion["registros_entrenamiento"]
    )

    col6.metric(
        "Prueba",
        informacion["registros_prueba"]
    )

    # ======================================
    # TABLA COMPARATIVA
    # ======================================

    st.subheader("Comparación de algoritmos")

    st.dataframe(
        metricas.round(4),
        use_container_width=True,
        hide_index=True
    )

    # ======================================
    # GRAFICA 1: RMSE DE VALIDACION
    # ======================================

    fig1 = px.bar(
        metricas,
        x="Modelo",
        y="RMSE_CV",
        color="Modelo",
        error_y="Desviacion_CV",
        title="RMSE de validación cruzada",
        color_discrete_sequence=[
            "#10B981",
            "#3B82F6",
            "#8B5CF6"
        ]
    )

    fig1.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )

    # ======================================
    # GRAFICA 2: COMPARACION DE ERRORES
    # ======================================

    errores = metricas.melt(
        id_vars="Modelo",
        value_vars=["MAE", "RMSE"],
        var_name="Metrica",
        value_name="Error"
    )

    fig2 = px.bar(
        errores,
        x="Modelo",
        y="Error",
        color="Metrica",
        barmode="group",
        title="Comparación de errores en prueba",
        color_discrete_sequence=[
            "#10B981",
            "#F59E0B"
        ]
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

    # ======================================
    # GRAFICA 3: COEFICIENTE R2
    # ======================================

    fig3 = px.bar(
        metricas,
        x="Modelo",
        y="R2",
        color="Modelo",
        title="Coeficiente de determinación R²"
    )

    fig3.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        fig3,
        use_container_width=True
    )

    # ======================================
    # GRAFICA 4: REAL VS PREDICCION
    # ======================================

    fig4 = px.scatter(
        predicciones,
        x="Real",
        y="Prediccion",
        title="Valores reales vs. predicciones",
        color_discrete_sequence=["#10B981"],
        opacity=0.65
    )

    minimo = min(
        predicciones["Real"].min(),
        predicciones["Prediccion"].min()
    )

    maximo = max(
        predicciones["Real"].max(),
        predicciones["Prediccion"].max()
    )

    fig4.add_trace(
        go.Scatter(
            x=[minimo, maximo],
            y=[minimo, maximo],
            mode="lines",
            name="Predicción perfecta",
            line=dict(
                color="#F59E0B",
                dash="dash"
            )
        )
    )

    st.plotly_chart(
        fig4,
        use_container_width=True
    )

    # ======================================
    # DETALLE DE PREDICCIONES
    # ======================================

    st.subheader(
        "Resultados del conjunto de prueba"
    )

    st.dataframe(
        predicciones.round(4),
        use_container_width=True,
        hide_index=True
    )

    # ======================================
    # DESCARGAS
    # ======================================

    st.subheader(
        "Descargar resultados de entrenamiento"
    )

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            label="Descargar métricas CSV",
            data=METRICS_PATH.read_bytes(),
            file_name="metricas_modelos.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col2:

        st.download_button(
            label="Descargar modelo entrenado",
            data=MODEL_PATH.read_bytes(),
            file_name="mejor_modelo.joblib",
            mime="application/octet-stream",
            use_container_width=True
        )

    with st.expander(
        "Información técnica del entrenamiento"
    ):

        st.json(informacion)

    st.caption(
        "Los resultados corresponden a datos "
        "sintéticos y no garantizan el mismo "
        "rendimiento con ventas reales."
    )
