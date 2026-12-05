
from pathlib import Path
from datetime import datetime, timezone
import json

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

from sklearn.model_selection import (
    train_test_split,
    cross_val_score,
    KFold,
)

from sklearn.linear_model import LinearRegression

from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor,
)

from sklearn.metrics import (
    mean_absolute_error,
    root_mean_squared_error,
    r2_score,
)

from src.data_processing import (
    cargar_datos,
    limpiar_datos,
    transformar_datos,
)


# ==========================================
# CONFIGURACION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

MODELS_DIR = BASE_DIR / "models"

DATA_PATH = (
    BASE_DIR / "data" / "raw" / "ventas_original.csv"
)

MODEL_PATH = MODELS_DIR / "mejor_modelo.joblib"

METRICS_PATH = MODELS_DIR / "metricas_modelos.csv"

INFO_PATH = MODELS_DIR / "informacion_modelo.json"

PREDICTIONS_PATH = MODELS_DIR / "predicciones_prueba.csv"

SEED = 42

OBJETIVO = "unidades_vendidas"


VARIABLES_CATEGORICAS = [
    "producto",
    "categoria",
    "sucursal",
]


VARIABLES_NUMERICAS = [
    "precio_unitario",
    "costo_unitario",
    "descuento",
    "promocion",
    "stock_disponible",
    "mes",
    "dia_semana",
]


VARIABLES_ENTRADA = (
    VARIABLES_CATEGORICAS
    + VARIABLES_NUMERICAS
)


# ==========================================
# PREPARACION DE DATOS
# ==========================================

def preparar_datos(archivo=DATA_PATH):

    original = cargar_datos(archivo)

    # Evitar imputaciones calculadas antes
    # de separar entrenamiento y prueba.
    precios = pd.to_numeric(
        original["precio_unitario"],
        errors="coerce"
    )

    validos = original.loc[
        precios.notna()
        & np.isfinite(precios)
        & (precios > 0)
    ].copy()

    limpio = limpiar_datos(validos)

    df = transformar_datos(limpio)

    if len(df) < 200:

        raise ValueError(
            "Se requieren al menos 200 "
            "registros validos para entrenar."
        )

    X = df[VARIABLES_ENTRADA].copy()

    y = df[OBJETIVO].copy()

    return X, y


# ==========================================
# PREPROCESAMIENTO
# ==========================================

def crear_preprocesador():

    return ColumnTransformer(
        transformers=[
            (
                "categoricas",
                OneHotEncoder(
                    handle_unknown="ignore",
                    sparse_output=False
                ),
                VARIABLES_CATEGORICAS
            ),
            (
                "numericas",
                StandardScaler(),
                VARIABLES_NUMERICAS
            )
        ],
        remainder="drop"
    )


# ==========================================
# ALGORITMOS
# ==========================================

def obtener_modelos():

    return {
        "Linear Regression": LinearRegression(),

        "Random Forest": RandomForestRegressor(
            n_estimators=150,
            max_depth=12,
            random_state=SEED,
            n_jobs=1
        ),

        "Gradient Boosting": GradientBoostingRegressor(
            n_estimators=150,
            learning_rate=0.05,
            max_depth=3,
            random_state=SEED
        )
    }


def crear_pipeline(modelo):

    return Pipeline([
        (
            "preprocesamiento",
            crear_preprocesador()
        ),
        (
            "modelo",
            modelo
        )
    ])


# ==========================================
# METRICAS
# ==========================================

def calcular_metricas(y_real, y_pred):

    return {
        "MAE": float(
            mean_absolute_error(y_real, y_pred)
        ),
        "RMSE": float(
            root_mean_squared_error(y_real, y_pred)
        ),
        "R2": float(
            r2_score(y_real, y_pred)
        )
    }


# ==========================================
# ENTRENAMIENTO AUTOMATIZADO
# ==========================================

