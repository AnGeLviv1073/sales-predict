
from io import BytesIO
import json

import pandas as pd
import pytest

from openpyxl import load_workbook

from src.reports import (
    generar_csv,
    generar_excel,
    generar_json,
)


@pytest.fixture
def datos():

    return pd.DataFrame({
        "id_venta": [1, 2],
        "fecha": pd.to_datetime([
            "2025-01-10",
            "2025-02-15"
        ]),
        "producto": ["Mouse", "Playera"],
        "categoria": ["Tecnologia", "Ropa"],
        "sucursal": ["Centro", "Norte"],
        "ingresos": [1000.0, 2000.0],
        "unidades_vendidas": [4, 8],
        "ganancia": [400.0, 800.0]
    })


def test_generar_csv(datos):

    contenido = generar_csv(datos)

    resultado = pd.read_csv(
        BytesIO(contenido)
    )

    assert len(resultado) == 2
    assert resultado["ingresos"].sum() == 3000


def test_generar_excel(datos):

    contenido = generar_excel(datos)

    libro = load_workbook(
        BytesIO(contenido)
    )

    assert len(libro.sheetnames) == 5

    assert libro.sheetnames == [
        "Resumen",
        "Ventas",
        "Ventas mensuales",
        "Categorias",
        "Sucursales"
    ]


def test_excel_resumen(datos):

    contenido = generar_excel(datos)

    libro = load_workbook(
        BytesIO(contenido)
    )

    resumen = libro["Resumen"]

    assert resumen["B2"].value == 3000
    assert resumen["B3"].value == 12
    assert resumen["B4"].value == 2
    assert resumen["B5"].value == 1500
    assert resumen["B6"].value == 1200
    assert resumen["B7"].value == pytest.approx(0.4)


def test_excel_datos_filtrados(datos):

    filtrado = datos[
        datos["sucursal"] == "Centro"
    ]

    contenido = generar_excel(filtrado)

    resultado = pd.read_excel(
        BytesIO(contenido),
        sheet_name="Ventas"
    )

    assert len(resultado) == 1
    assert resultado.iloc[0]["sucursal"] == "Centro"


def test_generar_json():

    reporte = {
        "registros_originales": 1530,
        "registros_procesados": 1455
    }

    contenido = generar_json(reporte)

    resultado = json.loads(
        contenido.decode("utf-8")
    )

    assert resultado == reporte


def test_csv_vacio(datos):

    contenido = generar_csv(
        datos.iloc[0:0]
    )

    resultado = pd.read_csv(
        BytesIO(contenido)
    )

    assert resultado.empty
    assert list(resultado.columns) == list(datos.columns)
