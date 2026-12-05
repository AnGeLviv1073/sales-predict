# Generación y descarga de reportes

## Objetivo

Permitir que los usuarios de SalesPredict exporten los resultados del análisis comercial y del procesamiento de datos.

## Formatos disponibles

### CSV

Exportación de registros comerciales correspondientes a los filtros seleccionados en el dashboard.

### Excel

Reporte comercial compuesto por cinco hojas:

- Resumen de indicadores KPI.
- Detalle de ventas.
- Ventas mensuales.
- Ventas por categoría.
- Ventas por sucursal.

El archivo incluye encabezados personalizados, filtros de columnas, formatos monetarios y porcentuales.

### Datos limpios

Exportación del conjunto de datos completo después de ejecutar el proceso de limpieza y transformación.

### JSON

Reporte de calidad que contiene información sobre los datos originales y procesados.

## Implementación

El módulo src/reports.py utiliza Pandas, OpenPyXL, BytesIO y JSON.

Los reportes se generan en memoria y se entregan mediante los botones de descarga de Streamlit.

## Pruebas

Se implementaron seis pruebas automatizadas para comprobar la generación de archivos, la estructura del reporte Excel, la exactitud de los indicadores y la conservación de los filtros.

## Beneficios

La exportación permite utilizar los resultados fuera de la aplicación y facilita la elaboración de informes comerciales y la validación de los datos.