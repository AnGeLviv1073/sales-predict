## 13. Pruebas automatizadas

Se implementaron 14 pruebas automatizadas específicas para la API REST de SalesPredict, destinadas a verificar los endpoints, la generación de predicciones, la validación de datos, los cálculos comerciales, las restricciones de inventario y la disponibilidad del modelo.

### 13.1. Resultados acumulados

| Módulo | Pruebas aprobadas |
|---|---:|
| Procesamiento de datos | 11 |
| Análisis comercial y dashboard | 8 |
| Generación de reportes | 6 |
| Machine Learning | 11 |
| API REST | 14 |
| **Total** | **50** |

### 13.2. Resultado de ejecución

- Pruebas ejecutadas: 50.
- Pruebas aprobadas: 50.
- Pruebas fallidas: 0.
- Porcentaje de aprobación: 100%.
- Tiempo de ejecución: 4.41 segundos.
- Advertencias: 1.

### 13.3. Observaciones técnicas

Durante la ejecución se presentó una advertencia de obsolescencia (DeprecationWarning) relacionada con el alias BlockingPortal de AnyIO utilizado por Starlette.

La advertencia pertenece a una dependencia externa y no impidió la ejecución exitosa de las pruebas.

Se conservaron las versiones actuales de las dependencias para mantener la estabilidad y reproducibilidad del entorno.

### 13.4. Conclusión de las pruebas

La totalidad de las pruebas automatizadas se ejecutó satisfactoriamente. Los resultados respaldan el funcionamiento de las características evaluadas y la integración de la API REST con los módulos existentes de SalesPredict.

Las pruebas funcionales manuales complementarán esta validación.