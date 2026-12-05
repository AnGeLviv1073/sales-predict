
from pathlib import Path
import json

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

COLUMNAS_REQUERIDAS = [
    "id_venta",
    "fecha",
    "producto",
    "categoria",
    "sucursal",
    "precio_unitario",
    "costo_unitario",
    "descuento",
    "promocion",
    "unidades_vendidas",
    "stock_disponible",
]

COLUMNAS_NUMERICAS = [
    "id_venta",
    "precio_unitario",
    "costo_unitario",
    "descuento",
    "promocion",
    "unidades_vendidas",
    "stock_disponible",
]


def cargar_datos(archivo):
    """Importa un CSV y valida sus columnas."""

    df = pd.read_csv(archivo, encoding="utf-8-sig")

    df.columns = df.columns.str.strip().str.lower()

    faltantes = [
        columna
        for columna in COLUMNAS_REQUERIDAS
        if columna not in df.columns
    ]

    if faltantes:
        raise ValueError(
            f"Faltan columnas requeridas: {faltantes}"
        )

    return df[COLUMNAS_REQUERIDAS].copy()


def diagnosticar_datos(df):
    """Genera un resumen de calidad de los datos."""

    return {
        "registros": int(len(df)),
        "columnas": int(len(df.columns)),
        "duplicados": int(df.duplicated().sum()),
        "valores_nulos": int(df.isna().sum().sum()),
        "nulos_por_columna": {
            columna: int(valor)
            for columna, valor in df.isna().sum().items()
        },
    }


def limpiar_datos(df):
    """Limpia y valida los registros de ventas."""

    df = df.copy()

    # 1. Eliminar duplicados exactos
    df = df.drop_duplicates().copy()

    # 2. Normalizar columnas de texto
    columnas_texto = [
        "producto",
        "categoria",
        "sucursal",
    ]

    for columna in columnas_texto:
        df[columna] = (
            df[columna]
            .astype("string")
            .str.strip()
            .str.title()
            .replace("", pd.NA)
        )

    # 3. Convertir formatos numericos
    for columna in COLUMNAS_NUMERICAS:
        df[columna] = pd.to_numeric(
            df[columna],
            errors="coerce"
        )

    df[COLUMNAS_NUMERICAS] = (
        df[COLUMNAS_NUMERICAS]
        .replace([np.inf, -np.inf], np.nan)
    )

    # 4. Convertir fechas
    df["fecha"] = pd.to_datetime(
        df["fecha"],
        format="%Y-%m-%d",
        errors="coerce"
    )

    # 5. Eliminar registros incompletos,
    # excepto precios que pueden imputarse
    columnas_criticas = [
        columna
        for columna in COLUMNAS_REQUERIDAS
        if columna != "precio_unitario"
    ]

    df = df.dropna(
        subset=columnas_criticas
    ).copy()

    # 6. Validar registros numericos
    condiciones = (
        (df["id_venta"] > 0)
        & (df["id_venta"] % 1 == 0)
        & (df["costo_unitario"] > 0)
        & (df["unidades_vendidas"] > 0)
        & (df["unidades_vendidas"] % 1 == 0)
        & (df["stock_disponible"] > 0)
        & (df["stock_disponible"] % 1 == 0)
        & (df["descuento"].between(0, 1, inclusive="left"))
        & (df["promocion"].isin([0, 1]))
        & (
            df["unidades_vendidas"]
            <= df["stock_disponible"]
        )
        & (
            df["precio_unitario"].isna()
            | (df["precio_unitario"] > 0)
        )
    )

    df = df.loc[condiciones].copy()

    # 7. Validar categorias y sucursales
    categorias_validas = [
        "Tecnologia",
        "Ropa",
        "Hogar",
        "Deportes",
    ]

    sucursales_validas = [
        "Norte",
        "Centro",
        "Sur",
    ]

    df = df[
        df["categoria"].isin(categorias_validas)
        & df["sucursal"].isin(sucursales_validas)
    ].copy()

    # 8. Imputar precios nulos
    # usando la mediana de cada producto
    medianas = df.groupby(
        "producto"
    )["precio_unitario"].transform("median")

    df["precio_unitario"] = (
        df["precio_unitario"]
        .fillna(medianas)
        .round(2)
    )

    # Si no existe una mediana valida,
    # eliminar el registro restante
    df = df.dropna(
        subset=["precio_unitario"]
    ).copy()

    # 9. Eliminar identificadores repetidos
    df = df.drop_duplicates(
        subset=["id_venta"],
        keep="first"
    ).copy()

    # 10. Ajustar tipos de datos
    columnas_enteras = [
        "id_venta",
        "promocion",
        "unidades_vendidas",
        "stock_disponible",
    ]

    for columna in columnas_enteras:
        df[columna] = df[columna].astype(int)

    # 11. Ordenar cronologicamente
    df = df.sort_values(
        ["fecha", "id_venta"]
    ).reset_index(drop=True)

    return df