def entrenar_modelos(
    archivo=DATA_PATH,
    directorio=MODELS_DIR
):

    directorio = Path(directorio)

    directorio.mkdir(
        parents=True,
        exist_ok=True
    )

    X, y = preparar_datos(archivo)

    X_train, X_test, y_train, y_test = (
        train_test_split(
            X,
            y,
            test_size=0.20,
            random_state=SEED
        )
    )

    validacion = KFold(
        n_splits=5,
        shuffle=True,
        random_state=SEED
    )

    resultados = []

    modelos_entrenados = {}

    # Entrenar y comparar mediante validacion
    # cruzada utilizando solo entrenamiento.
    for nombre, algoritmo in obtener_modelos().items():

        pipeline = crear_pipeline(algoritmo)

        puntuaciones = cross_val_score(
            pipeline,
            X_train,
            y_train,
            cv=validacion,
            scoring="neg_root_mean_squared_error",
            n_jobs=1,
            error_score="raise"
        )

        rmse_cv = float(
            -puntuaciones.mean()
        )

        pipeline.fit(
            X_train,
            y_train
        )

        modelos_entrenados[nombre] = pipeline

        resultados.append({
            "Modelo": nombre,
            "RMSE_CV": rmse_cv,
            "Desviacion_CV": float(
                puntuaciones.std()
            )
        })

    # Seleccion sin consultar datos de prueba.
    mejor_nombre = min(
        resultados,
        key=lambda fila: fila["RMSE_CV"]
    )["Modelo"]

    mejor_modelo = modelos_entrenados[
        mejor_nombre
    ]

    # Evaluacion de los tres modelos
    # con el conjunto independiente de prueba.
    for fila in resultados:

        nombre = fila["Modelo"]

        modelo = modelos_entrenados[nombre]

        predicciones = modelo.predict(X_test)

        metricas = calcular_metricas(
            y_test,
            predicciones
        )

        fila.update(metricas)

        fila["Seleccionado"] = (
            nombre == mejor_nombre
        )

    tabla_metricas = (
        pd.DataFrame(resultados)
        .sort_values("RMSE_CV")
        .reset_index(drop=True)
    )

    # ======================================
    # PERSISTENCIA DEL MODELO
    # ======================================

    joblib.dump(
        mejor_modelo,
        directorio / "mejor_modelo.joblib"
    )

    tabla_metricas.to_csv(
        directorio / "metricas_modelos.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # Guardar predicciones de prueba
    # correspondientes al modelo seleccionado.
    predicciones = mejor_modelo.predict(X_test)

    tabla_predicciones = pd.DataFrame({
        "Real": y_test.to_numpy(),
        "Prediccion": predicciones,
        "Error_absoluto": np.abs(
            y_test.to_numpy() - predicciones
        )
    })

    tabla_predicciones.to_csv(
        directorio / "predicciones_prueba.csv",
        index=False,
        encoding="utf-8-sig"
    )

    metricas_mejor = calcular_metricas(
        y_test,
        predicciones
    )

    informacion = {
        "mejor_modelo": mejor_nombre,

        "variable_objetivo": OBJETIVO,

        "variables_entrada": VARIABLES_ENTRADA,

        "registros_totales": int(len(X)),

        "registros_entrenamiento": int(
            len(X_train)
        ),

        "registros_prueba": int(
            len(X_test)
        ),

        "particiones_validacion": 5,

        "criterio_seleccion": (
            "Menor RMSE de validacion cruzada"
        ),

        "metricas_prueba": metricas_mejor,

        "semilla": SEED,

        "fecha_entrenamiento": (
            datetime.now(timezone.utc).isoformat()
        ),

        "origen_datos": Path(archivo).name,

        "datos_sinteticos": True
    }

    with open(
        directorio / "informacion_modelo.json",
        "w",
        encoding="utf-8"
    ) as archivo_json:

        json.dump(
            informacion,
            archivo_json,
            indent=4,
            ensure_ascii=False
        )

    return tabla_metricas, informacion


# ==========================================
# CARGA DEL MODELO
# ==========================================

def cargar_modelo(ruta=MODEL_PATH):

    ruta = Path(ruta)

    if not ruta.exists():

        raise FileNotFoundError(
            "No existe un modelo entrenado."
        )

    # Cargar solamente archivos propios
    # y de procedencia confiable.
    return joblib.load(ruta)


# ==========================================
# EJECUCION DESDE TERMINAL
# ==========================================

def main():

    print("=" * 60)

    print("SALESPREDICT - MACHINE LEARNING")

    print("=" * 60)

    print("\nEntrenando tres algoritmos...\n")

    metricas, informacion = entrenar_modelos()

    print(
        metricas.round(4).to_string(
            index=False
        )
    )

    print("\nMejor modelo:")

    print(informacion["mejor_modelo"])

    print(
        "\nRegistros totales:",
        informacion["registros_totales"]
    )

    print(
        "Entrenamiento:",
        informacion["registros_entrenamiento"]
    )

    print(
        "Prueba:",
        informacion["registros_prueba"]
    )

    print("\nArchivos generados en:")

    print(MODELS_DIR)


if __name__ == "__main__":

    main()
