
from datetime import date
import os

import requests
import streamlit as st

from src.catalog import (
    PRODUCTOS,
    SUCURSALES,
    DIAS_SEMANA,
)


# ==========================================
# CONFIGURACION DE LA API
# ==========================================

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000",
).rstrip("/")


# ==========================================
# FUNCIONES AUXILIARES
# ==========================================

def moneda(valor):

    return f"${valor:,.2f} MXN"


def consultar_api():

    try:

        respuesta = requests.get(
            f"{API_URL}/health",
            timeout=5,
        )

        respuesta.raise_for_status()

        return respuesta.json()

    except (requests.RequestException, ValueError):

        return None


def solicitar_prediccion(datos):

    respuesta = requests.post(
        f"{API_URL}/predict",
        json=datos,
        timeout=15,
    )

    respuesta.raise_for_status()

    return respuesta.json()


# ==========================================
# INTERFAZ DE PREDICCIONES
# ==========================================

def mostrar_predicciones():

    st.title("Predicciones de ventas")

    st.caption(
        "Estima las unidades vendidas mediante "
        "el modelo de Machine Learning seleccionado."
    )

    # ======================================
    # ESTADO DE LA API
    # ======================================

    estado = consultar_api()

    if estado and estado.get("status") == "ok":

        st.success(
            "API conectada correctamente."
        )

        col1, col2 = st.columns(2)

        col1.metric(
            "Modelo disponible",
            estado.get("modelo", "Desconocido"),
        )

        col2.metric(
            "Estado del servicio",
            "Activo",
        )

    else:

        st.error(
            "No se pudo conectar con la API "
            "de predicciones o el modelo no esta disponible."
        )

        st.code(
            "python -m uvicorn api.main:app "
            "--host 127.0.0.1 --port 8000",
            language="powershell",
        )

        st.caption(
            f"Direccion configurada: {API_URL}"
        )

        return

    st.divider()

    # ======================================
    # SELECCION DEL PRODUCTO
    # ======================================

    st.subheader("Configuracion de la venta")

    producto = st.selectbox(
        "Producto",
        options=list(PRODUCTOS.keys()),
        key="pred_producto",
    )

    informacion = PRODUCTOS[producto]

    categoria = informacion["categoria"]

    st.info(
        f"Categoria del producto: {categoria}"
    )

    # ======================================
    # FORMULARIO
    # ======================================

    with st.form(
        key=f"form_prediccion_{producto}"
    ):

        col1, col2 = st.columns(2)

        with col1:

            sucursal = st.selectbox(
                "Sucursal",
                options=SUCURSALES,
            )

            precio = st.number_input(
                "Precio unitario (MXN)",
                min_value=0.01,
                max_value=1000000.0,
                value=float(informacion["precio"]),
                step=10.0,
                format="%.2f",
            )

            descuento = st.slider(
                "Descuento (%)",
                min_value=0,
                max_value=90,
                value=0,
                step=5,
            )

            fecha = st.date_input(
                "Fecha de la venta",
                value=date.today(),
            )

        with col2:

            stock = st.number_input(
                "Stock disponible",
                min_value=0,
                max_value=10000,
                value=100,
                step=1,
            )

            costo = st.number_input(
                "Costo unitario (MXN)",
                min_value=0.01,
                max_value=1000000.0,
                value=float(informacion["costo"]),
                step=10.0,
                format="%.2f",
            )

            promocion = st.checkbox(
                "Promocion activa",
                value=False,
            )

            st.caption(
                "La fecha se convierte automaticamente "
                "en mes y dia de la semana."
            )

        generar = st.form_submit_button(
            "Generar prediccion",
            type="primary",
            use_container_width=True,
        )

    # ======================================
    # VALIDACION Y SOLICITUD
    # ======================================

    if generar:

        if descuento > 0 and not promocion:

            st.error(
                "Activa la promocion para aplicar "
                "un descuento."
            )

            return

        if (
            stock < 5
            or stock > 150
            or descuento > 25
            or precio < informacion["precio"] * 0.85
            or precio > informacion["precio"] * 1.15
            or costo < informacion["costo"] * 0.95
            or costo > informacion["costo"] * 1.05
        ):

            st.warning(
                "Algunos valores se encuentran fuera "
                "de los rangos utilizados para generar "
                "los datos de entrenamiento. "
                "La estimacion puede ser menos confiable."
            )

        datos = {
            "producto": producto,
            "categoria": categoria,
            "sucursal": sucursal,
            "precio_unitario": float(precio),
            "costo_unitario": float(costo),
            "descuento": float(descuento / 100),
            "promocion": int(promocion),
            "stock_disponible": int(stock),
            "mes": int(fecha.month),
            "dia_semana": int(fecha.weekday()),
        }

        try:

            with st.spinner(
                "Generando prediccion de ventas..."
            ):

                resultado = solicitar_prediccion(
                    datos
                )

        except requests.exceptions.ConnectionError:

            st.error(
                "No fue posible conectar con FastAPI."
            )

            return

        except requests.exceptions.Timeout:

            st.error(
                "La API excedio el tiempo de espera."
            )

            return

        except requests.exceptions.HTTPError as error:

            codigo = error.response.status_code

            st.error(
                f"La API devolvio un error HTTP {codigo}."
            )

            try:

                detalle = error.response.json()

                st.json(detalle)

            except ValueError:

                pass

            return

        except (requests.RequestException, ValueError):

            st.error(
                "No fue posible obtener una respuesta "
                "valida de la API."
            )

            return

        # ==================================
        # RESULTADOS DE LA PREDICCION
        # ==================================

        st.divider()

        st.subheader("Resultados de la prediccion")

        st.success(
            "Prediccion generada correctamente."
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Unidades estimadas",
            resultado["unidades_predichas"],
        )

        col2.metric(
            "Ingresos estimados",
            moneda(resultado["ingresos_estimados"]),
        )

        col3.metric(
            "Ganancia estimada",
            moneda(resultado["ganancia_estimada"]),
        )

        col4, col5, col6 = st.columns(3)

        col4.metric(
            "Stock restante",
            resultado["stock_restante_estimado"],
        )

        col5.metric(
            "Precio final",
            moneda(resultado["precio_final"]),
        )

        col6.metric(
            "Costo total estimado",
            moneda(resultado["costo_total_estimado"]),
        )

        # ==================================
        # VISUALIZACION DE INVENTARIO
        # ==================================

        st.subheader("Utilizacion del inventario")

        porcentaje = (
            resultado["unidades_predichas"] / stock
            if stock > 0
            else 0.0
        )

        st.progress(
            float(porcentaje)
        )

        st.caption(
            f"Venta estimada de "
            f"{resultado['unidades_predichas']} "
            f"de {stock} unidades disponibles "
            f"({porcentaje:.1%})."
        )

        # ==================================
        # RESUMEN TECNICO
        # ==================================

        st.subheader("Resumen de la operacion")

        st.write(
            f"**Producto:** {producto}"
        )

        st.write(
            f"**Sucursal:** {sucursal}"
        )

        st.write(
            f"**Fecha:** {fecha.strftime('%d/%m/%Y')}"
        )

        st.write(
            f"**Dia:** {DIAS_SEMANA[fecha.weekday()]}"
        )

        st.write(
            f"**Modelo utilizado:** {resultado['modelo']}"
        )

        st.write(
            f"**Prediccion original:** "
            f"{resultado['prediccion_original']:.4f}"
        )

        st.caption(
            f"Instancia del backend: "
            f"{resultado['instancia']}"
        )

        with st.expander(
            "Consultar solicitud enviada a la API"
        ):

            st.json(datos)

        with st.expander(
            "Consultar respuesta de la API"
        ):

            st.json(resultado)

    st.divider()

    st.info(
        "Las predicciones son estimaciones basadas "
        "en datos sinteticos. No representan una "
        "garantia de ventas futuras."
    )