def transformar_datos(df):
    """Genera nuevas variables comerciales."""

    df = df.copy()

    # Transformacion 1: precio con descuento
    df["precio_final"] = (
        df["precio_unitario"]
        * (1 - df["descuento"])
    ).round(2)

    # Transformacion 2: ingresos
    df["ingresos"] = (
        df["precio_final"]
        * df["unidades_vendidas"]
    ).round(2)

    # Transformacion 3: costo total
    df["costo_total"] = (
        df["costo_unitario"]
        * df["unidades_vendidas"]
    ).round(2)

    # Transformacion 4: ganancia
    df["ganancia"] = (
        df["ingresos"] - df["costo_total"]
    ).round(2)

    # Transformacion 5: margen de ganancia
    df["margen_ganancia"] = (
        df["ganancia"] / df["ingresos"] * 100
    ).round(2)

    # Transformacion 6: variables temporales
    df["anio"] = df["fecha"].dt.year
    df["mes"] = df["fecha"].dt.month
    df["dia_semana"] = df["fecha"].dt.dayofweek

    # Transformacion 7: indicador de fin de semana
    df["fin_semana"] = (
        df["dia_semana"] >= 5
    ).astype(int)

    # Transformacion 8: inventario restante
    df["stock_restante"] = (
        df["stock_disponible"]
        - df["unidades_vendidas"]
    )

    return df


def procesar_datos(archivo):
    """Ejecuta el proceso completo de procesamiento."""

    original = cargar_datos(archivo)

    diagnostico_original = diagnosticar_datos(
        original
    )

    limpio = limpiar_datos(original)

    procesado = transformar_datos(limpio)

    diagnostico_procesado = diagnosticar_datos(
        procesado
    )

    eliminados = len(original) - len(procesado)

    reporte = {
        "original": diagnostico_original,
        "procesado": diagnostico_procesado,
        "registros_eliminados": int(eliminados),
        "porcentaje_conservado": round(
            len(procesado) / len(original) * 100, 2
        ) if len(original) else 0,
    }

    return original, procesado, reporte


def guardar_resultados(df, reporte):
    """Exporta los datos limpios y el reporte."""

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    ruta_csv = (
        PROCESSED_DIR / "ventas_limpias.csv"
    )

    ruta_json = (
        PROCESSED_DIR / "reporte_limpieza.json"
    )

    df.to_csv(
        ruta_csv,
        index=False,
        encoding="utf-8-sig"
    )

    with open(
        ruta_json,
        "w",
        encoding="utf-8"
    ) as archivo:
        json.dump(
            reporte,
            archivo,
            indent=4,
            ensure_ascii=False
        )

    return ruta_csv, ruta_json


def main():

    ruta_original = (
        RAW_DIR / "ventas_original.csv"
    )

    original, procesado, reporte = (
        procesar_datos(ruta_original)
    )

    ruta_csv, ruta_json = guardar_resultados(
        procesado,
        reporte
    )

    print("=" * 60)
    print("SALESPREDICT - PROCESAMIENTO DE DATOS")
    print("=" * 60)

    print(f"Registros originales: {len(original)}")
    print(f"Registros procesados: {len(procesado)}")
    print(
        f"Registros eliminados: "
        f"{reporte['registros_eliminados']}"
    )

    print(
        f"Columnas originales: "
        f"{len(original.columns)}"
    )

    print(
        f"Columnas procesadas: "
        f"{len(procesado.columns)}"
    )

    print(
        f"Duplicados originales: "
        f"{reporte['original']['duplicados']}"
    )

    print(
        f"Duplicados finales: "
        f"{reporte['procesado']['duplicados']}"
    )

    print(
        f"Nulos originales: "
        f"{reporte['original']['valores_nulos']}"
    )

    print(
        f"Nulos finales: "
        f"{reporte['procesado']['valores_nulos']}"
    )

    print(
        f"Porcentaje conservado: "
        f"{reporte['porcentaje_conservado']}%"
    )

    print(f"\nCSV generado: {ruta_csv}")
    print(f"Reporte generado: {ruta_json}")

    print("\nPrimeros cinco registros procesados:")
    print(procesado.head().to_string(index=False))


if __name__ == "__main__":
    main()
