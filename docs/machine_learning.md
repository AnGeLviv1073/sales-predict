# Módulo de Machine Learning de SalesPredict

## 1. Introducción

SalesPredict incorpora un módulo de aprendizaje automático que permite estimar las unidades vendidas de un producto utilizando diferentes condiciones comerciales.

El sistema implementa un proceso automatizado de preparación de datos, entrenamiento, evaluación, comparación y selección de modelos de regresión supervisada.

## 2. Objetivo

Desarrollar un modelo predictivo capaz de estimar las unidades vendidas utilizando variables comerciales disponibles antes de realizar una venta.

## 3. Tecnologías utilizadas

- Python 3.11.
- Pandas.
- NumPy.
- Scikit-learn.
- Joblib.
- Streamlit.
- Plotly.
- Pytest.

## 4. Algoritmos implementados

### Linear Regression

Modelo de regresión que establece relaciones lineales entre las variables predictoras y la variable objetivo.

### Random Forest Regressor

Algoritmo que combina múltiples árboles de decisión para generar predicciones y representar relaciones no lineales.

Se configuró con 150 árboles, profundidad máxima de 12 y semilla aleatoria de 42.

### Gradient Boosting Regressor

Algoritmo que construye árboles de decisión secuencialmente para reducir los errores de predicción.

Se configuró con 150 estimadores, tasa de aprendizaje de 0.05, profundidad máxima de 3 y semilla aleatoria de 42.

## 5. Variables utilizadas

### Variable objetivo

- unidades_vendidas

### Variables predictoras categóricas

- producto
- categoria
- sucursal

### Variables predictoras numéricas

- precio_unitario
- costo_unitario
- descuento
- promocion
- stock_disponible
- mes
- dia_semana

Se excluyeron las variables derivadas de las unidades vendidas, como ingresos, ganancias y stock restante, para evitar fugas de información.

## 6. Preparación de datos

El entrenamiento utiliza el conjunto de datos original de ventas del proyecto, denominado ventas_original.csv.

Se descartan los registros con precios ausentes o inválidos antes de aplicar la limpieza, evitando utilizar imputaciones calculadas a partir del conjunto completo de datos.

Las variables categóricas se transforman mediante OneHotEncoder y las variables numéricas mediante StandardScaler.

El preprocesamiento se integra en un Pipeline de Scikit-learn, permitiendo aplicar las mismas transformaciones durante el entrenamiento y las predicciones.

Después del procesamiento se obtuvieron 1,440 registros válidos para Machine Learning.

## 7. Metodología de entrenamiento

- División de datos: 80% entrenamiento y 20% prueba.
- Registros totales: 1,440.
- Registros de entrenamiento: 1,152.
- Registros de prueba: 288.
- Semilla aleatoria: 42.
- Validación cruzada: cinco particiones.
- Criterio de selección: menor RMSE promedio de validación cruzada.

Los tres modelos se entrenan y comparan automáticamente.

El conjunto de prueba se utiliza para evaluar los modelos después de realizar la selección mediante validación cruzada.

## 8. Métricas de evaluación

- MAE: error absoluto medio.
- RMSE: raíz del error cuadrático medio.
- R²: coeficiente de determinación.
- RMSE_CV: error promedio de validación cruzada.
- Desviacion_CV: desviación estándar de los errores de validación.

## 9. Resultados experimentales

Los resultados reales del entrenamiento se almacenan en models/metricas_modelos.csv.

| Algoritmo | RMSE CV | Desviación CV | MAE | RMSE | R² |
|---|---:|---:|---:|---:|---:|
| Gradient Boosting | 2.4863 | 0.1136 | 1.8327 | 2.4546 | 0.8995 |
| Random Forest | 2.7789 | 0.2066 | 2.0813 | 2.8421 | 0.8652 |
| Linear Regression | 4.0039 | 0.3022 | 2.9099 | 4.0561 | 0.7255 |

### Modelo seleccionado

El algoritmo Gradient Boosting fue seleccionado automáticamente debido a que obtuvo el menor RMSE promedio de validación cruzada, con un valor de 2.4863.

Además, presentó los mejores resultados en todas las métricas evaluadas.

