
import pandas as pd
import pytest

from src.analytics import (
    calcular_kpis,
    filtrar_datos,
    ventas_mensuales,
    ventas_por_categoria,
    ventas_por_sucursal,
    productos_mas_vendidos,
)


@pytest.fixture
def datos():
    return pd.DataFrame({
        "id_venta": [1, 2, 3],
        "fecha": pd.to_datetime([
            "2025-01-10",
            "2025-02-15",
            "2025-02-20"
        ]),
        "producto": ["Mouse", "Playera", "Mouse"],
        "categoria": [
            "Tecnologia", "Ropa", "Tecnologia"
        ],
        "sucursal": ["Centro", "Norte", "Centro"],
        "ingresos": [1000.0, 2000.0, 3000.0],
        "unidades_vendidas": [4, 8, 12],
        "ganancia": [400.0, 800.0, 1200.0]
    })


def test_calcular_kpis(datos):
    kpis = calcular_kpis(datos)

    assert kpis["ingresos"] == 6000
    assert kpis["unidades"] == 24
    assert kpis["transacciones"] == 3
    assert kpis["ticket_promedio"] == 2000
    assert kpis["ganancia"] == 2400
    assert kpis["margen"] == 40


def test_kpis_sin_registros(datos):
    kpis = calcular_kpis(datos.iloc[0:0])

    assert kpis["ingresos"] == 0
    assert kpis["ticket_promedio"] == 0
    assert kpis["margen"] == 0


def test_filtros_combinados(datos):
    resultado = filtrar_datos(
        datos,
        "2025-02-01",
        "2025-02-28",
        ["Tecnologia"],
        ["Centro"]
    )

    assert len(resultado) == 1
    assert resultado.iloc[0]["id_venta"] == 3


def test_filtro_sin_resultados(datos):
    resultado = filtrar_datos(
        datos,
        "2025-01-01",
        "2025-12-31",
        [],
        ["Centro"]
    )

    assert resultado.empty


def test_ventas_mensuales(datos):
    resultado = ventas_mensuales(datos)

    assert len(resultado) == 2
    assert resultado["ingresos"].sum() == 6000


def test_ventas_por_categoria(datos):
    resultado = ventas_por_categoria(datos)

    assert len(resultado) == 2
    assert resultado["ingresos"].sum() == 6000


def test_ventas_por_sucursal(datos):
    resultado = ventas_por_sucursal(datos)

    assert len(resultado) == 2
    assert resultado["ingresos"].sum() == 6000


def test_productos_mas_vendidos(datos):
    resultado = productos_mas_vendidos(
        datos,
        limite=1
    )

    assert len(resultado) == 1
    assert resultado.iloc[0]["producto"] == "Mouse"
    assert resultado.iloc[0]["unidades_vendidas"] == 16
