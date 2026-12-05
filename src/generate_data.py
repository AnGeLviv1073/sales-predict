
from pathlib import Path

import numpy as np
import pandas as pd


# Configuracion general
SEED = 42
NUM_REGISTROS = 1500

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"

rng = np.random.default_rng(SEED)


# Catalogo: producto, categoria, precio, costo, demanda base
PRODUCTOS = [
    ("Audifonos", "Tecnologia", 450, 280, 12),
    ("Mouse", "Tecnologia", 250, 140, 15),
    ("Teclado", "Tecnologia", 650, 400, 9),
    ("Playera", "Ropa", 300, 150, 18),
    ("Pantalon", "Ropa", 550, 320, 11),
    ("Tenis", "Ropa", 1200, 750, 7),
    ("Licuadora", "Hogar", 1100, 700, 6),
    ("Cafetera", "Hogar", 950, 580, 8),
    ("Lampara", "Hogar", 350, 190, 13),
    ("Balon", "Deportes", 400, 220, 14),
    ("Mancuernas", "Deportes", 850, 500, 8),
    ("Tapete", "Deportes", 280, 140, 16),
]

SUCURSALES = {
    "Norte": 1.10,
    "Centro": 1.25,
    "Sur": 0.90,
}


def generar_datos():
    """Genera registros sinteticos de ventas."""

    registros = []
    fecha_inicial = pd.Timestamp("2025-01-01")

    for i in range(NUM_REGISTROS):

        indice = rng.integers(0, len(PRODUCTOS))

        producto, categoria, precio_base, costo_base, demanda_base = (
            PRODUCTOS[indice]
        )

        fecha = fecha_inicial + pd.Timedelta(
            days=int(rng.integers(0, 365))
        )

        sucursal = str(
            rng.choice(list(SUCURSALES.keys()))
        )

        precio = round(
            precio_base * rng.uniform(0.85, 1.15), 2
        )

        costo = round(
            costo_base * rng.uniform(0.95, 1.05), 2
        )

        promocion = int(
            rng.choice([0, 1], p=[0.65, 0.35])
        )

        if promocion == 1:
            descuento = float(
                rng.choice([0.05, 0.10, 0.15, 0.20, 0.25])
            )
        else:
            descuento = 0.0

        stock = int(rng.integers(5, 151))

        # Factores que influyen en la demanda
        factor_sucursal = SUCURSALES[sucursal]

        factor_temporada = (
            1.35 if fecha.month in [11, 12] else 1.0
        )

        factor_fin_semana = (
            1.15 if fecha.dayofweek >= 5 else 1.0
        )

        factor_promocion = (
            1.20 if promocion == 1 else 1.0
        )

        factor_descuento = 1 + descuento * 2

        factor_precio = precio_base / precio

        ruido = rng.normal(0, 1.8)

        demanda = (
            demanda_base
            * factor_sucursal
            * factor_temporada
            * factor_fin_semana
            * factor_promocion
            * factor_descuento
            * factor_precio
            + ruido
        )

        unidades = int(
            np.clip(round(demanda), 1, stock)
        )

        registros.append({
            "id_venta": 1001 + i,
            "fecha": fecha.strftime("%Y-%m-%d"),
            "producto": producto,
            "categoria": categoria,
            "sucursal": sucursal,
            "precio_unitario": precio,
            "costo_unitario": costo,
            "descuento": descuento,
            "promocion": promocion,
            "unidades_vendidas": unidades,
            "stock_disponible": stock,
        })

    return pd.DataFrame(registros)


def introducir_errores(df):
    """Introduce errores controlados para probar la limpieza."""

    df = df.copy()

    rng_errores = np.random.default_rng(SEED + 1)

    indices = rng_errores.choice(
        df.index,
        size=80,
        replace=False
    )

    # Valores nulos
    df.loc[indices[0:15], "precio_unitario"] = np.nan
    df.loc[indices[15:30], "sucursal"] = None

    # Valores invalidos
    df.loc[indices[30:40], "precio_unitario"] = -100
    df.loc[indices[40:50], "unidades_vendidas"] = -5

    # Fechas invalidas
    df.loc[indices[50:60], "fecha"] = "fecha_invalida"

    # Formatos inconsistentes
    for indice in indices[60:80]:
        categoria = df.loc[indice, "categoria"]

        df.loc[indice, "categoria"] = (
            "  " + categoria.upper() + "  "
        )

    # Agregar registros duplicados
    duplicados = df.sample(
        n=30,
        random_state=SEED
    )

    df = pd.concat(
        [df, duplicados],
        ignore_index=True
    )

    # Mezclar el orden de los registros
    df = df.sample(
        frac=1,
        random_state=SEED
    ).reset_index(drop=True)

    return df




def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    df = generar_datos()
    df = introducir_errores(df)

    ruta = RAW_DIR / "ventas_original.csv"

    df.to_csv(
        ruta,
        index=False,
        encoding="utf-8-sig"
    )

    print("=" * 50)
    print("SALESPREDICT - GENERADOR DE DATOS")
    print("=" * 50)
    print(f"Registros generados: {len(df)}")
    print(f"Columnas: {len(df.columns)}")
    print(f"Archivo generado: {ruta}")
    print("\nPrimeros cinco registros:")
    print(df.head().to_string(index=False))



if __name__ == "__main__":
    main()
