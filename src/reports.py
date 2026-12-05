
from io import BytesIO
import json

import pandas as pd

from src.analytics import (
    calcular_kpis,
    ventas_mensuales,
    ventas_por_categoria,
    ventas_por_sucursal,
)


def generar_csv(df):
    """Convierte un DataFrame en un CSV descargable."""

    return df.to_csv(
        index=False
    ).encode("utf-8-sig")


def generar_json(reporte):
    """Convierte el reporte de calidad en JSON."""

    return json.dumps(
        reporte,
        indent=4,
        ensure_ascii=False
    ).encode("utf-8")


def generar_excel(df):
    """Genera un reporte comercial con cinco hojas."""

    archivo = BytesIO()

    kpis = calcular_kpis(df)

    resumen = pd.DataFrame({
        "Indicador": [
            "Ingresos totales",
            "Unidades vendidas",
            "Transacciones",
            "Ticket promedio",
            "Ganancia total",
            "Margen de ganancia"
        ],
        "Valor": [
            kpis["ingresos"],
            kpis["unidades"],
            kpis["transacciones"],
            kpis["ticket_promedio"],
            kpis["ganancia"],
            kpis["margen"] / 100
        ]
    })

    with pd.ExcelWriter(
        archivo,
        engine="openpyxl"
    ) as writer:

        resumen.to_excel(
            writer,
            sheet_name="Resumen",
            index=False
        )

        df.to_excel(
            writer,
            sheet_name="Ventas",
            index=False
        )

        ventas_mensuales(df).to_excel(
            writer,
            sheet_name="Ventas mensuales",
            index=False
        )

        ventas_por_categoria(df).to_excel(
            writer,
            sheet_name="Categorias",
            index=False
        )

        ventas_por_sucursal(df).to_excel(
            writer,
            sheet_name="Sucursales",
            index=False
        )

        # Formato visual del archivo Excel
        from openpyxl.styles import (
            Font,
            PatternFill,
            Alignment,
        )

        from openpyxl.utils import get_column_letter

        for hoja in writer.book.worksheets:

            hoja.freeze_panes = "A2"
            hoja.auto_filter.ref = hoja.dimensions

            for celda in hoja[1]:

                celda.font = Font(
                    bold=True,
                    color="FFFFFF"
                )

                celda.fill = PatternFill(
                    fill_type="solid",
                    fgColor="0F766E"
                )

                celda.alignment = Alignment(
                    horizontal="center"
                )

            for columna in hoja.columns:

                longitud = max(
                    len(str(celda.value))
                    if celda.value is not None
                    else 0
                    for celda in columna
                )

                letra = get_column_letter(
                    columna[0].column
                )

                hoja.column_dimensions[
                    letra
                ].width = min(longitud + 4, 35)

        hoja_resumen = writer.book["Resumen"]

        for fila in [2, 5, 6]:

            hoja_resumen[
                f"B{fila}"
            ].number_format = '"$"#,##0.00'

        for fila in [3, 4]:

            hoja_resumen[
                f"B{fila}"
            ].number_format = "#,##0"

        hoja_resumen["B7"].number_format = "0.00%"

    return archivo.getvalue()
