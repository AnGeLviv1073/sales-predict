# Descripción del conjunto de datos

## Nombre

Conjunto de datos sintéticos de ventas de SalesPredict.

## Procedencia

Los datos fueron generados mediante un programa desarrollado en Python utilizando las bibliotecas NumPy y Pandas. No corresponden a una empresa real ni contienen información personal.

## Características

- Registros iniciales: 1,500.
- Registros duplicados agregados: 30.
- Total de registros originales: 1,530.
- Número de columnas: 11.
- Productos: 12.
- Categorías: Tecnología, Ropa, Hogar y Deportes.
- Sucursales: Norte, Centro y Sur.
- Periodo simulado: enero a diciembre de 2025.
- Moneda: pesos mexicanos (MXN).
- Semilla de generación: 42.

## Generación de la demanda

La cantidad de unidades vendidas se genera considerando el producto, precio, descuento, promociones, sucursal, temporada, día de la semana y disponibilidad de inventario.

Se incorpora ruido estadístico para simular variaciones en el comportamiento comercial.

## Calidad de los datos

Se introducen intencionalmente registros duplicados, valores nulos, valores negativos, fechas inválidas y formatos inconsistentes para comprobar las funcionalidades de limpieza y transformación.

## Variable objetivo

La variable objetivo del módulo de aprendizaje automático será unidades_vendidas.

## Reproducibilidad

El conjunto de datos puede generarse nuevamente mediante el comando:

`python src/generate_data.py`

## Limitaciones

Los datos son sintéticos y tienen fines exclusivamente académicos. El rendimiento de los modelos entrenados no garantiza resultados equivalentes en empresas o escenarios comerciales reales.