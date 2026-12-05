
import numpy as np
import pandas as pd
import pytest

from src.machine_learning import (
    preparar_datos,
    obtener_modelos,
    crear_pipeline,
    calcular_metricas,
    entrenar_modelos,
    cargar_modelo,
    VARIABLES_ENTRADA,
    OBJETIVO,
)


# ==========================================
# DATOS Y ENTRENAMIENTO DE PRUEBA
# ==========================================

@pytest.fixture(scope="module")
def datos():

    return preparar_datos()


@pytest.fixture(scope="module")
def entrenamiento(tmp_path_factory):

    directorio = tmp_path_factory.mktemp(
        "modelos_prueba"
    )

    metricas, informacion = entrenar_modelos(
        directorio=directorio
    )

    return directorio, metricas, informacion


# ==========================================
# PRUEBA 1: PREPARACION DE DATOS
# ==========================================

def test_preparacion_datos(datos):

    X, y = datos

    assert len(X) >= 200

    assert len(X) == len(y)

    assert list(X.columns) == VARIABLES_ENTRADA

    assert not X.isna().any().any()

    assert not y.isna().any()


# ==========================================
# PRUEBA 2: FUGA DE INFORMACION
# ==========================================

def test_sin_fuga_objetivo(datos):

    X, y = datos

    prohibidas = [
        OBJETIVO,
        "ingresos",
        "ganancia",
        "costo_total",
        "stock_restante",
        "margen_ganancia"
    ]

    assert not any(
        columna in X.columns
        for columna in prohibidas
    )


# ==========================================
# PRUEBA 3: ALGORITMOS DISPONIBLES
# ==========================================

def test_tres_algoritmos():

    modelos = obtener_modelos()

    assert len(modelos) == 3

    assert "Linear Regression" in modelos

    assert "Random Forest" in modelos

    assert "Gradient Boosting" in modelos


# ==========================================
# PRUEBA 4: PIPELINE
# ==========================================

def test_pipeline(datos):

    X, y = datos

    modelo = obtener_modelos()[
        "Linear Regression"
    ]

    pipeline = crear_pipeline(modelo)

    pipeline.fit(X, y)

    prediccion = pipeline.predict(
        X.head(1)
    )

    assert len(prediccion) == 1

    assert np.isfinite(prediccion[0])


# ==========================================
# PRUEBA 5: CALCULO DE METRICAS
# ==========================================

def test_metricas_perfectas():

    reales = [5, 10, 15]

    metricas = calcular_metricas(
        reales,
        reales
    )

    assert metricas["MAE"] == 0

    assert metricas["RMSE"] == 0

    assert metricas["R2"] == 1


# ==========================================
# PRUEBA 6: ENTRENAMIENTO DE MODELOS
# ==========================================

def test_entrenamiento_tres_modelos(
    entrenamiento
):

    directorio, metricas, informacion = (
        entrenamiento
    )

    assert len(metricas) == 3

    assert metricas["RMSE"].ge(0).all()

    assert metricas["MAE"].ge(0).all()

    assert np.isfinite(
        metricas[["MAE", "RMSE", "R2"]]
        .to_numpy()
    ).all()


# ==========================================
# PRUEBA 7: SELECCION AUTOMATICA
# ==========================================

def test_seleccion_automatica(
    entrenamiento
):

    directorio, metricas, informacion = (
        entrenamiento
    )

    ganador = metricas.loc[
        metricas["RMSE_CV"].idxmin(),
        "Modelo"
    ]

    assert informacion["mejor_modelo"] == ganador

    assert metricas["Seleccionado"].sum() == 1

    assert metricas.loc[
        metricas["Seleccionado"],
        "Modelo"
    ].iloc[0] == ganador


# ==========================================
# PRUEBA 8: DIVISION DE DATOS
# ==========================================

def test_division_datos(entrenamiento):

    directorio, metricas, informacion = (
        entrenamiento
    )

    total = informacion["registros_totales"]

    train = informacion[
        "registros_entrenamiento"
    ]

    test = informacion[
        "registros_prueba"
    ]

    assert train + test == total

    assert test / total == pytest.approx(
        0.20,
        abs=0.01
    )


# ==========================================
# PRUEBA 9: ARCHIVOS GENERADOS
# ==========================================

def test_archivos_generados(entrenamiento):

    directorio, metricas, informacion = (
        entrenamiento
    )

    archivos = [
        "mejor_modelo.joblib",
        "metricas_modelos.csv",
        "informacion_modelo.json",
        "predicciones_prueba.csv"
    ]

    for nombre in archivos:

        ruta = directorio / nombre

        assert ruta.exists()

        assert ruta.stat().st_size > 0


# ==========================================
# PRUEBA 10: CARGA Y PREDICCION
# ==========================================

def test_cargar_modelo_y_predecir(
    entrenamiento,
    datos
):

    directorio, metricas, informacion = (
        entrenamiento
    )

    X, y = datos

    modelo = cargar_modelo(
        directorio / "mejor_modelo.joblib"
    )

    predicciones = modelo.predict(
        X.head(5)
    )

    assert len(predicciones) == 5

    assert np.isfinite(predicciones).all()


# ==========================================
# PRUEBA 11: RESULTADOS DE PREDICCION
# ==========================================

def test_predicciones_prueba(
    entrenamiento
):

    directorio, metricas, informacion = (
        entrenamiento
    )

    df = pd.read_csv(
        directorio / "predicciones_prueba.csv"
    )

    assert len(df) == informacion[
        "registros_prueba"
    ]

    assert df["Error_absoluto"].ge(0).all()

    assert np.allclose(
        df["Error_absoluto"],
        np.abs(
            df["Real"] - df["Prediccion"]
        )
    )
