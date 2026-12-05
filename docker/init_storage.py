
from pathlib import Path
import shutil


# ==========================================
# CONFIGURACION DE ALMACENAMIENTO
# ==========================================

SEED_DIR = Path("/seed")

APP_DIR = Path("/app")


ARCHIVOS_REQUERIDOS = [
    "data/raw/ventas_original.csv",
    "data/processed/ventas_limpias.csv",
    "data/processed/reporte_limpieza.json",
    "models/mejor_modelo.joblib",
    "models/metricas_modelos.csv",
    "models/informacion_modelo.json",
    "models/predicciones_prueba.csv",
]


# ==========================================
# INICIALIZACION DE DIRECTORIOS
# ==========================================

def inicializar_directorio(origen, destino):

    origen = Path(origen)
    destino = Path(destino)

    if not origen.is_dir():

        raise FileNotFoundError(
            f"Directorio inicial no encontrado: {origen}"
        )

    destino.mkdir(
        parents=True,
        exist_ok=True,
    )

    copiados = 0
    conservados = 0

    for archivo in sorted(origen.rglob("*")):

        ruta_relativa = archivo.relative_to(origen)

        archivo_destino = destino / ruta_relativa

        if archivo.is_dir():

            archivo_destino.mkdir(
                parents=True,
                exist_ok=True,
            )

            continue

        if archivo_destino.exists():

            conservados += 1

            print(
                f"[CONSERVADO] {archivo_destino}"
            )

            continue

        archivo_destino.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        shutil.copy2(
            archivo,
            archivo_destino,
        )

        copiados += 1

        print(
            f"[COPIADO] {archivo_destino}"
        )

    return copiados, conservados


# ==========================================
# VALIDACION DE ARCHIVOS
# ==========================================

def validar_archivos():

    for ruta in ARCHIVOS_REQUERIDOS:

        archivo = APP_DIR / ruta

        if not archivo.is_file():

            raise FileNotFoundError(
                f"Archivo requerido no disponible: {archivo}"
            )

        if archivo.stat().st_size == 0:

            raise ValueError(
                f"Archivo requerido vacio: {archivo}"
            )

        print(
            f"[OK] {archivo}"
        )


# ==========================================
# EJECUCION PRINCIPAL
# ==========================================

def main():

    print("=" * 50)

    print("SALESPREDICT - ALMACENAMIENTO PERSISTENTE")

    print("=" * 50)

    total_copiados = 0
    total_conservados = 0

    for carpeta in ["data", "models"]:

        copiados, conservados = (
            inicializar_directorio(
                SEED_DIR / carpeta,
                APP_DIR / carpeta,
            )
        )

        total_copiados += copiados
        total_conservados += conservados

    print("\nValidando archivos requeridos...\n")

    validar_archivos()

    print("\nArchivos copiados:", total_copiados)

    print("Archivos conservados:", total_conservados)

    print(
        "\nAlmacenamiento inicializado correctamente."
    )


if __name__ == "__main__":

    main()
