
import pandas as pd
import pytest

from src.data_processing import (
    RAW_DIR,
    procesar_datos,
    cargar_datos,
)


@pytest.fixture(scope="module")
def datos():
    ruta = RAW_DIR / "ventas_original.csv"
    return procesar_datos(ruta)


def test_minimo_registros(datos):
    _, procesado, _ = datos
    assert len(procesado) >= 200


def test_sin_duplicados(datos):
    _, procesado, _ = datos
    assert procesado.duplicated().sum() == 0
    assert procesado["id_venta"].is_unique


def test_sin_valores_nulos(datos):
    _, procesado, _ = datos
    assert procesado.isna().sum().sum() == 0


def test_precios_validos(datos):
    _, procesado, _ = datos
    assert (procesado["precio_unitario"] > 0).all()


def test_unidades_validas(datos):
    _, procesado, _ = datos
    assert (procesado["unidades_vendidas"] > 0).all()


def test_fechas_validas(datos):
    _, procesado, _ = datos
    assert pd.api.types.is_datetime64_any_dtype(
        procesado["fecha"]
    )


def test_transformaciones(datos):
    original, procesado, _ = datos

    assert len(procesado.columns) >= (
        len(original.columns) + 4
    )

    columnas = [
        "precio_final",
        "ingresos",
        "costo_total",
        "ganancia",
        "margen_ganancia",
        "anio",
        "mes",
        "dia_semana",
        "fin_semana",
        "stock_restante",
    ]

    for columna in columnas:
        assert columna in procesado.columns


def test_calculo_ganancias(datos):
    _, procesado, _ = datos

    esperado = (
        procesado["ingresos"]
        - procesado["costo_total"]
    ).round(2)

    pd.testing.assert_series_equal(
        procesado["ganancia"],
        esperado,
        check_names=False
    )


def test_stock_valido(datos):
    _, procesado, _ = datos
    assert (procesado["stock_restante"] >= 0).all()


def test_reporte_limpieza(datos):
    original, procesado, reporte = datos

    assert reporte["registros_eliminados"] == (
        len(original) - len(procesado)
    )


def test_csv_invalido(tmp_path):

    archivo = tmp_path / "invalido.csv"

    pd.DataFrame({
        "producto": ["Mouse"]
    }).to_csv(archivo, index=False)

    with pytest.raises(ValueError):
        cargar_datos(archivo)
