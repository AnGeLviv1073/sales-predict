
import pandas as pd


def calcular_kpis(df):
    """Calcula los seis indicadores comerciales."""

    ingresos = float(df["ingresos"].sum())
    unidades = int(df["unidades_vendidas"].sum())
    transacciones = int(df["id_venta"].nunique())
    ganancia = float(df["ganancia"].sum())

    ticket_promedio = (
        ingresos / transacciones
        if transacciones > 0
        else 0
    )

    margen = (
        ganancia / ingresos * 100
        if ingresos > 0
        else 0
    )

    return {
        "ingresos": round(ingresos, 2),
        "unidades": unidades,
        "transacciones": transacciones,
        "ticket_promedio": round(ticket_promedio, 2),
        "ganancia": round(ganancia, 2),
        "margen": round(margen, 2),
    }


def filtrar_datos(
    df,
    fecha_inicio,
    fecha_fin,
    categorias,
    sucursales
):
    """Aplica los tres filtros del dashboard."""

    resultado = df.copy()

    resultado["fecha"] = pd.to_datetime(
        resultado["fecha"]
    )

    condiciones = (
        resultado["fecha"].between(
            pd.Timestamp(fecha_inicio),
            pd.Timestamp(fecha_fin)
        )
        & resultado["categoria"].isin(categorias)
        & resultado["sucursal"].isin(sucursales)
    )

    return resultado.loc[condiciones].copy()


def ventas_mensuales(df):
    """Agrupa los ingresos por mes."""

    resultado = df.copy()

    resultado["periodo"] = (
        pd.to_datetime(resultado["fecha"])
        .dt.to_period("M")
        .astype(str)
    )

    return (
        resultado.groupby(
            "periodo",
            as_index=False
        )["ingresos"]
        .sum()
        .sort_values("periodo")
    )


def ventas_por_categoria(df):

    return (
        df.groupby(
            "categoria",
            as_index=False
        )["ingresos"]
        .sum()
        .sort_values(
            "ingresos",
            ascending=False
        )
    )


def ventas_por_sucursal(df):

    return (
        df.groupby(
            "sucursal",
            as_index=False
        )["ingresos"]
        .sum()
    )


def productos_mas_vendidos(df, limite=10):

    return (
        df.groupby(
            "producto",
            as_index=False
        )["unidades_vendidas"]
        .sum()
        .nlargest(
            limite,
            "unidades_vendidas"
        )
        .sort_values("unidades_vendidas")
    )
