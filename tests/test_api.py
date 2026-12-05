
import pytest

from fastapi.testclient import TestClient

import api.main as api_main

from api.main import app


# ==========================================
# CLIENTE DE PRUEBAS
# ==========================================

client = TestClient(app)


@pytest.fixture
def datos_validos():

    return {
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


# ==========================================
# PRUEBA 1: ENDPOINT PRINCIPAL
# ==========================================

def test_inicio():

    respuesta = client.get("/")

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert datos["aplicacion"] == "SalesPredict API"

    assert datos["estado"] == "activo"


# ==========================================
# PRUEBA 2: ESTADO DEL SERVICIO
# ==========================================

def test_health():

    respuesta = client.get("/health")

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert datos["status"] == "ok"

    assert datos["modelo_disponible"] is True

    assert datos["instancia"]


# ==========================================
# PRUEBA 3: INFORMACION DEL MODELO
# ==========================================

def test_informacion_modelo():

    respuesta = client.get("/model-info")

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert "mejor_modelo" in datos

    assert datos["variable_objetivo"] == (
        "unidades_vendidas"
    )


# ==========================================
# PRUEBA 4: PREDICCION VALIDA
# ==========================================

def test_prediccion_valida(datos_validos):

    respuesta = client.post(
        "/predict",
        json=datos_validos,
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["producto"] == "Mouse"

    assert resultado["modelo"]

    assert isinstance(
        resultado["unidades_predichas"],
        int,
    )


# ==========================================
# PRUEBA 5: LIMITE DE INVENTARIO
# ==========================================

def test_limite_inventario(datos_validos):

    datos_validos["stock_disponible"] = 2

    respuesta = client.post(
        "/predict",
        json=datos_validos,
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert 0 <= resultado["unidades_predichas"] <= 2

    assert resultado["stock_restante_estimado"] == (
        2 - resultado["unidades_predichas"]
    )


# ==========================================
# PRUEBA 6: STOCK AGOTADO
# ==========================================

def test_stock_agotado(datos_validos):

    datos_validos["stock_disponible"] = 0

    respuesta = client.post(
        "/predict",
        json=datos_validos,
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["unidades_predichas"] == 0

    assert resultado["ingresos_estimados"] == 0

    assert resultado["ganancia_estimada"] == 0


# ==========================================
# PRUEBA 7: CALCULOS COMERCIALES
# ==========================================

def test_calculos_comerciales(datos_validos):

    respuesta = client.post(
        "/predict",
        json=datos_validos,
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    unidades = resultado["unidades_predichas"]

    precio_final = 250 * (1 - 0.10)

    ingresos = unidades * precio_final

    costo = unidades * 140

    ganancia = ingresos - costo

    assert resultado["precio_final"] == pytest.approx(
        precio_final
    )

    assert resultado["ingresos_estimados"] == (
        pytest.approx(ingresos)
    )

    assert resultado["costo_total_estimado"] == (
        pytest.approx(costo)
    )

    assert resultado["ganancia_estimada"] == (
        pytest.approx(ganancia)
    )


# ==========================================
# PRUEBA 8: PRECIO INVALIDO
# ==========================================

def test_precio_invalido(datos_validos):

    datos_validos["precio_unitario"] = -250.0

    respuesta = client.post(
        "/predict",
        json=datos_validos,
    )

    assert respuesta.status_code == 422


# ==========================================
# PRUEBA 9: DESCUENTO INVALIDO
# ==========================================

def test_descuento_invalido(datos_validos):

    datos_validos["descuento"] = 1.50

    respuesta = client.post(
        "/predict",
        json=datos_validos,
    )

    assert respuesta.status_code == 422


# ==========================================
# PRUEBA 10: PRODUCTO INVALIDO
# ==========================================

def test_producto_invalido(datos_validos):

    datos_validos["producto"] = "Producto desconocido"

    respuesta = client.post(
        "/predict",
        json=datos_validos,
    )

    assert respuesta.status_code == 422


# ==========================================
# PRUEBA 11: CATEGORIA INCORRECTA
# ==========================================

def test_categoria_incorrecta(datos_validos):

    datos_validos["categoria"] = "Ropa"

    respuesta = client.post(
        "/predict",
        json=datos_validos,
    )

    assert respuesta.status_code == 422


# ==========================================
# PRUEBA 12: FECHA INVALIDA
# ==========================================

def test_fecha_invalida(datos_validos):

    datos_validos["mes"] = 13

    respuesta = client.post(
        "/predict",
        json=datos_validos,
    )

    assert respuesta.status_code == 422


# ==========================================
# PRUEBA 13: PROMOCION INCONSISTENTE
# ==========================================

def test_promocion_inconsistente(datos_validos):

    datos_validos["promocion"] = 0

    datos_validos["descuento"] = 0.20

    respuesta = client.post(
        "/predict",
        json=datos_validos,
    )

    assert respuesta.status_code == 422


# ==========================================
# PRUEBA 14: MODELO NO DISPONIBLE
# ==========================================

def test_modelo_no_disponible(
    datos_validos,
    monkeypatch,
    tmp_path,
):

    ruta_inexistente = (
        tmp_path / "modelo_inexistente.joblib"
    )

    monkeypatch.setattr(
        api_main,
        "MODEL_PATH",
        ruta_inexistente,
    )

    respuesta = client.post(
        "/predict",
        json=datos_validos,
    )

    assert respuesta.status_code == 503

    estado = client.get("/health")

    assert estado.status_code == 503
