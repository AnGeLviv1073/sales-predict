
import os
import subprocess
import time

from pathlib import Path

import pytest
import requests


# ==========================================
# CONFIGURACION GENERAL
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

API_URL = os.getenv(
    "DOCKER_API_URL",
    "http://127.0.0.1:8000",
).rstrip("/")


pytestmark = pytest.mark.skipif(
    os.getenv("RUN_SCALING_TESTS") != "1",
    reason=(
        "Las pruebas requieren infraestructura "
        "Docker escalada."
    ),
)


# ==========================================
# DATOS DE PRUEBA
# ==========================================

DATOS_PREDICCION = {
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
# FUNCIONES AUXILIARES
# ==========================================

def ejecutar_docker(*argumentos):
    """
    Ejecuta un comando Docker y devuelve
    su salida como texto.
    """

    resultado = subprocess.run(
        ["docker", *argumentos],
        cwd=BASE_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=90,
    )

    if resultado.returncode != 0:
        raise RuntimeError(
            "Error ejecutando Docker:\n"
            f"Comando: docker {' '.join(argumentos)}\n"
            f"Salida: {resultado.stdout}\n"
            f"Error: {resultado.stderr}"
        )

    return resultado.stdout.strip()


def obtener_replicas():
    """
    Obtiene los identificadores de las
    replicas activas del servicio api.
    """

    resultado = ejecutar_docker(
        "compose",
        "ps",
        "--status",
        "running",
        "-q",
        "api",
    )

    return [
        linea.strip()
        for linea in resultado.splitlines()
        if linea.strip()
    ]


def obtener_hostname(contenedor):
    """
    Obtiene el hostname de un contenedor.
    """

    return ejecutar_docker(
        "inspect",
        "--format",
        "{{.Config.Hostname}}",
        contenedor,
    )


def consultar_health():
    """
    Consulta la salud de FastAPI
    mediante el balanceador Nginx.
    """

    respuesta = requests.get(
        f"{API_URL}/health",
        timeout=20,
    )

    respuesta.raise_for_status()

    datos = respuesta.json()

    assert datos["status"] == "ok"
    assert datos["modelo_disponible"] is True
    assert datos["instancia"]

    return datos


def solicitar_prediccion():
    """
    Solicita una prediccion mediante Nginx.
    """

    respuesta = requests.post(
        f"{API_URL}/predict",
        json=DATOS_PREDICCION,
        timeout=20,
    )

    respuesta.raise_for_status()

    return respuesta.json()


def esperar_salud(contenedor, timeout=120):
    """
    Espera hasta que un contenedor
    alcance el estado healthy.
    """

    limite = time.monotonic() + timeout

    ultimo_estado = "desconocido"

    while time.monotonic() < limite:

        ultimo_estado = ejecutar_docker(
            "inspect",
            "--format",
            "{{.State.Health.Status}}",
            contenedor,
        )

        if ultimo_estado == "healthy":
            return

        time.sleep(3)

    pytest.fail(
        f"El contenedor {contenedor} "
        "no alcanzo el estado healthy. "
        f"Ultimo estado: {ultimo_estado}"
    )


def esperar_instancias(esperadas, timeout=90):
    """
    Espera hasta que Nginx distribuya
    solicitudes entre las instancias esperadas.
    """

    limite = time.monotonic() + timeout

    esperadas = set(esperadas)

    observadas = set()

    ultimo_error = None

    while time.monotonic() < limite:

        observadas = set()

        try:

            for _ in range(8):

                restante = limite - time.monotonic()

                if restante <= 0:
                    break

                respuesta = requests.get(
                    f"{API_URL}/health",
                    timeout=min(10, restante),
                )

                respuesta.raise_for_status()

                datos = respuesta.json()

                assert datos["status"] == "ok"
                assert datos["modelo_disponible"] is True

                observadas.add(
                    datos["instancia"]
                )

            if observadas == esperadas:
                return observadas

        except requests.RequestException as error:

            ultimo_error = str(error)

        restante = limite - time.monotonic()

        if restante > 0:
            time.sleep(min(3, restante))

    pytest.fail(
        "El balanceador no detecto las "
        "instancias esperadas.\n"
        f"Esperadas: {esperadas}\n"
        f"Observadas: {observadas}\n"
        f"Ultimo error HTTP: {ultimo_error}"
    )


# ==========================================
# PRUEBA 1
# EXISTENCIA DE DOS REPLICAS
# ==========================================

def test_dos_replicas_activas():

    replicas = obtener_replicas()

    assert len(replicas) == 2, (
        "Deben existir dos replicas activas."
    )

    assert len(set(replicas)) == 2

    for replica in replicas:

        esperar_salud(replica)

    print(
        "\nDos replicas activas y saludables."
    )


# ==========================================
# PRUEBA 2
# DISPONIBILIDAD DE NGINX
# ==========================================

def test_nginx_health():

    respuesta = requests.get(
        f"{API_URL}/nginx-health",
        timeout=10,
    )

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert datos["status"] == "ok"

    assert datos["service"] == "nginx"

    print(
        "\nNginx disponible correctamente."
    )


# ==========================================
# PRUEBA 3
# DISTRIBUCION DE SOLICITUDES
# ==========================================

def test_distribucion_solicitudes():

    replicas = obtener_replicas()

    assert len(replicas) == 2

    hostnames = {
        obtener_hostname(replica)
        for replica in replicas
    }

    esperar_instancias(hostnames)

    distribucion = {
        hostname: 0
        for hostname in hostnames
    }

    for _ in range(20):

        respuesta = consultar_health()

        instancia = respuesta["instancia"]

        assert instancia in hostnames

        distribucion[instancia] += 1

    assert all(
        cantidad > 0
        for cantidad in distribucion.values()
    )

    assert sum(distribucion.values()) == 20

    print("\nDistribucion de solicitudes:")

    for instancia, cantidad in distribucion.items():

        print(
            f"{instancia}: "
            f"{cantidad} solicitudes"
        )


# ==========================================
# PRUEBA 4
# CONSISTENCIA DE PREDICCIONES
# ==========================================

def test_predicciones_consistentes():

    replicas = obtener_replicas()

    assert len(replicas) == 2

    hostnames = {
        obtener_hostname(replica)
        for replica in replicas
    }

    esperar_instancias(hostnames)

    resultados = [
        solicitar_prediccion()
        for _ in range(12)
    ]

    instancias = {
        resultado["instancia"]
        for resultado in resultados
    }

    assert instancias == hostnames

    primero = resultados[0]

    campos_numericos = [
        "prediccion_original",
        "precio_final",
        "ingresos_estimados",
        "costo_total_estimado",
        "ganancia_estimada",
    ]

    for resultado in resultados:

        assert resultado["modelo"] == (
            primero["modelo"]
        )

        assert resultado["producto"] == (
            DATOS_PREDICCION["producto"]
        )

        assert resultado["unidades_predichas"] == (
            primero["unidades_predichas"]
        )

        assert resultado["stock_restante_estimado"] == (
            primero["stock_restante_estimado"]
        )

        assert (
            0 <= resultado["unidades_predichas"]
            <= DATOS_PREDICCION["stock_disponible"]
        )

        for campo in campos_numericos:

            assert resultado[campo] == (
                pytest.approx(primero[campo])
            )

    print(
        "\nPredicciones consistentes "
        "entre ambas replicas."
    )

    print(
        "Unidades predichas:",
        primero["unidades_predichas"],
    )

    print(
        "Modelo:",
        primero["modelo"],
    )


# ==========================================
# PRUEBA 5
# IDENTIFICACION DEL BACKEND
# ==========================================

def test_header_backend():

    respuesta = requests.get(
        f"{API_URL}/health",
        timeout=20,
    )

    assert respuesta.status_code == 200

    assert "X-Backend-Address" in respuesta.headers

    direccion = respuesta.headers[
        "X-Backend-Address"
    ]

    assert direccion.strip()

    print(
        "\nDireccion del backend:",
        direccion,
    )


# ==========================================
# PRUEBA 6
# MODELO COMPARTIDO
# ==========================================

def test_modelo_compartido():

    replicas = obtener_replicas()

    assert len(replicas) == 2

    codigo = (
        "import hashlib; "
        "from pathlib import Path; "
        "p = Path('/app/models/mejor_modelo.joblib'); "
        "assert p.is_file(); "
        "assert p.stat().st_size > 0; "
        "print(hashlib.sha256("
        "p.read_bytes()).hexdigest())"
    )

    hashes = [
        ejecutar_docker(
            "exec",
            replica,
            "python",
            "-c",
            codigo,
        )
        for replica in replicas
    ]

    assert len(set(hashes)) == 1, (
        "Las replicas tienen modelos diferentes."
    )

    assert len(hashes[0]) == 64

    print("\nSHA-256 del modelo compartido:")

    print(hashes[0])


# ==========================================
# PRUEBA 7
# COMUNICACION FRONTEND - NGINX
# ==========================================

def test_frontend_utiliza_proxy():

    codigo = (
        "import os, requests; "
        "url = os.environ['API_URL']; "
        "assert url == 'http://proxy:8000'; "
        "r = requests.get("
        "url + '/health', timeout=20); "
        "r.raise_for_status(); "
        "assert r.headers.get('X-Backend-Address'); "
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

    print(
        "\nFrontend conectado correctamente "
        "mediante Nginx."
    )


# ==========================================
# PRUEBA 8
# FALLO Y RECUPERACION DE UNA REPLICA
# ==========================================

def test_fallo_y_recuperacion():

    replicas = obtener_replicas()

    assert len(replicas) == 2

    replica_detenida = replicas[0]

    replica_activa = replicas[1]

    hostname_activo = obtener_hostname(
        replica_activa
    )

    hostnames = {
        obtener_hostname(replica)
        for replica in replicas
    }

    esperar_instancias(hostnames)

    prediccion_inicial = solicitar_prediccion()

    try:

        # ----------------------------------
        # SIMULAR FALLO
        # ----------------------------------

        print(
            "\nDeteniendo replica:",
            replica_detenida[:12],
        )

        ejecutar_docker(
            "stop",
            replica_detenida,
        )

        assert len(obtener_replicas()) == 1

        # ----------------------------------
        # ESPERAR ACTUALIZACION DE NGINX
        # ----------------------------------

        esperar_instancias(
            {hostname_activo}
        )

        # ----------------------------------
        # VERIFICAR CONTINUIDAD DEL SERVICIO
        # ----------------------------------

        for _ in range(10):

            respuesta = consultar_health()

            assert respuesta["status"] == "ok"

            assert respuesta["instancia"] == (
                hostname_activo
            )

        print(
            "10 solicitudes exitosas "
            "con una sola replica."
        )

        # ----------------------------------
        # VERIFICAR PREDICCION DURANTE FALLO
        # ----------------------------------

        prediccion = solicitar_prediccion()

        assert prediccion["instancia"] == (
            hostname_activo
        )

        assert prediccion["unidades_predichas"] == (
            prediccion_inicial["unidades_predichas"]
        )

        assert prediccion["modelo"] == (
            prediccion_inicial["modelo"]
        )

        print(
            "Prediccion exitosa durante el fallo."
        )

    finally:

        # ----------------------------------
        # RECUPERAR LA REPLICA
        # ----------------------------------

        print(
            "\nRecuperando replica:",
            replica_detenida[:12],
        )

        ejecutar_docker(
            "start",
            replica_detenida,
        )

        esperar_salud(
            replica_detenida
        )

        esperar_instancias(
            hostnames
        )

    # --------------------------------------
    # VERIFICAR RECUPERACION COMPLETA
    # --------------------------------------

    assert len(obtener_replicas()) == 2

    print(
        "Dos replicas recuperadas correctamente."
    )
