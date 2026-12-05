# Contenerización de SalesPredict mediante Docker y Docker Compose

## 1. Introducción

SalesPredict utiliza Docker para empaquetar sus componentes de software, dependencias y configuraciones dentro de imágenes personalizadas.

La aplicación se divide en dos servicios principales: una interfaz gráfica desarrollada mediante Streamlit y una API REST desarrollada mediante FastAPI.

Docker Compose permite administrar ambos servicios, sus redes y sus volúmenes mediante una configuración centralizada.

## 2. Objetivos

- Garantizar un entorno de ejecución reproducible.
- Separar el frontend y el backend.
- Facilitar el despliegue de la aplicación.
- Implementar comunicación mediante redes internas.
- Conservar los datos y modelos mediante volúmenes persistentes.
- Preparar la infraestructura para escalado horizontal.

## 3. Tecnologías utilizadas

- Docker Desktop.
- Docker Engine.
- Docker Compose.
- Python 3.11.
- Streamlit.
- FastAPI.
- Uvicorn.
- Scikit-learn.
- Joblib.

## 4. Imágenes personalizadas

Se implementaron dos Dockerfiles:

- docker/Dockerfile.frontend
- docker/Dockerfile.api

Ambas imágenes utilizan Python 3.11 Slim como base.

| Imagen | Etiqueta | Función |
|---|---|---|
| salespredict-frontend | 1.0 | Interfaz gráfica e inicialización |
| salespredict-api | 1.0 | Servicio de predicciones |

Las dependencias se instalan mediante requirements.txt para mantener la compatibilidad con el entorno de desarrollo.

## 5. Servicios de Docker Compose

### 5.1. init-storage

Servicio auxiliar encargado de inicializar los volúmenes persistentes y verificar la existencia de los archivos requeridos.

Conserva los archivos existentes y copia los archivos iniciales que todavía no están disponibles.

El servicio finaliza después de completar correctamente su operación.

### 5.2. frontend

Ejecuta Streamlit y proporciona las funcionalidades de dashboard, importación, calidad de datos, reportes, evaluación de Machine Learning y predicciones.

Utiliza el puerto 8501.

### 5.3. api

Ejecuta FastAPI y proporciona los endpoints de salud, información del modelo y predicciones.

Utiliza el puerto 8000.

## 6. Comunicación entre servicios

Se configuró una red Docker Bridge denominada salespredict_network.

El frontend utiliza la dirección interna http://api:8000 para comunicarse con el backend.

Docker proporciona resolución de nombres entre los servicios conectados a la misma red.

La comunicación se realiza mediante solicitudes HTTP y datos JSON.

## 7. Configuración de puertos

| Servicio | Puerto del host | Puerto del contenedor |
|---|---:|---:|
| Streamlit | 8501 | 8501 |
| FastAPI | 8000 | 8000 |

Los puertos se publican sobre la interfaz local 127.0.0.1 del host.

Los servidores escuchan en 0.0.0.0 dentro de sus respectivos contenedores.

## 8. Almacenamiento persistente

Se configuraron dos volúmenes nombrados:

- salespredict_data: almacenamiento de archivos CSV y reportes de procesamiento.
- salespredict_models: almacenamiento del modelo entrenado, métricas y metadatos.

El volumen de datos se monta en /app/data.

El volumen de modelos se monta en /app/models.

Los servicios principales utilizan el volumen de modelos en modo de solo lectura.

El servicio de inicialización dispone de permisos de escritura para preparar los archivos requeridos.

## 9. Comprobaciones de salud

El frontend utiliza el endpoint /_stcore/health.

El backend utiliza el endpoint /health.

Docker realiza comprobaciones periódicas para identificar la disponibilidad de los servicios.

El frontend espera a que la API se encuentre saludable antes de iniciar.

## 10. Políticas de reinicio

Los servicios frontend y api utilizan la política unless-stopped.

Esta política permite reiniciar contenedores cuando su proceso termina inesperadamente, salvo cuando han sido detenidos explícitamente.

Las comprobaciones de salud permiten identificar servicios no saludables, aunque por sí solas no reinician automáticamente un contenedor cuyo proceso sigue ejecutándose.

## 11. Ejecución del proyecto

Construcción de imágenes:

`docker compose build`

Inicio de servicios:

`docker compose up -d`

Consulta de estado:

`docker compose ps -a`

Consulta de registros:

`docker compose logs`

Detención y eliminación de contenedores:

`docker compose down`

## 12. Acceso a la aplicación

Frontend:

http://localhost:8501

Documentación Swagger:

http://localhost:8000/docs

Estado de la API:

http://localhost:8000/health

## 13. Gestión del modelo de Machine Learning

La aplicación contenerizada utiliza el modelo previamente entrenado y almacenado mediante Joblib.

El entrenamiento permanece disponible en el entorno local.

Dentro de Docker, el entrenamiento se desactiva mediante la variable ALLOW_MODEL_TRAINING para evitar modificaciones concurrentes del modelo utilizado por el backend.

La variable API_URL permite configurar la dirección del servicio predictivo.

## 14. Prueba de persistencia

El procedimiento de validación consiste en crear un archivo dentro del volumen de datos, eliminar los contenedores, recrearlos y verificar la existencia del archivo.

También se compara la huella SHA-256 del modelo antes y después de la recreación.

Los resultados definitivos se registrarán después de realizar las pruebas.

## 15. Pruebas automatizadas

Se incorporaron ocho pruebas de integración para verificar:

- Disponibilidad del frontend.
- Disponibilidad del backend.
- Documentación OpenAPI.
- Predicciones mediante HTTP.
- Comunicación interna.
- Volumen de datos.
- Volumen de modelos.
- Protección de solo lectura.

La ejecución requiere Docker Compose activo y la variable RUN_DOCKER_TESTS=1.

La meta acumulada es de 58 pruebas automatizadas.

Los resultados definitivos se registrarán después de ejecutar la suite completa.

## 16. Pruebas funcionales

Se definieron doce escenarios de validación funcional para comprobar la construcción de imágenes, disponibilidad de servicios, dashboard, reportes, predicciones, comunicación y persistencia.

Los resultados se registrarán después de completar la validación manual.

## 17. Limitaciones y consideraciones

La infraestructura está diseñada para desarrollo y demostración académica local.

La configuración inicial utiliza una instancia del frontend y una instancia del backend.

Las imágenes utilizan las dependencias completas del proyecto y pueden optimizarse posteriormente.

La actualización de modelos persistentes requiere un procedimiento controlado de mantenimiento.

Los contenedores utilizan el usuario predeterminado de la imagen base. Para un despliegue productivo se recomienda utilizar usuarios sin privilegios, autenticación, gestión de secretos y controles adicionales de seguridad.

## 18. Preparación para escalado horizontal

La separación entre frontend y backend permite incorporar múltiples réplicas del servicio predictivo.

En la siguiente etapa se implementará un mecanismo de balanceo de carga y se realizarán pruebas de recuperación ante fallos.

## 19. Conclusión

Docker y Docker Compose proporcionan una infraestructura modular que facilita la ejecución coordinada de los servicios de SalesPredict.

La arquitectura incorpora imágenes personalizadas, redes internas, comprobaciones de salud y almacenamiento persistente, constituyendo la base para la siguiente etapa de escalado y recuperación.