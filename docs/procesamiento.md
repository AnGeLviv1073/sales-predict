# Limpieza y transformación de datos

## Objetivo

Garantizar la calidad del conjunto de datos utilizado por SalesPredict mediante un proceso automatizado de importación, limpieza, validación y transformación.

## Importación

El sistema importa archivos CSV mediante Pandas y comprueba la existencia de las once columnas requeridas.

## Limpieza

El módulo realiza las siguientes operaciones:

- Eliminación de registros duplicados.
- Normalización de columnas de texto.
- Conversión de valores numéricos.
- Conversión y validación de fechas.
- Tratamiento de valores nulos.
- Imputación de precios mediante la mediana por producto.
- Eliminación de registros inválidos.
- Validación de categorías y sucursales.
- Validación de existencias de inventario.
- Ordenamiento cronológico.

## Transformaciones

Se generan diez columnas adicionales relacionadas con precios finales, ingresos, costos, ganancias, márgenes, características temporales e inventario restante.

## Archivos generados

- data/processed/ventas_limpias.csv
- data/processed/reporte_limpieza.json

## Ejecución

`python src/data_processing.py`

## Pruebas automatizadas

Se implementaron once pruebas mediante pytest para verificar la integridad, calidad y consistencia de los datos procesados.

Comando de ejecución:

`python -m pytest tests/test_data_processing.py -v`

## Consideraciones

Los registros con información crítica inválida se eliminan para evitar distorsiones en los resultados. Los precios faltantes se imputan utilizando la mediana del producto correspondiente.

Los datos procesados conservan su naturaleza sintética y están destinados exclusivamente a fines académicos.