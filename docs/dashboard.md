# Dashboard interactivo de SalesPredict

## Objetivo

Proporcionar una interfaz web para consultar y analizar datos comerciales mediante indicadores, visualizaciones y filtros interactivos.

## Tecnologías

- Python.
- Streamlit.
- Plotly.
- Pandas.
- NumPy.
- PyArrow.

## Indicadores KPI

1. Ingresos totales.
2. Unidades vendidas.
3. Número de transacciones.
4. Ticket promedio.
5. Ganancia total.
6. Margen de ganancia.

## Visualizaciones

- Línea de ingresos mensuales.
- Barras por categoría.
- Dona por sucursal.
- Dispersión de precio y unidades vendidas.
- Histograma de ingresos.
- Barras horizontales de productos más vendidos.

## Filtros interactivos

- Rango de fechas.
- Categorías.
- Sucursales.

Los filtros actualizan simultáneamente los indicadores, las gráficas y la tabla de resultados.

## Importación y calidad de datos

La aplicación permite importar archivos CSV, ejecutar la limpieza automatizada, comparar los registros originales y procesados y guardar los resultados.

## Diseño visual

Se implementó un tema oscuro personalizado mediante el archivo .streamlit/config.toml.

## Problemas encontrados y soluciones

Durante la primera ejecución del dashboard se presentó un error de incompatibilidad entre PyArrow y NumPy 1.26.4.

El error impedía mostrar las tablas de datos mediante Streamlit.

Para solucionarlo, se instaló PyArrow 18.1.0 y se especificó esta versión en requirements.txt, conservando NumPy 1.26.4.

Después de aplicar la corrección, el dashboard funcionó correctamente.

## Ejecución

`python -m streamlit run app/main.py`

URL local: http://localhost:8501

## Pruebas

Se implementaron ocho pruebas automatizadas para verificar los indicadores, filtros y agrupaciones comerciales, adicionales a las once pruebas del procesamiento de datos.

## Limitaciones

Los datos son sintéticos. Las funcionalidades de descarga de reportes, entrenamiento de modelos y predicciones se incorporarán en las siguientes etapas.