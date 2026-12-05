
from pathlib import Path
import json
import logging
import socket

import numpy as np
import pandas as pd

from fastapi import FastAPI, HTTPException
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

from src.catalog import (
    PRODUCTOS,
    SUCURSALES,
)

from src.machine_learning import (
    cargar_modelo,
    VARIABLES_ENTRADA,
)


# ==========================================
# CONFIGURACION GENERAL
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_PATH = (
    BASE_DIR / "models" / "mejor_modelo.joblib"
)

INFO_PATH = (
    BASE_DIR / "models" / "informacion_modelo.json"
)

INSTANCIA = socket.gethostname()

logger = logging.getLogger(__name__)


app = FastAPI(
    title="SalesPredict API",
    description=(
        "API REST para la prediccion de unidades "
        "vendidas mediante Machine Learning."
    ),
    version="1.0.0",
)


# ==========================================
# ESQUEMA DE ENTRADA
# ==========================================

class DatosPrediccion(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        allow_inf_nan=False,
        json_schema_extra={
            "examples": [
                {
                    "producto": "Mouse",
                    "categoria": "Tecnologia",
                    "sucursal": "Centro",
                    "precio_unitario": 250.0,
                    "costo_unitario": 140.0,
                    "descuento": 0.10,
                    "promocion": 1,
                    "stock_disponible": 100,
                    "mes": 12,
                    "dia_semana": 5,
                }
            ]
        },
    )

    producto: str

    categoria: str

    sucursal: str

    precio_unitario: float = Field(gt=0)

    costo_unitario: float = Field(gt=0)

    descuento: float = Field(ge=0, lt=1)

    promocion: int = Field(ge=0, le=1)

    stock_disponible: int = Field(ge=0)

    mes: int = Field(ge=1, le=12)

    dia_semana: int = Field(ge=0, le=6)


    @model_validator(mode="after")
    def validar_catalogo(self):

        if self.producto not in PRODUCTOS:

            raise ValueError(
                "El producto no pertenece al catalogo."
            )

        categoria_correcta = PRODUCTOS[
            self.producto
        ]["categoria"]

        if self.categoria != categoria_correcta:

            raise ValueError(
                "La categoria no corresponde al producto."
            )

        if self.sucursal not in SUCURSALES:

            raise ValueError(
                "La sucursal no es valida."
            )

        if self.promocion == 0 and self.descuento > 0:

            raise ValueError(
                "No puede existir descuento sin promocion."
            )

        return self


# ==========================================
# ESQUEMA DE RESPUESTA
# ==========================================

class ResultadoPrediccion(BaseModel):

    modelo: str

    producto: str

    categoria: str

    sucursal: str

    prediccion_original: float

    unidades_predichas: int

    stock_disponible: int

    stock_restante_estimado: int

    precio_final: float

    ingresos_estimados: float

    costo_total_estimado: float

    ganancia_estimada: float

    instancia: str


# ==========================================
# CARGA DEL MODELO
# ==========================================

def obtener_modelo():

    if not MODEL_PATH.is_file():

        raise HTTPException(
            status_code=503,
            detail="El modelo entrenado no esta disponible.",
        )

    if not INFO_PATH.is_file():

        raise HTTPException(
            status_code=503,
            detail="La informacion del modelo no esta disponible.",
        )

    try:

        modelo = cargar_modelo(MODEL_PATH)

        with open(
            INFO_PATH,
            "r",
            encoding="utf-8",
        ) as archivo:

            informacion = json.load(archivo)

        nombre_modelo = informacion["mejor_modelo"]

        return modelo, nombre_modelo

    except Exception:

        logger.exception(
            "No fue posible cargar el modelo."
        )

        raise HTTPException(
            status_code=503,
            detail="No fue posible cargar el modelo entrenado.",
        )


# ==========================================
# ENDPOINT PRINCIPAL
# ==========================================

@app.get("/")
def inicio():

    return {
        "aplicacion": "SalesPredict API",
        "version": "1.0.0",
        "estado": "activo",
        "documentacion": "/docs",
        "instancia": INSTANCIA,
    }


# ==========================================
# ENDPOINT DE SALUD
# ==========================================

@app.get("/health")
def health():

    _, nombre_modelo = obtener_modelo()

    return {
        "status": "ok",
        "modelo_disponible": True,
        "modelo": nombre_modelo,
        "instancia": INSTANCIA,
    }


# ==========================================
# ENDPOINT DE INFORMACION
# ==========================================

@app.get("/model-info")
def informacion_modelo():

    if not INFO_PATH.is_file():

        raise HTTPException(
            status_code=503,
            detail="Informacion del modelo no disponible.",
        )

    try:

        with open(
            INFO_PATH,
            "r",
            encoding="utf-8",
        ) as archivo:

            return json.load(archivo)

    except Exception:

        logger.exception(
            "Error al consultar informacion del modelo."
        )

        raise HTTPException(
            status_code=503,
            detail="No se pudo consultar la informacion.",
        )


# ==========================================
# ENDPOINT DE PREDICCION
# ==========================================

@app.post(
    "/predict",
    response_model=ResultadoPrediccion,
)
def predecir(datos: DatosPrediccion):

    modelo, nombre_modelo = obtener_modelo()

    try:

        entrada = pd.DataFrame(
            [datos.model_dump()],
            columns=VARIABLES_ENTRADA,
        )

        prediccion = float(
            modelo.predict(entrada)[0]
        )

        if not np.isfinite(prediccion):

            raise ValueError(
                "La prediccion no es finita."
            )

        # La cantidad comercial debe ser entera.
        # No puede ser negativa ni superar el stock.

        unidades = int(
            np.clip(
                round(prediccion),
                0,
                datos.stock_disponible,
            )
        )

        stock_restante = (
            datos.stock_disponible - unidades
        )

        precio_final = (
            datos.precio_unitario
            * (1 - datos.descuento)
        )

        ingresos = unidades * precio_final

        costo_total = (
            unidades * datos.costo_unitario
        )

        ganancia = ingresos - costo_total

        return ResultadoPrediccion(
            modelo=nombre_modelo,
            producto=datos.producto,
            categoria=datos.categoria,
            sucursal=datos.sucursal,
            prediccion_original=round(prediccion, 4),
            unidades_predichas=unidades,
            stock_disponible=datos.stock_disponible,
            stock_restante_estimado=stock_restante,
            precio_final=round(precio_final, 2),
            ingresos_estimados=round(ingresos, 2),
            costo_total_estimado=round(costo_total, 2),
            ganancia_estimada=round(ganancia, 2),
            instancia=INSTANCIA,
        )

    except Exception:

        logger.exception(
            "Error durante la prediccion."
        )

        raise HTTPException(
            status_code=500,
            detail="No fue posible generar la prediccion.",
        )
