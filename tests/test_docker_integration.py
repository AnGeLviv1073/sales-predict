
import os
import subprocess

import pytest
import requests


# ==========================================
# CONFIGURACION
# ==========================================

API_URL = os.getenv(
    "DOCKER_API_URL",
    "http://127.0.0.1:8000",
).rstrip("/")

FRONTEND_URL = os.getenv(
    "DOCKER_FRONTEND_URL",
    "http://127.0.0.1:8501",
).rstrip("/")


pytestmark = pytest.mark.skipif(
    os.getenv("RUN_DOCKER_TESTS") != "1",
    reason="Requiere Docker Compose en ejecucion.",
)


# ==========================================
# FUNCIONES AUXILIARES
# ==========================================

def ejecutar_docker(*argumentos):

    resultado = subprocess.run(
        ["docker", *argumentos],
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )

    return resultado.stdout.strip()


# ==========================================
# PRUEBA 1: SALUD DEL FRONTEND
# ==========================================

def test_docker_frontend_health():

    respuesta = requests.get(
        f"{FRONTEND_URL}/_stcore/health",
        timeout=10,
    )

    assert respuesta.status_code == 200

    assert respuesta.text.strip().lower() == "ok"


# ==========================================
# PRUEBA 2: SALUD DEL BACKEND
# ==========================================

def test_docker_api_health():

    respuesta = requests.get(
        f"{API_URL}/health",
        timeout=10,
    )

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert datos["status"] == "ok"

    assert datos["modelo_disponible"] is True


# ==========================================
# PRUEBA 3: DOCUMENTACION OPENAPI
# ==========================================

def test_docker_openapi():

    respuesta = requests.get(
        f"{API_URL}/openapi.json",
        timeout=10,
    )

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert "/predict" in datos["paths"]

    assert "post" in datos["paths"]["/predict"]


# ==========================================
# PRUEBA 4: PREDICCION REAL
# ==========================================

def test_docker_prediccion():

    datos = {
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

    respuesta = requests.post(
        f"{API_URL}/predict",
        json=datos,
        timeout=15,
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert 0 <= resultado["unidades_predichas"] <= 100

    assert resultado["instancia"]

    assert resultado["precio_final"] == pytest.approx(
        225.0
    )


# ==========================================
# PRUEBA 5: RED INTERNA
# ==========================================


def test_docker_red_interna():

    codigo = (
        "import os, requests; "
        "url = os.environ['API_URL']; "
        "assert url == 'http://proxy:8000'; "
        "r = requests.get("
        "url + '/health', timeout=20); "
        "r.raise_for_status(); "
        "print(r.json()['status'])"
    )

    resultado = ejecutar_docker(
        "compose",
        "exec",
        "-T",
        "frontend",
        "python",
        "-c",
        codigo,
    )

    assert resultado == "ok"


# ==========================================
# PRUEBA 6: VOLUMEN DE DATOS
# ==========================================

def test_docker_volumen_datos():

    resultado = ejecutar_docker(
        "volume",
        "inspect",
        "salespredict_data",
        "--format",
        "{{.Name}}",
    )

    assert resultado == "salespredict_data"


# ==========================================
# PRUEBA 7: VOLUMEN DE MODELOS
# ==========================================

def test_docker_volumen_modelos():

    resultado = ejecutar_docker(
        "volume",
        "inspect",
        "salespredict_models",
        "--format",
        "{{.Name}}",
    )

    assert resultado == "salespredict_models"


# ==========================================
# PRUEBA 8: MODELO DE SOLO LECTURA
# ==========================================

def test_docker_modelo_solo_lectura():

    codigo = (
        "import os; "
        "assert os.statvfs('/app/models').f_flag "
        "& os.ST_RDONLY; "
        "print('solo-lectura')"
    )

    resultado = ejecutar_docker(
        "compose",
        "exec",
        "-T",
        "api",
        "python",
        "-c",
        codigo,
    )

    assert resultado == "solo-lectura"
