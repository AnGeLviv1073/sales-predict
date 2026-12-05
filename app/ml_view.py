
import os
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


# ==========================================
# CONFIGURACION DEL ENTORNO
# ==========================================

ALLOW_MODEL_TRAINING = (
    os.getenv(
        "ALLOW_MODEL_TRAINING",
        "true",
    ).strip().lower() == "true"
)


# ==========================================
# INTERFAZ DE MACHINE LEARNING
# ==========================================

def mostrar_machine_learning():

    st.title("Machine Learning")

    st.caption(
        "Entrenamiento, comparacion y seleccion "
        "automatica de modelos predictivos."
    )

    st.info(
        "El entrenamiento utiliza el conjunto "
        "de datos original de SalesPredict."
    )

    # ======================================
    # INFORMACION GENERAL
    # ======================================

    col1, col2, col3 = st.columns(3)

    col1.metric("Algoritmos", 3)

    col2.metric("Entrenamiento", "80%")

    col3.metric("Prueba", "20%")

    st.subheader("Algoritmos implementados")

    st.markdown(
        """
        - **Linear Regression**
        - **Random Forest**
        - **Gradient Boosting**
        """
    )

    st.divider()

    # ======================================
    # CONFIGURACION DE ENTRENAMIENTO
    # ======================================

    if not ALLOW_MODEL_TRAINING:

        st.info(
            "El entrenamiento esta desactivado "
            "en el entorno Docker. Se utiliza "
            "el modelo previamente entrenado "
            "para evitar modificaciones concurrentes."
        )

    # ======================================
    # ENTRENAMIENTO DE MODELOS
    # ======================================

    if st.button(
        "Entrenar y comparar modelos",
        type="primary",
        use_container_width=True,
        disabled=not ALLOW_MODEL_TRAINING,
    ) and ALLOW_MODEL_TRAINING:

        try:

            with st.spinner(
                "Entrenando y comparando modelos..."
            ):

                entrenar_modelos()

            st.success(
                "Entrenamiento completado correctamente."
            )

        except Exception as error:

            st.error(
                f"Error durante el entrenamiento: {error}"
            )

            return

    # ======================================
    # VERIFICACION DE ARCHIVOS
    # ======================================

    archivos_requeridos = [
        MODEL_PATH,
        METRICS_PATH,
        INFO_PATH,
        PREDICTIONS_PATH,
    ]

    archivos_faltantes = [
        archivo.name
        for archivo in archivos_requeridos
        if not archivo.exists()
    ]

    if archivos_faltantes:

        st.warning(
            "No se encontraron todos los archivos "
            "del modelo entrenado."
        )

        st.write(
            "Archivos faltantes:",
            archivos_faltantes,
        )

        if ALLOW_MODEL_TRAINING:

            st.info(
                "Presiona el boton de entrenamiento "
                "para generar los archivos."
            )

        else:

            st.error(
                "Verifica la inicializacion del "
                "volumen persistente de modelos."
            )

        return

    # ======================================
    # CARGAR RESULTADOS
    # ======================================

    try:

        metricas = pd.read_csv(
            METRICS_PATH,
            encoding="utf-8-sig",
        )

        predicciones = pd.read_csv(
            PREDICTIONS_PATH,
            encoding="utf-8-sig",
        )

        with open(
            INFO_PATH,
            "r",
            encoding="utf-8",
        ) as archivo:

            informacion = json.load(archivo)

    except Exception as error:

        st.error(
            f"No fue posible cargar los resultados: {error}"
        )

        return

    # ======================================
    # MEJOR MODELO
    # ======================================

    st.divider()

    st.subheader("Modelo seleccionado")

    mejor_modelo = informacion["mejor_modelo"]

    st.success(
        f"Mejor modelo: {mejor_modelo}"
    )

    st.caption(
        "Criterio de seleccion: "
        f"{informacion['criterio_seleccion']}"
    )

    metricas_prueba = informacion["metricas_prueba"]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "MAE",
        f"{metricas_prueba['MAE']:.4f}",
    )

    col2.metric(
        "RMSE",
        f"{metricas_prueba['RMSE']:.4f}",
    )

    col3.metric(
        "R²",
        f"{metricas_prueba['R2']:.4f}",
    )

    # ======================================
    # DISTRIBUCION DE DATOS
    # ======================================

    st.subheader("Distribucion de los datos")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Registros totales",
        f"{informacion['registros_totales']:,}",
    )

    col2.metric(
        "Registros de entrenamiento",
        f"{informacion['registros_entrenamiento']:,}",
    )

    col3.metric(
        "Registros de prueba",
        f"{informacion['registros_prueba']:,}",
    )

    # ======================================
    # TABLA COMPARATIVA
    # ======================================

    st.divider()

    st.subheader("Comparacion de modelos")

    st.dataframe(
        metricas.round(4),
        use_container_width=True,
        hide_index=True,
    )

    # ======================================
    # GRAFICA 1: VALIDACION CRUZADA
    # ======================================

    figura_cv = px.bar(
        metricas,
        x="Modelo",
        y="RMSE_CV",
        error_y="Desviacion_CV",
        color="Modelo",
        title="RMSE de validacion cruzada",
        labels={
            "RMSE_CV": "RMSE promedio",
            "Modelo": "Algoritmo",
        },
    )

    figura_cv.update_layout(
        height=400,
        showlegend=False,
    )

    # ======================================
    # GRAFICA 2: MAE Y RMSE
    # ======================================

    figura_errores = px.bar(
        metricas,
        x="Modelo",
        y=["MAE", "RMSE"],
        barmode="group",
        title="Comparacion de errores de prediccion",
        labels={
            "value": "Error",
            "variable": "Metrica",
            "Modelo": "Algoritmo",
        },
    )

    figura_errores.update_layout(
        height=400,
    )

    col1, col2 = st.columns(2)

    with col1:

        st.plotly_chart(
            figura_cv,
            use_container_width=True,
        )

    with col2:

        st.plotly_chart(
            figura_errores,
            use_container_width=True,
        )

    # ======================================
    # GRAFICA 3: COEFICIENTE R2
    # ======================================

    figura_r2 = px.bar(
        metricas,
        x="Modelo",
        y="R2",
        color="Modelo",
        title="Coeficiente de determinacion R²",
        labels={
            "R2": "R²",
            "Modelo": "Algoritmo",
        },
    )

    figura_r2.update_layout(
        height=400,
        showlegend=False,
    )

    # ======================================
    # GRAFICA 4: REAL VS PREDICCION
    # ======================================

    figura_predicciones = px.scatter(
        predicciones,
        x="Real",
        y="Prediccion",
        title="Valores reales vs predicciones",
        labels={
            "Real": "Unidades reales",
            "Prediccion": "Unidades predichas",
        },
        opacity=0.7,
    )

    valor_minimo = min(
        predicciones["Real"].min(),
        predicciones["Prediccion"].min(),
    )

    valor_maximo = max(
        predicciones["Real"].max(),
        predicciones["Prediccion"].max(),
    )

    figura_predicciones.add_trace(
        go.Scatter(
            x=[valor_minimo, valor_maximo],
            y=[valor_minimo, valor_maximo],
            mode="lines",
            name="Prediccion ideal",
            line=dict(
                color="#EF4444",
                dash="dash",
            ),
        )
    )

    figura_predicciones.update_layout(
        height=400,
    )

    col1, col2 = st.columns(2)

    with col1:

        st.plotly_chart(
            figura_r2,
            use_container_width=True,
        )

    with col2:

        st.plotly_chart(
            figura_predicciones,
            use_container_width=True,
        )

    # ======================================
    # DETALLE DE PREDICCIONES
    # ======================================

    st.divider()

    st.subheader("Resultados del conjunto de prueba")

    st.dataframe(
        predicciones.round(4),
        use_container_width=True,
        hide_index=True,
    )

    # ======================================
    # DESCARGA DE ARCHIVOS
    # ======================================

    st.subheader("Descargar resultados")

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            label="Descargar metricas CSV",
            data=METRICS_PATH.read_bytes(),
            file_name="metricas_modelos.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with col2:

        st.download_button(
            label="Descargar modelo entrenado",
            data=MODEL_PATH.read_bytes(),
            file_name="mejor_modelo.joblib",
            mime="application/octet-stream",
            use_container_width=True,
        )

    # ======================================
    # INFORMACION TECNICA
    # ======================================

    with st.expander("Informacion tecnica del modelo"):

        st.json(informacion)

    # ======================================
    # INFORMACION DEL ENTORNO
    # ======================================

    with st.expander("Configuracion del entorno"):

        st.write(
            "Entrenamiento habilitado:",
            ALLOW_MODEL_TRAINING,
        )

        st.write(
            "Ruta del modelo:",
            str(MODEL_PATH),
        )

        st.write(
            "Modo de funcionamiento:",
            "Entrenamiento e inferencia"
            if ALLOW_MODEL_TRAINING
            else "Solo inferencia",
        )

    st.warning(
        "El modelo fue entrenado utilizando datos "
        "sinteticos. Los resultados tienen fines "
        "academicos y demostrativos."
    )