### Interpretación de resultados

El modelo seleccionado obtuvo un MAE de 1.8327 unidades, lo que indica que sus predicciones presentan una desviación absoluta promedio de aproximadamente 1.83 unidades respecto a los valores observados.

El RMSE obtenido en el conjunto de prueba fue de 2.4546 unidades.

El coeficiente de determinación R² fue de 0.8995, lo que representa aproximadamente el 89.95% de la variabilidad explicada en el conjunto de prueba respecto a la referencia basada en la media.

Gradient Boosting también presentó la menor desviación estándar durante la validación cruzada, con un valor de 0.1136, mostrando mayor consistencia entre las particiones evaluadas.

### Comparación del rendimiento

Respecto a Random Forest, Gradient Boosting redujo el RMSE de validación cruzada aproximadamente un 10.53%.

Respecto a Linear Regression, la reducción del RMSE de validación cruzada fue aproximadamente del 37.90%.

La similitud entre los errores de validación cruzada y prueba proporciona evidencia favorable sobre la generalización del modelo dentro de la distribución sintética evaluada.

## 10. Persistencia del modelo

El modelo seleccionado se almacena mediante Joblib, incluyendo el preprocesador y el algoritmo entrenado.

Archivos generados:

- models/mejor_modelo.joblib
- models/metricas_modelos.csv
- models/informacion_modelo.json
- models/predicciones_prueba.csv

El archivo informacion_modelo.json conserva los parámetros de entrenamiento, el algoritmo seleccionado, la distribución de los datos y las métricas obtenidas.

## 11. Interfaz gráfica

La interfaz de Machine Learning permite:

- Ejecutar el entrenamiento.
- Comparar los tres algoritmos.
- Consultar las métricas de evaluación.
- Identificar el modelo seleccionado.
- Visualizar los errores de validación cruzada.
- Comparar MAE, RMSE y R².
- Visualizar valores reales contra predicciones.
- Descargar las métricas.
- Descargar el modelo entrenado.
- Consultar información técnica del entrenamiento.

## 12. Pruebas automatizadas

Se implementaron once pruebas automatizadas específicas para Machine Learning.

Estas pruebas validan la preparación de datos, exclusión de variables derivadas del objetivo, entrenamiento, cálculo de métricas, selección automática, persistencia y generación de predicciones.

Resultados acumulados:

| Módulo | Pruebas exitosas |
|---|---:|
| Procesamiento de datos | 11 |
| Análisis comercial | 8 |
| Generación de reportes | 6 |
| Machine Learning | 11 |
| Total | 36 |

## 13. Instrucciones de ejecución

Entrenamiento desde la terminal:

`python -m src.machine_learning`

Ejecución de la interfaz:

`python -m streamlit run app/main.py`

Ejecución de pruebas:

`python -m pytest tests/ -v`

## 14. Limitaciones

El conjunto de datos utilizado es sintético, por lo que las métricas obtenidas no garantizan el mismo rendimiento con datos comerciales reales.

La división aleatoria de entrenamiento y prueba evalúa registros de una distribución similar, pero no demuestra la capacidad de pronosticar ventas de períodos futuros.

El modelo estima unidades vendidas bajo determinadas condiciones comerciales y no constituye un modelo de pronóstico de series temporales.

Las pruebas automatizadas verifican el funcionamiento técnico del sistema, pero no sustituyen la validación con datos reales.

## 15. Conclusión

La implementación del módulo de Machine Learning permitió automatizar el entrenamiento, evaluación y selección de tres algoritmos de regresión supervisada.

Gradient Boosting presentó el mejor rendimiento experimental, obteniendo un error absoluto medio de 1.8327 unidades, un RMSE de 2.4546 y un coeficiente de determinación de 0.8995.

Los resultados muestran que el modelo es capaz de representar las relaciones presentes en el conjunto de datos sintético utilizado.

La persistencia del modelo mediante Joblib permite reutilizarlo sin necesidad de ejecutar nuevamente el entrenamiento para cada predicción.

Este módulo constituye la base para la implementación de una API de predicciones mediante FastAPI y su integración con la interfaz de SalesPredict.